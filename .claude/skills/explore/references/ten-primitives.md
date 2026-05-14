# The Ten Primitives

The slots every ability brief must fill. A coworker performing any ability needs ten things to do the job well. These are those ten.

The full design rationale and prior-art grounding are in the design proposal at `workspace/docs/2026-05-13-explore-skill-design/explore-proposal.html`. This file is the operational reference: definitions plus a worked CRM example for each.

## Worked Example Context

Throughout this file, the worked example is the CRM marketer's wish:

> "I want to understand how my Iterable segments are behaving each week, with the anomalies surfaced so I can decide what to do."

This is one of four wishes from the original engagement. The other three (CRM design ideation from Figma, channel-to-behavior attribution, faster reporting) each trip on different layers of the problem (see the design proposal section 01).

## Primitive 01: Outcome

**Definition:** What changes in the world after this ability runs? Not the steps. Not the tool. The result.

**Bad answer:** "Help with reporting." (Abstract. No tool maps to this.)
**Good answer:** "A weekly markdown brief listing the top three Iterable segment behavior anomalies, each with a metric, a baseline, and a suggested action, so the CRM marketer can decide which segments to investigate."

**How to elicit:** Sweep 1. "Tell me what you are trying to accomplish. Not how. The result you want, and why it matters."

## Primitive 02: Trigger

**Definition:** When and how does this ability fire?

**Options:**
- Slash command (user invokes deliberately)
- Schedule (cron, e.g., every Monday morning)
- Hook (event-driven, e.g., when a file lands in a folder)
- Manual (no specific cue, run when needed)

**Worked example:** Slash command, run Monday morning after CRM ops sync. Could move to schedule later.

**How to elicit:** Sweep 1, then refined in Sweep 2. Listen for "every Monday" or "when X happens" or "whenever I need to."

## Primitive 03: Input

**Definition:** The materials this ability consumes. Files, URLs, API responses, user text, configuration. Be specific about shapes.

**Worked example:**
- Iterable segment list via `GET /api/lists`
- Last 30 days of campaign events via `GET /api/events`
- Prior 30-day baseline (same endpoint, different date range)
- Team's segment definitions from `workspace/crm/segments.md`

**How to elicit:** Sweep 2 (Walkthrough). Watch for the data sources they reach for. Discovery sources 3 and 8 refine the specific endpoint shapes.

## Primitive 04: Knowledge

**Definition:** What must the executor know that is not in the input?

This is the most often missed primitive. People forget to encode the implicit knowledge a human brings to the task.

