# Integration Evaluation Rubric

Used by grader and comparator agents when evaluating skills with `domain: "integration"` in evals.json.

## Content Dimension

### Data Accuracy

| Score | Description                                                                                                                                                               |
| ----- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1     | Retrieved or sent data contains hallucinated fields, wrong values, or mismatched records. The user cannot trust the output without manually verifying everything.         |
| 3     | Core data is accurate but minor fields may be missing or formatted inconsistently. No fabricated data, but requires some cleanup.                                         |
| 5     | Every field matches the source data exactly. No hallucinated values, no mismatched records, no silent data transformations. Output can be trusted without cross-checking. |

### Completeness

| Score | Description                                                                                                                                                                    |
| ----- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| 1     | Important data is missing with no indication it was omitted. The user would make wrong decisions based on an incomplete picture they believe is complete.                      |
| 3     | Most relevant data included. Omissions are minor or explicitly noted ("3 more results not shown"). Nothing critical is silently dropped.                                       |
| 5     | All relevant data included. When results are truncated or filtered, the criteria are stated clearly. The user has the full picture or knows exactly what was excluded and why. |

### Error Handling

| Score | Description                                                                                                                                                                          |
| ----- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| 1     | API failures, rate limits, or missing data cause silent failures or cryptic errors. The user does not know what went wrong or what to do about it.                                   |
| 3     | Errors are caught and reported clearly, but recovery is manual. The user knows what failed but has to figure out the fix themselves.                                                 |
| 5     | Errors are caught, explained in plain language, and the skill either retries automatically or provides a specific recovery action. Partial results are preserved and clearly marked. |

## Structure Dimension

### Output Formatting

| Score | Description                                                                                                                                                              |
| ----- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| 1     | Raw JSON dumps, unformatted data blobs, or API responses pasted directly. The user has to parse the structure themselves.                                                |
| 3     | Data is formatted into a readable structure (table, list) but lacks headers, labels, or visual organization for quick scanning.                                          |
| 5     | Results are cleanly formatted with clear labels, logical grouping, and appropriate use of tables or lists. The format matches what the user would naturally want to see. |

### Actionability

| Score | Description                                                                                                                                                                         |
| ----- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1     | Presents raw data with no interpretation. "Here are 47 records" with no guidance on what matters or what to do next.                                                                |
| 3     | Highlights key findings but leaves the "so what" partially to the user. Shows the data clearly but does not connect it to next steps.                                               |
| 5     | Results are framed for action. Key items are highlighted, anomalies are flagged, and the user knows exactly what to do with the output. Data serves a decision, not just a display. |

### Summarization

| Score | Description                                                                                                                                                           |
| ----- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1     | Either dumps everything (100 records with no summary) or over-summarizes (loses important details). Wrong level of abstraction.                                       |
| 3     | Provides a reasonable summary with access to details, but the balance is not quite right. Either slightly too verbose or slightly too compressed for the use case.    |
| 5     | Right level of detail for the context. Key information is surfaced immediately, supporting details are available but not in the way, and nothing important is buried. |

## Scoring Guidelines

- Score each criterion independently
- Average within each dimension for the dimension score
- Both dimensions weighted equally unless the eval specifies otherwise
- A score of 3 is "gets the job done" - reserve 5 for outputs you'd use without editing
- A score of 1 means the output actively misses the mark, not just "could be better"
