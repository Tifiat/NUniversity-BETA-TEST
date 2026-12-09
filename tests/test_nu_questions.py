"""Question lifecycle and replay guarantees, using synthetic temporary lessons."""

import copy
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import unittest
from unittest import mock


# Reuse only fixture helpers, not the base test class (which would repeat tests).
sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_nu_runtime as fixtures

nu = fixtures.nu
REPO = Path(__file__).resolve().parents[1]


class QuestionTests(unittest.TestCase):
    setUp = fixtures.RuntimeTests.setUp
    put = fixtures.RuntimeTests.put
    write_history = fixtures.RuntimeTests.write_history
    history = fixtures.RuntimeTests.history
    queue = fixtures.RuntimeTests.queue

    def request(self, identity, *, subject="Python", ops=None, topics=None, schema=2):
        history = self.history()
        current = history.latest.get(subject)
        request = fixtures.RuntimeTests.request(
            self, identity, subject=subject,
            expected_cp=current["id"] if current else None, session=history.session_id,
        )
        request["schema_version"] = schema
        if ops is not None:
            request["payload"]["question_ops"] = ops
        if topics is not None:
            request["payload"]["topic_refs"] = topics
        return request

    def apply(self, identity, **arguments):
        request = self.request(identity, **arguments)
        self.queue(request)
        receipt = self.runtime.process(identity)
        self.assertEqual(receipt["status"], "applied", receipt)
        return receipt

    @staticmethod
    def add(identity, **fields):
        return {"op": "add", "id": identity, "text": "Synthetic question " + identity,
                "source": "Synthetic learner question; no real learning", **fields}

    def question(self, identity):
        return json.loads((self.root / "runtime/questions" / (identity + ".json")).read_bytes())

    def index(self, subject="Python"):
        return json.loads((self.root / "runtime/question-index" / (subject + ".json")).read_bytes())

    def context(self, subject="Python", topics=None):
        return self.runtime.context(subject, topics=topics)["questions"]

    def semantic_questions(self):
        return self.history().questions.records

    def assert_rejected_unchanged(self, request):
        before = (self.root / nu.HISTORY).read_bytes()
        questions = copy.deepcopy(self.semantic_questions())
        self.queue(request)
        receipt = self.runtime.process(request["request_id"])
        self.assertEqual(receipt["status"], "rejected", receipt)
        self.assertEqual((self.root / nu.HISTORY).read_bytes(), before)
        self.assertEqual(self.semantic_questions(), questions)
        self.runtime.check()
        return receipt

    def test_unrelated_checkpoints_and_new_session_preserve_questions_and_focus(self):
        return_to = ("Resume the original synthetic exercise. " + "Synthetic context. " * 64)[:1000]
        self.apply("register", ops=[
            self.add("q-current", return_to=return_to),
            self.add("q-future", category="curriculum", topic_refs=["transactions"]),
            {"op": "defer", "id": "q-future", "expected_version": 1,
             "resume_when": "When the transactions topic is selected"},
            self.add("q-interest", category="optional"),
            {"op": "defer", "id": "q-interest", "expected_version": 1},
            {"op": "focus", "id": "q-current", "expected_version": 1},
        ])
        self.assertEqual(self.context()["focus"]["return_to"], return_to)
        self.apply("mechanism-shown", ops=[{
            "op": "explain", "id": "q-current", "expected_version": 1,
            "state": "shown", "summary": "The current mechanism was explained",
            "source": "synthetic-teacher-reply",
        }])
        questions = copy.deepcopy(self.semantic_questions())
        self.apply("unrelated-v1-practice", schema=1)
        self.apply("unrelated-v2-practice", ops=[])
        start = fixtures.RuntimeTests.start(self, "next-session")
        self.queue(start)
        self.assertEqual(self.runtime.process("next-session")["status"], "applied")
        self.apply("resumed-other-block")
        self.assertEqual(self.semantic_questions(), questions)
        self.assertEqual(self.context()["focus"]["id"], "q-current")
        self.assertEqual(self.context()["focus"]["return_to"], return_to)
        self.assertEqual(self.question("q-current")["version"], 2)  # only explain edited content
        for collection in ("open", "due", "deferred", "outgoing"):
            self.assertTrue(all("return_to" not in row for row in self.context()[collection]))
        self.assertLess(len(nu.canonical(self.runtime.context("Python"))), 24000)
        self.assertEqual(self.context("SQL_и_базы_данных")["counts"]["total"], 0)

    def test_nested_blocker_returns_to_parent_then_already_assigned_task_after_restart(self):
        task = "[Разбор] дождаться ответа ученика на уже заданный вопрос"
        parent = "[Вопросы] q-parent: закончить объяснение первого условия"
        child = "[Вопросы] q-child: отделить строку от группы"

        def checkpoint(identity, next_step, operations):
            request = self.request(identity, ops=operations)
            request["payload"]["next"] = next_step
            self.queue(request)
            self.assertEqual(self.runtime.process(identity)["status"], "applied")
            self.runtime = nu.Runtime(self.root)
            return self.runtime.context("Python")

        context = checkpoint("await-answer", task, [])
        context = checkpoint("open-parent", parent, [
            self.add("q-parent", return_to=context["checkpoint"]["next"]),
            {"op": "focus", "id": "q-parent", "expected_version": 1},
            self.add("q-later", category="curriculum"),
            {"op": "defer", "id": "q-later", "expected_version": 1, "resume_when": "A later lesson"},
        ])
        context = checkpoint("open-child", child, [
            self.add("q-child", category="blocking", return_to=context["checkpoint"]["next"]),
            {"op": "update", "id": "q-parent", "expected_version": 1,
             "changes": {"dependencies": ["q-child"]}},
            {"op": "focus", "id": "q-child", "expected_version": 1},
        ])
        focus = context["questions"]["focus"]
        self.assertEqual((focus["id"], focus["return_to"]), ("q-child", parent))
        self.assertEqual(context["checkpoint"]["next"], child)
        self.assertEqual(self.question("q-parent")["dependencies"], ["q-child"])

        context = checkpoint("return-to-parent", focus["return_to"], [
            {"op": "resolve", "id": "q-child", "expected_version": 1,
             "basis": "learner_confirmed", "source": "The learner answered the child question"},
            {"op": "focus", "id": "q-parent", "expected_version": 2},
        ])
        focus = context["questions"]["focus"]
        self.assertEqual((focus["id"], focus["return_to"]), ("q-parent", task))
        self.assertEqual(context["checkpoint"]["next"], parent)
        self.assertEqual(focus["unsatisfied_dependencies"], [])

        context = checkpoint("return-to-task", focus["return_to"], [
            {"op": "resolve", "id": "q-parent", "expected_version": 2,
             "basis": "learner_confirmed", "source": "The learner answered the parent question"},
        ])
        self.assertIsNone(context["questions"]["focus"])
        self.assertEqual(context["checkpoint"]["next"], task)
        self.assertEqual([row["id"] for row in context["questions"]["deferred"]], ["q-later"])

    def test_explanation_closure_reopen_and_recovery_do_not_claim_mastery(self):
        scores = {path: (self.root / path).read_bytes() for path in (nu.AWARDS, nu.CONTROL)}
        return_to = "Resume the original synthetic exercise after this explanation"
        self.apply("question-added", ops=[
            self.add("q-life", return_to=return_to),
            self.add("q-neighbor", category="optional"),
            {"op": "focus", "id": "q-life", "expected_version": 1},
        ])
        self.apply("answer-planned", ops=[{
            "op": "explain", "id": "q-life", "expected_version": 1,
            "state": "planned", "summary": "An answer is only planned", "source": "draft-1",
        }])
        self.assertEqual(self.question("q-life")["status"], "open")
        self.assert_rejected_unchanged(self.request("not-yet-shown", ops=[{
            "op": "resolve", "id": "q-life", "expected_version": 2,
            "basis": "explained", "source": "draft-1",
        }]))
        self.apply("answer-shown", ops=[{
            "op": "explain", "id": "q-life", "expected_version": 2,
            "state": "shown", "summary": "An explicit answer was shown", "source": "teacher-reply-1",
        }])
        self.assertEqual(self.question("q-life")["status"], "open")
        self.assertEqual(self.context()["focus"]["return_to"], return_to)
        close = self.request("question-closed", ops=[{
            "op": "resolve", "id": "q-life", "expected_version": 3,
            "basis": "explained", "source": "teacher-reply-1",
        }])
        close["payload"]["next"] = "Perform the next explicit step of the original synthetic exercise"
        self.queue(close)
        self.assertEqual(self.runtime.process("question-closed")["status"], "applied")
        context = self.runtime.context("Python")
        self.assertEqual(self.question("q-life")["version"], 4)
        self.assertIsNone(context["questions"]["focus"])
        self.assertEqual(context["checkpoint"]["next"], close["payload"]["next"])
        self.assertEqual([row["id"] for row in context["questions"]["open"]], ["q-neighbor"])
        self.assertEqual(self.question("q-neighbor")["version"], 1)
        self.assertEqual(self.question("q-life")["return_to"], return_to)
        archived = next(row for row in self.index()["questions"] if row["id"] == "q-life")
        self.assertEqual((archived["status"], archived["return_to"]), ("resolved", return_to))

        request = self.request("misunderstanding-returned", ops=[{
            "op": "reopen", "id": "q-life", "expected_version": 4, "source": "learner-reply-2",
        }])
        self.queue(request)
        original_write = self.runtime.files.write

        def interrupted(relative, data, expected=None):
            if relative == "runtime/questions/q-life.json":
                raise OSError("Synthetic interruption before question projection")
            return original_write(relative, data, expected)

        with mock.patch.object(self.runtime.files, "write", side_effect=interrupted):
            with self.assertRaises(OSError):
                self.runtime.process()
        history = (self.root / nu.HISTORY).read_bytes()
        for _ in range(2):
            self.assertEqual(self.runtime.process(request["request_id"])["status"], "applied")
            self.assertEqual((self.root / nu.HISTORY).read_bytes(), history)
        reopened = self.question("q-life")
        self.assertEqual((reopened["id"], reopened["status"], reopened["version"]), ("q-life", "open", 5))
        self.assertIsNone(reopened["explanation"])
        self.assertIsNone(reopened["resolution"])
        self.assertTrue(any(entry["operation"]["op"] == "resolve" for entry in reopened["audit"]))
        shutil.rmtree(self.root / "runtime/questions")
        shutil.rmtree(self.root / "runtime/question-index")
        nu.Runtime(self.root).build()
        self.assertEqual(self.question("q-life"), reopened)
        self.assertEqual({path: (self.root / path).read_bytes() for path in scores}, scores)
        self.runtime.check()

    def test_invalid_batches_are_atomic_including_versions_and_dependency_graph(self):
        self.apply("seed-graph", ops=[self.add("q-a"), self.add("q-b")])
        edit = {"op": "update", "id": "q-a", "expected_version": 1, "changes": {"text": "Must roll back"}}
        cases = {
            "unknown-op": [edit, {"op": "erase", "id": "q-b", "expected_version": 1}],
            "stale-version": [edit, {"op": "update", "id": "q-b", "expected_version": 2,
                                     "changes": {"text": "Stale proposal"}}],
            "missing-link": [edit, {"op": "update", "id": "q-b", "expected_version": 1,
                                    "changes": {"dependencies": ["q-missing"]}}],
            "cycle": [{"op": "update", "id": "q-a", "expected_version": 1,
                       "changes": {"dependencies": ["q-b"]}},
                      {"op": "update", "id": "q-b", "expected_version": 1,
                       "changes": {"dependencies": ["q-a"]}}],
            "case-collision": [edit, self.add("Q-A")],
            "unsafe-path": [edit, self.add("../outside")],
        }
        for name, operations in cases.items():
            with self.subTest(name=name):
                self.assert_rejected_unchanged(self.request("reject-" + name, ops=operations))
        # Valid forward references are accepted, unlike a missing prerequisite.
        self.apply("forward-reference", ops=[
            self.add("q-dependent", dependencies=["q-new-base"]), self.add("q-new-base"),
        ])
        self.assertEqual(self.question("q-dependent")["dependencies"], ["q-new-base"])

    def test_topic_trigger_is_a_read_filter_not_resolution_or_optional_obligation(self):
        operations = []
        for identity, category in (("q-curriculum", "curriculum"), ("q-optional", "optional"),
                                   ("q-clarification", "clarification")):
            operations.extend([self.add(identity, category=category, topic_refs=["transactions"]),
                               {"op": "defer", "id": identity, "expected_version": 1,
                                "resume_when": "A human-readable condition, not a command"}])
        self.apply("defer-questions", ops=operations)
        before = {str(path.relative_to(self.root)): path.read_bytes()
                  for path in (self.root / "runtime").rglob("*.json")}
        history = (self.root / nu.HISTORY).read_bytes()
        selected = self.context(topics=["transactions"])
        self.assertEqual([item["id"] for item in selected["due"]], ["q-curriculum"])
        self.assertIsNone(selected["focus"])
        self.assertEqual((self.root / nu.HISTORY).read_bytes(), history)
        self.assertEqual({str(path.relative_to(self.root)): path.read_bytes()
                          for path in (self.root / "runtime").rglob("*.json")}, before)
        self.assertEqual(self.context()["due"], [])
        self.apply("current-topic", topics=["transactions"])
        self.apply("ordinary-topic-continuation")
        self.assertEqual([item["id"] for item in self.context()["due"]], ["q-curriculum"])
        for identity in ("q-curriculum", "q-optional", "q-clarification"):
            self.assertEqual((self.question(identity)["status"], self.question(identity)["version"]), ("deferred", 2))
        self.apply("clear-topic-filter", topics=[])
        self.assertEqual(self.context()["due"], [])

    def test_transfer_preserves_deferred_state_and_does_not_create_foreign_checkpoint(self):
        target = "SQL_и_базы_данных"
        self.apply("transfer-seed", ops=[
            self.add("q-deferred", category="optional", return_to="Original synthetic task"),
            {"op": "defer", "id": "q-deferred", "expected_version": 1, "resume_when": "Only on request"},
            self.add("q-focused"), {"op": "focus", "id": "q-focused", "expected_version": 1},
        ])
        self.apply("target-has-own-task", subject=target, ops=[
            self.add("q-target-task", dependencies=["q-deferred"]),
        ])
        self.assertEqual(self.context(target)["open"][0]["unsatisfied_dependencies"], ["q-deferred"])
        self.apply("transfer-owner", ops=[
            {"op": "transfer", "id": "q-deferred", "expected_version": 2,
             "to_subject": target, "source": "Explicit ownership correction"},
            {"op": "transfer", "id": "q-focused", "expected_version": 1,
             "to_subject": target, "source": "Explicit ownership correction"},
        ])
        moved = self.question("q-deferred")
        self.assertEqual((moved["subject"], moved["origin_subject"], moved["status"], moved["version"]),
                         (target, "Python", "deferred", 3))
        self.assertEqual((moved["category"], moved["resume_when"]), ("optional", "Only on request"))
        self.assertEqual(self.runtime.context(target)["checkpoint"]["id"], "target-has-own-task")
        self.assertIsNone(self.context()["focus"])
        self.assertIsNone(self.context(target)["focus"])
        self.assertEqual(self.index()["questions"], [])
        self.assertEqual({item["id"] for item in self.index()["outgoing"]}, {"q-deferred", "q-focused"})
        self.assertEqual({path.stem for path in (self.root / "runtime/questions").glob("*.json")},
                         {"q-deferred", "q-focused", "q-target-task"})
        self.assert_rejected_unchanged(self.request("old-owner-edit", ops=[{
            "op": "update", "id": "q-deferred", "expected_version": 3,
            "changes": {"text": "Old owner must not change this"},
        }]))
        self.apply("new-owner-edit", subject=target, ops=[
            {"op": "update", "id": "q-deferred", "expected_version": 3,
             "changes": {"text": "Current owner's refinement"}},
            {"op": "focus", "id": "q-focused", "expected_version": 2},
        ])
        self.assertEqual(self.question("q-deferred")["version"], 4)
        self.assertEqual(self.context(target)["focus"]["id"], "q-focused")
        self.assertEqual(self.context()["counts"]["total"], 0)
        self.apply("close-transferred-questions", subject=target, ops=[
            {"op": "resolve", "id": "q-focused", "expected_version": 2,
             "basis": "withdrawn", "source": "Explicit synthetic withdrawal"},
            {"op": "resolve", "id": "q-deferred", "expected_version": 4,
             "basis": "learner_confirmed", "source": "Explicit synthetic confirmation"},
        ])
        self.assertEqual(self.context()["outgoing"], [])
        self.assertEqual(self.context()["outgoing_meta"]["total_count"], 0)
        archived = {item["id"]: item["status"] for item in self.index()["outgoing"]}
        self.assertEqual(archived, {"q-focused": "dismissed", "q-deferred": "resolved"})

    def test_competing_proposals_and_stale_question_version_do_not_overwrite(self):
        self.apply("version-seed", ops=[self.add("q-version")])
        for identity, text in (("proposal-a", "First proposal"), ("proposal-b", "Second proposal")):
            self.queue(self.request(identity, ops=[{
                "op": "update", "id": "q-version", "expected_version": 1, "changes": {"text": text},
            }]))
        result = fixtures.RuntimeTests.by_id(self.runtime.process())
        self.assertEqual(sorted(result[identity]["status"] for identity in ("proposal-a", "proposal-b")),
                         ["applied", "rejected"])
        self.assertEqual(self.question("q-version")["version"], 2)
        # The new request has a CURRENT checkpoint precondition but an OLD
        # question version, proving the per-question guard is independent.
        rejected = self.assert_rejected_unchanged(self.request("fresh-cp-stale-question", ops=[{
            "op": "update", "id": "q-version", "expected_version": 1, "changes": {"text": "Must not win"},
        }]))
        self.assertEqual(rejected["error"]["code"], "stale_question_version")
        self.apply("current-question-version", ops=[{
            "op": "update", "id": "q-version", "expected_version": 2, "changes": {"text": "Accepted refinement"},
        }])
        self.assertEqual(self.question("q-version")["version"], 3)

    def test_resolution_basis_is_explicit_and_dismissal_does_not_satisfy_dependency(self):
        self.apply("resolution-seed", ops=[
            self.add("q-blocker"), self.add("q-target", dependencies=["q-blocker"]),
        ])
        for identity, extra in (("missing-basis", {"source": "student"}),
                                ("missing-source", {"basis": "learner_confirmed"})):
            self.assert_rejected_unchanged(self.request(identity, ops=[{
                "op": "resolve", "id": "q-blocker", "expected_version": 1, **extra,
            }]))
        self.apply("learner-withdrew", ops=[{
            "op": "resolve", "id": "q-blocker", "expected_version": 1,
            "basis": "withdrawn", "source": "Explicit learner withdrawal, not understanding",
        }])
        target = next(item for item in self.context()["open"] if item["id"] == "q-target")
        self.assertEqual(target["unsatisfied_dependencies"], ["q-blocker"])
        self.apply("learner-demonstrated", ops=[
            {"op": "reopen", "id": "q-blocker", "expected_version": 2, "source": "Question returned"},
            {"op": "resolve", "id": "q-blocker", "expected_version": 3,
             "basis": "demonstrated", "source": "Independent synthetic solution evidence"},
        ])
        target = next(item for item in self.context()["open"] if item["id"] == "q-target")
        self.assertFalse(target["blocked"])
        # A shown answer to an earlier wording cannot close a different question.
        self.apply("show-then-refine", ops=[
            {"op": "explain", "id": "q-target", "expected_version": 1, "state": "shown",
             "summary": "Old wording answered", "source": "teacher-reply"},
            {"op": "update", "id": "q-target", "expected_version": 2,
             "changes": {"text": "A materially different question"}},
        ])
        self.assertIsNone(self.question("q-target")["explanation"])
        self.assert_rejected_unchanged(self.request("old-explanation-not-reused", ops=[{
            "op": "resolve", "id": "q-target", "expected_version": 3,
            "basis": "explained", "source": "teacher-reply",
        }]))

    def test_compact_context_has_bounded_excerpts_and_addresses_every_overflow_item(self):
        private_detail = "FULL-SOURCE-NOT-FOR-COMPACT-CONTEXT " * 35
        long_text = "A detailed synthetic question with several distinct conditions. " * 11
        operations = [self.add(f"q-open-{i:02}", text=long_text, source=private_detail) for i in range(10)]
        operations.append({"op": "focus", "id": "q-open-09", "expected_version": 1})
        self.apply("many-open-questions", ops=operations)
        operations = []
        for i in range(10):
            identity = f"q-future-{i:02}"
            operations.extend([self.add(identity, text=long_text, source=private_detail,
                                        category="curriculum", topic_refs=["topic-one"]),
                               {"op": "defer", "id": identity, "expected_version": 1,
                                "resume_when": "When topic-one is reached"}])
        self.apply("many-future-questions", ops=operations, topics=["topic-one"])
        context = self.runtime.context("Python")
        questions = context["questions"]
        for name in ("open", "due", "deferred"):
            self.assertEqual(len(questions[name]), 8)
            self.assertEqual(questions[name + "_meta"]["total_count"], 10)
            self.assertTrue(questions[name + "_meta"]["has_more"])
            self.assertTrue((self.root / questions[name + "_meta"]["index_path"]).is_file())
            for summary in questions[name]:
                self.assertLessEqual(len(summary["text"]), 240)
                self.assertTrue(summary["text_truncated"])
                self.assertFalse({"source", "explanation", "audit"}.intersection(summary))
                self.assertTrue((self.root / summary["path"]).is_file())
        self.assertEqual(questions["focus"]["id"], "q-open-09")
        self.assertEqual(len(self.index()["questions"]), 20)
        self.assertNotIn("question_ops", context["checkpoint"])
        self.assertEqual(context["checkpoint"]["question_ops_ref"]["count"], 20)
        self.assertEqual(len(self.history().events[-1]["question_ops"]), 20)
        self.assertNotIn("FULL-SOURCE-NOT-FOR-COMPACT-CONTEXT", json.dumps(context))
        self.assertLess(len(nu.canonical(context)), 24000)
        self.assertEqual(self.question("q-future-09")["source"], private_detail)

    def test_legacy_text_and_historical_corrections_never_import_or_rewind_questions(self):
        self.events[-1]["result"] = "Open legacy questions: unknown contents; do not fabricate their IDs"
        self.write_history(self.events)
        original = (self.root / nu.HISTORY).read_bytes()
        self.runtime.build()
        questions = self.context()
        self.assertEqual(questions["counts"]["total"], 0)
        self.assertFalse(questions["empty_registry_means_no_gaps"])
        self.assertEqual(questions["legacy_context"]["checkpoint_id"], "cp-existing")
        self.assertEqual(questions["legacy_context"]["status"], "unreviewed_text")
        self.assertEqual((self.root / nu.HISTORY).read_bytes(), original)
        self.assert_rejected_unchanged(self.request("v1-cannot-use-new-fields", schema=1, ops=[]))
        self.apply("explicit-new-question", ops=[self.add("q-current")])
        self.apply("empty-v2-preserves-legacy", ops=[])
        self.assertEqual(self.context()["legacy_context"]["checkpoint_id"], "cp-existing")
        start = fixtures.RuntimeTests.start(self, "later-session")
        self.queue(start)
        self.runtime.process("later-session")
        for identity, fields in (("historical-ops", {"question_ops": [{
                "op": "update", "id": "q-current", "expected_version": 1,
                "changes": {"text": "Old context must not replace this"}}]}),
                ("historical-topics", {"topic_refs": ["old-topic"]})):
            request = self.request(identity)
            request["role"] = "curator"
            request["payload"].update(reconstructed=True, corrects_session_id="S0001", **fields)
            self.assert_rejected_unchanged(request)
        correction = self.request("legacy-correction", schema=1)
        correction["role"] = "curator"
        correction["payload"].update(reconstructed=True, corrects_session_id="S0001")
        self.queue(correction)
        self.assertEqual(self.runtime.process("legacy-correction")["status"], "applied")
        self.assertEqual(self.question("q-current")["version"], 1)
        self.assertEqual(set(self.semantic_questions()), {"q-current"})
        self.assertEqual(self.context()["legacy_context"]["checkpoint_id"], "cp-existing")

    def test_standalone_cli_importlib_and_new_module_fingerprint(self):
        scripts = self.root / "copied-code"
        scripts.mkdir()
        for filename in ("nu_runtime.py", "nu_questions.py", "nu_learning.py"):
            shutil.copy2(REPO / "scripts" / filename, scripts / filename)
        self.queue(self.request("cli-question", ops=[self.add("q-cli")]))
        environment = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")

        def cli(*arguments, ok=True):
            result = subprocess.run([sys.executable, str(scripts / "nu_runtime.py"),
                                     "--root", str(self.root), *arguments], cwd=self.root,
                                    env=environment, capture_output=True, text=True, timeout=20)
            if ok:
                self.assertEqual(result.returncode, 0, result.stderr)
            return result

        cli("process")
        before = json.loads((self.root / "runtime/state.json").read_bytes())
        source = json.dumps(before["sources"]["runtime_code"])
        for filename in ("nu_runtime.py", "nu_questions.py", "nu_learning.py"):
            self.assertIn(filename, source)
            self.assertIn(hashlib.sha256((scripts / filename).read_bytes()).hexdigest(), source)
        self.assertEqual(json.loads(cli("context", "--subject", "Python", "--topic", "topic-x").stdout)
                         ["questions"]["topic_refs"], ["topic-x"])
        isolated = (
            "import importlib.util,sys; "
            "s=importlib.util.spec_from_file_location('isolated_runtime',sys.argv[1]); "
            "m=importlib.util.module_from_spec(s); s.loader.exec_module(m); "
            "print(m.Runtime(sys.argv[2]).context('Python')['questions']['counts']['total'])"
        )
        loaded = subprocess.run([sys.executable, "-I", "-B", "-c", isolated,
                                 str(scripts / "nu_runtime.py"), str(self.root)], cwd=self.root,
                                capture_output=True, text=True, timeout=20)
        self.assertEqual(loaded.returncode, 0, loaded.stderr)
        self.assertEqual(loaded.stdout.strip(), "1")
        with (scripts / "nu_questions.py").open("a", encoding="utf-8") as stream:
            stream.write("\n# Synthetic fingerprint change; behavior is unchanged.\n")
        self.assertNotEqual(cli("check", ok=False).returncode, 0)
        history = (self.root / nu.HISTORY).read_bytes()
        cli("build")
        after = json.loads((self.root / "runtime/state.json").read_bytes())
        self.assertNotEqual(after["source_digest"], before["source_digest"])
        self.assertEqual((self.root / nu.HISTORY).read_bytes(), history)
        self.assertEqual(self.question("q-cli")["version"], 1)


if __name__ == "__main__":
    unittest.main()
