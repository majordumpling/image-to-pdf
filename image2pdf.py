#!/usr/bin/env python3
"""Convert a JPG, JPEG or PNG image to a single-page PDF.
"""

import argparse
import sys
from pathlib import Path

from PIL import Image, ImageOps

SUPPORTED = {".jpg", ".jpeg", ".png"}


def convert(source: Path, target: Path) -> None:
    """Write the image at `source` to a PDF at `target`."""
    with Image.open(source, formats=("JPEG", "PNG")) as original:
        dpi = original.info.get("dpi", (0, 0))[0]
        image = ImageOps.exif_transpose(original)  # honour camera rotation

        if image.mode.startswith("I"):  # scale 16-bit down to 8-bit, else it clips to white
            image = image.convert("I").point(lambda v: v * (1 / 256)).convert("L")

        if image.has_transparency_data:  # flatten onto white
            rgba = image.convert("RGBA")
            image = Image.new("RGB", rgba.size, "white")
            image.paste(rgba, mask=rgba.getchannel("A"))
        elif image.mode not in ("1", "L", "RGB", "CMYK"):
            image = image.convert("RGB")

        # Page size follows the image DPI; fall back to 96 if missing or invalid.
        image.save(target, "PDF", resolution=float(dpi) if dpi > 1 else 96.0, quality=95)


def main() -> int:
    parser = argparse.ArgumentParser(description="Convert a JPG/JPEG/PNG image to PDF.")
    parser.add_argument("input", type=Path, help="source image")
    parser.add_argument("-o", "--output", type=Path, help="output PDF (default: input name with .pdf)")
    parser.add_argument("-f", "--force", action="store_true", help="overwrite an existing output file")
    args = parser.parse_args()

    source: Path = args.input
    target: Path = args.output or source.with_suffix(".pdf")

    if source.suffix.lower() not in SUPPORTED:
        parser.error(f"unsupported file type '{source.suffix}' (expected jpg, jpeg or png)")
    if not source.is_file():
        parser.error(f"file not found: {source}")
    if target.suffix.lower() != ".pdf":
        parser.error(f"output must end in .pdf: {target}")
    if target.exists() and not args.force:
        parser.error(f"{target} already exists (use --force to overwrite)")

    try:
        convert(source, target)
    except (OSError, ValueError, Image.DecompressionBombError) as exc:
        print(f"error: could not convert {source}: {exc}", file=sys.stderr)
        return 1

    print(target)
    return 0


if __name__ == "__main__":
    sys.exit(main())