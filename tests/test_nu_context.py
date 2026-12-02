"""Bounded projections preserve references to complete evidence, never its truth."""

import json
import unittest

import test_nu_runtime as fixtures


nu = fixtures.nu


class ContextTests(unittest.TestCase):
    setUp = fixtures.RuntimeTests.setUp
    put = fixtures.RuntimeTests.put
    write_history = fixtures.RuntimeTests.write_history
    request = fixtures.RuntimeTests.request
    queue = fixtures.RuntimeTests.queue

    def test_long_checkpoint_is_addressable_without_loading_all_prose(self):
        request = self.request("long-checkpoint")
        request["payload"]["result"] = "Synthetic result. " * 200
        request["payload"]["evidence"] = ["Synthetic evidence. " * 70] * 8
        self.queue(request)
        self.assertEqual(self.runtime.process("long-checkpoint")["status"], "applied")
        context = self.runtime.context("Python")["checkpoint"]
        self.assertLessEqual(len(context["result"]), 901)
        self.assertEqual(len(context["evidence"]), 4)
        self.assertEqual(set(context["details_ref"]["shortened_fields"]), {"result", "evidence"})
        complete = nu.History((self.root / nu.HISTORY).read_bytes(), self.runtime.subjects()).events[-1]
        self.assertEqual(complete["result"], request["payload"]["result"])
        self.assertEqual(complete["evidence"], request["payload"]["evidence"])

    def test_unpaired_surrogate_is_rejected_without_poisoning_history(self):
        request = self.request("invalid-unicode")
        request["payload"]["result"] = "\ud800"
        path = self.root / "runtime/inbox/invalid-unicode.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(request, ensure_ascii=True), encoding="utf-8")
        before = (self.root / nu.HISTORY).read_bytes()
        receipt = self.runtime.process("invalid-unicode")
        self.assertEqual(receipt["status"], "rejected")
        self.assertEqual(receipt["error"]["code"], "invalid_json")
        self.assertEqual((self.root / nu.HISTORY).read_bytes(), before)

    def test_subject_name_must_fit_portable_filename(self):
        self.assertFalse(nu.subject_id("語" * 96))
        self.assertTrue(nu.subject_id("История"))


if __name__ == "__main__":
    unittest.main()
