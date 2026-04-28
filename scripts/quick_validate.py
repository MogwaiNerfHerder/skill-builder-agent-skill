#!/usr/bin/env python3
"""
Quick validation and packaging script for skills.

Usage:
    quick_validate.py <skill_directory>              # validate only
    quick_validate.py <skill_directory> --package     # validate + package to .skill
    quick_validate.py <skill_directory> --package -o dist/  # package to specific dir
"""

import re
import sys
import zipfile
from pathlib import Path

import yaml

MAX_SKILL_NAME_LENGTH = 64


def validate_skill(skill_path):
    """Basic validation of a skill"""
    skill_path = Path(skill_path)

    skill_md = skill_path / "SKILL.md"
    if not skill_md.exists():
        return False, "SKILL.md not found"

    content = skill_md.read_text(encoding="utf-8")
    if not content.startswith("---"):
        return False, "No YAML frontmatter found"

    match = re.match(r"^---\n(.*?)\n---", content, re.DOTALL)
    if not match:
        return False, "Invalid frontmatter format"

    frontmatter_text = match.group(1)

    try:
        frontmatter = yaml.safe_load(frontmatter_text)
        if not isinstance(frontmatter, dict):
            return False, "Frontmatter must be a YAML dictionary"
    except yaml.YAMLError as e:
        return False, f"Invalid YAML in frontmatter: {e}"

    allowed_properties = {
        "name", "description", "license", "allowed-tools", "metadata",
        "effort-level", "invocation", "user-invocable", "triggers",
        "inputs", "outputs",
    }

    unexpected_keys = set(frontmatter.keys()) - allowed_properties
    if unexpected_keys:
        allowed = ", ".join(sorted(allowed_properties))
        unexpected = ", ".join(sorted(unexpected_keys))
        return (
            False,
            f"Unexpected key(s) in SKILL.md frontmatter: {unexpected}. Allowed properties are: {allowed}",
        )

    if "name" not in frontmatter:
        return False, "Missing 'name' in frontmatter"
    if "description" not in frontmatter:
        return False, "Missing 'description' in frontmatter"

    name = frontmatter.get("name", "")
    if not isinstance(name, str):
        return False, f"Name must be a string, got {type(name).__name__}"
    name = name.strip()
    if name:
        if not re.match(r"^[a-z0-9-]+$", name):
            return (
                False,
                f"Name '{name}' should be hyphen-case (lowercase letters, digits, and hyphens only)",
            )
        if name.startswith("-") or name.endswith("-") or "--" in name:
            return (
                False,
                f"Name '{name}' cannot start/end with hyphen or contain consecutive hyphens",
            )
        if len(name) > MAX_SKILL_NAME_LENGTH:
            return (
                False,
                f"Name is too long ({len(name)} characters). "
                f"Maximum is {MAX_SKILL_NAME_LENGTH} characters.",
            )

    description = frontmatter.get("description", "")
    if not isinstance(description, str):
        return False, f"Description must be a string, got {type(description).__name__}"
    description = description.strip()
    if description:
        if "<" in description or ">" in description:
            return False, "Description cannot contain angle brackets (< or >)"
        if len(description) > 1024:
            return (
                False,
                f"Description is too long ({len(description)} characters). Maximum is 1024 characters.",
            )

    return True, "Skill is valid!"


SKIP_PATTERNS = {
    "__pycache__",
    ".pyc",
    ".DS_Store",
    "._",
    ".git",
}


def should_skip(path):
    """Check if a path should be excluded from packaging."""
    for part in path.parts:
        for pattern in SKIP_PATTERNS:
            if part == pattern or part.startswith(pattern):
                return True
    return False


def package_skill(skill_path, output_dir=None):
    """Package a validated skill directory into a .skill zip file."""
    skill_path = Path(skill_path).resolve()
    skill_name = skill_path.name

    if output_dir:
        out = Path(output_dir).resolve()
    else:
        out = skill_path.parent

    out.mkdir(parents=True, exist_ok=True)
    package_path = out / f"{skill_name}.skill"

    file_count = 0
    with zipfile.ZipFile(package_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for file in sorted(skill_path.rglob("*")):
            if file.is_dir():
                continue
            relative = file.relative_to(skill_path)
            if should_skip(relative):
                continue
            arcname = f"{skill_name}/{relative.as_posix()}"
            zf.write(file, arcname)
            file_count += 1

    size_kb = package_path.stat().st_size / 1024
    print(f"[OK] Packaged {file_count} files -> {package_path} ({size_kb:.1f} KB)")
    return package_path


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Validate and optionally package a skill.")
    parser.add_argument("skill_directory", help="Path to the skill directory")
    parser.add_argument("--package", action="store_true", help="Package into a .skill file after validation")
    parser.add_argument("-o", "--output", default=None, help="Output directory for the .skill file")
    args = parser.parse_args()

    valid, message = validate_skill(args.skill_directory)
    print(message)

    if not valid:
        sys.exit(1)

    if args.package:
        result = package_skill(args.skill_directory, args.output)
        if not result:
            sys.exit(1)

    sys.exit(0)
