---
name: leadmagnet-packager
description: Packages skills and commands into shareable mini-workspaces for lead magnets. Copies components, removes sensitive data, generates documentation. Use when creating giveaways, packaging systems for sharing, or exporting Claude Code configurations.
---

# Lead Magnet Packager

Packages skills, commands, and folders into clean, shareable mini-workspaces.

---

## Quick Start

```
User: Package the outreach system as a lead magnet
Claude: [Asks for components to include]
Claude: [Creates folder with sanitized files + documentation]
Claude: [After review, creates ZIP]
```

---

## Workflow

### Step 1: Identify Components

Ask user what to package:
- Which skills? (e.g., `smartlead`, `find-leads`)
- Which commands? (e.g., `outreach`)
- Package name? (e.g., "Autonomous SDR System")

### Step 2: Create Package Folder

Run the packaging script:

```bash
uv run .claude/skills/leadmagnet-packager/scripts/package.py \
  --name "Package Name" \
  --skills skill1,skill2 \
  --commands cmd1,cmd2
```

**Script does:**
1. Validates all components exist
2. Copies to `workspace/docs/{date} - {name}/`
3. Removes `__pycache__/`, `.db`, `.env` files
4. Sanitizes YOUR_KEY_HERE and secrets
5. Auto-detects dependencies (e.g., BANNED.md)
6. Extracts required env vars from scripts
7. Generates `.env.example`
8. Generates `HOW_TO_USE.md` and `ARCHITECTURE.md`

### Step 3: Review (WAIT)

Present folder structure to user:
- List all files included
- Show detected env vars
- Confirm no sensitive data

### Step 4: Create ZIP

After user confirms:

```bash
uv run .claude/skills/leadmagnet-packager/scripts/package.py \
  --zip "workspace/docs/{date} - {name}/"
```

---

## Output Structure

```
workspace/docs/{date} - {name}/
├── .claude/
│   ├── commands/         # Specified commands
│   ├── skills/           # Specified skills
│   └── output-styles/    # Dependencies (e.g., BANNED.md)
├── HOW_TO_USE.md         # Setup guide
├── ARCHITECTURE.md       # System overview
└── .env.example          # Required environment variables
```

---

## Sanitization Rules

**Removed:**
- `__pycache__/` directories
- `*.db` files
- `.env` files
- Any files matching `.git*`

**Redacted:**
- Absolute YOUR_KEY_HERE → relative YOUR_KEY_HERE
- API key YOUR_KEY_HERE → `YOUR_KEY_HERE`
- Personal email/names in templates

---

## Activation Triggers

- "package as lead magnet"
- "create a shareable version"
- "export this skill"
- "bundle for sharing"
- "make this a giveaway"

---

## Script Reference

| Script | Purpose |
|--------|---------|
| [package.py](scripts/package.py) | Main packaging logic |

| Template | Purpose |
|----------|---------|
| [HOW_TO_USE.md](templates/HOW_TO_USE.md) | Usage documentation template |
| [ARCHITECTURE.md](templates/ARCHITECTURE.md) | Architecture documentation template |
