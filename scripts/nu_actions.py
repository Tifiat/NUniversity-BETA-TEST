#!/usr/bin/env python3
"""Process the durable inbox against fresh main and publish one atomic commit.

All git writes happen in disposable repositories. The caller's checkout, index,
git configuration and credentials are never modified. Requires only Python's
standard library and git; see .github/workflows/nu-runtime.yml for the CI entry.
"""

from __future__ import annotations

import argparse
import base64
import json
import os
from pathlib import Path, PurePosixPath
import stat
import subprocess
import sys
import tempfile
from urllib.parse import urlsplit


CHRONOLOGY = "03_Расписание/Хронология_сессий.jsonl"
EXACT_OUTPUTS = {CHRONOLOGY, "runtime/state.json", "runtime/notes-index.json",
                 "runtime/review.json", "runtime/progress.json", "reports/progress.svg", "reports/progress.html"}
JSON_DIRECTORIES = {
    "runtime/subjects", "runtime/notes", "runtime/receipts",
    "runtime/questions", "runtime/question-index",
}
LOCAL_ONLY = {"runtime/.lock"}
MAX_ATTEMPTS = 3


class TransportError(RuntimeError):
    """Processing or publishing failed; persisted inbox files remain intact."""


def child_environment() -> dict[str, str]:
    # Inherited git overrides could redirect an operation to the user's index.
    environment = {
        key: value for key, value in os.environ.items()
        if not key.startswith("GIT_")
        and key not in {"NU_GITHUB_TOKEN", "GITHUB_TOKEN", "GH_TOKEN"}
    }
    environment.update({
        "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_TERMINAL_PROMPT": "0",
        "PYTHONDONTWRITEBYTECODE": "1",
    })
    return environment


class Git:
    def __init__(self, directory: Path, token: str = "", server: str = "https://github.com"):
        self.directory = directory
        self.token = token
        self.server = server.rstrip("/")
        self.authorization = base64.b64encode(
            f"x-access-token:{token}".encode("utf-8")
        ).decode("ascii") if token else ""

    def run(self, *arguments: str, network: bool = False, check: bool = True) -> subprocess.CompletedProcess[str]:
        environment = child_environment()
        if network and self.token:
            # Config supplied in the environment is not persisted in .git/config
            # or exposed in command arguments. Scope the header to this server.
            environment.update({
                "GIT_CONFIG_COUNT": "1",
                "GIT_CONFIG_KEY_0": f"http.{self.server}/.extraheader",
                "GIT_CONFIG_VALUE_0": f"AUTHORIZATION: basic {self.authorization}",
            })
        try:
            result = subprocess.run(
                ["git", *arguments], cwd=self.directory, env=environment,
                text=True, encoding="utf-8", errors="surrogateescape",
                capture_output=True, timeout=90,
            )
        except (OSError, subprocess.TimeoutExpired) as exc:
            raise TransportError(f"git {arguments[0]} did not complete: {type(exc).__name__}") from exc
        if check and result.returncode:
            detail = (result.stderr or result.stdout).strip()
            for secret in (self.token, self.authorization):
                if secret:
                    detail = detail.replace(secret, "[redacted]")
            raise TransportError(f"git {arguments[0]} failed: {detail}")
        return result


def is_output(path: str) -> bool:
    value = PurePosixPath(path)
    if value.is_absolute() or any(part in {".", ".."} for part in value.parts):
        return False
    if path in EXACT_OUTPUTS:
        return True
    return (
        value.parent.as_posix() in JSON_DIRECTORIES
        and value.suffix == ".json"
        and value.stem not in {"", ".", ".."}
    )


def regular_file(root: Path, relative: str) -> Path:
    """Do not follow a generated symlink, including a symlinked parent."""
    path = root
    for component in PurePosixPath(relative).parts:
        path /= component
        if path.is_symlink():
            raise TransportError(f"Symlink in managed output: {relative}")
    if not path.is_file() or not stat.S_ISREG(path.stat().st_mode):
        raise TransportError(f"Missing or non-regular managed output: {relative}")
    return path


def changed_outputs(git: Git) -> list[str]:
    tracked = git.run("diff", "--name-only", "--no-renames", "-z", "HEAD").stdout
    untracked = git.run("ls-files", "--others", "--exclude-standard", "-z").stdout
    paths = sorted(set(tracked.split("\0") + untracked.split("\0")) - {""} - LOCAL_ONLY)
    unexpected = [path for path in paths if not is_output(path)]
    if unexpected:
        raise TransportError("Processor changed files outside the output allowlist: " + ", ".join(unexpected))
    for path in paths:
        # A renamed/deleted source note removes its obsolete projection. The
        # history, receipts and other managed outputs must never disappear.
        candidate = git.directory / path
        if not candidate.exists() and not candidate.is_symlink() and PurePosixPath(path).parent.as_posix() == "runtime/notes":
            continue
        regular_file(git.directory, path)
    return paths


