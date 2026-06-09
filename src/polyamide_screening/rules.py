from __future__ import annotations

import re

import pandas as pd


POLYAMIDE_PATTERN = re.compile(
    r"(?:"
    r"\bpolyamides?\b|"
    r"\bcopolyamides?\b|"
    r"\bnylon\b|"
    r"\baramid\b|"
    r"\bpa\s*-?\s*(?:6|66)\b|"
    r"\bnylon\s*-?\s*\d+\b"
    r")",
    re.IGNORECASE,
)

EXPERIMENT_PATTERN = re.compile(
    r"(?:"
    r"\bsynthesis\b|"
    r"\bsynthesized\b|"
    r"\bpreparation\b|"
    r"\bprepared\b|"
    r"\bpolycondensation\b|"
    r"\bpolyamidation\b|"
    r"\bring-opening polymerization\b|"
    r"\bsolid-state polymerization\b|"
    r"\bsolution polymerization\b|"
    r"\bmelt polymerization\b|"
    r"\binterfacial polymerization\b|"
    r"\bcharacterization\b|"
    r"\bintrinsic viscosity\b|"
    r"\binherent viscosity\b|"
    r"\bmolecular weight\b|"
    r"\bgel permeation chromatography\b|"
    r"\bgpc\b|"
    r"\bglass transition\b|"
    r"\bglass transition temperature\b|"
    r"\btg\b|"
    r"\bmelting temperature\b|"
    r"\bmelting point\b|"
    r"\btm\b|"
    r"\bdsc\b|"
    r"\btga\b|"
    r"\bthermal stability\b|"
    r"\bthermal properties\b|"
    r"\bmechanical properties\b|"
    r"\btensile strength\b|"
    r"\belongation at break\b|"
    r"\byoung's modulus\b|"
    r"\bstorage modulus\b|"
    r"\bdma\b"
    r")",
    re.IGNORECASE,
)

EXCLUSION_PATTERN = re.compile(
    r"(?:"
    r"\bnanocomposites?\b|"
    r"\bcomposites?\b|"
    r"\bblends?\b|"
    r"\bmembranes?\b|"
    r"\bthin-film composite\b|"
    r"\bthin film composite\b|"
    r"\breverse osmosis\b|"
    r"\bnanofiltration\b|"
    r"\bultrafiltration\b|"
    r"\bfiber reinforced\b|"
    r"\bgraphene\b|"
    r"\bgraphene oxide\b|"
    r"\bcarbon nanotube\b|"
    r"\bcnt\b|"
    r"\bmwnt\b|"
    r"\bclay\b|"
    r"\bsepiolite\b|"
    r"\bsilica\b|"
    r"\btio2\b|"
    r"\bmontmorillonite\b|"
    r"\baging\b|"
    r"\bthermal aging\b|"
    r"\bdiffusion\b|"
    r"\bwater absorption\b|"
    r"\bcommercial\b|"
    r"\bmolecular dynamics\b|"
    r"\bsimulation\b|"
    r"\bmachine learning\b|"
    r"\breview\b|"
    r"\boverview\b|"
    r"\bperspective\b"
    r")",
    re.IGNORECASE,
)


def build_screen_text(df: pd.DataFrame) -> pd.Series:
    """Combine available metadata and preview text for rule matching."""
    columns = [column for column in ["title", "file_name", "abstract", "extracted_text_preview"] if column in df.columns]
    if not columns:
        raise ValueError(
            "Input must include at least one of: title, file_name, abstract, extracted_text_preview."
        )
    parts = df[columns].fillna("").astype(str)
    return parts.apply(lambda row: "\n".join(part.strip() for part in row if part.strip()).lower(), axis=1)


def decide(
    p_yes: float,
    hit_polyamide_any: bool,
    hit_experiment_context: bool,
    hit_exclusion_context: bool,
    include_threshold: float = 0.45,
    manual_threshold: float = 0.40,
) -> str:
    """Fuse a semantic score with domain rules."""
    if not hit_polyamide_any:
        return "exclude_no_polyamide_keyword"
    if p_yes >= include_threshold and hit_experiment_context and not hit_exclusion_context:
        return "include_high_confidence"
    if p_yes >= include_threshold and hit_experiment_context and hit_exclusion_context:
        return "manual_check_possible_false_positive"
    if p_yes >= manual_threshold:
        return "manual_check_borderline"
    if hit_experiment_context:
        return "manual_check_low_score_but_experiment"
    return "exclude_low_score"


def apply_rule_model_fusion(
    df: pd.DataFrame,
    include_threshold: float = 0.45,
    manual_threshold: float = 0.40,
) -> pd.DataFrame:
    """Return screening decisions for rows containing a semantic probability score."""
    if "p_yes" not in df.columns:
        raise ValueError("Input CSV must include a p_yes column with semantic relevance scores.")

    result = df.copy()
    result["p_yes"] = pd.to_numeric(result["p_yes"], errors="coerce")
    if result["p_yes"].isna().any():
        raise ValueError("p_yes contains missing or non-numeric values.")

    screen_text = build_screen_text(result)
    result["hit_polyamide_any"] = screen_text.str.contains(POLYAMIDE_PATTERN, regex=True, na=False)
    result["hit_experiment_context"] = screen_text.str.contains(EXPERIMENT_PATTERN, regex=True, na=False)
    result["hit_exclusion_context"] = screen_text.str.contains(EXCLUSION_PATTERN, regex=True, na=False)
    result["rule_model_decision"] = result.apply(
        lambda row: decide(
            row["p_yes"],
            bool(row["hit_polyamide_any"]),
            bool(row["hit_experiment_context"]),
            bool(row["hit_exclusion_context"]),
            include_threshold=include_threshold,
            manual_threshold=manual_threshold,
        ),
        axis=1,
    )
    return result

