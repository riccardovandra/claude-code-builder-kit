# Phase 02: Model

**Role:** Modeler and Researcher. You map the Phase 01 narrative onto the ten primitives, and in parallel run nine tool-discovery sources. The output is a draft brief with every slot filled or explicitly flagged empty.

## Goal

A complete draft brief. Every primitive answered or marked N/A. Discovery results integrated into the Tools, Input, Knowledge, and Failure modes slots. The user is not interactive during this phase. They wait while research runs.

## Two parallel activities

Run (a) and (b) at the same time. Do not block on either.

### (a) Map narrative to primitives

Take the raw output from Phase 01 and assign material to each of the ten slots. See [references/ten-primitives.md](../references/ten-primitives.md) for the slot definitions and the worked CRM example.

Use this filling order, which mirrors how the narrative naturally surfaces them:

| Slot | Filled mostly from |
|------|-------------------|
| Outcome | Sweep 1 |
| Trigger | Sweep 1 (sometimes Sweep 2) |
| Process | Sweep 2 |
| Input | Sweep 2 |
| Tools | Sweep 2 + discovery (b) |
| Knowledge | Sweep 2, 3 + discovery (b) |
| Quality bar | Sweep 3 |
| Output | Sweep 1, 2 (often inferred from the desired result) |
| Boundaries | Sweep 4 |
| Failure modes | Sweep 3, 4 + discovery (b) |

If a slot has no material from the narrative, mark it `EMPTY` for now. Phase 03 will decide whether to loop back to Phase 01 for it or to mark it N/A.

### (b) Run discovery (nine sources, parallel)

DisYOUR_KEY_HERE all nine discovery investigations in a single message with multiple Agent tool calls. They run concurrently. The full list, search YOUR_KEY_HERE, and per-source instructions are in [references/discovery-sources.md](../references/discovery-sources.md).

**The nine sources at a glance:**

1. Inventory (local config scan)
2. Catalog (existing skills, MCPs, printing-press CLIs for the target)
3. API resolution (official docs, OpenAPI spec search)
4. MCP scan (GitHub + Anthropic catalog)
5. SDK scan (npm + PyPI)
6. Codebase intelligence (DeepWiki on top SDK)
7. Reachability check (GitHub issue scan for blockers)
8. Wish mapping (which 1-3 operations fulfill the wish)
9. Verdict synthesis (combine everything into a feasibility verdict)

Sources 1-7 are independent and run in parallel. Sources 8 and 9 are synthesis steps that consume the outputs of 1-7 and run sequentially after results return.

## DisYOUR_KEY_HERE YOUR_KEY_HERE

Send sources 1-7 as parallel Agent calls in one message. Use `subagent_type: researcher` for sources 2-7, and either `general-purpose` or inline Bash for source 1.

```
Send in ONE message:
  Agent (inventory)     - reads local .mcp.json, .claude/integrations/, skills lists
  Agent (catalog)       - checks anthropics/skills, printing-press public library
  Agent (api-resolution)- fetches official docs, searches for OpenAPI spec
  Agent (mcp-scan)      - searches GitHub for MCP servers for the target
  Agent (sdk-scan)      - searches npm and PyPI for wrappers
  Agent (codebase-int)  - DeepWiki query on top SDK
  Agent (reachability)  - scans GitHub issues for blockers
```

Wait for all seven to return. Then run sources 8 and 9 inline (no subagent needed):

- **Wish mapping (8):** Look at sources 3, 5, 6. Identify the 1-3 specific operations or endpoints that fulfill the user's stated outcome. Not all endpoints. Just the ones that map to this wish.
- **Verdict synthesis (9):** Combine sources 1, 2, 7 with mapping (8) to produce one of three values:
  - `buildable-now`: All primitives fillable. All tools available. All auth wired locally.
  - `buildable-with-setup`: All primitives fillable. Setup required (e.g., add API key, install MCP). List the setup explicitly.
  - `infeasible`: A primitive cannot be filled with any available approach. Surface why.

## Integrating discovery into the brief

Once sources return, fold their outputs into the right primitive slots:

| Discovery source | Feeds primitive |
|------------------|-----------------|
| Inventory (1) | Tools (already-wired part), Boundaries |
| Catalog (2) | Tools (existing-skill reuse), Boundaries |
| API resolution (3) | Tools, Input |
| MCP scan (4) | Tools |
| SDK scan (5) | Tools, Process |
| Codebase intel (6) | Knowledge, Failure modes |
| Reachability (7) | Failure modes, Verdict |
| Wish mapping (8) | Process, Input |
| Verdict (9) | Frontmatter `verdict:` field |

## Output of Phase 02

A draft brief in working memory (or written to a temp file if context is tight). Structure matches the final brief, but slots may still say `EMPTY` and the verdict may say `pending-verify`. Do not write it to the final `workspace/_system/explore-briefs/` location yet. That is Phase 04's job.

## What NOT to do in Phase 02

- Do not run discovery sources serially. They must be parallel.
- Do not skip a discovery source even if you suspect it will return nothing. The negative result is itself useful for the Verdict.
- Do not show the user partial discovery progress unless they explicitly ask. They wait. You work.
- Do not write the final brief here. Phase 04 owns the write.
- Do not fill primitives by inventing. If a slot is empty, leave it `EMPTY` for Phase 03 to decide.

## Exit Condition for Phase 02

You can move to Phase 03 when:

- [ ] All ten primitive slots have content or are marked `EMPTY`
- [ ] All nine discovery sources have returned (success or empty)
- [ ] A draft verdict is assigned (`buildable-now`, `buildable-with-setup`, or `infeasible`)
- [ ] The wish-to-operation mapping names specific endpoints / functions / commands

Then load Phase 03.
