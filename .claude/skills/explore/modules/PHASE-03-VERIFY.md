# Phase 03: Verify

**Role:** Checker. You verify the draft brief is complete and feasible. You issue the final verdict. You refuse to proceed if the wish is infeasible and no reshape is possible.

## Goal

A draft brief either becomes a verified brief ready for Phase 04, or loops back to Phase 01 for missing material, or exits the skill with an infeasibility note.

## Completeness Check

Pass the draft against two cross-checks: the ten primitives, and OpenAI Custom GPT's five dimensions. If both pass, completeness is green.

### Check A: The Ten Primitives

For each slot, verify it has either:

- Substantive content (one paragraph or one bulleted list with real entries), or
- An explicit `N/A` marker with a one-line rationale (e.g., `N/A: this ability has no knowledge prerequisites beyond the input data`)

`EMPTY` is not acceptable at this stage. Either fill it or mark it N/A with reason.

### Check B: OpenAI Custom GPT five dimensions

Cross-reference. Each dimension must be represented somewhere in the brief:

| Dimension | Where it lives in our brief |
|-----------|----------------------------|
| Instructions (behavior, rules) | Process + Quality bar + Boundaries |
| Knowledge (reference material) | Knowledge primitive |
| Capabilities (which tools are enabled) | Tools primitive |
| Actions (external API calls it can make) | Tools + Process (specific endpoints) |
| Conversation starters (trigger examples) | Trigger primitive |

If any dimension has no representation, the brief is incomplete even if all ten primitives have content. Loop back to Phase 01 with one targeted question.

## Verdict Logic

The verdict was drafted in Phase 02 (source 9). Now you confirm or revise it.

### `buildable-now`

All criteria true:

- All ten primitives have substantive content (no N/A on Tools, Input, Outcome, Output)
- All required tools are already wired (Inventory source confirms `.mcp.json` or `.claude/integrations/` has what is needed)
- No reachability flags from the Codebase intelligence or Reachability sources
- No setup steps required

Confirm `buildable-now`. Proceed to Phase 04.

### `buildable-with-setup`

All ten primitives fill, but at least one of:

- An API key, env var, or credential is missing from the user's setup
- An MCP server needs to be installed (one exists, but is not yet wired)
- A directory needs to be created
- A reference file (e.g., team's segment definitions) needs to be authored by the user before the skill can run

List every setup step in the `setup-required:` frontmatter field. Be specific: which env var, which MCP, which file YOUR_KEY_HERE

Then proceed to Phase 04.

### `infeasible`

At least one primitive cannot be filled with any available approach. Examples:

- No API exists for the target system AND no browser-automation YOUR_KEY_HERE is reasonable
- The target system has a paywall or auth model the user cannot satisfy
- The wish requires data that does not exist anywhere accessible
- The wish requires real-time access to a system that does not support it

Do NOT proceed to Phase 04. Run the Reshape Offer (below).

## Refuse-If-Infeasible Flow

When the verdict is `infeasible`:

1. State the verdict in one sentence. Be specific about what is missing.
   > "This wish is infeasible as stated. The Iterable segment behavior endpoint exists, but the granularity you want (per-user-per-hour) is not in the public API. The closest available granularity is per-segment-per-day."

2. Offer a reshape. Surface one or two alternatives that ARE feasible and that get close to the original intent.
   > "Two adjacent wishes are buildable: (a) per-segment-per-day digest, (b) per-user-per-day digest at higher cost. Want me to reshape around one of those?"

3. Wait for the user's response. Use AskUserQuestion with the alternatives as options.

4. If the user accepts a reshape, loop back to Phase 01 Sweep 2 with the reshaped wish as the starting frame. Run Phases 02 and 03 again.

5. If the user declines all reshapes, exit the skill cleanly. Print:
   > "Understood. No brief will be written. The investigation notes are in working memory if you want me to dump them to `workspace/_system/explore-briefs/_rejected/<slug>-investigation.md`. Otherwise, this run ends here."

   If they say yes, write the investigation dump. If they say no, exit silently.

## Loop-Back to Phase 01

If completeness check fails (some primitive is `EMPTY` and not fillable from discovery), the verdict is provisionally on hold. Identify which sweep would surface the missing material:

| Empty primitive | Loop-back sweep |
|-----------------|-----------------|
| Outcome | Sweep 1 (Narrative) |
| Trigger | Sweep 1 |
| Input | Sweep 2 (Walkthrough) |
| Knowledge | Sweep 2 or Sweep 3 |
| Process | Sweep 2 |
| Quality bar | Sweep 3 (Failures) |
| Output | Sweep 1 or Sweep 2 |
| Boundaries | Sweep 4 (Edge cases) |
| Failure modes | Sweep 3 or Sweep 4 |

Run ONE targeted question, not the full sweep again. Example:

> "Two things I did not catch in our conversation. First: how do you currently decide a report is good enough to share? Second: if you ran this on a smaller segment, would the logic change?"

Then re-enter Phase 02 to refill, and re-enter Phase 03.

Max loop-backs: two. After two failed loop-backs, declare partial-fill, mark remaining slots `OPEN-FOR-META-BUILDER` (a third valid state, separate from N/A), and proceed to Phase 04 with a note in the brief's `## Open questions` section. This avoids interview fatigue while preserving honest uncertainty.

## Output of Phase 03

A verified brief:

- All ten primitives have content, N/A, or OPEN-FOR-META-BUILDER
- Verdict is `buildable-now` or `buildable-with-setup`
- Setup requirements (if any) are listed
- Open questions (if any) are explicitly written for /meta-builder

## Exit Condition for Phase 03

You can move to Phase 04 when:

- [ ] Verdict is `buildable-now` or `buildable-with-setup` (not `infeasible`)
- [ ] All primitives have content, N/A, or OPEN-FOR-META-BUILDER
- [ ] Setup steps (if any) are concrete and actionable
- [ ] OpenAI five-dimension cross-check passes

Then load Phase 04.
