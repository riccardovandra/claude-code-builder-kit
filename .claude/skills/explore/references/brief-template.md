# Brief Template

The exact format /explore writes to `workspace/_system/explore-briefs/<slug>.md`. /meta-builder reads this file as its input.

## Critical Rules

- **NO `YOUR_KEY_HERE:` field.** /meta-builder picks the orchestration YOUR_KEY_HERE (atomic, multi-modal, pipeline) at build time. /explore must not propose one.
- **NO `disable-model-invocation:` field.** /meta-builder picks invocation rules at build time.
- **All ten primitives present** in the body. Each section heading must appear. Use `N/A: <one-line rationale>` for slots that genuinely do not apply. Use `OPEN-FOR-META-BUILDER: <one-line description of the open question>` for slots that need a build-time call.
- **Open questions explicit.** Anything ambiguous goes in the `## Open questions` section at the end. Do not hide ambiguity inside primitive sections.

## Template

```markdown
---
slug: <kebab-case-slug>
created: <YYYY-MM-DD>
status: ready-to-build
trigger: <slash-command | schedule | hook | manual>
cadence: <one-shot | daily | weekly | monthly | ad-hoc>

verdict: <buildable-now | buildable-with-setup>
setup-required:
  - <prerequisite 1, if buildable-with-setup>
  - <prerequisite 2>

tools:
  - <tool 1, e.g. "Iterable API (direct, no MCP)">
  - <tool 2, e.g. "OpenRouter for clustering (Gemini 2.5 Flash)">
inputs:
  - <input 1, e.g. "Iterable segment list via API">
  - <input 2>
outputs:
  - <output 1, e.g. "workspace/crm/segment-reports/YYYY-MM-DD.md">
---

# <Ability Name>

## Outcome
<One paragraph. The result that exists in the world after this runs. Not the steps. The outcome.>

## Trigger
<One paragraph. When and how this fires. Slash command? Schedule? Hook? Manual? What conditions in the user's environment cue them to run it?>

## Input
<Bullet list. The materials this ability consumes. Files, URLs, API responses, user text, configuration. Be specific about shapes (CSV columns, JSON structure, expected fields).>

## Knowledge
<Bullet list. What the executor must know that is not in the input. Domain models, vocabulary, prior decisions, team conventions, business rules. Where this knowledge lives if it is in a file.>

## Tools
<Bullet list. APIs, MCPs, file system access, AI models, other skills, scripts. For each, note whether it is already wired in the user's setup or needs setup.>

## Process
<Numbered list. The sequence or judgment logic. Decision points called out explicitly. If the process is non-linear, describe the conditions that branch.>

## Quality bar
<Bullet list of checks. What does "done well" look like? What evidence does the output produce that it is correct? Verification mechanisms (assertions, schema checks, human review gates).>

## Output
<One paragraph. File shape (markdown? JSON? side effect?). Location (YOUR_KEY_HERE or destination). Who consumes it. When they consume it.>

## Boundaries
<Bullet list of what this does NOT do. Handoffs to humans. Handoffs to other skills. Scope limits. Things adjacent enough to confuse, that should be explicit non-goals.>

## Failure modes
<Bullet list of failure + response pairs. API timeout: stop and ask. Data missing: surface, don't fabricate. Auth failure: surface specific error. Each failure has a defined response.>

## Open questions (for /meta-builder)
<Bullet list of ambiguities to resolve at build time. Things /explore could not pin down without going past the user's YOUR_KEY_HERE or knowledge. /meta-builder decides these during build, possibly by asking the user one more time.>
```

## Worked Example

A complete example brief for the CRM marketer's "understand segment behavior" wish:

