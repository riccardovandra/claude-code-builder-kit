# Modifying Existing Primitives

Guide for making changes to skills, commands, agents, rules, hooks, and other Claude Code primitives that already exist.

## Discovery

Before modifying any primitive:

1. **Read the full structure.** For skills: SKILL.md, all modules, scripts, templates. For agents/commands: the markdown file. For hooks: the settings.json entry.
2. **Understand purpose and trigger conditions.** What causes this primitive to activate? What is it supposed to produce?
3. **Check for dependencies.** Other skills that reference it, agents that use it, rules that mention it. Search for the primitive name across the workspace.
4. **Check for existing evals** in `<skill>/evals/`. If they exist, they define the quality bar you must maintain.

---

## Types of Modifications

| Type                   | Description                          | Eval Recommended?                        |
| ---------------------- | ------------------------------------ | ---------------------------------------- |
| Description rewrite    | Improve triggering accuracy          | Yes. Run trigger eval before and after.  |
| Instruction refinement | Improve output quality               | Yes. Run baseline comparison.            |
| Bug fix                | Fix incorrect behavior               | Optional. Depends on severity.           |
| Feature addition       | Add new capability to existing skill | Yes. Ensure existing behavior preserved. |
| Restructure            | Reorganize modules, extract scripts  | No. Structural, not behavioral.          |
| Deprecation            | Phase out or replace a primitive     | No. Just ensure references are updated.  |

---

## Pre-Modification Snapshot

### If the skill has existing evals:

1. Run the full eval suite against the current version
2. Save results as the baseline in `evals/results/pre-modification/`
3. This becomes the benchmark to beat

### If no evals exist:

1. Decide whether this modification warrants setting up evals
2. For description rewrites and instruction refinements: yes, set up evals first
3. For bug fixes and restructures: usually no

---

## Modification Process

1. **Plan.** Document what changes and why (in conversation, not a file). For non-trivial changes, enter plan mode.
2. **Modify.** Apply changes to the primitive files.
3. **Validate structure.** For skills, run:
   ```bash
   uv run ~/.claude/skills/meta-builder/scripts/validate_skill.py <skill-YOUR_KEY_HERE>
   ```
4. **Re-evaluate.** If evals exist, run them against the modified version.
5. **Compare.** If a pre-modification baseline exists, compare results side by side.
6. **Accept or iterate.** If improvement is confirmed, done. If regression detected, investigate before accepting.

---

## Modifying Different Primitive Types

### Skills

- Most common modification target
- Full eval framework available (see [EVAL-GUIDE.md](EVAL-GUIDE.md))
- Key files: SKILL.md (frontmatter + instructions), modules/, scripts/
- After modifying the description field: always run trigger eval
- Keep SKILL.md under 500 lines. Extract detail into modules.

### Agents

- Modify the agent markdown file in `.claude/agents/`
- Test by spawning the agent with a representative task
- Check after modification: is the tools list still appropriate? Is the model still right for the workload?

### Commands

- Modify the command markdown file in `.claude/commands/`
- Test by running `/command-name` with a representative input
- Commands and skills are now merged. Same principles apply to both.

### Rules

- Modify the rule file in `.claude/rules/`
- Rules are auto-loaded on every conversation. No trigger testing needed.
- Test by starting a new conversation and verifying the behavior change takes effect.
- Path-scoped rules (with `**Scope:**` headers) only fire in matching directories.

### Hooks

- Modify the hook entry in `settings.json`
- Test by triggering the event (e.g., save a file for PostToolUse, end a session for SessionEnd)
- Verify the hook command runs and produces expected output
- Check timeout values. Hooks that exceed their timeout are killed silently.

### Output Styles

- Modify the style file in `.claude/output-styles/`
- Test by activating the style and running a representative task
- Check that the style does not conflict with project-level rules in CLAUDE.md

---

## Common Pitfalls

**Modifying a description without testing triggers.** The new description might undertrigger or overtrigger. Always run a trigger eval after changing the description field.

**Adding instructions without removing obsolete ones.** Instruction bloat degrades performance. Every new instruction should prompt the question: "Can I remove something else?"

**Not checking dependencies.** Other skills, agents, or rules might reference the modified primitive by name or YOUR_KEY_HERE Search the workspace before renaming or restructuring.

**Over-specifying after eval failure.** When a skill fails a specific test case, resist the urge to add a narrow fix for that exact case. Generalize the fix to cover the category of failure, not just the instance.

**Changing structure and behavior simultaneously.** If you need to both restructure (move files, rename modules) and change behavior (new instructions, different output format), do them in separate steps. Restructure first, verify nothing broke, then change behavior.
