#!/usr/bin/env python3
"""Fail if an overlay or rule lacks evidence, or if hot LLM-drafted content is unreviewed.

Standard library only. This is a line-oriented check for the restricted YAML subset used
by overlays and rules (top-level keys, block lists, flow lists), not a YAML parser. Full
structural validation is done by JSON Schema in CI.

Rules:
  1. Every overlay, and every rule in a rule pack, needs at least one evidence entry
     with an http(s) URL.
  2. An overlay with tier "hot" and provenance.drafted_by "llm" needs a non-empty
     provenance.reviewed_by.

Usage: check_evidence.py [PATH ...]   (files or directories; default: overlays rules)
Exit code: 0 clean, 1 problems found, 2 usage error.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

URL_RE = re.compile(r"""url:\s*["']?(https?://[^\s"',}\]]+)""")
TOP_KEY_RE = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*):(.*)$")
SUFFIXES = {".yml", ".yaml"}


def top_level_sections(text: str) -> dict[str, tuple[str, list[str]]]:
    """Map each top-level key to (inline value, indented body lines)."""
    sections: dict[str, tuple[str, list[str]]] = {}
    current: str | None = None
    for line in text.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        m = TOP_KEY_RE.match(line)
        if m:
            current = m.group(1)
            inline = re.sub(r"\s+#.*$", "", m.group(2)).strip().strip("\"'")
            sections[current] = (inline, [])
        elif current is not None:
            sections[current][1].append(line)
    return sections


def nested_value(body: list[str], key: str) -> tuple[str, list[str]]:
    """Find `key:` inside a section body. Return (inline value, list items)."""
    for i, line in enumerate(body):
        m = re.match(rf"^(\s+){re.escape(key)}:(.*)$", line)
        if not m:
            continue
        indent = len(m.group(1))
        inline = re.sub(r"\s+#.*$", "", m.group(2)).strip()
        items: list[str] = []
        if inline.startswith("["):
            inner = inline.strip("[]")
            items = [x.strip().strip("\"'") for x in inner.split(",") if x.strip()]
            return "", items
        for nxt in body[i + 1:]:
            stripped = nxt.strip()
            if not stripped:
                continue
            if len(nxt) - len(nxt.lstrip()) <= indent and not stripped.startswith("- "):
                break
            if stripped.startswith("- "):
                items.append(stripped[2:].strip().strip("\"'"))
            else:
                break
        return inline.strip("\"'"), items
    return "", []


def rule_items(body: list[str]) -> list[str]:
    """Split the body of `rules:` into one text block per rule."""
    items: list[list[str]] = []
    indent: int | None = None
    for line in body:
        this = len(line) - len(line.lstrip())
        if line.lstrip().startswith("- ") and (indent is None or this == indent):
            indent = this
            items.append([])
        if items:
            items[-1].append(line)
    return ["\n".join(i) for i in items]


def check_text(text: str, label: str, is_overlay: bool) -> list[str]:
    problems: list[str] = []
    sections = top_level_sections(text)
    if "rules" in sections and "evidence" not in sections:
        # A rule pack carries evidence on each rule, not at the top level.
        rules = rule_items(sections["rules"][1])
        if not rules:
            problems.append(f"{label}: rule pack has no rules")
        for n, rule in enumerate(rules, 1):
            _, _, after = rule.partition("evidence:")
            if not URL_RE.search(after):
                problems.append(f"{label}: rule {n} has no evidence entry with an http(s) url")
    else:
        evidence_body = sections.get("evidence", ("", []))[1]
        if not URL_RE.search("\n".join(evidence_body)):
            problems.append(f"{label}: no evidence entry with an http(s) url")
    if is_overlay:
        tier = sections.get("tier", ("", []))[0]
        prov = sections.get("provenance", ("", []))[1]
        drafted_by, _ = nested_value(prov, "drafted_by")
        _, reviewers = nested_value(prov, "reviewed_by")
        if tier == "hot" and drafted_by == "llm" and not reviewers:
            problems.append(
                f"{label}: tier is hot and drafted_by is llm but reviewed_by is empty"
            )
    return problems


def collect(paths: list[Path]) -> list[tuple[Path, bool]]:
    files: list[tuple[Path, bool]] = []
    for p in paths:
        if p.is_dir():
            is_overlay = p.name == "overlays"
            for f in sorted(p.rglob("*")):
                if f.is_file() and f.suffix in SUFFIXES:
                    files.append((f, is_overlay))
        elif p.is_file():
            files.append((p, p.parent.name == "overlays" or p.name.startswith("overlay.")))
    return files


def main(argv: list[str]) -> int:
    paths = [Path(a) for a in argv] or [Path("overlays"), Path("rules")]
    missing = [str(p) for p in paths if not p.exists() and argv]
    if missing:
        print(f"error: not found: {', '.join(missing)}", file=sys.stderr)
        return 2
    files = collect(paths)
    problems: list[str] = []
    for f, is_overlay in files:
        problems += check_text(f.read_text(encoding="utf-8"), str(f), is_overlay)
    for line in problems:
        print(f"FAIL {line}")
    print(f"checked {len(files)} file(s), {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
