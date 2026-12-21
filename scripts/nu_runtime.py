#!/usr/bin/env python3
"""Small, local, stdlib-only runtime for neuro-university.

The chronology remains authoritative. This program never publishes Git changes,
awards points, infers learning, reads archives, or executes request contents.
An applied receipt confirms a local append; the transport must confirm its push.
"""

from __future__ import annotations

import argparse
import contextlib
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import stat
import sys
import tempfile
import time
import unicodedata
from typing import Any


VERSION = "3.1-beta"
CONFIG = "runtime/config.json"
SKILLS = "curriculum/skills.json"
DAY_PLAN = "curriculum/day-plan.json"
HISTORY = "03_Расписание/Хронология_сессий.jsonl"
AWARDS = "03_Расписание/События_TP_v4.json"
CONTROL = "03_Расписание/Контроль_TP_v4.json"
SAFE_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,95}\Z")
SESSION_ID = re.compile(r"S[0-9]{4,12}\Z")
HASH = re.compile(r"[0-9a-f]{64}\Z")
MAX_REQUEST_BYTES = 32768
MAX_REQUESTS = 10000
MAX_SOURCE_BYTES = 64 * 1024 * 1024
MAX_NOTE_BYTES = 8 * 1024 * 1024
MAX_FIELDS_TEXT = 4000
RESERVED_NAMES = {"CON", "PRN", "AUX", "NUL",
                  *("COM" + str(i) for i in range(1, 10)),
                  *("LPT" + str(i) for i in range(1, 10))}

# Load the sibling explicitly: both CLI and importlib-based callers work without
# relying on cwd, sys.path or an unrelated installed package named nu_questions.
_questions_path = Path(__file__).resolve().with_name("nu_questions.py")
_questions_spec = importlib.util.spec_from_file_location("nu_questions", _questions_path)
questions = importlib.util.module_from_spec(_questions_spec)
_questions_spec.loader.exec_module(questions)
_learning_path = Path(__file__).resolve().with_name("nu_learning.py")
_learning_spec = importlib.util.spec_from_file_location("nu_learning", _learning_path)
learning = importlib.util.module_from_spec(_learning_spec)
_learning_spec.loader.exec_module(learning)


class NuError(Exception):
    def __init__(self, code: str, message: str = ""):
        super().__init__(message or code)
        self.code = code
        self.message = message or code


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def canonical(value: Any) -> bytes:
    try:
        return json.dumps(value, ensure_ascii=False, sort_keys=True,
                          separators=(",", ":"), allow_nan=False).encode("utf-8")
    except (UnicodeError, ValueError, TypeError, RecursionError) as exc:
        raise NuError("invalid_json", "Value cannot be represented as UTF-8 JSON.") from exc


def document(value: Any) -> bytes:
    return (json.dumps(value, ensure_ascii=False, indent=2,
                       allow_nan=False) + "\n").encode("utf-8")


def _pairs(pairs: list[tuple[str, Any]]) -> dict:
    result: dict = {}
    for key, value in pairs:
        if key in result:
            raise NuError("invalid_json", "Duplicate JSON key.")
        result[key] = value
    return result


def parse_json(raw: bytes) -> Any:
    try:
        return json.loads(raw.decode("utf-8"), object_pairs_hook=_pairs,
                          parse_constant=lambda _: (_ for _ in ()).throw(
                              NuError("invalid_json", "Non-finite JSON number.")))
    except (UnicodeError, ValueError, RecursionError) as exc:
        raise NuError("invalid_json", "Invalid UTF-8 JSON.") from exc


def require_keys(obj: Any, required: set[str], optional: set[str] = frozenset()) -> None:
    if not isinstance(obj, dict) or not required <= obj.keys():
        raise NuError("invalid_fields", "Missing fields or non-object.")
    if obj.keys() - required - optional:
        raise NuError("unsupported_fields", "Unsupported fields.")


def text_field(value: Any, name: str, limit: int = MAX_FIELDS_TEXT,
               nullable: bool = False) -> None:
    if nullable and value is None:
        return
    if not isinstance(value, str) or not value.strip() or len(value) > limit:
        raise NuError("invalid_field", "Invalid or oversized " + name + ".")
    if any((ord(char) < 32 and char not in "\n\t\r") or 0xD800 <= ord(char) <= 0xDFFF for char in value):
        raise NuError("invalid_field", "Control character in " + name + ".")


def safe_id(value: Any) -> bool:
    return (isinstance(value, str) and bool(SAFE_ID.fullmatch(value))
            and value.upper() not in RESERVED_NAMES)


def subject_id(value: Any) -> bool:
    """Portable stable ID, including Unicode; the human title is independent."""
    return (isinstance(value, str) and 1 <= len(value) <= 96
            and value == unicodedata.normalize("NFC", value)
            and value[0].isalnum()
            and all(char.isalnum() or char in "_-" for char in value)
            and len(value.encode("utf-8")) <= 240
            and value.upper() not in RESERVED_NAMES)


def validate_config(value: Any) -> dict:
    require_keys(value, {"schema_version", "subjects"})
    if type(value["schema_version"]) is not int or value["schema_version"] != 1:
        raise NuError("invalid_config", "Unsupported subject registry schema.")
    rows = value["subjects"]
    if not isinstance(rows, list) or len(rows) > 256:
        raise NuError("invalid_config", "Expected at most 256 subjects.")
    seen = set()
    for row in rows:
        require_keys(row, {"id", "title", "active"})
        if not subject_id(row["id"]) or row["id"].casefold() in seen:
            raise NuError("invalid_config", "Unsafe or duplicate subject ID.")
        text_field(row["title"], "subject title", 160)
        if type(row["active"]) is not bool:
            raise NuError("invalid_config", "Subject active must be boolean.")
        seen.add(row["id"].casefold())
    return value


