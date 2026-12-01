"""Replace the product title and barcode in the DIVCHI sticker master."""

import argparse
import csv
import os
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent
LOCAL_LIBS = ROOT / ".barcode-libs"
if LOCAL_LIBS.is_dir():
    sys.path.insert(0, str(LOCAL_LIBS))

# Codex's bundled Windows runtime ships the Visual C++ DLLs alongside Node.
BUNDLED_DLLS = Path(sys.executable).resolve().parent.parent / "node" / "bin"
if os.name == "nt" and (BUNDLED_DLLS / "msvcp140.dll").is_file():
    dll_directory = os.add_dll_directory(str(BUNDLED_DLLS))

import pymupdf
import zxingcpp
from PIL import Image, ImageChops, ImageDraw
from reportlab.graphics.barcode.eanbc import Ean13BarcodeWidget
from reportlab.graphics.shapes import Drawing, Rect


def validate_ean(ean):
    if not re.fullmatch(r"[0-9]{13}", ean):
        raise ValueError("EAN-13 must contain exactly 13 ASCII digits.")
    total = sum(int(digit) * (1 + 2 * (index % 2))
                for index, digit in enumerate(ean[:12]))
    expected = -total % 10
    if int(ean[-1]) != expected:
        raise ValueError(f"Invalid EAN-13 checksum. Expected final digit {expected}.")


def barcode_pdf(ean):
    barcode = Ean13BarcodeWidget(ean[:12], quiet=True)
    x0, y0, x1, y1 = barcode.getBounds()
    drawing = Drawing(x1 - x0, y1 - y0, transform=(1, 0, 0, 1, -x0, -y0))
    bars_and_digits = barcode.draw()
    # Match the reference: guard bars extend 3.5 modules below the data bars.
    guard_trim = barcode.fontSize * 1.2 - 3.5 * barcode.barWidth
    for shape in bars_and_digits.contents:
        if isinstance(shape, Rect) and shape.fillColor is not None and shape.y == barcode.y:
            shape.y += guard_trim
            shape.height -= guard_trim
    drawing.add(bars_and_digits)
    return drawing.asString("pdf")


def render(page, matrix, clip=None):
    pixmap = page.get_pixmap(matrix=matrix, clip=clip, alpha=False)
    return Image.frombytes("RGB", (pixmap.width, pixmap.height), pixmap.samples)


def verify(master_page, result, product, ean, name_area, barcode_area):
    with pymupdf.open(stream=result, filetype="pdf") as document:
        page = document[0]
        if page.rect != master_page.rect or page.cropbox != master_page.cropbox:
            raise ValueError("Verification failed: page dimensions changed.")
        # Arial maps hyphen-minus and soft hyphen to the same visible glyph.
        extracted = page.get_textbox(name_area).strip()
        if extracted.replace("\u00ad", "-") != product.replace("\u00ad", "-"):
            raise ValueError("Verification failed: product name was clipped or rendered incorrectly.")
        matrix = pymupdf.Matrix(1.5, 1.5)
        # Decode both the barcode field and the complete rendered sticker.
        finished = render(page, matrix)
        for image in (render(page, matrix, barcode_area), finished):
            decoded = zxingcpp.read_barcode(image, formats=zxingcpp.BarcodeFormat.EAN13)
            if decoded is None or decoded.text != ean:
                raise ValueError(f"Verification failed: the rendered barcode did not decode to {ean}.")

        difference = ImageChops.difference(render(master_page, matrix), finished)
        mask = ImageDraw.Draw(difference)
        for area in (name_area, barcode_area):
            bounds = (area * matrix).irect
            mask.rectangle((bounds.x0, bounds.y0, bounds.x1 - 1, bounds.y1 - 1), fill=0)
        if difference.getbbox():
            raise ValueError("Verification failed: pixels changed outside the two fields.")


