"""Pure, domain-neutral evidence, review scheduling, and report projections.

No clock, filesystem, network, automatic grading, or mutation of source objects.
The caller validates a prospective history before making it durable.
"""

from __future__ import annotations

from datetime import date, timedelta
import html
import json
import re
from typing import Any


VERSION = "beta-learning-1"
INTERVALS = (1, 3, 7, 21, 60)
AXES = {"T": "Понимание и объяснение", "P": "Применение и выполнение"}
LEVELS = {
    0: "Не подтверждено",
    1: "С помощью",
    2: "Самостоятельно в знакомой задаче",
    3: "Самостоятельный перенос",
    4: "Подтверждено после паузы",
}
SAFE_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,95}\Z")
DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}\Z")
SKILL_FIELDS = {"id", "subject", "title", "outcome", "depth", "criteria", "source_refs", "active"}
OBSERVATION_FIELDS = {"skill_id", "kind", "outcome", "assistance", "evidence", "observed_on"}
AWARD_FIELDS = {"id", "skill_id", "axis", "level", "checkpoint_id", "evidence",
                "accepted_by", "accepted_on", "reason"}


class LearningError(Exception):
    def __init__(self, code: str, message: str = ""):
        super().__init__(message or code)
        self.code = code
        self.message = message or code


def _keys(value: Any, required: set[str], code: str,
          optional: set[str] = frozenset()) -> None:
    if not isinstance(value, dict) or not required <= value.keys() or value.keys() - required - optional:
        raise LearningError(code, "Missing or unsupported fields.")


def _text(value: Any, field: str, limit: int = 4000) -> str:
    if (not isinstance(value, str) or not value.strip() or len(value) > limit
            or any(ord(char) < 32 and char not in "\n\t\r" for char in value)
            or any(0xD800 <= ord(char) <= 0xDFFF or ord(char) in (0xFFFE, 0xFFFF) for char in value)):
        raise LearningError("invalid_field", "Invalid " + field + ".")
    return value


def _identity(value: Any, field: str) -> str:
    if not isinstance(value, str) or not SAFE_ID.fullmatch(value):
        raise LearningError("invalid_field", "Invalid " + field + ".")
    return value


def _date(value: Any, field: str) -> date:
    if not isinstance(value, str) or not DATE.fullmatch(value):
        raise LearningError("invalid_date", field + " must be YYYY-MM-DD.")
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise LearningError("invalid_date", "Invalid calendar date in " + field + ".") from exc


