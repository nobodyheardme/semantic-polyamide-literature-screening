# Language-vector-based semantic screening for polyamide literature

This project builds a language-vector-based semantic screening pipeline for large-scale polymer literature mining. Scientific papers are treated as textual data, where PDF-derived text is cleaned, structured, and represented as semantic vectors for relevance classification. The workflow combines embedding-based prediction with rule-based filtering and manual validation to identify polyamide-related experimental studies.

本项目构建了一套基于语言向量的高分子文献语义筛选流程。项目将科研论文视作文本数据，对 PDF 抽取文本进行清洗、结构化整理，并通过语义向量表示进行相关性判断。流程结合 embedding 预测、规则筛选和人工验收，从大规模文献库中识别聚酰胺相关实验研究。

## Capabilities

- Large-scale scientific PDF text processing.
- OCR recovery for failed or short-text papers.
- Scientific text cleaning and preview-table generation.
- Language-vector / embedding-based semantic representation.
- Rule-model fusion for domain-specific screening.
- Confidence-based candidate ranking.
- Manual validation and acceptance criteria.
- LLM-assisted research coding workflow.

## Repository Layout

```text
README.md
requirements.txt
.gitignore
LICENSE
src/polyamide_screening/
scripts/
sample_data/
outputs_example/
docs/
```

## Quick Start

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the public sample:

```bash
python scripts/run_screening.py --input sample_data/sample_metadata.csv --output outputs_example/
```

The command writes:

- `outputs_example/screening_results.csv`
- `outputs_example/include_high_confidence.csv`
- `outputs_example/manual_check_candidates.csv`
- `outputs_example/manual_check_possible_false_positive.csv`

## Pipeline

1. Extract text from PDFs into structured preview tables.
2. Recover failed or short-text PDFs with OCR when needed.
3. Clean scientific text and construct model-ready text fields.
4. Represent literature records with language-vector or embedding-style semantic features.
5. Predict relevance scores for candidate polyamide experimental studies.
6. Fuse semantic scores with domain rules for polyamide terms, experimental context, and exclusion context.
7. Rank candidates by confidence and send borderline cases to manual validation.

## Pipeline Output Statistics

These counts describe one pipeline run and should not be interpreted as final publication conclusions:

| Metric | Count |
| --- | ---: |
| usable papers | 144,228 |
| hit_polyamide_any | 4,335 |
| include_high_confidence | 689 |
| manual_check_low_score_but_experiment | 1,572 |
| manual_check_borderline | 1,344 |
| manual_check_possible_false_positive | 285 |

## Data Policy

This public repository does not include raw PDFs, copyrighted literature, enterprise data, private supervisor data, Web of Science raw export files, personal paths, account names, tokens, or API keys. Full-scale outputs and model artifacts should be regenerated locally and kept outside version control.

## Documentation

- [LLM-assisted workflow](docs/llm_assisted_workflow.md)
- [Validation plan](docs/validation_plan.md)

## License

MIT License.

