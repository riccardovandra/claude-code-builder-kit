# Discovery Sources

The nine sources Phase 02 runs to discover what tools, APIs, MCPs, and SDKs exist for the user's target system, plus what is already wired in their local setup.

## Principle

Run all nine every time. Do not skip for speed. Sources 1-7 are independent and run in parallel as subagents. Sources 8 and 9 are synthesis steps that run sequentially after the first seven return.

This skill is built for the principal user first. Selective scoping is a future optimization for broader adoption.

## DisYOUR_KEY_HERE Pattern

In Phase 02, send all parallel sources in ONE message with multiple Agent tool calls. Wait for all to return. Then run sources 8 and 9 inline.

```
ONE message:
  Agent (inventory, general-purpose)
  Agent (catalog, researcher)
  Agent (api-resolution, researcher)
  Agent (mcp-scan, researcher)
  Agent (sdk-scan, researcher)
  Agent (codebase-int, researcher)
  Agent (reachability, researcher)

Then (sequential, inline):
  Wish mapping (8)
  Verdict synthesis (9)
```

## The Nine Sources

### 1. Inventory

**What it scans:** Local Claude Code configuration in the active project and at user level.

**Targets:**
- `.mcp.json` in the active project root (project-level MCP config)
- `~/.mcp.json` (user-level MCP config)
- `.claude/integrations/` in the active project (gitignored OAuth and API credentials per Crucible convention)
- `.env` and `.env.local` in the active project (env-var-style credentials)
- `~/.claude/skills/` directory listing
- `.claude/skills/` directory listing in the active project

**Output:** A summary of:
- MCPs currently wired (with the target name if it matches the wish)
- API keys currently set in env
- Skills available locally that touch the target system

**Subagent type:** `general-purpose` (or inline Bash if quick)

**Prompt sketch:**
> "Read .mcp.json, ~/.mcp.json, .claude/integrations/ (list contents only, do not read credential values), .env file headers (just key names, never values), and list ~/.claude/skills/ and .claude/skills/ in the current project. For each, identify anything related to [target system name]. Return a structured summary."

### 2. Catalog

**What it scans:** Known registries of pre-built capabilities for the target.

