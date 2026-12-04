"""Deterministic question registry, replayed only from explicit chronology operations.

No prose parsing, teaching judgement, mastery inference, filesystem access or T/P.
The caller supplies canonical subjects and the chronology validation boundary.
"""

from __future__ import annotations

import copy
import re
from typing import Any


MAX_OPS = 20
MAX_QUESTIONS = 10000
CONTEXT_LIMIT = 8
SUMMARY_TEXT = 240
CATEGORIES = ("blocking", "clarification", "curriculum", "optional")
STATUSES = ("open", "deferred", "resolved", "dismissed")
SATISFIED_BASES = ("explained", "learner_confirmed", "demonstrated")
BASES = SATISFIED_BASES + ("withdrawn", "out_of_scope")
SAFE_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,95}\Z")
RESERVED = {"CON", "PRN", "AUX", "NUL",
            *("COM" + str(i) for i in range(1, 10)),
            *("LPT" + str(i) for i in range(1, 10))}
EDIT_FIELDS = {"text", "source", "category", "dependencies", "topic_refs", "resume_when", "return_to"}


class QuestionError(Exception):
    def __init__(self, code: str, message: str = ""):
        super().__init__(message or code)
        self.code = code
        self.message = message or code


def identity(value: Any) -> bool:
    return isinstance(value, str) and bool(SAFE_ID.fullmatch(value)) and value.upper() not in RESERVED


def keys(value: Any, required: set[str], optional: set[str] = frozenset()) -> None:
    if not isinstance(value, dict) or not required <= value.keys():
        raise QuestionError("invalid_question_fields")
    if value.keys() - required - optional:
        raise QuestionError("unsupported_question_fields")


def string(value: Any, name: str, limit: int, nullable: bool = False) -> None:
    if nullable and value is None:
        return
    if (not isinstance(value, str) or not value.strip() or len(value) > limit
            or any(ord(c) < 32 and c not in "\n\r\t" for c in value)):
        raise QuestionError("invalid_question_field", "Invalid or oversized " + name + ".")


def refs(value: Any, ids: bool = False) -> None:
    if not isinstance(value, list) or len(value) > 16:
        raise QuestionError("invalid_question_references")
    for ref in value:
        if ids:
            if not identity(ref):
                raise QuestionError("invalid_question_id")
        else:
            string(ref, "topic_ref", 160)
    if len(value) != len(set(value)):
        raise QuestionError("invalid_question_references")


def fields(value: dict) -> None:
    for name, item in value.items():
        if name in ("text", "source", "summary", "resume_when", "return_to"):
            limit = 1200 if name == "text" else 1000 if name == "return_to" else 2000
            string(item, name, limit, nullable=name in ("resume_when", "return_to"))
        elif name == "category" and item not in CATEGORIES:
            raise QuestionError("invalid_question_category")
        elif name in ("dependencies", "topic_refs"):
            refs(item, ids=name == "dependencies")


def validate_payload(payload: dict, subjects: tuple[str, ...]) -> None:
    if "topic_refs" in payload:
        refs(payload["topic_refs"])
    operations = payload.get("question_ops", [])
    if not isinstance(operations, list) or len(operations) > MAX_OPS:
        raise QuestionError("invalid_question_batch")
    for operation in operations:
        if not isinstance(operation, dict):
            raise QuestionError("invalid_question_fields")
        op = operation.get("op")
        required = {"op", "id"}
        optional: set[str] = set()
        if op == "add":
            required |= {"text", "source"}
            optional = EDIT_FIELDS - {"text", "source"}
        elif op == "update":
            required |= {"expected_version", "changes"}
        elif op == "defer":
            required |= {"expected_version"}
            optional = {"resume_when", "topic_refs"}
        elif op == "resolve":
            required |= {"expected_version", "basis", "source"}
        elif op == "reopen":
            required |= {"expected_version", "source"}
        elif op == "transfer":
            required |= {"expected_version", "to_subject", "source"}
        elif op == "focus":
            required |= {"expected_version"}
        elif op == "explain":
            required |= {"expected_version", "state", "summary", "source"}
        else:
            raise QuestionError("invalid_question_operation")
        keys(operation, required, optional)
        if not identity(operation["id"]):
            raise QuestionError("invalid_question_id")
        if op != "add" and (type(operation["expected_version"]) is not int
                            or operation["expected_version"] < 1):
            raise QuestionError("invalid_question_version")
        fields(operation)
        if op == "update":
            keys(operation["changes"], set(), EDIT_FIELDS)
            if not operation["changes"]:
                raise QuestionError("invalid_question_fields", "An update requires changes.")
            fields(operation["changes"])
        elif op == "resolve" and operation["basis"] not in BASES:
            raise QuestionError("invalid_question_basis")
        elif op == "transfer" and operation["to_subject"] not in subjects:
            raise QuestionError("invalid_question_subject")
        elif op == "explain" and operation["state"] not in ("planned", "shown"):
            raise QuestionError("invalid_explanation_state")


