"""Recover complete ruled tables from scanned PDF pages."""

from __future__ import annotations

import csv
import io
import logging
import math
import os
import re
import subprocess
import time
from pathlib import Path
from tempfile import TemporaryDirectory

import cv2
import numpy as np
from docling_core.types.doc import BoundingBox, CoordOrigin, TableCell, TableData
from PIL import Image
from pypdfium2 import PdfDocument

logger = logging.getLogger("docling-service")

SCALE = 3
PADDING_POINTS = 8
MAX_RASTER_PIXELS = 3_000_000
MAX_TOTAL_PIXELS = 9_000_000
MAX_GRID_CELLS = 96
MAX_ATTEMPTS = 6
TIME_BUDGET_SECONDS = 12

# The same glyph can be read as Cyrillic or Latin in a mixed-language code.
_COMPARISON_GLYPHS = str.maketrans("−АВСЕНКМОРТХУ", "-ABCEHKMOPTXY")


def _line_centres(mask: np.ndarray, axis: int, length: int) -> list[int]:
    indices = np.flatnonzero(np.count_nonzero(mask, axis=axis) >= 0.75 * length)
    return [
        int(np.mean(group))
        for group in np.split(indices, np.flatnonzero(np.diff(indices) > 1) + 1)
        if len(group)
    ]


