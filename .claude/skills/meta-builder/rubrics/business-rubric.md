# Business Evaluation Rubric

Used by grader and comparator agents when evaluating skills with `domain: "business"` in evals.json.

## Content Dimension

### Value Articulation

| Score | Description                                                                                                                                   |
| ----- | --------------------------------------------------------------------------------------------------------------------------------------------- |
| 1     | Lists features or deliverables without connecting them to client outcomes. Reads like a service catalog.                                      |
| 3     | Connects deliverables to general benefits ("save time", "increase efficiency") but lacks specificity to this client's situation.              |
| 5     | Every deliverable maps to a named client outcome with clear cause-and-effect. The client can see exactly how each piece solves their problem. |

### Specificity

| Score | Description                                                                                                                                 |
| ----- | ------------------------------------------------------------------------------------------------------------------------------------------- |
| 1     | Vague language throughout: "we'll handle it", "ongoing support", "competitive pricing". No numbers, timelines, or named tools.              |
| 3     | Includes some concrete details (timeline ranges, tool categories) but falls back on generic language in key sections like pricing or scope. |
| 5     | Concrete numbers, named tools/systems, specific milestone dates, and clear scope boundaries. Nothing left to interpretation.                |

### Persuasiveness

| Score | Description                                                                                                                                                       |
| ----- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1     | Generic template feel. Could be sent to any prospect. Does not address likely objections or reflect knowledge of the client's context.                            |
| 3     | Shows some awareness of the client's situation and handles one or two objections, but still feels partially templated.                                            |
| 5     | Feels written for this specific client. Preemptively addresses their likely concerns, references their language or situation, and builds a clear case for action. |

## Structure Dimension

### Scannability

| Score | Description                                                                                                                     |
| ----- | ------------------------------------------------------------------------------------------------------------------------------- |
| 1     | Dense paragraphs, no headers, no visual hierarchy. Requires reading every word to find key information.                         |
| 3     | Has headers and some bullet points, but important details are still buried in paragraph blocks.                                 |
| 5     | Clear headers, bullet points, and visual hierarchy. A busy executive can scan the document in 30 seconds and find what matters. |

### Professional Tone

| Score | Description                                                                                                                                                          |
| ----- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1     | Tone mismatch: too formal for a warm relationship, too casual for a new prospect, or inconsistent throughout. Does not match the user's voice.                       |
| 3     | Appropriate formality level but reads generically. Not clearly in the user's voice or adapted to the relationship stage.                                             |
| 5     | Matches the user's communication style and is calibrated to the relationship stage. Warm but authoritative for prospects, direct and collegial for existing clients. |

### Actionable Close

| Score | Description                                                                                                                                                 |
| ----- | ----------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1     | Ends with "let me know your thoughts" or "happy to discuss" with no proposed next step or timeline.                                                         |
| 3     | Suggests a next step ("let's schedule a call") but without a specific proposed time or clear action owner.                                                  |
| 5     | Proposes a specific next action with a timeline ("I'll send the contract by Thursday" or "Are you available Tuesday at 2pm CET for a 30-min walkthrough?"). |

## Scoring Guidelines

- Score each criterion independently
- Average within each dimension for the dimension score
- Both dimensions weighted equally unless the eval specifies otherwise
- A score of 3 is "gets the job done" - reserve 5 for outputs you'd use without editing
- A score of 1 means the output actively misses the mark, not just "could be better"
