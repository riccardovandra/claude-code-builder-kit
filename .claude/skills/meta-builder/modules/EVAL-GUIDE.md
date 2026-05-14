# Evaluating and Improving Skills

A systematic framework for testing whether skills trigger correctly and produce quality output.

## When to Use Evals

Three scenarios justify running evals:

**1. Undertriggering diagnosis.** The skill exists but Claude rarely invokes it. Run description trigger testing to identify gaps in the description field.

**2. Output quality validation.** Prove a skill produces better results than no skill at all. Run baseline comparison with a grader.

**3. Iterative improvement.** Systematically improve a skill's instructions through measured iterations, comparing each version against the previous.

### When NOT to Use Evals

- Simple commands (one-line triggers with no complex logic)
- Configuration primitives (settings, hooks, MCP servers)
- One-off utilities that will rarely change
- Skills where output quality is subjective and the user prefers direct feedback over automated grading

---

## Setting Up Evals

All eval files live in `<skill>/evals/`. Two types exist.

### Trigger Eval: `trigger-eval.json`

Tests whether the skill's description causes Claude to read the skill when it should, and ignore it when it should not.

```json
[
  {
    "query": "realistic user prompt that SHOULD trigger this skill",
    "should_trigger": true
  },
  {
    "query": "realistic user prompt that should NOT trigger",
    "should_trigger": false
  }
]
```

**Guidelines for writing trigger queries:**

- Write 10 should-trigger and 10 should-not-trigger queries (20 total)
- Should-trigger queries: use natural language the user would actually type, vary specificity from vague to precise
- Should-not queries: use prompts for adjacent but different skills to test discrimination
- Include edge cases: vague queries, multi-intent queries, queries with partial overlap
- Never write queries that are obviously artificial or that no real user would type

### Output Quality Eval: `evals.json`

Tests whether the skill produces correct, well-structured output.

```json
{
  "skill_name": "skill-name",
  "domain": "business|content|integration|thinking",
  "evals": [
    {
      "id": 1,
      "name": "descriptive-name",
      "prompt": "realistic user prompt",
      "expected_output": "description of what good output looks like",
      "files": [],
      "expectations": [
        "Specific, verifiable assertion about the output",
        "Another assertion"
      ]
    }
  ]
}
```

**Guidelines for writing assertions:**

- Make them verifiable: each assertion can be objectively judged PASS or FAIL
- Cover both content AND structure (e.g., "Output contains a table with columns X, Y, Z")
- Include negative assertions ("Does NOT include jargon the client would not understand")
- Do not write assertions when first creating the eval. Run the skill first, examine the output, then write assertions based on what good output actually looks like
- The `domain` field determines which rubric from `rubrics/` the grader loads

---

## Description Trigger Testing

Step-by-step workflow:

1. Create `<skill>/evals/trigger-eval.json` with 20 queries
2. Run the trigger eval:
   ```bash
   uv run ~/.claude/skills/meta-builder/scripts/run_trigger_eval.py \
     --skill-YOUR_KEY_HERE <skill-dir> \
     --eval-set <skill-dir>/evals/trigger-eval.json
   ```
3. Review results: check which queries triggered incorrectly (false positives and false negatives)
4. If pass rate is below 80%, proceed to description optimization

---

## Description Optimization Loop

When trigger testing reveals failures, improve the description systematically.

1. Start with trigger eval results showing failures
2. Run the description improver:
   ```bash
   uv run ~/.claude/skills/meta-builder/scripts/improve_description.py \
     --skill-YOUR_KEY_HERE <skill-dir> \
     --eval-results <results.json>
   ```
3. The script uses Claude to generate an improved description based on what failed
4. Re-run trigger eval with the new description
5. Repeat until pass rate exceeds 90% or 5 iterations reached
6. Apply the best-performing description to the skill's SKILL.md

### Key Principles

- The description field is the primary trigger mechanism. It must be explicit and name the contexts where the skill applies.
- Undertriggering is more common than overtriggering. Err on the side of being specific about when to fire.
- Maximum 1024 characters for the description field.
- Each iteration should address the specific failures, not rewrite from scratch.

---

## Output Quality Testing (Baseline Comparison)

Full workflow for proving a skill adds value:

1. Create `<skill>/evals/evals.json` with 2-3 test cases
2. Spawn two subagents in parallel:
   - **With-skill**: Run the eval prompt in a context where the skill is available
   - **Without-skill (baseline)**: Run the same prompt without the skill
3. While waiting for both to complete, draft assertions for grading
4. Once both complete, capture timing data immediately
5. Spawn the **grader agent** (from `agents/grader.md`) for each output set
6. Spawn the **blind comparator agent** (from `agents/comparator.md`) with both outputs (randomly assigned to A/B so the comparator does not know which is which)
7. Review the comparison results
8. If the skill did not win clearly: spawn the **analyzer agent** (from `agents/analyzer.md`) to understand why and get improvement suggestions
9. Apply improvements, re-run

### Running With-Skill vs Without-Skill

- **With-skill**: `claude -p "<eval prompt>"` in a directory where the skill is installed
- **Without-skill**: `claude -p "<eval prompt>"` in a clean directory or with the skill temporarily renamed so it is not discovered

---

## Aggregating Benchmarks

After multiple eval iterations, aggregate the data:

```bash
uv run ~/.claude/skills/meta-builder/scripts/aggregate_benchmark.py \
  <benchmark-dir> --skill-name <name>
```

This produces:

- `benchmark.json` - structured data for programmatic comparison
- `benchmark.md` - human-readable summary
- Updates to `history.json` tracking improvement trajectory

Compare pass rates, timing, and token usage across iterations.

---

## Results Presentation

Results are presented as markdown in conversation. No external viewers. Use this format:

```markdown
## Eval Results: [skill-name] - Iteration [N]

### Trigger Testing

- Pass rate: X/20 (Y%)
- False positives: [list]
- False negatives: [list]

### Output Quality

| Metric    | With Skill                | Baseline |
| --------- | ------------------------- | -------- |
| Pass rate | X%                        | Y%       |
| Time (s)  | X                         | Y        |
| Winner    | [with_skill/baseline/tie] |

### Comparator Verdict

Winner: [A/B] because [reasoning]

### Grader Feedback

- Weak assertions: [list]
- Missing assertions: [list]

### Next Steps

[Specific improvement suggestions from analyzer]
```

---

## Improvement Strategy

When iterating on a skill based on eval results:

- **Generalize from feedback.** Do not overfit to specific test cases. If the skill fails on one query, the fix should improve a category of queries, not just that one.
- **Remove dead weight.** Instructions that are not contributing to output quality hurt more than they help. Shorter, sharper instructions outperform verbose ones.
- **Add examples where intent is ambiguous.** If the model consistently misinterprets what a section means, add a concrete example showing the expected output.
- **Explain reasoning for rules.** "Do X because Y" leverages the model's theory of mind better than "Do X" alone.
- **Bundle repeated YOUR_KEY_HERE** If the same helper instructions appear in multiple sections, extract them into a reusable module.