def _ruled_grid(gray: np.ndarray) -> tuple[list[int], list[int], np.ndarray, np.ndarray] | None:
    height, width = gray.shape
    if min(height, width) < 40:
        return None
    _, ink = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV | cv2.THRESH_OTSU)
    # Local contrast retains pale rules even when global text binarization drops them.
    rule_ink = cv2.adaptiveThreshold(
        gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 31, 9,
    )
    horizontal = cv2.morphologyEx(rule_ink, cv2.MORPH_OPEN, np.ones((1, width // 2), np.uint8))
    vertical = cv2.morphologyEx(rule_ink, cv2.MORPH_OPEN, np.ones((height // 2, 1), np.uint8))
    xs = _line_centres(vertical, 0, height)
    ys = _line_centres(horizontal, 1, width)
    if len(xs) < 3 or len(ys) < 4 or (len(xs) - 1) * (len(ys) - 1) > MAX_GRID_CELLS:
        return None
    if min(np.diff(xs)) < 18 or min(np.diff(ys)) < 18:
        return None
    # A missing physical junction indicates a span, an open grid or a false match.
    for x in xs:
        for y in ys:
            junction = np.s_[max(0, y - 3):y + 4, max(0, x - 3):x + 4]
            if not (horizontal[junction].any() and vertical[junction].any()):
                return None
    rules = cv2.dilate(cv2.bitwise_or(horizontal, vertical), np.ones((3, 3), np.uint8))
    return xs, ys, np.where(rules, 255, gray).astype(np.uint8), cv2.subtract(ink, rules)


def _word_rows(source: Path, language: str, deadline: float, *, psm: str = "6") -> list[dict[str, str]]:
    remaining = deadline - time.monotonic()
    if remaining <= 0:
        raise TimeoutError("table OCR budget exceeded")
    result = subprocess.run(
        ["tesseract", str(source), "stdout", "-l", language, "--psm", psm, "tsv"],
        capture_output=True, text=True, encoding="utf-8", timeout=remaining, check=True,
        env={**os.environ, "OMP_THREAD_LIMIT": "1"},
    )
    return [
        row for row in csv.DictReader(io.StringIO(result.stdout), delimiter="\t", quoting=csv.QUOTE_NONE)
        if row["level"] == "5" and row["text"].strip()
    ]


def _comparable(text: str) -> str:
    compact = "".join(text.upper().translate(_COMPARISON_GLYPHS).split())
    # Compare the two decimal conventions for percentages without changing
    # the text read from the cell or folding separators in ordinary quantities.
    if re.fullmatch(r"[+-]?\d+,\d{1,2}%", compact):
        return compact.replace(",", ".")
    return compact


def _read_cell_batch(
    file_list: Path, files: list[Path], language: str, deadline: float, *, psm: str = "6",
) -> list[str]:
    file_list.write_text("\n".join(file.as_posix() for file in files) + "\n", encoding="utf-8")
    words: list[list[str]] = [[] for file in files]
    for word in _word_rows(file_list, language, deadline, psm=psm):
        page_index = int(word["page_num"]) - 1
        if not 0 <= page_index < len(files):
            raise ValueError("unexpected table OCR page number")
        words[page_index].append(word["text"])
    return [" ".join(cell) for cell in words]


def _ocr_grid(
    xs: list[int], ys: list[int], clean: np.ndarray, ink: np.ndarray, language: str, deadline: float,
) -> list[list[str]] | None:
    rows = len(ys) - 1
    cols = len(xs) - 1
    with TemporaryDirectory(prefix="docling-cells-") as directory:
        work = Path(directory)
        table = work / "table.png"
        Image.fromarray(clean).save(table)
        files: dict[tuple[int, int], Path] = {}
        for row in range(rows):
            for col in range(cols):
                region = np.s_[ys[row] + 4:ys[row + 1] - 4, xs[col] + 4:xs[col + 1] - 4]
                yy, xx = np.nonzero(ink[region])
                if not len(xx):
                    continue
                tile = clean[region][yy.min():yy.max() + 1, xx.min():xx.max() + 1]
                path = work / f"cell-{row}-{col}.png"
                Image.fromarray(np.pad(tile, 12, constant_values=255)).save(path)
                files[row, col] = path
        if not files:
            return None
        reads = _read_cell_batch(work / "cells.txt", list(files.values()), language, deadline)
        if not all(reads):
            return None
        values = [[""] * cols for _ in range(rows)]
        for (row, col), content in zip(files, reads, strict=True):
            values[row][col] = content
        # A second OCR pass reads the whole table. Numeric text must agree at
        # the same physical coordinate, including the sign and decimal separator.
        page_cells: list[list[list[str]]] = [[[] for _ in range(cols)] for _ in range(rows)]
        for word in _word_rows(table, language, deadline):
            x = int(word["left"]) + int(word["width"]) / 2
            y = int(word["top"]) + int(word["height"]) / 2
            col = int(np.searchsorted(xs, x, side="right")) - 1
            row = int(np.searchsorted(ys, y, side="right")) - 1
            if 0 <= row < rows and 0 <= col < cols:
                page_cells[row][col].append(word["text"])
        disputed = []
        for row in range(rows):
            for col in range(cols):
                page_text = " ".join(page_cells[row][col])
                cell_text = values[row][col]
                if any(c.isdigit() for c in page_text + cell_text) and _comparable(page_text) != _comparable(cell_text):
                    if (row, col) not in files or not any(c.isdigit() for c in page_text):
                        return None
                    disputed.append((row, col, page_text))
        if disputed:
            # A tight crop can lose a decimal point. Recheck only disputed cells
            # at higher resolution and with line segmentation.
            retries = []
            for row, col, _ in disputed:
                upscaled = work / f"retry-{row}-{col}.png"
                with Image.open(files[row, col]) as original:
                    original.resize(
                        (original.width * 2, original.height * 2), Image.Resampling.BICUBIC,
                    ).save(upscaled)
                retries.append(upscaled)
            confirmed = _read_cell_batch(work / "retry.txt", retries, language, deadline, psm="7")
            for (row, col, page_text), text in zip(disputed, confirmed, strict=True):
                if _comparable(text) != _comparable(page_text):
                    return None
                values[row][col] = text
        return values


def recover_ruled_tables(path: str, tables: list, languages: list[str]) -> set[int]:
    """Replace a Docling table only after validating a more complete raster grid."""
    deadline = time.monotonic() + TIME_BUDGET_SECONDS
    pixels_left = MAX_TOTAL_PIXELS
    # Prefer the English model for glyphs shared by the alphabets in product codes.
    order = ("eng", "rus", "kaz")
    language = "+".join([lang for lang in order if lang in languages] + [
        lang for lang in languages if lang not in order
    ])
    confirmed: set[int] = set()
    try:
        with PdfDocument(path) as pdf:
            for table in tables[:MAX_ATTEMPTS]:
                if time.monotonic() >= deadline:
                    break
                if len(table.prov) != 1 or not 1 <= table.prov[0].page_no <= len(pdf):
                    continue
                provenance = table.prov[0]
                page = pdf[provenance.page_no - 1]
                try:
                    width, height = page.get_size()
                    box = provenance.bbox.to_top_left_origin(height)
                    left, right = max(0, box.l - PADDING_POINTS), min(width, box.r + PADDING_POINTS)
                    top, bottom = max(0, box.t - PADDING_POINTS), min(height, box.b + PADDING_POINTS)
                    if not all(math.isfinite(v) for v in (left, right, top, bottom)) or right <= left or bottom <= top:
                        continue
                    pixels = math.ceil((right - left) * SCALE) * math.ceil((bottom - top) * SCALE)
                    if pixels > min(MAX_RASTER_PIXELS, pixels_left):
                        continue
                    pixels_left -= pixels
                    bitmap = page.render(scale=SCALE, crop=(left, height - bottom, width - right, top))
                    try:
                        gray = np.array(bitmap.to_pil().convert("L"))
                    finally:
                        bitmap.close()
                finally:
                    page.close()
                grid = _ruled_grid(gray)
                if grid is None:
                    continue
                xs, ys, clean, ink = grid
                rows, cols = len(ys) - 1, len(xs) - 1
                if rows < table.data.num_rows or cols < table.data.num_cols:
                    continue
                values = _ocr_grid(xs, ys, clean, ink, language, deadline)
                if values is None or not all(values[0]) or not all(any(row) for row in values):
                    continue
                existing = sum(bool(cell.text.strip()) for cell in table.data.table_cells)
                if sum(bool(text) for row in values for text in row) <= existing:
                    continue
                table.data = TableData(num_rows=rows, num_cols=cols, table_cells=[
                    TableCell(
                        text=text, row_span=1, col_span=1, column_header=row == 0,
                        start_row_offset_idx=row, end_row_offset_idx=row + 1,
                        start_col_offset_idx=col, end_col_offset_idx=col + 1,
                        bbox=BoundingBox(
                            l=left + xs[col] / SCALE, t=top + ys[row] / SCALE,
                            r=left + xs[col + 1] / SCALE, b=top + ys[row + 1] / SCALE,
                            coord_origin=CoordOrigin.TOPLEFT,
                        ),
                    )
                    for row, line in enumerate(values) for col, text in enumerate(line)
                ])
                confirmed.update(id(cell) for cell in table.data.table_cells)
    except (cv2.error, OSError, RuntimeError, ValueError, subprocess.SubprocessError, TimeoutError) as exc:
        logger.warning("Ruled table OCR could not finish: %s", type(exc).__name__)
    return confirmed
