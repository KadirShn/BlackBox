"""Render the App Store screenshots from raw iPhone simulator captures.

Usage: python scripts/make-app-store-screens.py <raw-dir>
<raw-dir> holds en/ and tr/ folders with the PNGs taken by the iOS screenshot workflow
(branch ci/ios-screenshots). Output goes to store/app-store/<size>/<lang>/ as RGB PNGs,
because App Store Connect refuses screenshots with an alpha channel. Needs Pillow.
"""

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

BACKGROUND = "#070B12"
TEXT = "#F4F7FA"
ACCENT = "#55F2D0"
BORDER = "#29404E"
FONT = "C:/Windows/Fonts/seguibl.ttf"
SIZES = {"6.9": (1320, 2868), "6.3": (1206, 2622)}

SHOTS = [
    ("01-home", "Solve digital", "mystery cases", "Dijital izlerle", "vaka çöz"),
    ("04-desk", "Read the logs,", "messages and sensors", "Kayıtları, mesajları", "ve sensörleri oku"),
    ("05-timeline", "Put the events", "back in order", "Olayları doğru", "sıraya diz"),
    ("06-report", "Pick a theory,", "prove it with evidence", "Hipotezini seç,", "delille kanıtla"),
    ("07-result", "Close the case,", "collect the stars", "Dosyayı kapat,", "yıldızları topla"),
    ("02-cases", "New files open", "as you investigate", "İnceledikçe", "yeni dosyalar açılır"),
]


def fit_font(draw, lines, width):
    size = 112
    while size > 60:
        font = ImageFont.truetype(FONT, size)
        if all(draw.textlength(line, font=font) <= width for line in lines):
            break
        size -= 2
    return font


def render(raw: Path, lines) -> Image.Image:
    width, height = SIZES["6.9"]
    canvas = Image.new("RGB", (width, height), BACKGROUND)
    glow = Image.new("L", (width, height), 0)
    ImageDraw.Draw(glow).ellipse((-100, 250, width + 100, 1500), fill=70)
    glow = glow.filter(ImageFilter.GaussianBlur(260))
    canvas.paste(Image.new("RGB", (width, height), "#123C3A"), mask=glow)

    draw = ImageDraw.Draw(canvas)
    font = fit_font(draw, lines, width - 120)
    for index, (line, color) in enumerate(zip(lines, (TEXT, ACCENT))):
        draw.text((width / 2, 260 + index * 136), line, font=font, fill=color, anchor="ms")

    shot = Image.open(raw).convert("RGB")
    phone_width = 1060
    phone_height = round(shot.height * phone_width / shot.width)
    shot = shot.resize((phone_width, phone_height), Image.LANCZOS)
    left, top, radius, edge = (width - phone_width) // 2, 500, 130, 14
    scale = 3
    frame = Image.new("L", ((phone_width + 2 * edge) * scale, (phone_height + 2 * edge) * scale), 0)
    ImageDraw.Draw(frame).rounded_rectangle(
        (0, 0, frame.width - 1, frame.height - 1), (radius + edge) * scale, fill=255
    )
    frame = frame.resize((phone_width + 2 * edge, phone_height + 2 * edge), Image.LANCZOS)
    canvas.paste(Image.new("RGB", frame.size, BORDER), (left - edge, top - edge), frame)
    mask = Image.new("L", (phone_width * scale, phone_height * scale), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        (0, 0, mask.width - 1, mask.height - 1), radius * scale, fill=255
    )
    canvas.paste(shot, (left, top), mask.resize(shot.size, Image.LANCZOS))
    return canvas


def main() -> None:
    raw_dir = Path(sys.argv[1])
    out_dir = Path(__file__).resolve().parent.parent / "store" / "app-store"
    for lang, offset in (("en", 1), ("tr", 3)):
        for number, shot in enumerate(SHOTS, 1):
            image = render(raw_dir / lang / f"{shot[0]}.png", shot[offset : offset + 2])
            for size, dimensions in SIZES.items():
                target = out_dir / size / lang / f"{number:02d}-{shot[0][3:]}.png"
                target.parent.mkdir(parents=True, exist_ok=True)
                image.resize(dimensions, Image.LANCZOS).save(target, optimize=True)
                print("wrote", target.relative_to(out_dir.parent.parent))


if __name__ == "__main__":
    main()
