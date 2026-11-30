#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = ["tiktoken"]
# ///

from __future__ import annotations

import pathlib
import re
import sys
from typing import NamedTuple

import tiktoken

SKILLS_ROOT = pathlib.Path.home() / ".gemini" / "config" / "skills"
MAX_RECOMMENDED_TOP_LEVEL = 12
MAX_INJECTED_LINE_TOKENS = 115
MIN_ASCII_CHARS_PER_TOKEN = 3.0

FOREIGN_PATTERNS: tuple[tuple[str, str], ...] = (
    (r"\$\{CLAUDE_PLUGIN_ROOT\}", "Unmigrated ${CLAUDE_PLUGIN_ROOT} variable"),
    (r"\.claude/skills/", "Unmigrated .claude/skills/ path"),
    (r"\$ARGUMENTS\b", "Legacy Claude Code $ARGUMENTS placeholder"),
)


class SkillMetrics(NamedTuple):
    name: str
    path: pathlib.Path
    desc_tokens: int
    injected_tokens: int
    body_tokens: int
    total_tokens: int
    chars_per_token: float
    subskill_count: int
    warnings: list[str]


def parse_frontmatter(text: str) -> tuple[str, str, str]:
    match = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n?(.*)", text, re.DOTALL)
    if not match:
        return "", "", text
    fm_block, body = match.group(1), match.group(2)

    name_match = re.search(r"^name:\s*(.+)$", fm_block, re.MULTILINE)
    name = name_match.group(1).strip().strip("\"'") if name_match else ""

    desc_lines: list[str] = []
    in_desc = False
    for line in fm_block.splitlines():
        if re.match(r"^description:\s*", line):
            in_desc = True
            remainder = re.sub(r"^description:\s*(?:>[-+]?|\|[-+]?)?\s*", "", line).strip()
            if remainder:
                desc_lines.append(remainder.strip("\"'"))
        elif in_desc:
            if line.startswith((" ", "\t")):
                desc_lines.append(line.strip())
            else:
                in_desc = False

    description = " ".join(desc_lines).strip()
    return name, description, body


def audit_skill_dir(skill_dir: pathlib.Path, enc: tiktoken.Encoding) -> SkillMetrics:
    skill_md = skill_dir / "SKILL.md"
    warnings: list[str] = []

    if not skill_md.is_file():
        return SkillMetrics(
            name=skill_dir.name,
            path=skill_dir,
            desc_tokens=0,
            injected_tokens=0,
            body_tokens=0,
            total_tokens=0,
            chars_per_token=0.0,
            subskill_count=0,
            warnings=["Missing top-level SKILL.md"],
        )

    raw_text = skill_md.read_text(encoding="utf-8", errors="replace")
    name, desc, body = parse_frontmatter(raw_text)
    if not name:
        warnings.append("Missing 'name' in YAML frontmatter")
        name = skill_dir.name
    if not desc:
        warnings.append("Missing 'description' in YAML frontmatter")

    injected_line = f"- {name} ({skill_md}): {desc}"
    desc_tokens = len(enc.encode(desc)) if desc else 0
    injected_tokens = len(enc.encode(injected_line))
    body_tokens = len(enc.encode(body))
    chars_per_token = (len(desc) / desc_tokens) if desc_tokens > 0 else 0.0

    if injected_tokens > MAX_INJECTED_LINE_TOKENS:
        warnings.append(
            f"Injected prompt line is {injected_tokens} tokens (target <= {MAX_INJECTED_LINE_TOKENS})"
        )
    if desc and chars_per_token < MIN_ASCII_CHARS_PER_TOKEN:
        warnings.append(
            f"Low BPE efficiency ({chars_per_token:.2f} chars/tok); check for non-Latin script in description"
        )

    total_tokens = 0
    for file_path in skill_dir.rglob("*"):
        if any(p.is_symlink() for p in file_path.relative_to(skill_dir).parents):
            continue
        if file_path.is_symlink():
            if not file_path.exists():
                warnings.append(f"Broken symlink: {file_path.relative_to(skill_dir)}")
            continue
        if file_path.is_file() and file_path.suffix.lower() in {".md", ".py", ".sh", ".cjs", ".mjs", ".ts"}:
            try:
                content = file_path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            total_tokens += len(enc.encode(content))
            if file_path.suffix.lower() == ".md" and name != "skill-install":
                for pattern, label in FOREIGN_PATTERNS:
                    if re.search(pattern, content):
                        rel = file_path.relative_to(skill_dir)
                        warnings.append(f"{rel}: {label}")

    subskills_dir = skill_dir / "subskills"
    subskill_count = 0
    if subskills_dir.is_dir():
        subskill_count = sum(
            1
            for d in subskills_dir.iterdir()
            if d.is_dir() and not d.is_symlink() and (d / "SKILL.md").is_file()
        )

    return SkillMetrics(
        name=name,
        path=skill_dir,
        desc_tokens=desc_tokens,
        injected_tokens=injected_tokens,
        body_tokens=body_tokens,
        total_tokens=total_tokens,
        chars_per_token=chars_per_token,
        subskill_count=subskill_count,
        warnings=warnings,
    )


def main() -> int:
    root = pathlib.Path(sys.argv[1]).expanduser().resolve() if len(sys.argv) > 1 else SKILLS_ROOT
    if not root.is_dir():
        print(f"Skills directory not found: {root}", file=sys.stderr)
        return 1

    enc = tiktoken.get_encoding("cl100k_base")
    skill_dirs = sorted(d for d in root.iterdir() if d.is_dir() and not d.name.startswith("."))
    metrics = [audit_skill_dir(d, enc) for d in skill_dirs]

    print(f"=== Antigravity Skills Audit ({root}) ===")
    print(
        f"{'Skill Name':<24} {'Prompt(tok)':>11} {'Body(tok)':>10} {'Total(tok)':>11} {'Subskills':>9} {'Chars/Tok':>9}"
    )
    print("-" * 80)

    total_prompt = 0
    total_body = 0
    total_assets = 0
    total_subskills = 0
    all_warnings: list[tuple[str, str]] = []

    for m in metrics:
        total_prompt += m.injected_tokens
        total_body += m.body_tokens
        total_assets += m.total_tokens
        total_subskills += m.subskill_count
        print(
            f"{m.name:<24} {m.injected_tokens:>11,} {m.body_tokens:>10,} {m.total_tokens:>11,} {m.subskill_count:>9} {m.chars_per_token:>9.2f}"
        )
        for w in m.warnings:
            all_warnings.append((m.name, w))

    print("-" * 80)
    print(
        f"{'TOTAL (' + str(len(metrics)) + ' top-level)':<24} {total_prompt:>11,} {total_body:>10,} {total_assets:>11,} {total_subskills:>9}"
    )

    if len(metrics) > MAX_RECOMMENDED_TOP_LEVEL:
        all_warnings.append(
            (
                "GLOBAL",
                f"Top-level skill count ({len(metrics)}) exceeds recommended cap ({MAX_RECOMMENDED_TOP_LEVEL}); consolidate into Domain Routers.",
            )
        )

    if all_warnings:
        print("\n[!] Warnings:")
        for skill_name, warning in all_warnings:
            print(f"  - [{skill_name}] {warning}")
    else:
        print("\n[OK] Zero warnings. All skills comply with Antigravity context & hygiene gates.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
