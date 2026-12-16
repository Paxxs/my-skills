#!/usr/bin/env python3
"""Validate skills.sh-discoverable skills in this repository."""

from __future__ import annotations

import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILLS_ROOT = ROOT / "skills"
NAME_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
NAME_FIELD = re.compile(r"^name:\s*['\"]?([^'\"#\s]+)['\"]?\s*(?:#.*)?$")
DESCRIPTION_FIELD = re.compile(r"^description:\s*(\S.*)$")
MAX_SKILL_DIRECTORY_DEPTH = 3


def validate_skill(skill_file: Path) -> list[str]:
    errors: list[str] = []
    relative_path = skill_file.relative_to(ROOT)
    skill_directories = skill_file.parent.relative_to(SKILLS_ROOT).parts

    if not skill_directories or len(skill_directories) > MAX_SKILL_DIRECTORY_DEPTH:
        return []

    lines = skill_file.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].strip() != "---":
        return [f"{relative_path}: missing YAML frontmatter opening delimiter"]

    try:
        closing_index = next(
            index for index, line in enumerate(lines[1:], start=1) if line.strip() == "---"
        )
    except StopIteration:
        return [f"{relative_path}: missing YAML frontmatter closing delimiter"]

    frontmatter = lines[1:closing_index]
    name_values = [match.group(1) for line in frontmatter if (match := NAME_FIELD.match(line))]
    description_values = [
        match.group(1).strip()
        for line in frontmatter
        if (match := DESCRIPTION_FIELD.match(line))
    ]

    if len(name_values) != 1:
        errors.append(f"{relative_path}: frontmatter must contain exactly one name")
    else:
        name = name_values[0]
        if len(name) > 64 or not NAME_PATTERN.fullmatch(name):
            errors.append(f"{relative_path}: name must be lowercase kebab-case, up to 64 characters")
        if name != skill_file.parent.name:
            errors.append(f"{relative_path}: name must match directory '{skill_file.parent.name}'")

    if len(description_values) != 1 or not description_values[0]:
        errors.append(f"{relative_path}: frontmatter must contain one non-empty description")

    if not any(line.strip() for line in lines[closing_index + 1 :]):
        errors.append(f"{relative_path}: skill body must not be empty")

    return errors


def main() -> int:
    skill_files = sorted(SKILLS_ROOT.rglob("SKILL.md")) if SKILLS_ROOT.exists() else []
    discovered = [
        path
        for path in skill_files
        if 0 < len(path.parent.relative_to(SKILLS_ROOT).parts) <= MAX_SKILL_DIRECTORY_DEPTH
    ]

    errors = [error for skill_file in discovered for error in validate_skill(skill_file)]
    names: dict[str, Path] = {}

    for skill_file in discovered:
        relative_path = skill_file.relative_to(ROOT)
        name = skill_file.parent.name
        if name in names:
            errors.append(
                f"{relative_path}: duplicate skill name '{name}' also used in "
                f"{names[name].relative_to(ROOT)}"
            )
        else:
            names[name] = skill_file

    if errors:
        print("Skill validation failed:")
        for error in errors:
            print(f"- {error}")
        return 1

    print(f"Validated {len(discovered)} skill(s).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