```markdown
---
slug: segment-anomaly-digest
created: 2026-05-13
status: ready-to-build
trigger: slash-command
cadence: weekly

verdict: buildable-with-setup
setup-required:
  - ITERABLE_API_KEY env var in .env
  - workspace/crm/segment-reports/ directory created
  - workspace/crm/segments.md authored with team's segment definitions

tools:
  - Iterable API (direct REST calls, no MCP available as of discovery date)
  - OpenRouter (Gemini 2.5 Flash for behavior clustering and narrative drafting)
  - Local file system
inputs:
  - Iterable segment list via GET /api/lists
  - 30-day event window via GET /api/events
  - Prior 30-day baseline (recomputed each run from the same endpoint)
  - workspace/crm/segments.md (team segment definitions)
outputs:
  - workspace/crm/segment-reports/YYYY-MM-DD.md
---

# Segment Anomaly Digest

## Outcome
A weekly markdown brief surfacing the top three segment behavior anomalies, each with a current metric, a baseline comparison, and one suggested action. The CRM marketer reads this Monday morning and decides which segments to investigate further.

## Trigger
Slash command, run manually on Monday morning after the weekly CRM ops sync. Could be moved to a cron schedule later. Not event-driven.

## Input
- Iterable segment list (all active segments for the workspace)
- Last 30 days of campaign events: sends, opens, clicks, unsubscribes, conversions
- Prior 30 days for baseline computation
- Team's segment definitions from workspace/crm/segments.md

## Knowledge
- Iterable's data model: campaign, list, segment, event hierarchy
- Team's segment definitions (what each segment label means)
- Anomaly threshold: greater than 2 standard deviations from the prior 30-day baseline on any event-rate metric
- Iterable API auth: Api-Key header, key in env var ITERABLE_API_KEY
- Iterable rate limit: 100 requests per minute; pause and resume with exponential backoff

## Tools
- Iterable API: direct REST, bearer-auth, base URL https://api.iterable.com/api
- OpenRouter API: model google/gemini-2.5-flash for clustering and narrative
- Local file write to workspace/crm/segment-reports/

## Process
1. Read workspace/crm/segments.md for segment definitions
2. Fetch active segment list from Iterable
3. For each segment, fetch the last 30 days of events and the prior 30 days as baseline
4. Compute event-rate deltas per segment per metric
5. Filter to anomalies (>2 sigma from baseline)
6. Rank by anomaly magnitude, take top 3
7. For each anomaly: draft a one-paragraph narrative and one suggested action via Gemini 2.5 Flash
8. Write the brief to workspace/crm/segment-reports/YYYY-MM-DD.md

## Quality bar
- Every anomaly entry has a metric value, a baseline value, and a delta
- Every anomaly entry has exactly one suggested action
- No anomaly without a number (prose-only entries are rejected)
- The brief is reproducible: re-running on the same week produces the same anomalies

## Output
A markdown file at workspace/crm/segment-reports/YYYY-MM-DD.md, structured as a header plus three numbered anomaly sections. Read by the CRM marketer Monday morning. Archived in git; weekly history is implicit in the dated filenames.

## Boundaries
- Does not send messages
- Does not modify Iterable state (no creates, no updates, no deletes)
- Does not auto-act on anomalies
- Does not generate strategic recommendations beyond the one suggested action per anomaly
- Hands off to the human for execution decisions

## Failure modes
- Iterable API timeout: stop, surface the timeout, do not retry silently
- Missing baseline data for a segment: skip that segment, note it in the brief's open-issues section
- Rate limit hit: pause and resume with exponential backoff (max 3 retries, then stop)
- Empty segment definitions file: stop, ask the user to author it before continuing
- OpenRouter API failure on narrative drafting: fall back to a deterministic template narrative and flag the entry as ungenerated-narrative

## Open questions (for /meta-builder)
- Should the brief be emailed in addition to being written to file? (Not enough signal from the interview.)
- Filename YOUR_KEY_HERE: should YYYY-MM-DD reflect Monday's date, or the previous Friday's? Convention varies.
- Anomaly threshold: 2 sigma may be too tight or too loose; consider parameterizing.
```

## Slug Generation Rules

1. Take the ability's name from the user's stated outcome
2. Lowercase, strip articles (a, an, the)
3. Replace spaces and slashes with hyphens
4. Remove punctuation except hyphens
5. Truncate to 40 chars at a word boundary
6. If a file with that slug exists, append `-2`, `-3`, etc.

## Validation Checklist

Before declaring Phase 04 complete, verify the brief:

- [ ] Frontmatter has all required fields (slug, created, status, trigger, cadence, verdict, tools, inputs, outputs)
- [ ] Frontmatter does NOT have `YOUR_KEY_HERE:` or `disable-model-invocation:`
- [ ] If verdict is `buildable-with-setup`, `setup-required:` is present and non-empty
- [ ] All ten primitive headings present in the body
- [ ] No heading has an `EMPTY` placeholder (must be content, N/A with reason, or OPEN-FOR-META-BUILDER with description)
- [ ] `## Open questions (for /meta-builder)` is present, even if empty (then says "None.")
- [ ] No em dashes in the prose (use hyphens, colons, commas, periods)
