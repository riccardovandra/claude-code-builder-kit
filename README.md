# Claude Code Builder Kit

A bundle of three skills that turn Claude Code into a self-improving system. Drop them into any Claude Code workspace and you can design new capabilities, package them up, and ship them, all from inside the same session.

| Skill | What it does |
|---|---|
| `explore` | Walks a domain expert through a 4-phase interview (elicit, model, verify, specify) and produces a buildable spec for Claude Code. Use when you have a wish but don't know what Claude Code can do or how to scope it. |
| `meta-builder` | Creates, modifies, evaluates, and optimizes Claude Code primitives (skills, commands, agents, hooks, MCP, settings, output styles, plugins). The single entry point for all primitive work. |
| `leadmagnet-packager` | Packages skills and commands into clean, shareable mini-workspaces. Strips secrets, sanitizes paths, generates docs, produces a zip. |

A bonus `primitive-architect` agent is included because `meta-builder` delegates the heavy lifting to it.

---

## How the three fit together

```
   idea, vaguely formed
        │
        ▼
   /explore           ──►  spec at workspace/_system/explore-briefs/SLUG.md
        │
        ▼
   /meta-builder      ──►  built skill / command / agent / hook / ...
        │
        ▼
   /leadmagnet-packager ──►  shareable folder + zip
```

You don't have to use them as a pipeline. Each one stands on its own.

---

## Install

### Prerequisites

- [Claude Code](https://www.anthropic.com/claude-code)
- [UV](https://github.com/astral-sh/uv) (for the Python scripts inside `meta-builder` and `leadmagnet-packager`)

### Option A — project level (recommended)

From the root of any Claude Code workspace:

```bash
cp -R /path/to/this/repo/.claude .
```

Now `/explore`, `/meta-builder`, and `/leadmagnet-packager` are available in that workspace.

### Option B — user level (available everywhere)

```bash
mkdir -p ~/.claude/skills ~/.claude/agents
cp -R /path/to/this/repo/.claude/skills/explore ~/.claude/skills/
cp -R /path/to/this/repo/.claude/skills/meta-builder ~/.claude/skills/
cp -R /path/to/this/repo/.claude/skills/leadmagnet-packager ~/.claude/skills/
cp /path/to/this/repo/.claude/agents/primitive-architect.md ~/.claude/agents/
```

### Option C — git clone

```bash
git clone https://github.com/YOUR_USER/claude-code-builder-kit.git
cd claude-code-builder-kit
# then copy .claude/ wherever you want it (see A or B above)
```

---

## Usage

In any Claude Code session, just trigger by intent or name:

```
/explore I want a skill that drafts LinkedIn replies in my voice
/meta-builder build a skill that summarizes my Notion pages
/leadmagnet-packager package up my outreach skills as a sharable bundle
```

Or trigger by description. The skills are written so Claude auto-picks them when the intent matches:

```
"Help me design a workflow that does X"          ──►  explore
"Create a new skill that does Y"                 ──►  meta-builder
"Bundle these skills so I can share them"        ──►  leadmagnet-packager
```

---

## What's in the box

```
.claude/
├── agents/
│   └── primitive-architect.md
├── output-styles/
│   └── BANNED.md                  # writing style guard used by some skills
└── skills/
    ├── explore/                   # 4-phase capability interview
    ├── meta-builder/              # all 10 Claude Code primitives + evals
    └── leadmagnet-packager/       # sanitize + zip skills for sharing
```

The `meta-builder` skill ships with reference guides for every Claude Code primitive (skills, agents, commands, hooks, MCP, settings, output styles, plugins, memory, evals), rubrics for grading skills, and Python utilities for running evaluations.

---

## License

MIT. Use it, fork it, share it.
