from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image

from bead_pattern import InvalidPatternSize, convert_pattern, load_mard
from bead_pattern_export import write_outputs


ROOT = Path(__file__).resolve().parents[1]


def parse_size(value: str) -> tuple[int, int | None]:
    normalized = value.lower().replace("×", "x").replace("*", "x")
    if "x" in normalized:
        width, height = normalized.split("x", 1)
        w, h = int(width), int(height)
        if w < 5 or h < 5 or w > 200 or h > 200:
            raise argparse.ArgumentTypeError("尺寸必须在 5×5 到 200×200 之间")
        return w, h
    width = int(normalized)
    if width < 5 or width > 200:
        raise argparse.ArgumentTypeError("宽度必须在 5 到 200 之间")
    return width, None



def default_color_limit(longest: int) -> int:
    for limit, colors in ((15, 5), (20, 6), (25, 7), (30, 8), (40, 10)):
        if longest <= limit:
            return colors
    return 12


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="将纯白背景的图像转换为带数字编号和 MARD 色号的拼豆图纸。")
    parser.add_argument("--source", type=Path, required=True, help="纯白背景的 PNG/JPG 图像")
    parser.add_argument("--output-dir", type=Path, required=True, help="输出目录")
    parser.add_argument("--name", required=True, help="图纸名称")
    parser.add_argument("--size", type=parse_size, required=True, help="尺寸，如 15x15、30×30 或 56")
    parser.add_argument("--colors", type=int, help="最大颜色数；省略时按尺寸自动选择")
    parser.add_argument("--palette", type=Path, default=ROOT / "assets" / "mard.csv", help="MARD 色卡 CSV")
    args = parser.parse_args(argv)

    width, height = args.size
    max_colors = args.colors or default_color_limit(max(width, height or width))
    palette = load_mard(args.palette)
    with Image.open(args.source) as image:
        try:
            pattern = convert_pattern(image, width, height, max_colors, palette)
        except InvalidPatternSize as exc:
            parser.error(str(exc))

    paths, counts = write_outputs(pattern, args.output_dir, args.name, fixed_size=height is not None)
    for path in paths:
        print(path)
    print(f"{pattern.width}x{pattern.height}, {sum(counts.values())} beads, {len(counts)} colors")


if __name__ == "__main__":
    main()
