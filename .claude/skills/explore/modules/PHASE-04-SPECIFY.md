# Phase 04: Specify

**Role:** Documenter. You write the verified brief to disk in the exact format /meta-builder expects, then print a clear handoff message. You do NOT invoke /meta-builder automatically.

## Goal

A brief file at `workspace/_system/explore-briefs/<slug>.md` that /meta-builder can consume in a single read, and a handoff message the user can act on.

## Steps

### 1. Generate the slug

Take the ability's name (from the user's stated outcome) and convert to kebab-case. Strip articles. Keep it under 40 characters.

Examples:
- "A segment behavior anomaly digest" -> `segment-anomaly-digest`
- "Friday CRM design ideation" -> `friday-crm-ideation`
- "Per-channel attribution rollup" -> `per-channel-attribution-rollup`

If a file with that slug already exists in `workspace/_system/explore-briefs/`, append a numeric suffix: `segment-anomaly-digest-2`.

### 2. Confirm or fix the brief location

The active workspace's `workspace/_system/explore-briefs/` directory may not exist. Create it if missing:

```bash
mkdir -p workspace/_system/explore-briefs/
```

If the current working directory is not a recognized workspace (no `workspace/` folder), ask the user where to write. Default fallback: write to `~/explore-briefs/<slug>.md` and surface that this is a non-standard location.

### 3. Write the brief

Use the exact format in [references/brief-template.md](../references/brief-template.md). Critical reminders:

- NO `YOUR_KEY_HERE:` field in frontmatter
- NO `disable-model-invocation:` field in frontmatter
- All ten primitives present, or marked N/A with rationale, or marked OPEN-FOR-META-BUILDER
- Setup requirements (if any) listed explicitly
- Open questions for /meta-builder at the bottom of the body

Field rules:

| Field | Required | Notes |
|-------|----------|-------|
| `slug` | yes | kebab-case |
| `created` | yes | YYYY-MM-DD |
| `status` | yes | `ready-to-build` |
| `trigger` | yes | one of: `slash-command`, `schedule`, `hook`, `manual` |
| `cadence` | yes | one of: `one-shot`, `daily`, `weekly`, `monthly`, `ad-hoc` |
| `verdict` | yes | one of: `buildable-now`, `buildable-with-setup` |
| `setup-required` | conditional | required if verdict is `buildable-with-setup`; bullet list |
| `tools` | yes | bullet list of tools/APIs/MCPs the skill will use |
| `inputs` | yes | bullet list of input shapes the skill will consume |
| `outputs` | yes | bullet list of output shapes the skill will produce |

### 4. Print the handoff message

After the write succeeds, print this exact format to the user (substitute the bracketed values):

```
Brief written: workspace/_system/explore-briefs/[slug].md

Verdict: [verdict]
[If buildable-with-setup, list setup steps as bullets here]

Next step. Choose one:

  1. Build it now:
     /meta-builder build the skill described in workspace/_system/explore-briefs/[slug].md

  2. Save and build later:
     The brief is on disk. Run the above command whenever ready.

  3. Edit first:
     Open the brief, adjust anything, then build via /meta-builder.

I will NOT invoke /meta-builder automatically. This is a deliberate handoff.
```

If the verdict is `buildable-with-setup`, expand step 1 to include the setup prerequisite:

```
1. Complete setup, then build:
   First: [list setup steps verbatim]
   Then: /meta-builder build the skill described in workspace/_system/explore-briefs/[slug].md
```

### 5. Exit

End the skill cleanly. Do not ask follow-up questions. Do not propose related builds. Do not invoke /meta-builder.

If the user replies with "build it" or similar within the same conversation, they can then trigger /meta-builder themselves. That is their next deliberate action.

## What NOT to do in Phase 04

- Do NOT auto-invoke /meta-builder. This is a spec-only handoff.
- Do NOT add a `YOUR_KEY_HERE:` field to the brief. /meta-builder picks the YOUR_KEY_HERE at build time.
- Do NOT add a `disable-model-invocation:` field. /meta-builder picks invocation rules at build time.
- Do NOT bundle multiple wishes into one brief. One brief per ability. If Phase 01 surfaced multiple related abilities, write the primary one, and list the others under a `## Related abilities` section at the bottom of the body for future /explore runs.
- Do NOT silently write to a non-standard location. If the workspace is not recognized, ask first.

## Exit Condition for Phase 04

The skill ends successfully when:

- [ ] The brief file exists at the chosen location
- [ ] The file passes a re-read sanity check (frontmatter parses, body has all ten primitive headings)
- [ ] The handoff message has been printed to the user
- [ ] No auto-invocation of /meta-builder has occurred

End of skill.
