from __future__ import annotations

import argparse
import csv
from pathlib import Path
import re

import fitz
from pdfminer.high_level import extract_text as pdfminer_extract_text


FIELDNAMES = [
    "pdf_id",
    "pdf_path",
    "file_name",
    "file_size_kb",
    "extract_status",
    "n_pages_total",
    "n_pages_read",
    "text_length",
    "extracted_text_preview",
    "text_quality",
    "final_engine",
    "error",
    "replacement_char_ratio",
    "ascii_letter_ratio",
    "english_word_count",
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Extract preview text from a directory of PDF files.")
    parser.add_argument("--pdf-dir", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--max-pages", default=5, type=int)
    parser.add_argument("--preview-chars", default=2000, type=int)
    parser.add_argument("--min-text-length", default=500, type=int)
    return parser.parse_args()


def safe_ratio(numerator: int, denominator: int) -> float:
    return 0.0 if denominator <= 0 else numerator / denominator


def text_quality(text: str, min_text_length: int) -> tuple[str, int, float, float, int]:
    stripped = text.strip()
    text_length = len(stripped)
    replacement_ratio = safe_ratio(stripped.count("\ufffd"), text_length)
    ascii_ratio = safe_ratio(len(re.findall(r"[A-Za-z]", stripped)), text_length)
    english_words = re.findall(r"[A-Za-z]{3,}", stripped)
    if text_length < min_text_length:
        quality = "too_short"
    elif replacement_ratio > 0.20 or len(english_words) < 50:
        quality = "garbled"
    else:
        quality = "usable"
    return quality, text_length, replacement_ratio, ascii_ratio, len(english_words)


def extract_with_pymupdf(pdf_path: Path, max_pages: int) -> tuple[str, int, int, str]:
    with fitz.open(pdf_path) as doc:
        if doc.is_encrypted:
            return "", doc.page_count, 0, "encrypted_pdf"
        pages_to_read = min(doc.page_count, max_pages)
        text = "\n".join(doc.load_page(index).get_text("text") for index in range(pages_to_read))
        return text, doc.page_count, pages_to_read, ""


def extract_best_text(pdf_path: Path, max_pages: int, min_text_length: int) -> dict:
    errors = []
    best = {"text": "", "engine": "", "n_pages_total": 0, "n_pages_read": 0}

    try:
        text, total, read, error = extract_with_pymupdf(pdf_path, max_pages)
        if error:
            errors.append(f"pymupdf:{error}")
        best = {"text": text, "engine": "pymupdf", "n_pages_total": total, "n_pages_read": read}
    except Exception as exc:
        errors.append(f"pymupdf:{type(exc).__name__}:{exc}")

    try:
        miner_text = pdfminer_extract_text(str(pdf_path), maxpages=max_pages)
        if len(miner_text.strip()) > len(best["text"].strip()):
            best.update({"text": miner_text, "engine": "pdfminer"})
    except Exception as exc:
        errors.append(f"pdfminer:{type(exc).__name__}:{exc}")

    quality, length, repl_ratio, ascii_ratio, word_count = text_quality(best["text"], min_text_length)
    return {
        **best,
        "extract_status": "success" if best["text"].strip() else "failed",
        "text_quality": quality if best["text"].strip() else "failed",
        "text_length": length,
        "replacement_char_ratio": round(repl_ratio, 6),
        "ascii_letter_ratio": round(ascii_ratio, 6),
        "english_word_count": word_count,
        "error": "; ".join(errors),
    }


def main() -> None:
    args = parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    pdf_paths = sorted(path for path in args.pdf_dir.glob("*.pdf") if path.is_file())

    with args.output.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        writer.writeheader()
        for pdf_id, pdf_path in enumerate(pdf_paths, start=1):
            result = extract_best_text(pdf_path, args.max_pages, args.min_text_length)
            preview = " ".join(result["text"].split())[: args.preview_chars]
            writer.writerow(
                {
                    "pdf_id": pdf_id,
                    "pdf_path": str(pdf_path),
                    "file_name": pdf_path.name,
                    "file_size_kb": round(pdf_path.stat().st_size / 1024, 2),
                    "extract_status": result["extract_status"],
                    "n_pages_total": result["n_pages_total"],
                    "n_pages_read": result["n_pages_read"],
                    "text_length": result["text_length"],
                    "extracted_text_preview": preview,
                    "text_quality": result["text_quality"],
                    "final_engine": result["engine"],
                    "error": result["error"],
                    "replacement_char_ratio": result["replacement_char_ratio"],
                    "ascii_letter_ratio": result["ascii_letter_ratio"],
                    "english_word_count": result["english_word_count"],
                }
            )

    print(f"processed PDFs: {len(pdf_paths)}")
    print(f"output: {args.output}")


if __name__ == "__main__":
    main()

