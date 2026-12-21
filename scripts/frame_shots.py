"""Put the raw captures inside a browser window or a phone.

    python scripts/frame_shots.py

Raw captures come from scripts/screenshots.py (/tmp/shots-raw); the framed
results go to docs/screenshots/. A capture named *-mobile.png gets a phone, the
rest get a browser window with the page's address in the bar.
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

RAW = Path("/tmp/shots-raw")
OUT = Path(__file__).resolve().parent.parent / "docs" / "screenshots"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

PAPER = (247, 245, 240)
INK = (20, 19, 15)
LINE = (224, 218, 205)
CHROME = (242, 239, 233)
MUTED = (111, 106, 94)


def rounded(size, radius, fill, outline=None, width=1):
    layer = Image.new("RGBA", size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).rounded_rectangle(
        (0, 0, size[0] - 1, size[1] - 1), radius=radius, fill=fill, outline=outline, width=width
    )
    return layer


def browser(shot: Image.Image, address: str) -> Image.Image:
    pad, bar, radius = 28, 54, 16
    width = shot.width + pad * 2
    height = shot.height + bar + pad * 2
    canvas = Image.new("RGB", (width, height), PAPER)

    window = rounded((width - pad * 2, height - pad * 2), radius, (255, 255, 255), LINE, 1)
    canvas.paste(window, (pad, pad), window)

    chrome = rounded((width - pad * 2, bar), radius, CHROME)
    mask = Image.new("L", (width - pad * 2, bar), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, width - pad * 2, bar * 2), radius=radius, fill=255)
    canvas.paste(chrome, (pad, pad), mask)

    draw = ImageDraw.Draw(canvas)
    for index, colour in enumerate(((255, 95, 87), (254, 188, 46), (40, 200, 64))):
        cx = pad + 26 + index * 24
        draw.ellipse((cx - 7, pad + bar // 2 - 7, cx + 7, pad + bar // 2 + 7), fill=colour)

    pill_x = pad + 120
    pill_w = width - pad * 2 - 150
    draw.rounded_rectangle(
        (pill_x, pad + 12, pill_x + pill_w, pad + bar - 12), radius=8, fill=(255, 255, 255), outline=LINE
    )
    font = ImageFont.truetype(FONT, 17)
    draw.text((pill_x + 16, pad + bar // 2 - 9), address, font=font, fill=MUTED)

    canvas.paste(shot, (pad, pad + bar))
    draw.line((pad, pad + bar, width - pad, pad + bar), fill=LINE)
    return canvas


def phone(shot: Image.Image) -> Image.Image:
    pad, bezel, top, bottom = 40, 18, 78, 52
    width = shot.width + bezel * 2 + pad * 2
    height = shot.height + top + bottom + pad * 2
    canvas = Image.new("RGB", (width, height), PAPER)

    body = rounded((width - pad * 2, height - pad * 2), 62, INK)
    canvas.paste(body, (pad, pad), body)

    canvas.paste(shot, (pad + bezel, pad + top))

    draw = ImageDraw.Draw(canvas)
    notch_w = 150
    draw.rounded_rectangle(
        ((width - notch_w) // 2, pad + 26, (width + notch_w) // 2, pad + 26 + 34), radius=17, fill=(0, 0, 0)
    )
    draw.rounded_rectangle(
        (width // 2 - 60, height - pad - 30, width // 2 + 60, height - pad - 22), radius=4, fill=(90, 88, 82)
    )
    return canvas


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for path in sorted(RAW.glob("*.png")):
        url_file = path.with_suffix(".url")
        address = url_file.read_text().strip() if url_file.exists() else "kayan.store"
        shot = Image.open(path).convert("RGB")
        framed = phone(shot) if path.stem.endswith("mobile") else browser(shot, address)
        framed.save(OUT / f"{path.stem}.png", optimize=True)
        print("framed", path.stem, framed.size)


if __name__ == "__main__":
    main()
