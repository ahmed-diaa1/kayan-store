"""Draw the catalogue illustrations.

Twelve flat SVG drawings, one per product, generated so the repository carries
no stock photography and no borrowed artwork. Run: python scripts/make_product_images.py
"""

from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "app" / "static" / "img" / "products"

PALETTES = {
    "audio": ("#efe7d8", "#ded2ba", "#a8462b"),
    "workspace": ("#e8e8e2", "#d3d5cd", "#3f6b58"),
    "lighting": ("#f4ecdc", "#e6d8bd", "#b8802f"),
    "home": ("#f2e9df", "#e2d3c2", "#a8462b"),
    "everyday": ("#e9e7e0", "#d6d2c6", "#6b5b3e"),
}

INK = "#23211c"
INK_SOFT = "#3a3730"


def frame(slug: str, category: str, body: str) -> str:
    light, dark, accent = PALETTES[category]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 600" width="600" height="600" role="img">
  <defs>
    <linearGradient id="bg-{slug}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{light}"/>
      <stop offset="1" stop-color="{dark}"/>
    </linearGradient>
    <radialGradient id="glow-{slug}" cx="0.5" cy="0.42" r="0.55">
      <stop offset="0" stop-color="#ffffff" stop-opacity="0.55"/>
      <stop offset="1" stop-color="#ffffff" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="shadow-{slug}" cx="0.5" cy="0.5" r="0.5">
      <stop offset="0" stop-color="#1c1a15" stop-opacity="0.22"/>
      <stop offset="1" stop-color="#1c1a15" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <rect width="600" height="600" fill="url(#bg-{slug})"/>
  <circle cx="300" cy="270" r="210" fill="url(#glow-{slug})"/>
  <ellipse cx="300" cy="486" rx="168" ry="30" fill="url(#shadow-{slug})"/>
  <g>
{body}
  </g>
