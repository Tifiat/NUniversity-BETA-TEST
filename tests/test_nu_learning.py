"""Synthetic domain-neutral evidence and report scenarios; no learner records."""

import copy
from datetime import date, timedelta
from html.parser import HTMLParser
import importlib.util
import json
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET


SPEC = importlib.util.spec_from_file_location(
    "nu_learning", Path(__file__).resolve().parents[1] / "scripts" / "nu_learning.py")
learning = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(learning)


class LearningTests(unittest.TestCase):
    def setUp(self):
        self.subjects = [
            {"id": "francais", "title": "Французский", "active": True},
            {"id": "algebra", "title": "Алгебра", "active": True},
        ]
        self.raw = {"schema_version": 1, "skills": [
            {"id": "fr-intro", "subject": "francais", "title": "Представиться собеседнику",
             "outcome": "Произнести краткое представление и ответить на уточнение",
             "depth": "Повседневный диалог, без требований профессионального перевода",
             "criteria": {"T": None, "P": "Понятное собеседнику представление своими словами"},
             "source_refs": ["Материал выбранного курса, раздел знакомства"], "active": True},
            {"id": "linear-one", "subject": "algebra", "title": "Линейное уравнение",
             "outcome": "Решить уравнение и проверить подстановкой",
             "depth": "Уравнения с одной неизвестной для текущего школьного раздела",
             "criteria": {"T": "Объяснить допустимость преобразования обеих частей",
                          "P": "Получить корень и проверить его подстановкой"},
             "source_refs": [], "active": True},
        ]}
        self.skills = learning.validate_skills(self.raw, self.subjects)

    @staticmethod
    def observation(skill="linear-one", kind="new", outcome="pass", assistance="none",
                    day="2026-03-01", evidence="Решил 2x + 1 = 7 и выполнил проверку"):
        return {"skill_id": skill, "kind": kind, "outcome": outcome,
                "assistance": assistance, "evidence": evidence, "observed_on": day}

    def checkpoint(self, identity, observation=None, subject="algebra"):
        return {"id": identity, "type": "checkpoint", "subject": subject,
                "runtime_schema_version": 3,
                "observations": [] if observation is None else [observation]}

    @staticmethod
    def award(identity, checkpoint, level, axis="P", accepted_on=None):
        observation = checkpoint["observations"][0]
        return {"id": identity, "skill_id": observation["skill_id"], "axis": axis, "level": level,
                "checkpoint_id": checkpoint["id"], "evidence": observation["evidence"],
                "accepted_by": "curator", "accepted_on": accepted_on or observation["observed_on"],
                "reason": "Куратор сопоставил выполненную попытку с критерием навыка"}

    def project(self, history=None, awards=None, control=None, skills=None, as_of=None):
        outputs = learning.projections(history or [], self.skills if skills is None else skills,
                                       {"events": awards or []}, control or {}, as_of)
        return outputs, json.loads(outputs["runtime/review.json"]), json.loads(outputs["runtime/progress.json"])

    def test_empty_bootstrap_is_safe_deterministic_and_does_not_mutate_sources(self):
        raw, subjects, events, awards, control = {"schema_version": 1, "skills": []}, [], [], {"events": []}, {}
        before = copy.deepcopy((raw, subjects, events, awards, control))
        skills = learning.validate_skills(raw, subjects)
        outputs = learning.projections(events, skills, awards, control)
        self.assertEqual(outputs, learning.projections(events, skills, awards, control))
        self.assertEqual(before, (raw, subjects, events, awards, control))
        self.assertEqual(set(outputs), {"runtime/review.json", "runtime/progress.json",
                                       "reports/progress.svg", "reports/progress.html"})
        self.assertTrue(all(isinstance(value, bytes) for value in outputs.values()))
        review = json.loads(outputs["runtime/review.json"])
        self.assertEqual(review["queue"], [])
        self.assertIsNone(review["due"])
        self.assertEqual(json.loads(outputs["runtime/progress.json"])["skills"], {})
        ET.fromstring(outputs["reports/progress.svg"])
        self.assertIn("Пока нет навыков", outputs["reports/progress.html"].decode())
        self.assertNotIn(b"NaN", outputs["reports/progress.svg"])

    def test_catalog_is_dynamic_and_retains_archived_configuration(self):
        self.assertFalse(self.skills["fr-intro"]["criteria"]["T"])
        self.assertEqual(self.skills["linear-one"]["source_refs"], [])
        archived_subjects = copy.deepcopy(self.subjects)
        archived_subjects[0]["active"] = False
        archived = learning.validate_skills(self.raw, archived_subjects)
        self.assertFalse(archived["fr-intro"]["active"])
        self.assertTrue(archived["fr-intro"]["configured_active"])
        self.assertTrue(self.raw["skills"][0]["active"])
        for mutate in (
            lambda value: value["skills"].append({**value["skills"][0], "id": "FR-INTRO"}),
            lambda value: value["skills"][0].update(subject="not-configured"),
            lambda value: value["skills"][0].update(active="true"),
            lambda value: value["skills"][0].update(criteria={"T": None, "P": None}),
            lambda value: value["skills"][0].update(id="../escaped"),
            lambda value: value["skills"][0].update(depth=""),
        ):
            raw = copy.deepcopy(self.raw)
            mutate(raw)
            with self.assertRaises(learning.LearningError):
                learning.validate_skills(raw, self.subjects)

    def test_partial_practice_only_schedules_confirmed_portion_and_never_grades(self):
        partial = self.checkpoint("cp-partial", self.observation(
            outcome="partial", assistance="hint", evidence="Преобразовал обе части; корень ещё не найден"))
        failed_new = self.checkpoint("cp-new-fail", self.observation(
            skill="fr-intro", outcome="fail", evidence="Не смог составить представление"), "francais")
        _, review, progress = self.project([partial, failed_new])
        self.assertEqual(len(review["queue"]), 1)
        row = review["records"]["linear-one"]
        self.assertTrue(row["has_confirmed_portion"])
        self.assertEqual(row["confirmation_outcome"], "partial")
        self.assertEqual(row["confirmed_scope"], partial["observations"][0]["evidence"])
        self.assertEqual(row["due_on"], "2026-03-02")
        self.assertFalse(review["records"]["fr-intro"]["has_confirmed_portion"])
        self.assertIsNone(review["records"]["fr-intro"]["due_on"])
        self.assertIsNone(progress["skills"]["linear-one"]["axes"]["P"]["level"])
        retrieval = self.checkpoint("cp-unintroduced", self.observation(
            skill="fr-intro", kind="retrieval", day="2026-03-02"), "francais")
        with self.assertRaises(learning.LearningError) as raised:
            self.project([partial, failed_new, retrieval])
        self.assertEqual(raised.exception.code, "unintroduced_review")

    def test_independent_due_practice_advances_once_and_early_practice_does_not(self):
        history = [self.checkpoint("cp-intro", self.observation())]
        # Natural application counts as the one evidence item, not an extra quiz.
        history.append(self.checkpoint("cp-natural", self.observation(
            kind="application", day="2026-03-02", evidence="Применил уравнение при расчёте покупки")))
        history.append(self.checkpoint("cp-early", self.observation(
            kind="retrieval", day="2026-03-02", evidence="Ещё одно успешное решение в тот же день")))
        _, review, _ = self.project(history)
        row = review["records"]["linear-one"]
        self.assertEqual((row["review_stage"], row["interval_days"], row["due_on"]), (1, 3, "2026-03-05"))
        self.assertEqual(row["observation_count"], 3)
        for number, expected in enumerate((7, 21, 60, 60), 1):
            day = row["due_on"]
            history.append(self.checkpoint("cp-due-" + str(number), self.observation(kind="retrieval", day=day)))
            _, review, _ = self.project(history)
            row = review["records"]["linear-one"]
            self.assertEqual(row["interval_days"], expected)
            self.assertEqual(row["due_on"], (date.fromisoformat(day) + timedelta(days=expected)).isoformat())

    def test_assistance_failure_and_restore_reset_without_erasing_confirmed_scope(self):
        history = [self.checkpoint("cp-intro", self.observation()),
                   self.checkpoint("cp-longer", self.observation(kind="retrieval", day="2026-03-02")),
                   self.checkpoint("cp-hint", self.observation(
                       kind="retrieval", day="2026-03-05", assistance="hint", evidence="Решил после подсказки о переносе"))]
        _, review, _ = self.project(history)
        self.assertEqual(review["records"]["linear-one"]["due_on"], "2026-03-06")
        confirmed = review["records"]["linear-one"]["confirmed_scope"]
        history.append(self.checkpoint("cp-fail", self.observation(
            kind="retrieval", outcome="fail", day="2026-03-06", evidence="Не смог повторить преобразование")))
        _, review, _ = self.project(history)
        row = review["records"]["linear-one"]
        self.assertEqual(row["confirmed_scope"], confirmed)
        self.assertEqual(row["last_observation"]["outcome"], "fail")
        self.assertEqual(row["due_on"], "2026-03-07")
        history.append(self.checkpoint("cp-restore", self.observation(kind="restore", day="2026-03-07")))
        _, review, _ = self.project(history)
        self.assertEqual(review["records"]["linear-one"]["review_stage"], 0)
        history.append(self.checkpoint("cp-retest", self.observation(kind="retrieval", day="2026-03-08")))
        _, review, _ = self.project(history)
        self.assertEqual(review["records"]["linear-one"]["due_on"], "2026-03-11")

    def test_invalid_observations_and_duplicate_skill_are_rejected_without_mutation(self):
        for changes in (
            {"observed_on": "2026-02-30"}, {"observed_on": "2026-3-01"}, {"observed_on": None},
            {"skill_id": "invented"}, {"assistance": "a bit"}, {"outcome": "looks fine"},
            {"evidence": ""}, {"kind": "teacher_explained"}, {"extra": "unsupported"},
        ):
            item = {**self.observation(), **changes}
            before = copy.deepcopy(item)
            with self.subTest(changes=changes), self.assertRaises(learning.LearningError):
                learning.validate_observations([item], "algebra", self.skills)
            self.assertEqual(item, before)
        with self.assertRaises(learning.LearningError):
            learning.validate_observations([self.observation()], "francais", self.skills)
        duplicate = [self.observation(kind="application"), self.observation(kind="retrieval")]
        with self.assertRaises(learning.LearningError) as raised:
            learning.validate_observations(duplicate, "algebra", self.skills)
        self.assertEqual(raised.exception.code, "duplicate_observation")

    def test_archiving_excludes_assignment_but_preserves_evidence_and_assessment(self):
        checkpoint = self.checkpoint("cp-intro", self.observation())
        awards = [self.award("assessment-1", checkpoint, 2)]
        raw = copy.deepcopy(self.raw)
        raw["skills"][1]["active"] = False
        raw["skills"].append({**raw["skills"][1], "id": "linear-next", "active": True})
        archived = learning.validate_skills(raw, self.subjects)
        _, review, progress = self.project([checkpoint], awards, skills=archived)
        self.assertEqual(review["queue"], [])
        self.assertTrue(review["records"]["linear-one"]["has_confirmed_portion"])
        self.assertEqual(review["records"]["linear-one"]["due_on"], "2026-03-02")
        self.assertIsNone(review["records"]["linear-next"]["due_on"])
        self.assertEqual(progress["skills"]["linear-one"]["axes"]["P"]["level"], 2)
        raw["skills"][1]["active"] = True
        _, reopened, _ = self.project([checkpoint], awards, skills=learning.validate_skills(raw, self.subjects))
        self.assertEqual(reopened["queue"][0]["due_on"], "2026-03-02")

    def test_awards_require_actual_evidence_appropriate_axis_and_consistent_levels(self):
        initial = self.checkpoint("cp-intro", self.observation())
        good = self.award("award-good", initial, 2)
        for changes in (
            {"checkpoint_id": "cp-missing"}, {"skill_id": "fr-intro"}, {"evidence": "Invented answer"},
            {"level": True}, {"level": 5}, {"accepted_by": "teacher"}, {"accepted_on": "2026-02-28"},
            {"accepted_on": "2026-02-30"}, {"reason": ""}, {"level": 3}, {"level": 4},
        ):
            with self.subTest(changes=changes), self.assertRaises(learning.LearningError):
                self.project([initial], [{**good, **changes}])
        with self.assertRaises(learning.LearningError):
            self.project([self.checkpoint("cp-intro")], [good])
        with self.assertRaises(learning.LearningError):
            self.project([initial], [good, {**good, "id": "AWARD-GOOD"}])
        helped = self.checkpoint("cp-helped", self.observation(assistance="guided"))
        with self.assertRaises(learning.LearningError):
            self.project([helped], [self.award("award-unsupported", helped, 2)])
        partial = self.checkpoint("cp-partial", self.observation(outcome="partial"))
        with self.assertRaises(learning.LearningError):
            self.project([partial], [self.award("award-unsupported", partial, 2)])
        language = self.checkpoint("cp-language", self.observation(skill="fr-intro"), "francais")
        with self.assertRaises(learning.LearningError):
            self.project([language], [self.award("award-na", language, 1, axis="T")])

    def test_transfer_retention_and_downgrade_remain_explicit_curator_judgments(self):
        initial = self.checkpoint("cp-intro", self.observation())
        transfer = self.checkpoint("cp-transfer", self.observation(
            kind="application", day="2026-03-02", evidence="Самостоятельно вывел уравнение из новой текстовой задачи"))
        retained = self.checkpoint("cp-retained", self.observation(
            kind="application", day="2026-03-12", evidence="Использовал прежний способ в текущей работе после паузы"))
        failed = self.checkpoint("cp-fail", self.observation(
            kind="retrieval", outcome="fail", day="2026-03-13", evidence="Новая проверка не подтвердила самостоятельность"))
        history = [initial, transfer, retained, failed]
        _, _, ungraded = self.project(history)
        self.assertIsNone(ungraded["skills"]["linear-one"]["axes"]["P"]["level"])
        awards = [self.award("a-transfer", transfer, 3), self.award("a-retained", retained, 4),
                  self.award("a-correction", failed, 1)]
        _, _, progress = self.project(history, awards)
        self.assertEqual(progress["skills"]["linear-one"]["axes"]["P"]["level"], 1)
        zero = self.award("a-unconfirmed", failed, 0)
        _, _, progress = self.project(history, awards + [zero])
        axis = progress["skills"]["linear-one"]["axes"]["P"]
        self.assertEqual(axis["level"], 0)
        self.assertNotEqual(axis["level"], progress["skills"]["linear-one"]["axes"]["T"]["level"])

    def test_delta_uses_last_displayed_awards_not_sessions_and_can_be_negative(self):
        first = self.checkpoint("cp-initial", self.observation())
        transfer = self.checkpoint("cp-transfer", self.observation(kind="application", day="2026-03-02"))
        correction = self.checkpoint("cp-correction", self.observation(
            kind="retrieval", outcome="fail", day="2026-03-03"))
        history = [first, transfer, {"id": "start-fast", "type": "session_start"}, correction]
        a = self.award("a", first, 2)
        b = self.award("b", transfer, 3)
        c = self.award("c", correction, 0)
        _, _, fresh = self.project(history, [a])
        axis = fresh["skills"]["linear-one"]["axes"]["P"]
        self.assertEqual((axis["level"], axis["previous_level"], axis["delta"], axis["change"]),
                         (2, None, None, "first_assessment"))
        control = {"last_displayed_map": {"award_ids": ["a"]}}
        before = copy.deepcopy(control)
        _, _, increment = self.project(history, [a, b], control)
        axis = increment["skills"]["linear-one"]["axes"]["P"]
        self.assertEqual((axis["level"], axis["delta"]), (3, 1))
        _, _, decrement = self.project(history, [a, b, c], control)
        self.assertEqual(decrement["skills"]["linear-one"]["axes"]["P"]["delta"], -2)
        self.assertEqual(decrement["display_anchor"]["new_award_ids"], ["b", "c"])
        self.assertEqual(control, before)
        shown = {"last_displayed_map": {"award_ids": ["a", "b", "c"]}}
        _, _, repeated = self.project(history, [a, b, c], shown)
        self.assertEqual(repeated["skills"]["linear-one"]["axes"]["P"]["delta"], 0)
        self.assertEqual(repeated["display_anchor"]["new_award_ids"], [])
        for ids in (["unknown"], ["a", "a"]):
            with self.assertRaises(learning.LearningError):
                self.project(history, [a], {"last_displayed_map": {"award_ids": ids}})

    def test_late_evidence_replay_and_as_of_are_explicit_and_date_stable(self):
        initial = self.checkpoint("cp-initial", self.observation(day="2026-03-01"))
        later = self.checkpoint("cp-later", self.observation(kind="application", day="2026-03-02"))
        canonical, _, _ = self.project([initial, later])
        reconstructed, _, _ = self.project([later, initial])
        self.assertEqual(canonical, reconstructed)
        filtered, before_due, _ = self.project([initial, later], as_of="2026-03-04")
        self.assertEqual(before_due["due"], [])
        _, due, _ = self.project([initial, later], as_of="2026-03-05")
        self.assertEqual([row["skill_id"] for row in due["due"]], ["linear-one"])
        self.assertEqual(filtered["runtime/progress.json"], canonical["runtime/progress.json"])
        self.assertEqual(filtered["reports/progress.svg"], canonical["reports/progress.svg"])
        self.assertEqual(canonical, self.project([initial, later])[0])
        with self.assertRaises(learning.LearningError):
            self.project([initial, initial])
        with self.assertRaises(learning.LearningError):
            self.project([initial], as_of="today")

    def test_pending_assessments_support_accepted_no_change_and_deferred_decisions(self):
        initial = self.checkpoint("cp-initial", self.observation())
        practice = self.checkpoint("cp-practice", self.observation(kind="application", day="2026-03-02"))
        failed = self.checkpoint("cp-failed", self.observation(kind="retrieval", outcome="fail", day="2026-03-03"))
        history = [initial, practice, failed]
        _, _, before = self.project(history)
        self.assertEqual([row["id"] for row in before["pending_assessments"]],
                         ["cp-initial:linear-one", "cp-practice:linear-one", "cp-failed:linear-one"])
        # One accepted axis is a curator decision on the observation; the other
        # axis remains ungraded and does not create an automatic extra award.
        award = self.award("a-theory", initial, 2, axis="T")
        control = {"reviewed_observations": ["cp-practice:linear-one"]}
        saved = copy.deepcopy(control)
        outputs, _, after = self.project(history, [award], control)
        self.assertEqual([row["id"] for row in after["pending_assessments"]], ["cp-failed:linear-one"])
        self.assertEqual(after["pending_assessments"][0]["evidence"], failed["observations"][0]["evidence"])
        self.assertIsNone(after["skills"]["linear-one"]["axes"]["P"]["level"])
        self.assertEqual(control, saved)
        self.assertEqual(outputs, self.project(history, [award], control)[0])

    def test_reviewed_observation_markers_require_unique_existing_observation_ids(self):
        initial = self.checkpoint("cp-initial", self.observation())
        for reviewed in (["cp-missing:linear-one"], ["cp-initial:fr-intro"],
                         ["cp-initial:linear-one", "cp-initial:linear-one"], [None], "cp-initial:linear-one"):
            with self.subTest(reviewed=reviewed), self.assertRaises(learning.LearningError) as raised:
                self.project([initial], control={"reviewed_observations": reviewed})
            self.assertEqual(raised.exception.code, "invalid_control")
        with self.assertRaises(learning.LearningError):
            self.project([self.checkpoint("cp-initial")],
                         control={"reviewed_observations": ["cp-initial:linear-one"]})

    def test_reports_escape_untrusted_text_and_are_standalone_without_scripts(self):
        attack = '</text><script>alert("owned")</script><img src=x onerror=alert(1)> & "quote"'
        raw = copy.deepcopy(self.raw)
        raw["skills"][1].update(title=attack, outcome=attack, depth=attack,
                                criteria={"T": attack, "P": attack}, source_refs=["javascript:" + attack])
        skills = learning.validate_skills(raw, self.subjects)
        checkpoint = self.checkpoint("cp-proof", self.observation(evidence=attack))
        award = self.award("a-proof", checkpoint, 2)
        award["reason"] = attack
        outputs, _, progress = self.project([checkpoint], [award], skills=skills)
        ET.fromstring(outputs["reports/progress.svg"])

        class Elements(HTMLParser):
            def __init__(self):
                super().__init__()
                self.elements = []

            def handle_starttag(self, tag, attrs):
                self.elements.append((tag, attrs))

        parser = Elements()
        parser.feed(outputs["reports/progress.html"].decode())
        self.assertFalse({"script", "img", "iframe", "object", "a", "link"} & {tag for tag, _ in parser.elements})
        self.assertFalse(any(name.startswith("on") for _, attrs in parser.elements for name, _ in attrs))
        for path in ("reports/progress.svg", "reports/progress.html"):
            self.assertNotIn(b"<script>", outputs[path])
            self.assertIn(b"&lt;script&gt;", outputs[path])
            self.assertNotIn(b"+-", outputs[path])
        self.assertEqual(progress["skills"]["linear-one"]["title"], attack)


if __name__ == "__main__":
    unittest.main()
