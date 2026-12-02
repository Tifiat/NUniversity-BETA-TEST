"""Transition regressions for existing learners and incomplete repositories."""

import copy
import json
import unittest

import test_nu_config as clean


nu = clean.nu


class TransitionRegressions(unittest.TestCase):
    setUp = clean.ConfigurationTests.setUp
    put = clean.ConfigurationTests.put
    config = clean.ConfigurationTests.config
    row = staticmethod(clean.ConfigurationTests.row)
    queue = clean.ConfigurationTests.queue
    start = staticmethod(clean.ConfigurationTests.start)
    checkpoint = staticmethod(clean.ConfigurationTests.checkpoint)
    history = clean.ConfigurationTests.history

    def test_multiple_subject_additions_preserve_each_earlier_session_snapshot(self):
        self.config(self.row("History"))
        self.queue(self.start("one"))
        self.config(self.row("History"), self.row("English"), self.row("Physics"))
        self.queue(self.checkpoint("physics-point", "Physics"))
        self.queue(self.start("two", "S0001"))
        self.config(self.row("History", False), self.row("English"), self.row("Physics"), self.row("Art"))
        request = self.checkpoint("art-point", "Art")
        request["expected_session_id"] = "S0002"
        self.queue(request)
        self.queue(self.start("three", "S0002"))
        history = self.history()
        self.assertEqual(history.sessions["S0001"]["last_checkpoint_seq_by_subject"], {"History": None})
        self.assertEqual(history.sessions["S0002"]["last_checkpoint_seq_by_subject"],
                         {"History": None, "English": None, "Physics": 2})
        self.assertEqual(history.sessions["S0003"]["last_checkpoint_seq_by_subject"],
                         {"History": None, "English": None, "Physics": 2, "Art": 4})
        self.assertFalse(self.runtime.context("History")["subject_active"])
        self.runtime.check()

    def test_old_question_transfer_survives_retirement_but_fast_lesson_rejects_it(self):
        self.config(self.row("English"), self.row("History"))
        self.queue(self.start("one"))
        request = self.checkpoint("question-transfer", "English", schema=3)
        request["payload"]["question_ops"] = [
            {"op": "add", "id": "q-origin", "text": "Synthetic question?", "source": "Synthetic learner"},
            {"op": "transfer", "id": "q-origin", "expected_version": 1,
             "to_subject": "History", "source": "Synthetic curriculum routing"},
        ]
        self.assertEqual(self.queue(request)["status"], "applied")
        self.config(self.row("English"), self.row("History", False))
        self.runtime.build()
        self.assertEqual(self.history().questions.records["q-origin"]["subject"], "History")
        before = (self.root / nu.HISTORY).read_bytes()
        fast = self.start("inactive-fast", "S0001")
        fast["payload"].update(mode="fast", fast_subjects=["History"])
        receipt = self.queue(fast)
        self.assertEqual(receipt["status"], "rejected")
        self.assertEqual(receipt["error"]["code"], "inactive_subject")
        self.assertEqual((self.root / nu.HISTORY).read_bytes(), before)
        self.assertEqual(self.history().session_id, "S0001")
        self.runtime.check()

    def test_malformed_schema_three_does_not_append_partial_checkpoint_or_question(self):
        self.config(self.row("History"))
        self.queue(self.start("one"))
        before = (self.root / nu.HISTORY).read_bytes()
        for index, value in enumerate(("not-a-list", ["not-an-observation"])):
            request = self.checkpoint("malformed-" + str(index), "History", schema=3)
            request["payload"]["observations"] = value
            request["payload"]["question_ops"] = [{
                "op": "add", "id": "q-must-not-exist", "text": "Synthetic question", "source": "Synthetic message"}]
            result = self.queue(request)
            self.assertEqual(result["status"], "rejected")
            self.assertEqual((self.root / nu.HISTORY).read_bytes(), before)
            self.assertEqual(self.history().questions.records, {})

    def test_init_refuses_missing_awards_or_control_after_learning_has_started(self):
        self.config(self.row("History"))
        self.queue(self.start("one"))
        before = (self.root / nu.HISTORY).read_bytes()
        for relative in (nu.AWARDS, nu.CONTROL):
            path = self.root / relative
            contents = path.read_bytes()
            path.unlink()
            with self.subTest(path=relative), self.assertRaises(nu.NuError):
                self.runtime.init()
            self.assertFalse(path.exists(), "Initialization must not silently replace missing authoritative data")
            self.assertEqual((self.root / nu.HISTORY).read_bytes(), before)
            path.write_bytes(contents)

    def test_init_refuses_to_replace_missing_history_when_receipt_proves_prior_use(self):
        self.config(self.row("History"))
        self.queue(self.start("one"))
        receipt_path = self.root / "runtime/receipts/one.json"
        before = receipt_path.read_bytes()
        (self.root / nu.HISTORY).unlink()
        with self.assertRaises(nu.NuError):
            self.runtime.init()
        self.assertFalse((self.root / nu.HISTORY).exists())
        self.assertEqual(receipt_path.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