</svg>
"""


def headphones():
    return f"""
    <path d="M170 300 v-24 a130 130 0 0 1 260 0 v24" fill="none" stroke="{INK}" stroke-width="26" stroke-linecap="round"/>
    <path d="M196 300 v-22 a104 104 0 0 1 208 0 v22" fill="none" stroke="{INK_SOFT}" stroke-width="10" stroke-linecap="round" opacity="0.55"/>
    <rect x="132" y="292" width="74" height="132" rx="34" fill="{INK}"/>
    <rect x="394" y="292" width="74" height="132" rx="34" fill="{INK}"/>
    <rect x="148" y="312" width="42" height="92" rx="21" fill="{INK_SOFT}"/>
    <rect x="410" y="312" width="42" height="92" rx="21" fill="{INK_SOFT}"/>
    <circle cx="431" cy="358" r="13" fill="none" stroke="{PALETTES['audio'][2]}" stroke-width="5"/>
    """


def earbuds():
    return f"""
    <rect x="196" y="300" width="208" height="150" rx="42" fill="{INK}"/>
    <rect x="216" y="320" width="168" height="110" rx="30" fill="{INK_SOFT}"/>
    <circle cx="262" cy="248" r="34" fill="{INK}"/>
    <rect x="242" y="248" width="40" height="88" rx="20" fill="{INK}"/>
    <circle cx="338" cy="248" r="34" fill="{INK}"/>
    <rect x="318" y="248" width="40" height="88" rx="20" fill="{INK}"/>
    <circle cx="262" cy="248" r="11" fill="{PALETTES['audio'][2]}"/>
    <circle cx="338" cy="248" r="11" fill="{PALETTES['audio'][2]}"/>
    <rect x="272" y="396" width="56" height="7" rx="3.5" fill="{PALETTES['audio'][2]}"/>
    """


def speaker():
    return f"""
    <rect x="196" y="140" width="208" height="330" rx="26" fill="{INK}"/>
    <rect x="214" y="158" width="172" height="294" rx="18" fill="{INK_SOFT}"/>
    <circle cx="300" cy="330" r="66" fill="{INK}"/>
    <circle cx="300" cy="330" r="40" fill="{INK_SOFT}"/>
    <circle cx="300" cy="330" r="14" fill="{PALETTES['audio'][2]}"/>
    <circle cx="300" cy="214" r="30" fill="{INK}"/>
    <circle cx="300" cy="214" r="14" fill="{PALETTES['audio'][2]}"/>
    <rect x="268" y="440" width="64" height="6" rx="3" fill="{PALETTES['audio'][2]}"/>
    """


def keyboard():
    keys = []
    for row in range(4):
        for col in range(13):
            x = 132 + col * 26
            y = 250 + row * 34
            width = 22 if not (row == 3 and col > 9) else 60
            keys.append(f'<rect x="{x}" y="{y}" width="{width}" height="26" rx="6" fill="#d9d3c4"/>')
    return f"""
    <rect x="112" y="196" width="376" height="212" rx="26" fill="{INK}"/>
    <rect x="128" y="212" width="344" height="180" rx="18" fill="{INK_SOFT}"/>
    {''.join(keys)}
    <rect x="132" y="386" width="120" height="10" rx="5" fill="{PALETTES['workspace'][2]}"/>
    """


def mouse():
    return f"""
    <path d="M300 128 c74 0 122 58 122 148 c0 96 -50 160 -122 160 c-72 0 -122 -64 -122 -160 c0 -90 48 -148 122 -148 z" fill="{INK}"/>
    <path d="M300 150 c58 0 98 48 98 126 c0 84 -40 138 -98 138 c-58 0 -98 -54 -98 -138 c0 -78 40 -126 98 -126 z" fill="{INK_SOFT}"/>
    <rect x="292" y="176" width="16" height="58" rx="8" fill="{PALETTES['workspace'][2]}"/>
    <path d="M300 150 v34" stroke="{INK}" stroke-width="6" stroke-linecap="round"/>
    """


def stand():
    return f"""
    <path d="M126 268 h348 l-26 34 H152 z" fill="{INK}"/>
    <rect x="112" y="238" width="376" height="30" rx="12" fill="{INK_SOFT}"/>
    <rect x="176" y="302" width="34" height="150" rx="10" fill="{INK}"/>
    <rect x="390" y="302" width="34" height="150" rx="10" fill="{INK}"/>
    <rect x="150" y="436" width="300" height="22" rx="10" fill="{INK}"/>
    <rect x="252" y="330" width="96" height="8" rx="4" fill="{PALETTES['workspace'][2]}"/>
    """


def lamp():
    return f"""
    <ellipse cx="300" cy="452" rx="96" ry="18" fill="{INK}"/>
    <rect x="288" y="238" width="24" height="216" rx="10" fill="{INK}"/>
    <path d="M300 250 L188 214 L212 300 L300 268 Z" fill="{INK}" transform="rotate(-8 300 250)"/>
    <path d="M214 296 L300 264 L318 300 L232 322 Z" fill="{PALETTES['lighting'][2]}" opacity="0.9"/>
    <circle cx="238" cy="330" r="46" fill="{PALETTES['lighting'][2]}" opacity="0.18"/>
    <rect x="256" y="440" width="88" height="12" rx="6" fill="{PALETTES['lighting'][2]}"/>
    """


def pendant():
    return f"""
    <path d="M300 96 v104" stroke="{INK}" stroke-width="7"/>
    <circle cx="300" cy="330" r="136" fill="none" stroke="{INK}" stroke-width="34"/>
    <circle cx="300" cy="330" r="118" fill="none" stroke="{PALETTES['lighting'][2]}" stroke-width="10" opacity="0.85"/>
    <circle cx="300" cy="330" r="96" fill="{PALETTES['lighting'][2]}" opacity="0.14"/>
    <rect x="278" y="176" width="44" height="18" rx="9" fill="{INK}"/>
    """


def chair():
    return f"""
    <path d="M164 196 c0 -26 18 -42 44 -42 h128 c26 0 44 16 44 42 v128 c0 20 -14 34 -34 34 h-148 c-20 0 -34 -14 -34 -34 z" fill="{INK}"/>
    <rect x="150" y="318" width="300" height="58" rx="26" fill="{INK_SOFT}"/>
    <path d="M186 376 l-24 74" stroke="{INK}" stroke-width="16" stroke-linecap="round"/>
    <path d="M414 376 l24 74" stroke="{INK}" stroke-width="16" stroke-linecap="round"/>
    <rect x="196" y="240" width="208" height="14" rx="7" fill="{PALETTES['home'][2]}"/>
    """


def mugs():
    def mug(x, scale=1.0, fill=INK):
        return f"""
        <g transform="translate({x} 0) scale({scale})">
          <path d="M0 236 h150 v112 c0 30 -22 52 -52 52 h-46 c-30 0 -52 -22 -52 -52 z" fill="{fill}"/>
          <path d="M150 262 c34 0 52 20 52 44 c0 24 -18 44 -52 44" fill="none" stroke="{fill}" stroke-width="18" stroke-linecap="round"/>
          <rect x="0" y="236" width="150" height="14" fill="{PALETTES['home'][2]}"/>
        </g>"""

    return mug(150, 1.0, INK) + mug(336, 0.82, INK_SOFT)


def backpack():
    return f"""
    <path d="M300 140 c-64 0 -96 34 -96 92 v138 c0 34 22 56 56 56 h80 c34 0 56 -22 56 -56 v-138 c0 -58 -32 -92 -96 -92 z" fill="{INK}"/>
    <path d="M300 176 c-38 0 -58 22 -58 60 v58 c0 14 10 22 24 22 h68 c14 0 24 -8 24 -22 v-58 c0 -38 -20 -60 -58 -60 z" fill="{INK_SOFT}"/>
    <rect x="252" y="316" width="96" height="12" rx="6" fill="{PALETTES['everyday'][2]}"/>
    <path d="M300 140 c-30 -30 -60 -34 -84 -20" fill="none" stroke="{INK}" stroke-width="14" stroke-linecap="round"/>
    """


def watch():
    return f"""
    <rect x="266" y="112" width="68" height="130" rx="16" fill="{INK}"/>
    <rect x="266" y="358" width="68" height="130" rx="16" fill="{INK}"/>
    <circle cx="300" cy="300" r="104" fill="{INK}"/>
    <circle cx="300" cy="300" r="88" fill="{INK_SOFT}"/>
    <circle cx="300" cy="300" r="80" fill="none" stroke="{PALETTES['everyday'][2]}" stroke-width="4"/>
    <path d="M300 300 v-52" stroke="{PALETTES['everyday'][2]}" stroke-width="7" stroke-linecap="round"/>
    <path d="M300 300 l38 26" stroke="{PALETTES['everyday'][2]}" stroke-width="7" stroke-linecap="round"/>
    <circle cx="300" cy="300" r="7" fill="{PALETTES['everyday'][2]}"/>
    """


PRODUCTS = {
    "halo-over-ear-headphones": ("audio", headphones),
    "pebble-wireless-earbuds": ("audio", earbuds),
    "monolith-bookshelf-speaker": ("audio", speaker),
    "slate-mechanical-keyboard": ("workspace", keyboard),
    "glide-ergonomic-mouse": ("workspace", mouse),
    "arc-monitor-stand": ("workspace", stand),
    "lumen-desk-lamp": ("lighting", lamp),
    "halo-pendant-light": ("lighting", pendant),
    "drift-lounge-chair": ("home", chair),
    "terra-mug-set": ("home", mugs),
    "field-canvas-backpack": ("everyday", backpack),
    "meridian-steel-watch": ("everyday", watch),
}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for slug, (category, draw) in PRODUCTS.items():
        (OUT / f"{slug}.svg").write_text(frame(slug, category, draw()), encoding="utf-8")
        print("wrote", slug)


if __name__ == "__main__":
    main()
