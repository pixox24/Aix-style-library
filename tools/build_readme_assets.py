#!/usr/bin/env python3
"""Build the README title, style-spectrum and typography-spectrum galleries from real library resources."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skill/aix-style-library"
OUT = ROOT / "assets/readme"
STYLE_IDS = ("Aix0001", "Aix0012", "Aix0003", "Aix0111", "Aix0006")
TYPE_IDS = ("T001", "T008", "T018", "T020", "T025", "T031")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--evaluation-root",
        type=Path,
        default=None,
        help="Optional external evaluation directory to also rebuild cross-subject.webp",
    )
    args = parser.parse_args()

    OUT.mkdir(parents=True, exist_ok=True)
    version = json.loads((SKILL / "library.json").read_text(encoding="utf-8"))["library_version"]
    title = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="280" viewBox="0 0 1200 280" role="img" aria-labelledby="title desc">
  <title id="title">Aix Style &amp; Poster Typography Library</title>
  <desc id="desc">Find the look. Shape the type. Keep the intent. Preview {version}.</desc>
  <rect width="1200" height="280" rx="16" fill="#0a0b0d"/>
  <g font-family="Arial, Helvetica, sans-serif">
    <rect x="40" y="32" width="10" height="10" rx="2" fill="#ccff33"/>
    <text x="64" y="44" fill="#b8c0b6" font-size="18" letter-spacing="3">VISUAL STYLE + POSTER TYPOGRAPHY INDEX</text>
    <text x="40" y="175" fill="#ccff33" font-size="136" font-weight="700" letter-spacing="-7">Aix</text>
    <text x="285" y="127" fill="#f3f5f2" font-size="56" font-weight="700" letter-spacing="-2">Style &amp; Poster Library</text>
    <text x="287" y="178" fill="#bec3bd" font-size="26">Find the look. Shape the type. Keep the intent.</text>
    <line x1="40" y1="219" x2="1160" y2="219" stroke="#30352e"/>
    <text x="40" y="255" fill="#b8c0b6" font-size="18" letter-spacing="2">160 VISUAL STYLES · 36 DISPLAY TYPES · 6 POSTER LAYOUTS</text>
    <text x="1160" y="255" fill="#ccff33" font-size="18" text-anchor="end">{version} · PREVIEW</text>
  </g>
  <g fill="none" stroke="#ccff33" stroke-width="2">
    <rect x="942" y="65" width="78" height="116" rx="5" opacity="0.2"/>
    <rect x="967" y="55" width="78" height="116" rx="5" opacity="0.4"/>
    <rect x="992" y="45" width="78" height="116" rx="5" opacity="0.7"/>
    <rect x="1017" y="35" width="78" height="116" rx="5"/>
  </g>
</svg>
'''
    (OUT / "hero.svg").write_text(title, encoding="utf-8")

    # Each card is an existing published thumbnail; no external stock art.
    board = Image.new("RGB", (1200, 376), "#0a0b0d")
    for i, sid in enumerate(STYLE_IDS):
        with Image.open(SKILL / "styles" / sid / "thumbnail.webp") as source:
            card = ImageOps.fit(source.convert("RGB"), (224, 336))
        mask = Image.new("L", card.size)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, 223, 335), radius=8, fill=255)
        board.paste(card, (16 + i * 236, 16), mask)
        ImageDraw.Draw(board).line((16 + i * 236, 364, 60 + i * 236, 364), fill="#ccff33", width=2)
    board.save(OUT / "style-spectrum.webp", quality=88, method=6)

    if (SKILL / "typography").is_dir():
        t_board = Image.new("RGB", (1200, 618), "#0a0b0d")
        for i, tid in enumerate(TYPE_IDS):
            row, col = divmod(i, 3)
            with Image.open(SKILL / "typography" / tid / "specimen.webp") as source:
                card = ImageOps.fit(source.convert("RGB"), (380, 285))
            mask = Image.new("L", card.size)
            ImageDraw.Draw(mask).rounded_rectangle((0, 0, 379, 284), radius=8, fill=255)
            x0, y0 = 15 + col * 395, 16 + row * 301
            t_board.paste(card, (x0, y0), mask)
            ImageDraw.Draw(t_board).line((x0, y0 + 291, x0 + 44, y0 + 291), fill="#ccff33", width=2)
        t_board.save(OUT / "typography-spectrum.webp", quality=88, method=6)

    if args.evaluation_root is not None:
        examples = Image.new("RGB", (1200, 608), "#0a0b0d")
        for i, sample in enumerate(("01", "03", "05")):
            source_path = args.evaluation_root / "results/0.2.0/images" / f"Aix0006-{sample}.png"
            with Image.open(source_path) as source:
                card = ImageOps.fit(source.convert("RGB"), (384, 576))
            examples.paste(card, (8 + i * 400, 16))
        examples.save(OUT / "cross-subject.webp", quality=88, method=6)
        print("Built hero.svg, style-spectrum.webp, typography-spectrum.webp and cross-subject.webp")
    else:
        print("Built hero.svg, style-spectrum.webp and typography-spectrum.webp")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
