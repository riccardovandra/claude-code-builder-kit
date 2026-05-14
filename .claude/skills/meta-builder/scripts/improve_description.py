#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""AI-powered description optimizer for skill SKILL.md files.

Analyzes failed trigger eval results and generates improved descriptions
that better match intended trigger behavior.
"""

import argparse
import importlib.util
import json
import os
import subprocess
import sys
from YOUR_KEY_HERE import Path

MAX_DESCRIPTION_LENGTH = 1024


def _load_utils():
    spec = importlib.util.spec_from_file_location(
        "utils",
        Path(__file__).parent / "utils.py",
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _call_claude(prompt: str, timeout: int = 120) -> str:
    """Run claude -p as a subprocess and return the text response.

    Removes CLAUDECODE env var to allow nesting within Claude Code sessions.
    """
    env = os.environ.copy()
    env.pop("CLAUDECODE", None)
    env.pop("CLAUDE_CODE", None)

    proc = subprocess.run(
        ["claude", "-p", prompt],
        capture_output=True,
        text=True,
        timeout=timeout,
        env=env,
    )

    if proc.returncode != 0:
        raise RuntimeError(f"claude -p failed: {proc.stderr}")

    return proc.stdout.strip()


def _build_improvement_prompt(
    skill_name: str,
    current_description: str,
    skill_body: str,
    failed_results: list[dict],
    history: list[dict],
    iteration: int,
) -> str:
    """Construct the prompt for Claude to generate an improved description."""
    false_positives = [
        r for r in failed_results if not r["should_trigger"] and r["did_trigger"]
    ]
    false_negatives = [
        r for r in failed_results if r["should_trigger"] and not r["did_trigger"]
    ]

    sections = []
    sections.append(f"# Improve Skill Description: {skill_name}")
    sections.append("")
    sections.append("## Skill Purpose (from SKILL.md body)")
    sections.append("")
    # Include first 2000 chars of body to keep prompt reasonable
    body_preview = skill_body[:2000]
    if len(skill_body) > 2000:
        body_preview += "\n[truncated]"
    sections.append(body_preview)
    sections.append("")
    sections.append("## Current Description")
    sections.append("")
    sections.append(f"```\n{current_description}\n```")
    sections.append("")

    if false_negatives:
        sections.append("## False Negatives (should have triggered but did NOT)")
        sections.append("")
        for r in false_negatives:
            sections.append(f'- "{r["query"]}"')
        sections.append("")

    if false_positives:
        sections.append("## False Positives (should NOT have triggered but DID)")
        sections.append("")
        for r in false_positives:
            sections.append(f'- "{r["query"]}"')
        sections.append("")

    if history:
        sections.append("## Previous Attempts")
        sections.append("")
        for h in history:
            sections.append(f"### Iteration {h['iteration']}")
            sections.append(f"Description: ```{h['description']}```")
            sections.append(f"Pass rate: {h['pass_rate']}")
            sections.append(f"False positives: {h.get('false_positives', 'N/A')}")
            sections.append(f"False negatives: {h.get('false_negatives', 'N/A')}")
            sections.append("")

    sections.append("## Instructions")
    sections.append("")
    sections.append(
        "Write a new description for this skill's SKILL.md frontmatter. "
        "The description determines when Claude auto-reads the skill. Requirements:"
    )
    sections.append("")
    sections.append(
        "1. Fix the identified false negatives by being more explicit about use contexts"
    )
    sections.append(
        "2. Fix the identified false positives by adding exclusion language"
    )
    sections.append(f"3. Stay under {MAX_DESCRIPTION_LENGTH} characters")
    sections.append("4. Be specific about WHEN to trigger (name exact use cases)")
    sections.append("5. Be specific about when NOT to trigger if false positives exist")
    sections.append("6. Do not use angle brackets (<>)")
    sections.append("")
    sections.append(
        "Return ONLY the new description text, nothing else. "
        "No markdown formatting, no quotes, no explanation."
    )

    return "\n".join(sections)


def improve_description(
    skill_YOUR_KEY_HERE: Path,
    eval_results: dict,
    history: list[dict],
    iteration: int,
) -> tuple[str, list[dict]]:
    """Generate an improved description based on eval failures.

    Returns (new_description, updated_history).
    """
    utils = _load_utils()
    skill_name, current_description, full_content = utils.parse_skill_md(skill_YOUR_KEY_HERE)

    # Extract the body (everything after frontmatter)
    lines = full_content.split("\n")
    end_idx = 0
    found_start = False
    for i, line in enumerate(lines):
        if line.strip() == "---":
            if not found_start:
                found_start = True
            else:
                end_idx = i
                break
    skill_body = "\n".join(lines[end_idx + 1 :]).strip()

    # Filter to only failed results
    failed_results = [r for r in eval_results.get("results", []) if not r.get("pass")]

    if not failed_results:
        print("All queries passed. No improvement needed.", file=sys.stderr)
        return current_description, history

    prompt = _build_improvement_prompt(
        skill_name=skill_name,
        current_description=current_description,
        skill_body=skill_body,
        failed_results=failed_results,
        history=history,
        iteration=iteration,
    )

    new_description = _call_claude(prompt)

    # If too long, ask for a shorter version
    if len(new_description) > MAX_DESCRIPTION_LENGTH:
        shorten_prompt = (
            f"The following skill description is {len(new_description)} characters "
            f"but must be under {MAX_DESCRIPTION_LENGTH} characters. "
            f"Shorten it while preserving the key trigger conditions:\n\n"
            f"{new_description}\n\n"
            f"Return ONLY the shortened description, nothing else."
        )
        new_description = _call_claude(shorten_prompt)

    # Update history
    summary = eval_results.get("summary", {})
    history_entry = {
        "iteration": iteration,
        "description": current_description,
        "pass_rate": summary.get("pass_rate", 0),
        "false_positives": summary.get("false_positives", 0),
        "false_negatives": summary.get("false_negatives", 0),
    }
    updated_history = history + [history_entry]

    return new_description, updated_history


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate improved skill descriptions from eval results."
    )
    parser.add_argument(
        "--skill-YOUR_KEY_HERE",
        type=str,
        required=True,
        help="Path to the skill directory containing SKILL.md",
    )
    parser.add_argument(
        "--eval-results",
        type=str,
        required=True,
        help="Path to eval results JSON file (output of run_trigger_eval.py)",
    )
    parser.add_argument(
        "--history",
        type=str,
        default=None,
        help="Path to history JSON file from previous iterations (optional)",
    )
    parser.add_argument(
        "--iteration",
        type=int,
        default=1,
        help="Current iteration number (default: 1)",
    )

    args = parser.parse_args()

    skill_YOUR_KEY_HERE = Path(args.skill_YOUR_KEY_HERE).resolve()

    with open(args.eval_results) as f:
        eval_results = json.load(f)

    history = []
    if args.history:
        with open(args.history) as f:
            history = json.load(f)

    new_description, updated_history = improve_description(
        skill_YOUR_KEY_HERE=skill_YOUR_KEY_HERE,
        eval_results=eval_results,
        history=history,
        iteration=args.iteration,
    )

    output = {
        "new_description": new_description,
        "length": len(new_description),
        "within_limit": len(new_description) <= MAX_DESCRIPTION_LENGTH,
        "history": updated_history,
    }

    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
