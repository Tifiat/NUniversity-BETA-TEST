"""A plan belongs to one confirmed start. Its absence cannot block learning."""

import unittest

import test_nu_runtime as fixtures


nu = fixtures.nu
FIRST, SECOND, OTHER = fixtures.FIXTURE_SUBJECTS[:3]
STEP = {"subject": FIRST, "kind": "NEW", "goal": "First task", "stop": "First criterion"}
PLAN = {"schema_version": 1, "start_request_id": "start-2", "mode": "normal",
        "assignments": [STEP]}


class DayPlanTests(unittest.TestCase):
    setUp = fixtures.RuntimeTests.setUp
    put = fixtures.RuntimeTests.put
    write_history = fixtures.RuntimeTests.write_history
    request = fixtures.RuntimeTests.request
    start = fixtures.RuntimeTests.start
    queue = fixtures.RuntimeTests.queue

    def apply(self, request):
        self.queue(request)
        receipt = self.runtime.process(request["request_id"])
        self.assertEqual(receipt["status"], "applied")
        return receipt

    def assert_hidden(self, status):
        outputs = self.runtime.projections()
        for path in ("runtime/state.json", f"runtime/subjects/{FIRST}.json"):
            plan = nu.parse_json(outputs[path])["day_plan"]
            self.assertEqual(plan["status"], status)
            self.assertNotIn("assignments", plan)

    def test_no_session_missing_plan_and_fast(self):
        self.write_history([], trailing=False)
        self.assert_hidden("no_session")
        self.apply(self.start("start-1", session=None))
        self.assert_hidden("missing")
        self.put(nu.DAY_PLAN, PLAN)
        self.apply(self.start("fast", mode="fast"))
        self.assert_hidden("not_required")

    def test_confirmed_plan_is_scoped_and_changes_without_a_second_start(self):
        other = dict(STEP, subject=SECOND, kind="RET", goal="Second task", stop="Second criterion")
        path = self.put(nu.DAY_PLAN, dict(PLAN, assignments=[STEP, other]))
        self.apply(self.start("start-2"))
        state = nu.parse_json((self.root / "runtime/state.json").read_bytes())
        self.assertEqual(state["day_plan"]["status"], "matched")
        self.assertEqual(state["day_plan"]["assignments"], [STEP, other])
        self.assertEqual(state["sources"]["day_plan"]["sha256"], nu.digest(path.read_bytes()))
        for subject, expected in ((FIRST, [STEP]), (SECOND, [other]), (OTHER, [])):
            plan = self.runtime.context(subject)["day_plan"]
            self.assertEqual(plan["status"], "matched")
            self.assertEqual(plan["assignments"], expected)

        before = (self.root / nu.HISTORY).read_bytes()
        self.put(nu.DAY_PLAN, PLAN)
        with self.assertRaises(nu.NuError) as stale:
            self.runtime.check()
        self.assertEqual(stale.exception.code, "stale_projection")
        self.assertNotEqual(self.runtime.build()["source_digest"], state["source_digest"])
        self.assertEqual(self.runtime.context(SECOND)["day_plan"]["assignments"], [])
        self.assertEqual((self.root / nu.HISTORY).read_bytes(), before)

    def test_new_start_and_mode_change_never_reuse_an_old_assignment(self):
        self.put(nu.DAY_PLAN, PLAN)
        self.apply(self.start("start-2"))
        self.apply(self.start("start-3", session="S0002"))
        self.assert_hidden("mismatch")
        self.apply(self.start("start-4", mode="short", session="S0003"))
        self.put(nu.DAY_PLAN, dict(PLAN, start_request_id="start-4"))
        self.assert_hidden("mismatch")
        self.put(nu.DAY_PLAN, dict(PLAN, start_request_id="start-4", mode="short"))
        self.assertEqual(self.runtime.context(FIRST)["day_plan"]["status"], "matched")

    def test_history_alone_cannot_replace_the_actual_receipt(self):
        self.put(nu.DAY_PLAN, PLAN)
        receipt = self.apply(self.start("start-2"))
        path = self.runtime.receipt_path("start-2")
        (self.root / path).unlink()
        self.assert_hidden("unconfirmed")
        for key, value in (("status", "pending"), ("event_id", "other"), ("request_id", "other"),
                           ("seq", 1), ("session_id", "S0001"), ("request_sha256", "0" * 64)):
            with self.subTest(field=key):
                self.put(path, {**receipt, key: value})
                self.assert_hidden("unconfirmed")
        self.put(path, receipt)
        self.queue(self.start("start-2", mode="short"))  # Same ID, different request hash.
        self.assert_hidden("unconfirmed")

    def test_invalid_plan_does_not_block_start_or_checkpoint(self):
        path = self.put(nu.DAY_PLAN, PLAN)
        path.write_bytes(b"{")
        self.apply(self.start("start-2"))
        self.assert_hidden("invalid")
        self.apply(self.request("next-step", session="S0002"))
        self.assert_hidden("invalid")
        config = self.runtime.configuration()
        config["subjects"][1]["active"] = False
        self.put(nu.CONFIG, config)
        for rows in ([], [STEP, STEP], [dict(STEP, subject="unregistered")], [dict(STEP, subject=SECOND)],
                     [dict(STEP, subject=[])], [dict(STEP, kind="?")], [dict(STEP, stop=" ")]):
            with self.subTest(rows=rows):
                self.put(nu.DAY_PLAN, dict(PLAN, assignments=rows))
                self.assert_hidden("invalid")

    def test_plan_cannot_be_a_symlink(self):
        self.apply(self.start("start-2"))
        target = self.put("other-plan.json", PLAN)
        try:
            (self.root / nu.DAY_PLAN).symlink_to(target)
        except (NotImplementedError, OSError) as exc:
            self.skipTest(f"Symlinks unavailable: {exc}")
        self.assert_hidden("invalid")


if __name__ == "__main__":
    unittest.main()
