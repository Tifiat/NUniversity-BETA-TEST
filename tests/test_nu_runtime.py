"""Behavioral tests; all mutations use temporary repositories, never live history."""

import copy
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock


sys.dont_write_bytecode = True
REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "scripts" / "nu_runtime.py"
SPEC = importlib.util.spec_from_file_location("nu_runtime", SCRIPT)
nu = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(nu)

# These names are synthetic compatibility fixtures, never a learner curriculum.
FIXTURE_SUBJECTS = (
    "Python", "Web_и_Backend", "Проектная_лаборатория", "SQL_и_базы_данных",
    "Linux", "Английский_для_работы", "Математика", "Информатика_и_алгоритмы",
    "Китайский_базовый", "Машинное_обучение_проба", "Русский_ЕГЭ",
)


class RuntimeTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="nu-runtime-test-")
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.put(nu.CONFIG, {"schema_version": 1, "subjects": [
            {"id": identity, "title": identity, "active": True} for identity in FIXTURE_SUBJECTS]})
        self.events = [
            {"seq": 1, "id": "ss-existing", "type": "session_start", "session_id": "S0001",
             "mode": "normal", "source": "curator", "last_checkpoint_seq_by_subject": {},
             "tp_v4_award_ids_at_open": []},
            {"seq": 2, "id": "cp-existing", "type": "checkpoint", "subject": "Python",
             "unit": "fixture", "source": "synthetic fixture", "last_student_action": "Fixture answer",
             "result": "Fixture result", "next": "Fixture next", "lesson_state": "in_progress",
             "confidence": "fixture"},
        ]
        self.write_history(self.events)
        self.put(nu.AWARDS, {"events": []})
        self.put(nu.SKILLS, {"schema_version": 1, "skills": []})
        self.put(nu.CONTROL, {"pending_evidence": []})
        notes = self.root / "05_Конспекты"
        notes.mkdir()
        (notes / "Python.md").write_text("# Python\n\n## Expressions\nBody\n", encoding="utf-8")
        self.runtime = nu.Runtime(self.root)

    def put(self, relative, obj):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(nu.document(obj))
        return path

    def write_history(self, events, trailing=True):
        path = self.root / nu.HISTORY
        path.parent.mkdir(parents=True, exist_ok=True)
        raw = b"\r\n".join(json.dumps(event, ensure_ascii=False).encode() for event in events)
        path.write_bytes(raw + (b"\r\n" if trailing else b""))

    def history(self):
        return nu.History((self.root / nu.HISTORY).read_bytes(), self.runtime.subjects())

    def request(self, identity, subject="Python", expected_cp="cp-existing", session="S0001"):
        return {
            "schema_version": 1, "request_id": identity, "type": "checkpoint",
            "role": "teacher", "subject": subject, "expected_session_id": session,
            "expected_checkpoint_id": expected_cp,
            "payload": {
                "unit": "fixture", "source": "Synthetic learner message",
                "last_student_action": "Fixture response not representing real learning",
                "result": "Fixture interpretation", "next": "Fixture next step",
                "lesson_state": "in_progress", "confidence": "fixture only",
            },
        }

    def start(self, identity, mode="normal", session="S0001"):
        result = {
            "schema_version": 1, "request_id": identity, "type": "session_start",
            "role": "curator", "expected_session_id": session,
            "payload": {"mode": mode, "explicit_start": True,
                        "source": "Synthetic explicit curator-start command"},
        }
        if mode == "fast":
            result["payload"]["fast_subjects"] = ["Python"]
        return result

    def queue(self, request):
        return self.put("runtime/inbox/" + request["request_id"] + ".json", request)

    @staticmethod
    def by_id(result):
        return {receipt["request_id"]: receipt for receipt in result["receipts"]}

    def test_empty_history_is_read_without_modifying_or_inventing_facts(self):
        path = self.root / nu.HISTORY
        path.write_bytes(b"")
        before = path.read_bytes()
        history = nu.History(before, self.runtime.subjects())
        self.assertEqual(history.events, [])
        self.assertIsNone(history.session_id)
        self.assertEqual(path.read_bytes(), before)

    def test_validate_rejects_duplicate_id_and_noncontiguous_seq(self):
        for change in ("id", "seq"):
            events = copy.deepcopy(self.events)
            events[1][change] = events[0][change]
            with self.assertRaises(nu.NuError):
                nu.History(b"\n".join(nu.canonical(row) for row in events), FIXTURE_SUBJECTS)

    def test_build_preserves_inputs_and_distinguishes_web_from_lab(self):
        for subject, identity in (("Web_и_Backend", "web-point"),
                                  ("Проектная_лаборатория", "lab-point")):
            event = copy.deepcopy(self.events[-1])
            event.update(seq=len(self.events) + 1, id=identity, subject=subject)
            self.events.append(event)
        self.write_history(self.events)
        before = {p: (self.root / p).read_bytes() for p in (nu.HISTORY, nu.AWARDS, nu.CONTROL)}
        self.runtime.build()
        web = self.runtime.context("Web_и_Backend")
        lab = self.runtime.context("Проектная_лаборатория")
        self.assertEqual(web["checkpoint"]["id"], "web-point")
        self.assertEqual(lab["checkpoint"]["id"], "lab-point")
        self.assertIsNone(self.runtime.context("Математика")["checkpoint"])
        self.assertEqual(len(list((self.root / "runtime/subjects").glob("*.json"))), 11)
        for path, raw in before.items():
            self.assertEqual((self.root / path).read_bytes(), raw)
        self.assertEqual(self.runtime.check()["status"], "checked")

    def test_append_keeps_exact_prefix_even_without_terminal_newline(self):
        self.write_history(self.events, trailing=False)
        prefix = (self.root / nu.HISTORY).read_bytes()
        self.queue(self.request("new-point"))
        receipt = self.runtime.process("new-point")
        self.assertEqual(receipt["status"], "applied")
        self.assertEqual(receipt["seq"], 3)
        self.assertEqual(receipt["event_id"], "new-point")
        self.assertEqual(receipt["confirmation_scope"], "local_repository")
        self.assertTrue((self.root / nu.HISTORY).read_bytes().startswith(prefix))
        self.assertNotIn("Fixture response", json.dumps(receipt))

    def test_retry_is_idempotent(self):
        request = self.request("stable-id")
        self.queue(request)
        first = self.runtime.process("stable-id")
        raw = (self.root / nu.HISTORY).read_bytes()
        # Whitespace/key ordering are not a different semantic request.
        (self.root / "runtime/inbox/stable-id.json").write_bytes(nu.canonical(request))
        second = self.runtime.process("stable-id")
        self.assertEqual(first, second)
        self.assertEqual((self.root / nu.HISTORY).read_bytes(), raw)
        self.runtime.check()

    def test_payload_collision_cannot_replace_an_existing_fact(self):
        original = self.request("same-id")
        self.queue(original)
        self.runtime.process()
        before = (self.root / nu.HISTORY).read_bytes()
        changed = copy.deepcopy(original)
        changed["payload"]["result"] = "Different interpretation"
        self.queue(changed)
        collision = self.runtime.process("same-id")
        self.assertEqual(collision["error"]["code"], "request_id_collision")
        self.assertEqual((self.root / nu.HISTORY).read_bytes(), before)
        self.queue(original)
        restored = self.runtime.process("same-id")
        self.assertEqual(restored["status"], "applied")
        self.assertEqual(restored["seq"], 3)

    def test_legacy_id_collision_is_not_treated_as_success(self):
        self.queue(self.request("cp-existing"))
        result = self.runtime.process("cp-existing")
        self.assertEqual(result["error"]["code"], "request_id_collision")
        self.assertEqual(len(self.history().events), 2)

    def test_stale_checkpoint_is_isolated_from_another_subject(self):
        self.queue(self.request("bad", expected_cp="nonexistent-old-point"))
        self.queue(self.request("good", subject="SQL_и_базы_данных", expected_cp=None))
        result = self.by_id(self.runtime.process())
        self.assertEqual(result["bad"]["error"]["code"], "stale_checkpoint")
        self.assertEqual(result["good"]["status"], "applied")
        self.assertEqual(self.history().latest["Python"]["id"], "cp-existing")

    def test_stale_session_never_moves_checkpoint_to_current_session(self):
        self.queue(self.request("stale-session", session="S0099"))
        result = self.runtime.process("stale-session")
        self.assertEqual(result["error"]["code"], "stale_session")
        self.assertEqual(len(self.history().events), 2)

    def test_dependencies_preserve_session_boundaries_regardless_of_filenames(self):
        old = self.request("z-before-boundary")
        boundary = self.start("m-boundary", mode="fast")
        boundary["depends_on"] = ["z-before-boundary"]
        new = self.request("a-after-boundary")
        del new["expected_checkpoint_id"]
        del new["expected_session_id"]
        new["expected_checkpoint_request_id"] = "z-before-boundary"
        new["expected_session_request_id"] = "m-boundary"
        for request in (new, boundary, old):
            self.queue(request)
        result = self.by_id(self.runtime.process())
        self.assertTrue(all(x["status"] == "applied" for x in result.values()))
        events = self.history().events
        self.assertEqual([x["id"] for x in events[-3:]],
                         ["z-before-boundary", "m-boundary", "a-after-boundary"])
        self.assertEqual(events[-1]["session_id"], "S0002")
        self.assertEqual(events[-2]["last_checkpoint_seq_by_subject"]["Python"], 3)
        self.assertIsNone(events[-2]["last_checkpoint_seq_by_subject"]["Математика"])
        self.assertEqual(events[-2]["tp_v4_award_ids_at_open"], [])
        self.assertEqual(events[-2]["fast_subjects"], ["Python"])

    def test_available_old_session_checkpoint_precedes_independent_boundary(self):
        self.queue(self.start("a-boundary"))
        self.queue(self.request("z-checkpoint"))
        self.runtime.process()
        self.assertEqual([x["id"] for x in self.history().events[-2:]], ["z-checkpoint", "a-boundary"])

    def test_missing_dependency_is_pending_and_recovers_without_blocking_other_work(self):
        child = self.request("child")
        del child["expected_checkpoint_id"]
        child["expected_checkpoint_request_id"] = "parent"
        self.queue(child)
        self.queue(self.request("sql-independent", subject="SQL_и_базы_данных", expected_cp=None))
        first = self.by_id(self.runtime.process())
        self.assertEqual(first["child"]["status"], "pending")
        self.assertEqual(first["sql-independent"]["status"], "applied")
        self.assertEqual(self.runtime.context("Python")["freshness"]["pending_count"], 1)
        self.queue(self.request("parent"))
        second = self.by_id(self.runtime.process())
        self.assertEqual(second["parent"]["status"], "applied")
        self.assertEqual(second["child"]["status"], "applied")
        self.assertEqual(self.history().latest["Python"]["id"], "child")

    def test_cycle_is_rejected_without_head_of_line_block(self):
        for identity, parent in (("cycle-a", "cycle-b"), ("cycle-b", "cycle-a")):
            request = self.request(identity)
            request["depends_on"] = [parent]
            self.queue(request)
        self.queue(self.request("other", subject="Linux", expected_cp=None))
        result = self.by_id(self.runtime.process())
        self.assertEqual(result["other"]["status"], "applied")
        self.assertEqual(result["cycle-a"]["error"]["code"], "dependency_cycle")
        self.assertEqual(result["cycle-b"]["error"]["code"], "dependency_cycle")

    def test_late_curator_reconstruction_preserves_current_continuation(self):
        self.queue(self.start("new-session"))
        self.runtime.process()
        late = self.request("late-fact", session="S0002")
        late["role"] = "curator"
        late["payload"].update(reconstructed=True, corrects_session_id="S0001",
                               next="Old step which must not replace current continuation")
        self.queue(late)
        result = self.runtime.process("late-fact")
        self.assertEqual(result["status"], "applied")
        self.assertFalse(result["updates_checkpoint"])
        self.assertEqual(result["effective_session_id"], "S0001")
        self.assertEqual(self.history().latest["Python"]["id"], "cp-existing")
        self.assertFalse(self.history().events[-1]["runtime_updates_checkpoint"])
        invalid = self.request("unknown-session", session="S0002")
        invalid["role"] = "curator"
        invalid["payload"].update(reconstructed=True, corrects_session_id="S0999")
        self.queue(invalid)
        self.assertEqual(self.runtime.process("unknown-session")["error"]["code"], "unknown_correction_session")

    def test_protocol_roles_and_fields_are_validated(self):
        requests = []
        teacher_start = self.start("teacher-start")
        teacher_start["role"] = "teacher"
        requests.append(teacher_start)
        no_explicit = self.start("implicit-start")
        no_explicit["payload"]["explicit_start"] = False
        requests.append(no_explicit)
        spoofed_seq = self.request("spoofed-seq")
        spoofed_seq["payload"]["seq"] = 99
        requests.append(spoofed_seq)
        reconstructed = self.request("teacher-reconstructs")
        reconstructed["payload"]["reconstructed"] = True
        requests.append(reconstructed)
        too_big = self.request("oversized-field")
        too_big["payload"]["result"] = "x" * 5000
        requests.append(too_big)
        for request in requests:
            self.queue(request)
        result = self.by_id(self.runtime.process())
        self.assertTrue(all(receipt["status"] == "rejected" for receipt in result.values()))
        self.assertEqual(len(self.history().events), 2)

    def test_duplicate_json_keys_are_rejected(self):
        path = self.queue(self.request("duplicate-key"))
        raw = path.read_text()
        path.write_text(raw.replace('"schema_version": 1', '"schema_version": 1, "schema_version": 1'))
        result = self.runtime.process("duplicate-key")
        self.assertEqual(result["error"]["code"], "invalid_json")
        self.assertEqual(len(self.history().events), 2)

    def test_recovery_after_append_before_receipt_does_not_append_twice(self):
        self.queue(self.request("crash-after-append"))
        with mock.patch.object(self.runtime, "write_receipt", side_effect=OSError("simulated disk interruption")):
            with self.assertRaises(OSError):
                self.runtime.process()
        self.assertEqual(len(self.history().events), 3)
        self.assertFalse((self.root / "runtime/receipts/crash-after-append.json").exists())
        result = self.runtime.process("crash-after-append")
        self.assertEqual(result["status"], "applied")
        self.assertEqual(len(self.history().events), 3)
        self.runtime.check()

    def test_recovery_after_receipt_before_complete_projection(self):
        self.queue(self.request("crash-before-manifest"))
        original = self.runtime.files.write
        def interrupted(relative, data, expected=None):
            if relative == "runtime/state.json":
                raise OSError("simulated interruption")
            return original(relative, data, expected)
        with mock.patch.object(self.runtime.files, "write", side_effect=interrupted):
            with self.assertRaises(OSError):
                self.runtime.process()
        result = self.runtime.process("crash-before-manifest")
        self.assertEqual(result["status"], "applied")
        self.assertEqual(len(self.history().events), 3)
        self.runtime.check()

    def test_applied_receipt_without_history_is_not_replayed_as_new_learning(self):
        request = self.request("orphan-receipt")
        self.queue(request)
        self.put("runtime/receipts/orphan-receipt.json",
                 self.runtime.receipt("orphan-receipt", nu.digest(nu.canonical(request)),
                                      "applied", event_id="orphan-receipt", seq=3))
        result = self.runtime.process("orphan-receipt")
        self.assertEqual(result["error"]["code"], "receipt_history_mismatch")
        self.assertEqual(len(self.history().events), 2)

    def test_corrupt_receipt_can_be_recovered_from_committed_event(self):
        self.queue(self.request("receipt-repair"))
        self.runtime.process()
        (self.root / "runtime/receipts/receipt-repair.json").write_bytes(b"{")
        result = self.runtime.process("receipt-repair")
        self.assertEqual(result["status"], "applied")
        self.assertEqual(len(self.history().events), 3)

    def test_two_processes_do_not_lose_or_duplicate_events(self):
        self.queue(self.request("concurrent-python"))
        self.queue(self.request("concurrent-sql", subject="SQL_и_базы_данных", expected_cp=None))
        command = [sys.executable, str(SCRIPT), "--root", str(self.root), "process"]
        environment = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
        workers = [subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=environment)
                   for _ in range(2)]
        for worker in workers:
            stdout, stderr = worker.communicate(timeout=20)
            self.assertEqual(worker.returncode, 0, (stdout, stderr))
        history = self.history()
        self.assertEqual(len(history.events), 4)
        self.assertEqual({row["id"] for row in history.events[-2:]},
                         {"concurrent-python", "concurrent-sql"})
        self.runtime.check()

    def test_note_index_ignores_fences_archives_and_bodies_and_removes_stale_files(self):
        note = self.root / "05_Конспекты/Python.md"
        tick = chr(96)
        note.write_text("# Actual\n" + tick * 3 + "python\n# Not a heading\n" + tick * 3 +
                        "\nSetext\n---\nBody never copied\n", encoding="utf-8")
        archive = self.root / "04_Архив"
        archive.mkdir()
        (archive / "Private.md").write_text("# Must not index\n")
        self.runtime.build()
        index = json.loads((self.root / "runtime/notes/Python.json").read_text())
        self.assertEqual([x["title"] for x in index["headings"]], ["Actual", "Setext"])
        self.assertEqual([x["line"] for x in index["headings"]], [1, 5])
        self.assertEqual(index["source"]["sha256"], nu.digest(note.read_bytes()))
        self.assertNotIn("Body never copied", json.dumps(index))
        metadata = json.loads((self.root / "runtime/notes-index.json").read_text())
        self.assertEqual([entry["path"] for entry in metadata["notes"]], ["05_Конспекты/Python.md"])
        self.assertNotIn("headings", metadata["notes"][0])
        note.rename(note.with_name("Renamed.md"))
        self.runtime.build()
        self.assertFalse((self.root / "runtime/notes/Python.json").exists())
        self.assertTrue((self.root / "runtime/notes/Renamed.json").exists())
        self.runtime.check()

    def test_nested_note_indexes_use_full_paths_and_clean_up_after_a_move(self):
        notes = self.root / "05_Конспекты"
        for relative in ("Практика/Неделя 1/Python.md", "Теория/Python.MD", ".obsidian/private.md",
                         "Теория/.other.md", "__MACOSX/metadata.md", "Теория/figure.png"):
            path = notes / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("# " + relative, encoding="utf-8")

        def indexed():
            metadata = json.loads((self.root / "runtime/notes-index.json").read_text(encoding="utf-8"))
            return {item["path"]: item["index_path"] for item in metadata["notes"]}

        self.runtime.build()
        original = indexed()
        self.assertEqual(set(original), {"05_Конспекты/Python.md", "05_Конспекты/Практика/Неделя 1/Python.md",
                                         "05_Конспекты/Теория/Python.MD"})
        self.assertEqual(len(set(original.values())), 3)
        self.assertEqual(original["05_Конспекты/Python.md"], "runtime/notes/Python.json")
        for source_path, index_path in original.items():
            self.assertEqual(Path(index_path).parent.as_posix(), "runtime/notes")
            detail = json.loads((self.root / index_path).read_text(encoding="utf-8"))
            self.assertEqual(detail["source"]["path"], source_path)
            self.assertEqual(detail["source"]["sha256"], nu.digest((self.root / source_path).read_bytes()))
            if source_path != "05_Конспекты/Python.md":
                self.assertEqual(detail["headings"][0]["title"], source_path.removeprefix("05_Конспекты/"))
        self.runtime.check()
        moved = "05_Конспекты/Теория/Python.MD"
        (self.root / moved).rename(notes / "Теория/Новый.md")
        with self.assertRaisesRegex(nu.NuError, "runtime/notes/|runtime/notes-index"):
            self.runtime.check()
        self.runtime.build()
        remaining = indexed()
        self.assertFalse((self.root / original.pop(moved)).exists())
        self.assertTrue((self.root / remaining.pop("05_Конспекты/Теория/Новый.md")).is_file())
        self.assertEqual(remaining, original)
        self.runtime.check()

    @unittest.skipIf(os.name == "nt", "Creating symlinks may require Windows privileges.")
    def test_nested_note_symlink_is_rejected_and_hidden_directory_is_skipped(self):
        outside = self.root / "private"
        outside.mkdir()
        (outside / "Private.md").write_text("# Private")
        course = self.root / "05_Конспекты/course"
        course.mkdir()
        (course / ".obsidian").symlink_to(outside, target_is_directory=True)
        self.runtime.build()
        visible = course / "linked"
        visible.symlink_to(outside, target_is_directory=True)
        with self.assertRaises(nu.NuError) as error:
            self.runtime.build()
        self.assertEqual(error.exception.code, "unsafe_path")

    @unittest.skipIf(os.name == "nt", "Creating symlinks may require Windows privileges.")
    def test_symlinks_cannot_leak_notes_or_redirect_receipts(self):
        outside = self.root / "outside"
        outside.mkdir()
        secret = outside / "Secret.md"
        secret.write_text("# Private external text\n")
        (self.root / "05_Конспекты/Leak.md").symlink_to(secret)
        with self.assertRaises(nu.NuError) as context:
            self.runtime.build()
        self.assertEqual(context.exception.code, "unsafe_path")
        (self.root / "05_Конспекты/Leak.md").unlink()
        self.queue(self.request("redirect"))
        (self.root / "runtime/receipts").symlink_to(outside, target_is_directory=True)
        with self.assertRaises(nu.NuError):
            self.runtime.process()
        self.assertFalse((outside / "redirect.json").exists())
        self.assertEqual(len(self.history().events), 2)

    def test_unsafe_request_id_and_generated_field_are_rejected(self):
        request = self.request("safe-name")
        request["request_id"] = "../escape"
        self.put("runtime/inbox/safe-name.json", request)
        self.assertEqual(self.runtime.process("safe-name")["error"]["code"], "request_id_mismatch")
        self.assertFalse((self.root / "escape.json").exists())

    def test_check_detects_stale_projection_and_context_reads_current_source(self):
        self.runtime.build()
        event = copy.deepcopy(self.events[-1])
        event.update(seq=3, id="external-new-point", next="Latest actual step")
        self.events.append(event)
        self.write_history(self.events)
        with self.assertRaises(nu.NuError) as context:
            self.runtime.check()
        self.assertEqual(context.exception.code, "stale_projection")
        self.assertEqual(self.runtime.context("Python")["checkpoint"]["id"], "external-new-point")

    def test_empty_history_build_does_not_create_a_session_or_progress(self):
        (self.root / nu.HISTORY).write_bytes(b"")
        self.runtime.build()
        state = json.loads((self.root / "runtime/state.json").read_text())
        self.assertIsNone(state["current_session"])
        self.assertEqual(state["freshness"]["last_seq"], 0)
        self.assertTrue(all(item["checkpoint_id"] is None for item in state["subjects"].values()))
        self.assertEqual((self.root / nu.HISTORY).read_bytes(), b"")

    def test_receipt_status_change_changes_source_digest_without_history_or_request_change(self):
        request = self.request("pending-to-rejected")
        request["depends_on"] = ["not-arrived"]
        self.queue(request)
        self.runtime.process()
        before = json.loads((self.root / "runtime/state.json").read_text())
        history = (self.root / nu.HISTORY).read_bytes()
        receipt = self.runtime.read_receipt("pending-to-rejected")
        receipt.update(status="rejected", error={"code": "fixture_rejection"})
        self.runtime.write_receipt(receipt)
        self.runtime.build()
        after = json.loads((self.root / "runtime/state.json").read_text())
        self.assertEqual((self.root / nu.HISTORY).read_bytes(), history)
        self.assertNotEqual(before["source_digest"], after["source_digest"])
        self.assertEqual(before["sources"]["inbox"], after["sources"]["inbox"])
        self.assertNotEqual(before["sources"]["receipts"], after["sources"]["receipts"])

    def test_read_models_bound_diagnostic_lists_and_keep_total_counts(self):
        for index in range(61):
            request = self.request("rejected-" + str(index).zfill(3))
            request["unexpected"] = True
            self.queue(request)
        self.runtime.process()
        state = json.loads((self.root / "runtime/state.json").read_text())
        subject = self.runtime.context("Python")
        self.assertEqual(len(state["rejected_requests"]), 50)
        self.assertEqual(len(subject["rejected_requests"]), 20)
        self.assertEqual(state["rejected_requests_meta"]["total_count"], 61)
        self.assertTrue(subject["rejected_requests_meta"]["has_more"])
        self.assertEqual(state["sources"]["inbox"]["request_count"], 61)
        self.assertIsInstance(state["sources"]["inbox"]["sha256"], str)
        self.assertNotIn("rejected-000", json.dumps(state["sources"]))

    def test_runtime_history_rejects_session_and_payload_corruption(self):
        self.queue(self.request("strict-event"))
        self.runtime.process()
        original = self.history().events
        mutations = [
            lambda event: event.update(session_id="S0999"),
            lambda event: event.pop("result"),
            lambda event: event.update(reconstructed=True, corrects_session_id="S0999",
                                        runtime_updates_checkpoint=False),
            lambda event: event.update(runtime_updates_checkpoint=False),
        ]
        for mutate in mutations:
            events = copy.deepcopy(original)
            mutate(events[-1])
            with self.subTest(event=events[-1]), self.assertRaises(nu.NuError) as caught:
                nu.History(b"\n".join(nu.canonical(row) for row in events), FIXTURE_SUBJECTS)
            self.assertEqual(caught.exception.code, "invalid_history")

    def test_runtime_history_rejects_incorrect_session_checkpoint_snapshot(self):
        self.queue(self.start("strict-session"))
        self.runtime.process()
        events = self.history().events
        events[-1]["last_checkpoint_seq_by_subject"]["Python"] = 999
        with self.assertRaises(nu.NuError):
            nu.History(b"\n".join(nu.canonical(row) for row in events), FIXTURE_SUBJECTS)

    def test_dependency_receipt_without_event_cannot_authorize_a_child(self):
        self.put("runtime/receipts/missing-event.json",
                 self.runtime.receipt("missing-event", "a" * 64, "applied",
                                      event_id="missing-event", seq=3))
        child = self.request("child-of-orphan")
        child["depends_on"] = ["missing-event"]
        self.queue(child)
        result = self.runtime.process("child-of-orphan")
        self.assertEqual(result["error"]["code"], "dependency_rejected")
        self.assertEqual(len(self.history().events), 2)

    def test_windows_device_names_and_case_collisions_are_not_portable_request_paths(self):
        self.assertFalse(nu.safe_id("CON"))
        self.assertFalse(nu.safe_id("nul"))
        self.assertFalse(nu.safe_id("COM1"))
        self.queue(self.request("CaseID"))
        self.queue(self.request("caseid"))
        if os.name != "nt":
            with self.assertRaises(nu.NuError) as caught:
                self.runtime.process()
            self.assertEqual(caught.exception.code, "unsafe_request_filename")
            self.assertEqual(len(self.history().events), 2)


if __name__ == "__main__":
    unittest.main()
