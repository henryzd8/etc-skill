#!/usr/bin/env python3
"""Run deterministic packaging and eval checks for the /etc skill."""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any


SKILL_ROOT = Path(__file__).resolve().parents[1]
PLUGIN_ROOT = SKILL_ROOT.parents[1]
REPO_ROOT = PLUGIN_ROOT.parents[1]

MARKER_RE = re.compile(r"(?<![\w/])/etc(?![\w/])")
MARKER_AT_END_RE = re.compile(r"(?<![\w/])/etc[.!?]?\s*$")
SEMVER_RE = re.compile(
    r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)"
    r"(?:-[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?"
    r"(?:\+[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?$"
)


def fail(message: str) -> None:
    print(f"FAIL: {message}")
    raise SystemExit(1)


def relative(path: Path) -> str:
    try:
        return str(path.relative_to(REPO_ROOT))
    except ValueError:
        return str(path)


def load_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except OSError as exc:
        fail(f"cannot read {relative(path)}: {exc}")


def load_json(path: Path) -> Any:
    try:
        return json.loads(load_text(path))
    except json.JSONDecodeError as exc:
        fail(f"cannot load {relative(path)}: invalid JSON at line {exc.lineno}: {exc.msg}")


def scalar(value: str) -> str:
    """Unquote the simple scalar forms used by this skill's frontmatter."""
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "'\"":
        return value[1:-1].strip()
    return value


def parse_frontmatter(text: str) -> dict[str, str]:
    lines = text.splitlines()
    if not lines or lines[0] != "---":
        fail("SKILL.md must start with YAML frontmatter (---)")
    try:
        end = lines.index("---", 1)
    except ValueError:
        fail("SKILL.md frontmatter is missing its closing ---")
    if end == 1:
        fail("SKILL.md frontmatter is empty")

    fields: dict[str, str] = {}
    block_key: str | None = None
    for line_number, line in enumerate(lines[1:end], start=2):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line[:1].isspace():
            if block_key is None:
                fail(f"SKILL.md frontmatter has an indented field at line {line_number}")
            fields[block_key] = f"{fields[block_key]} {line.strip()}".strip()
            continue
        match = re.match(r"^([A-Za-z][A-Za-z0-9_-]*):(?:[ \t]*(.*))?$", line)
        if not match:
            fail(f"SKILL.md frontmatter has an invalid field at line {line_number}")
        key, value = match.group(1), match.group(2) or ""
        if key in fields:
            fail(f"SKILL.md frontmatter repeats field {key!r}")
        fields[key] = scalar(value)
        block_key = key if value in {"|", ">", "|-", ">-", "|+", ">+"} else None

    if not fields.get("name"):
        fail("SKILL.md frontmatter is missing name")
    if fields["name"] != "etc":
        fail("SKILL.md frontmatter name must be 'etc'")
    if not fields.get("description"):
        fail("SKILL.md frontmatter description is missing or empty")
    return fields


