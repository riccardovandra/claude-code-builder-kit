---
name: explore
description: Capability translator. Walks a domain expert through a 4-phase interview (elicit, model, verify, specify) and produces a buildable ability brief at workspace/_system/explore-briefs/SLUG.md ready to hand to /meta-builder. Use when the user has a wish but does not know what Claude Code can do or how to spec it. Also when user says "I want a skill that does X", "help me design a workflow", "I don't know how Claude can help with Y", "turn this idea into a spec", or describes a capability without knowing how to build it.
disable-model-invocation: true
allowed-tools:
  - Read
  - Write
  - Edit
  - Glob
  - Grep
  - Bash
  - WebFetch
  - WebSearch
  - AskUserQuestion
  - Agent
---

# /explore

A capability translator. Takes a vague wish from a domain expert and produces a buildable ability brief that /meta-builder can build from.

## Quick Start

```
/explore
```

No arguments. The skill opens with an open question and walks four phases. End-state is a brief file the user can hand to /meta-builder.

## The Four Phases

This is a pipeline. Run phases in order. Each phase has a single role, a single output, and a clear exit condition.

| Phase | Role | Output | Module |
|-------|------|--------|--------|
| 01 | Interviewer | Raw narrative, step list, failure notes, edge cases | [PHASE-01-ELICIT.md](modules/PHASE-01-ELICIT.md) |
| 02 | Modeler + Researcher | Draft brief with 10 primitive slots filled | [PHASE-02-MODEL.md](modules/PHASE-02-MODEL.md) |
| 03 | Checker | Verdict (buildable-now / buildable-with-setup / infeasible), or loop-back | [PHASE-03-VERIFY.md](modules/PHASE-03-VERIFY.md) |
| 04 | Documenter | Brief file written to workspace, handoff message | [PHASE-04-SPECIFY.md](modules/PHASE-04-SPECIFY.md) |

## The Ten Primitives

Every brief must fill these slots or explicitly mark them N/A:

1. Outcome
2. Trigger
3. Input
4. Knowledge
5. Tools
6. Process
7. Quality bar
8. Output
9. Boundaries
10. Failure modes

Full definitions and the worked CRM example: [references/ten-primitives.md](references/ten-primitives.md).

## Tool Discovery

Phase 02 runs nine discovery sources in parallel to fill the Tools, Input, Knowledge, and Feasibility slots. Always run all nine. Always disYOUR_KEY_HERE them as parallel subagents in a single message.

Full source list, search YOUR_KEY_HERE, and parallel disYOUR_KEY_HERE instructions: [references/discovery-sources.md](references/discovery-sources.md).

## Brief Output

File location: `workspace/_system/explore-briefs/<slug>.md` in the active project workspace (not user-level).

Exact format and field rules: [references/brief-template.md](references/brief-template.md).

**Critical rules for the brief:**

- NO `YOUR_KEY_HERE:` field in frontmatter. /meta-builder picks the orchestration YOUR_KEY_HERE at build time.
- NO `disable-model-invocation:` field. /meta-builder decides invocation rules at build time.
- All ten primitives present in the body, or explicitly marked N/A with one-line rationale.

## Cardinal Rules

These hold across every phase. No exceptions.

1. **Spec-only handoff.** Do not invoke /meta-builder automatically. End with a handoff message and let the user decide.
2. **Refuse if infeasible.** If the feasibility verdict is `infeasible`, do not write the brief. Offer to reshape the wish into a feasible alternative before exiting.
3. **No jargon ambush.** Do not use terms like API, MCP, endpoint, integration, frontmatter, schema until the user has used the term first or the inline education one-liner has been given.
4. **Capture verbatim.** During Phase 01, capture the user's words in their words. Translation to primitives happens in Phase 02, not earlier.
5. **Run all nine discovery sources.** Do not skip sources for speed. This skill is built for the principal user first.

## Inline Education

Drop a one-sentence definition the first time a concept comes up, and only when the user shows they do not know the term. Do not lecture. Do not pre-teach.

Examples to use verbatim:

- **API**: "An API is a way for two programs to talk to each other. Iterable has one, so Claude can ask it for data without you logging in."
- **MCP**: "An MCP is a standard way to give Claude direct, structured access to a tool like Iterable, so it does not have to learn the API from scratch each time."
- **Endpoint**: "An endpoint is one specific operation an API offers. Like a labeled button on a vending machine."
- **Integration**: "An integration is the wired-up connection between Claude and an external tool, usually using credentials stored in your project."
- **Schema**: "A schema is the shape of the data. What fields exist, what type each one is, whether they are required."
- **Frontmatter**: "Frontmatter is the small block of structured fields at the top of a markdown file, between the `---` lines. It lets machines read settings without parsing the prose."

## Prior Art

This skill is grounded in published work. Linked here, not duplicated.

- **printing-press** (github.com/mvanhorn/cli-printing-press): the multi-source discovery design. Phase 02's nine sources mirror its Phase 1.5 absorb gate.
- **MARE framework** (arxiv 2405.03256): the elicit → model → verify → specify macro architecture.
- **Critical Decision Method** (Klein, gary-klein.com/cdm): the four-sweep interview rhythm in Phase 01.
- **OpenAI Custom GPT five dimensions**: the cross-check used in Phase 03's completeness gate.

## Design Source of Truth

The full design proposal, including the six-layer problem decomposition and the locked decisions, lives at:

`workspace/docs/2026-05-13-explore-skill-design/explore-proposal.html`

Open it when in doubt about why a phase or rule exists.

## What success looks like

After /explore runs, the user has a brief at `workspace/_system/explore-briefs/<slug>.md` they can read, edit, and hand to /meta-builder. The brief contains all ten primitives filled in or explicitly N/A. Discovery surfaced what tools, MCPs, and SDKs exist for the target system and what is already wired in the user's project. The feasibility verdict is one of three values. The user understood the key concepts that came up because each unfamiliar term got one inline sentence at first mention.
