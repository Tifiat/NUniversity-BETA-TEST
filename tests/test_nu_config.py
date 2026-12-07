"""Clean-start and evolving-curriculum contracts; no real learner data."""

import copy
import json
from pathlib import Path
import tempfile
import unittest

import test_nu_runtime as fixtures


nu = fixtures.nu


class ConfigurationTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="nu-clean-start-")
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.runtime = nu.Runtime(self.root)
        self.runtime.init()

    def put(self, path, value):
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(nu.document(value))

    def config(self, *rows):
        self.put(nu.CONFIG, {"schema_version": 1, "subjects": list(rows)})

    @staticmethod
    def row(identity, active=True):
        return {"id": identity, "title": "Synthetic " + identity, "active": active}

    def queue(self, request):
        self.put("runtime/inbox/" + request["request_id"] + ".json", request)
        return self.runtime.process(request["request_id"])

    @staticmethod
    def start(identity, previous=None):
        return {
            "schema_version": 1, "request_id": identity, "type": "session_start",
            "role": "curator", "expected_session_id": previous,
            "payload": {"mode": "normal", "explicit_start": True, "source": "Synthetic explicit start"},
        }

    @staticmethod
    def checkpoint(identity, subject, schema=1):
        return {
            "schema_version": schema, "request_id": identity, "type": "checkpoint", "role": "teacher",
            "subject": subject, "expected_session_id": "S0001", "expected_checkpoint_id": None,
            "payload": {"unit": "fixture", "source": "Synthetic learner response",
                        "last_student_action": "Synthetic fixture", "result": "Fixture only",
                        "next": None, "lesson_state": "in_progress", "confidence": "synthetic"},
        }

    def history(self):
        return nu.History((self.root / nu.HISTORY).read_bytes(), self.runtime.subjects())

    def test_empty_init_is_idempotent_and_does_not_invent_subjects_or_progress(self):
        paths = (nu.CONFIG, nu.HISTORY, nu.AWARDS, nu.CONTROL)
        before = {path: (self.root / path).read_bytes() for path in paths}
        result = self.runtime.init()
        self.assertEqual(result["created"], [])
        self.assertEqual(result["last_seq"], 0)
        self.assertEqual(self.runtime.subjects(), ())
        state = json.loads((self.root / "runtime/state.json").read_text())
        self.assertEqual(state["subjects"], {})
        self.assertIsNone(state["current_session"])
        self.assertEqual(before, {path: (self.root / path).read_bytes() for path in paths})
        self.runtime.check()

    def test_reference_pack_and_activation_do_not_create_learner_notes_or_progress(self):
        author_note = self.root / "presets/tifiat/notes/Python.md"
        author_note.parent.mkdir(parents=True)
        author_note.write_text("# Author material", encoding="utf-8")
        learner_note = self.root / "05_Конспекты/Python.md"
        learner_note.parent.mkdir(exist_ok=True)
        learner_note.write_text("# Learner material", encoding="utf-8")
        for preset in (None, "tifiat"):
            with self.subTest(preset=preset):
                self.put("learner/onboarding.json", {"route_preset": preset})
                self.runtime.build()
                index = json.loads((self.root / "runtime/notes-index.json").read_bytes())
                self.assertEqual([row["path"] for row in index["notes"]], ["05_Конспекты/Python.md"])
                self.assertEqual(index["notes"][0]["sha256"], nu.digest(learner_note.read_bytes()))
                self.assertEqual(self.runtime.subjects(), ())
                self.assertEqual(self.history().events, [])
                self.assertEqual(json.loads((self.root / nu.AWARDS).read_bytes())["events"], [])

    def test_new_subject_after_session_does_not_invalidate_historical_snapshot(self):
        self.config(self.row("История"))
        first = self.queue(self.start("start-one"))
        self.assertEqual(first["status"], "applied")
        before = (self.root / nu.HISTORY).read_bytes()
        self.config(self.row("История"), self.row("English"))
        self.runtime.build()
        self.assertEqual((self.root / nu.HISTORY).read_bytes(), before)
        self.assertIsNone(self.runtime.context("English")["checkpoint"])
        self.assertEqual(self.queue(self.checkpoint("english-point", "English"))["status"], "applied")
        self.assertEqual(self.queue(self.start("start-two", "S0001"))["status"], "applied")
        event = self.history().events[-1]
        self.assertEqual(event["subject_ids_at_open"], ["История", "English"])
        self.assertEqual(event["last_checkpoint_seq_by_subject"], {"История": None, "English": 2})
        self.runtime.check()

    def test_legacy_snapshot_without_registry_marker_allows_later_addition(self):
        self.config(self.row("Art"))
        self.queue(self.start("legacy-shape"))
        event = self.history().events[0]
        event.pop("subject_ids_at_open")
        (self.root / nu.HISTORY).write_bytes(nu.canonical(event) + b"\n")
        self.config(self.row("Art"), self.row("Biology"))
        self.runtime.build()
        self.assertEqual(len(self.history().events), 1)

    def test_retirement_keeps_history_and_blocks_new_teacher_checkpoint(self):
        self.config(self.row("History"))
        self.queue(self.start("first"))
        self.config(self.row("History", active=False))
        self.runtime.build()
        self.assertFalse(self.runtime.context("History")["subject_active"])
        result = self.queue(self.checkpoint("retired-point", "History"))
        self.assertEqual(result["error"]["code"], "inactive_subject")
        self.assertEqual(len(self.history().events), 1)
        self.config()
        with self.assertRaises(nu.NuError) as caught:
            self.runtime.build()
        self.assertEqual(caught.exception.code, "invalid_history")

    def test_snapshot_cannot_drop_or_change_recorded_subjects(self):
        self.config(self.row("Physics"), self.row("Chemistry"))
        self.queue(self.start("one"))
        self.queue(self.start("two", "S0001"))
        original = self.history().events
        for mutation in ("wrong_value", "drop_snapshot", "drop_both"):
            rows = copy.deepcopy(original)
            if mutation == "wrong_value":
                rows[-1]["last_checkpoint_seq_by_subject"]["Physics"] = 42
            else:
                rows[-1]["last_checkpoint_seq_by_subject"].pop("Chemistry")
                if mutation == "drop_both":
                    rows[-1]["subject_ids_at_open"].remove("Chemistry")
            with self.subTest(mutation=mutation), self.assertRaises(nu.NuError):
                nu.History(b"\n".join(nu.canonical(row) for row in rows), self.runtime.subjects())

    def test_config_rejects_case_collisions_paths_and_invalid_flags(self):
        invalid = [
            [self.row("Math"), self.row("math")],
            [self.row("../Math")], [self.row("CON")], [self.row("x/y")],
            [dict(self.row("Math"), active="false")],
        ]
        for rows in invalid:
            self.config(*rows)
            with self.subTest(rows=rows), self.assertRaises(nu.NuError):
                self.runtime.build()

    def test_init_does_not_repair_or_reset_corrupt_inputs(self):
        (self.root / nu.HISTORY).write_text("not-json\n")
        (self.root / nu.AWARDS).unlink()
        with self.assertRaises(nu.NuError):
            self.runtime.init()
        self.assertEqual((self.root / nu.HISTORY).read_text(), "not-json\n")
        self.assertFalse((self.root / nu.AWARDS).exists())

    def test_init_cannot_guess_deleted_configuration_for_existing_history(self):
        self.config(self.row("Math"))
        self.queue(self.start("first"))
        (self.root / nu.CONFIG).unlink()
        with self.assertRaises(nu.NuError) as caught:
            self.runtime.init()
        self.assertEqual(caught.exception.code, "missing_configuration")
        self.assertFalse((self.root / nu.CONFIG).exists())

    def test_schema_three_keeps_question_operations_and_observation_pointer(self):
        self.config(self.row("History"))
        self.queue(self.start("first"))
        request = self.checkpoint("with-question", "History", schema=3)
        request["payload"]["observations"] = []
        request["payload"]["question_ops"] = [{
            "op": "add", "id": "q-period", "text": "Synthetic question?", "source": "Synthetic message"}]
        result = self.queue(request)
        self.assertEqual(result["status"], "applied")
        context = self.runtime.context("History")
        self.assertNotIn("observations", context["checkpoint"])
        self.assertEqual(context["checkpoint"]["observations_ref"]["count"], 0)
        self.assertNotIn("question_ops", context["checkpoint"])
        self.assertEqual(self.history().questions.records["q-period"]["status"], "open")
        self.runtime.check()


if __name__ == "__main__":
    unittest.main()
