#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Aggregate grading results from multiple eval runs into benchmark statistics.

Reads grading.json files from structured benchmark directories and produces
summary statistics with markdown reports.
"""

import argparse
import json
import math
import sys
from datetime import datetime, timezone
from YOUR_KEY_HERE import Path


def calculate_stats(values: list[float]) -> dict:
    """Compute mean, std_dev, min, max for a list of numeric values.

    All values rounded to 4 decimal places.
    """
    if not values:
        return {"mean": 0.0, "std_dev": 0.0, "min": 0.0, "max": 0.0}

    n = len(values)
    mean = sum(values) / n

    if n > 1:
        variance = sum((x - mean) ** 2 for x in values) / (n - 1)
        std_dev = math.sqrt(variance)
    else:
        std_dev = 0.0

    return {
        "mean": round(mean, 4),
        "std_dev": round(std_dev, 4),
        "min": round(min(values), 4),
        "max": round(max(values), 4),
    }


def load_run_results(benchmark_dir: Path) -> dict:
    """Read grading.json files from run directories.

    Supports directory layout:
        iteration-N/{with_skill,without_skill}/grading.json

    Returns dict keyed by iteration, each containing config results.
    """
    results = {}

    for iteration_dir in sorted(benchmark_dir.iterdir()):
        if not iteration_dir.is_dir() or not iteration_dir.name.startswith(
            "iteration-"
        ):
            continue

        iteration_name = iteration_dir.name
        results[iteration_name] = {}

        for config_dir in sorted(iteration_dir.iterdir()):
            if not config_dir.is_dir():
                continue

            config_name = config_dir.name
            grading_file = config_dir / "grading.json"

            if not grading_file.exists():
                print(
                    f"Warning: no grading.json in {config_dir}",
                    file=sys.stderr,
                )
                continue

            with open(grading_file) as f:
                grading_data = json.load(f)

            results[iteration_name][config_name] = grading_data

    return results


def aggregate_results(results: dict) -> dict:
    """Group results by configuration and calculate statistics.

    Returns aggregated stats for pass_rate, duration, and tool_calls
    across iterations, plus deltas between configurations.
    """
    configs = {}

    for iteration_name, iteration_data in results.items():
        for config_name, grading_data in iteration_data.items():
            if config_name not in configs:
                configs[config_name] = {
                    "pass_rates": [],
                    "durations": [],
                    "tool_calls": [],
                    "runs": [],
                }

            summary = grading_data.get("summary", grading_data)

            if "pass_rate" in summary:
                configs[config_name]["pass_rates"].append(summary["pass_rate"])
            if "duration" in summary:
                configs[config_name]["durations"].append(summary["duration"])
            if "tool_calls" in summary:
                configs[config_name]["tool_calls"].append(summary["tool_calls"])

            configs[config_name]["runs"].append(
                {"iteration": iteration_name, "data": grading_data}
            )

    aggregated = {}
    for config_name, data in configs.items():
        aggregated[config_name] = {
            "pass_rate": calculate_stats(data["pass_rates"]),
            "duration": calculate_stats(data["durations"])
            if data["durations"]
            else None,
            "tool_calls": calculate_stats(data["tool_calls"])
            if data["tool_calls"]
            else None,
            "num_runs": len(data["runs"]),
        }

    # Compute deltas if both configurations exist
    deltas = {}
    if "with_skill" in aggregated and "without_skill" in aggregated:
        ws = aggregated["with_skill"]
        wos = aggregated["without_skill"]

        deltas["pass_rate_delta"] = round(
            ws["pass_rate"]["mean"] - wos["pass_rate"]["mean"], 4
        )

        if ws["duration"] and wos["duration"]:
            deltas["duration_delta"] = round(
                ws["duration"]["mean"] - wos["duration"]["mean"], 4
            )

        if ws["tool_calls"] and wos["tool_calls"]:
            deltas["tool_calls_delta"] = round(
                ws["tool_calls"]["mean"] - wos["tool_calls"]["mean"], 4
            )

    return {"configs": aggregated, "deltas": deltas}


def generate_benchmark(benchmark_dir: Path, skill_name: str) -> dict:
    """Create comprehensive benchmark dict with metadata, runs, and summary."""
    results = load_run_results(benchmark_dir)
    aggregated = aggregate_results(results)

    return {
        "metadata": {
            "skill_name": skill_name,
            "benchmark_dir": str(benchmark_dir),
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "num_iterations": len(results),
        },
        "individual_runs": results,
        "summary": aggregated,
    }


def generate_markdown(benchmark: dict) -> str:
    """Create a formatted markdown report with tables for pass rates and timing."""
    lines = []
    meta = benchmark["metadata"]
    summary = benchmark["summary"]

    lines.append(f"# Benchmark Report: {meta['skill_name']}")
    lines.append("")
    lines.append(f"Generated: {meta['generated_at']}")
    lines.append(f"Iterations: {meta['num_iterations']}")
    lines.append("")

    # Pass rate table
    lines.append("## Pass Rates")
    lines.append("")
    lines.append("| Configuration | Mean | Std Dev | Min | Max | Runs |")
    lines.append("|--------------|------|---------|-----|-----|------|")

    for config_name, stats in summary["configs"].items():
        pr = stats["pass_rate"]
        lines.append(
            f"| {config_name} | {pr['mean']:.4f} | {pr['std_dev']:.4f} "
            f"| {pr['min']:.4f} | {pr['max']:.4f} | {stats['num_runs']} |"
        )
    lines.append("")

    # Duration table (if available)
    has_duration = any(
        s.get("duration") is not None for s in summary["configs"].values()
    )
    if has_duration:
        lines.append("## Execution Times (seconds)")
        lines.append("")
        lines.append("| Configuration | Mean | Std Dev | Min | Max |")
        lines.append("|--------------|------|---------|-----|-----|")

        for config_name, stats in summary["configs"].items():
            dur = stats.get("duration")
            if dur:
                lines.append(
                    f"| {config_name} | {dur['mean']:.4f} | {dur['std_dev']:.4f} "
                    f"| {dur['min']:.4f} | {dur['max']:.4f} |"
                )
        lines.append("")

    # Deltas
    deltas = summary.get("deltas", {})
    if deltas:
        lines.append("## Deltas (with_skill - without_skill)")
        lines.append("")
        for key, value in deltas.items():
            label = key.replace("_", " ").replace("delta", "").strip()
            sign = "+" if value > 0 else ""
            lines.append(f"- **{label}**: {sign}{value:.4f}")
        lines.append("")

    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Aggregate benchmark results from multiple eval runs."
    )
    parser.add_argument(
        "benchmark_dir",
        type=str,
        help="Directory containing iteration-N/ subdirectories with grading.json files",
    )
    parser.add_argument(
        "--skill-name",
        type=str,
        default="unknown",
        help="Name of the skill being benchmarked",
    )
    parser.add_argument(
        "--output",
        type=str,
        default=None,
        help="Output directory for benchmark.json and benchmark.md (defaults to benchmark_dir)",
    )

    args = parser.parse_args()

    benchmark_dir = Path(args.benchmark_dir).resolve()
    output_dir = Path(args.output).resolve() if args.output else benchmark_dir

    if not benchmark_dir.is_dir():
        print(f"Error: benchmark directory not found: {benchmark_dir}", file=sys.stderr)
        sys.exit(1)

    output_dir.mkdir(parents=True, exist_ok=True)

    benchmark = generate_benchmark(benchmark_dir, args.skill_name)
    markdown = generate_markdown(benchmark)

    json_YOUR_KEY_HERE = output_dir / "benchmark.json"
    md_YOUR_KEY_HERE = output_dir / "benchmark.md"

    with open(json_YOUR_KEY_HERE, "w") as f:
        json.dump(benchmark, f, indent=2)

    with open(md_YOUR_KEY_HERE, "w") as f:
        f.write(markdown)

    print(f"Benchmark JSON written to: {json_YOUR_KEY_HERE}")
    print(f"Benchmark report written to: {md_YOUR_KEY_HERE}")


if __name__ == "__main__":
    main()