class Files:
    """Only fixed relative paths are used; symlinks are never followed."""

    def __init__(self, root: str | Path):
        self.root = Path(root).absolute()
        if self.root.is_symlink() or not self.root.is_dir():
            raise NuError("unsafe_root", "Root must be a real directory.")

    def path(self, relative: str, parents: bool = False) -> Path:
        parts = relative.split("/")
        if not parts or any(p in ("", ".", "..") or "\\" in p or ":" in p for p in parts):
            raise NuError("unsafe_path")
        current = self.root
        for index, part in enumerate(parts):
            current = current / part
            if current.is_symlink():
                raise NuError("unsafe_path", "Symlink in managed path.")
            if index < len(parts) - 1:
                if not current.exists() and parents:
                    current.mkdir(exist_ok=True)
                if current.exists() and not current.is_dir():
                    raise NuError("unsafe_path", "Non-directory path component.")
        return current

    def read(self, relative: str, limit: int = MAX_SOURCE_BYTES) -> bytes:
        path = self.path(relative)
        flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
        try:
            fd = os.open(path, flags)
        except FileNotFoundError as exc:
            raise NuError("missing_file", relative) from exc
        with os.fdopen(fd, "rb") as handle:
            info = os.fstat(handle.fileno())
            if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                raise NuError("unsafe_path", "Expected a regular, non-hardlinked file.")
            if info.st_size > limit:
                raise NuError("file_too_large", relative)
            data = handle.read(limit + 1)
            if len(data) > limit:
                raise NuError("file_too_large", relative)
            return data

    def exists(self, relative: str) -> bool:
        return self.path(relative).exists()

    def write(self, relative: str, data: bytes, expected: bytes | None = None) -> None:
        if not (relative == HISTORY or relative in ("runtime/state.json", "runtime/notes-index.json",
                "runtime/review.json", "runtime/progress.json", "reports/progress.svg", "reports/progress.html")
                or relative.startswith(("runtime/subjects/", "runtime/notes/", "runtime/receipts/",
                                        "runtime/questions/", "runtime/question-index/"))):
            raise NuError("unmanaged_write")
        path = self.path(relative, parents=True)
        old = self.read(relative) if path.exists() else None
        if expected is not None and old != expected:
            raise NuError("source_changed", "Source changed outside the runtime lock.")
        if old == data:
            return
        mode = stat.S_IMODE(path.stat().st_mode) if path.exists() else 0o644
        fd, temporary = tempfile.mkstemp(prefix=".nu-runtime-", dir=path.parent)
        try:
            with os.fdopen(fd, "wb") as handle:
                handle.write(data)
                handle.flush()
                os.fsync(handle.fileno())
            os.chmod(temporary, mode)
            # Recheck before replacement; cooperative writers also hold the lock.
            self.path(relative)
            if expected is not None and self.read(relative) != expected:
                raise NuError("source_changed", "Source changed before replacement.")
            os.replace(temporary, path)
            if os.name != "nt":
                directory = os.open(path.parent, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
                try:
                    os.fsync(directory)
                finally:
                    os.close(directory)
        finally:
            if os.path.exists(temporary):
                os.unlink(temporary)

    def entries(self, relative: str, *, visible_only: bool = False) -> list[Path]:
        path = self.path(relative)
        if not path.exists():
            return []
        if not path.is_dir():
            raise NuError("unsafe_path", "Expected directory.")
        entries = sorted((p for p in path.iterdir() if not visible_only or not p.name.startswith(".")),
                         key=lambda p: p.name)
        if any(p.is_symlink() for p in entries):
            raise NuError("unsafe_path", "Symlink in input/output directory.")
        return entries

    @contextlib.contextmanager
    def lock(self, timeout: float = 10.0):
        path = self.path("runtime/.lock", parents=True)
        fd = os.open(path, os.O_RDWR | os.O_CREAT | getattr(os, "O_NOFOLLOW", 0), 0o600)
        acquired = False
        try:
            info = os.fstat(fd)
            if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                raise NuError("unsafe_path", "Unsafe lock file.")
            if info.st_size == 0:
                os.write(fd, b"\0")
            deadline = time.monotonic() + timeout
            while True:
                try:
                    if os.name == "nt":
                        import msvcrt
                        os.lseek(fd, 0, os.SEEK_SET)
                        msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
                    else:
                        import fcntl
                        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    acquired = True
                    break
                except (BlockingIOError, OSError):
                    if time.monotonic() >= deadline:
                        raise NuError("lock_busy", "Another runtime process holds the lock.")
                    time.sleep(0.05)
            yield
        finally:
            if acquired:
                if os.name == "nt":
                    import msvcrt
                    os.lseek(fd, 0, os.SEEK_SET)
                    msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)
                else:
                    import fcntl
                    fcntl.flock(fd, fcntl.LOCK_UN)
            os.close(fd)


class History:
    def __init__(self, raw: bytes, subjects: tuple[str, ...]):
        self.raw = raw
        self.subjects = subjects
        self.registered_subjects: set[str] = set()
        self.events: list[dict] = []
        self.by_id: dict[str, dict] = {}
        self.latest: dict[str, dict] = {}
        self.legacy_latest: dict[str, dict] = {}
        self.questions = questions.Registry(subjects)
        self.sessions: dict[str, dict] = {}
        self.current_session: dict | None = None
        self.event_sessions: dict[str, str | None] = {}
        for line in raw.splitlines():
            if not line.strip():
                raise NuError("invalid_history", "Blank chronology line.")
            event = parse_json(line)
            self.add(event)

    def add(self, event: dict) -> None:
        if (not isinstance(event, dict) or type(event.get("seq")) is not int
                or event["seq"] != len(self.events) + 1):
            raise NuError("invalid_history", "Chronology seq must start at 1 and be contiguous.")
        identity = event.get("id")
        if not isinstance(identity, str) or not identity or identity in self.by_id:
            raise NuError("invalid_history", "Missing or duplicate chronology ID.")
        runtime_tagged = "runtime_request_sha256" in event or "runtime_schema_version" in event
        if runtime_tagged:
            self.validate_runtime_event(event)
        try:
            next_questions = self.questions.changed(event)
        except questions.QuestionError as exc:
            raise NuError("invalid_history", exc.message) from exc
        if event.get("type") == "session_start":
            session_id = event.get("session_id")
            if (not isinstance(session_id, str) or not SESSION_ID.fullmatch(session_id)
                    or session_id in self.sessions or event.get("mode") not in ("normal", "short", "fast")):
                raise NuError("invalid_history", "Invalid session boundary.")
            recorded = event.get("last_checkpoint_seq_by_subject", {})
            if not isinstance(recorded, dict) or any(s not in self.subjects for s in recorded):
                raise NuError("invalid_history", "Historical subjects must remain registered.")
            self.sessions[session_id] = event
            self.current_session = event
            self.registered_subjects.update(event.get("last_checkpoint_seq_by_subject", {}))
        elif event.get("type") == "checkpoint":
            if event.get("subject") not in self.subjects:
                raise NuError("invalid_history", "Unknown chronology subject.")
            if event.get("runtime_updates_checkpoint", True) is not False:
                self.latest[event["subject"]] = event
                if event.get("runtime_schema_version", 1) == 1:
                    self.legacy_latest[event["subject"]] = event
        else:
            raise NuError("invalid_history", "Unsupported chronology event type.")
        self.events.append(event)
        self.by_id[identity] = event
        self.event_sessions[identity] = self.session_id
        self.questions = next_questions

    def validate_runtime_event(self, event: dict) -> None:
        """Check new-format records strictly while retaining legacy semantics."""
        if (not isinstance(event.get("runtime_request_sha256"), str)
                or not HASH.fullmatch(event["runtime_request_sha256"])
                or type(event.get("runtime_schema_version")) is not int
                or event["runtime_schema_version"] not in (1, 2, 3) or not safe_id(event.get("id"))):
            raise NuError("invalid_history", "Invalid runtime provenance.")
        try:
            if event.get("type") == "checkpoint":
                payload_names = {
                    "unit", "source", "last_student_action", "result", "next",
                    "lesson_state", "confidence", "evidence", "occurred_at",
                    "reconstructed", "corrects_session_id",
                    "question_ops", "topic_refs", "observations",
                }
                validate_request({
                    "schema_version": event["runtime_schema_version"], "request_id": event["id"], "type": "checkpoint",
                    "role": "curator" if event.get("reconstructed") is True else "teacher",
                    "subject": event.get("subject"), "expected_session_id": self.session_id,
                    "expected_checkpoint_id": None,
                    "payload": {k: event[k] for k in payload_names if k in event},
                }, event["id"], self.subjects)
                if "session_id" not in event or event["session_id"] != self.session_id:
                    raise NuError("invalid_history", "Runtime checkpoint has an incorrect active session.")
                correction = event.get("corrects_session_id")
                if correction is not None and correction not in self.sessions:
                    raise NuError("invalid_history", "Runtime correction references an unknown session.")
                updates = event.get("runtime_updates_checkpoint")
                if type(updates) is not bool or updates != (correction is None or correction == self.session_id):
                    raise NuError("invalid_history", "Invalid continuation flag.")
            elif event.get("type") == "session_start":
                payload = {"mode": event.get("mode"), "explicit_start": True,
                           "source": event.get("trigger_source")}
                if "fast_subjects" in event:
                    payload["fast_subjects"] = event["fast_subjects"]
                validate_request({
                    "schema_version": event["runtime_schema_version"], "request_id": event["id"], "type": "session_start",
                    "role": "curator", "expected_session_id": self.session_id, "payload": payload,
                }, event["id"], self.subjects)
                next_number = max((int(x[1:]) for x in self.sessions), default=0) + 1
                if event.get("session_id") != "S" + str(next_number).zfill(4) or event.get("source") != "curator":
                    raise NuError("invalid_history", "Invalid runtime session identity.")
                recorded = event.get("last_checkpoint_seq_by_subject")
                if not isinstance(recorded, dict):
                    raise NuError("invalid_history", "Missing session checkpoint snapshot.")
                registered = event.get("subject_ids_at_open", list(recorded))
                if (not isinstance(registered, list)
                        or any(not isinstance(s, str) or s not in self.subjects for s in registered)
                        or len(registered) != len(set(registered))
                        or set(registered) != set(recorded)
                        or not (self.registered_subjects | set(self.latest)) <= set(registered)):
                    raise NuError("invalid_history", "Invalid historical subject registry.")
                snapshot = {s: self.latest[s]["seq"] if s in self.latest else None for s in registered}
                if recorded != snapshot:
                    raise NuError("invalid_history", "Invalid session checkpoint snapshot.")
                awards = event.get("tp_v4_award_ids_at_open")
                if (not isinstance(awards, list) or any(not isinstance(x, str) or not x for x in awards)
                        or len(awards) != len(set(awards))):
                    raise NuError("invalid_history", "Invalid session award snapshot.")
            else:
                raise NuError("invalid_history", "Unsupported runtime event.")
        except NuError as exc:
            raise NuError("invalid_history", exc.message) from exc

    @property
    def session_id(self) -> str | None:
        return self.current_session["session_id"] if self.current_session else None


