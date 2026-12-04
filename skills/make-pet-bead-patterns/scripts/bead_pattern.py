from __future__ import annotations

import csv
import math
from collections import Counter, deque
from dataclasses import dataclass
from pathlib import Path
from typing import TypedDict

from PIL import Image


class PaletteColor(TypedDict):
    code: str
    name: str
    rgb: tuple[int, int, int]
    lab: tuple[float, float, float]


@dataclass(frozen=True)
class Pattern:
    width: int
    height: int
    cells: tuple[PaletteColor | None, ...]


class InvalidPatternSize(ValueError):
    pass


def rgb_to_lab(rgb: tuple[int, int, int]) -> tuple[float, float, float]:
    vals = []
    for v in rgb:
        x = v / 255.0
        vals.append(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4)
    r, g, b = vals
    x = (r * 0.4124 + g * 0.3576 + b * 0.1805) / 0.95047
    y = r * 0.2126 + g * 0.7152 + b * 0.0722
    z = (r * 0.0193 + g * 0.1192 + b * 0.9505) / 1.08883

    def f(t: float) -> float:
        return t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116

    fx, fy, fz = f(x), f(y), f(z)
    return (116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz))


def distance(a: tuple[float, float, float], b: tuple[float, float, float]) -> float:
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))


def load_mard(path: Path) -> list[PaletteColor]:
    rows = []
    with path.open(newline="", encoding="utf-8") as fh:
        for code, name, r, g, b, _contributor in csv.reader(fh):
            rgb = (int(r), int(g), int(b))
            rows.append({"code": code, "name": name, "rgb": rgb, "lab": rgb_to_lab(rgb)})
    return rows



def convert_pattern(
    image: Image.Image,
    width: int,
    height: int | None,
    max_colors: int,
    mard: list[PaletteColor],
) -> Pattern:
    src = image.convert("RGB")
    if height is not None:
        grid_h = height
        target_ratio = width / grid_h
        source_ratio = src.width / src.height
        if source_ratio < target_ratio:
            # Portrait source: keep ears and face, crop excess chest from the bottom.
            crop_h = round(src.width / target_ratio)
            src = src.crop((0, 0, src.width, crop_h))
        elif source_ratio > target_ratio:
            crop_w = round(src.height * target_ratio)
            left = (src.width - crop_w) // 2
            src = src.crop((left, 0, left + crop_w, src.height))
    else:
        ratio = src.height / src.width
        grid_h = round(width * ratio)
    if grid_h < 1:
        raise InvalidPatternSize("推算高度不足 1 格，请裁剪图片或指定宽×高。")
    small = src.resize((width, grid_h), Image.Resampling.BOX)

    # Remove only white pixels connected to the canvas edge. This preserves enclosed white details,
    # eye highlights and clothing details inside the subject.
    pixels = list(small.getdata())
    background = [False] * (width * grid_h)
    queue = deque()
    for x in range(width):
        queue.append((x, 0))
        queue.append((x, grid_h - 1))
    for y in range(grid_h):
        queue.append((0, y))
        queue.append((width - 1, y))

    def is_backdrop(px: tuple[int, int, int]) -> bool:
        return min(px) >= 248 and max(px) - min(px) <= 8

    while queue:
        x, y = queue.popleft()
        i = y * width + x
        if background[i] or not is_backdrop(pixels[i]):
            continue
        background[i] = True
        if x:
            queue.append((x - 1, y))
        if x + 1 < width:
            queue.append((x + 1, y))
        if y:
            queue.append((x, y - 1))
        if y + 1 < grid_h:
            queue.append((x, y + 1))
    active = [not is_bg for is_bg in background]

    # Quantize only the subject colors so the background uses no palette slot.
    subject_pixels = [px for px, on in zip(small.getdata(), active) if on]
    strip = Image.new("RGB", (len(subject_pixels), 1))
    strip.putdata(subject_pixels)
    quant = strip.quantize(colors=max_colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    q_palette = quant.getpalette()
    q_indices = list(quant.getdata())

    q_to_mard = {}
    for q in sorted(set(q_indices)):
        rgb = tuple(q_palette[q * 3:q * 3 + 3])
        lab = rgb_to_lab(rgb)
        q_to_mard[q] = min(mard, key=lambda row: distance(lab, row["lab"]))

    pattern = [None] * (width * grid_h)
    q_iter = iter(q_indices)
    for i, on in enumerate(active):
        if on:
            pattern[i] = q_to_mard[next(q_iter)]

    # Remove stray one-pixel islands by borrowing the dominant neighboring color.
    for _ in range(2):
        updated = pattern[:]
        for y in range(grid_h):
            for x in range(width):
                i = y * width + x
                if pattern[i] is None:
                    continue
                neighbors = []
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < width and 0 <= ny < grid_h:
                        p = pattern[ny * width + nx]
                        if p is not None:
                            neighbors.append(p["code"])
                if len(neighbors) >= 3 and pattern[i]["code"] not in neighbors:
                    winner = Counter(neighbors).most_common(1)[0][0]
                    updated[i] = next(row for row in mard if row["code"] == winner)
        pattern = updated

    return Pattern(width, grid_h, tuple(pattern))
