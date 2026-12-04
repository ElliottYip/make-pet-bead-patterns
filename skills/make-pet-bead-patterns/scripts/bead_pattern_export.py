from __future__ import annotations

import csv
import math
from collections import Counter
from collections.abc import Mapping
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from bead_pattern import Pattern


CELL = 32
MARGIN_LEFT = 58
MARGIN_TOP = 94


def best_text_color(rgb: tuple[int, int, int]) -> tuple[int, int, int]:
    luminance = 0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]
    return (255, 255, 255) if luminance < 130 else (20, 20, 20)


def font(size: int, bold: bool = False):
    candidates = [
        "/System/Library/Fonts/STHeiti Medium.ttc" if bold else
        "/System/Library/Fonts/STHeiti Light.ttc",
        "/System/Library/Fonts/Supplemental/Arial Unicode.ttf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else
        "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
    ]
    for path in candidates:
        try:
            return ImageFont.truetype(path, size=size)
        except OSError:
            pass
    return ImageFont.load_default(size=size)


def draw_labeled_grid(
    d: ImageDraw.ImageDraw,
    result: Pattern,
    labels: Mapping[str, str],
    label_font: ImageFont.FreeTypeFont | ImageFont.ImageFont,
    small_f: ImageFont.FreeTypeFont | ImageFont.ImageFont,
) -> None:
    width, grid_h, pattern = result.width, result.height, result.cells
    margin_l, margin_t = MARGIN_LEFT, MARGIN_TOP
    for y in range(grid_h):
        for x in range(width):
            x0, y0 = margin_l + x * CELL, margin_t + y * CELL
            row = pattern[y * width + x]
            fill = row["rgb"] if row else (255, 255, 255)
            d.rectangle((x0, y0, x0 + CELL, y0 + CELL), fill=fill, outline="#b8b8b8", width=1)
            if row:
                label = labels[row["code"]]
                box = d.textbbox((0, 0), label, font=label_font)
                tw, th = box[2] - box[0], box[3] - box[1]
                d.text((x0 + (CELL - tw) / 2, y0 + (CELL - th) / 2 - 1), label,
                       fill=best_text_color(row["rgb"]), font=label_font)

    for x in range(width):
        if (x + 1) % 5 == 0:
            tx = margin_l + x * CELL + CELL / 2
            label = str(x + 1)
            box = d.textbbox((0, 0), label, font=small_f)
            d.text((tx - (box[2] - box[0]) / 2, margin_t - 23), label, fill="#555", font=small_f)
    for y in range(grid_h):
        if (y + 1) % 5 == 0:
            label = str(y + 1)
            box = d.textbbox((0, 0), label, font=small_f)
            d.text((margin_l - 10 - (box[2] - box[0]), margin_t + y * CELL + 8), label, fill="#555", font=small_f)

    for x in range(0, width + 1, 5):
        xx = margin_l + x * CELL
        d.line((xx, margin_t, xx, margin_t + grid_h * CELL), fill="#666", width=2)
    for y in range(0, grid_h + 1, 5):
        yy = margin_t + y * CELL
        d.line((margin_l, yy, margin_l + width * CELL, yy), fill="#666", width=2)

