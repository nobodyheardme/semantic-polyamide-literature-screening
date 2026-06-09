from __future__ import annotations

import argparse
from pathlib import Path
import sys

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from polyamide_screening.rules import apply_rule_model_fusion


OUTPUT_COLUMNS = [
    "paper_id",
    "pdf_id",
    "pdf_path",
    "file_name",
    "title",
    "text_quality",
    "text_length",
    "final_engine",
    "p_yes",
    "semantic_decision",
    "hit_polyamide_any",
    "hit_experiment_context",
    "hit_exclusion_context",
    "rule_model_decision",
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run rule-model fusion for polyamide literature semantic screening."
    )
    parser.add_argument("--input", required=True, type=Path, help="Input CSV with text fields and a p_yes score.")
    parser.add_argument("--output", required=True, type=Path, help="Output directory.")
    parser.add_argument("--include-threshold", default=0.45, type=float)
    parser.add_argument("--manual-threshold", default=0.40, type=float)
    return parser.parse_args()


def write_subset(df: pd.DataFrame, decision: str, path: Path) -> None:
    df[df["rule_model_decision"].eq(decision)].sort_values("p_yes", ascending=False).to_csv(
        path,
        index=False,
        encoding="utf-8-sig",
    )


def main() -> None:
    args = parse_args()
    args.output.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(args.input, encoding="utf-8-sig")
    result = apply_rule_model_fusion(
        df,
        include_threshold=args.include_threshold,
        manual_threshold=args.manual_threshold,
    )

    output_columns = [column for column in OUTPUT_COLUMNS if column in result.columns]
    result[output_columns].to_csv(args.output / "screening_results.csv", index=False, encoding="utf-8-sig")

    write_subset(result, "include_high_confidence", args.output / "include_high_confidence.csv")
    write_subset(
        result,
        "manual_check_possible_false_positive",
        args.output / "manual_check_possible_false_positive.csv",
    )
    result[
        result["rule_model_decision"].isin(
            ["manual_check_borderline", "manual_check_low_score_but_experiment"]
        )
    ].sort_values("p_yes", ascending=False).to_csv(
        args.output / "manual_check_candidates.csv",
        index=False,
        encoding="utf-8-sig",
    )

    print("screening completed")
    print(f"total rows: {len(result)}")
    print(f"hit_polyamide_any: {int(result['hit_polyamide_any'].sum())}")
    print(result["rule_model_decision"].value_counts().to_string())


if __name__ == "__main__":
    main()

