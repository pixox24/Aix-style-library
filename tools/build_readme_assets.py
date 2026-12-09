#!/usr/bin/env python3
"""Build README SVG headers/diagrams and real-output WebP galleries from Aix library artifacts."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skill/aix-style-library"
OUT = ROOT / "assets/readme"

BG = "#0a0b0d"
SURFACE = "#13161a"
BORDER = "#272c27"
TEXT = "#f3f5f2"
MUTED = "#a3aba3"
ACCENT = "#ccff33"

# 10 representative styles across all 5 visual categories (2 rows x 5 columns)
STYLE_CASES = [
    ("Aix0001", "雾青胶片人像", "PHOTOGRAPHIC"),
    ("Aix0012", "朱日禅意", "ILLUSTRATION"),
    ("Aix0003", "扁平几何海报", "GRAPHIC"),
    ("Aix0005", "厚涂油画", "PAINTING"),
    ("Aix0006", "黏土定格", "3D RENDER"),
    ("Aix0008", "霓虹雨夜街拍", "PHOTOGRAPHIC"),
    ("Aix0009", "墨线装饰插画", "ILLUSTRATION"),
    ("Aix0010", "复古丝网印刷", "GRAPHIC"),
    ("Aix0111", "碎面星爆", "PAINTING"),
    ("Aix0083", "红蓝全息巨像", "3D RENDER"),
]

# 6 representative display typographies across all 6 families
TYPE_CASES = [
    ("T001", "重墨苍劲榜书", "CALLIGRAPHY"),
    ("T008", "卷草星芒花体宋", "SERIF SWASH"),
    ("T018", "飞檐碑刻古韵等线", "STONE & SEAL"),
    ("T020", "负空间河流巨构黑", "GEOMETRIC"),
    ("T025", "刀锋斜切科技重黑", "HEAVY DISPLAY"),
    ("T031", "高亮涂抹导视斜黑", "POP ORNAMENT"),
]


def load_font(size: int, *, mono: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    if mono:
        candidates = [
            "/System/Library/Fonts/Menlo.ttc",
            "/System/Library/Fonts/Supplemental/Courier New Bold.ttf",
        ]
    else:
        candidates = [
            "/System/Library/Fonts/Hiragino Sans GB.ttc",
            "/System/Library/Fonts/STHeiti Medium.ttc",
            "/System/Library/Fonts/SFNS.ttf",
        ]
    for path in candidates:
        if Path(path).is_file():
            try:
                return ImageFont.truetype(path, size=size)
            except OSError:
                continue
    return ImageFont.load_default()


def rounded_paste(
    canvas: Image.Image,
    src_path: Path,
    box: tuple[int, int, int, int],
    *,
    radius: int = 10,
    fit: bool = True,
) -> None:
    x0, y0, w, h = box
    with Image.open(src_path) as im:
        rgb = im.convert("RGB")
        if fit:
            rendered = ImageOps.fit(rgb, (w, h), method=Image.Resampling.LANCZOS)
        else:
            rendered = rgb.resize((w, h), resample=Image.Resampling.LANCZOS)
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), radius=radius, fill=255)
    canvas.paste(rendered, (x0, y0), mask)


def draw_hero_svg(version: str) -> str:
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="320" viewBox="0 0 1200 320" role="img" aria-labelledby="title desc">
  <title id="title">Aix 图片风格与海报字体库 {version}</title>
  <desc id="desc">160 种视觉风格、36 款中文标题字体与 6 套海报版式，骨肉分离三轴融合编译器。</desc>

  <rect width="1200" height="320" rx="18" fill="#0a0b0d"/>
  <rect x="1" y="1" width="1198" height="318" rx="17" fill="none" stroke="#242923" stroke-width="1.5"/>

  <g id="title-block" transform="translate(44 40)" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Hiragino Sans GB', sans-serif">
    <rect x="0" y="4" width="12" height="12" rx="3" fill="#ccff33"/>
    <text x="22" y="16" fill="#a3aba3" font-size="18" letter-spacing="2.2" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">AIX STYLE &amp; POSTER LIBRARY · v{version}</text>

    <text x="-2" y="128" fill="#ccff33" font-size="108" font-weight="800" letter-spacing="-5">Aix</text>
    <text x="190" y="92" fill="#f3f5f2" font-size="40" font-weight="700" letter-spacing="-0.5">视觉风格与海报字体库</text>
    <text x="192" y="130" fill="#c7cdc7" font-size="22">Find the look. Shape the type. Keep the intent.</text>

    <line x1="0" y1="168" x2="626" y2="168" stroke="#272c27" stroke-width="1.5"/>

    <g transform="translate(0 192)" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">
      <rect x="0" y="0" width="144" height="44" rx="8" fill="#13161a" stroke="#2a3029"/>
      <text x="72" y="28" fill="#f3f5f2" font-size="18" font-weight="600" text-anchor="middle">160 视觉风格</text>

      <rect x="156" y="0" width="144" height="44" rx="8" fill="#13161a" stroke="#2a3029"/>
      <text x="228" y="28" fill="#f3f5f2" font-size="18" font-weight="600" text-anchor="middle">36 标题字体</text>

      <rect x="312" y="0" width="144" height="44" rx="8" fill="#13161a" stroke="#2a3029"/>
      <text x="384" y="28" fill="#f3f5f2" font-size="18" font-weight="600" text-anchor="middle">6 海报版式</text>

      <rect x="468" y="0" width="158" height="44" rx="8" fill="#1b2214" stroke="#536b24"/>
      <text x="547" y="28" fill="#ccff33" font-size="18" font-weight="700" text-anchor="middle">零依赖纯 Skill</text>
    </g>
  </g>

  <g id="triad-schematic" transform="translate(706 38)" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Hiragino Sans GB', sans-serif">
    <rect x="0" y="0" width="450" height="244" rx="14" fill="#111418" stroke="#272c27" stroke-width="1.5"/>
    <text x="24" y="34" fill="#ccff33" font-size="18" font-weight="700" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">3-AXIS POSTER COMPILER</text>

    <rect x="24" y="54" width="224" height="48" rx="8" fill="#171b20" stroke="#2e352e"/>
    <circle cx="42" cy="78" r="5" fill="#ccff33"/>
    <text x="56" y="84" fill="#f3f5f2" font-size="18" font-weight="600">肉 · Style 色彩肌理</text>

    <rect x="24" y="114" width="224" height="48" rx="8" fill="#171b20" stroke="#2e352e"/>
    <circle cx="42" cy="138" r="5" fill="#ccff33"/>
    <text x="56" y="144" fill="#f3f5f2" font-size="18" font-weight="600">骨 · Type 字形骨架</text>

    <rect x="24" y="174" width="224" height="48" rx="8" fill="#171b20" stroke="#2e352e"/>
    <circle cx="42" cy="198" r="5" fill="#ccff33"/>
    <text x="56" y="204" fill="#f3f5f2" font-size="18" font-weight="600">空间 · Layout 版式</text>

    <path d="M 248 78 H 278 V 138 H 302 M 248 138 H 302 M 248 198 H 278 V 138" fill="none" stroke="#6d8f29" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>
    <polygon points="300,131 312,138 300,145" fill="#ccff33"/>

    <rect x="316" y="64" width="110" height="148" rx="10" fill="#1a2114" stroke="#ccff33" stroke-width="2"/>
    <line x1="334" y1="96" x2="408" y2="96" stroke="#ccff33" stroke-width="4" stroke-linecap="round"/>
    <line x1="334" y1="114" x2="392" y2="114" stroke="#a3aba3" stroke-width="2.5" stroke-linecap="round"/>
    <rect x="334" y="132" width="74" height="44" rx="6" fill="#27321d" stroke="#536b24"/>
    <text x="371" y="198" fill="#ccff33" font-size="18" font-weight="700" text-anchor="middle">海报成品</text>
  </g>
</svg>
'''


def draw_workflow_svg() -> str:
    return '''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="236" viewBox="0 0 1200 236" role="img" aria-labelledby="wf-title wf-desc">
  <title id="wf-title">Aix 三轴海报编译流程</title>
  <desc id="wf-desc">需求输入 → 风格与字体检索配对 → 选定版式与编译护栏 → 宿主图像工具生成海报。</desc>

  <rect width="1200" height="236" rx="16" fill="#0a0b0d"/>
  <rect x="1" y="1" width="1198" height="234" rx="15" fill="none" stroke="#242923" stroke-width="1.5"/>

  <g font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Hiragino Sans GB', sans-serif">
    <text x="36" y="42" fill="#ccff33" font-size="18" font-weight="700" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">WORKFLOW · END-TO-END COMPILATION</text>

    <g transform="translate(36 66)">
      <rect width="254" height="134" rx="12" fill="#13161a" stroke="#2a3029" stroke-width="1.5"/>
      <text x="20" y="34" fill="#ccff33" font-size="18" font-weight="700" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">01 · BRIEF</text>
      <text x="20" y="70" fill="#f3f5f2" font-size="24" font-weight="700">输入海报意图</text>
      <text x="20" y="102" fill="#a3aba3" font-size="18">画面主体 · 主副标题 · 画幅</text>
    </g>

    <path d="M 298 133 H 320" stroke="#ccff33" stroke-width="2.5" stroke-linecap="round"/>
    <polygon points="318,126 328,133 318,140" fill="#ccff33"/>

    <g transform="translate(332 66)">
      <rect width="254" height="134" rx="12" fill="#13161a" stroke="#2a3029" stroke-width="1.5"/>
      <text x="20" y="34" fill="#ccff33" font-size="18" font-weight="700" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">02 · PAIR</text>
      <text x="20" y="70" fill="#f3f5f2" font-size="24" font-weight="700">检索与双向配对</text>
      <text x="20" y="102" fill="#a3aba3" font-size="18">search / type-search / pair</text>
    </g>

    <path d="M 594 133 H 616" stroke="#ccff33" stroke-width="2.5" stroke-linecap="round"/>
    <polygon points="614,126 624,133 614,140" fill="#ccff33"/>

    <g transform="translate(628 66)">
      <rect width="254" height="134" rx="12" fill="#13161a" stroke="#2a3029" stroke-width="1.5"/>
      <text x="20" y="34" fill="#ccff33" font-size="18" font-weight="700" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">03 · PREPARE</text>
      <text x="20" y="70" fill="#f3f5f2" font-size="24" font-weight="700">三轴编译与护栏</text>
      <text x="20" y="102" fill="#a3aba3" font-size="18">6 套版式 · 白名单 · 防冲突</text>
    </g>

    <path d="M 890 133 H 912" stroke="#ccff33" stroke-width="2.5" stroke-linecap="round"/>
    <polygon points="910,126 920,133 910,140" fill="#ccff33"/>

    <g transform="translate(924 66)">
      <rect width="240" height="134" rx="12" fill="#171f13" stroke="#536b24" stroke-width="1.5"/>
      <text x="20" y="34" fill="#ccff33" font-size="18" font-weight="700" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">04 · RENDER</text>
      <text x="20" y="70" fill="#f3f5f2" font-size="24" font-weight="700">宿主图像生成</text>
      <text x="20" y="102" fill="#c7cdc7" font-size="18">挂载 specimen 字样卡</text>
    </g>
  </g>
</svg>
'''


def build_style_spectrum() -> None:
    font_id = load_font(17, mono=True)
    font_zh = load_font(18)
    font_cat = load_font(13, mono=True)

    cols, rows = 5, 2
    pad_x, pad_y = 18, 18
    gap_x, gap_y = 16, 18
    card_w = (1200 - pad_x * 2 - gap_x * (cols - 1)) // cols  # 220
    img_h = 308
    footer_h = 60
    card_h = img_h + footer_h
    total_h = pad_y * 2 + rows * card_h + gap_y

    canvas = Image.new("RGB", (1200, total_h), BG)
    draw = ImageDraw.Draw(canvas)

    for idx, (sid, name, cat_en) in enumerate(STYLE_CASES):
        row, col = divmod(idx, cols)
        x0 = pad_x + col * (card_w + gap_x)
        y0 = pad_y + row * (card_h + gap_y)

        draw.rounded_rectangle(
            (x0, y0, x0 + card_w, y0 + card_h),
            radius=12,
            fill=SURFACE,
            outline=BORDER,
            width=1,
        )
        rounded_paste(canvas, SKILL / "styles" / sid / "thumbnail.webp", (x0 + 6, y0 + 6, card_w - 12, img_h - 6), radius=8)
        draw.text((x0 + 12, y0 + img_h + 6), f"{sid}", fill=ACCENT, font=font_id)
        draw.text((x0 + 92, y0 + img_h + 9), cat_en, fill=MUTED, font=font_cat)
        draw.text((x0 + 12, y0 + img_h + 30), name, fill=TEXT, font=font_zh)

    canvas.save(OUT / "style-spectrum.webp", quality=86, method=6)


def build_typography_spectrum() -> None:
    font_id = load_font(18, mono=True)
    font_zh = load_font(20)
    font_cat = load_font(14, mono=True)

    cols, rows = 3, 2
    pad_x, pad_y = 18, 18
    gap_x, gap_y = 18, 18
    card_w = (1200 - pad_x * 2 - gap_x * (cols - 1)) // cols  # 376
    img_h = 270
    footer_h = 54
    card_h = img_h + footer_h
    total_h = pad_y * 2 + rows * card_h + gap_y

    canvas = Image.new("RGB", (1200, total_h), BG)
    draw = ImageDraw.Draw(canvas)

    for idx, (tid, name, fam_en) in enumerate(TYPE_CASES):
        row, col = divmod(idx, cols)
        x0 = pad_x + col * (card_w + gap_x)
        y0 = pad_y + row * (card_h + gap_y)

        draw.rounded_rectangle(
            (x0, y0, x0 + card_w, y0 + card_h),
            radius=12,
            fill=SURFACE,
            outline=BORDER,
            width=1,
        )
        rounded_paste(canvas, SKILL / "typography" / tid / "specimen.webp", (x0 + 6, y0 + 6, card_w - 12, img_h - 6), radius=8)
        draw.text((x0 + 14, y0 + img_h + 10), tid, fill=ACCENT, font=font_id)
        draw.text((x0 + 72, y0 + img_h + 9), name, fill=TEXT, font=font_zh)
        draw.text((x0 + card_w - 14, y0 + img_h + 13), fam_en, fill=MUTED, font=font_cat, anchor="ra")

    canvas.save(OUT / "typography-spectrum.webp", quality=86, method=6)


def draw_poster_rows(
    out_path: Path,
    rows: list[list[tuple[Path, str, str]]],
    *,
    pad_x: int = 18,
    pad_y: int = 18,
    gap_x: int = 16,
    gap_y: int = 22,
    caption_h: int = 48,
) -> None:
    font_code = load_font(14, mono=True)
    font_title = load_font(18)

    computed_rows: list[tuple[int, list[tuple[Path, str, str, int]]]] = []
    total_h = pad_y * 2 + gap_y * (len(rows) - 1)

    for row in rows:
        ratios = []
        for path, _, _ in row:
            with Image.open(path) as im:
                ratios.append(im.width / im.height)
        avail_w = 1200 - pad_x * 2 - gap_x * (len(row) - 1)
        row_img_h = round(avail_w / sum(ratios))
        widths = [round(row_img_h * r) for r in ratios]
        widths[-1] += avail_w - sum(widths)
        computed_rows.append((row_img_h, [(p, code, title, w) for (p, code, title), w in zip(row, widths)]))
        total_h += row_img_h + caption_h

    canvas = Image.new("RGB", (1200, total_h), BG)
    draw = ImageDraw.Draw(canvas)

    cur_y = pad_y
    for row_img_h, items in computed_rows:
        cur_x = pad_x
        for path, code, title, w in items:
            card_h = row_img_h + caption_h
            draw.rounded_rectangle(
                (cur_x, cur_y, cur_x + w, cur_y + card_h),
                radius=12,
                fill=SURFACE,
                outline=BORDER,
                width=1,
            )
            rounded_paste(canvas, path, (cur_x + 4, cur_y + 4, w - 8, row_img_h - 4), radius=9, fit=False)
            draw.text((cur_x + 12, cur_y + row_img_h + 6), title, fill=TEXT, font=font_title)
            draw.text((cur_x + 12, cur_y + row_img_h + 29), code, fill=MUTED, font=font_code)
            cur_x += w + gap_x
        cur_y += row_img_h + caption_h + gap_y

    canvas.save(out_path, quality=86, method=6)


def build_triad_anatomy(showcase_root: Path, commercial_root: Path) -> None:
    font_header = load_font(18)
    font_title = load_font(18)
    font_label = load_font(15)
    font_sub = load_font(15, mono=True)
    font_op = load_font(28)

    pairs = [
        (
            "PAIR 01 · 东方留白茶席（negative_space · 3:4）",
            SKILL / "styles/Aix0012/thumbnail.webp",
            "肉 · 朱日禅意",
            "Aix0012",
            SKILL / "typography/T001/specimen.webp",
            "骨 · 重墨苍劲榜书",
            "T001",
            "三分留白意境型",
            "negative_space",
            showcase_root / "posters/00a_T001_Aix0012_半山煮茶.jpg",
            "成品 · #00a 半山煮茶",
            "3:4 · 896×1200",
        ),
        (
            "PAIR 02 · 科技大会主屏（depth_interlock · 16:9）",
            SKILL / "styles/Aix0083/thumbnail.webp",
            "肉 · 红蓝全息巨像",
            "Aix0083",
            SKILL / "typography/T027/specimen.webp",
            "骨 · 断笔切口赛博矩阵",
            "T027",
            "巨字景深穿插型",
            "depth_interlock",
            commercial_root / "posters/08_Aix0083_T027_算力纪元.jpg",
            "成品 · #C08 算力纪元",
            "16:9 · 1376×768",
        ),
    ]

    row_h = 286
    pad = 18
    gap_y = 18
    total_h = pad * 2 + row_h * 2 + gap_y
    canvas = Image.new("RGB", (1200, total_h), BG)
    draw = ImageDraw.Draw(canvas)

    for r_idx, (header, s_path, s_lbl, s_id, t_path, t_lbl, t_id, l_zh, l_id, p_path, p_lbl, p_sub) in enumerate(pairs):
        y0 = pad + r_idx * (row_h + gap_y)
        draw.rounded_rectangle((pad, y0, 1200 - pad, y0 + row_h), radius=14, fill=SURFACE, outline=BORDER, width=1)
        draw.text((pad + 20, y0 + 14), header, fill=ACCENT, font=font_header)

        s_box = (pad + 20, y0 + 46, 132, 186)
        t_box = (pad + 218, y0 + 49, 236, 180)
        l_box = (pad + 516, y0 + 76, 194, 126)

        with Image.open(p_path) as pim:
            pr = pim.width / pim.height
        if pr > 1.2:
            p_w = 328
            p_h = round(p_w / pr)
            p_x = 1200 - pad - 24 - p_w
            p_y = y0 + 46 + (186 - p_h) // 2
        else:
            p_h = 186
            p_w = round(p_h * pr)
            p_x = 1200 - pad - 24 - p_w - 64
            p_y = y0 + 46

        draw.text((pad + 185, y0 + 138), "+", fill=ACCENT, font=font_op, anchor="mm")
        draw.text((pad + 485, y0 + 138), "+", fill=ACCENT, font=font_op, anchor="mm")

        # Layout schematic card
        lx, ly, lw, lh = l_box
        draw.rounded_rectangle((lx, ly, lx + lw, ly + lh), radius=10, fill="#191e23", outline="#384434", width=1)
        draw.text((lx + lw // 2, ly + 22), "空间 · LAYOUT", fill=ACCENT, font=font_label, anchor="mm")
        draw.text((lx + lw // 2, ly + 58), l_zh, fill=TEXT, font=font_title, anchor="mm")
        draw.text((lx + lw // 2, ly + 92), l_id, fill=MUTED, font=font_sub, anchor="mm")

        arrow_x0 = lx + lw + 18
        arrow_x1 = p_x - 24
        draw.line((arrow_x0, y0 + 139, arrow_x1, y0 + 139), fill=ACCENT, width=3)
        draw.polygon([(arrow_x1, y0 + 132), (arrow_x1 + 12, y0 + 139), (arrow_x1, y0 + 146)], fill=ACCENT)

        rounded_paste(canvas, s_path, s_box, radius=8)
        rounded_paste(canvas, t_path, t_box, radius=8)
        rounded_paste(canvas, p_path, (p_x, p_y, p_w, p_h), radius=8, fit=False)

        draw.text((s_box[0], y0 + 239), s_lbl, fill=TEXT, font=font_title)
        draw.text((s_box[0], y0 + 261), s_id, fill=MUTED, font=font_sub)

        draw.text((t_box[0], y0 + 239), t_lbl, fill=TEXT, font=font_title)
        draw.text((t_box[0], y0 + 261), t_id, fill=MUTED, font=font_sub)

        draw.text((p_x, y0 + 239), p_lbl, fill=ACCENT, font=font_title)
        draw.text((p_x, y0 + 261), p_sub, fill=MUTED, font=font_sub)

    canvas.save(OUT / "triad-anatomy.webp", quality=86, method=6)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--evaluation-root", type=Path, default=None, help="Optional evaluation directory to rebuild cross-subject.webp")
    parser.add_argument("--showcase-root", type=Path, default=ROOT / "showcase", help="Showcase directory containing posters/")
    parser.add_argument("--commercial-root", type=Path, default=ROOT / "commercial_20", help="Commercial showcase directory containing posters/")
    args = parser.parse_args()

    OUT.mkdir(parents=True, exist_ok=True)
    version = json.loads((SKILL / "library.json").read_text(encoding="utf-8"))["library_version"]

    (OUT / "hero.svg").write_text(draw_hero_svg(version), encoding="utf-8")
    (OUT / "workflow.svg").write_text(draw_workflow_svg(), encoding="utf-8")
    build_style_spectrum()
    build_typography_spectrum()

    built = ["hero.svg", "workflow.svg", "style-spectrum.webp", "typography-spectrum.webp"]

    showcase_root = args.showcase_root
    commercial_root = args.commercial_root
    if (showcase_root / "posters").is_dir():
        draw_poster_rows(
            OUT / "poster-showcase.webp",
            [
                [
                    (showcase_root / "posters/00a_T001_Aix0012_半山煮茶.jpg", "#00a · Aix0012 × T001 · 3:4", "半山煮茶 · 朱日禅意"),
                    (showcase_root / "posters/00b_T025_Aix0097_破界造物.jpg", "#00b · Aix0097 × T025 · 2:3", "破界造物 · 光轨虚面"),
                    (showcase_root / "posters/77_T005_Aix0099_守中.jpg", "#77 · Aix0099 × T005 · 3:4", "守中 · 白立方匿名"),
                    (showcase_root / "posters/79_T010_Aix0160_赤色黎明.jpg", "#79 · Aix0160 × T010 · 2:3", "赤色黎明 · 黑白赤城"),
                ],
                [
                    (showcase_root / "posters/46_T020_Aix0007_折叠山海.jpg", "#46 · Aix0007 × T020 · 1:1", "折叠山海 · 低多边形字主"),
                    (showcase_root / "posters/85_T036_Aix0082_微光长路.jpg", "#85 · Aix0082 × T036 · 16:9", "微光长路 · 荒原丁达尔光影"),
                    (showcase_root / "posters/98_T006_none_去有风的地方看云.jpg", "#98 · null × T006 · 3:2", "去有风的地方看云 · 纯艺术字"),
                ],
            ],
        )
        built.append("poster-showcase.webp")

    if (showcase_root / "posters").is_dir() and (commercial_root / "posters").is_dir():
        draw_poster_rows(
            OUT / "poster-commercial.webp",
            [
                [
                    (commercial_root / "posters/02_Aix0043_T032_冰柚冲浪.jpg", "#C02 · Aix0043 × T032 · 3:4", "冰柚冲浪 · 潮流气泡饮"),
                    (commercial_root / "posters/03_Aix0006_T033_云朵吐司.jpg", "#C03 · Aix0006 × T033 · 3:4", "云朵吐司 · 现烤手作烘焙"),
                    (commercial_root / "posters/04_Aix0010_T015_晨间浅烘.jpg", "#C04 · Aix0010 × T015 · 2:3", "晨间浅烘 · 精品手冲咖啡"),
                ],
                [
                    (commercial_root / "posters/08_Aix0083_T027_算力纪元.jpg", "#C08 · Aix0083 × T027 · 16:9", "算力纪元 · AI 开发者峰会"),
                    (showcase_root / "posters/56_T030_Aix0022_深夜烘焙.jpg", "#56 · Aix0022 × T030 · 3:2", "深夜烘焙 · 暖木质感店招"),
                    (showcase_root / "posters/69_T019_Aix0152_城市漫游.jpg", "#69 · Aix0152 × T019 · 3:2", "城市漫游 · 青橙导视视觉"),
                ],
            ],
        )
        build_triad_anatomy(showcase_root, commercial_root)
        built.extend(["poster-commercial.webp", "triad-anatomy.webp"])

    if args.evaluation_root is not None:
        examples = Image.new("RGB", (1200, 608), BG)
        for i, sample in enumerate(("01", "03", "05")):
            source_path = args.evaluation_root / "results/0.2.0/images" / f"Aix0006-{sample}.png"
            with Image.open(source_path) as source:
                card = ImageOps.fit(source.convert("RGB"), (384, 576))
            examples.paste(card, (8 + i * 400, 16))
        examples.save(OUT / "cross-subject.webp", quality=88, method=6)
        built.append("cross-subject.webp")

    print("Built:", ", ".join(built))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