def generate(product, ean, *, revised=False):
    validate_ean(ean)
    if not product.strip() or any(ord(character) < 32 for character in product):
        raise ValueError("The product name must be a nonempty single line.")
    filename = re.sub(r'[<>:"/\\|?*]', "_", product).rstrip(" .")
    if not filename or re.fullmatch(r"(?i:CON|PRN|AUX|NUL|COM[1-9¹²³]|LPT[1-9¹²³])",
                                    filename.partition(".")[0].rstrip()):
        filename = "_" + filename
    suffix = " - revised" if revised else ""
    output = ROOT / "Output" / f"{filename}{suffix}.pdf"
    if output.exists():
        raise FileExistsError(f"Output already exists: {output}")

    master = (ROOT / "sticker template.pdf").read_bytes()
    with (pymupdf.open(stream=master, filetype="pdf") as source,
          pymupdf.open(stream=master, filetype="pdf") as document,
          pymupdf.open(stream=barcode_pdf(ean), filetype="pdf") as barcode):
        page = document[0]
        if len(document) != 1 or page.rotation or abs(page.rect.width / page.rect.height - 1618.08 / 990) > .001:
            raise ValueError("Unexpected page geometry for the DIVCHI sticker master.")
        # Coordinates are measured against an 800 × 490 preview of the master.
        scale = page.rect.width / 800
        name_area = pymupdf.Rect(42, 215, 758, 282) * scale
        barcode_area = pymupdf.Rect(435, 287, 760, 463) * scale
        font_file = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts" / "arialbd.ttf"
        font = pymupdf.Font(fontfile=str(font_file))
        if any(not font.has_glyph(ord(character)) for character in product):
            raise ValueError("The sticker font does not support every character in the product name.")
        width_at_one_point = font.text_length(product, fontsize=1)
        size = min(48 * scale, (name_area.width - 8 * scale) / width_at_one_point)
        if size < 15 * scale:
            raise ValueError("The product name is too long to fit legibly on one line.")
        # The old title and barcode are baked into raster artwork. Mask just
        # their fields so neighboring artwork and the page geometry survive.
        for area in (name_area, barcode_area):
            page.draw_rect(area, color=None, fill=(1, 1, 1))
        page.insert_font(fontname="StickerArialBold", fontfile=str(font_file))
        title_x = (page.rect.width - width_at_one_point * size) / 2
        page.insert_text(pymupdf.Point(title_x, 261 * scale), product,
                         fontname="StickerArialBold", fontsize=size, color=(0, 0, 0))
        page.show_pdf_page(barcode_area, barcode, 0, keep_proportion=True)
        result = document.tobytes(garbage=4, deflate=True)
        verify(source[0], result, product, ean, name_area, barcode_area)

    output.parent.mkdir(exist_ok=True)
    # Exclusive creation also protects against another run writing the same filename.
    with output.open("xb") as file:
        file.write(result)
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("product", nargs="?", help="Product name, quoted if it contains spaces")
    parser.add_argument("ean", nargs="?", help="Complete 13-digit EAN")
    parser.add_argument("--csv", type=Path, help="Bulk input with product and ean column headers")
    args = parser.parse_args()
    if args.csv is not None:
        if args.product is not None or args.ean is not None:
            parser.error("Use --csv or a product and EAN pair.")
        failures = False
        try:
            with args.csv.open(encoding="utf-8-sig", newline="") as file:
                rows = csv.DictReader(file)
                if not {"product", "ean"}.issubset(rows.fieldnames or []):
                    raise ValueError("CSV must have product and ean column headers.")
                for row in rows:
                    try:
                        output = generate(row["product"] or "", row["ean"] or "")
                        print(f"Verified EAN-13 {row['ean']}. Saved {output}")
                    except (OSError, ValueError) as exc:
                        print(f"CSV line {rows.line_num}: {exc}", file=sys.stderr)
                        failures = True
        except (OSError, ValueError, csv.Error) as exc:
            parser.exit(1, f"{exc}\n")
        if failures:
            parser.exit(1)
        return
    if args.product is None or args.ean is None:
        parser.error("Supply a product and EAN pair or use --csv.")
    try:
        output = generate(args.product, args.ean)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"{exc}\n")
    print(f"Verified EAN-13 {args.ean}. Saved {output}")


if __name__ == "__main__":
    main()
