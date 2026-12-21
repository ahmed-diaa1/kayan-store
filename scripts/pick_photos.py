"""Download Pexels candidates and lay them out for review.

    python scripts/pick_photos.py fetch    # four candidates per product
    python scripts/pick_photos.py sheets   # contact sheets in /tmp/cand2
    python scripts/pick_photos.py build    # apply docs/photo-selection.json

Photos come from Pexels and are used under the Pexels License: free for
commercial and non-commercial use, no attribution required. CREDITS.md lists
every file with the page it came from anyway.
"""

import json
import re
import sys
import urllib.request
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.catalogue import PRODUCTS  # noqa: E402

CAND = Path("/tmp/cand2")
POOL = Path("/tmp/pexels-candidates.json")
SELECTION = ROOT / "docs" / "photo-selection.json"
OUT = ROOT / "app" / "static" / "img" / "products"
CREDITS = ROOT / "CREDITS.md"
UA = "Mozilla/5.0 (kayan-store-demo)"

QUERY = {
    "halo-over-ear-headphones": "over ear headphones",
    "pebble-wireless-earbuds": "wireless earbuds",
    "monolith-bookshelf-speaker": "bluetooth speaker",
    "riff-portable-speaker": "portable speaker",
    "studio-turntable": "turntable",
    "desk-condenser-microphone": "microphone",
    "slate-mechanical-keyboard": "mechanical keyboard",
    "glide-ergonomic-mouse": "computer mouse",
    "arc-monitor-stand": "monitor riser",
    "ledger-desk-mat": "desk mat",
    "column-laptop-riser": "laptop stand",
    "wire-desk-organiser": "pen holder",
    "lumen-desk-lamp": "desk lamp",
    "halo-pendant-light": "pendant light",
    "ember-table-lamp": "table lamp",
    "beam-floor-lamp": "floor lamp",
    "drift-lounge-chair": "lounge chair",
    "terra-mug-set": "coffee mug",
    "kiln-ceramic-vase": "ceramic vase",
    "fold-throw-blanket": "wool blanket",
    "grid-wall-clock": "wall clock",
    "field-canvas-backpack": "canvas backpack",
    "meridian-steel-watch": "wristwatch",
    "pocket-notebook-set": "notebook",
    "ridge-leather-wallet": "leather wallet",
}

BAD = ("person", "woman", "man ", "people", "girl", "boy", "hand", "room", "street",
       "city", "building", "wedding", "baby", "child", "car ", "food", "meal")
STOP = {"with", "from", "that", "this", "your"}


def score(alt: str, query: str) -> int:
    low = alt.lower()
    words = [w for w in re.split(r"\W+", query.lower()) if len(w) > 2 and w not in STOP]
    total = sum(3 for w in words if w in low)
    total -= sum(4 for b in BAD if b in low)
    if not any(w in low for w in words):
        total -= 6
    return total


def download(url: str, target: Path) -> bool:
    sized = f"{url}?auto=compress&cs=tinysrgb&w=1100&h=1100&fit=crop"
    req = urllib.request.Request(sized, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=45) as response:
            target.write_bytes(response.read())
        return True
    except Exception as exc:
        print("download failed", url, exc)
        return False


def fetch(only=None) -> None:
    CAND.mkdir(parents=True, exist_ok=True)
    pool = json.loads(POOL.read_text())
    index_path = CAND / "index.json"
    index = json.loads(index_path.read_text()) if (only and index_path.exists()) else {}
    for product in PRODUCTS:
        if only and product["slug"] not in only:
            continue
        query = QUERY[product["slug"]]
        entries = sorted(pool.get(query, []), key=lambda e: score(e["alt"], query), reverse=True)
        index[product["slug"]] = []
        for number, entry in enumerate(entries[:4], start=1):
            name = f"{product['slug']}__{number}.jpg"
            if download(entry["url"], CAND / name):
                index[product["slug"]].append({**entry, "file": name, "query": query})
        print(f"{product['slug']}: {len(index[product['slug']])} from '{query}' "
              f"({', '.join(e['alt'][:28] for e in index[product['slug']][:2])})")
    index_path.write_text(json.dumps(index, indent=1), encoding="utf-8")


def sheets() -> None:
    index = json.loads((CAND / "index.json").read_text())
    slugs = list(index)
    tile, pad, cols, per_sheet = 230, 18, 4, 5
    for start in range(0, len(slugs), per_sheet):
        chunk = slugs[start:start + per_sheet]
        sheet = Image.new("RGB", (cols * (tile + pad) + pad, len(chunk) * (tile + pad + 16) + pad), "white")
        draw = ImageDraw.Draw(sheet)
        for row, slug in enumerate(chunk):
            for col, item in enumerate(index[slug][:4]):
                try:
                    image = Image.open(CAND / item["file"]).convert("RGB")
                except Exception:
                    continue
                image.thumbnail((tile, tile))
                x = pad + col * (tile + pad)
                y = pad + row * (tile + pad + 16)
                sheet.paste(image, (x, y))
                draw.text((x, y + tile + 1), f"{slug[:26]} #{col + 1}", fill="black")
        target = CAND / f"sheet-{start // per_sheet + 1}.png"
        sheet.save(target)
        print("sheet", target)


def build() -> None:
    index = json.loads((CAND / "index.json").read_text())
    selection = json.loads(SELECTION.read_text())
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    for product in PRODUCTS:
        slug = product["slug"]
        number = selection.get(slug, 1)
        item = next((c for c in index[slug] if c["file"] == f"{slug}__{number}.jpg"), None)
        if item is None:
            print("missing selection", slug)
            continue
        image = Image.open(CAND / item["file"]).convert("RGB")
        side = min(image.size)
        left = (image.width - side) // 2
        top = (image.height - side) // 2
        square = image.crop((left, top, left + side, top + side)).resize((1000, 1000), Image.LANCZOS)
        square.save(OUT / f"{slug}.jpg", "JPEG", quality=84, optimize=True, progressive=True)
        rows.append((product["name"], item))
        print("built", slug)
    lines = [
        "# Photo credits",
        "",
        "Every product photograph in `app/static/img/products/` is from [Pexels](https://www.pexels.com)",
        "and used under the [Pexels License](https://www.pexels.com/license/): free for commercial and",
        "non-commercial use, no attribution required. The images were cropped to a square and resized;",
        "nothing else was changed. Sources, in catalogue order:",
        "",
        "| Product | Photo | Description |",
        "|---|---|---|",
    ]
    for name, item in rows:
        lines.append(f"| {name} | [Pexels photo]({item['url']}) | {item['alt'] or '-'} |")
    CREDITS.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    command = sys.argv[1]
    if command == "fetch":
        fetch(sys.argv[2].split(",") if len(sys.argv) > 2 else None)
    else:
        {"sheets": sheets, "build": build}[command]()
