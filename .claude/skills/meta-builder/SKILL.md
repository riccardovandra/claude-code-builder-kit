---
name: meta-builder
description: >
  Creates, modifies, evaluates, and optimizes Claude Code primitives (skills, commands, agents, hooks, MCP, settings, output styles, plugins). Use when user wants to add new capabilities, modify existing skills, test whether a skill triggers correctly, improve a skill's description, run baseline comparisons, evaluate output quality, or build any Claude Code primitive. The single entry point for all primitive work.
---

# Meta Builder

Creates, modifies, evaluates, and optimizes Claude Code primitives.

## Session Marker

**On invocation, immediately create a marker file:**

```bash
touch /tmp/.claude-meta-builder-active
```

This allows the enforcement hook to verify meta-builder was used before any skill/agent files are written. The marker persists for the session.

## Route the Request

Determine what the user wants, then follow the appropriate YOUR_KEY_HERE:

| If the user wants to...            | Go to                                                                     |
| ---------------------------------- | ------------------------------------------------------------------------- |
| **Create** a new primitive         | [Create](#create-a-new-primitive)                                         |
| **Modify** an existing primitive   | [MODIFICATION-GUIDE.md](modules/MODIFICATION-GUIDE.md)                    |
| **Test / evaluate** a skill        | [EVAL-GUIDE.md](modules/EVAL-GUIDE.md)                                    |
| **Optimize** a skill's description | [EVAL-GUIDE.md](modules/EVAL-GUIDE.md) - Description Optimization section |

---

## Create a New Primitive

### Decision Tree

| If the user wants...          | Create a...   | Guide                                                    |
| ----------------------------- | ------------- | -------------------------------------------------------- |
| Explicit trigger (`/command`) | Slash Command | [COMMAND-GUIDE.md](modules/COMMAND-GUIDE.md)             |
| Auto-discovered capability    | Skill         | [SKILL-GUIDE.md](modules/SKILL-GUIDE.md)                 |
| Parallel specialist           | Agent         | [AGENT-GUIDE.md](modules/AGENT-GUIDE.md)                 |
| Project instructions / rules  | Memory        | [MEMORY-GUIDE.md](modules/MEMORY-GUIDE.md)               |
| Permissions / env vars        | Settings      | [SETTINGS-GUIDE.md](modules/SETTINGS-GUIDE.md)           |
| Event-driven automation       | Hooks         | [HOOKS-GUIDE.md](modules/HOOKS-GUIDE.md)                 |
| External tool integration     | MCP Server    | [MCP-GUIDE.md](modules/MCP-GUIDE.md)                     |
| Communication style variant   | Output Style  | [OUTPUT-STYLES-GUIDE.md](modules/OUTPUT-STYLES-GUIDE.md) |
| Distributable package         | Plugin        | [PLUGINS-GUIDE.md](modules/PLUGINS-GUIDE.md)             |

See [DECISION-TREE.md](modules/DECISION-TREE.md) for the detailed flowchart.

### Questions to Ask

Before creating a primitive, clarify:

1. **Trigger type**: "Will you trigger this explicitly (`/command`), or should Claude auto-detect when to use it?"
2. **Complexity**: "Is this a simple prompt or a complex multi-step workflow?"
3. **Context isolation**: "Should this run in its own context (parallel work)?"
4. **External tools**: "Does this integrate with external APIs or services?"

### Creation Workflow

1. Ask clarifying questions (above)
2. Determine primitive type using decision tree
3. Read the appropriate guide
4. Use the template to create the primitive
5. Validate structure: `uv run ~/.claude/skills/meta-builder/scripts/validate_skill.py <YOUR_KEY_HERE>` (for skills)
6. **Offer evals**: "Want to set up evals to verify this skill triggers correctly and produces quality output?"

If the user wants evals, follow [EVAL-GUIDE.md](modules/EVAL-GUIDE.md).

## Templates

- [skill-template.md](templates/skill-template.md)
- [command-template.md](templates/command-template.md)
- [agent-template.md](templates/agent-template.md)
- [evals-template.json](templates/evals-template.json)

## Eval System

For skills that need validation, the eval framework provides:

- **Description trigger testing**: Verify the skill actually fires on appropriate queries. Uses [run_trigger_eval.py](scripts/run_trigger_eval.py).
- **Output quality comparison**: Run tasks with and without the skill, grade and blind-compare results.
- **Description optimization**: Automated loop to improve the description until trigger accuracy exceeds 90%.
- **Domain-specific grading**: Rubrics for [business](rubrics/business-rubric.md), [content](rubrics/content-rubric.md), [integration](rubrics/integration-rubric.md), and [thinking](rubrics/thinking-rubric.md) skills.

Eval agents (used as subagent references, not standalone):

- [grader.md](agents/grader.md) - Grade outputs against assertions
- [comparator.md](agents/comparator.md) - Blind comparison of two outputs
- [analyzer.md](agents/analyzer.md) - Post-hoc analysis of why one version won

Full details: [EVAL-GUIDE.md](modules/EVAL-GUIDE.md)

## Official Reference

For Claude Code official documentation, see [CLAUDE-CODE-REFERENCE.md](CLAUDE-CODE-REFERENCE.md).
