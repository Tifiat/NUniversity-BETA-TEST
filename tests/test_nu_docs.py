"""Static package checks; learner content and progress are not constrained."""

from pathlib import Path
import re
import unittest
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]


def static_documents():
    paths = {ROOT / "AGENTS.md", ROOT / "README.md", ROOT / "runtime/README.md"}
    for directory in ("core", "roles", "docs", "templates"):
        paths.update((ROOT / directory).rglob("*.md"))
    return sorted(paths)


def prose(text):
    """Exclude fenced/indented examples and inline code from link checks."""
    fence = None
    lines = []
    for line in text.splitlines():
        marker = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", line)
        if marker:
            run, tail = marker.groups()
            if fence is None:
                fence = (run[0], len(run))
            elif run[0] == fence[0] and len(run) >= fence[1] and not tail.strip():
                fence = None
            continue
        if fence is None and not line.startswith(("    ", "\t")):
            lines.append(line)
    return re.sub(r"(`+).*?\1", "", "\n".join(lines))


def destinations(text):
    visible = prose(text)
    yield from re.findall(r"\[[^\]\n]*\]\(([^\n)]*)\)", visible)
    yield from re.findall(r"^ {0,3}\[[^\]\n]+\]:\s*(.+)$", visible, re.MULTILINE)


class DocumentationTests(unittest.TestCase):
    def test_static_local_markdown_links_resolve(self):
        for document in static_documents():
            self.assertTrue(document.is_file(), str(document.relative_to(ROOT)))
            for destination in destinations(document.read_text(encoding="utf-8")):
                target = destination.strip()
                if target.startswith("<") and ">" in target:
                    target = target[1:target.index(">")]
                else:
                    target = target.split(maxsplit=1)[0] if target else ""
                if not target or any(marker in target for marker in ("<", ">", "{", "}")):
                    continue  # Template placeholders are not concrete targets.
                url = urlsplit(target)
                if url.scheme or url.netloc or not url.path:
                    continue  # External URL or in-page anchor.
                relative = unquote(url.path)
                if not relative.lower().endswith(".md"):
                    continue
                resolved = (document.parent / relative).resolve()
                with self.subTest(document=str(document.relative_to(ROOT)), link=target):
                    self.assertTrue(resolved.is_relative_to(ROOT), "Link leaves repository")
                    self.assertTrue(resolved.is_file(), "Missing local Markdown target")

    def test_static_role_entry_budget(self):
        base = len((ROOT / "AGENTS.md").read_text(encoding="utf-8"))
        base += sum(len(path.read_text(encoding="utf-8")) for path in (ROOT / "core").glob("*.md"))
        roles = sorted((ROOT / "roles").glob("*.md"))
        self.assertTrue(roles, "No role entries")
        for role in roles:
            with self.subTest(role=role.name):
                role_size = base + len(role.read_text(encoding="utf-8"))
                self.assertLessEqual(role_size, 8000)
                if role.name == "teacher.md":
                    subject_size = len((ROOT / "templates/subject.md").read_text(encoding="utf-8"))
                    stages = sorted((role.parent / "lesson").glob("*.md"))
                    self.assertTrue(stages, "Missing teacher stage cards")
                    links = set(destinations(role.read_text(encoding="utf-8")))
                    for stage in stages:
                        with self.subTest(stage=stage.name):
                            self.assertIn(stage.relative_to(role.parent).as_posix(), links)
                            self.assertLessEqual(role_size + subject_size + len(stage.read_text(encoding="utf-8")), 8000)


if __name__ == "__main__":
    unittest.main()