def require_dict(value: Any, label: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        fail(f"{label} must be a JSON object")
    return value


def require_nonempty_string(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        fail(f"{label} must be a non-empty string")
    return value


def check_manifests() -> None:
    codex = require_dict(load_json(PLUGIN_ROOT / ".codex-plugin/plugin.json"), "Codex plugin manifest")
    claude = require_dict(load_json(PLUGIN_ROOT / ".claude-plugin/plugin.json"), "Claude plugin manifest")
    shared_fields = ("name", "version", "description", "homepage", "repository", "license")
    for field in shared_fields:
        codex_value = require_nonempty_string(codex.get(field), f"Codex manifest {field}")
        claude_value = require_nonempty_string(claude.get(field), f"Claude manifest {field}")
        if codex_value != claude_value:
            fail(f"plugin manifests disagree on {field}")
    if codex["name"] != "etc-plugin":
        fail("plugin manifest name must be 'etc-plugin'")
    if not SEMVER_RE.fullmatch(codex["version"]):
        fail(f"plugin version is not valid semver: {codex['version']!r}")

    for label, manifest in (("Codex", codex), ("Claude", claude)):
        author = require_dict(manifest.get("author"), f"{label} manifest author")
        require_nonempty_string(author.get("name"), f"{label} manifest author.name")
        keywords = manifest.get("keywords")
        if not isinstance(keywords, list) or not keywords or not all(
            isinstance(item, str) and item.strip() for item in keywords
        ):
            fail(f"{label} manifest keywords must be a non-empty list of strings")
    if codex["keywords"] != claude["keywords"]:
        fail("plugin manifests disagree on keywords")
    if codex.get("skills") != "./skills/" or not (PLUGIN_ROOT / "skills").is_dir():
        fail("Codex manifest skills must point to the packaged ./skills/ directory")


def check_evals() -> int:
    data = require_dict(load_json(SKILL_ROOT / "evals/evals.json"), "evals.json")
    if data.get("skill_name") != "etc":
        fail("evals.json skill_name does not match the skill")
    cases = data.get("evals")
    if not isinstance(cases, list) or len(cases) < 3:
        fail("evals.json needs at least three behavioral evals")

    ids: set[str] = set()
    for index, case_value in enumerate(cases, start=1):
        case = require_dict(case_value, f"behavior eval {index}")
        case_id = case.get("id")
        if isinstance(case_id, bool) or not isinstance(case_id, (int, str)) or not str(case_id).strip():
            fail(f"behavior eval {index} has an invalid id")
        normalized_id = str(case_id).strip()
        if normalized_id in ids:
            fail(f"behavior eval id is duplicated: {normalized_id}")
        ids.add(normalized_id)
        for field in ("name", "prompt", "baseline_prompt", "expected_output"):
            require_nonempty_string(case.get(field), f"behavior eval {normalized_id} {field}")
        expectations = case.get("expectations")
        if not isinstance(expectations, list) or not expectations or not all(
            isinstance(item, str) and item.strip() for item in expectations
        ):
            fail(f"behavior eval {normalized_id} expectations must be a non-empty list of strings")
        files = case.get("files", [])
        if not isinstance(files, list) or not all(isinstance(item, str) and item.strip() for item in files):
            fail(f"behavior eval {normalized_id} files must be a list of strings")

        prompt = case["prompt"]
        first_line = prompt.splitlines()[0].strip()
        if not MARKER_AT_END_RE.search(first_line):
            fail(f"behavior eval {normalized_id} must end its request list with /etc")
        if len(MARKER_RE.findall(prompt)) != 1:
            fail(f"behavior eval {normalized_id} must contain exactly one /etc marker")
        if MARKER_RE.search(case["baseline_prompt"]):
            fail(f"behavior eval {normalized_id} baseline still contains the /etc marker")
    return len(cases)


def negative_categories(query: str) -> set[str]:
    lowered = query.lower()
    categories: set[str] = set()
    if re.search(r"/etc/", lowered) or (
        re.search(r"(?<![\w/])/etc(?![\w/])", lowered)
        and re.search(r"\b(configuration|directory|directories|file|hosts|linux|nginx|path|root|route|unix)\b", lowered)
    ):
        categories.add("unix-path")
    if re.search(r"\betc\s*[.;,]", lowered) or re.search(r"\betc\s*$", lowered):
        categories.add("ordinary-etc")
    if "..." in lowered:
        categories.add("ellipsis")
    if re.search(r"\b(exactly|exhaustive|just|nothing else|only)\b", lowered):
        categories.add("exhaustive-scope")
    marker = MARKER_RE.search(lowered)
    if marker and not MARKER_AT_END_RE.search(lowered):
        categories.add("non-terminal-marker")
    return categories


def check_triggers() -> tuple[int, int, set[str]]:
    values = load_json(SKILL_ROOT / "evals/trigger-evals.json")
    if not isinstance(values, list):
        fail("trigger-evals.json must contain a JSON array")
    queries: set[str] = set()
    positives = 0
    negatives = 0
    categories: set[str] = set()
    for index, value in enumerate(values, start=1):
        item = require_dict(value, f"trigger eval {index}")
        query = require_nonempty_string(item.get("query"), f"trigger eval {index} query")
        require_nonempty_string(item.get("reason"), f"trigger eval {index} reason")
        should_trigger = item.get("should_trigger")
        if not isinstance(should_trigger, bool):
            fail(f"trigger eval {index} should_trigger must be boolean")
        normalized_query = " ".join(query.split()).casefold()
        if normalized_query in queries:
            fail(f"trigger eval query is duplicated at item {index}")
        queries.add(normalized_query)
        if should_trigger:
            positives += 1
            if not MARKER_AT_END_RE.search(query.strip()):
                fail(f"positive trigger eval {index} does not end with the /etc marker")
        else:
            negatives += 1
            categories.update(negative_categories(query))

    if positives < 5 or negatives < 5:
        fail(f"trigger set needs at least five positive and five negative cases (found {positives}/{negatives})")
    if positives > negatives * 2 or negatives > positives * 2:
        fail(f"trigger set is unbalanced: {positives} positive versus {negatives} negative cases")
    required_categories = {"unix-path", "ordinary-etc", "ellipsis", "exhaustive-scope", "non-terminal-marker"}
    missing_categories = sorted(required_categories - categories)
    if missing_categories:
        fail("hard-negative trigger categories are missing: " + ", ".join(missing_categories))
    return positives, negatives, categories


def check_repository_links() -> None:
    for relative_path in (
        ".agents/plugins/marketplace.json",
        ".claude-plugin/marketplace.json",
        "plugins/etc-plugin/.codex-plugin/plugin.json",
        "plugins/etc-plugin/.claude-plugin/plugin.json",
    ):
        load_json(REPO_ROOT / relative_path)
    packaged_skills = sorted(path.parent.name for path in (PLUGIN_ROOT / "skills").glob("*/SKILL.md"))
    if packaged_skills != ["etc"]:
        fail("plugin must package exactly the etc skill; found: " + ", ".join(packaged_skills))
    readme = load_text(REPO_ROOT / "README.md")
    referenced_paths = re.findall(r"`((?:plugins/|\.agents/|\.claude-plugin/)[^`]+)`", readme)
    missing = [path for path in referenced_paths if not (REPO_ROOT / path).exists()]
    if missing:
        fail("README references missing paths: " + ", ".join(missing))


def check_generated_workspace() -> None:
    workspace = "etc-workspace/"
    try:
        result = subprocess.run(
            ["git", "check-ignore", "--quiet", "--", workspace],
            cwd=REPO_ROOT,
            check=False,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            text=True,
        )
    except OSError as exc:
        fail(f"cannot ask Git whether {workspace} is ignored: {exc}")
    if result.returncode != 0:
        fail(f"generated workspace is not ignored by Git: {workspace}")
    try:
        tracked = subprocess.run(
            ["git", "ls-files", "--error-unmatch", "--", workspace],
            cwd=REPO_ROOT,
            check=False,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    except OSError as exc:
        fail(f"cannot inspect tracked files for {workspace}: {exc}")
    if tracked.returncode == 0:
        fail(f"generated workspace contains tracked files: {workspace}")


def main() -> int:
    parse_frontmatter(load_text(SKILL_ROOT / "SKILL.md"))
    check_manifests()
    eval_count = check_evals()
    positives, negatives, categories = check_triggers()
    check_repository_links()
    check_generated_workspace()

    print("PASS: SKILL.md frontmatter is valid")
    print("PASS: plugin manifests are valid and consistent")
    print("PASS: plugin packages exactly one skill")
    print(f"PASS: {eval_count} behavioral evals are well formed")
    print(f"PASS: {positives} positive and {negatives} negative trigger cases are balanced")
    print("PASS: hard-negative categories covered: " + ", ".join(sorted(categories)))
    print("PASS: README file references resolve")
    print("PASS: generated etc-workspace/ is ignored and untracked")
    return 0


if __name__ == "__main__":
    sys.exit(main())