def write_outputs(
    result: Pattern, output_dir: Path, name: str, *, fixed_size: bool,
) -> tuple[tuple[Path, ...], Counter[str]]:
    output_dir.mkdir(parents=True, exist_ok=True)
    mard_path = output_dir / f"{name}_MARD色号图纸.png"
    numbered_path = output_dir / f"{name}_数字编号图纸.png"
    preview_path = output_dir / f"{name}_成品预览.png"
    usage_path = output_dir / f"{name}_MARD用量表.csv"
    width, grid_h, pattern = result.width, result.height, result.cells

    counts = Counter(p["code"] for p in pattern if p is not None)
    used = {p["code"]: p for p in pattern if p is not None}
    order = [used[code] for code, _ in counts.most_common()]
    number_for = {row["code"]: str(i + 1) for i, row in enumerate(order)}

    with usage_path.open("w", newline="", encoding="utf-8-sig") as fh:
        writer = csv.writer(fh)
        writer.writerow(["MARD色号", "颜色名", "RGB", "数量"])
        for row in order:
            writer.writerow([row["code"], row["name"], "/".join(map(str, row["rgb"])), counts[row["code"]]])
        writer.writerow(["合计", "", "", sum(counts.values())])

    margin_l, margin_t = MARGIN_LEFT, MARGIN_TOP
    legend_cols = 2 if width < 30 else 4
    legend_h = 96 + math.ceil(len(order) / legend_cols) * 58
    canvas_w = max(margin_l + width * CELL + 34, 1000)
    canvas = Image.new("RGB", (canvas_w, margin_t + grid_h * CELL + legend_h), "white")
    d = ImageDraw.Draw(canvas)
    title_f = font(30, True)
    body_f = font(18)
    code_f = font(13, True)
    small_f = font(14)
    size_label = f"{width}×{grid_h}" if fixed_size else f"{width}格"
    d.text((margin_l, 18), f"{name} · MARD 5mm · {size_label}", fill="#151515", font=title_f)
    d.text((margin_l, 56), f"有效豆数 {sum(counts.values())} · 使用 {len(order)} 色 · 空白格不放豆", fill="#555555", font=body_f)

    draw_labeled_grid(d, result, {code: code for code in counts}, code_f, small_f)

    ly = margin_t + grid_h * CELL + 32
    d.text((margin_l, ly), "色号与用量", fill="#151515", font=font(24, True))
    ly += 42
    col_w = (canvas.width - margin_l - 34) // legend_cols
    for idx, row in enumerate(order):
        col, rr = idx % legend_cols, idx // legend_cols
        x, y = margin_l + col * col_w, ly + rr * 58
        d.rounded_rectangle((x, y, x + 42, y + 42), radius=6, fill=row["rgb"], outline="#888")
        d.text((x + 52, y + 1), f'{row["code"]}  × {counts[row["code"]]}', fill="#111", font=body_f)
        d.text((x + 52, y + 23), f'RGB {row["rgb"][0]},{row["rgb"][1]},{row["rgb"][2]}', fill="#666", font=small_f)

    canvas.save(mard_path, quality=95)

    # Common color-by-number edition: cells use 1..N; legend maps numbers to brand codes.
    numbered = Image.new("RGB", canvas.size, "white")
    nd = ImageDraw.Draw(numbered)
    nd.text((margin_l, 18), f"{name} · 数字编号版 · {size_label}", fill="#151515", font=title_f)
    nd.text((margin_l, 56), f"有效豆数 {sum(counts.values())} · 使用 {len(order)} 色 · 格内数字对应下方图例", fill="#555555", font=body_f)
    number_f = font(16, True)
    draw_labeled_grid(nd, result, number_for, number_f, small_f)
    nd.text((margin_l, ly - 42), "数字、色号与用量", fill="#151515", font=font(24, True))
    for idx, row in enumerate(order):
        col, rr = idx % legend_cols, idx // legend_cols
        x, y = margin_l + col * col_w, ly + rr * 58
        nd.rounded_rectangle((x, y, x + 42, y + 42), radius=6, fill=row["rgb"], outline="#888")
        num = number_for[row["code"]]
        nd.text((x + 52, y + 1), f'{num} → {row["code"]}  × {counts[row["code"]]}', fill="#111", font=body_f)
        nd.text((x + 52, y + 23), f'RGB {row["rgb"][0]},{row["rgb"][1]},{row["rgb"][2]}', fill="#666", font=small_f)
    numbered.save(numbered_path, quality=95)

    preview_cell = 22
    preview = Image.new("RGB", (width * preview_cell, grid_h * preview_cell), "white")
    pd = ImageDraw.Draw(preview)
    for y in range(grid_h):
        for x in range(width):
            row = pattern[y * width + x]
            if row:
                x0, y0 = x * preview_cell, y * preview_cell
                pd.rectangle((x0, y0, x0 + preview_cell, y0 + preview_cell), fill=row["rgb"])
                pd.ellipse((x0 + 3, y0 + 3, x0 + preview_cell - 3, y0 + preview_cell - 3),
                           fill=row["rgb"], outline=(255, 255, 255), width=1)
                pd.ellipse((x0 + 8, y0 + 8, x0 + preview_cell - 8, y0 + preview_cell - 8),
                           fill=(245, 245, 245))
    preview.save(preview_path)

    return (mard_path, numbered_path, preview_path, usage_path), counts