def _document(value: Any) -> bytes:
    return (json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode("utf-8")


def validate_skills(raw: Any, subjects: list[dict]) -> dict[str, dict]:
    """Return a new ID-indexed catalog; inactive subjects disable assignment.

    ``active`` is effective activity; ``configured_active`` preserves the skill's
    original flag. Neither archived skills nor their evidence are removed.
    """
    _keys(raw, {"schema_version", "skills"}, "invalid_skills")
    if type(raw["schema_version"]) is not int or raw["schema_version"] != 1 or not isinstance(raw["skills"], list):
        raise LearningError("invalid_skills", "Expected schema_version 1 and a skills list.")
    if not isinstance(subjects, list):
        raise LearningError("invalid_subjects", "Expected the configured subjects list.")
    subject_flags, subject_titles = {}, {}
    for subject in subjects:
        if (not isinstance(subject, dict) or not isinstance(subject.get("id"), str)
                or not subject["id"] or type(subject.get("active")) is not bool
                or subject["id"] in subject_flags):
            raise LearningError("invalid_subjects", "Invalid or repeated configured subject.")
        subject_flags[subject["id"]] = subject["active"]
        subject_titles[subject["id"]] = _text(subject.get("title"), "subject title", 240)
    catalog, folded = {}, set()
    for value in raw["skills"]:
        _keys(value, SKILL_FIELDS, "invalid_skill")
        identity = _identity(value["id"], "skill id")
        if identity.casefold() in folded:
            raise LearningError("duplicate_skill", "Skill IDs must be unique, ignoring case.")
        folded.add(identity.casefold())
        if not isinstance(value["subject"], str) or value["subject"] not in subject_flags:
            raise LearningError("invalid_subject", "Skill must belong to a configured subject.")
        if type(value["active"]) is not bool:
            raise LearningError("invalid_skill", "active must be boolean.")
        for field, limit in (("title", 240), ("outcome", 2000), ("depth", 1000)):
            _text(value[field], field, limit)
        _keys(value["criteria"], set(AXES), "invalid_criteria")
        criteria = {}
        for axis in AXES:
            criterion = value["criteria"][axis]
            criteria[axis] = None if criterion is None else _text(criterion, "criterion " + axis, 2000)
        if not any(criteria.values()):
            raise LearningError("invalid_criteria", "At least one applicable axis requires a criterion.")
        refs = value["source_refs"]
        if not isinstance(refs, list) or len(refs) > 32:
            raise LearningError("invalid_skill", "source_refs must be a list of at most 32 references.")
        for ref in refs:
            _text(ref, "source reference", 1000)
        if len(set(refs)) != len(refs):
            raise LearningError("invalid_skill", "Repeated source reference.")
        catalog[identity] = {
            **value, "criteria": criteria, "source_refs": list(refs),
            "subject_title": subject_titles[value["subject"]],
            "configured_active": value["active"],
            "active": value["active"] and subject_flags[value["subject"]],
        }
    return catalog


def validate_observations(items: Any, subject: str, skills: dict[str, dict]) -> list[dict]:
    """Validate one checkpoint, including one observation per skill.

    Archived evidence remains valid for replay. The runtime decides whether a
    new checkpoint may target an inactive subject. Temporal review checks run
    in ``projections`` against the complete proposed history.
    """
    if not isinstance(items, list):
        raise LearningError("invalid_observations", "observations must be a list.")
    result, seen = [], set()
    for item in items:
        _keys(item, OBSERVATION_FIELDS, "invalid_observation")
        identity = _identity(item["skill_id"], "skill_id")
        if identity not in skills:
            raise LearningError("unknown_skill", "Observation references an unknown skill.")
        if skills[identity]["subject"] != subject:
            raise LearningError("invalid_subject", "Observation belongs to another subject.")
        if identity in seen:
            raise LearningError("duplicate_observation", "One skill may occur only once per checkpoint.")
        seen.add(identity)
        if item["kind"] not in ("new", "restore", "retrieval", "application"):
            raise LearningError("invalid_observation", "Unsupported observation kind.")
        if item["outcome"] not in ("pass", "partial", "fail"):
            raise LearningError("invalid_observation", "Unsupported observation outcome.")
        if item["assistance"] not in ("none", "hint", "guided"):
            raise LearningError("invalid_observation", "Unsupported assistance.")
        _text(item["evidence"], "evidence")
        _date(item["observed_on"], "observed_on")
        result.append(dict(item))
    return result


def _history(history_events: Any, skills: dict[str, dict]) -> tuple[dict, list[dict]]:
    if not isinstance(history_events, list):
        raise LearningError("invalid_history", "Expected history events as a list.")
    checkpoints, observations, seen = {}, [], set()
    for order, event in enumerate(history_events):
        if not isinstance(event, dict) or not isinstance(event.get("id"), str) or not event["id"]:
            raise LearningError("invalid_history", "History event requires an ID.")
        if event["id"] in seen:
            raise LearningError("invalid_history", "Repeated history event ID.")
        seen.add(event["id"])
        nested = event.get("payload", {})
        nested = nested if isinstance(nested, dict) else {}
        if "observations" in event and "observations" in nested and event["observations"] != nested["observations"]:
            raise LearningError("invalid_history", "Conflicting observation fields.")
        items = event.get("observations", nested.get("observations", []))
        if event.get("type") != "checkpoint":
            if items != []:
                raise LearningError("invalid_history", "Only a checkpoint may contain observations.")
            continue
        validated = validate_observations(items, event.get("subject"), skills)
        if validated:
            _identity(event["id"], "checkpoint id")
        checkpoints[event["id"]] = {"subject": event.get("subject"),
                                    "observations": {item["skill_id"]: item for item in validated}}
        for item in validated:
            observations.append({**item, "checkpoint_id": event["id"], "order": order})
    # Late reconstruction uses the stated practice date, never append time.
    observations.sort(key=lambda item: (item["observed_on"], item["order"]))
    return checkpoints, observations


def _review(skills: dict[str, dict], observations: list[dict], as_of: str | None) -> dict:
    today = _date(as_of, "as_of") if as_of is not None else None
    records = {}
    for identity, skill in skills.items():
        records[identity] = {
            "skill_id": identity, "subject": skill["subject"], "subject_title": skill["subject_title"],
            "title": skill["title"],
            "active": skill["active"], "configured_active": skill.get("configured_active", skill["active"]),
            "has_confirmed_portion": False, "confirmed_scope": None, "confirmation_outcome": None,
            "first_confirmed_on": None, "last_confirmed_on": None, "last_confirmed_checkpoint_id": None,
            "last_observation": None, "observation_count": 0, "last_independent_on": None,
            "review_stage": None, "interval_days": None, "due_on": None,
        }
    for item in observations:
        record = records[item["skill_id"]]
        observed = _date(item["observed_on"], "observed_on")
        was_confirmed = record["has_confirmed_portion"]
        if item["kind"] == "retrieval" and not was_confirmed:
            raise LearningError("unintroduced_review", "Retrieval requires an earlier confirmed portion.")
        record["last_observation"] = {key: value for key, value in item.items() if key != "order"}
        record["observation_count"] += 1
        if item["outcome"] in ("pass", "partial"):
            record.update(has_confirmed_portion=True, confirmed_scope=item["evidence"],
                          confirmation_outcome=item["outcome"], last_confirmed_on=item["observed_on"],
                          last_confirmed_checkpoint_id=item["checkpoint_id"])
            if record["first_confirmed_on"] is None:
                record["first_confirmed_on"] = item["observed_on"]
        if not record["has_confirmed_portion"]:
            continue
        independent = item["outcome"] == "pass" and item["assistance"] == "none"
        if independent:
            record["last_independent_on"] = item["observed_on"]
        if not was_confirmed or not independent or item["kind"] in ("new", "restore"):
            stage = 0
        elif observed >= _date(record["due_on"], "due_on"):
            stage = min(record["review_stage"] + 1, len(INTERVALS) - 1)
        else:
            # Early successful practice is evidence, but not another spaced interval.
            continue
        record["review_stage"] = stage
        record["interval_days"] = INTERVALS[stage]
        try:
            record["due_on"] = (observed + timedelta(days=INTERVALS[stage])).isoformat()
        except OverflowError as exc:
            raise LearningError("invalid_date", "Review date exceeds the supported calendar.") from exc
    queue = []
    for record in records.values():
        if record["active"] and record["has_confirmed_portion"]:
            queue.append({key: record[key] for key in (
                "skill_id", "subject", "subject_title", "title", "confirmed_scope", "confirmation_outcome",
                "last_confirmed_checkpoint_id", "due_on", "interval_days")})
    queue.sort(key=lambda item: (item["due_on"], item["subject"], item["skill_id"]))
    due = None if today is None else [item for item in queue if item["due_on"] <= today.isoformat()]
    return {
        "schema_version": 1, "learning_version": VERSION,
        "policy": {"id": "beta-spaced-review-1", "intervals_days": list(INTERVALS),
                   "meaning": "Review the demonstrated portion, not presumed mastery of the whole skill.",
                   "clock": "Only an explicit as_of filters due items."},
        "as_of": as_of, "due": due, "queue": queue, "records": records,
        "counts": {"skills": len(records), "scheduled": len(queue),
                   "archived": sum(not row["active"] for row in records.values()),
                   "due": None if due is None else len(due)},
    }


def _awards(raw: Any, checkpoints: dict, skills: dict[str, dict], observations: list[dict]) -> list[dict]:
    _keys(raw, {"events"}, "invalid_awards", {"schema_version"})
    if ("schema_version" in raw and (type(raw["schema_version"]) is not int or raw["schema_version"] != 1)
            or not isinstance(raw["events"], list)):
        raise LearningError("invalid_awards", "Expected award events and schema_version 1.")
    first_confirmed = {}
    for item in observations:
        if item["outcome"] in ("pass", "partial"):
            first_confirmed.setdefault(item["skill_id"], item["observed_on"])
    result, seen = [], set()
    for award in raw["events"]:
        _keys(award, AWARD_FIELDS, "invalid_award")
        identity = _identity(award["id"], "award id")
        if identity.casefold() in seen:
            raise LearningError("duplicate_award", "Award IDs must be unique, ignoring case.")
        seen.add(identity.casefold())
        skill_id = _identity(award["skill_id"], "skill_id")
        if skill_id not in skills:
            raise LearningError("unknown_skill", "Award references an unknown skill.")
        axis = award["axis"]
        if not isinstance(axis, str) or axis not in AXES or skills[skill_id]["criteria"][axis] is None:
            raise LearningError("invalid_axis", "Award requires an applicable axis criterion.")
        level = award["level"]
        if type(level) is not int or level not in LEVELS:
            raise LearningError("invalid_level", "Level must be an integer from 0 to 4.")
        _identity(award["checkpoint_id"], "checkpoint_id")
        checkpoint = checkpoints.get(award["checkpoint_id"])
        observation = None if checkpoint is None else checkpoint["observations"].get(skill_id)
        if checkpoint is None or checkpoint["subject"] != skills[skill_id]["subject"] or observation is None:
            raise LearningError("invalid_award_reference", "Award requires a checkpoint observing this skill in its subject.")
        _text(award["evidence"], "award evidence")
        _text(award["reason"], "award reason", 2000)
        if award["evidence"] != observation["evidence"]:
            raise LearningError("invalid_award_reference", "Award evidence must equal the referenced observation; explain the judgment in reason.")
        if award["accepted_by"] != "curator":
            raise LearningError("invalid_award", "Only curator-accepted assessments belong in the award ledger.")
        accepted = _date(award["accepted_on"], "accepted_on")
        if accepted < _date(observation["observed_on"], "observed_on"):
            raise LearningError("invalid_date", "An award cannot precede its observation.")
        if level >= 2 and (observation["outcome"] != "pass" or observation["assistance"] != "none"):
            raise LearningError("inconsistent_award", "Levels 2–4 require an independent successful observation.")
        if level == 3 and observation["kind"] != "application":
            raise LearningError("inconsistent_award", "Transfer requires an application observation.")
        if level == 4 and (observation["kind"] not in ("retrieval", "application")
                           or first_confirmed.get(skill_id, observation["observed_on"]) >= observation["observed_on"]):
            raise LearningError("inconsistent_award", "Retention requires successful retrieval/application after an earlier confirmed date.")
        result.append(dict(award))
    return result


def _pending_assessments(observations: list[dict], awards: list[dict], control: dict,
                         skills: dict[str, dict]) -> list[dict]:
    indexed = {item["checkpoint_id"] + ":" + item["skill_id"]: item for item in observations}
    reviewed = control.get("reviewed_observations", [])
    if (not isinstance(reviewed, list) or any(not isinstance(value, str) for value in reviewed)
            or len(set(reviewed)) != len(reviewed)):
        raise LearningError("invalid_control", "reviewed_observations must contain unique observation IDs.")
    if not set(reviewed) <= indexed.keys():
        raise LearningError("invalid_control", "Reviewed observation does not exist in history.")
    handled = set(reviewed) | {award["checkpoint_id"] + ":" + award["skill_id"] for award in awards}
    result = []
    for identity, item in indexed.items():
        if identity not in handled:
            result.append({"id": identity, "checkpoint_id": item["checkpoint_id"],
                           "skill_id": item["skill_id"], "subject": skills[item["skill_id"]]["subject"],
                           **{key: item[key] for key in ("kind", "observed_on", "outcome", "assistance", "evidence")}})
    return result


def _progress(skills: dict[str, dict], awards: list[dict], control: Any,
              observations: list[dict]) -> dict:
    if not isinstance(control, dict):
        raise LearningError("invalid_control", "Expected an assessment control object.")
    anchor = control.get("last_displayed_map")
    anchor_ids = []
    if anchor is not None:
        if not isinstance(anchor, dict) or not isinstance(anchor.get("award_ids"), list):
            raise LearningError("invalid_control", "last_displayed_map requires award_ids.")
        anchor_ids = anchor["award_ids"]
        if any(not isinstance(value, str) for value in anchor_ids) or len(set(anchor_ids)) != len(anchor_ids):
            raise LearningError("invalid_control", "Repeated or invalid displayed award IDs.")
    known_ids = {award["id"] for award in awards}
    if not set(anchor_ids) <= known_ids:
        raise LearningError("invalid_control", "Display anchor references an unknown award.")
    current, previous = {}, {}
    for award in awards:
        key = (award["skill_id"], award["axis"])
        current[key] = award
        if award["id"] in anchor_ids:
            previous[key] = award
    rows = {}
    for identity, skill in skills.items():
        axes = {}
        for axis in AXES:
            now, before = current.get((identity, axis)), previous.get((identity, axis))
            level, old = (None if now is None else now["level"]), (None if before is None else before["level"])
            delta = None if level is None or old is None else level - old
            change = ("unassessed" if level is None else "first_assessment" if old is None
                      else "changed" if delta else "unchanged")
            axes[axis] = {
                "applicable": skill["criteria"][axis] is not None, "criterion": skill["criteria"][axis],
                "level": level, "label": None if level is None else LEVELS[level],
                "previous_level": old, "delta": delta, "change": change,
                "assessment": now,
            }
        rows[identity] = {
            "skill_id": identity, "subject": skill["subject"], "subject_title": skill["subject_title"],
            "title": skill["title"],
            "outcome": skill["outcome"], "depth": skill["depth"], "source_refs": list(skill["source_refs"]),
            "sources_verified": None, "active": skill["active"],
            "configured_active": skill.get("configured_active", skill["active"]), "axes": axes,
        }
    return {
        "schema_version": 1, "learning_version": VERSION,
        "meaning": "Curator-accepted goal-specific evidence; not an objective knowledge percentage or whole-subject grade.",
        "rubric": {"axes": dict(AXES), "levels": [{"level": level, "label": label} for level, label in LEVELS.items()]},
        "display_anchor": {"exists": anchor is not None, "award_ids": list(anchor_ids),
                           "current_award_ids": [award["id"] for award in awards],
                           "new_award_ids": [award["id"] for award in awards if award["id"] not in anchor_ids]},
        "skills": rows, "pending_assessments": _pending_assessments(observations, awards, control, skills),
    }


def _escape(value: Any) -> str:
    return html.escape(str(value), quote=True)


def _level_text(axis: dict) -> str:
    if not axis["applicable"]:
        return "не применяется"
    if axis["level"] is None:
        return "— не оценено"
    suffix = " · новая оценка" if axis["change"] == "first_assessment" else (
        " · " + format(axis["delta"], "+d") if axis["delta"] else "")
    return str(axis["level"]) + " · " + axis["label"] + suffix


def _svg(progress: dict) -> str:
    rows = list(progress["skills"].values())
    height = 150 + max(1, len(rows)) * 112
    pieces = [
        '<svg xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="nu-chart-title nu-chart-desc" '
        f'viewBox="0 0 1100 {height}" width="1100" height="{height}">',
        '<title id="nu-chart-title">Подтверждённые результаты обучения</title>',
        '<desc id="nu-chart-desc">Отдельные принятые оценки T и P по критериям навыка. '
        'Шкала от 0 до 4, пропуск означает отсутствие оценки. Это не процент знаний.</desc>',
        f'<rect width="1100" height="{height}" fill="#ffffff"/>',
        '<g font-family="system-ui,sans-serif" fill="#172033">',
        '<text x="24" y="36" font-size="23">Подтверждённые результаты</text>',
        '<text x="24" y="64" font-size="14">T — понимание и объяснение · P — применение и выполнение</text>',
        '<text x="24" y="88" font-size="14">Уровни 0–4 по критериям навыка; сравнивать разные цели по сумме нельзя.</text>',
    ]
    if not rows:
        pieces.append('<text x="24" y="146" font-size="18">Пока нет навыков и оценок. Начните с цели и диагностики.</text>')
    for index, row in enumerate(rows):
        y = 124 + index * 112
        label = row["subject_title"] + " · " + row["title"]
        if not row["active"]:
            label += " · архив"
        short = label if len(label) <= 110 else label[:107] + "…"
        pieces.append(f'<g><title>{_escape(label)}</title><text x="24" y="{y}" font-size="16">{_escape(short)}</text>')
        for offset, (name, color) in enumerate((("T", "#2563eb"), ("P", "#7c3aed"))):
            axis = row["axes"][name]
            line = y + 22 + offset * 29
            pieces.append(f'<text x="24" y="{line + 15}" font-size="14">{name}</text>')
            pieces.append(f'<rect x="48" y="{line}" width="280" height="20" rx="3" fill="#e9edf3"/>')
            if axis["level"] is not None and axis["level"] > 0:
                pieces.append(f'<rect x="48" y="{line}" width="{axis["level"] * 70}" height="20" rx="3" fill="{color}"/>')
            pieces.append(f'<text x="344" y="{line + 15}" font-size="14">{_escape(_level_text(axis))}</text>')
        pieces.append('</g>')
    pieces.extend(['</g>', '</svg>'])
    return "\n".join(pieces) + "\n"


def _html(progress: dict, review: dict, svg: str) -> str:
    pieces = [
        '<!doctype html><html lang="ru"><head><meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\'; img-src \'none\'; base-uri \'none\'; form-action \'none\'">',
        '<title>Подтверждённые результаты обучения</title>',
        '<style>body{max-width:1100px;margin:2rem auto;padding:0 1rem;font:16px/1.5 system-ui,sans-serif;color:#172033;background:white}'
        'svg{max-width:100%;height:auto}table{width:100%;border-collapse:collapse;margin:1rem 0}th,td{text-align:left;vertical-align:top;'
        'padding:.6rem;border-bottom:1px solid #d5dce7;overflow-wrap:anywhere}pre{white-space:pre-wrap}small{color:#46536a}'
        '.scroll{overflow-x:auto}.notice{padding:1rem;background:#eef3fb}h2{margin-top:2rem}</style></head><body>',
        '<h1>Подтверждённые результаты обучения</h1>',
        '<p class="notice">Это принятые куратором оценки конкретных попыток по выбранным критериям. '
        'Они зависят от качества проверки и суждения человека или модели. Это не объективный процент знаний '
        'и не оценка всей личности или предмета. Наличие практики не присваивает уровень автоматически.</p>',
        '<p>Попыток, ожидающих решения куратора: ' + str(len(progress["pending_assessments"]))
        + '. Проверка может завершиться решением оставить оценки без изменений.</p>',
        svg, '<h2>Как читать уровни</h2><ul>',
    ]
    pieces.extend('<li>' + str(level) + ' — ' + _escape(label) + '</li>' for level, label in LEVELS.items())
    pieces.extend([
        '</ul><p>«—» — оценок ещё нет; 0 — явно принятое решение «не подтверждено». '
        'Первая оценка обозначается отдельно, без вычитания из неизвестного. '
        'Знаки +/− сравнивают уровни с фактически последней показанной картой. '
        'Построение этого файла само по себе не отмечает карту показанной.</p>',
        '<h2>Критерии и доказательства</h2><div class="scroll"><table><thead><tr>'
        '<th>Навык и цель</th><th>T</th><th>P</th></tr></thead><tbody>',
    ])
    for identity, row in progress["skills"].items():
        sources = '; '.join(row["source_refs"]) if row["source_refs"] else 'Источники пока не указаны и не проверены'
        pieces.append('<tr><td><strong>' + _escape(row["title"]) + '</strong><br>' + _escape(row["subject_title"])
                      + (' · архив' if not row["active"] else '') + '<br>' + _escape(row["outcome"])
                      + '<br><small>Глубина: ' + _escape(row["depth"]) + '<br>Источники: ' + _escape(sources) + '</small></td>')
        for axis in row["axes"].values():
            pieces.append('<td>' + _escape(_level_text(axis)) + '<br><small>'
                          + _escape(axis["criterion"] or 'Ось неприменима') + '</small>')
            if axis["assessment"] is not None:
                assessment = axis["assessment"]
                pieces.append('<p>' + _escape(assessment["evidence"]) + '</p><small>Решение: '
                              + _escape(assessment["reason"]) + '<br>Checkpoint: '
                              + _escape(assessment["checkpoint_id"]) + ' · '
                              + _escape(assessment["accepted_on"]) + '</small>')
            pieces.append('</td>')
        pieces.append('</tr>')
    pieces.append('</tbody></table></div><h2>Повторение подтверждённой части</h2>')
    if review["as_of"] is None:
        pieces.append('<p>Ниже даты следующей проверки. Текущая дата не подставляется автоматически; '
                      'список не утверждает, что задания уже просрочены.</p>')
    else:
        pieces.append('<p>Проверка сроков на ' + _escape(review["as_of"]) + ': '
                      + str(review["counts"]["due"]) + '.</p>')
    pieces.append('<p>Интервалы 1, 3, 7, 21, 60 дней — рабочая эвристика беты. '
                  'Частичная попытка подтверждает только указанную часть; неизвестные темы не считаются забытыми. '
                  'Архивные навыки не назначаются.</p>')
    if not review["queue"]:
        pieces.append('<p>Очередь повторения пуста. Не назначайте проверку ещё не введённого материала.</p>')
    else:
        pieces.append('<table><thead><tr><th>Навык</th><th>Подтверждённая часть</th><th>Следующая проверка</th></tr></thead><tbody>')
        for row in review["queue"]:
            label = 'Частичный результат' if row["confirmation_outcome"] == 'partial' else 'Успешная попытка'
            pieces.append('<tr><td>' + _escape(row["title"]) + '<br><small>' + _escape(row["subject_title"])
                          + '</small></td><td>' + label + ': ' + _escape(row["confirmed_scope"])
                          + '<br><small>Checkpoint: ' + _escape(row["last_confirmed_checkpoint_id"])
                          + '</small></td><td>' + _escape(row["due_on"]) + '</td></tr>')
        pieces.append('</tbody></table>')
    pieces.append('</body></html>\n')
    return "\n".join(pieces)


def projections(history_events: list[dict], skills: dict[str, dict], awards: dict,
                control: dict, as_of: str | None = None) -> dict[str, bytes]:
    """Validate accepted evidence and return four deterministic UTF-8 files.

    ``skills`` is the result of validate_skills. ``as_of`` is an explicit date
    for a read-only due filter; omit it for stable canonical projections.
    Awards are absolute levels, applied in ledger order, never summed.
    """
    if not isinstance(skills, dict):
        raise LearningError("invalid_skills", "Pass the ID-indexed result of validate_skills.")
    checkpoints, observations = _history(history_events, skills)
    review = _review(skills, observations, as_of)
    accepted = _awards(awards, checkpoints, skills, observations)
    progress = _progress(skills, accepted, control, observations)
    svg = _svg(progress)
    return {
        "runtime/review.json": _document(review),
        "runtime/progress.json": _document(progress),
        "reports/progress.svg": svg.encode("utf-8"),
        "reports/progress.html": _html(progress, review, svg).encode("utf-8"),
    }
