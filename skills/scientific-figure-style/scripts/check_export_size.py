"""Read back the physical canvas of one Matplotlib PDF/SVG/PNG export."""
import argparse
import math
from pathlib import Path
from xml.etree import ElementTree

from PIL import Image
from pypdf import PdfReader


def check_export_size(stem, width_mm, height_mm, dpi):
    if not all(math.isfinite(n) and n > 0 for n in (width_mm, height_mm, dpi)):
        raise ValueError("Canvas dimensions and dpi must be finite and positive")

    inches = (width_mm / 25.4, height_mm / 25.4)
    points = tuple(n * 72 for n in inches)
    pixels = tuple(round(n * dpi, 8) for n in inches)
    with Image.open(f"{stem}.png") as png:
        png_size = png.size
    with Path(f"{stem}.pdf").open("rb") as stream:
        page = PdfReader(stream).pages[0]
        boxes = {
            "PDF MediaBox (pt)": (float(page.mediabox.width), float(page.mediabox.height)),
            "PDF CropBox (pt)": (float(page.cropbox.width), float(page.cropbox.height)),
        }
    svg = ElementTree.parse(f"{stem}.svg").getroot()
    dimensions = [svg.attrib[axis] for axis in ("width", "height")]
    if not all(value.endswith("pt") for value in dimensions):
        raise ValueError("Expected Matplotlib SVG width and height in pt")
    boxes["SVG size (pt)"] = tuple(float(value[:-2]) for value in dimensions)
    viewbox = tuple(float(value) for value in svg.attrib["viewBox"].replace(",", " ").split())

    errors = []
    # Physical sizes between pixels can round either way. Integral targets are exact.
    if any(not math.floor(n) <= actual <= math.ceil(n) for actual, n in zip(png_size, pixels)):
        errors.append(f"PNG: {png_size} px, expected {pixels} px")
    for label, actual in boxes.items():
        if any(not math.isclose(a, b, abs_tol=1e-5, rel_tol=0) for a, b in zip(actual, points)):
            errors.append(f"{label}: {actual}, expected {points}")
    expected_viewbox = (0, 0, *points)
    if len(viewbox) != 4 or any(not math.isclose(a, b, abs_tol=1e-5, rel_tol=0)
                                for a, b in zip(viewbox, expected_viewbox)):
        errors.append(f"SVG viewBox: {viewbox}, expected {expected_viewbox}")
    if errors:
        raise ValueError("\n".join(errors))
    return {"PNG (px)": png_size, **boxes, "SVG viewBox": viewbox}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stem", help="path before .pdf/.svg/.png")
    parser.add_argument("--width-mm", type=float, required=True)
    parser.add_argument("--height-mm", type=float, required=True)
    parser.add_argument("--dpi", type=float, required=True)
    args = parser.parse_args()
    try:
        sizes = check_export_size(args.stem, args.width_mm, args.height_mm, args.dpi)
    except (OSError, ValueError, KeyError, ElementTree.ParseError) as exc:
        parser.exit(1, f"{exc}\n")
    for label, size in sizes.items():
        print(f"{label}: {size}")
