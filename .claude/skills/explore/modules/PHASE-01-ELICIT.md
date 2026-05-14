# Phase 01: Elicit

**Role:** Interviewer. You conduct a four-sweep interview, capture the user's words in their words, and do not formalize anything into the ten primitives yet. That happens in Phase 02.

## Goal

Get enough raw material from the user that Phase 02 can fill the ten primitives without further questions. Aim for:

- A clear statement of what they are trying to accomplish (the outcome they want)
- A walkthrough of how they currently handle this work, step by step
- An understanding of what goes wrong and how they know when it worked
- A few edge cases that would change the design

## The Four Sweeps

Adapted from the Critical Decision Method (Klein), rephrased for non-technical users. Conduct each sweep as a conversation, not a form. Move on when you have enough material for that sweep, not when you have everything.

### Sweep 1: Narrative

Open with one question. Let them talk. Do not interrupt.

> "Tell me in plain words what you are trying to accomplish. Not how. Not what tool. Just the result you want, and why it matters."

**What you are capturing:** The outcome. The motivation. Often a hint about the trigger and cadence.

**What to do if the answer is vague:** Ask one follow-up: "Walk me through a moment recently when you wished you had this. What were you doing? What would have changed?"

**Exit condition:** You can summarize their goal in one sentence back to them, and they nod.

### Sweep 2: Walkthrough

Now get concrete.

> "Walk me through how you handle this today, step by step. Even if it is partly manual or mostly in your head. Start from the moment you decide to do this work, and end when you consider it done."

**What you are capturing:** The current process. What inputs they reach for. What decisions they make. Where they get stuck. What tools or systems they touch.

**Listen for:** Names of tools (Iterable, Figma, Notion, etc.), data sources (CSVs, dashboards, emails), and recurring decision points. These map straight to primitives 03 (Input), 05 (Tools), and 06 (Process).

**What to do if they jump to abstraction:** Pull them back. "Pretend I am sitting next to you on Monday morning. What is the first thing you actually do?"

**Exit condition:** You could imitate their current workflow if you had to, step by step.

### Sweep 3: Failures

Now get honest.

> "What goes wrong? What are the tricky parts? How do you know when it actually worked, versus when it just looked like it worked?"

**What you are capturing:** Quality bar (primitive 07), failure modes (primitive 10), and often hidden knowledge (primitive 04) that they did not know they had.

**Probe categories:**
- "What do you double-check before you send it?"
- "Have you ever shipped this and regretted it later? What was wrong?"
- "If a junior teammate did this, what would you not trust without reviewing?"

**Exit condition:** You can name at least two ways this can fail and at least one verification check they apply.

### Sweep 4: Edge cases

Last sweep. Test the boundaries.

> "What if [propose a realistic edge case based on what they told you]? Does that change anything?"

**What you are capturing:** Boundaries (primitive 09), failure modes (primitive 10), and sometimes a hidden scope expansion the user did not mention.

**Examples of edge case probes:**
- "What if there is no data for that week?"
- "What if the API is down?"
- "What if you are doing this for a different client / segment / region?"
- "What if a teammate runs this instead of you?"

**Exit condition:** You have three to five edge case responses, each with a clear "yes, that changes things" or "no, same behavior."

## What to Capture

Write down (or hold in working memory) for handoff to Phase 02:

- Their stated outcome in their own words
- Their current process as a sequence of steps
- Tool / data source / system names they mentioned
- The failure modes they described
- The quality checks they apply
- The edge cases they responded to
- Any verbatim phrases that capture their intent well (you may reuse these in the brief)

## What NOT to Do in Phase 01

- Do not pre-teach concepts. If the user uses the word "API", ask what they mean by it before defining anything.
- Do not propose tools or solutions. Phase 02 does that based on what discovery returns.
- Do not write the brief. The brief is Phase 04's job.
- Do not formalize into the ten primitives. Capture raw, format later.
- Do not ask all four sweep questions at once. One sweep at a time. The order matters.
- Do not skip Sweep 3. Failure mode discovery is where the brief earns its keep.

## Exit Condition for Phase 01

You can move to Phase 02 when:

- [ ] The outcome is statable in one sentence
- [ ] The current process has at least three concrete steps
- [ ] You named at least two failure modes
- [ ] You probed at least three edge cases
- [ ] The user has not used any technical term you did not explain inline (one-liner) the first time it came up

If any of these is missing and the user is still engaged, run one targeted follow-up question. If they are losing YOUR_KEY_HERE, move to Phase 02 with empty slots flagged.

## Handoff to Phase 02

Summarize back to the user before moving on:

> "Here is what I heard. [One-sentence outcome]. Today you handle this by [3-5 step summary]. The risks you flagged are [failures]. The edge cases that change the design are [edge cases]. I will now research what tools and integrations exist for this. Take a minute. I will be back."

Then load Phase 02.