class Registry:
    def __init__(self, subjects: tuple[str, ...]):
        self.subjects = subjects
        self.records: dict[str, dict] = {}
        self.focus: dict[str, str] = {}
        self.topics: dict[str, list[str]] = {}

    @staticmethod
    def question_path(question_id: str) -> str:
        return "runtime/questions/" + question_id + ".json"

    @staticmethod
    def index_path(subject: str) -> str:
        return "runtime/question-index/" + subject + ".json"

    def changed(self, event: dict) -> "Registry":
        """Return a fully validated successor; never mutate this registry on failure."""
        if event.get("type") != "checkpoint" or event.get("runtime_schema_version") not in (2, 3):
            return self
        validate_payload(event, self.subjects)
        if event.get("runtime_updates_checkpoint") is False:
            if event.get("question_ops") or "topic_refs" in event:
                raise QuestionError("historical_question_mutation")
            return self
        if not event.get("question_ops") and "topic_refs" not in event:
            return self
        result = copy.deepcopy(self)
        subject = event["subject"]
        if "topic_refs" in event:
            result.topics[subject] = list(event["topic_refs"])
        for index, operation in enumerate(event.get("question_ops", [])):
            result._operate(subject, operation, {"event_id": event["id"], "seq": event["seq"],
                                                  "operation_index": index})
        result._validate_graph()
        return result

    def _operate(self, subject: str, operation: dict, reference: dict) -> None:
        op, question_id = operation["op"], operation["id"]
        if op == "add":
            if any(key.casefold() == question_id.casefold() for key in self.records):
                raise QuestionError("question_id_collision")
            if len(self.records) >= MAX_QUESTIONS:
                raise QuestionError("question_registry_limit")
            question = {
                "id": question_id, "subject": subject, "origin_subject": subject,
                "text": operation["text"], "source": operation["source"],
                "category": operation.get("category", "clarification"), "status": "open",
                "dependencies": list(operation.get("dependencies", [])),
                "topic_refs": list(operation.get("topic_refs", [])),
                "resume_when": operation.get("resume_when"), "return_to": operation.get("return_to"),
                "version": 1, "explanation": None, "resolution": None,
                "created_at": reference, "updated_at": reference, "transfers": [], "audit": [],
            }
            self.records[question_id] = question
        else:
            question = self.records.get(question_id)
            if question is None:
                raise QuestionError("unknown_question")
            if question["subject"] != subject:
                raise QuestionError("question_owner_mismatch")
            if question["version"] != operation["expected_version"]:
                raise QuestionError("stale_question_version")
            status = question["status"]
            if op in ("update", "resolve", "transfer", "explain") and status not in ("open", "deferred"):
                raise QuestionError("invalid_question_transition")
            if op == "defer" and status != "open":
                raise QuestionError("invalid_question_transition")
            if op == "reopen" and status not in ("deferred", "resolved", "dismissed"):
                raise QuestionError("invalid_question_transition")
            if op == "focus":
                if status != "open":
                    raise QuestionError("invalid_question_transition")
                self.focus[subject] = question_id
                return
            if op == "update":
                if "text" in operation["changes"] and operation["changes"]["text"] != question["text"]:
                    question["explanation"] = None
                question.update(copy.deepcopy(operation["changes"]))
            elif op == "defer":
                question["status"] = "deferred"
                for name in ("resume_when", "topic_refs"):
                    if name in operation:
                        question[name] = copy.deepcopy(operation[name])
            elif op == "resolve":
                basis = operation["basis"]
                if basis == "explained" and (question["explanation"] or {}).get("state") != "shown":
                    raise QuestionError("explanation_not_shown")
                question["status"] = "resolved" if basis in SATISFIED_BASES else "dismissed"
                question["resolution"] = {"basis": basis, "source": operation["source"], **reference}
            elif op == "reopen":
                question.update(status="open", resolution=None, explanation=None)
            elif op == "transfer":
                target = operation["to_subject"]
                if target == subject:
                    raise QuestionError("invalid_question_transfer")
                question["subject"] = target
                question["transfers"].append({"from_subject": subject, "to_subject": target,
                                               "source": operation["source"], **reference})
            elif op == "explain":
                question["explanation"] = {"state": operation["state"], "summary": operation["summary"],
                                            "source": operation["source"], **reference}
            question["version"] += 1
            question["updated_at"] = reference
        if self.focus.get(subject) == question_id and (
                question["status"] != "open" or question["subject"] != subject):
            del self.focus[subject]
        question["audit"].append({**reference, "version": question["version"],
                                   "subject": subject, "operation": copy.deepcopy(operation)})

    def _validate_graph(self) -> None:
        # Iterative DFS avoids recursion limits even with a long valid dependency chain.
        for question in self.records.values():
            if any(ref == question["id"] or ref not in self.records for ref in question["dependencies"]):
                raise QuestionError("invalid_question_dependency")
        colours: dict[str, int] = {}
        for root in self.records:
            if colours.get(root) == 2:
                continue
            stack: list[tuple[str, bool]] = [(root, False)]
            while stack:
                question_id, exiting = stack.pop()
                if exiting:
                    colours[question_id] = 2
                    continue
                colour = colours.get(question_id, 0)
                if colour == 1:
                    raise QuestionError("question_dependency_cycle")
                if colour == 2:
                    continue
                colours[question_id] = 1
                stack.append((question_id, True))
                for dependency in reversed(self.records[question_id]["dependencies"]):
                    stack.append((dependency, False))

    def unsatisfied(self, question: dict) -> list[str]:
        return [ref for ref in question["dependencies"]
                if not (self.records[ref]["status"] == "resolved" and
                        (self.records[ref]["resolution"] or {}).get("basis") in SATISFIED_BASES)]

    def summary(self, question: dict) -> dict:
        unsatisfied = self.unsatisfied(question)
        result = {key: question[key] for key in ("id", "version", "category", "status")}
        result.update(text=question["text"][:SUMMARY_TEXT], text_truncated=len(question["text"]) > SUMMARY_TEXT,
                      path=self.question_path(question["id"]), blocked=bool(unsatisfied),
                      unsatisfied_dependencies=unsatisfied[:4], unsatisfied_dependency_count=len(unsatisfied),
                      dependencies_has_more=len(unsatisfied) > 4,
                      explanation_state=(question["explanation"] or {}).get("state"))
        if question["transfers"]:
            result.update(origin_subject=question["origin_subject"],
                          previous_subject=question["transfers"][-1]["from_subject"])
        return result

    def owned(self, subject: str) -> list[dict]:
        return sorted((q for q in self.records.values() if q["subject"] == subject),
                      key=lambda q: (CATEGORIES.index(q["category"]), q["id"]))

    def outgoing(self, subject: str) -> list[dict]:
        result = []
        for question in sorted(self.records.values(), key=lambda q: q["id"]):
            if question["subject"] != subject and any(t["from_subject"] == subject for t in question["transfers"]):
                result.append({**self.summary(question), "subject": question["subject"]})
        return result

    def counts(self, subject: str) -> dict:
        owned = self.owned(subject)
        result = {status: sum(q["status"] == status for q in owned) for status in STATUSES}
        result.update(total=len(owned), incoming=sum(bool(q["transfers"]) for q in owned),
                      outgoing=len(self.outgoing(subject)))
        return result

    def context(self, subject: str, legacy: dict | None, history_path: str,
                topics: list[str] | None = None) -> dict:
        topic_filter_source = "query" if topics is not None else "recorded"
        if topics is not None:
            refs(topics)
        topics = list(self.topics.get(subject, [])) if topics is None else list(topics)
        owned = self.owned(subject)
        topic_set = set(topics)
        due_ids = {q["id"] for q in owned if q["status"] == "deferred" and q["category"] == "curriculum"
                   and topic_set.intersection(q["topic_refs"])}
        index_path = self.index_path(subject)
        focus = self.records.get(self.focus.get(subject))
        # Keep the active question's bounded return target visible without
        # repeating it across the compact queue or selecting a new focus.
        focus_summary = {**self.summary(focus), "return_to": focus["return_to"]} if focus else None
        result = {"focus": focus_summary, "counts": self.counts(subject),
                  "topic_refs": topics, "topic_filter_source": topic_filter_source,
                  "index_path": index_path, "empty_registry_means_no_gaps": False,
                  "legacy_context": ({"status": "unreviewed_text", "checkpoint_id": legacy["id"],
                                      "history_path": history_path, "seq": legacy["seq"],
                                      "start_line": legacy["seq"], "end_line": legacy["seq"]} if legacy else
                                     {"status": "no_legacy_checkpoint"})}
        collections = {
            "open": [self.summary(q) for q in owned if q["status"] == "open"],
            "due": [self.summary(q) for q in owned if q["id"] in due_ids],
            "deferred": [self.summary(q) for q in owned if q["status"] == "deferred"],
            "outgoing": [q for q in self.outgoing(subject) if q["status"] in ("open", "deferred")],
        }
        for name, values in collections.items():
            result[name] = values[:CONTEXT_LIMIT]
            result[name + "_meta"] = {"total_count": len(values), "shown_count": min(len(values), CONTEXT_LIMIT),
                                      "has_more": len(values) > CONTEXT_LIMIT, "index_path": index_path}
        return result

    def index(self, subject: str) -> dict:
        return {"subject": subject, "focus_id": self.focus.get(subject),
                "topic_refs": self.topics.get(subject, []), "counts": self.counts(subject),
                "questions": [{**self.summary(q), "topic_refs": list(q["topic_refs"]),
                               "resume_when": q["resume_when"], "return_to": q["return_to"]}
                              for q in self.owned(subject)],
                "outgoing": self.outgoing(subject)}
