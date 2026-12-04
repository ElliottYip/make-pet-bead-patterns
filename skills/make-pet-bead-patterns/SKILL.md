---
name: make-pet-bead-patterns
description: Convert photos, illustrations, characters, objects, flowers, pets, portraits, and simple graphic designs (including HEIC, JPG, and PNG) into practical fuse-bead/perler patterns with blank backgrounds, numeric cell labels, MARD color codes, bead-count tables, and bead-style previews. Use whenever the user asks to make 拼豆图纸, fuse-bead patterns, Perler/Hama-style charts, color-by-number pixel art, multiple size variants, or numbered bead templates from reference images.
---

# Bead Pattern Maker

**Workflow snapshot** 2026-12-03 America/Los_Angeles (`d6085bf`). The converter uses local Python and Pillow. Optional image preparation uses the host model, whose live-test date is unrecorded.

Create buildable bead patterns that preserve the defining features of the reference image. Pets are one supported subject, not a restriction. Keep the existing `make-pet-bead-patterns` identifier for installation compatibility.

## Required size gate

Do not infer a size when the user has not supplied one. Before processing images, ask exactly one concise question:

> 请告诉我需要的拼板尺寸，可多选，例如 15×15、20×20、25×25、30×30。

Accept ×, x, or *. Treat 15×15 as exact rows and columns. If the user provides centimeters instead, ask for bead diameter or confirm the converted grid. Default to 5 mm beads only when the user does not specify a diameter.

Read references/size-guide.md when recommending dimensions or color limits.

## Defaults

- Use MARD 5 mm colors from assets/mard.csv.
- Treat the exterior pure-white background as empty cells; do not place background beads.
- Keep white subject details as actual white/cream beads where the converter permits. Inspect edge-connected white regions, which may be mistaken for background.
- Produce a numeric chart by default. Also produce the MARD-code chart, bead-style preview, and CSV usage table.
- Use Chinese filenames and headings when the user communicates in Chinese.

## Workflow

1. Inspect every source image. For HEIC, convert a working copy with heif-convert; never overwrite the original.
2. Identify the intended subject and which parts the user wants to retain. Group references by subject. Compare distinguishing features appropriate to the image: facial features for portraits and pets, silhouette and colors for characters, shape and texture for objects, or layout and lettering for graphic designs.
3. If more designs are requested than there are distinct references, use meaningfully different crops or compositions. Preserve the intended subject and do not merely recolor one pattern.
4. Select references with clear contours, readable details, enough resolution, and limited occlusion. For small grids, prioritize a simple composition and recognizable silhouette.
5. Create a clean source image:
   - If the photo already has a clean background, use it directly.
   - Otherwise use the built-in image generation/editing workflow after viewing the local image.
   - Request a perfectly flat #FFFFFF background.
   - Preserve the subject’s identity, silhouette, composition, main colors, proportions, and any user-specified details.
   - Remove only background elements outside the intended design. People, animals, furniture, accessories, and text may themselves be the subject; do not remove them by category. If it is unclear what belongs in the design, clarify before editing.
   - The converter treats edge-connected near-white areas as empty cells. If the user wants a filled white background or edge-connected white details retained, explain this limitation before promising the result.
   - Do not ask the model to create pixel art; pixelation must remain deterministic.
6. For multiple exact square sizes, reuse the same approved clean source and run the converter once per size.
7. Visually inspect every preview and at least one numbered chart per size. Confirm:
   - exact requested grid dimensions;
   - the silhouette, distinguishing details, colors, and any intended lettering remain readable at the chosen size;
   - the outside background is empty;
   - white subject details have not become unintended holes;
   - cell numbers map correctly to the legend;
   - the legend is not clipped;
   - bead counts equal the number of filled cells.
8. Package outputs by size and provide a ZIP plus a contact-sheet overview when producing multiple variants.

## Run the converter

The bundled script requires Pillow (`python -m pip install -r requirements.txt` from this skill directory) and a clean white-background source:

    python scripts/make_bead_pattern.py \
      --source /absolute/path/subject-white-background.png \
      --output-dir /absolute/path/outputs \
      --name "图案_20x20" \
      --size 20x20

Use --size 30×30 for an exact square or --size 56 to preserve the source aspect ratio at 56 columns. Override automatic color selection only when necessary:

    python scripts/make_bead_pattern.py ... --size 25x25 --colors 7

The script writes:

- name_MARD色号图纸.png
- name_数字编号图纸.png
- name_成品预览.png
- name_MARD用量表.csv

## White-background edit prompt

Use this structure and customize the subject-specific invariants:

    Use case: precise-object-edit
    Primary request: Remove only the unwanted background and isolate the intended subject on a perfectly flat pure white #FFFFFF background.
    Subject invariants: preserve the silhouette, layout, colors, proportions, identifying features, and all details the user wants to retain from the reference.
    Composition: center the intended design with all important silhouette features visible and a modest white margin.
    Constraints: background must contain no added shadow, gradient, or texture. Do not remove objects or text that belong to the intended design.
    Avoid: subject substitution, altered proportions, changed lettering or markings, unwanted stylization, and added watermarks.

## Quality priorities

Prioritize recognition over smooth gradients. At small sizes, simplify texture before sacrificing the silhouette and defining features. Portraits and pets need readable faces; objects and characters need clear shapes; lettering may require a larger grid. Prefer contiguous color regions and avoid isolated one-bead noise.

