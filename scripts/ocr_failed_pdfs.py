from __future__ import annotations

import argparse
import csv
from pathlib import Path
import shutil

import fitz
import pandas as pd
import pytesseract
from PIL import Image


FIELDNAMES = [
    "original_pdf_id",
    "pdf_path",
    "file_name",
    "ocr_status",
    "n_pages_total",
    "n_pages_ocr",
    "text_length",
    "extracted_text_preview",
    "error",
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run OCR recovery for failed or short-text PDF records.")
    parser.add_argument("--failed-csv", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--tesseract-cmd", default="", help="Optional path to the tesseract executable.")
    parser.add_argument("--max-pages", default=5, type=int)
    parser.add_argument("--dpi", default=200, type=int)
    parser.add_argument("--lang", default="eng")
    parser.add_argument("--preview-chars", default=2000, type=int)
    return parser.parse_args()


def configure_tesseract(tesseract_cmd: str) -> None:
    if tesseract_cmd:
        pytesseract.pytesseract.tesseract_cmd = tesseract_cmd
    elif shutil.which("tesseract") is None:
        raise RuntimeError("Tesseract is not available on PATH. Pass --tesseract-cmd if needed.")


def ocr_pdf(pdf_path: Path, max_pages: int, dpi: int, lang: str) -> tuple[str, int, int, str]:
    text_parts = []
    try:
        with fitz.open(pdf_path) as doc:
            pages_to_ocr = min(doc.page_count, max_pages)
            zoom = dpi / 72
            matrix = fitz.Matrix(zoom, zoom)
            for page_index in range(pages_to_ocr):
                pix = doc.load_page(page_index).get_pixmap(matrix=matrix, alpha=False)
                image = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                text_parts.append(pytesseract.image_to_string(image, lang=lang))
            return "\n".join(text_parts), doc.page_count, pages_to_ocr, ""
    except Exception as exc:
        return "", 0, 0, f"{type(exc).__name__}: {exc}"


def main() -> None:
    args = parse_args()
    configure_tesseract(args.tesseract_cmd)
    args.output.parent.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(args.failed_csv, encoding="utf-8-sig")
    if "pdf_path" not in df.columns:
        raise ValueError("failed CSV must contain a pdf_path column.")

    with args.output.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        writer.writeheader()
        for _, row in df.iterrows():
            pdf_path = Path(str(row["pdf_path"]))
            text, total_pages, pages_ocr, error = ocr_pdf(pdf_path, args.max_pages, args.dpi, args.lang)
            writer.writerow(
                {
                    "original_pdf_id": row.get("pdf_id", ""),
                    "pdf_path": str(pdf_path),
                    "file_name": pdf_path.name,
                    "ocr_status": "success" if text.strip() else "failed",
                    "n_pages_total": total_pages,
                    "n_pages_ocr": pages_ocr,
                    "text_length": len(text.strip()),
                    "extracted_text_preview": " ".join(text.split())[: args.preview_chars],
                    "error": error,
                }
            )

    print(f"ocr output: {args.output}")


if __name__ == "__main__":
    main()