Examples of knowledge:
- Domain models (e.g., Iterable's campaign-list-segment-event hierarchy)
- Vocabulary (e.g., what "active segment" means for this team)
- Business rules (e.g., what counts as an anomaly: >2 sigma from baseline)
- Prior decisions (e.g., segments are excluded from anomaly detection if smaller than 100 users)

**Worked example:**
- Iterable's data model
- Team's segment definitions and exclusions
- Anomaly threshold definition (2 sigma)
- API auth YOUR_KEY_HERE (Api-Key header, env var convention)
- Rate limit behavior (pause and resume with backoff)

**How to elicit:** Sweep 2 catches some. Sweep 3 surfaces more ("How do you know it worked?" reveals quality knowledge). Discovery source 6 (DeepWiki) fills in technical knowledge.

## Primitive 05: Tools

**Definition:** What does this ability need access to? APIs, MCPs, file system, AI models, other skills.

For each tool, note:
- The tool's identity (name, URL, version constraints if any)
- Whether it is already wired in the user's setup (from Inventory source 1)
- The auth model

**Worked example:**
- Iterable API: direct REST, bearer-auth (Api-Key header), key in ITERABLE_API_KEY env var. NOT currently wired.
- OpenRouter API: existing wired API; model google/gemini-2.5-flash for clustering.
- Local file system: write to workspace/crm/segment-reports/

**How to elicit:** Sweep 2 names some. Discovery sources 1, 3, 4, 5 fill the rest. Source 8 (Wish mapping) pins down which specific operations matter.

## Primitive 06: Process

**Definition:** The sequence or judgment logic. Concrete steps. Decision points called out.

**Worked example:**
1. Read segment definitions from workspace/crm/segments.md
2. Fetch active segment list from Iterable
3. For each segment, fetch the last 30 days of events and the prior 30 days as baseline
4. Compute event-rate deltas per segment per metric
5. Filter to anomalies (>2 sigma)
6. Rank by magnitude, take top 3
7. Draft narrative + action via Gemini 2.5 Flash
8. Write the brief

**How to elicit:** Sweep 2. The walkthrough surfaces the steps. Discovery source 8 pins down which API operations live at each step.

## Primitive 07: Quality bar

**Definition:** What does "done well" look like, and how is it verified?

This is the primitive that prevents shipping garbage. Without a quality bar, the ability runs but the output cannot be trusted.

**Worked example:**
- Every anomaly entry has a metric value AND a baseline value AND a delta
- Every anomaly entry has exactly one suggested action
- No prose-only entries
- Output is reproducible: rerunning on the same week produces the same anomalies

**How to elicit:** Sweep 3 (Failures). Probe with: "What do you double-check before you ship it? If a junior teammate did this, what would you not trust?"

## Primitive 08: Output

**Definition:** File shape, location, who consumes it, when.

**Options for shape:**
- Markdown file
- JSON file (for downstream machine consumption)
- Side effect (sends an email, makes an API call)
- Database row, screen render, etc.

**Worked example:** A markdown file at `workspace/crm/segment-reports/YYYY-MM-DD.md`, structured as a header plus three numbered anomaly sections. Read by the CRM marketer Monday morning. Archived in git.

**How to elicit:** Sweep 1 (Outcome often implies it) and Sweep 2 (walkthrough sometimes describes where the result currently lives).

## Primitive 09: Boundaries

**Definition:** What does this ability NOT do? Handoffs to humans. Handoffs to other skills. Scope limits.

This is the second-most-missed primitive. Without explicit boundaries, the skill creeps into territory it should not own.

**Worked example:**
- Does NOT send messages
- Does NOT modify Iterable state (no creates, no updates, no deletes)
- Does NOT auto-act on anomalies
- Does NOT generate strategic recommendations beyond one suggested action per anomaly
- Hands off to the human for execution decisions

**How to elicit:** Sweep 4 (Edge cases). Probe with: "What if you wanted this to also send a Slack message? Should it?" The user's gut reaction reveals the boundary.

## Primitive 10: Failure modes

**Definition:** What can go wrong, and what is the response in each case?

Every failure mode has TWO parts: the failure, and the defined response. Failure without response is a bug-in-waiting.

**Worked example:**
- Iterable API timeout: stop, surface the timeout, do not retry silently
- Missing baseline data for a segment: skip that segment, note it in the brief's open-issues section
- Rate limit hit: pause and resume with exponential backoff (max 3 retries, then stop)
- Empty segment definitions file: stop, ask the user to author it before continuing
- OpenRouter API failure on narrative drafting: fall back to a deterministic template narrative and flag the entry as ungenerated-narrative

**How to elicit:** Sweep 3 (Failures) and Sweep 4 (Edge cases). Probe with: "What if the API is down? What if there is no data this week?" Discovery sources 6 and 7 add technical failure modes (rate limits, deprecations).

## The Three Slot States

In the final brief, each of the ten primitives is in one of three states:

1. **Content.** A real answer, in prose or bullet list form. The default.
2. **N/A: <rationale>.** Genuinely does not apply. Example: an internal helper skill might have `Trigger: N/A: invoked only by other skills, not by user or schedule.`
3. **OPEN-FOR-META-BUILDER: <description>.** Cannot be pinned down without going past the user's YOUR_KEY_HERE or knowledge. /meta-builder resolves at build time. Example: `Output: OPEN-FOR-META-BUILDER: filename YOUR_KEY_HERE (YYYY-MM-DD vs week-of-YYYY-MM-DD) was not decided by the user; suggest the date YOUR_KEY_HERE matches the cadence.`

Never leave a primitive as `EMPTY`. If it cannot be content, it must be N/A or OPEN.

## Cross-References

- The interview sweeps that elicit each primitive: see [PHASE-01-ELICIT.md](../modules/PHASE-01-ELICIT.md)
- The discovery sources that feed each primitive: see [discovery-sources.md](discovery-sources.md)
- The brief format that writes each primitive: see [brief-template.md](brief-template.md)
- The verdict logic that consumes the filled brief: see [PHASE-03-VERIFY.md](../modules/PHASE-03-VERIFY.md)
