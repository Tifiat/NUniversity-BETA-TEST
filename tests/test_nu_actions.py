"""Offline git integration tests for transport races and publication guards."""

from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import nu_actions


# The fixture processor deliberately does not implement the application's
# learning rules. It exposes the transport's commit/retry boundaries in git.
FIXTURE_PROCESSOR = r'''
import json
from pathlib import Path
import sys

root = Path(__file__).resolve().parents[1]
history = root / "03_Расписание/Хронология_сессий.jsonl"
requests = sorted((root / "runtime/inbox").glob("*.json"))
rows = [json.loads(line) for line in history.read_text().splitlines()]
command = sys.argv[1]
if command == "process":
    for path in requests:
        request = json.loads(path.read_text())
        if request.get("rewrite"):
            rows = []
        if path.stem not in {row["request_id"] for row in rows}:
            rows.append({"seq": len(rows) + 1, "request_id": path.stem})
        receipt = root / "runtime/receipts" / path.name
        receipt.parent.mkdir(parents=True, exist_ok=True)
        receipt.write_text(json.dumps({"request_id": path.stem, "status": "applied"}))
        if request.get("unexpected"):
            (root / "README.md").write_text("Unexpected processor write")
    history.write_text("".join(json.dumps(row) + "\n" for row in rows))
elif command == "build":
    (root / "runtime").mkdir(exist_ok=True)
    (root / "runtime/state.json").write_text(json.dumps({"seen": [row["request_id"] for row in rows]}))
    (root / "runtime/notes/obsolete.json").unlink(missing_ok=True)
elif command == "check":
    if any(json.loads(path.read_text()).get("fail_check") for path in requests):
        sys.exit("Synthetic validation failure")
    assert json.loads((root / "runtime/state.json").read_text())["seen"] == [row["request_id"] for row in rows]
elif command == "validate":
    assert [row["seq"] for row in rows] == list(range(1, len(rows) + 1))
else:
    raise SystemExit("Unsupported fixture command")
'''


class TransportTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory(prefix="nu-transport-test-")
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.remote = self.root / "remote.git"
        self.remote.mkdir()
        self.git(self.remote, "init", "--bare", "--quiet")
        self.source = self.root / "source"
        self.source.mkdir()
        self.git(self.source, "init", "--quiet", "--initial-branch=main")
        self.git(self.source, "config", "user.name", "Transport fixture")
        self.git(self.source, "config", "user.email", "fixture@example.invalid")
        self.write(self.source, "scripts/nu_runtime.py", FIXTURE_PROCESSOR)
        self.write(self.source, "tests/__init__.py", "")
        self.write(self.source, "tests/test_fixture.py", (
            "from pathlib import Path\nimport unittest\n"
            "class FixtureTests(unittest.TestCase):\n"
            "    def test_processor_compiles(self):\n"
            "        path = Path(__file__).resolve().parents[1] / 'scripts/nu_runtime.py'\n"
            "        compile(path.read_text(), str(path), 'exec')\n"
        ))
        self.write(self.source, ".gitignore", "__pycache__/\nruntime/.lock\n")
        self.write(self.source, nu_actions.CHRONOLOGY, "")
        self.write(self.source, "README.md", "Transport fixture\n")
        self.git(self.source, "add", ".")
        self.git(self.source, "commit", "--quiet", "-m", "Initial fixture")
        self.git(self.source, "remote", "add", "origin", str(self.remote))
        self.git(self.source, "push", "--quiet", "origin", "main")

    @staticmethod
    def git(directory: Path, *arguments: str) -> str:
        result = subprocess.run(
            ["git", *arguments], cwd=directory, env=nu_actions.child_environment(),
            capture_output=True, text=True, check=True, timeout=30,
        )
        return result.stdout.strip()

    @staticmethod
    def write(root: Path, relative: str, content: str) -> None:
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def submit(self, request_id: str, **payload: object) -> None:
        self.write(self.source, f"runtime/inbox/{request_id}.json", json.dumps(payload))
        self.git(self.source, "add", "runtime/inbox")
        self.git(self.source, "commit", "--quiet", "-m", "Synthetic request")
        self.git(self.source, "push", "--quiet", "origin", "main")

    def remote_text(self, relative: str) -> str:
        return self.git(self.remote, "show", f"refs/heads/main:{relative}")

    def remote_tip(self) -> str:
        return self.git(self.remote, "rev-parse", "refs/heads/main")

    def advance_remote(self) -> None:
        other = self.root / "other-writer"
        self.git(self.root, "clone", "--quiet", "--branch", "main", str(self.remote), str(other))
        self.git(other, "config", "user.name", "Concurrent fixture")
        self.git(other, "config", "user.email", "fixture@example.invalid")
        self.write(other, "runtime/inbox/second.json", "{}")
        self.write(other, nu_actions.CHRONOLOGY, json.dumps({"seq": 1, "request_id": "external"}) + "\n")
        self.git(other, "add", ".")
        self.git(other, "commit", "--quiet", "-m", "Concurrent request and history")
        self.git(other, "push", "--quiet", "origin", "main")

    def test_non_fast_forward_recomputes_and_leaves_source_checkout_untouched(self) -> None:
        self.submit("first")
        tested_commit = self.remote_tip()
        self.write(self.source, "README.md", "Local uncommitted note\n")
        self.write(self.source, "user-staged.txt", "Preserve the user's staged work\n")
        self.git(self.source, "add", "user-staged.txt")
        original_status = self.git(self.source, "status", "--porcelain")
        original_index = (self.source / ".git/index").read_bytes()
        original_config = (self.source / ".git/config").read_bytes()
        original_run = nu_actions.Git.run
        advanced = False

        def racing_run(git: nu_actions.Git, *arguments: str, **options: object):
            nonlocal advanced
            if arguments[0] == "push" and not advanced:
                advanced = True
                self.advance_remote()
            return original_run(git, *arguments, **options)

        with patch.object(nu_actions.Git, "run", new=racing_run):
            result = nu_actions.publish(self.source, tested_commit=tested_commit)

        self.assertEqual((result["status"], result["attempts"]), ("updated", 2))
        rows = [json.loads(line) for line in self.remote_text(nu_actions.CHRONOLOGY).splitlines()]
        self.assertEqual([row["seq"] for row in rows], [1, 2, 3])
        self.assertEqual([row["request_id"] for row in rows], ["external", "first", "second"])
        self.assertEqual(json.loads(self.remote_text("runtime/state.json"))["seen"], ["external", "first", "second"])
        for request_id in ("first", "second"):
            self.assertEqual(json.loads(self.remote_text(f"runtime/receipts/{request_id}.json"))["status"], "applied")
        self.assertEqual(self.git(self.source, "status", "--porcelain"), original_status)
        self.assertEqual((self.source / ".git/index").read_bytes(), original_index)
        self.assertEqual((self.source / ".git/config").read_bytes(), original_config)
        self.assertEqual((self.source / "README.md").read_text(), "Local uncommitted note\n")

        tip = self.remote_tip()
        repeated = nu_actions.publish(self.source)
        self.assertEqual(repeated["status"], "unchanged")
        self.assertEqual(self.remote_tip(), tip)

    def test_unexpected_output_never_reaches_remote(self) -> None:
        self.submit("unsafe", unexpected=True)
        tip = self.remote_tip()
        with self.assertRaisesRegex(nu_actions.TransportError, "outside the output allowlist"):
            nu_actions.publish(self.source)
        self.assertEqual(self.remote_tip(), tip)
        self.assertEqual(self.remote_text("README.md"), "Transport fixture")
        self.assertEqual(json.loads(self.remote_text("runtime/inbox/unsafe.json")), {"unexpected": True})

    def test_failed_final_validation_never_publishes_generated_outputs(self) -> None:
        self.submit("invalid", fail_check=True)
        tip = self.remote_tip()
        with self.assertRaisesRegex(nu_actions.TransportError, "Synthetic validation failure"):
            nu_actions.publish(self.source)
        self.assertEqual(self.remote_tip(), tip)

    def test_existing_history_cannot_be_rewritten(self) -> None:
        self.write(self.source, nu_actions.CHRONOLOGY, json.dumps({"seq": 1, "request_id": "existing"}) + "\n")
        self.git(self.source, "add", nu_actions.CHRONOLOGY)
        self.submit("replacement", rewrite=True)
        tip = self.remote_tip()
        with self.assertRaisesRegex(nu_actions.TransportError, "rewrote existing chronology"):
            nu_actions.publish(self.source)
        self.assertEqual(self.remote_tip(), tip)
        self.assertEqual(json.loads(self.remote_text(nu_actions.CHRONOLOGY))["request_id"], "existing")

    def test_obsolete_note_projection_may_be_removed(self) -> None:
        self.write(self.source, "runtime/notes/obsolete.json", "{}")
        self.git(self.source, "add", "runtime/notes/obsolete.json")
        self.submit("first")
        result = nu_actions.publish(self.source)
        self.assertEqual(result["status"], "updated")
        tree = self.git(self.remote, "ls-tree", "-r", "--name-only", "refs/heads/main")
        self.assertNotIn("runtime/notes/obsolete.json", tree.splitlines())
        self.assertIn("runtime/receipts/first.json", tree.splitlines())

    def test_real_runtime_and_sibling_module_publish_question_files_atomically(self) -> None:
        # Test the new output allowlist and deployment dependencies with the
        # actual runtime, but an empty synthetic lesson in a local bare remote.
        code = Path(__file__).resolve().parents[1] / "scripts"
        for filename in ("nu_runtime.py", "nu_questions.py", "nu_learning.py"):
            self.write(self.source, "scripts/" + filename,
                       (code / filename).read_text(encoding="utf-8"))
        self.write(self.source, "runtime/config.json", json.dumps({
            "schema_version": 1, "subjects": [{"id": "Python", "title": "Synthetic discipline", "active": True}]}))
        self.write(self.source, "03_Расписание/События_TP_v4.json", '{"events": []}')
        self.write(self.source, "03_Расписание/Контроль_TP_v4.json", '{"pending_evidence": []}')
        self.write(self.source, "curriculum/skills.json", '{"schema_version": 1, "skills": []}')
        start = {
            "schema_version": 1, "request_id": "synthetic-start", "type": "session_start",
            "role": "curator", "expected_session_id": None,
            "payload": {"mode": "normal", "explicit_start": True,
                        "source": "Synthetic transport fixture, not real learning"},
        }
        checkpoint = {
            "schema_version": 2, "request_id": "synthetic-question", "type": "checkpoint",
            "role": "teacher", "subject": "Python",
            "expected_session_request_id": "synthetic-start", "expected_checkpoint_id": None,
            "payload": {
                "unit": "transport-fixture", "source": "Synthetic question",
                "last_student_action": "Synthetic fixture only", "result": "Question registered",
                "next": None, "lesson_state": "in_progress", "confidence": "Fixture only",
                "question_ops": [{"op": "add", "id": "q-transport", "text": "Synthetic question?",
                                  "source": "Synthetic learner message"}],
            },
        }
        for request in (start, checkpoint):
            self.write(self.source, "runtime/inbox/" + request["request_id"] + ".json",
                       json.dumps(request, ensure_ascii=False))
        self.git(self.source, "add", ".")
        self.git(self.source, "commit", "--quiet", "-m", "Add actual runtime and synthetic requests")
        self.git(self.source, "push", "--quiet", "origin", "main")

        result = nu_actions.publish(self.source)
        self.assertEqual(result["status"], "updated")
        question = json.loads(self.remote_text("runtime/questions/q-transport.json"))
        index = json.loads(self.remote_text("runtime/question-index/Python.json"))
        receipt = json.loads(self.remote_text("runtime/receipts/synthetic-question.json"))
        history = [json.loads(line) for line in self.remote_text(nu_actions.CHRONOLOGY).splitlines()]
        self.assertEqual((question["id"], question["version"], question["status"]),
                         ("q-transport", 1, "open"))
        self.assertEqual(index["questions"][0]["id"], "q-transport")
        self.assertEqual(receipt["status"], "applied")
        self.assertEqual(history[-1]["question_ops"][0]["id"], "q-transport")
        paths = self.git(self.remote, "-c", "core.quotepath=false", "diff-tree", "--no-commit-id",
                         "--name-only", "-r", result["commit"]).splitlines()
        self.assertTrue({nu_actions.CHRONOLOGY, "runtime/questions/q-transport.json",
                         "runtime/question-index/Python.json", "runtime/receipts/synthetic-question.json"}
                        .issubset(paths))
        self.assertTrue(all(nu_actions.is_output(path) for path in paths))
        tip = self.remote_tip()
        self.assertEqual(nu_actions.publish(self.source)["status"], "unchanged")
        self.assertEqual(self.remote_tip(), tip)


if __name__ == "__main__":
    unittest.main()
