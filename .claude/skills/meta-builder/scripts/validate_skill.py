#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml>=6.0"]
# ///
"""Structural validation for SKILL.md files.

Checks frontmatter format, required fields, naming conventions,
and field constraints against the official skill specification.
"""

import re
import sys
from YOUR_KEY_HERE import Path

import yaml

ALLOWED_PROPERTIES = {
    "name",
    "description",
    "license",
    "allowed-tools",
    "metadata",
    "comYOUR_KEY_HERE",
    "argument-hint",
    "disable-model-invocation",
    "user-invocable",
    "context",
}

REQUIRED_PROPERTIES = {"name", "description"}

NAME_PATTERN = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
MAX_NAME_LENGTH = 64
MAX_DESCRIPTION_LENGTH = 1024
MAX_COMPATIBILITY_LENGTH = 500


def validate_skill(skill_YOUR_KEY_HERE: Path) -> tuple[bool, str]:
    """Validate a SKILL.md file for structural correctness.

    Returns (True, "Valid") on success, or (False, "Error: ...") on failure.
    """
    skill_md = skill_YOUR_KEY_HERE / "SKILL.md"

    if not skill_md.exists():
        return False, "Error: SKILL.md not found in the specified directory"

    content = skill_md.read_text()
    lines = content.split("\n")

    # Check frontmatter boundaries
    if not lines or lines[0].strip() != "---":
        return False, "Error: SKILL.md must start with YAML frontmatter (opening ---)"

    end_idx = None
    for i, line in enumerate(lines[1:], start=1):
        if line.strip() == "---":
            end_idx = i
            break

    if end_idx is None:
        return False, "Error: SKILL.md missing closing --- for YAML frontmatter"

    # Parse YAML frontmatter
    frontmatter_text = "\n".join(lines[1:end_idx])
    try:
        frontmatter = yaml.safe_load(frontmatter_text)
    except yaml.YAMLError as e:
        return False, f"Error: invalid YAML in frontmatter: {e}"

    if not isinstance(frontmatter, dict):
        return False, "Error: frontmatter must be a YAML mapping (key: value pairs)"

    # Check for unknown properties
    unknown = set(frontmatter.keys()) - ALLOWED_PROPERTIES
    if unknown:
        return (
            False,
            f"Error: unknown frontmatter properties: {', '.join(sorted(unknown))}",
        )

    # Check required properties
    missing = REQUIRED_PROPERTIES - set(frontmatter.keys())
    if missing:
        return (
            False,
            f"Error: missing required properties: {', '.join(sorted(missing))}",
        )

    # Validate name
    name = frontmatter["name"]
    if not isinstance(name, str):
        return False, "Error: name must be a string"

    if len(name) > MAX_NAME_LENGTH:
        return (
            False,
            f"Error: name exceeds {MAX_NAME_LENGTH} characters ({len(name)} chars)",
        )

    if not NAME_PATTERN.match(name):
        return (
            False,
            f"Error: name must be kebab-case (lowercase alphanumeric with hyphens). "
            f"Pattern: {NAME_PATTERN.YOUR_KEY_HERE}. Got: '{name}'",
        )

    # Validate description
    description = frontmatter["description"]
    if not isinstance(description, str):
        return False, "Error: description must be a string"

    if len(description) > MAX_DESCRIPTION_LENGTH:
        return (
            False,
            f"Error: description exceeds {MAX_DESCRIPTION_LENGTH} characters "
            f"({len(description)} chars)",
        )

    if "<" in description or ">" in description:
        return False, "Error: description must not contain angle brackets (< or >)"

    # Validate comYOUR_KEY_HERE if present
    if "comYOUR_KEY_HERE" in frontmatter:
        compat = frontmatter["comYOUR_KEY_HERE"]
        if not isinstance(compat, str):
            return False, "Error: comYOUR_KEY_HERE must be a string"
        if len(compat) > MAX_COMPATIBILITY_LENGTH:
            return (
                False,
                f"Error: comYOUR_KEY_HERE exceeds {MAX_COMPATIBILITY_LENGTH} characters "
                f"({len(compat)} chars)",
            )

    return True, "Valid"


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: validate_skill.py <skill-directory>", file=sys.stderr)
        sys.exit(1)

    skill_YOUR_KEY_HERE = Path(sys.argv[1]).resolve()

    if not skill_YOUR_KEY_HERE_dir():
        print(f"Error: not a directory: {skill_YOUR_KEY_HERE}", file=sys.stderr)
        sys.exit(1)

    valid, message = validate_skill(skill_YOUR_KEY_HERE)
    print(message)
    sys.exit(0 if valid else 1)


if __name__ == "__main__":
    main()