def validate_request(request: Any, identity: str, subjects: tuple[str, ...]) -> dict:
    common = {"schema_version", "request_id", "type", "role", "payload"}
    optional = {"expected_session_id", "expected_session_request_id", "depends_on"}
    if isinstance(request, dict) and request.get("type") == "checkpoint":
        common |= {"subject"}
        optional |= {"expected_checkpoint_id", "expected_checkpoint_request_id"}
    require_keys(request, common, optional)
    if (type(request["schema_version"]) is not int or request["schema_version"] not in (1, 2, 3)
            or (request["type"] != "checkpoint" and request["schema_version"] != 1)):
        raise NuError("unsupported_schema")
    if request["request_id"] != identity or not safe_id(identity):
        raise NuError("request_id_mismatch")
    if request["type"] not in ("checkpoint", "session_start") or request["role"] not in ("teacher", "curator"):
        raise NuError("invalid_operation")
    for kind in ("session", "checkpoint") if request["type"] == "checkpoint" else ("session",):
        direct, indirect = "expected_" + kind + "_id", "expected_" + kind + "_request_id"
        if (direct in request) == (indirect in request):
            raise NuError("invalid_precondition", "Exactly one expected " + kind + " reference is required.")
        if indirect in request and not safe_id(request[indirect]):
            raise NuError("invalid_precondition")
        if direct in request:
            value = request[direct]
            if value is not None:
                text_field(value, direct, 256)
                if kind == "session" and not SESSION_ID.fullmatch(value):
                    raise NuError("invalid_precondition")
    dependencies = request.get("depends_on", [])
    if (not isinstance(dependencies, list) or len(dependencies) > 32
            or any(not safe_id(x) for x in dependencies) or len(set(dependencies)) != len(dependencies)):
        raise NuError("invalid_dependencies")
    payload = request["payload"]
    if request["type"] == "checkpoint":
        if request["subject"] not in subjects:
            raise NuError("invalid_subject")
        required = {"unit", "source", "last_student_action", "result", "next", "lesson_state", "confidence"}
        extra = {"evidence", "occurred_at", "reconstructed", "corrects_session_id"}
        if request["schema_version"] >= 2:
            extra |= {"question_ops", "topic_refs"}
        if request["schema_version"] == 3:
            extra.add("observations")
        require_keys(payload, required, extra)
        if request["schema_version"] >= 2:
            try:
                questions.validate_payload(payload, subjects)
            except questions.QuestionError as exc:
                raise NuError(exc.code, exc.message) from exc
        if "observations" in payload:
            if (not isinstance(payload["observations"], list) or len(payload["observations"]) > 20
                    or any(not isinstance(item, dict) for item in payload["observations"])):
                raise NuError("invalid_observations")
        for name in required:
            text_field(payload[name], name, 160 if name in ("unit", "lesson_state") else MAX_FIELDS_TEXT,
                       nullable=name == "next")
        if payload["lesson_state"] not in ("in_progress", "accepted", "paused", "done", "awaiting_student", "not_started"):
            raise NuError("invalid_lesson_state")
        if "evidence" in payload:
            if not isinstance(payload["evidence"], list) or len(payload["evidence"]) > 20:
                raise NuError("invalid_evidence")
            for item in payload["evidence"]:
                text_field(item, "evidence", 2000)
        if "occurred_at" in payload:
            text_field(payload["occurred_at"], "occurred_at", 64, nullable=True)
        if "reconstructed" in payload and type(payload["reconstructed"]) is not bool:
            raise NuError("invalid_reconstruction")
        reconstructed = payload.get("reconstructed", False)
        if reconstructed != (request["role"] == "curator"):
            raise NuError("invalid_role", "Only curator reconstruction may create a curator checkpoint.")
        if "corrects_session_id" in payload:
            if not reconstructed or not isinstance(payload["corrects_session_id"], str) or not SESSION_ID.fullmatch(payload["corrects_session_id"]):
                raise NuError("invalid_reconstruction")
    else:
        require_keys(payload, {"mode", "explicit_start", "source"}, {"fast_subjects"})
        if request["role"] != "curator" or payload["explicit_start"] is not True:
            raise NuError("invalid_role", "A session requires an explicit curator start.")
        if payload["mode"] not in ("normal", "short", "fast"):
            raise NuError("invalid_mode")
        text_field(payload["source"], "source", 2000)
        if payload["mode"] == "fast":
            selected = payload.get("fast_subjects")
            if (not isinstance(selected, list) or not selected or len(selected) > len(subjects)
                    or any(s not in subjects for s in selected) or len(set(selected)) != len(selected)):
                raise NuError("invalid_fast_subjects")
        elif "fast_subjects" in payload:
            raise NuError("unsupported_fields", "fast_subjects is only valid in fast mode.")
    return request


def dependencies(request: dict) -> set[str]:
    result = set(request.get("depends_on", []))
    for field in ("expected_session_request_id", "expected_checkpoint_request_id"):
        if field in request:
            result.add(request[field])
    return result


