import csv
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageDraw


SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "skills" / "make-pet-bead-patterns" / "scripts" / "make_bead_pattern.py"
)


class ConverterCliTests(unittest.TestCase):
    def run_converter(self, source, output, size):
        return subprocess.run(
            [sys.executable, str(SCRIPT), "--source", str(source), "--output-dir", str(output),
             "--name", "sample", "--size", size],
            check=False,
            capture_output=True,
            text=True,
        )

    def test_writes_three_images_and_counted_usage(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "input.png"
            output = Path(tmp) / "output"
            image = Image.new("RGB", (50, 50), "white")
            ImageDraw.Draw(image).rectangle((10, 10, 39, 39), fill="red")
            image.save(source)

            run = self.run_converter(source, output, "5x5")

            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertEqual({file.name for file in output.iterdir()}, {
                "sample_MARD色号图纸.png", "sample_数字编号图纸.png",
                "sample_成品预览.png", "sample_MARD用量表.csv",
            })
            with Image.open(output / "sample_成品预览.png") as preview:
                self.assertEqual(preview.size, (110, 110))
                self.assertEqual(preview.getpixel((0, 0)), (255, 255, 255))
                self.assertNotEqual(preview.getpixel((45, 45)), (255, 255, 255))
            with (output / "sample_MARD用量表.csv").open(encoding="utf-8-sig", newline="") as usage:
                rows = list(csv.reader(usage))
            self.assertEqual(len(rows), 3)
            self.assertEqual(rows[1][-1], "9")
            self.assertEqual(rows[-1], ["合计", "", "", "9"])

    def test_rejects_zero_derived_height_without_partial_outputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "wide.png"
            output = Path(tmp) / "output"
            Image.new("RGB", (100, 1), "red").save(source)

            run = self.run_converter(source, output, "5")

            self.assertEqual(run.returncode, 2, run.stderr)
            self.assertIn("推算高度", run.stderr)
            self.assertFalse(output.exists())


if __name__ == "__main__":
    unittest.main()
