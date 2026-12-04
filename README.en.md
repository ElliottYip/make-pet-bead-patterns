# Bead Pattern Maker

**Workflow snapshot** 2026-12-03 America/Los_Angeles (`d6085bf`). **Engineering check** 2026-12-03 (Los Angeles), covering local PNG and CSV export and grid-size validation. Run `make verify` at the repository root. The converter uses local Python and Pillow. Optional image preparation uses the host model, whose live-test date is unrecorded.

Turn photos, illustrations and graphic designs into patterns you can build: choose a grid size, prepare the image, and export numbered charts, MARD color codes, a bead-style preview and a materials list.

An open-source Codex skill with a standalone Python converter, for portraits, pets, characters, flowers, objects and simple motifs. Use it to make ornaments and small decorative pieces. Create several sizes to compare detail and bead counts before choosing a design.

[中文](README.md) · **English**

The repository and installation command retain the name `make-pet-bead-patterns`; the skill is not limited to pets.

## How it works

1. **Choose a size.** Set an exact grid, or create several versions from the same image.
2. **Prepare the image.** Use Codex to select a clear reference, refine the composition and isolate the subject on a flat white background.
3. **Generate the pattern.** The script samples the image onto a grid, simplifies colors, matches them to the MARD palette and counts the beads.
4. **Review the result.** Check the silhouette, key colors and defining details before building.

The default palette is MARD 5 mm. Near-white regions connected to the canvas edge become empty cells; enclosed white details are generally retained. White parts of the subject that connect to the background can also be removed, so review the preview carefully.

## Use with Codex

Ask Codex's `skill-installer` to install this directory:

```text
https://github.com/ElliottYip/make-pet-bead-patterns/tree/main/skills/make-pet-bead-patterns
```

Alternatively, clone the repository and copy the skill into your local skills folder:

```bash
git clone https://github.com/ElliottYip/make-pet-bead-patterns.git
cd make-pet-bead-patterns
mkdir -p ~/.codex/skills
cp -R skills/make-pet-bead-patterns ~/.codex/skills/
```

Attach a reference image and try:

```text
Use $make-pet-bead-patterns to create 20×20 and 30×30 versions of this image.
Preserve the silhouette, key colors and defining details. Include numbered charts, MARD color-code
charts, previews and bead-count tables.
```

The skill asks for a size if you have not supplied one. It works with JPG, PNG and other supported image formats; HEIC requires conversion first. Preparing complex backgrounds depends on the image-editing tools available in Codex. The converter itself does not perform AI background removal.

## Outputs

Each size produces four files. Filename suffixes remain in Chinese when running the bundled converter:

| File | Purpose |
| --- | --- |
| `name_数字编号图纸.png` | Numbered cells with a matching legend |
| `name_MARD色号图纸.png` | A chart labeled with MARD color codes |
| `name_成品预览.png` | A bead-style preview of the design |
| `name_MARD用量表.csv` | Color codes, names, RGB values and bead counts |

Cell numbers refer to the chart legend; MARD codes identify palette colors. The CSV lists quantities by color and a total count.

## Run the converter

Requires Python 3.9+ and Pillow. Run these commands from the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r skills/make-pet-bead-patterns/requirements.txt

python skills/make-pet-bead-patterns/scripts/make_bead_pattern.py \
  --source subject-white-background.png \
  --output-dir output/20x20 \
  --name my-design-20x20 \
  --size 20x20
```

Start with a clear PNG or JPG on a **flat white background**. Composite transparent images onto white before running the script; it does not handle alpha compositing automatically. HEIC images can be converted to PNG with `heif-convert` from `libheif`.

### Create multiple sizes

The converter handles one size per run. Use a separate name and output directory for each version:

```bash
for size in 15x15 20x20 25x25 30x30; do
  python skills/make-pet-bead-patterns/scripts/make_bead_pattern.py \
    --source subject-white-background.png \
    --output-dir "output/$size" \
    --name "my-design-$size" \
    --size "$size"
done
```

| Argument | Purpose |
| --- | --- |
| `--source` | A prepared image on a white background |
| `--output-dir` | Destination folder |
| `--name` | Output filename prefix |
| `--size 20x20` | Exactly 20 columns × 20 rows; `×` and `*` are also accepted—quote values containing `*` |
| `--size 56` | 56 columns, with height calculated from the source aspect ratio |
| `--colors 7` | Maximum colors during quantization; the final palette may contain fewer codes |
| `--palette path.csv` | A palette file in the supported CSV format |

Explicit dimensions support 5–200 cells per axis; a single width supports 5–200 columns. Fixed aspect ratios may crop the source image, so prepare the composition accordingly. See the [size and color guide](skills/make-pet-bead-patterns/references/size-guide.md) for recommendations.

## Development and verification

- [`make_bead_pattern.py`](skills/make-pet-bead-patterns/scripts/make_bead_pattern.py) parses arguments, loads inputs and calls the conversion and export modules.
- [`bead_pattern.py`](skills/make-pet-bead-patterns/scripts/bead_pattern.py) detects backgrounds and matches colors to produce a grid.
- [`bead_pattern_export.py`](skills/make-pet-bead-patterns/scripts/bead_pattern_export.py) renders the grid and writes the charts, preview and CSV.
- [`tests/`](tests/) exercises the real CLI with generated images. The tests require no model or service account.

Run this command from the repository root. GitHub Actions runs the same command on pull requests and `main`.

```bash
python -m unittest discover -s tests -v
```

## Practical notes

- Small grids favor silhouettes and distinctive features. Larger grids retain more detail in textures, small lettering and facial features.
- Color matching uses RGB data. Screen colors and physical beads may differ; check the color codes and bead series before ordering.
- The converter processes images locally. Image preparation in Codex may use online services, depending on the tools selected.
- This repository contains no private photos or customer patterns. Bundled font paths primarily target macOS; other systems may need font adjustments to render Chinese labels correctly.

## License

The code and skill are available under the [MIT License](LICENSE). The MARD palette comes from `maxcleme/beadcolors`. See the [data attribution](skills/make-pet-bead-patterns/references/third-party.md) and retain its [original license](skills/make-pet-bead-patterns/references/beadcolors-LICENSE.txt) when redistributing it.
