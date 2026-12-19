#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SKILLS_DIR="${1:-${REPO_ROOT}/plugins/tehtu-accounts/skills}"

if [[ ! -d "${SKILLS_DIR}" ]]; then
  echo "ERROR: skills directory not found: ${SKILLS_DIR}" >&2
  exit 1
fi

python3 - "${SKILLS_DIR}" <<'PY'
import os
import re
import sys
from pathlib import Path

skills_dir = Path(sys.argv[1]).resolve()
skill_files = sorted(skills_dir.glob("*/SKILL.md"))

if not skill_files:
    print(f"ERROR: no */SKILL.md files found under {skills_dir}", file=sys.stderr)
    sys.exit(1)

ALLOWED_KEYS = {
    "name",
    "description",
    "license",
    "compatibility",
    "metadata",
    "allowed-tools",
    "disable-model-invocation",
}
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
BRANDING_RE = re.compile(r"(?:\bclaude(?:\.ai)?\b|\bcowork\b)", re.IGNORECASE)
PLUGIN_SLASH_RE = re.compile(r"/tehtu-accounts:[a-z0-9-]+", re.IGNORECASE)
DESC_SLASH_TRIGGER_RE = re.compile(r"(?:^|(?<=[\s(\"'`]))/[a-z][a-z0-9-]*(?::[a-z][a-z0-9-]*)?\b")

errors: list[str] = []


def parse_frontmatter(text: str, path: Path) -> tuple[dict[str, str], int]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        errors.append(f"{path}:1: missing opening YAML frontmatter delimiter '---'")
        return {}, 0

    end_idx = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end_idx = i
            break

    if end_idx is None:
        errors.append(f"{path}:1: missing closing YAML frontmatter delimiter '---'")
        return {}, 0

    data: dict[str, str] = {}
    i = 1
    while i < end_idx:
        raw = lines[i]
        if not raw.strip() or raw.lstrip().startswith("#"):
            i += 1
            continue

        m = re.match(r"^([A-Za-z0-9_-]+)\s*:\s*(.*)$", raw)
        if not m:
            errors.append(f"{path}:{i + 1}: invalid YAML frontmatter line: {raw}")
            i += 1
            continue

        key, val = m.group(1), m.group(2).strip()
        if key not in ALLOWED_KEYS:
            errors.append(
                f"{path}:{i + 1}: unknown Agent Skills frontmatter key '{key}'"
            )

        if key in data:
            errors.append(f"{path}:{i + 1}: duplicate frontmatter key '{key}'")

        # Handle simple block scalars or nested metadata blocks
        if val in ("|", ">", "|-", ">-", ""):
            block_lines: list[str] = []
            j = i + 1
            while j < end_idx and (lines[j].startswith(" ") or lines[j].startswith("\t") or not lines[j].strip()):
                block_lines.append(lines[j].strip())
                j += 1
            val = " ".join(l for l in block_lines if l).strip()
            i = j
        else:
            if (len(val) >= 2 and val[0] == val[-1] and val[0] in ('"', "'")):
                val = val[1:-1]
            i += 1

        data[key] = val

    return data, end_idx + 1


for skill_file in skill_files:
    rel = os.path.relpath(skill_file, skills_dir)
    dir_name = skill_file.parent.name
    text = skill_file.read_text(encoding="utf-8")
    lines = text.splitlines()

    # 1. Validate Agent Skills specification frontmatter
    fm, _ = parse_frontmatter(text, skill_file)

    name = fm.get("name", "")
    if not name:
        errors.append(f"{rel}: frontmatter missing required 'name' field")
    else:
        if len(name) > 64 or not NAME_RE.match(name):
            errors.append(
                f"{rel}: invalid skill name '{name}' (must be 1-64 chars matching ^[a-z0-9]+(-[a-z0-9]+)*$)"
            )
        if name != dir_name:
            errors.append(
                f"{rel}: frontmatter name '{name}' does not match directory name '{dir_name}'"
            )

    description = fm.get("description", "")
    if not description:
        errors.append(f"{rel}: frontmatter missing required 'description' field")
    else:
        if len(description) > 1024:
            errors.append(
                f"{rel}: frontmatter description exceeds 1024 characters ({len(description)})"
            )
        for m in DESC_SLASH_TRIGGER_RE.finditer(description):
            errors.append(
                f"{rel}: frontmatter description contains slash-command trigger '{m.group(0)}'"
            )

    if "compatibility" in fm:
        compat = fm["compatibility"]
        if not compat:
            errors.append(f"{rel}: frontmatter 'compatibility' must not be empty")
        elif len(compat) > 500:
            errors.append(
                f"{rel}: frontmatter compatibility exceeds 500 characters ({len(compat)})"
            )

    if "disable-model-invocation" in fm:
        dmi = fm["disable-model-invocation"].lower()
        if dmi not in ("true", "false"):
            errors.append(
                f"{rel}: frontmatter 'disable-model-invocation' must be boolean true/false, got '{fm['disable-model-invocation']}'"
            )

    # 2. Scan SKILL.md for disallowed harness branding and /tehtu-accounts: commands
    for lineno, line in enumerate(lines, start=1):
        for m in BRANDING_RE.finditer(line):
            errors.append(
                f"{rel}:{lineno}: disallowed harness branding '{m.group(0)}'"
            )
        for m in PLUGIN_SLASH_RE.finditer(line):
            errors.append(
                f"{rel}:{lineno}: disallowed hardcoded slash command '{m.group(0)}'"
            )

    # 3. Scan skill references/*.md for hardcoded /tehtu-accounts: commands
    refs_dir = skill_file.parent / "references"
    if refs_dir.is_dir():
        for ref_file in sorted(refs_dir.rglob("*.md")):
            ref_rel = os.path.relpath(ref_file, skills_dir)
            for lineno, line in enumerate(ref_file.read_text(encoding="utf-8").splitlines(), start=1):
                for m in PLUGIN_SLASH_RE.finditer(line):
                    errors.append(
                        f"{ref_rel}:{lineno}: disallowed hardcoded slash command '{m.group(0)}'"
                    )

if errors:
    print(f"Skill lint failed with {len(errors)} error(s):", file=sys.stderr)
    for err in errors:
        print(f"  - {err}", file=sys.stderr)
    sys.exit(1)

print(f"OK: {len(skill_files)} skills passed lint and Agent Skills frontmatter checks.")
PY
