"""A synthetic language learner through the actual runtime and saved outputs."""

import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import test_nu_runtime as fixtures


nu = fixtures.nu
SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "nu_runtime.py"


class LearningJourneyTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="nu-synthetic-journey-")
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.runtime = nu.Runtime(self.root)
        self.runtime.init()
        self.config = {"schema_version": 1, "subjects": [
            {"id": "english", "title": "Разговорный английский — тестовый предмет", "active": True}]}
        self.skills = {"schema_version": 1, "skills": [{
            "id": "en-introduction", "subject": "english", "title": "Кратко представиться",
            "outcome": "Составить короткое представление и ответить на уточнение",
            "depth": "Бытовое знакомство; профессиональные переговоры не входят",
            "criteria": {"T": None, "P": "Самостоятельно выразить имя и интересы понятными фразами"},
            "source_refs": ["Synthetic test curriculum; not an actual learning recommendation"], "active": True,
        }]}
        # A writer publishes registry and criteria together; no request is
        # processed while only half of the new curriculum is present.
        self.put(nu.CONFIG, self.config)
        self.put(nu.SKILLS, self.skills)
        self.runtime.build()

    def put(self, path, value):
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(nu.document(value))

    def read(self, path):
        return json.loads((self.root / path).read_text(encoding="utf-8"))

    def history(self):
        return nu.History((self.root / nu.HISTORY).read_bytes(), self.runtime.subjects())

    def queue(self, request):
        self.put("runtime/inbox/" + request["request_id"] + ".json", request)
        return self.runtime.process(request["request_id"])

    def start(self, identity="start-one"):
        history = self.history()
        return self.queue({
            "schema_version": 1, "request_id": identity, "type": "session_start", "role": "curator",
            "expected_session_id": history.session_id,
            "payload": {"mode": "normal", "explicit_start": True, "source": "Synthetic learner: начать день"},
        })

    @staticmethod
    def observation(kind="new", day="2026-03-01", evidence="Synthetic independent introduction and follow-up answer"):
        return {"skill_id": "en-introduction", "kind": kind, "outcome": "pass", "assistance": "none",
                "evidence": evidence, "observed_on": day}

    def checkpoint(self, identity, observation=None, question=None):
        history = self.history()
        previous = history.latest.get("english")
        payload = {
            "unit": "introduction", "source": "Synthetic lesson; no real learner data",
            "last_student_action": "Synthetic introduction", "result": "Observed a synthetic independent response",
            "next": "Practise a follow-up question", "lesson_state": "in_progress", "confidence": "synthetic evidence",
            "observations": [] if observation is None else [observation],
        }
        if question:
            payload["question_ops"] = [{"op": "add", "id": question,
                                        "text": "How do I answer a follow-up?", "source": "Synthetic learner question"}]
        return {
            "schema_version": 3, "request_id": identity, "type": "checkpoint", "role": "teacher",
            "subject": "english", "expected_session_id": history.session_id,
            "expected_checkpoint_id": previous["id"] if previous else None, "payload": payload,
        }

    @staticmethod
    def award(checkpoint="lesson-one"):
        return {"id": "assessment-intro", "skill_id": "en-introduction", "axis": "P", "level": 2,
                "checkpoint_id": checkpoint, "evidence": LearningJourneyTests.observation()["evidence"],
                "accepted_by": "curator", "accepted_on": "2026-03-01",
                "reason": "Synthetic independent response satisfies the configured practical criterion"}

    def seed_lesson(self):
        self.assertEqual(self.start()["status"], "applied")
        request = self.checkpoint("lesson-one", self.observation(), "q-follow-up")
        self.assertEqual(self.queue(request)["status"], "applied")
        return request

    def test_saved_lesson_resumes_with_questions_review_graph_and_award_snapshot(self):
        self.seed_lesson()
        before_award = self.read("runtime/progress.json")
        self.assertIsNone(before_award["skills"]["en-introduction"]["axes"]["P"]["level"])
        self.assertEqual(self.read("runtime/state.json")["pending_evidence"][0]["id"],
                         "lesson-one:en-introduction")
        self.assertEqual(self.read("runtime/review.json")["records"]["en-introduction"]["due_on"], "2026-03-02")
        pending = {"checkpoint_id": "lesson-one", "skill_id": "en-introduction", "source": "Synthetic /english/ evidence"}
        self.put(nu.CONTROL, {"pending_evidence": [pending], "last_displayed_map": {"award_ids": []}})
        self.runtime.build()
        cues = self.read("runtime/state.json")["pending_evidence"]
        self.assertEqual(len(cues), 1)
        self.assertEqual(cues[0]["source"], pending["source"])
        self.assertEqual(cues[0]["manual_details_ref"]["path"], nu.CONTROL)
        self.put(nu.AWARDS, {"events": [self.award()]})
        self.put(nu.CONTROL, {"pending_evidence": [], "last_displayed_map": {"award_ids": []}})
        self.runtime.build()
        progress = self.read("runtime/progress.json")
        self.assertEqual(self.read("runtime/state.json")["pending_evidence"], [])
        self.assertEqual(progress["skills"]["en-introduction"]["axes"]["P"]["level"], 2)
        self.assertFalse(progress["skills"]["en-introduction"]["axes"]["T"]["applicable"])
        self.assertIn("Кратко представиться", (self.root / "reports/progress.svg").read_text())
        self.assertIn("assessment-intro", progress["display_anchor"]["new_award_ids"])
        self.runtime = nu.Runtime(self.root)
        context = self.runtime.context("english")
        self.assertEqual(context["checkpoint"]["id"], "lesson-one")
        self.assertEqual(self.history().questions.records["q-follow-up"]["status"], "open")
        self.assertEqual(self.read("runtime/receipts/lesson-one.json")["status"], "applied")
        self.assertEqual(self.runtime.review("2026-03-02", "english")["due_count"], 1)
        self.assertEqual(self.start("start-two")["status"], "applied")
        self.assertEqual(self.history().current_session["tp_v4_award_ids_at_open"], ["assessment-intro"])
        # Publishing the next assignment is separate from the start and from showing the map.
        self.assertEqual(self.runtime.context("english")["day_plan"]["status"], "missing")
        step = {"subject": "english", "kind": "RET", "goal": "Follow-up", "stop": "Independent answer"}
        self.put(nu.DAY_PLAN, {"schema_version": 1, "start_request_id": "start-two",
                               "mode": "normal", "assignments": [step]})
        self.runtime.process()
        resumed = nu.Runtime(self.root).context("english")
        self.assertEqual(resumed["day_plan"], {"status": "matched", "assignments": [step]})
        self.assertEqual(resumed["checkpoint"]["id"], "lesson-one")
        self.assertEqual(self.history().questions.records["q-follow-up"]["status"], "open")
        self.assertEqual(self.read("runtime/progress.json")["display_anchor"], progress["display_anchor"])
        self.assertEqual(self.runtime.review("2026-03-02", "english")["due_count"], 1)
        self.runtime.check()

    def test_due_natural_application_advances_once_and_retry_does_not_duplicate_it(self):
        self.seed_lesson()
        request = self.checkpoint("natural-use", self.observation(
            "application", "2026-03-02", "Synthetic application during a different conversation"))
        first = self.queue(request)
        self.assertEqual(first["status"], "applied")
        record = self.read("runtime/review.json")["records"]["en-introduction"]
        self.assertEqual((record["review_stage"], record["interval_days"], record["due_on"]), (1, 3, "2026-03-05"))
        before = (self.root / nu.HISTORY).read_bytes()
        self.assertEqual(self.queue(request), first)
        self.assertEqual((self.root / nu.HISTORY).read_bytes(), before)
        self.assertEqual(self.read("runtime/review.json")["records"]["en-introduction"]["observation_count"], 2)

    def test_replanning_keeps_archived_evidence_and_rejects_relabelled_skill_ids(self):
        self.seed_lesson()
        self.put(nu.AWARDS, {"events": [self.award()]})
        before = (self.root / nu.HISTORY).read_bytes()
        self.config["subjects"][0]["active"] = False
        self.config["subjects"].append({"id": "history", "title": "История", "active": True})
        self.put(nu.CONFIG, self.config)
        self.runtime.build()
        self.assertEqual((self.root / nu.HISTORY).read_bytes(), before)
        self.assertEqual(self.runtime.review("2026-04-01")["due_count"], 0)
        self.assertEqual(self.read("runtime/progress.json")["skills"]["en-introduction"]["axes"]["P"]["level"], 2)
        self.assertIsNone(self.runtime.context("history")["checkpoint"])
        broken = copy.deepcopy(self.skills)
        broken["skills"][0]["id"] = "replacement-skill"
        self.put(nu.SKILLS, broken)
        with self.assertRaises(nu.NuError) as raised:
            self.runtime.build()
        self.assertEqual(raised.exception.code, "unknown_skill")
        self.assertEqual((self.root / nu.HISTORY).read_bytes(), before)

    def test_invalid_observation_and_valid_question_are_rejected_together(self):
        self.start()
        before = (self.root / nu.HISTORY).read_bytes()
        cases = [
            ({"kind": "retrieval"}, "unintroduced_review"),
            ({"observed_on": "2026-02-31"}, "invalid_date"),
            ({"evidence": ""}, "invalid_field"),
            ({"skill_id": "unregistered"}, "unknown_skill"),
        ]
        for index, (changes, code) in enumerate(cases):
            observation = {**self.observation(), **changes}
            request = self.checkpoint("invalid-" + str(index), observation, "q-rejected-" + str(index))
            with self.subTest(changes=changes):
                receipt = self.queue(request)
                self.assertEqual(receipt["status"], "rejected")
                self.assertEqual(receipt["error"]["code"], code)
                self.assertEqual((self.root / nu.HISTORY).read_bytes(), before)
                self.assertEqual(self.history().questions.records, {})
                self.assertEqual(self.read("runtime/review.json")["records"]["en-introduction"]["observation_count"], 0)

    def test_cli_review_uses_explicit_day_without_rewriting_repository(self):
        self.seed_lesson()
        before = {path.relative_to(self.root): path.read_bytes() for path in self.root.rglob("*") if path.is_file()}
        for day, expected in (("2026-03-01", 0), ("2026-03-02", 1)):
            result = subprocess.run([sys.executable, str(SCRIPT), "--root", str(self.root),
                                     "review", "--as-of", day, "--subject", "english"],
                                    text=True, capture_output=True, timeout=20)
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
            self.assertEqual(json.loads(result.stdout)["due_count"], expected)
        after = {path.relative_to(self.root): path.read_bytes() for path in self.root.rglob("*") if path.is_file()}
        self.assertEqual(before, after)

    def test_teacher_cannot_create_first_lesson_before_curator_opens_session(self):
        request = self.checkpoint("without-session", self.observation(), "q-before-start")
        receipt = self.queue(request)
        self.assertEqual(receipt["status"], "rejected")
        self.assertEqual((self.root / nu.HISTORY).read_bytes(), b"")
        self.assertEqual(self.history().questions.records, {})


if __name__ == "__main__":
    unittest.main()
