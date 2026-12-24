import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import matplotlib as mpl
from matplotlib.figure import Figure

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from check_export_size import check_export_size
from figure_style import export_figure


class ExportSizeTests(unittest.TestCase):
    def test_requested_canvas_survives_caller_style(self):
        with tempfile.TemporaryDirectory() as directory:
            for index, bbox in enumerate((None, "tight")):
                with self.subTest(bbox=bbox), mpl.rc_context({"savefig.bbox": bbox}):
                    fig = Figure()
                    ax = fig.add_axes([0.35, 0.30, 0.30, 0.40])
                    ax.plot([0, 1], [0, 1])
                    ax.set_axis_off()
                    stem = Path(directory) / f"figure-{index}"
                    paths = export_figure(fig, stem, width_mm=101.6, height_mm=50.8, dpi=300)
                    self.assertEqual([p.suffix for p in paths], [".pdf", ".svg", ".png"])
                    self.assertEqual(mpl.rcParams["savefig.bbox"], bbox)
                    sizes = check_export_size(stem, 101.6, 50.8, 300)
                    self.assertEqual(sizes["PNG (px)"], (1200, 600))
                    self.assertEqual(sizes["PDF MediaBox (pt)"], (288, 144))
                    self.assertEqual(sizes["PDF CropBox (pt)"], (288, 144))
                    self.assertEqual(sizes["SVG size (pt)"], (288, 144))
                    self.assertEqual(sizes["SVG viewBox"], (0, 0, 288, 144))

                    fig.savefig(paths[2], dpi=300, bbox_inches="tight")
                    with self.assertRaisesRegex(ValueError, "PNG"):
                        check_export_size(stem, 101.6, 50.8, 300)

    def test_failed_save_restores_caller_style(self):
        fig = Figure()
        with tempfile.TemporaryDirectory() as directory, mpl.rc_context({"savefig.bbox": "tight"}):
            with patch.object(fig, "savefig", side_effect=OSError("disk full")):
                with self.assertRaises(OSError):
                    export_figure(fig, Path(directory) / "figure")
            self.assertEqual(mpl.rcParams["savefig.bbox"], "tight")


if __name__ == "__main__":
    unittest.main()