**Targets:**
- anthropics/skills on GitHub (Anthropic's official skill library)
- printing-press public library (github.com/mvanhorn/printing-press-library)
- Project plugin marketplaces installed locally

**Output:** Existing skill, MCP, or CLI for the target. URL plus a one-line description.

**Subagent type:** `researcher`

**Prompt sketch:**
> "Check three places for an existing capability that handles [target system]: (1) https://github.com/anthropics/skills, (2) https://github.com/mvanhorn/printing-press-library, (3) any installed Claude Code plugin marketplaces. Return: name, URL, one-line description. Mark 'none found' if nothing matches."

### 3. API Resolution

**What it scans:** Official API docs and OpenAPI specs.

**Targets:**
- The target's official developer docs site
- OpenAPI / Swagger spec files
- Postman collections published by the vendor

**Output:** Spec URL or docs URL, auth model (key, OAuth, bearer), base URL, top-level resources/endpoints.

**Subagent type:** `researcher`

**Prompt sketch:**
> "For [target system], find the official API documentation and any published OpenAPI spec. Return: docs URL, spec URL (if any), auth model, base URL, top 5-10 resources/endpoints listed in the docs. If the target has no public API, say so explicitly."

### 4. MCP Scan

**What it scans:** Model Context Protocol servers built for the target.

**Targets:**
- GitHub search for `<target> MCP server`
- Anthropic MCP catalog
- modelcontextprotocol.io registry

**Output:** Existing MCP servers: repo URL, language, completeness, last-commit recency, install YOUR_KEY_HERE

**Subagent type:** `researcher`

**Prompt sketch:**
> "Search GitHub and the Anthropic MCP catalog for an MCP server that wraps [target system]. Return: repo URL, language, stars, last-commit date, install command, list of tools the MCP exposes. Mark 'none found' if nothing exists."

### 5. SDK Scan

**What it scans:** Community wrappers in package registries.

**Targets:**
- npm search (`site:npmjs.com <target>`)
- PyPI search (`site:pypi.org <target>`)

**Output:** Top 2-3 SDKs per language: package name, repo URL, stars, last-release date, integration mode (native, subprocess, html-scrape).

**Subagent type:** `researcher`

**Prompt sketch:**
> "Search npm and PyPI for libraries that wrap [target system]. Return the top 2 per language with: package name, repo URL, weekly downloads, last-release date. Note which are official vs community."

### 6. Codebase Intelligence

**What it scans:** Internal structure of the top SDK or MCP found above.

**Targets:**
- DeepWiki query on the top-ranked SDK from source 5 or MCP from source 4
- If DeepWiki is unavailable, repo README and main source files

**Output:** Auth YOUR_KEY_HERE, data model entities, rate limits, known constraints.

**Subagent type:** `researcher`

**Prompt sketch:**
> "Run DeepWiki on [top SDK repo URL] (or read the README and main source if DeepWiki is unavailable). Return: auth YOUR_KEY_HERE (token type, header, env var convention), primary data model entities, rate limits, any known integration constraints."

### 7. Reachability Check

**What it scans:** Recent GitHub issues on the top SDK for reachability problems.

**Targets:**
- GitHub issues on the SDK from source 5 with terms: "403", "blocked", "deprecated", "rate limit", "not working"
- Filter to issues from the last 12 months

**Output:** Any reachability flags. Examples: "API has been blocking unofficial clients since 2025-09" or "Rate limit dropped from 1000 to 100 last quarter, multiple complaints."

**Subagent type:** `researcher`

**Prompt sketch:**
> "Scan GitHub issues on [top SDK repo] from the last 12 months for: '403', 'blocked', 'deprecated', 'rate limit', 'not working'. Return any reachability or stability flags, with quoted excerpts and issue URLs. Mark 'no flags' if none."

### 8. Wish Mapping (sequential, inline)

**What it does:** Once sources 3, 5, 6 have returned, identifies the 1-3 specific operations or endpoints that fulfill the user's stated outcome.

Not all endpoints. Just the ones that map to this wish.

**Input:** Phase 01's outcome + the endpoint/function lists from API resolution (3) and SDK scan (5).

**Output:** A list of 1-3 named operations with rationale. Example:

> Wish: "understand segment behavior"
> Mapped operations:
> - `GET /api/lists/{listId}/users` for membership state
> - `GET /api/events` filtered by event type for behavior signals
> Rationale: These two together cover both "who is in the segment" and "what they did", which is what the user means by behavior.

**Run as:** Inline reasoning, not a subagent. You have the data from 3, 5, 6.

### 9. Verdict Synthesis (sequential, inline)

**What it does:** Combines all of the above into the feasibility verdict.

**Decision logic:**

```
IF source 1 (Inventory) confirms all required tools are wired
   AND source 3 (API) confirms public API exists OR source 4 (MCP) confirms MCP exists
   AND source 7 (Reachability) has no flags
   AND source 8 (Mapping) returned at least one operation
THEN verdict = "buildable-now"

ELSE IF source 8 (Mapping) returned operations
     AND source 7 (Reachability) has no critical flags
     AND any missing piece is a one-step setup (API key, MCP install, file authoring)
THEN verdict = "buildable-with-setup"
     setup-required: [list every missing piece]

ELSE
THEN verdict = "infeasible"
     reason: [list the missing primitive or blocker]
```

**Output:** One of three string values: `buildable-now`, `buildable-with-setup`, `infeasible`. Plus a structured reason if `buildable-with-setup` or `infeasible`.

**Run as:** Inline reasoning, not a subagent.

## Source Source-of-Truth Mapping

Which primitive each source feeds:

| Source | Feeds primitive |
|--------|-----------------|
| Inventory (1) | Tools (already-wired), Boundaries |
| Catalog (2) | Tools (existing-skill reuse), Boundaries |
| API resolution (3) | Tools, Input |
| MCP scan (4) | Tools |
| SDK scan (5) | Tools, Process |
| Codebase intel (6) | Knowledge, Failure modes |
| Reachability (7) | Failure modes, Verdict |
| Wish mapping (8) | Process, Input |
| Verdict (9) | Frontmatter `verdict:` field |

## When a Source Returns Nothing

A negative result is information. Record it explicitly in the brief.

- Inventory empty: brief lists "no existing wiring" in Tools, flags setup-required for everything
- Catalog empty: nothing to reuse; build from scratch
- API resolution empty: target has no public API; check if MCP or scraping is viable
- MCP scan empty: no community MCP exists; rely on direct API or SDK
- SDK scan empty: no community wrapper; raw HTTP from the skill itself
- Codebase intel empty: no SDK to introspect; rely on official docs
- Reachability empty: no flags found; API is presumed reachable

## When Multiple Sources Conflict

Trust the most recent. Trust the most authoritative (official docs > community SDK > stale GitHub issue). Note the conflict in the brief's `## Open questions` section if the resolution affects the design.

## When the Target is Ambiguous

If the user's wish names a system that resolves to multiple targets (e.g., "the database" without specifying which one, or "the CRM" when multiple are in use), pause discovery. Loop back to Phase 01 with one clarifying question. Do not run discovery on guesses.
