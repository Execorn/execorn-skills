#!/usr/bin/env python3
from __future__ import annotations

import pathlib
import re
import sys

START_MARKER = "<!-- SUBSKILLS_START -->"
END_MARKER = "<!-- SUBSKILLS_END -->"


def extract_name_and_desc(skill_md: pathlib.Path) -> tuple[str, str]:
    text = skill_md.read_text(encoding="utf-8", errors="replace")
    match = re.match(r"^---\r?\n(.*?)\r?\n---", text, re.DOTALL)
    if not match:
        return skill_md.parent.name, ""
    fm = match.group(1)

    name_match = re.search(r"^name:\s*(.+)$", fm, re.MULTILINE)
    name = name_match.group(1).strip().strip("\"'") if name_match else skill_md.parent.name

    desc_lines: list[str] = []
    in_desc = False
    for line in fm.splitlines():
        if re.match(r"^description:\s*", line):
            in_desc = True
            rem = re.sub(r"^description:\s*(?:>[-+]?|\|[-+]?)?\s*", "", line).strip()
            if rem:
                desc_lines.append(rem.strip("\"'"))
        elif in_desc:
            if line.startswith((" ", "\t")):
                desc_lines.append(line.strip())
            else:
                in_desc = False

    desc = " ".join(desc_lines).strip().replace("|", "\\|")
    return name, desc


def build_routing_table(domain_dir: pathlib.Path) -> str:
    subskills_dir = domain_dir / "subskills"
    if not subskills_dir.is_dir():
        return ""

    self_link = subskills_dir / domain_dir.name
    if not self_link.exists() and not self_link.is_symlink():
        self_link.symlink_to("..")

    rows: list[str] = [
        "| Sub-Skill | Path | When to Activate |",
        "| :--- | :--- | :--- |",
    ]
    for sub_dir in sorted(subskills_dir.iterdir()):
        if not sub_dir.is_dir() or sub_dir.is_symlink():
            continue
        sub_md = sub_dir / "SKILL.md"
        if not sub_md.is_file():
            continue
        name, desc = extract_name_and_desc(sub_md)
        rel_path = f"subskills/{sub_dir.name}/SKILL.md"
        rows.append(f"| **`{name}`** | [`{rel_path}`](./{rel_path}) | {desc} |")

    return "\n".join(rows)


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: sync_router.py <domain-skill-dir>", file=sys.stderr)
        return 1

    domain_dir = pathlib.Path(sys.argv[1]).expanduser().resolve()
    skill_md = domain_dir / "SKILL.md"
    if not skill_md.is_file():
        print(f"Missing SKILL.md in {domain_dir}", file=sys.stderr)
        return 1

    table = build_routing_table(domain_dir)
    if not table:
        print(f"No subskills found in {domain_dir / 'subskills'}")
        return 0

    content = skill_md.read_text(encoding="utf-8")
    if START_MARKER in content and END_MARKER in content:
        pattern = re.compile(
            re.escape(START_MARKER) + r".*?" + re.escape(END_MARKER),
            re.DOTALL,
        )
        replacement = f"{START_MARKER}\n{table}\n{END_MARKER}"
        skill_md.write_text(pattern.sub(replacement, content), encoding="utf-8")
        print(f"Updated routing table in {skill_md}")
    else:
        print("Generated routing table (add SUBSKILLS_START/END markers to auto-update in-place):\n")
        print(f"{START_MARKER}\n{table}\n{END_MARKER}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
