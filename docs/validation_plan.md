# Validation plan

The screening output is treated as a candidate-ranking result that requires manual validation before use in downstream research.

## Sampling checks

- Sample `include_high_confidence` records and verify that each paper is truly about polyamide-related experimental research.
- Sample `manual_check_borderline` and `manual_check_low_score_but_experiment` records to estimate the value of manual review pools.
- Sample `manual_check_possible_false_positive` records to identify recurring false-positive patterns.
- Sample excluded records with high semantic scores but no polyamide keyword to assess false-negative risk.

## Exclusion checks

Manual validation should verify whether records should be excluded because they are:

- Review, overview, perspective, or purely bibliographic papers.
- Not actually about polyamides.
- Lacking experimental data.
- Purely theoretical, simulation-only, or molecular-dynamics-only studies.
- Dominated by composite, membrane, blend, coating, fiber-reinforced, or commercial-material interference.

## Suggested validation table fields

| Field | Description |
| --- | --- |
| paper_id | Internal record identifier |
| file_name | Source file name or anonymized record name |
| title | Paper title if available |
| p_yes | Semantic relevance score |
| rule_model_decision | Pipeline decision |
| manual_decision | ACCEPT / REJECT / UNCERTAIN |
| is_polyamide | Whether the paper is truly polyamide-related |
| has_experiment | Whether the paper reports experimental work |
| exclusion_reason | Review, non-polyamide, no experiment, simulation-only, composite interference, etc. |
| reviewer_note | Short domain note |
| reviewer_id | Optional reviewer identifier |
| review_date | Date of validation |

## Acceptance criteria

The final accepted set should have a documented sampling strategy, reviewer decisions, and a summary of common false-positive and false-negative risks. Thresholds and rule patterns should be revised only when validation shows systematic errors.

