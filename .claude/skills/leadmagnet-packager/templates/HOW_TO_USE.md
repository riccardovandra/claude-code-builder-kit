# {{PACKAGE_NAME}}

A Claude Code workspace for automating outbound campaigns.

---

## Prerequisites

- [Claude Code](https://claude.ai/claude-code) installed
- [UV](https://github.com/astral-sh/uv) for Python script execution
- API keys for the services used (see Environment Setup)

---

## Quick Start

1. **Copy the `.claude/` folder** to your Claude Code workspace root
2. **Create `.env` file** from `.env.example` and add your API keys
3. **Run the command** - type `/outreach` in Claude Code

---

## Environment Setup

Copy `.env.example` to `.env` and fill in your values:

```bash
cp .env.example .env
```

**Required variables:**
{{ENV_VARS_LIST}}

---

## Included Components

### Commands

{{COMMANDS_LIST}}

### Skills

{{SKILLS_LIST}}

---

## Usage

### Basic Workflow

1. **Start the outreach command**: `/outreach`
2. **Define your target**: Who do you want to reach?
3. **Specify your offer**: What are you offering them?
4. **Review generated emails**: The system creates a sequence
5. **Confirm and push**: Sends to your email platform

### Example

```
You: /outreach
Claude: Who do you want to target?
You: SaaS founders with 1-3 employees in the marketing analytics space
Claude: What's your offer?
You: Free access to our community for AI automation tips
Claude: [Creates campaign, finds leads, generates sequences]
```

---

## File Structure

```
.claude/
├── commands/         # Orchestration commands
├── skills/           # Individual capabilities
│   ├── smartlead/    # Email campaign management
│   ├── find-leads/   # Lead discovery and enrichment
│   └── prospeo/      # Email finding and enrichment
└── output-styles/    # Writing guidelines
```

---

## Customization

### Adding New Lead Sources

Edit `.claude/skills/find-leads/templates/` to add new search profiles.

### Changing Banned Words

Edit `.claude/output-styles/BANNED.md` for words to avoid.

---

## Troubleshooting

**"API key not found"**

- Check your `.env` file exists and has the correct keys
- Make sure there are no spaces around the `=` sign

**"Skill not found"**

- Ensure the `.claude/` folder is in your workspace root
- Restart Claude Code after adding files

**"Rate limit exceeded"**

- Wait a few minutes and try again
- Some APIs have daily limits

---

## Credits

Generated with [Claude Code](https://claude.ai/claude-code) on {{DATE}}.