class Runtime:
    def __init__(self, root: str | Path):
        self.files = Files(root)

    def configuration(self) -> dict:
        return validate_config(parse_json(self.files.read(CONFIG)))

    def subjects(self) -> tuple[str, ...]:
        return tuple(row["id"] for row in self.configuration()["subjects"])

    def init(self) -> dict:
        """Create missing inputs only; never reset learner data or guess subjects."""
        defaults = {
            CONFIG: document({"schema_version": 1, "subjects": []}),
            SKILLS: document({"schema_version": 1, "skills": []}),
            HISTORY: b"",
            AWARDS: document({"events": []}),
            CONTROL: document({"pending_evidence": [], "last_displayed_map": {"award_ids": []}}),
        }
        with self.files.lock():
            present = {path: self.files.read(path) for path in defaults if self.files.exists(path)}
            config = validate_config(parse_json(present.get(CONFIG, defaults[CONFIG])))
            if CONFIG not in present and present.get(HISTORY):
                raise NuError("missing_configuration", "Restore the subject registry before initializing existing history.")
            history = History(present.get(HISTORY, b""), tuple(row["id"] for row in config["subjects"]))
            awards = parse_json(present.get(AWARDS, defaults[AWARDS]))
            self.award_ids(awards)
            control = parse_json(present.get(CONTROL, defaults[CONTROL]))
            self.pending_evidence(control)
            # Missing sources after learning has begun are data loss, not an
            # invitation to manufacture a fresh empty ledger.
            anchor = control.get("last_displayed_map")
            established = bool(history.events or awards["events"] or control.get("pending_evidence")
                               or (isinstance(anchor, dict) and anchor.get("award_ids"))
                               or any(p.suffix == ".json" for p in self.files.entries("runtime/receipts")))
            if self.files.exists("runtime/state.json"):
                previous = parse_json(self.files.read("runtime/state.json"))
                if not isinstance(previous, dict):
                    raise NuError("invalid_state")
                freshness = previous.get("freshness", {})
                if not isinstance(freshness, dict):
                    raise NuError("invalid_state")
                established = established or bool(previous.get("current_session")
                                                 or freshness.get("last_seq"))
            if established and set(defaults) - present.keys():
                raise NuError("incomplete_existing_state", "Restore missing sources from Git; init cannot reset prior learning.")
            try:
                skills = learning.validate_skills(parse_json(present.get(SKILLS, defaults[SKILLS])), config["subjects"])
                learning.projections(history.events, skills, awards, control)
            except learning.LearningError as exc:
                raise NuError(exc.code, exc.message) from exc
            created = []
            for relative, content in defaults.items():
                if relative in present:
                    continue
                path = self.files.path(relative, parents=True)
                try:
                    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0), 0o644)
                except FileExistsError:
                    continue
                with os.fdopen(fd, "wb") as handle:
                    handle.write(content)
                    handle.flush()
                    os.fsync(handle.fileno())
                created.append(relative)
            # Validate any independently-created input as well before projecting.
            self.sources()
            result = self._build()
            return {"status": "initialized", "created": created, "last_seq": result["last_seq"]}

    @staticmethod
    def award_ids(awards: Any) -> list[str]:
        if not isinstance(awards, dict) or not isinstance(awards.get("events"), list):
            raise NuError("invalid_awards")
        identities = []
        for award in awards["events"]:
            if not isinstance(award, dict) or not isinstance(award.get("id"), str) or not award["id"]:
                raise NuError("invalid_awards")
            identities.append(award["id"])
        if len(identities) != len(set(identities)):
            raise NuError("invalid_awards", "Duplicate award ID.")
        return identities

    @staticmethod
    def pending_evidence(control: Any) -> list:
        if not isinstance(control, dict) or not isinstance(control.get("pending_evidence", []), list):
            raise NuError("invalid_control")
        return control.get("pending_evidence", [])

    def sources(self) -> tuple[History, list[str], list, dict]:
        config_raw = self.files.read(CONFIG)
        config = validate_config(parse_json(config_raw))
        history_raw = self.files.read(HISTORY)
        history = History(history_raw, tuple(row["id"] for row in config["subjects"]))
        awards_raw = self.files.read(AWARDS)
        awards = parse_json(awards_raw)
        identities = self.award_ids(awards)
        control_raw = self.files.read(CONTROL)
        control = parse_json(control_raw)
        pending_evidence = self.pending_evidence(control)
        skills_raw = self.files.read(SKILLS)
        try:
            skills = learning.validate_skills(parse_json(skills_raw), config["subjects"])
            learning.projections(history.events, skills, awards, control)
        except learning.LearningError as exc:
            raise NuError(exc.code, exc.message) from exc
        sources = {
            "config": {"path": CONFIG, "sha256": digest(config_raw), "subjects": len(config["subjects"])},
            "history": {"path": HISTORY, "sha256": digest(history_raw),
                        "bytes": len(history_raw), "events": len(history.events)},
            "awards": {"path": AWARDS, "sha256": digest(awards_raw), "count": len(identities)},
            "control": {"path": CONTROL, "sha256": digest(control_raw)},
            "skills": {"path": SKILLS, "sha256": digest(skills_raw), "count": len(skills)},
            "runtime_code": {"version": VERSION, "modules": [
                {"path": "scripts/" + path.name, "sha256": digest(path.read_bytes())}
                for path in (Path(__file__).resolve(), _questions_path, _learning_path)]},
        }
        return history, identities, pending_evidence, sources

    def learning_projections(self, events: list[dict], as_of: str | None = None) -> dict[str, bytes]:
        try:
            skills = learning.validate_skills(parse_json(self.files.read(SKILLS)), self.configuration()["subjects"])
            return learning.projections(events, skills, parse_json(self.files.read(AWARDS)),
                                        parse_json(self.files.read(CONTROL)), as_of=as_of)
        except learning.LearningError as exc:
            raise NuError(exc.code, exc.message) from exc

    def inbox(self) -> dict[str, dict]:
        result = {}
        subjects = self.subjects()
        casefold_ids = set()
        for path in self.files.entries("runtime/inbox"):
            if path.suffix != ".json":
                continue
            identity = path.stem
            if not safe_id(identity) or not path.is_file():
                raise NuError("unsafe_request_filename")
            if identity.casefold() in casefold_ids:
                raise NuError("unsafe_request_filename", "Case-colliding request names.")
            casefold_ids.add(identity.casefold())
            if len(result) >= MAX_REQUESTS:
                raise NuError("too_many_requests")
            relative = "runtime/inbox/" + path.name
            try:
                raw = self.files.read(relative, MAX_REQUEST_BYTES)
            except NuError as exc:
                if exc.code != "file_too_large":
                    raise
                # Do not read an unbounded payload merely to hash it.
                result[identity] = {"sha256": None, "body": None, "error": exc}
                continue
            body = None
            request_hash = digest(raw)
            error = None
            try:
                body = parse_json(raw)
                request_hash = digest(canonical(body))
                validate_request(body, identity, subjects)
            except NuError as exc:
                error = exc
            result[identity] = {"sha256": request_hash, "body": body, "error": error}
        return result

    def receipt_path(self, identity: str) -> str:
        if not safe_id(identity):
            raise NuError("unsafe_request_id")
        return "runtime/receipts/" + identity + ".json"

    def read_receipt(self, identity: str) -> dict | None:
        relative = self.receipt_path(identity)
        if not self.files.exists(relative):
            return None
        receipt = parse_json(self.files.read(relative, 16384))
        if (not isinstance(receipt, dict) or receipt.get("schema_version") != 1
                or receipt.get("request_id") != identity
                or receipt.get("status") not in ("applied", "rejected", "pending")):
            raise NuError("invalid_receipt")
        return receipt

    @staticmethod
    def receipt(identity: str, request_hash: str | None, status: str,
                error: str | None = None, **fields: Any) -> dict:
        result = {"schema_version": 1, "request_id": identity,
                  "request_sha256": request_hash, "status": status,
                  "confirmation_scope": "local_repository"}
        result.update(fields)
        if error:
            result["error"] = {"code": error}
        return result

    def applied_receipt(self, history: History, event: dict) -> dict:
        return self.receipt(
            event["id"], event["runtime_request_sha256"], "applied",
            event_id=event["id"], seq=event["seq"],
            session_id=event.get("session_id", history.event_sessions[event["id"]]),
            effective_session_id=event.get("corrects_session_id",
                                          event.get("session_id", history.event_sessions[event["id"]])),
            updates_checkpoint=event.get("runtime_updates_checkpoint", event["type"] == "checkpoint"),
            request_schema_version=event["runtime_schema_version"],
        )

    def existing_result(self, identity: str, item: dict, history: History) -> dict | None:
        event = history.by_id.get(identity)
        if event is not None:
            if event.get("runtime_request_sha256") == item["sha256"] and item["sha256"] is not None:
                return self.applied_receipt(history, event)
            return self.receipt(identity, item["sha256"], "rejected", "request_id_collision",
                                existing_event_id=event["id"], existing_seq=event["seq"],
                                bound_request_sha256=event.get("runtime_request_sha256"))
        old = self.read_receipt(identity)
        if old:
            bound = old.get("bound_request_sha256", old.get("request_sha256"))
            if bound != item["sha256"]:
                return self.receipt(identity, item["sha256"], "rejected", "request_id_collision",
                                    bound_request_sha256=bound)
            if old["status"] == "applied":
                return self.receipt(identity, item["sha256"], "rejected", "receipt_history_mismatch",
                                    bound_request_sha256=bound)
            if old["status"] == "rejected":
                return old
        return None

    @staticmethod
    def reference(request: dict, kind: str, history: History, results: dict) -> str | None:
        direct, indirect = "expected_" + kind + "_id", "expected_" + kind + "_request_id"
        if direct in request:
            return request[direct]
        receipt = results[request[indirect]]
        event = history.by_id.get(receipt.get("event_id"))
        expected_type = "session_start" if kind == "session" else "checkpoint"
        if event is None or event["type"] != expected_type:
            raise NuError("invalid_dependency_type")
        if kind == "checkpoint" and event["subject"] != request["subject"]:
            raise NuError("invalid_dependency_subject")
        return event["session_id"] if kind == "session" else event["id"]

    def make_event(self, request: dict, request_hash: str, history: History,
                   award_ids: list[str], results: dict) -> dict:
        if self.reference(request, "session", history, results) != history.session_id:
            raise NuError("stale_session")
        payload = request["payload"]
        event = {"seq": len(history.events) + 1, "id": request["request_id"],
                 "type": request["type"], "runtime_schema_version": request["schema_version"],
                 "runtime_request_sha256": request_hash}
        if request["type"] == "checkpoint":
            if history.session_id is None:
                raise NuError("no_active_session", "A checkpoint requires an explicit curator session first.")
            active = {row["id"] for row in self.configuration()["subjects"] if row["active"]}
            if request["subject"] not in active and request["role"] != "curator":
                raise NuError("inactive_subject", "Resume the subject in the roadmap before continuing lessons.")
            current = history.latest.get(request["subject"])
            if self.reference(request, "checkpoint", history, results) != (current["id"] if current else None):
                raise NuError("stale_checkpoint")
            target = payload.get("corrects_session_id")
            if target is not None and target not in history.sessions:
                raise NuError("unknown_correction_session")
            event.update(payload)
            event.update(subject=request["subject"], session_id=history.session_id,
                         runtime_updates_checkpoint=(target is None or target == history.session_id))
        else:
            next_number = max((int(x[1:]) for x in history.sessions), default=0) + 1
            event.update(
                session_id="S" + str(next_number).zfill(4), source="curator",
                mode=payload["mode"], trigger_source=payload["source"],
                subject_ids_at_open=list(history.subjects),
                last_checkpoint_seq_by_subject={
                    subject: history.latest[subject]["seq"] if subject in history.latest else None
                    for subject in history.subjects
                },
                tp_v4_award_ids_at_open=list(award_ids),
            )
            if payload["mode"] == "fast":
                active = {row["id"] for row in self.configuration()["subjects"] if row["active"]}
                if any(subject not in active for subject in payload["fast_subjects"]):
                    raise NuError("inactive_subject")
                event["fast_subjects"] = list(payload["fast_subjects"])
        try:
            history.questions.changed(event)
        except questions.QuestionError as exc:
            raise NuError(exc.code, exc.message) from exc
        # Validate curriculum references, observation dates and review semantics
        # against the prospective history before making any event durable.
        self.learning_projections(history.events + [event])
        return event

    def append(self, history: History, event: dict) -> None:
        raw = history.raw
        new_raw = raw + (b"\n" if raw and not raw.endswith(b"\n") else b"") + canonical(event) + b"\n"
        History(new_raw, history.subjects)
        # Atomic replacement preserves the entire existing byte prefix.
        self.files.write(HISTORY, new_raw, expected=raw)
        history.add(event)
        history.raw = new_raw

    def write_receipt(self, receipt: dict) -> None:
        self.files.write(self.receipt_path(receipt["request_id"]), document(receipt))

    def process(self, selected: str | None = None) -> Any:
        with self.files.lock():
            history, award_ids, _, _ = self.sources()
            inbox = self.inbox()
            if selected is not None and selected not in inbox:
                raise NuError("unknown_request")
            results: dict[str, dict] = {}
            remaining = {}
            for identity, item in inbox.items():
                previous = self.existing_result(identity, item, history)
                if previous is not None:
                    results[identity] = previous
                elif item["error"]:
                    results[identity] = self.receipt(identity, item["sha256"], "rejected", item["error"].code)
                else:
                    remaining[identity] = item
                if identity in results:
                    self.write_receipt(results[identity])
            while remaining:
                ready = [key for key, item in remaining.items()
                         if not (dependencies(item["body"]) & remaining.keys())]
                if not ready:
                    for identity, item in remaining.items():
                        results[identity] = self.receipt(identity, item["sha256"], "rejected", "dependency_cycle")
                        self.write_receipt(results[identity])
                    break
                # Complete available old-session checkpoints before a boundary.
                # New-session checkpoints must refer to their start request.
                identity = min(ready, key=lambda key: (remaining[key]["body"]["type"] != "checkpoint", key))
                item = remaining.pop(identity)
                request = item["body"]
                dep_results = {}
                for dependency in dependencies(request):
                    dep_results[dependency] = results.get(dependency) or self.read_receipt(dependency)
                    dep = dep_results[dependency]
                    if dep and dep["status"] == "applied":
                        dep_event = history.by_id.get(dep.get("event_id"))
                        if (dep_event is None or dep_event.get("runtime_request_sha256") != dep.get("request_sha256")):
                            dep_results[dependency] = self.receipt(
                                dependency, dep.get("request_sha256"), "rejected", "receipt_history_mismatch")
                missing = [key for key, value in dep_results.items() if value is None]
                if missing:
                    receipt = self.receipt(identity, item["sha256"], "pending", "missing_dependency",
                                           waiting_for=sorted(missing))
                elif any(value["status"] == "rejected" for value in dep_results.values()):
                    receipt = self.receipt(identity, item["sha256"], "rejected", "dependency_rejected")
                elif any(value["status"] != "applied" for value in dep_results.values()):
                    receipt = self.receipt(identity, item["sha256"], "pending", "dependency_pending",
                                           waiting_for=sorted(key for key, value in dep_results.items()
                                                              if value["status"] != "applied"))
                else:
                    try:
                        event = self.make_event(request, item["sha256"], history, award_ids,
                                                {**dep_results, **results})
                    except NuError as exc:
                        receipt = self.receipt(identity, item["sha256"], "rejected", exc.code)
                    else:
                        self.append(history, event)
                        receipt = self.applied_receipt(history, event)
                results[identity] = receipt
                self.write_receipt(receipt)
            self._build()
            return results[selected] if selected else {"receipts": list(results.values())}

    @staticmethod
    def headings(text: str) -> list[dict]:
        result = []
        fence: tuple[str, int] | None = None
        previous = ""
        for number, line in enumerate(text.splitlines(), 1):
            stripped = line.lstrip(" ")
            indent = len(line) - len(stripped)
            if indent <= 3 and stripped and stripped[0] in (chr(96), "~"):
                char = stripped[0]
                length = len(stripped) - len(stripped.lstrip(char))
                if length >= 3:
                    if fence is None:
                        fence = (char, length)
                    elif char == fence[0] and length >= fence[1] and not stripped[length:].strip():
                        fence = None
                    previous = ""
                    continue
            if fence is not None or indent >= 4:
                previous = ""
                continue
            match = re.match(r"^(#{1,6})(?:[ \t]+|$)(.*)$", stripped)
            if match:
                title = re.sub(r"[ \t]+#+[ \t]*$", "", match[2]).strip()
                result.append({"line": number, "level": len(match[1]), "title": title})
                previous = ""
            elif previous.strip() and re.fullmatch(r"(?:=+|-+)[ \t]*", stripped):
                result.append({"line": number - 1, "level": 1 if stripped[0] == "=" else 2,
                               "title": previous.strip()})
                previous = ""
            else:
                previous = line
            if len(result) > 4096:
                raise NuError("too_many_note_headings")
        return result

    def note_paths(self) -> list[Path]:
        folders = ["05_Конспекты"]
        notes = []
        while folders:
            for path in self.files.entries(folders.pop(), visible_only=True):
                if path.is_dir():
                    if path.name != "__MACOSX":
                        folders.append(path.relative_to(self.files.root).as_posix())
                elif path.suffix.lower() == ".md" and path.is_file():
                    notes.append(path)
        return sorted(notes, key=lambda path: path.as_posix())

    def note_documents(self) -> tuple[dict[str, bytes], dict]:
        outputs: dict[str, bytes] = {}
        notes = []
        index_names = set()
        for path in self.note_paths():
            stem = path.stem
            if (not stem or stem.startswith(".") or stem.endswith((" ", "."))
                    or any(c in stem for c in '/\\:<>"|?*') or not stem.isprintable()
                    or stem.upper().split(".")[0] in RESERVED_NAMES):
                raise NuError("unsafe_note_filename")
            relative = path.relative_to(self.files.root).as_posix()
            raw = self.files.read(relative, MAX_NOTE_BYTES)
            try:
                text = raw.decode("utf-8-sig")
            except UnicodeError as exc:
                raise NuError("invalid_note_encoding") from exc
            # Root notes retain their public index names. A hidden prefix cannot
            # overlap a root note, and the path hash distinguishes nested names.
            index_name = stem
            if path.parent != self.files.root / "05_Конспекты":
                index_name = ".nested-" + digest(relative.encode("utf-8"))
            portable_name = unicodedata.normalize("NFC", index_name).casefold()
            if portable_name in index_names:
                raise NuError("note_index_collision", relative)
            index_names.add(portable_name)
            index_path = "runtime/notes/" + index_name + ".json"
            headings = self.headings(text)
            meta = {"path": relative, "sha256": digest(raw), "bytes": len(raw),
                    "heading_count": len(headings), "index_path": index_path}
            notes.append(meta)
            outputs[index_path] = document({"schema_version": 1, "runtime_version": VERSION,
                                            "source": meta, "headings": headings})
        index = {"schema_version": 1, "runtime_version": VERSION,
                 "scope": "05_Конспекты/**/*.md (including root; hidden files/folders and __MACOSX excluded)", "notes": notes}
        outputs["runtime/notes-index.json"] = document(index)
        return outputs, index

    def day_plan(self, session: dict | None, registry: dict, inbox: dict) -> tuple[dict, dict]:
        """Only expose assignments for the verified start. A plan never opens a session."""
        if not session:
            return {"status": "no_session"}, {}
        if session["mode"] == "fast":
            return {"status": "not_required"}, {}
        source = {"path": DAY_PLAN}
        try:
            path = self.files.path(DAY_PLAN)
            if not path.exists():
                return {"status": "missing"}, source
            if not path.is_file():
                return {"status": "invalid"}, source
            raw = self.files.read(DAY_PLAN, 128 * 1024)
            source["sha256"] = digest(raw)
            plan = parse_json(raw)
            require_keys(plan, {"schema_version", "start_request_id", "mode", "assignments"})
            if (type(plan["schema_version"]) is not int or plan["schema_version"] != 1
                    or not safe_id(plan["start_request_id"]) or plan["mode"] not in ("normal", "short")):
                return {"status": "invalid"}, source
            if plan["start_request_id"] != session["id"] or plan["mode"] != session["mode"]:
                return {"status": "mismatch"}, source
            rows = plan["assignments"]
            if not isinstance(rows, list) or not rows or len(rows) > len(registry):
                return {"status": "invalid"}, source
            seen = set()
            for row in rows:
                require_keys(row, {"subject", "kind", "goal", "stop"})
                key = row["subject"]
                if (not subject_id(key) or key in seen or not registry.get(key, {}).get("active")
                        or row["kind"] not in ("NEW", "RESTORE", "RET")):
                    return {"status": "invalid"}, source
                seen.add(key)
                for field in ("goal", "stop"):
                    text_field(row[field], field, 500)
        except (NuError, OSError):
            return {"status": "invalid"}, source

        # Use the actual receipt, never the replayed result or a filename supplied by the plan.
        identity = session["id"]
        try:
            receipt = self.read_receipt(identity) or {}
        except (NuError, OSError):
            return {"status": "unconfirmed"}, source
        request_hash = session.get("runtime_request_sha256")
        if (not request_hash or receipt.get("status") != "applied"
                or receipt.get("event_id") != identity or receipt.get("session_id") != session["session_id"]
                or type(receipt.get("seq")) is not int or receipt["seq"] != session["seq"]
                or receipt.get("request_sha256") != request_hash
                or (identity in inbox and inbox[identity]["sha256"] != request_hash)):
            return {"status": "unconfirmed"}, source
        return {"status": "matched", "assignments": rows}, source

    def projections(self, topic_overrides: dict[str, list[str]] | None = None) -> dict[str, bytes]:
        history, _, pending_evidence, sources = self.sources()
        learning_outputs = self.learning_projections(history.events)
        review = parse_json(learning_outputs["runtime/review.json"])
        progress = parse_json(learning_outputs["runtime/progress.json"])
        manual_evidence = [self.evidence_summary(row, {
            "path": CONTROL, "field": "pending_evidence", "index": index,
        }) for index, row in enumerate(pending_evidence)]
        pending_evidence = list(manual_evidence)
        manual_index = {(row["checkpoint_id"], row["skill_id"]): index
                        for index, row in enumerate(manual_evidence)
                        if row.get("checkpoint_id") and row.get("skill_id")}
        for row in [
            self.evidence_summary(row, {"path": "runtime/progress.json", "field": "pending_assessments", "id": row["id"]})
            for row in progress["pending_assessments"]
        ]:
            key = (row["checkpoint_id"], row["skill_id"])
            if key in manual_index:
                previous = pending_evidence[manual_index[key]]
                pending_evidence[manual_index[key]] = {**previous, **row, "manual_details_ref": previous["details_ref"]}
            else:
                pending_evidence.append(row)
        registry = {row["id"]: row for row in self.configuration()["subjects"]}
        inbox = self.inbox()
        request_states = []
        for identity, item in inbox.items():
            receipt = self.existing_result(identity, item, history) or self.read_receipt(identity)
            if receipt is None:
                receipt = self.receipt(identity, item["sha256"], "pending", "unprocessed")
            summary = {"request_id": identity, "status": receipt["status"],
                       "receipt_path": self.receipt_path(identity)}
            if receipt.get("error"):
                summary["error"] = receipt["error"]
            if isinstance(item["body"], dict) and item["body"].get("subject") in history.subjects:
                summary["subject"] = item["body"]["subject"]
            request_states.append(summary)
        outputs, notes_index = self.note_documents()
        outputs.update(learning_outputs)
        note_fingerprints = [{"path": x["path"], "sha256": x["sha256"]} for x in notes_index["notes"]]
        sources["notes"] = {"path": "05_Конспекты/", "file_count": len(note_fingerprints),
                            "sha256": digest(canonical(note_fingerprints))}
        request_fingerprints = [{"request_id": key, "sha256": value["sha256"]} for key, value in inbox.items()]
        sources["inbox"] = {"path": "runtime/inbox/", "request_count": len(inbox),
                            "sha256": digest(canonical(request_fingerprints))}
        receipt_fingerprints = []
        for path in self.files.entries("runtime/receipts"):
            if path.suffix != ".json":
                continue
            if not safe_id(path.stem) or not path.is_file():
                raise NuError("unsafe_receipt_filename")
            raw = self.files.read("runtime/receipts/" + path.name, 16384)
            receipt_fingerprints.append({"request_id": path.stem, "sha256": digest(raw)})
        sources["receipts"] = {"path": "runtime/receipts/", "receipt_count": len(receipt_fingerprints),
                               "sha256": digest(canonical(receipt_fingerprints))}
        day_plan, plan_source = self.day_plan(history.current_session, registry, inbox)
        if plan_source:
            sources["day_plan"] = {**plan_source, "status": day_plan["status"]}
        source_digest = digest(canonical(sources))
        pending = [entry for entry in request_states if entry["status"] == "pending"]
        rejected = [entry for entry in request_states if entry["status"] == "rejected"]
        freshness = {"history": "current_for_recorded_history", "last_seq": len(history.events),
                     "inbox": "pending" if pending else "settled", "pending_count": len(pending),
                     "rejected_count": len(rejected)}
        session = None
        if history.current_session:
            session = {key: history.current_session[key] for key in
                       ("id", "seq", "session_id", "mode", "fast_subjects", "unreconciled_subjects")
                       if key in history.current_session}
        subjects = {}
        for question_id, question in sorted(history.questions.records.items()):
            outputs[history.questions.question_path(question_id)] = document({
                "schema_version": 1, "runtime_version": VERSION,
                # A stable record need not be rewritten after every unrelated
                # checkpoint. The manifest records the freshness of the replay.
                "history_source": {"path": HISTORY, "event_id": question["updated_at"]["event_id"],
                                   "seq": question["updated_at"]["seq"],
                                   "start_line": question["updated_at"]["seq"],
                                   "end_line": question["updated_at"]["seq"]},
                **question,
            })
        for subject in history.subjects:
            checkpoint = history.latest.get(subject)
            compact_checkpoint = checkpoint
            if checkpoint and checkpoint.get("runtime_schema_version", 1) >= 2:
                compact_checkpoint = {key: value for key, value in checkpoint.items()
                                      if key not in ("question_ops", "observations")}
                for field in ("question_ops", "observations"):
                    if field in checkpoint:
                        compact_checkpoint[field + "_ref"] = {
                            "history_path": HISTORY, "event_id": checkpoint["id"], "seq": checkpoint["seq"],
                            "start_line": checkpoint["seq"], "end_line": checkpoint["seq"],
                            "count": len(checkpoint[field]),
                        }
            if compact_checkpoint is not None:
                compact_checkpoint = dict(compact_checkpoint)
                shortened = []
                for field, limit in {"source": 500, "last_student_action": 600, "result": 900,
                                     "next": 600, "confidence": 240}.items():
                    value = compact_checkpoint.get(field)
                    if isinstance(value, str) and len(value) > limit:
                        compact_checkpoint[field] = value[:limit] + "…"
                        shortened.append(field)
                evidence = compact_checkpoint.get("evidence")
                if isinstance(evidence, list) and (len(evidence) > 4 or any(len(x) > 240 for x in evidence)):
                    compact_checkpoint["evidence"] = [x[:240] + ("…" if len(x) > 240 else "") for x in evidence[:4]]
                    shortened.append("evidence")
                if shortened:
                    compact_checkpoint["details_ref"] = {
                        "history_path": HISTORY, "event_id": checkpoint["id"],
                        "start_line": checkpoint["seq"], "end_line": checkpoint["seq"],
                        "shortened_fields": shortened,
                    }
            subject_pending = [x for x in pending if x.get("subject") in (subject, None)]
            subject_rejected = [x for x in rejected if x.get("subject") == subject]
            subject_review = [item for item in review["queue"] if item["subject"] == subject]
            subject_evidence = [item for item in pending_evidence if item.get("subject") == subject
                                or "/" + subject + "/" in str(item.get("source", ""))]
            subject_plan = {"status": day_plan["status"]}
            if "assignments" in day_plan:
                subject_plan["assignments"] = [row for row in day_plan["assignments"] if row["subject"] == subject]
            context = {
                "schema_version": 1, "runtime_version": VERSION, "subject": subject,
                "subject_title": registry[subject]["title"], "subject_active": registry[subject]["active"],
                "source_digest": source_digest, "history_source": sources["history"],
                "freshness": freshness, "current_session": session, "day_plan": subject_plan,
                "checkpoint": compact_checkpoint,
                "checkpoint_effective_session_id": (
                    checkpoint.get("corrects_session_id", checkpoint.get(
                        "session_id", history.event_sessions[checkpoint["id"]])) if checkpoint else None),
                "pending_requests": subject_pending[-20:],
                "pending_requests_meta": self.summary_meta(subject_pending, 20),
                "rejected_requests": subject_rejected[-20:],
                "rejected_requests_meta": self.summary_meta(subject_rejected, 20),
                "pending_evidence": subject_evidence[:8],
                "pending_evidence_meta": {"total_count": len(subject_evidence), "has_more": len(subject_evidence) > 8},
                "shared_pending_evidence_path": "runtime/state.json",
                "notes_index_path": "runtime/notes-index.json",
                "review": {"queue": [{**row, "confirmed_scope": row["confirmed_scope"][:240]
                                      + ("…" if len(row["confirmed_scope"]) > 240 else "")}
                                     for row in subject_review[:8]], "total_count": len(subject_review),
                           "has_more": len(subject_review) > 8, "source_path": "runtime/review.json",
                           "selection": "earliest due_on; compare with the learner's current local date"},
                "progress_path": "runtime/progress.json",
                "questions": history.questions.context(subject, history.legacy_latest.get(subject), HISTORY,
                                                       (topic_overrides or {}).get(subject)),
            }
            outputs[history.questions.index_path(subject)] = document({
                "schema_version": 1, "runtime_version": VERSION, "history_source": sources["history"],
                **history.questions.index(subject),
            })
            relative = "runtime/subjects/" + subject + ".json"
            outputs[relative] = document(context)
            subjects[subject] = {"path": relative, "checkpoint_id": checkpoint["id"] if checkpoint else None,
                                 "title": registry[subject]["title"], "active": registry[subject]["active"],
                                 "checkpoint_seq": checkpoint["seq"] if checkpoint else None,
                                 "questions": {"counts": context["questions"]["counts"],
                                               "index_path": history.questions.index_path(subject)}}
        outputs["runtime/state.json"] = document({
            "schema_version": 1, "runtime_version": VERSION, "source_digest": source_digest,
            "sources": sources, "freshness": freshness, "current_session": session,
            "day_plan": day_plan,
            "subjects": subjects, "pending_requests": pending[-50:],
            "pending_requests_meta": self.summary_meta(pending, 50),
            "rejected_requests": rejected[-50:],
            "rejected_requests_meta": self.summary_meta(rejected, 50),
            "pending_evidence": pending_evidence[:20],
            "pending_evidence_meta": {"total_count": len(pending_evidence), "has_more": len(pending_evidence) > 20,
                                      "source_paths": ["runtime/progress.json", CONTROL]},
            "notes_index_path": "runtime/notes-index.json",
            "progress_policy": "No automatic grading. Curator-accepted evidence is validated and rendered.",
            "learning": {"review_path": "runtime/review.json", "progress_path": "runtime/progress.json",
                         "graph_path": "reports/progress.svg", "report_path": "reports/progress.html",
                         "review_counts": review["counts"]},
            "questions": {"count": len(history.questions.records), "empty_registry_means_no_gaps": False,
                          "record_path_pattern": "runtime/questions/<id>.json",
                          "index_path_pattern": "runtime/question-index/<subject>.json"},
        })
        return outputs

    @staticmethod
    def evidence_summary(row: Any, reference: dict) -> dict:
        """Keep routing and bounded excerpts; full evidence stays addressable."""
        fields = {"id", "checkpoint_id", "skill_id", "subject", "kind", "observed_on",
                  "outcome", "assistance", "evidence", "source", "reason", "status"}
        result = {"details_ref": reference}
        if isinstance(row, dict):
            for key, value in row.items():
                if key in fields and isinstance(value, (str, bool, int, float)):
                    result[key] = value[:240] + ("…" if len(value) > 240 else "") if isinstance(value, str) else value
        else:
            result["summary"] = str(row)[:240]
        return result

    @staticmethod
    def summary_meta(items: list, limit: int) -> dict:
        return {"total_count": len(items), "shown_count": min(len(items), limit),
                "has_more": len(items) > limit, "audit_path": "runtime/receipts/",
                "selection": "last request IDs in lexicographic order, not time order"}

    def _build(self) -> dict:
        outputs = self.projections()
        self.check_question_paths(outputs)
        # These are derived files only. Deleted/renamed notes must not leave a stale index.
        for path in self.files.entries("runtime/notes"):
            relative = "runtime/notes/" + path.name
            if path.suffix == ".json" and relative not in outputs:
                if not path.is_file() or path.stat().st_nlink != 1:
                    raise NuError("unsafe_path")
                path.unlink()
        # Write the manifest last. Its digest identifies a completed projection.
        for relative, data in outputs.items():
            self.files.write(relative, data)
        state = parse_json(outputs["runtime/state.json"])
        return {"status": "built", "source_digest": state["source_digest"],
                "last_seq": state["freshness"]["last_seq"], "files_written": len(outputs)}

    def build(self) -> dict:
        with self.files.lock():
            return self._build()

    def validate(self) -> dict:
        with self.files.lock():
            history, award_ids, _, sources = self.sources()
            return {"status": "valid", "events": len(history.events),
                    "history_sha256": sources["history"]["sha256"], "award_count": len(award_ids)}

    def check(self) -> dict:
        with self.files.lock():
            outputs = self.projections()
            self.check_question_paths(outputs)
            for relative, data in outputs.items():
                if not self.files.exists(relative) or self.files.read(relative) != data:
                    raise NuError("stale_projection", relative)
            for path in self.files.entries("runtime/notes"):
                if path.suffix == ".json" and "runtime/notes/" + path.name not in outputs:
                    raise NuError("stale_projection", "Orphan note index.")
            history, _, _, _ = self.sources()
            for identity, item in self.inbox().items():
                expected = self.existing_result(identity, item, history)
                if expected is not None and self.read_receipt(identity) != expected:
                    raise NuError("stale_receipt", identity)
            state = parse_json(outputs["runtime/state.json"])
            return {"status": "checked", "source_digest": state["source_digest"],
                    "last_seq": state["freshness"]["last_seq"]}

    def check_question_paths(self, outputs: dict[str, bytes]) -> None:
        # Questions are never deleted. An unexplained extra projection must not
        # survive a rollback and look authoritative next to the replayed state.
        for directory in ("runtime/questions", "runtime/question-index"):
            for path in self.files.entries(directory):
                if (path.suffix != ".json" or not path.is_file() or path.stat().st_nlink != 1
                        or directory + "/" + path.name not in outputs):
                    raise NuError("unexpected_question_projection", directory + "/" + path.name)

    def context(self, subject: str, topics: list[str] | None = None) -> dict:
        if subject not in self.subjects():
            raise NuError("invalid_subject")
        if topics is not None:
            try:
                questions.refs(topics)
            except questions.QuestionError as exc:
                raise NuError(exc.code, exc.message) from exc
        with self.files.lock():
            return parse_json(self.projections({subject: topics} if topics is not None else None)[
                "runtime/subjects/" + subject + ".json"])

    def review(self, as_of: str, subject: str | None = None) -> dict:
        """Filter due reviews for an explicit local date without changing files."""
        with self.files.lock():
            history, _, _, _ = self.sources()
            if subject is not None and subject not in history.subjects:
                raise NuError("invalid_subject")
            result = parse_json(self.learning_projections(history.events, as_of=as_of)["runtime/review.json"])
            due = [row for row in result["due"] if subject is None or row["subject"] == subject]
            return {"as_of": as_of, "subject": subject, "due": due, "due_count": len(due)}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    commands = parser.add_subparsers(dest="command", required=True)
    for command in ("init", "validate", "check", "build"):
        commands.add_parser(command)
    process = commands.add_parser("process")
    process.add_argument("--request-id")
    context = commands.add_parser("context")
    context.add_argument("--subject", required=True)
    context.add_argument("--topic", action="append", dest="topics")
    review = commands.add_parser("review")
    review.add_argument("--as-of", required=True)
    review.add_argument("--subject")
    args = parser.parse_args(argv)
    try:
        runtime = Runtime(args.root)
        if args.command == "context":
            result = runtime.context(args.subject, args.topics)
        elif args.command == "review":
            result = runtime.review(args.as_of, args.subject)
        elif args.command == "process":
            if args.request_id is not None and not safe_id(args.request_id):
                raise NuError("unsafe_request_id")
            result = runtime.process(args.request_id)
        else:
            result = getattr(runtime, args.command)()
        print(json.dumps(result, ensure_ascii=False, allow_nan=False))
        return 0
    except (NuError, OSError) as exc:
        code = exc.code if isinstance(exc, NuError) else "filesystem_error"
        print(json.dumps({"status": "error", "error": {"code": code}}, ensure_ascii=False))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