def run_python(root: Path, *arguments: str) -> None:
    try:
        result = subprocess.run(
            [sys.executable, *arguments], cwd=root, env=child_environment(),
            text=True, encoding="utf-8", errors="replace", capture_output=True, timeout=120,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise TransportError(f"Python command did not complete: {type(exc).__name__}") from exc
    if result.returncode:
        detail = "\n".join(part.strip() for part in (result.stdout, result.stderr) if part.strip())
        raise TransportError(f"Python {' '.join(arguments)} failed (exit {result.returncode}):\n{detail}")


def verify_remote(remote: str, token: str, server: str) -> None:
    if not remote or remote.startswith("-") or "\n" in remote or "\r" in remote:
        raise TransportError("Invalid origin URL")
    url = urlsplit(remote)
    if "://" in remote and (url.username is not None or url.password is not None):
        raise TransportError("Embedded remote credentials are not supported; use NU_GITHUB_TOKEN")
    if token:
        expected = urlsplit(server)
        if url.scheme != "https" or (url.scheme, url.netloc) != (expected.scheme, expected.netloc):
            raise TransportError("Token authentication requires an HTTPS origin on GITHUB_SERVER_URL")


def publish(
    repository: Path,
    *,
    remote: str | None = None,
    branch: str = "main",
    token: str = "",
    server: str = "https://github.com",
    tested_commit: str | None = None,
) -> dict[str, object]:
    """Apply all currently available requests; recompute after a rejected push."""
    source = Git(repository.resolve())
    reference = f"refs/heads/{branch}"
    source.run("check-ref-format", reference)
    if remote is None:
        remote = source.run("remote", "get-url", "origin").stdout.strip()
    verify_remote(remote, token, server)

    with tempfile.TemporaryDirectory(prefix="nu-actions-") as temporary:
        for attempt in range(1, MAX_ATTEMPTS + 1):
            # A new directory per attempt prevents stale generated files or a
            # text-only merge of projections after concurrent input changes.
            checkout = Path(temporary) / f"attempt-{attempt}"
            checkout.mkdir()
            git = Git(checkout, token, server)
            git.run("init", "--quiet")
            git.run("remote", "add", "origin", remote)
            git.run("fetch", "--quiet", "--no-tags", "--depth=1", "origin", reference, network=True)
            git.run("checkout", "--quiet", "--detach", "FETCH_HEAD")
            base = git.run("rev-parse", "HEAD").stdout.strip()
            history = regular_file(checkout, CHRONOLOGY).read_bytes()

            if base != tested_commit:
                run_python(checkout, "-m", "unittest", "discover", "-s", "tests", "-p", "test_*.py")
            for command in ("process", "build", "validate", "check"):
                run_python(checkout, "scripts/nu_runtime.py", command)

            if not regular_file(checkout, CHRONOLOGY).read_bytes().startswith(history):
                raise TransportError("Processor rewrote existing chronology; refusing to publish")
            paths = changed_outputs(git)
            if not paths:
                return {"status": "unchanged", "commit": base, "attempts": attempt, "files": 0}

            git.run("add", "--", *paths)
            git.run("diff", "--cached", "--check")
            git.run(
                "-c", "user.name=github-actions[bot]",
                "-c", "user.email=41898282+github-actions[bot]@users.noreply.github.com",
                "-c", "commit.gpgsign=false", "commit", "--quiet", "-m", "chore(runtime): process inbox and refresh context",
            )
            commit = git.run("rev-parse", "HEAD").stdout.strip()
            result = git.run("push", "--porcelain", "origin", f"HEAD:{reference}", network=True, check=False)
            if not result.returncode:
                return {"status": "updated", "commit": commit, "attempts": attempt, "files": len(paths)}

            # Distinguish a concurrent update from permission/network failures.
            # A push can succeed remotely even when its response is interrupted.
            tip = git.run("ls-remote", "--exit-code", "origin", reference, network=True).stdout.split()[0]
            if tip == commit:
                return {"status": "updated", "commit": commit, "attempts": attempt, "files": len(paths)}
            if tip == base:
                raise TransportError("Push failed without a concurrent main update; check workflow permissions and branch rules")
            if attempt < MAX_ATTEMPTS:
                print(f"Branch advanced; recomputing from current {branch} ({attempt + 1}/{MAX_ATTEMPTS}).", file=sys.stderr)

    raise TransportError(f"Branch changed during all {MAX_ATTEMPTS} attempts; inbox is preserved. Rerun the workflow.")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--remote", help="Origin URL; defaults to the source checkout's origin")
    parser.add_argument("--branch", default="main")
    parser.add_argument("--tested-commit", help="Exact commit already tested by this workflow; newer commits are retested")
    arguments = parser.parse_args()
    try:
        result = publish(
            arguments.repository, remote=arguments.remote, branch=arguments.branch,
            token=os.environ.get("NU_GITHUB_TOKEN", ""),
            server=os.environ.get("GITHUB_SERVER_URL", "https://github.com"),
            tested_commit=arguments.tested_commit,
        )
    except TransportError as exc:
        print(f"Runtime transport failed: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
