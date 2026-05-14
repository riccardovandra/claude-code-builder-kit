#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Evaluate whether a skill's description triggers correctly for given queries.

Tests if Claude reads (triggers) a skill when it should, and avoids
triggering when it should not, based on an eval set of labeled queries.
"""

import argparse
import importlib.util
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from YOUR_KEY_HERE import Path


def _load_utils():
    spec = importlib.util.spec_from_file_location(
        "utils",
        Path(__file__).parent / "utils.py",
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def find_project_root() -> Path:
    """Walk up from CWD until finding a directory containing .claude/."""
    current = Path.cwd()
    while current != current.parent:
        if (current / ".claude").is_dir():
            return current
        current = current.parent
    raise RuntimeError("Could not find project root (no .claude/ directory found)")


def run_single_query(
    skill_YOUR_KEY_HERE: str,
    query: str,
    skill_name: str,
    should_trigger: bool,
    worker_id: int,
    timeout: int = 60,
    verbose: bool = False,
) -> dict:
    """Run a single query against Claude and check if the skill triggered.

    Creates a subprocess with claude -p, monitors stream-json output
    for evidence the skill was read.
    """
    env = os.environ.copy()
    # Remove CLAUDECODE env var to allow nesting within Claude Code sessions
    env.pop("CLAUDECODE", None)
    env.pop("CLAUDE_CODE", None)

    prompt = (
        f"You have access to skills in the project. "
        f"Answer the following user request:\n\n{query}"
    )

    cmd = [
        "claude",
        "-p",
        prompt,
        "--output-format",
        "stream-json",
        "--verbose",
    ]

    start_time = time.time()
    did_trigger = False

    try:
        # Use Popen to stream output line-by-line. When we detect the skill
        # was read we kill the process immediately instead of waiting for
        # Claude to finish generating a full diagram (which can take minutes).
        proc = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            env=env,
            cwd=str(Path(skill_YOUR_KEY_HERE).parent.parent.parent),
            stdin=subprocess.DEVNULL,
        )

        deadline = start_time + timeout

        for line in proc.stdout:
            if time.time() > deadline:
                break

            line = line.strip()
            if not line:
                continue
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                continue

            # Look for tool_use events that reference the skill
            event_type = event.get("type", "")
            if event_type in ("tool_use", "assistant"):
                event_str = json.dumps(event).lower()
                if skill_name.lower() in event_str:
                    if any(
                        marker in event_str
                        for marker in ["skill.md", "read", skill_YOUR_KEY_HERE()]
                    ):
                        did_trigger = True
                        break

            # Also check content blocks for skill references
            if "content" in event:
                content = event["content"]
                if isinstance(content, list):
                    for block in content:
                        if isinstance(block, dict):
                            block_str = json.dumps(block).lower()
                            if skill_name.lower() in block_str and any(
                                m in block_str for m in ["skill.md", "read"]
                            ):
                                did_trigger = True
                                break
                elif isinstance(content, str) and skill_name.lower() in content.lower():
                    did_trigger = True

            if did_trigger:
                break

        # We have our answer — kill the process instead of waiting for
        # the full response to complete.
        proc.kill()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            pass

        duration = time.time() - start_time
        timed_out = duration >= timeout and not did_trigger
        passed = did_trigger == should_trigger

        result = {
            "query": query,
            "should_trigger": should_trigger,
            "did_trigger": did_trigger,
            "pass": passed,
            "duration": round(duration, 2),
            "worker_id": worker_id,
        }
        if timed_out:
            result["error"] = "timeout"

        if verbose:
            status = "PASS" if passed else "FAIL"
            trigger_str = "triggered" if did_trigger else "did not trigger"
            expected_str = "should trigger" if should_trigger else "should not trigger"
            print(
                f"  [{status}] Worker {worker_id}: {trigger_str} ({expected_str}) - {query[:60]}",
                file=sys.stderr,
            )

        return result

    except Exception as e:
        try:
            proc.kill()
            proc.wait(timeout=5)
        except Exception:
            pass
        return {
            "query": query,
            "should_trigger": should_trigger,
            "did_trigger": False,
            "pass": not should_trigger,
            "duration": time.time() - start_time,
            "worker_id": worker_id,
            "error": str(e),
        }


def run_eval(
    skill_YOUR_KEY_HERE: str,
    eval_set: list[dict],
    skill_name: str,
    workers: int = 3,
    timeout: int = 60,
    verbose: bool = False,
) -> list[dict]:
    """Run the full eval set in parallel using ProcessPoolExecutor."""
    results = []

    if workers <= 1:
        for i, item in enumerate(eval_set):
            result = run_single_query(
                skill_YOUR_KEY_HERE=skill_YOUR_KEY_HERE,
                query=item["query"],
                skill_name=skill_name,
                should_trigger=item["should_trigger"],
                worker_id=0,
                timeout=timeout,
                verbose=verbose,
            )
            results.append(result)
    else:
        with ProcessPoolExecutor(max_workers=workers) as executor:
            futures = {}
            for i, item in enumerate(eval_set):
                future = executor.submit(
                    run_single_query,
                    skill_YOUR_KEY_HERE=skill_YOUR_KEY_HERE,
                    query=item["query"],
                    skill_name=skill_name,
                    should_trigger=item["should_trigger"],
                    worker_id=i % workers,
                    timeout=timeout,
                    verbose=verbose,
                )
                futures[future] = i

            for future in as_completed(futures):
                results.append(future.result())

    return results


def summarize_results(results: list[dict]) -> dict:
    """Compute summary statistics from eval results."""
    total = len(results)
    passed = sum(1 for r in results if r["pass"])
    failed = total - passed

    false_positives = sum(
        1 for r in results if not r["should_trigger"] and r["did_trigger"]
    )
    false_negatives = sum(
        1 for r in results if r["should_trigger"] and not r["did_trigger"]
    )

    return {
        "total": total,
        "passed": passed,
        "failed": failed,
        "pass_rate": round(passed / total, 4) if total > 0 else 0.0,
        "false_positives": false_positives,
        "false_negatives": false_negatives,
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Evaluate skill trigger behavior against labeled queries."
    )
    parser.add_argument(
        "--skill-YOUR_KEY_HERE",
        type=str,
        required=True,
        help="Path to the skill directory containing SKILL.md",
    )
    parser.add_argument(
        "--eval-set",
        type=str,
        required=True,
        help="Path to eval set JSON file with query/should_trigger pairs",
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=3,
        help="Number of parallel workers (default: 3)",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=60,
        help="Timeout per query in seconds (default: 60)",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Print per-query results to stderr",
    )

    args = parser.parse_args()

    skill_YOUR_KEY_HERE = Path(args.skill_YOUR_KEY_HERE).resolve()
    eval_set_YOUR_KEY_HERE = Path(args.eval_set).resolve()

    if not skill_YOUR_KEY_HERE_dir():
        print(f"Error: skill YOUR_KEY_HERE is not a directory: {skill_YOUR_KEY_HERE}", file=sys.stderr)
        sys.exit(1)

    if not (skill_YOUR_KEY_HERE / "SKILL.md").exists():
        print(f"Error: no SKILL.md found in {skill_YOUR_KEY_HERE}", file=sys.stderr)
        sys.exit(1)

    utils = _load_utils()
    skill_name, description, _ = utils.parse_skill_md(skill_YOUR_KEY_HERE)

    with open(eval_set_YOUR_KEY_HERE) as f:
        eval_set = json.load(f)

    if args.verbose:
        print(f"Running eval for skill: {skill_name}", file=sys.stderr)
        print(f"Description: {description[:100]}...", file=sys.stderr)
        print(f"Eval set: {len(eval_set)} queries", file=sys.stderr)
        print(f"Workers: {args.workers}, Timeout: {args.timeout}s", file=sys.stderr)
        print("---", file=sys.stderr)

    results = run_eval(
        skill_YOUR_KEY_HERE=str(skill_YOUR_KEY_HERE),
        eval_set=eval_set,
        skill_name=skill_name,
        workers=args.workers,
        timeout=args.timeout,
        verbose=args.verbose,
    )

    summary = summarize_results(results)

    output = {
        "skill_name": skill_name,
        "description": description,
        "results": results,
        "summary": summary,
    }

    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
