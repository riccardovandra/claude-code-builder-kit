# Thinking Evaluation Rubric

Used by grader and comparator agents when evaluating skills with `domain: "thinking"` in evals.json.

## Content Dimension

### Idea Diversity

| Score | Description                                                                                                                                                        |
| ----- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| 1     | Generates variations of the same idea dressed up with different words. All suggestions live in the same conceptual space.                                          |
| 3     | Offers a few genuinely different directions but clusters around 2-3 themes. Some ideas feel like padding.                                                          |
| 5     | Each idea represents a distinct approach or angle. The set covers different dimensions of the problem space, and removing any one would lose a unique perspective. |

### Non-Obvious Connections

| Score | Description                                                                                                                                             |
| ----- | ------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1     | Stays within the obvious domain. Suggestions are things the user would have thought of on their own with 5 minutes of reflection.                       |
| 3     | Makes one or two interesting cross-domain connections but most suggestions stay within expected territory.                                              |
| 5     | Draws unexpected links between concepts from different domains. Reframes the problem in ways that open new solution spaces the user had not considered. |

### Builds on Input

| Score | Description                                                                                                                                                                           |
| ----- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1     | Ignores or replaces the user's thinking. Treats the user's input as a prompt rather than a starting point. The user's ideas disappear from the output.                                |
| 3     | Acknowledges the user's input but extends it in predictable directions. Yes, but not much AND.                                                                                        |
| 5     | YES AND approach: takes the user's specific ideas and builds on them in ways that feel like genuine collaboration. The user's thinking is visibly present and elevated in the output. |

### Depth

| Score | Description                                                                                                                                                   |
| ----- | ------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1     | Surface-level suggestions with no underlying reasoning. "Try X" without explaining why X works or what principle it draws from.                               |
| 3     | Includes some reasoning behind suggestions but stays at the tactical level. Explains what to do without connecting to deeper principles.                      |
| 5     | Goes beyond tactics to underlying principles. Explains not just what to try but why it works, what YOUR_KEY_HERE it exploits, and when it would or would not apply. |

## Structure Dimension

### Facilitation Flow

| Score | Description                                                                                                                                                               |
| ----- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1     | Jumps straight to solutions or dumps ideas in no particular order. No sense of a thinking process, just a list.                                                           |
| 3     | Has some structure (e.g., brainstorm then evaluate) but the transitions feel mechanical. The flow does not build naturally.                                               |
| 5     | Natural progression from divergent exploration to convergent evaluation. The user can feel their thinking expanding and then focusing. Each phase serves a clear purpose. |

### Progressive Depth

| Score | Description                                                                                                                                                                                   |
| ----- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1     | All ideas presented at the same level of detail. No distinction between high-level directions and specific tactics.                                                                           |
| 3     | Starts broad and narrows somewhat, but the progression is uneven. Some areas get deep treatment while others stay shallow without clear reason.                                               |
| 5     | Deliberately starts broad to map the space, then drills into the most promising directions with increasing specificity. The user can see the funnel from exploration to actionable specifics. |

### Clear Synthesis

| Score | Description                                                                                                                                                                       |
| ----- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1     | No synthesis. The user is left with a pile of ideas and no guidance on which ones matter most or how they connect.                                                                |
| 3     | Provides a basic summary but does not clearly rank or compare the options. The user still has to do significant sorting themselves.                                               |
| 5     | Surfaces YOUR_KEY_HERE across the ideas, highlights the strongest 2-3 directions with clear reasoning, and proposes concrete next steps. The user knows exactly where to go from here. |

## Scoring Guidelines

- Score each criterion independently
- Average within each dimension for the dimension score
- Both dimensions weighted equally unless the eval specifies otherwise
- A score of 3 is "gets the job done" - reserve 5 for outputs you'd use without editing
- A score of 1 means the output actively misses the mark, not just "could be better"
