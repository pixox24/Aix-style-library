#!/usr/bin/env python3
"""Aix Style & Poster Typography Library deterministic CLI.

Subcommands:
  - Visual styles: get, search, list, facets
  - Typography:    type-get, type-search, type-list, type-facets
  - Poster fusion: pair, layouts, prepare
  - Maintenance:   validate, build-index

Runtime depends only on the Python standard library. ``validate --scope release``
requires jsonschema and Pillow; missing development dependencies fail explicitly
without installing anything.
"""

from __future__ import annotations

import codecs
import collections
import hashlib
import json
import math
import os
import re
import sys
import tempfile
import time
import unicodedata
from datetime import date

API_VERSION = "1.0"
SCHEMA_VERSION = "1.0"
CATEGORIES = ("illustration", "painting", "photographic", "3d", "graphic")
CATEGORY_DISPLAY = {
    "photographic": "摄影",
    "illustration": "插画",
    "graphic": "平面",
    "painting": "绘画",
    "3d": "三维",
}
TYPE_CATEGORIES = (
    "calligraphy",
    "serif_swash",
    "stone_seal",
    "geometric_modern",
    "heavy_display",
    "pop_ornament",
)
TYPE_CATEGORY_DISPLAY = {
    "calligraphy": "东方书道",
    "serif_swash": "宋韵游丝",
    "stone_seal": "碑拓徽章",
    "geometric_modern": "几何构成",
    "heavy_display": "锋芒重黑",
    "pop_ornament": "波普字组",
}
AXES = ("medium", "line", "palette", "lighting", "texture", "composition")
TYPE_AXES = ("skeleton", "stroke", "lockup", "rhythm", "ornament")
TIERS = ("core", "support", "accent")
STATUSES = ("draft", "active", "deprecated")
SOURCE_TYPES = ("original", "licensed", "public_domain", "unknown")
COMMERCIAL = ("allowed", "restricted", "unknown")
REVIEW_STATUS = ("pending", "passed", "failed")
STRENGTHS = ("light", "balanced", "strong")
MODES = ("prompt", "generate")
TARGETS = ("generic-text-v1", "structured-v1", "generic-en-v1")
HOST_NATIVE_RATIOS = collections.OrderedDict([
    ("1:1", (1, 1)),
    ("3:4", (3, 4)),
    ("4:3", (4, 3)),
    ("2:3", (2, 3)),
    ("3:2", (3, 2)),
    ("9:16", (9, 16)),
    ("16:9", (16, 9)),
])
POLARITIES = ("light_card", "dark_card")
OPERATIONS = (
    "get", "search", "list", "facets",
    "type-get", "type-search", "type-list", "type-facets",
    "pair", "layouts", "prepare", "validate", "build-index",
)

POSTER_LAYOUT_ORDER = (
    "negative_space",
    "depth_interlock",
    "editorial_frame",
    "central_totem",
    "diagonal_impact",
    "type_hero",
)
POSTER_LAYOUTS = {
    "negative_space": {
        "id": "negative_space",
        "name": "三分留白意境型",
        "spatial_zh": "画面主体控制在 50%～60% 区域，主动留出大块纯净天空、水面、墙面或柔和负空间承载主副标字组，文字零遮挡、呼吸感充沛",
        "spatial_en": "Keep main visual subject within 50%-60% of frame, reserving generous clean negative space for the title lockup with zero text occlusion",
        "chars": (2, 8),
        "best_categories": ["calligraphy", "serif_swash", "geometric_modern"],
    },
    "depth_interlock": {
        "id": "depth_interlock",
        "name": "巨字景深穿插型",
        "spatial_zh": "超大主标题置于中景层（背景前、前景主体后），前景核心主体自然局部穿插遮挡笔画非关键边缘 10%～15%，严禁遮挡汉字核心识读交点",
        "spatial_en": "Place giant display headline in midground behind foreground subject with 10%-15% subtle depth occlusion on non-critical stroke edges while keeping every character legible",
        "chars": (2, 6),
        "best_categories": ["heavy_display", "geometric_modern", "calligraphy"],
    },
    "editorial_frame": {
        "id": "editorial_frame",
        "name": "杂志画框报头型",
        "spatial_zh": "构建独立杂志或艺术展海报网格，主标题横跨顶部报头区或画框留白区，副标与导语角标严格沿网格轴线对齐，秩序感鲜明",
        "spatial_en": "Editorial magazine masthead and gallery poster grid layout, aligning headline across masthead zone and subheadline/kicker strictly along grid axes",
        "chars": (2, 10),
        "best_categories": ["serif_swash", "geometric_modern", "stone_seal"],
    },
    "central_totem": {
        "id": "central_totem",
        "name": "中轴仪式图腾型",
        "spatial_zh": "主标题沿视觉中轴竖排或居中镇场，画面意象围绕中轴对称展开或做环形氛围烘托，强化庄重仪式感与东方礼序",
        "spatial_en": "Symmetrical central-axis totem composition with headline anchored vertically or centered along the primary axis, surrounded by balanced atmospheric imagery",
        "chars": (2, 6),
        "best_categories": ["stone_seal", "calligraphy"],
    },
    "diagonal_impact": {
        "id": "diagonal_impact",
        "name": "斜向破格动势型",
        "spatial_zh": "标题字组呈 8°～15° 向右上斜切上扬破格排布，顺应画面主对角线视觉动势，爆发街头张力与行动号召力",
        "spatial_en": "Dynamic 8-15 degree upward diagonal title lockup aligned with compositional action lines for high-energy visual impact",
        "chars": (3, 10),
        "best_categories": ["pop_ornament", "heavy_display", "calligraphy"],
    },
    "type_hero": {
        "id": "type_hero",
        "name": "字主画辅概念型",
        "spatial_zh": "艺术字组占据画面 45%～65% 面积成为绝对视觉核心，视觉风格的材质、光影与微缩叙事元素环绕字组或融入笔画肌理之中",
        "spatial_en": "Typography-as-hero conceptual poster where the artistic title lockup occupies 45%-65% of the canvas while visual style textures and motifs weave around and into the letterforms",
        "chars": (2, 4),
        "best_categories": ["stone_seal", "pop_ornament", "geometric_modern", "calligraphy"],
    },
}

ID_NUM_RE = re.compile(r"^(?:[Aa][Ii][Xx]-?)?([0-9]+)$")
CANON_RE = re.compile(r"^Aix(?:[0-9]{4}|[1-9][0-9]{4,7})$")
TYPE_ID_NUM_RE = re.compile(r"^(?:(?:[Aa][Ii][Xx])?[Tt](?:[Yy][Pp][Ee])?-?)?([0-9]+)$")
TYPE_CANON_RE = re.compile(r"^T(?:[0-9]{3}|[1-9][0-9]{3,5})$")
VERSION_RE = re.compile(r"^[0-9]+\.[0-9]+\.[0-9]+$")
FEATURE_ID_RE = re.compile(r"^F[0-9]{2}$")
AVOID_ID_RE = re.compile(r"^N[0-9]{2}$")
RATIO_RE = re.compile(r"^\s*([0-9]{1,3})\s*:\s*([0-9]{1,3})\s*$")
DATE_RE = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$")
HEX64_RE = re.compile(r"^[0-9a-f]{64}$")
ASCII_TEXT_RE = re.compile(r"[A-Za-z]")

EXIT_CODES = {
    "OK": 0,
    "INVALID_REQUEST": 2,
    "INVALID_STYLE_ID": 2,
    "INVALID_TYPOGRAPHY_ID": 2,
    "STYLE_NOT_FOUND": 3,
    "STYLE_NOT_ACTIVE": 3,
    "STYLE_DEPRECATED": 3,
    "STYLE_VERSION_UNAVAILABLE": 3,
    "TYPOGRAPHY_NOT_FOUND": 3,
    "TYPOGRAPHY_NOT_ACTIVE": 3,
    "TYPOGRAPHY_DEPRECATED": 3,
    "TYPOGRAPHY_VERSION_UNAVAILABLE": 3,
    "STYLE_INVALID": 4,
    "TYPOGRAPHY_INVALID": 4,
    "ASSET_MISSING": 4,
    "PATH_OUTSIDE_LIBRARY": 4,
    "SCHEMA_UNSUPPORTED": 4,
    "INDEX_MISSING": 4,
    "INDEX_STALE": 4,
    "DEPENDENCY_MISSING": 4,
    "RELEASE_NOT_READY": 4,
    "STYLE_NOT_APPLICABLE": 5,
    "TYPOGRAPHY_NOT_APPLICABLE": 5,
    "TARGET_UNSUPPORTED": 5,
    "INTERNAL_ERROR": 6,
}

STYLE_KEYS = {
    "schema_version", "id", "version", "status", "name", "description",
    "category", "tags", "aliases", "thumbnail", "features", "avoid",
    "suitable_for", "weak_for", "known_failures", "provenance", "quality",
    "replacement_id",
}
TYPOGRAPHY_KEYS = {
    "schema_version", "id", "version", "status", "name", "description",
    "category", "tags", "aliases", "specimen", "recommended_chars",
    "features", "avoid", "affinity", "suitable_for", "weak_for",
    "provenance", "replacement_id",
}
THUMB_KEYS = {"path", "media_type", "alt"}
SPECIMEN_KEYS = {"path", "media_type", "polarity", "alt"}
CHARS_KEYS = {"min", "max"}
AFFINITY_KEYS = {
    "preferred_style_categories", "affinity_tags", "preferred_layouts", "clash_tags",
}
FEATURE_KEYS = {"id", "axis", "tier", "text"}
AVOID_KEYS = {"id", "text"}
PROV_KEYS = {"source_type", "source_ref", "license_ref", "commercial_use", "attribution"}
QUALITY_KEYS = {"review_status", "tested_tool", "tested_at", "evidence_ref"}
SEARCH_KEYS = {"api_version", "operation", "query", "terms", "category", "limit"}
PAIR_KEYS = {
    "api_version", "operation", "style_id", "typography_id",
    "limit", "exclude_styles", "exclude_types",
}
PREPARE_REQUIRED_KEYS = {
    "api_version", "operation", "style_id", "style_version", "mode", "target",
    "strength", "intent", "resolution",
}
PREPARE_KEYS = PREPARE_REQUIRED_KEYS | {"poster"}
POSTER_REQUIRED_KEYS = {"typography_id", "copy"}
POSTER_KEYS = POSTER_REQUIRED_KEYS | {
    "typography_version", "typography_strength", "layout", "use_specimen_reference",
}
COPY_REQUIRED_KEYS = {"headline"}
COPY_KEYS = COPY_REQUIRED_KEYS | {"subheadline", "kicker", "seal_or_badge"}
INTENT_KEYS = {"description", "aspect_ratio", "text_literals", "must_preserve"}
RESOLUTION_REQUIRED_KEYS = {"exclude_features", "exclude_avoid"}
RESOLUTION_KEYS = RESOLUTION_REQUIRED_KEYS | {"exclude_type_features", "exclude_type_avoid"}
EXCLUDE_KEYS = {"id", "reason"}

REQUEST_LIMIT_BYTES = 64 * 1024
STYLE_LIMIT_BYTES = 12 * 1024
THUMB_LIMIT_BYTES = 250 * 1024
JSON_LIMIT_BYTES = 32 * 1024 * 1024
INDEX_KEYS = {"schema_version", "library_version", "source_digest", "styles"}
TYPE_INDEX_KEYS = {"schema_version", "library_version", "source_digest", "typographies"}
ENTRY_KEYS = {
    "id", "version", "status", "name", "description", "category", "tags",
    "aliases", "suitable_for", "thumbnail_path", "thumbnail_alt", "content_hash",
}
LEGACY_ENTRY_KEYS = ENTRY_KEYS - {"suitable_for"}
TYPE_ENTRY_KEYS = {
    "id", "version", "status", "name", "description", "category", "tags",
    "aliases", "suitable_for", "recommended_chars", "preferred_layouts",
    "specimen_path", "specimen_polarity", "specimen_alt", "content_hash",
}

DEFAULT_GARBLED_GUARD_ZH = "乱码文字与伪文字"
DEFAULT_GARBLED_GUARD_EN = "garbled text, gibberish letters, pseudo-text watermarks"
POSTER_WHITELIST_GUARD_ZH = "白名单以外的任何多余文字、伪造设计师签名水印（如@xxx design）、乱码段落与平台界面边框"
POSTER_WHITELIST_GUARD_EN = "any extra text outside whitelist, fake designer watermarks (@xxx design), gibberish paragraphs, UI frames"
SPECIMEN_REF_INSTRUCTION_ZH = "仅提取黑白标准字样卡中的笔画骨架、起收笔势与字组构成节奏来书写白名单文字，严禁抄袭样张示例原词或照搬样张黑白底色"
SPECIMEN_REF_INSTRUCTION_EN = "Use the B&W specimen card strictly for stroke skeleton, brush/serif terminals, and lockup rhythm to render the whitelisted copy; never copy the specimen sample words or its plain B&W background"
MATERIAL_FUSION_ZH = "标题字体的墨色、明度反差与边缘肌理须从当前画面风格色板与材质中自然生长，保持高可读对比，严禁生硬贴入纯黑纯白矩形死底或脱离画面的违和荧光色块"
MATERIAL_FUSION_EN = "Derive title ink color, value contrast, and edge texture naturally from the visual style palette and medium for crisp legibility; never paste a flat black/white box or clashing neon patch"
GARBLED_MARKERS = ("乱码", "伪文字", "gibberish", "garbled")
STRUCTURAL_TYPE_CUES = ("负空间", "闭环", "环纹", "窗格", "篆", "断笔", "镂空", "Stencil")
FLOURISH_TYPE_CUES = ("游丝", "飘带", "丝带", "飞白", "连笔", "S形", "卷曲", "回环", "波浪")
POSTER_SAFETY_COPY = {
    "zh": {
        "structural": "优先保持每个汉字固有笔画拓扑与关键交叉完整清晰，禁止因负空间切割、镂空或环绕构图而减笔、并笔或误变为近似错字；整字须完整落在高对比底色区域，严禁单字横跨明暗突变边界导致半边笔画隐身",
        "structural_avoid": "汉字减笔变形、单字横跨明暗边界隐身",
        "flourish": "延展游丝、飘带、连笔牵丝或装饰弧线仅作外围视觉呼应，严禁穿过、交叉或遮挡副标题英文与导语小字，亦不可在汉字笔画上方叠加易被误读的假笔画",
        "flourish_no_secondary": "延展游丝、飘带、连笔牵丝或装饰弧线仅作外围视觉呼应，不可在汉字笔画上方叠加易被误读的假笔画",
        "flourish_avoid": "装饰弧线穿过英文副标题、笔画上方多余误导弧线",
        "flourish_avoid_no_secondary": "笔画上方多余误导弧线",
        "bleed": "外围请预留充足构图安全余白，确保主体与核心标题居于安全区，便于后续按目标画幅无裁切适配或微调",
    },
    "en": {
        "structural": "Preserve every Chinese character's canonical stroke topology and intersections cleanly; never drop or merge strokes for rings, stencils, or negative-space cuts, and never split a single glyph across an abrupt dark/bright edge",
        "structural_avoid": "dropped or morphed Chinese strokes, character split across light/dark edge",
        "flourish": "Keep decorative swashes, ribbons, and S-curve trails clear of subheadlines and kickers; never intersect English subtitle letters or add ambiguous extra strokes above Chinese characters",
        "flourish_no_secondary": "Keep decorative swashes, ribbons, and S-curve trails as outer accents; never add ambiguous extra strokes above Chinese characters",
        "flourish_avoid": "flourishes crossing subtitle text, false extra strokes above characters",
        "flourish_avoid_no_secondary": "false extra strokes above characters",
        "bleed": "Reserve generous clean outer margins so subjects and headlines stay safely inside the crop box when adapting across host aspect ratios",
    },
}

DEFAULT_SYNONYMS = {
    "schema_version": "1.0",
    "category_labels": {
        "photographic": ["摄影", "照片", "实拍", "photo", "photography", "photographic"],
        "illustration": ["插画", "illustration"],
        "graphic": ["平面", "图形", "graphic"],
        "painting": ["绘画", "画作", "painting"],
        "3d": ["3d", "三维", "立体", "3d渲染"],
    },
    "typography_category_labels": {
        "calligraphy": ["书法", "东方书道", "毛笔", "行草", "榜书", "calligraphy", "brush"],
        "serif_swash": ["宋体", "宋韵游丝", "衬线", "花体", "游丝", "飘带", "serif", "swash"],
        "stone_seal": ["碑拓", "碑拓徽章", "拓印", "篆书", "印章", "老字号", "木刻", "seal"],
        "geometric_modern": ["几何", "几何构成", "等线", "单线", "窄体", "geometric", "monoline"],
        "heavy_display": ["重黑", "锋芒重黑", "粗黑", "黑体", "科技", "潮玩", "heavy", "display"],
        "pop_ornament": ["波普", "波普字组", "泡泡字", "贴纸字", "涂鸦", "光影字", "pop", "bubble"],
    },
    "style_suffixes": ["风格", "画风", "质感", "效果", "风", "系", "调"],
    "typography_suffixes": ["字体", "字形", "艺术字", "标题字", "字效", "字组", "书体", "字", "体"],
    "synonyms": [
        ["国风", "中国风", "中国画", "水墨", "东方"],
        ["赛博朋克", "cyberpunk", "霓虹", "科幻"],
        ["水彩", "watercolor"],
        ["儿童绘本", "绘本", "picture book"],
        ["油画", "厚涂油画", "oil painting"],
        ["胶片", "胶片感", "film"],
        ["黏土", "粘土", "clay"],
    ],
}


class AixError(Exception):
    def __init__(self, code, message, warnings=None):
        super().__init__(message)
        self.code = code
        self.message = message
        self.warnings = list(warnings or [])

    @property
    def exit_code(self):
        return EXIT_CODES.get(self.code, 6)


# --------------------------------------------------------------------------
# JSON loading
# --------------------------------------------------------------------------

def _no_dup_pairs(pairs):
    seen = {}
    for key, value in pairs:
        if key in seen:
            raise ValueError("duplicate key: %s" % key)
        seen[key] = value
    return seen


def _reject_constant(name):
    raise ValueError("invalid JSON constant: %s" % name)


def parse_json_bytes(raw, code, label):
    if raw.startswith(codecs.BOM_UTF8):
        raise AixError(code, "%s 含 UTF-8 BOM，协议禁止。" % label)
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        raise AixError(code, "%s 不是有效的 UTF-8。" % label)
    try:
        result = json.loads(text, object_pairs_hook=_no_dup_pairs, parse_constant=_reject_constant)
        json.dumps(result, ensure_ascii=False).encode("utf-8")
        return result
    except (ValueError, RecursionError) as exc:
        raise AixError(code, "%s 不是合法 JSON：%s" % (label, exc))


def load_json_file(path, code="STYLE_INVALID", label=None, limit=JSON_LIMIT_BYTES):
    path = os.fspath(path)
    label = label or os.path.basename(path)
    if not os.path.isfile(path):
        raise AixError(code, "文件不存在：%s" % label)
    try:
        with open(path, "rb") as handle:
            raw = handle.read(limit + 1)
    except OSError as exc:
        raise AixError(code, "无法读取 %s：%s" % (label, exc))
    if len(raw) > limit:
        raise AixError(code, "%s 超过 %d 字节上限。" % (label, limit))
    return parse_json_bytes(raw, code, label)


def dump_json(obj):
    return json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False) + "\n"


# --------------------------------------------------------------------------
# Paths
# --------------------------------------------------------------------------

def default_skill_root():
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _real(path):
    return os.path.realpath(os.path.abspath(path))


def _is_within(base, candidate):
    try:
        return os.path.normcase(os.path.commonpath([base, candidate])) == os.path.normcase(base)
    except ValueError:
        return False


def safe_child(root, *parts):
    root = _real(root)
    resolved = _real(os.path.join(root, *parts))
    if not _is_within(root, resolved):
        raise AixError("PATH_OUTSIDE_LIBRARY", "解析后的路径位于风格库之外，已拒绝。")
    return resolved


def library_version(root):
    lib = safe_child(root, "library.json")
    data = load_json_file(lib, code="SCHEMA_UNSUPPORTED", label="library.json", limit=8192)
    _check_keys(data, {"library_version", "schema_version", "api_version"},
                "library.json", "SCHEMA_UNSUPPORTED")
    value = data["library_version"]
    if not isinstance(value, str) or not VERSION_RE.fullmatch(value):
        _fail("library_version 必须是三段非负整数。", "SCHEMA_UNSUPPORTED")
    if data["schema_version"] != SCHEMA_VERSION or data["api_version"] != API_VERSION:
        _fail("library.json 的 schema/api 版本不受支持。", "SCHEMA_UNSUPPORTED")
    return value


# --------------------------------------------------------------------------
# ID normalization
# --------------------------------------------------------------------------

def normalize_style_id(raw):
    if not isinstance(raw, str):
        raise AixError("INVALID_STYLE_ID", "风格编号必须是字符串。")
    normalized = unicodedata.normalize("NFKC", raw).strip()
    match = ID_NUM_RE.fullmatch(normalized)
    if not match:
        raise AixError(
            "INVALID_STYLE_ID",
            "无法识别的风格编号：%r。请核对编号；不会自动改用其他编号。" % raw,
        )
    digits = match.group(1)
    if not digits.isascii() or not (1 <= len(digits) <= 8):
        raise AixError("INVALID_STYLE_ID", "风格编号数字部分长度必须在 1～8 位之间。")
    number = int(digits)
    if number == 0 or number > 99999999:
        raise AixError("INVALID_STYLE_ID", "风格编号数值必须在 1～99,999,999 之间。")
    return "Aix%04d" % number


def is_canonical_id(value):
    return isinstance(value, str) and bool(CANON_RE.fullmatch(value)) and value != "Aix0000"


def normalize_typography_id(raw):
    if not isinstance(raw, str):
        raise AixError("INVALID_TYPOGRAPHY_ID", "字体编号必须是字符串。")
    normalized = unicodedata.normalize("NFKC", raw).strip()
    match = TYPE_ID_NUM_RE.fullmatch(normalized)
    if not match:
        raise AixError(
            "INVALID_TYPOGRAPHY_ID",
            "无法识别的字体编号：%r。请使用如 T001、t1、AixT001 格式；不会自动改用其他编号。" % raw,
        )
    digits = match.group(1)
    if not digits.isascii() or not (1 <= len(digits) <= 6):
        raise AixError("INVALID_TYPOGRAPHY_ID", "字体编号数字部分长度必须在 1～6 位之间。")
    number = int(digits)
    if number == 0 or number > 999999:
        raise AixError("INVALID_TYPOGRAPHY_ID", "字体编号数值必须在 1～999,999 之间。")
    return "T%03d" % number


def is_canonical_typography_id(value):
    return isinstance(value, str) and bool(TYPE_CANON_RE.fullmatch(value)) and value != "T000"


# --------------------------------------------------------------------------
# Object validation
# --------------------------------------------------------------------------

def _fail(msg, code="STYLE_INVALID"):
    raise AixError(code, msg)


def _check_str(value, lo, hi, label, code="STYLE_INVALID", reject_blank=True):
    if not isinstance(value, str):
        _fail("%s 必须是字符串。" % label, code)
    if not (lo <= len(value) <= hi):
        _fail("%s 长度必须在 %d～%d 字符之间。" % (label, lo, hi), code)
    if reject_blank and not value.strip():
        _fail("%s 不能为空白。" % label, code)
    return value


def _check_str_list(value, lo_count, hi_count, lo_len, hi_len, label, code="STYLE_INVALID"):
    if not isinstance(value, list):
        _fail("%s 必须是数组。" % label, code)
    if not (lo_count <= len(value) <= hi_count):
        _fail("%s 数量必须在 %d～%d 之间。" % (label, lo_count, hi_count), code)
    seen = set()
    for item in value:
        _check_str(item, lo_len, hi_len, label + " 的项", code)
        if item in seen:
            _fail("%s 不允许重复项：%r。" % (label, item), code)
        seen.add(item)
    return value


def _check_keys(obj, allowed, label, code, required=None):
    if not isinstance(obj, dict):
        _fail("%s 必须是对象。" % label, code)
    unknown = set(obj) - allowed
    if unknown:
        _fail("%s 含未知字段：%s。" % (label, ", ".join(sorted(unknown))), code)
    missing = (allowed if required is None else required) - set(obj)
    if missing:
        _fail("%s 缺少字段：%s。" % (label, ", ".join(sorted(missing))), code)


def _check_date(value, label, code="STYLE_INVALID"):
    if not isinstance(value, str) or not DATE_RE.fullmatch(value):
        _fail("%s 必须是 YYYY-MM-DD。" % label, code)
    try:
        date.fromisoformat(value)
    except ValueError:
        _fail("%s 不是有效日期。" % label, code)


def validate_style_obj(obj, sid):
    _check_keys(obj, STYLE_KEYS, "style.json", "SCHEMA_UNSUPPORTED")
    if obj.get("schema_version") != SCHEMA_VERSION:
        _fail("不支持的 style schema_version：%r。" % obj.get("schema_version"), "SCHEMA_UNSUPPORTED")
    if obj.get("id") != sid:
        _fail("style.json 的 id 与父目录不一致：%r != %r。" % (obj.get("id"), sid))
    if not is_canonical_id(sid):
        _fail("目录名不是规范 ID：%r。" % sid)
    version = obj.get("version")
    if not isinstance(version, str) or not VERSION_RE.fullmatch(version):
        _fail("version 必须是三段非负整数，如 1.0.0。")
    if obj.get("status") not in STATUSES:
        _fail("status 非法：%r。" % obj.get("status"))
    _check_str(obj.get("name"), 1, 60, "name")
    _check_str(obj.get("description"), 1, 240, "description")
    if obj.get("category") not in CATEGORIES:
        _fail("category 非法：%r。" % obj.get("category"))
    _check_str_list(obj.get("tags"), 1, 12, 1, 24, "tags")
    aliases = _check_str_list(obj.get("aliases"), 0, 8, 1, 60, "aliases")
    for alias in aliases:
        try:
            normalize_style_id(alias)
        except AixError:
            continue
        _fail("aliases 不得占用他人的规范 ID：%r。" % alias)

    thumb = obj.get("thumbnail")
    _check_keys(thumb, THUMB_KEYS, "thumbnail", "STYLE_INVALID")
    if thumb.get("path") != "thumbnail.webp":
        _fail("thumbnail.path 必须固定为 thumbnail.webp。")
    if thumb.get("media_type") != "image/webp":
        _fail("thumbnail.media_type 必须固定为 image/webp。")
    _check_str(thumb.get("alt"), 1, 180, "thumbnail.alt")

    features = obj.get("features")
    if not isinstance(features, list) or not (2 <= len(features) <= 10):
        _fail("features 必须是 2～10 个元素的数组。")
    seen_fids = set()
    has_core = False
    for feature in features:
        _check_keys(feature, FEATURE_KEYS, "features 元素", "STYLE_INVALID")
        fid = feature.get("id")
        if not isinstance(fid, str) or not FEATURE_ID_RE.fullmatch(fid):
            _fail("features.id 必须是 F 加两位数字，如 F01。")
        if fid in seen_fids:
            _fail("features.id 重复：%s。" % fid)
        seen_fids.add(fid)
        if feature.get("axis") not in AXES:
            _fail("features.axis 非法：%r。" % feature.get("axis"))
        if feature.get("tier") not in TIERS:
            _fail("features.tier 非法：%r。" % feature.get("tier"))
        _check_str(feature.get("text"), 1, 240, "features.text")
        if feature.get("tier") == "core":
            has_core = True
    if not has_core:
        _fail("features 至少需要一个 core 组件。")

    avoid = obj.get("avoid")
    if not isinstance(avoid, list) or not (0 <= len(avoid) <= 8):
        _fail("avoid 必须是 0～8 个元素的数组。")
    seen_nids = set()
    for item in avoid:
        _check_keys(item, AVOID_KEYS, "avoid 元素", "STYLE_INVALID")
        nid = item.get("id")
        if not isinstance(nid, str) or not AVOID_ID_RE.fullmatch(nid):
            _fail("avoid.id 必须是 N 加两位数字，如 N01。")
        if nid in seen_nids:
            _fail("avoid.id 重复：%s。" % nid)
        seen_nids.add(nid)
        _check_str(item.get("text"), 1, 160, "avoid.text")

    _check_str_list(obj.get("suitable_for"), 1, 6, 1, 80, "suitable_for")
    _check_str_list(obj.get("weak_for"), 0, 6, 1, 80, "weak_for")
    _check_str_list(obj.get("known_failures"), 0, 6, 1, 200, "known_failures")

    prov = obj.get("provenance")
    _check_keys(prov, PROV_KEYS, "provenance", "STYLE_INVALID")
    if prov.get("source_type") not in SOURCE_TYPES:
        _fail("provenance.source_type 非法。")
    if prov.get("commercial_use") not in COMMERCIAL:
        _fail("provenance.commercial_use 非法。")
    for key in ("source_ref", "license_ref", "attribution"):
        value = prov.get(key)
        if value is not None and not isinstance(value, str):
            _fail("provenance.%s 必须是字符串或 null。" % key)

    quality = obj.get("quality")
    _check_keys(quality, QUALITY_KEYS, "quality", "STYLE_INVALID")
    if quality.get("review_status") not in REVIEW_STATUS:
        _fail("quality.review_status 非法。")
    tested_at = quality.get("tested_at")
    if tested_at is not None:
        _check_date(tested_at, "quality.tested_at")
    for key in ("tested_tool", "evidence_ref"):
        value = quality.get(key)
        if value is not None and not isinstance(value, str):
            _fail("quality.%s 必须是字符串或 null。" % key)

    if obj.get("status") == "active":
        for key in ("source_ref", "license_ref"):
            if not isinstance(prov[key], str) or not prov[key].strip():
                _fail("active 风格必须提供非空 provenance.%s。" % key)
        if quality.get("review_status") != "passed":
            _fail("active 风格要求 quality.review_status=passed。")
        for key in ("tested_tool", "tested_at", "evidence_ref"):
            if not isinstance(quality[key], str) or not quality[key].strip():
                _fail("active 风格要求 quality.%s 非空。" % key)

    replacement = obj.get("replacement_id")
    if replacement is not None:
        if not isinstance(replacement, str) or not is_canonical_id(replacement):
            _fail("replacement_id 必须是规范 ID 或 null。")
        if replacement == sid:
            _fail("replacement_id 不允许自指。")
    return obj


def validate_typography_obj(obj, tid):
    err = "TYPOGRAPHY_INVALID"
    _check_keys(obj, TYPOGRAPHY_KEYS, "type.json", "SCHEMA_UNSUPPORTED")
    if obj.get("schema_version") != SCHEMA_VERSION:
        _fail("不支持的 typography schema_version：%r。" % obj.get("schema_version"), "SCHEMA_UNSUPPORTED")
    if obj.get("id") != tid:
        _fail("type.json 的 id 与父目录不一致：%r != %r。" % (obj.get("id"), tid), err)
    if not is_canonical_typography_id(tid):
        _fail("目录名不是规范字体 ID：%r。" % tid, err)
    version = obj.get("version")
    if not isinstance(version, str) or not VERSION_RE.fullmatch(version):
        _fail("version 必须是三段非负整数，如 1.0.0。", err)
    if obj.get("status") not in STATUSES:
        _fail("status 非法：%r。" % obj.get("status"), err)
    _check_str(obj.get("name"), 1, 60, "name", err)
    _check_str(obj.get("description"), 1, 240, "description", err)
    if obj.get("category") not in TYPE_CATEGORIES:
        _fail("typography category 非法：%r。" % obj.get("category"), err)
    _check_str_list(obj.get("tags"), 1, 12, 1, 24, "tags", err)
    aliases = _check_str_list(obj.get("aliases"), 0, 8, 1, 60, "aliases", err)
    for alias in aliases:
        try:
            normalize_typography_id(alias)
        except AixError:
            continue
        _fail("aliases 不得占用规范字体 ID：%r。" % alias, err)

    spec = obj.get("specimen")
    _check_keys(spec, SPECIMEN_KEYS, "specimen", err)
    if spec.get("path") != "specimen.webp":
        _fail("specimen.path 必须固定为 specimen.webp。", err)
    if spec.get("media_type") != "image/webp":
        _fail("specimen.media_type 必须固定为 image/webp。", err)
    if spec.get("polarity") not in POLARITIES:
        _fail("specimen.polarity 非法：%r。" % spec.get("polarity"), err)
    _check_str(spec.get("alt"), 1, 180, "specimen.alt", err)

    chars = obj.get("recommended_chars")
    _check_keys(chars, CHARS_KEYS, "recommended_chars", err)
    c_min, c_max = chars.get("min"), chars.get("max")
    if type(c_min) is not int or type(c_max) is not int or not (1 <= c_min <= c_max <= 30):
        _fail("recommended_chars 需满足 1 <= min <= max <= 30 的整数。", err)

    features = obj.get("features")
    if not isinstance(features, list) or not (2 <= len(features) <= 10):
        _fail("features 必须是 2～10 个元素的数组。", err)
    seen_fids = set()
    has_core = False
    for feature in features:
        _check_keys(feature, FEATURE_KEYS, "features 元素", err)
        fid = feature.get("id")
        if not isinstance(fid, str) or not FEATURE_ID_RE.fullmatch(fid):
            _fail("features.id 必须是 F 加两位数字，如 F01。", err)
        if fid in seen_fids:
            _fail("features.id 重复：%s。" % fid, err)
        seen_fids.add(fid)
        if feature.get("axis") not in TYPE_AXES:
            _fail("typography features.axis 非法：%r。" % feature.get("axis"), err)
        if feature.get("tier") not in TIERS:
            _fail("features.tier 非法：%r。" % feature.get("tier"), err)
        _check_str(feature.get("text"), 1, 240, "features.text", err)
        if feature.get("tier") == "core":
            has_core = True
    if not has_core:
        _fail("typography features 至少需要一个 core 组件。", err)

    avoid = obj.get("avoid")
    if not isinstance(avoid, list) or not (0 <= len(avoid) <= 8):
        _fail("avoid 必须是 0～8 个元素的数组。", err)
    seen_nids = set()
    for item in avoid:
        _check_keys(item, AVOID_KEYS, "avoid 元素", err)
        nid = item.get("id")
        if not isinstance(nid, str) or not AVOID_ID_RE.fullmatch(nid):
            _fail("avoid.id 必须是 N 加两位数字，如 N01。", err)
        if nid in seen_nids:
            _fail("avoid.id 重复：%s。" % nid, err)
        seen_nids.add(nid)
        _check_str(item.get("text"), 1, 160, "avoid.text", err)

    affinity = obj.get("affinity")
    _check_keys(affinity, AFFINITY_KEYS, "affinity", err)
    pref_cats = _check_str_list(affinity.get("preferred_style_categories"), 1, 5, 1, 24,
                                "affinity.preferred_style_categories", err)
    for cat in pref_cats:
        if cat not in CATEGORIES:
            _fail("preferred_style_categories 含未知风格分类：%r。" % cat, err)
    _check_str_list(affinity.get("affinity_tags"), 1, 16, 1, 24, "affinity.affinity_tags", err)
    pref_layouts = _check_str_list(affinity.get("preferred_layouts"), 1, 6, 1, 32,
                                   "affinity.preferred_layouts", err)
    for lid in pref_layouts:
        if lid not in POSTER_LAYOUTS:
            _fail("preferred_layouts 含未知版式：%r。" % lid, err)
    _check_str_list(affinity.get("clash_tags"), 0, 12, 1, 24, "affinity.clash_tags", err)

    _check_str_list(obj.get("suitable_for"), 1, 6, 1, 80, "suitable_for", err)
    _check_str_list(obj.get("weak_for"), 0, 6, 1, 80, "weak_for", err)

    prov = obj.get("provenance")
    _check_keys(prov, PROV_KEYS, "provenance", err)
    if prov.get("source_type") not in SOURCE_TYPES:
        _fail("provenance.source_type 非法。", err)
    if prov.get("commercial_use") not in COMMERCIAL:
        _fail("provenance.commercial_use 非法。", err)
    for key in ("source_ref", "license_ref", "attribution"):
        value = prov.get(key)
        if value is not None and not isinstance(value, str):
            _fail("provenance.%s 必须是字符串或 null。" % key, err)
    if obj.get("status") == "active":
        for key in ("source_ref", "license_ref"):
            if not isinstance(prov[key], str) or not prov[key].strip():
                _fail("active 字体必须提供非空 provenance.%s。" % key, err)

    replacement = obj.get("replacement_id")
    if replacement is not None:
        if not isinstance(replacement, str) or not is_canonical_typography_id(replacement):
            _fail("replacement_id 必须是规范字体 ID 或 null。", err)
        if replacement == tid:
            _fail("replacement_id 不允许自指。", err)
    return obj


def _check_style_usable(obj, sid, requested_version=None):
    if requested_version is not None and obj["version"] != requested_version:
        raise AixError(
            "STYLE_VERSION_UNAVAILABLE",
            "风格 %s 的版本 %s 不在当前包内（可用版本 %s）。不会静默使用最新版本。"
            % (sid, requested_version, obj["version"]),
        )
    status = obj["status"]
    if status == "draft":
        raise AixError("STYLE_NOT_ACTIVE", "风格 %s 尚未发布（draft），不用于普通调用。" % sid)
    if status == "deprecated":
        warnings = []
        if obj.get("replacement_id"):
            replacement = obj["replacement_id"]
            warnings.append({
                "code": "REPLACEMENT_SUGGESTED",
                "message": "风格 %s 已弃用，已登记替代 %s，仅供参考，仍需你确认。" % (sid, replacement),
                "related_ids": [replacement],
            })
        raise AixError("STYLE_DEPRECATED", "风格 %s 已弃用。" % sid, warnings=warnings)


def _check_typography_usable(obj, tid, requested_version=None):
    if requested_version is not None and obj["version"] != requested_version:
        raise AixError(
            "TYPOGRAPHY_VERSION_UNAVAILABLE",
            "字体 %s 的版本 %s 不在当前包内（可用版本 %s）。不会静默使用最新版本。"
            % (tid, requested_version, obj["version"]),
        )
    status = obj["status"]
    if status == "draft":
        raise AixError("TYPOGRAPHY_NOT_ACTIVE", "字体 %s 尚未发布（draft），不用于普通调用。" % tid)
    if status == "deprecated":
        warnings = []
        if obj.get("replacement_id"):
            replacement = obj["replacement_id"]
            warnings.append({
                "code": "REPLACEMENT_SUGGESTED",
                "message": "字体 %s 已弃用，已登记替代 %s，仅供参考，仍需你确认。" % (tid, replacement),
                "related_ids": [replacement],
            })
        raise AixError("TYPOGRAPHY_DEPRECATED", "字体 %s 已弃用。" % tid, warnings=warnings)


def style_paths(root, sid):
    directory = safe_child(root, "styles", sid)
    return (
        directory,
        safe_child(root, "styles", sid, "style.json"),
        safe_child(root, "styles", sid, "thumbnail.webp"),
    )


def typography_paths(root, tid):
    directory = safe_child(root, "typography", tid)
    return (
        directory,
        safe_child(root, "typography", tid, "type.json"),
        safe_child(root, "typography", tid, "specimen.webp"),
    )


def read_style(root, sid):
    _, style_file, thumb_file = style_paths(root, sid)
    if not os.path.isfile(style_file):
        raise AixError("STYLE_NOT_FOUND", "风格 %s 不存在。请核对编号；不会自动改用其他风格。" % sid)
    obj = load_json_file(style_file, code="STYLE_INVALID", label="styles/%s/style.json" % sid,
                         limit=STYLE_LIMIT_BYTES)
    validate_style_obj(obj, sid)
    if not os.path.isfile(thumb_file):
        raise AixError("ASSET_MISSING", "风格 %s 的缩略图缺失或不存在。" % sid)
    try:
        with open(thumb_file, "rb") as handle:
            thumb_bytes = handle.read(THUMB_LIMIT_BYTES + 1)
    except OSError as exc:
        raise AixError("ASSET_MISSING", "无法读取风格 %s 的缩略图：%s" % (sid, exc))
    if not thumb_bytes or len(thumb_bytes) > THUMB_LIMIT_BYTES:
        _fail("风格 %s 的缩略图为空或超过 250 KiB。" % sid, "ASSET_MISSING")
    return obj, thumb_bytes


def read_typography(root, tid):
    _, type_file, spec_file = typography_paths(root, tid)
    if not os.path.isfile(type_file):
        raise AixError("TYPOGRAPHY_NOT_FOUND", "字体 %s 不存在。请核对编号；不会自动改用其他字体。" % tid)
    obj = load_json_file(type_file, code="TYPOGRAPHY_INVALID", label="typography/%s/type.json" % tid,
                         limit=STYLE_LIMIT_BYTES)
    validate_typography_obj(obj, tid)
    if not os.path.isfile(spec_file):
        raise AixError("ASSET_MISSING", "字体 %s 的黑白标准字样卡缺失或不存在。" % tid)
    try:
        with open(spec_file, "rb") as handle:
            spec_bytes = handle.read(THUMB_LIMIT_BYTES + 1)
    except OSError as exc:
        raise AixError("ASSET_MISSING", "无法读取字体 %s 的字样卡：%s" % (tid, exc))
    if not spec_bytes or len(spec_bytes) > THUMB_LIMIT_BYTES:
        _fail("字体 %s 的字样卡为空或超过 250 KiB。" % tid, "ASSET_MISSING")
    return obj, spec_bytes


def content_hash(obj, asset_bytes):
    normalized = json.dumps(
        obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False
    ).encode("utf-8")
    digest = hashlib.sha256()
    digest.update(normalized)
    digest.update(b"\n")
    digest.update(asset_bytes)
    return digest.hexdigest()


def style_content_hash(root, sid):
    obj, thumb_bytes = read_style(root, sid)
    return content_hash(obj, thumb_bytes)


# --------------------------------------------------------------------------
# Request validation
# --------------------------------------------------------------------------

def validate_request_obj(obj, operation):
    if operation in ("search", "type-search"):
        _check_keys(obj, SEARCH_KEYS, "request", "INVALID_REQUEST")
    elif operation == "pair":
        _check_keys(obj, PAIR_KEYS, "request", "INVALID_REQUEST",
                    required={"api_version", "operation", "limit"})
    else:
        _check_keys(obj, PREPARE_KEYS, "request", "INVALID_REQUEST", required=PREPARE_REQUIRED_KEYS)

    if obj.get("api_version") != API_VERSION:
        _fail("不支持的 api_version：%r。" % obj.get("api_version"), "SCHEMA_UNSUPPORTED")
    if obj.get("operation") != operation:
        _fail("request.operation 必须为 %r。" % operation, "INVALID_REQUEST")

    if operation in ("search", "type-search"):
        _check_str(obj.get("query"), 1, 500, "query", "INVALID_REQUEST")
        _check_str_list(obj.get("terms"), 1, 8, 1, 40, "terms", "INVALID_REQUEST")
        category = obj.get("category")
        valid_cats = CATEGORIES if operation == "search" else TYPE_CATEGORIES
        if category is not None and category not in valid_cats:
            _fail("category 非法。", "INVALID_REQUEST")
        limit = obj.get("limit")
        if not isinstance(limit, int) or isinstance(limit, bool) or not (1 <= limit <= 5):
            _fail("limit 必须是 1～5 的整数。", "INVALID_REQUEST")
        return obj

    if operation == "pair":
        sid = obj.get("style_id")
        tid = obj.get("typography_id")
        if (sid is None) == (tid is None):
            _fail("pair 必须且只能指定 style_id 或 typography_id 之一。", "INVALID_REQUEST")
        if sid is not None:
            _check_str(sid, 1, 64, "style_id", "INVALID_REQUEST")
        if tid is not None:
            _check_str(tid, 1, 64, "typography_id", "INVALID_REQUEST")
        limit = obj.get("limit")
        if not isinstance(limit, int) or isinstance(limit, bool) or not (1 <= limit <= 5):
            _fail("limit 必须是 1～5 的整数。", "INVALID_REQUEST")
        for key in ("exclude_styles", "exclude_types"):
            if key in obj:
                _check_str_list(obj.get(key), 0, 500, 1, 64, key, "INVALID_REQUEST")
        return obj

    poster = obj.get("poster")
    has_poster = poster is not None
    if has_poster:
        _check_keys(poster, POSTER_KEYS, "poster", "INVALID_REQUEST", required=POSTER_REQUIRED_KEYS)
        _check_str(poster.get("typography_id"), 1, 64, "poster.typography_id", "INVALID_REQUEST")
        t_ver = poster.get("typography_version")
        if t_ver is not None and not (isinstance(t_ver, str) and VERSION_RE.fullmatch(t_ver)):
            _fail("poster.typography_version 必须是三段版本或 null。", "INVALID_REQUEST")
        t_str = poster.get("typography_strength")
        if t_str is not None and t_str not in STRENGTHS:
            _fail("poster.typography_strength 必须是 light/balanced/strong 或 null。", "INVALID_REQUEST")
        layout = poster.get("layout")
        if layout is not None and layout not in POSTER_LAYOUTS:
            _fail("poster.layout 非法：%r。" % layout, "INVALID_REQUEST")
        use_ref = poster.get("use_specimen_reference", False)
        if not isinstance(use_ref, bool):
            _fail("poster.use_specimen_reference 必须是布尔值。", "INVALID_REQUEST")
        copy_obj = poster.get("copy")
        _check_keys(copy_obj, COPY_KEYS, "poster.copy", "INVALID_REQUEST", required=COPY_REQUIRED_KEYS)
        _check_str(copy_obj.get("headline"), 1, 120, "poster.copy.headline", "INVALID_REQUEST")
        for opt_key, max_len in (("subheadline", 200), ("kicker", 200), ("seal_or_badge", 40)):
            val = copy_obj.get(opt_key)
            if val is not None:
                _check_str(val, 1, max_len, "poster.copy." + opt_key, "INVALID_REQUEST")

    if obj.get("style_id") is None:
        if not has_poster:
            _fail("style_id 必须是字符串。", "INVALID_REQUEST")
    else:
        _check_str(obj.get("style_id"), 1, 64, "style_id", "INVALID_REQUEST")

    style_version = obj.get("style_version")
    if style_version is not None and not (isinstance(style_version, str) and VERSION_RE.fullmatch(style_version)):
        _fail("style_version 必须是三段版本或 null。", "INVALID_REQUEST")
    if obj.get("style_id") is None and style_version is not None:
        _fail("未指定 style_id 时 style_version 必须为 null。", "INVALID_REQUEST")
    if obj.get("mode") not in MODES:
        _fail("mode 必须是 prompt 或 generate。", "INVALID_REQUEST")
    if obj.get("target") not in TARGETS:
        _fail("target 不受支持：%r。" % obj.get("target"), "TARGET_UNSUPPORTED")
    if obj.get("strength") not in STRENGTHS:
        _fail("strength 必须是 light/balanced/strong。", "INVALID_REQUEST")

    intent = obj.get("intent")
    _check_keys(intent, INTENT_KEYS, "intent", "INVALID_REQUEST")
    _check_str(intent.get("description"), 1, 4000, "intent.description", "INVALID_REQUEST")
    ratio = intent.get("aspect_ratio")
    if ratio is not None:
        normalize_ratio(ratio)
    _check_str_list(intent.get("text_literals"), 0, 10, 1, 200, "intent.text_literals", "INVALID_REQUEST")
    _check_str_list(intent.get("must_preserve"), 0, 12, 1, 200, "intent.must_preserve", "INVALID_REQUEST")

    resolution = obj.get("resolution")
    _check_keys(resolution, RESOLUTION_KEYS, "resolution", "INVALID_REQUEST",
                required=RESOLUTION_REQUIRED_KEYS)
    for key in ("exclude_features", "exclude_avoid", "exclude_type_features", "exclude_type_avoid"):
        if key not in resolution:
            continue
        items = resolution.get(key)
        if not isinstance(items, list):
            _fail("resolution.%s 必须是数组。" % key, "INVALID_REQUEST")
        seen = set()
        for item in items:
            _check_keys(item, EXCLUDE_KEYS, "resolution.%s 元素" % key, "INVALID_REQUEST")
            item_id = _check_str(item.get("id"), 1, 64, "排除项 id", "INVALID_REQUEST")
            if item_id in seen:
                _fail("排除项 id 重复：%s。" % item_id, "INVALID_REQUEST")
            seen.add(item_id)
            _check_str(item.get("reason"), 1, 200, "排除原因", "INVALID_REQUEST")
    return obj


def load_request(path):
    if path == "-":
        stream = getattr(sys.stdin, "buffer", None)
        if stream is None:
            raw = sys.stdin.read(REQUEST_LIMIT_BYTES + 1).encode("utf-8")
        else:
            raw = stream.read(REQUEST_LIMIT_BYTES + 1)
        if len(raw) > REQUEST_LIMIT_BYTES:
            raise AixError("INVALID_REQUEST", "request 超过 %d 字节上限。" % REQUEST_LIMIT_BYTES)
        return parse_json_bytes(raw, "INVALID_REQUEST", "stdin request")
    return load_json_file(path, "INVALID_REQUEST", "request", limit=REQUEST_LIMIT_BYTES)


def normalize_ratio(value):
    if not isinstance(value, str):
        _fail("aspect_ratio 必须是比例字符串或 null。", "INVALID_REQUEST")
    match = RATIO_RE.fullmatch(value)
    if not match:
        _fail("aspect_ratio 格式非法：%r。" % value, "INVALID_REQUEST")
    left, right = int(match.group(1)), int(match.group(2))
    if not (1 <= left <= 100 and 1 <= right <= 100):
        _fail("aspect_ratio 分子分母必须各在 1～100 之间。", "INVALID_REQUEST")
    divisor = math.gcd(left, right)
    return "%d:%d" % (left // divisor, right // divisor)


def _clean_clause(text):
    return text.strip().rstrip("。；;.")


def _parse_int_option(raw, name, lo, hi=None):
    if not isinstance(raw, str) or not re.fullmatch(r"[0-9]+", raw.strip()):
        raise AixError("INVALID_REQUEST", "--%s 必须是非负整数。" % name)
    value = int(raw.strip())
    if value < lo or (hi is not None and value > hi):
        bound = "%d～%d" % (lo, hi) if hi is not None else "≥%d" % lo
        raise AixError("INVALID_REQUEST", "--%s 取值必须为 %s。" % (name, bound))
    return value


def _count_headline_units(headline):
    """Count visual glyph units (each CJK char = 1, each contiguous ASCII word = 1)."""
    cjk = 0
    in_ascii = False
    words = 0
    for ch in headline.strip():
        if ch.isspace() or ch in "·•—-—/|,，。！!？?：:“”\"'《》〈〉（）()":
            in_ascii = False
            continue
        if ord(ch) > 127:
            cjk += 1
            in_ascii = False
        else:
            if not in_ascii:
                words += 1
                in_ascii = True
    return max(1, cjk + words)


# --------------------------------------------------------------------------
# Search scoring & synonyms
# --------------------------------------------------------------------------

def norm_text(value):
    if not isinstance(value, str):
        return ""
    normalized = unicodedata.normalize("NFKC", value).casefold()
    return " ".join(normalized.split())


def _compile_synonyms(raw, domain="style"):
    cat_source = CATEGORIES if domain == "style" else TYPE_CATEGORIES
    label_key = "category_labels" if domain == "style" else "typography_category_labels"
    suffix_key = "style_suffixes" if domain == "style" else "typography_suffixes"

    cat_labels = {}
    vocab = set()
    for cat in cat_source:
        labels = {norm_text(cat)}
        for item in raw.get(label_key, {}).get(cat, []):
            token = norm_text(item)
            if token:
                labels.add(token)
                if len(token) >= 2:
                    vocab.add(token)
        cat_labels[cat] = labels

    synonym_map = collections.defaultdict(set)
    for group in raw.get("synonyms", []):
        normed = [norm_text(item) for item in group if norm_text(item)]
        for token in normed:
            if len(token) >= 2:
                vocab.add(token)
            for other in normed:
                if other != token:
                    synonym_map[token].add(other)

    raw_suffixes = raw.get(suffix_key) or DEFAULT_SYNONYMS.get(suffix_key, [])
    suffixes = tuple(sorted(
        {norm_text(s) for s in raw_suffixes if norm_text(s)},
        key=len, reverse=True,
    ))
    return {
        "category_labels": cat_labels,
        "synonym_map": dict(synonym_map),
        "style_suffixes": suffixes,
        "base_vocab": vocab,
    }


def load_synonyms(root, domain="style"):
    path = safe_child(root, "references", "synonyms.json")
    if not os.path.isfile(path):
        return _compile_synonyms(DEFAULT_SYNONYMS, domain=domain)
    raw = load_json_file(path, code="STYLE_INVALID", label="references/synonyms.json", limit=256 * 1024)
    if not isinstance(raw, dict):
        _fail("references/synonyms.json 必须是对象。")
    return _compile_synonyms(raw, domain=domain)


def _single_term_score(term, entry, cat_labels):
    if not term:
        return 0
    name = norm_text(entry.get("name", ""))
    aliases = [norm_text(a) for a in entry.get("aliases", [])]
    tags = [norm_text(t) for t in entry.get("tags", [])]
    suitable = [norm_text(s) for s in entry.get("suitable_for", [])]
    category = entry.get("category", "")
    description = norm_text(entry.get("description", ""))

    best = 0
    if term == name or term in aliases:
        best = max(best, 10)
    if term in tags:
        best = max(best, 8)
    if term in suitable:
        best = max(best, 7)
    if term in cat_labels.get(category, ()):
        best = max(best, 6)
    if term in name or any(term in alias for alias in aliases):
        best = max(best, 5)
    if any(term in tag for tag in tags):
        best = max(best, 4)
    if any(term in item for item in suitable):
        best = max(best, 4)
    if term in description:
        best = max(best, 2)
    return best


def _extract_phrase_subterms(term, vocab, suffixes):
    if len(term) < 4:
        return []
    for suffix in suffixes:
        if term.endswith(suffix) and len(term) - len(suffix) >= 2:
            stem = term[:-len(suffix)].strip()
            if stem in vocab:
                return [stem]
    sorted_vocab = sorted((w for w in vocab if 2 <= len(w) < len(term) and w in term),
                          key=lambda w: (-len(w), w))
    if not sorted_vocab:
        return []
    taken = [False] * len(term)
    found = []
    for word in sorted_vocab:
        start = 0
        while True:
            pos = term.find(word, start)
            if pos == -1:
                break
            end = pos + len(word)
            if not any(taken[pos:end]):
                for idx in range(pos, end):
                    taken[idx] = True
                found.append((pos, word))
                break
            start = pos + 1
    covered = sum(taken)
    if len(found) >= 2 and covered / len(term) >= 0.5:
        found.sort(key=lambda item: item[0])
        return [word for _, word in found]
    return []


def term_score(term, entry, syn_data=None, vocab=None):
    syn_data = syn_data or _compile_synonyms(DEFAULT_SYNONYMS)
    cat_labels = syn_data["category_labels"]
    synonym_map = syn_data["synonym_map"]

    direct = _single_term_score(term, entry, cat_labels)
    syn_best = 0
    for alt in synonym_map.get(term, ()):
        alt_score = _single_term_score(alt, entry, cat_labels)
        if alt_score > 0:
            syn_best = max(syn_best, (alt_score * 3) // 4)
    best = max(direct, syn_best)
    if best > 0:
        return best

    if vocab:
        subterms = _extract_phrase_subterms(term, vocab, syn_data["style_suffixes"])
        if subterms:
            sub_scores = []
            for sub in subterms:
                s_direct = _single_term_score(sub, entry, cat_labels)
                s_syn = 0
                for alt in synonym_map.get(sub, ()):
                    sc = _single_term_score(alt, entry, cat_labels)
                    if sc > 0:
                        s_syn = max(s_syn, (sc * 3) // 4)
                sub_scores.append(max(s_direct, s_syn))
            strong = sorted((s for s in sub_scores if s >= 4), reverse=True)
            if len(subterms) == 1 and strong:
                return min(6, (strong[0] * 3) // 4)
            if len(strong) >= 2:
                return min(8, (strong[0] * 3) // 4 + strong[1] // 3)
            if len(strong) == 1 and len(subterms) == 2:
                return 4
    return 0


def score_entry(terms, entry, syn_data=None, vocab=None):
    per_term = [(term, term_score(term, entry, syn_data, vocab)) for term in terms]
    if not any(value >= 4 for _, value in per_term):
        return 0, []
    total = 0
    matched = []
    for term, value in per_term:
        if value >= 3:
            total += value
            matched.append(term)
    return total, matched


def build_reason(matched):
    if not matched:
        return "无有效字段命中"
    return "命中检索词：" + "、".join(matched)


# --------------------------------------------------------------------------
# Indexes (Styles + Typography)
# --------------------------------------------------------------------------

def index_path(root):
    return safe_child(root, "catalog", "index.json")


def typography_index_path(root):
    return safe_child(root, "catalog", "typography.json")


def style_directory_ids(root):
    styles_dir = safe_child(root, "styles")
    if not os.path.isdir(styles_dir):
        return []
    ids = []
    for name in os.listdir(styles_dir):
        safe_child(root, "styles", name)
        if not os.path.isdir(os.path.join(styles_dir, name)):
            continue
        if not is_canonical_id(name):
            _fail("styles 下存在非规范 ID 目录：%r。" % name)
        ids.append(name)
    return sorted(ids, key=lambda value: int(value[3:]))


def typography_directory_ids(root):
    typo_dir = safe_child(root, "typography")
    if not os.path.isdir(typo_dir):
        return []
    ids = []
    for name in os.listdir(typo_dir):
        safe_child(root, "typography", name)
        if not os.path.isdir(os.path.join(typo_dir, name)):
            continue
        if not is_canonical_typography_id(name):
            _fail("typography 下存在非规范 ID 目录：%r。" % name, "TYPOGRAPHY_INVALID")
        ids.append(name)
    return sorted(ids, key=lambda value: int(value[1:]))


def source_digest(entries):
    digest = hashlib.sha256()
    for entry in entries:
        line = "%s %s %s\n" % (entry["id"], entry["version"], entry["content_hash"])
        digest.update(line.encode("utf-8"))
    return digest.hexdigest()


def entry_for_style(obj, thumb_bytes, include_suitable=True):
    sid = obj["id"]
    entry = {
        "id": sid,
        "version": obj["version"],
        "status": obj["status"],
        "name": obj["name"],
        "description": obj["description"],
        "category": obj["category"],
        "tags": list(obj["tags"]),
        "aliases": list(obj["aliases"]),
        "thumbnail_path": "styles/%s/thumbnail.webp" % sid,
        "thumbnail_alt": obj["thumbnail"]["alt"],
        "content_hash": content_hash(obj, thumb_bytes),
    }
    if include_suitable:
        entry["suitable_for"] = list(obj["suitable_for"])
    return entry


def entry_for_typography(obj, spec_bytes):
    tid = obj["id"]
    return {
        "id": tid,
        "version": obj["version"],
        "status": obj["status"],
        "name": obj["name"],
        "description": obj["description"],
        "category": obj["category"],
        "tags": list(obj["tags"]),
        "aliases": list(obj["aliases"]),
        "suitable_for": list(obj["suitable_for"]),
        "recommended_chars": dict(obj["recommended_chars"]),
        "preferred_layouts": list(obj["affinity"]["preferred_layouts"]),
        "specimen_path": "typography/%s/specimen.webp" % tid,
        "specimen_polarity": obj["specimen"]["polarity"],
        "specimen_alt": obj["specimen"]["alt"],
        "content_hash": content_hash(obj, spec_bytes),
    }


def collect_style_records(root, include_suitable=True):
    records = []
    for sid in style_directory_ids(root):
        obj, thumb_bytes = read_style(root, sid)
        records.append((sid, obj, thumb_bytes, entry_for_style(obj, thumb_bytes, include_suitable=include_suitable)))
    return records


def collect_typography_records(root):
    records = []
    for tid in typography_directory_ids(root):
        obj, spec_bytes = read_typography(root, tid)
        records.append((tid, obj, spec_bytes, entry_for_typography(obj, spec_bytes)))
    return records


def collect_entries(root, include_suitable=True):
    return [record[3] for record in collect_style_records(root, include_suitable=include_suitable)]


def build_index_payload(root, entries=None, include_suitable=True):
    if entries is None:
        entries = collect_entries(root, include_suitable=include_suitable)
    return {
        "schema_version": SCHEMA_VERSION,
        "library_version": library_version(root),
        "source_digest": source_digest(entries),
        "styles": entries,
    }


def build_typography_index_payload(root, entries=None):
    if entries is None:
        entries = [rec[3] for rec in collect_typography_records(root)]
    return {
        "schema_version": SCHEMA_VERSION,
        "library_version": library_version(root),
        "source_digest": source_digest(entries),
        "typographies": entries,
    }


def read_index(root, allow_legacy=False):
    path = index_path(root)
    if not os.path.isfile(path):
        raise AixError("INDEX_MISSING", "搜索索引缺失，请由维护者运行 build-index。")
    index = load_json_file(path, "INDEX_STALE", "catalog/index.json")
    _check_keys(index, INDEX_KEYS, "catalog", "INDEX_STALE")
    if index["schema_version"] != SCHEMA_VERSION:
        _fail("索引 schema_version 不受支持。", "SCHEMA_UNSUPPORTED")
    if index["library_version"] != library_version(root):
        _fail("索引 library_version 与源不一致。", "INDEX_STALE")
    entries = index["styles"]
    if not isinstance(entries, list):
        _fail("索引 styles 必须是数组。", "INDEX_STALE")
    ids = []
    for entry in entries:
        if allow_legacy and isinstance(entry, dict) and "suitable_for" not in entry:
            _check_keys(entry, LEGACY_ENTRY_KEYS, "索引记录", "INDEX_STALE")
        else:
            _check_keys(entry, ENTRY_KEYS, "索引记录", "INDEX_STALE")
            _check_str_list(entry["suitable_for"], 1, 6, 1, 80, "索引 suitable_for", "INDEX_STALE")
        sid = entry["id"]
        if not is_canonical_id(sid):
            _fail("索引 ID 非法。", "INDEX_STALE")
        ids.append(sid)
        if not isinstance(entry["version"], str) or not VERSION_RE.fullmatch(entry["version"]):
            _fail("索引版本非法。", "INDEX_STALE")
        if entry["status"] not in STATUSES or entry["category"] not in CATEGORIES:
            _fail("索引状态或分类非法。", "INDEX_STALE")
        for key, high in (("name", 60), ("description", 240), ("thumbnail_alt", 180)):
            _check_str(entry[key], 1, high, "索引 " + key, "INDEX_STALE")
        _check_str_list(entry["tags"], 1, 12, 1, 24, "索引 tags", "INDEX_STALE")
        _check_str_list(entry["aliases"], 0, 8, 1, 60, "索引 aliases", "INDEX_STALE")
        if entry["thumbnail_path"] != "styles/%s/thumbnail.webp" % sid:
            _fail("索引 thumbnail_path 非法。", "INDEX_STALE")
        if not isinstance(entry["content_hash"], str) or not HEX64_RE.fullmatch(entry["content_hash"]):
            _fail("索引 content_hash 非法。", "INDEX_STALE")
    if ids != sorted(set(ids), key=lambda sid: int(sid[3:])):
        _fail("索引 ID 重复或顺序非法。", "INDEX_STALE")
    if index["source_digest"] != source_digest(entries):
        _fail("索引记录与 source_digest 不一致。", "INDEX_STALE")
    if ids != style_directory_ids(root):
        _fail("索引 ID 集合与风格目录不一致。", "INDEX_STALE")
    return index


def read_typography_index(root):
    path = typography_index_path(root)
    if not os.path.isfile(path):
        raise AixError("INDEX_MISSING", "字体索引缺失，请由维护者运行 build-index。")
    index = load_json_file(path, "INDEX_STALE", "catalog/typography.json")
    _check_keys(index, TYPE_INDEX_KEYS, "typography catalog", "INDEX_STALE")
    if index["schema_version"] != SCHEMA_VERSION:
        _fail("字体索引 schema_version 不受支持。", "SCHEMA_UNSUPPORTED")
    if index["library_version"] != library_version(root):
        _fail("字体索引 library_version 与源不一致。", "INDEX_STALE")
    entries = index["typographies"]
    if not isinstance(entries, list):
        _fail("字体索引 typographies 必须是数组。", "INDEX_STALE")
    ids = []
    for entry in entries:
        _check_keys(entry, TYPE_ENTRY_KEYS, "字体索引记录", "INDEX_STALE")
        tid = entry["id"]
        if not is_canonical_typography_id(tid):
            _fail("字体索引 ID 非法。", "INDEX_STALE")
        ids.append(tid)
        if not isinstance(entry["version"], str) or not VERSION_RE.fullmatch(entry["version"]):
            _fail("字体索引版本非法。", "INDEX_STALE")
        if entry["status"] not in STATUSES or entry["category"] not in TYPE_CATEGORIES:
            _fail("字体索引状态或分类非法。", "INDEX_STALE")
        for key, high in (("name", 60), ("description", 240), ("specimen_alt", 180)):
            _check_str(entry[key], 1, high, "字体索引 " + key, "INDEX_STALE")
        _check_str_list(entry["tags"], 1, 12, 1, 24, "字体索引 tags", "INDEX_STALE")
        _check_str_list(entry["aliases"], 0, 8, 1, 60, "字体索引 aliases", "INDEX_STALE")
        _check_str_list(entry["suitable_for"], 1, 6, 1, 80, "字体索引 suitable_for", "INDEX_STALE")
        _check_str_list(entry["preferred_layouts"], 1, 6, 1, 32, "字体索引 preferred_layouts", "INDEX_STALE")
        chars = entry["recommended_chars"]
        _check_keys(chars, CHARS_KEYS, "字体索引 recommended_chars", "INDEX_STALE")
        if entry["specimen_path"] != "typography/%s/specimen.webp" % tid:
            _fail("字体索引 specimen_path 非法。", "INDEX_STALE")
        if entry["specimen_polarity"] not in POLARITIES:
            _fail("字体索引 specimen_polarity 非法。", "INDEX_STALE")
        if not isinstance(entry["content_hash"], str) or not HEX64_RE.fullmatch(entry["content_hash"]):
            _fail("字体索引 content_hash 非法。", "INDEX_STALE")
    if ids != sorted(set(ids), key=lambda tid: int(tid[1:])):
        _fail("字体索引 ID 重复或顺序非法。", "INDEX_STALE")
    if index["source_digest"] != source_digest(entries):
        _fail("字体索引记录与 source_digest 不一致。", "INDEX_STALE")
    if ids != typography_directory_ids(root):
        _fail("字体索引 ID 集合与字体目录不一致。", "INDEX_STALE")
    return index


def _atomic_write_json(target, payload):
    parent = os.path.dirname(target)
    os.makedirs(parent, exist_ok=True)
    descriptor, temporary = tempfile.mkstemp(dir=parent, prefix="index.", suffix=".tmp")
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(dump_json(payload))
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, target)
    except BaseException:
        try:
            os.unlink(temporary)
        except OSError:
            pass
        raise


def write_index(root, payload):
    _atomic_write_json(index_path(root), payload)


def write_typography_index(root, payload):
    _atomic_write_json(typography_index_path(root), payload)


def _verify_index_entry(root, entry):
    sid = entry["id"]
    try:
        obj, thumb_bytes = read_style(root, sid)
    except AixError as exc:
        if exc.code == "PATH_OUTSIDE_LIBRARY":
            raise
        raise AixError("INDEX_STALE", "索引候选 %s 与源文件不一致：%s。" % (sid, exc.message))
    if entry_for_style(obj, thumb_bytes) != entry:
        raise AixError("INDEX_STALE", "索引候选 %s 已陈旧，请维护者重建索引。" % sid)
    return obj, thumb_bytes


def _verify_typography_index_entry(root, entry):
    tid = entry["id"]
    try:
        obj, spec_bytes = read_typography(root, tid)
    except AixError as exc:
        if exc.code == "PATH_OUTSIDE_LIBRARY":
            raise
        raise AixError("INDEX_STALE", "字体索引候选 %s 与源文件不一致：%s。" % (tid, exc.message))
    if entry_for_typography(obj, spec_bytes) != entry:
        raise AixError("INDEX_STALE", "字体索引候选 %s 已陈旧，请维护者重建索引。" % tid)
    return obj, spec_bytes


# --------------------------------------------------------------------------
# Commands: Visual Styles & Typography Discovery
# --------------------------------------------------------------------------

def cmd_get(root, sid_raw, version):
    if version is not None and (not isinstance(version, str) or not VERSION_RE.fullmatch(version)):
        raise AixError("INVALID_REQUEST", "--version 必须是三段非负整数，如 1.0.0。")
    sid = normalize_style_id(sid_raw)
    obj, thumb_bytes = read_style(root, sid)
    _check_style_usable(obj, sid, requested_version=version)
    data = {
        "stage": "resolved",
        "style": obj,
        "thumbnail_path": "styles/%s/thumbnail.webp" % sid,
        "provenance": {
            "style_id": sid,
            "style_version": obj["version"],
            "library_version": library_version(root),
            "content_hash": content_hash(obj, thumb_bytes),
        },
    }
    return data, []


def cmd_type_get(root, tid_raw, version):
    if version is not None and (not isinstance(version, str) or not VERSION_RE.fullmatch(version)):
        raise AixError("INVALID_REQUEST", "--version 必须是三段非负整数，如 1.0.0。")
    tid = normalize_typography_id(tid_raw)
    obj, spec_bytes = read_typography(root, tid)
    _check_typography_usable(obj, tid, requested_version=version)
    data = {
        "stage": "resolved",
        "typography": obj,
        "specimen_path": "typography/%s/specimen.webp" % tid,
        "provenance": {
            "typography_id": tid,
            "typography_version": obj["version"],
            "library_version": library_version(root),
            "content_hash": content_hash(obj, spec_bytes),
        },
    }
    return data, []


def _build_search_request_from_options(options, operation="search"):
    has_input = "input" in options
    shortcut_keys = {"terms", "query", "category", "limit"}
    has_shortcut = bool(set(options) & shortcut_keys)
    if has_input and has_shortcut:
        raise AixError("INVALID_REQUEST", "%s 不能同时传入 --input 与快捷参数。" % operation)
    if not has_input and not has_shortcut:
        raise AixError("INVALID_REQUEST", "%s 需要 --input 或 --terms 参数。" % operation)
    if has_input:
        return load_request(options["input"])
    if "terms" not in options:
        raise AixError("INVALID_REQUEST", "快捷搜索必须提供 --terms（逗号分隔关键词）。")
    raw_terms = [part.strip() for part in re.split(r"[,，]", options["terms"]) if part.strip()]
    deduped_terms = []
    for item in raw_terms:
        if item not in deduped_terms:
            deduped_terms.append(item)
    query = options.get("query") if "query" in options else " ".join(deduped_terms)
    category = options.get("category") if "category" in options else None
    limit = _parse_int_option(options["limit"], "limit", 1, 5) if "limit" in options else 3
    return {
        "api_version": API_VERSION,
        "operation": operation,
        "query": query,
        "terms": deduped_terms,
        "category": category,
        "limit": limit,
    }


def cmd_search(root, request_obj):
    request = validate_request_obj(request_obj, "search")
    index = read_index(root)
    syn_data = load_synonyms(root, domain="style")

    active_entries = [e for e in index.get("styles", []) if e.get("status") == "active"]
    vocab = set(syn_data["base_vocab"])
    for entry in active_entries:
        for tag in entry.get("tags", []):
            nt = norm_text(tag)
            if len(nt) >= 2:
                vocab.add(nt)

    terms = []
    for term in request["terms"]:
        normalized = norm_text(term)
        if normalized and normalized not in terms:
            terms.append(normalized)

    scored = []
    for entry in active_entries:
        if request.get("category") and entry.get("category") != request["category"]:
            continue
        total, matched = score_entry(terms, entry, syn_data=syn_data, vocab=vocab)
        if not matched:
            continue
        scored.append((entry, total, matched))
    scored.sort(key=lambda item: (-item[1], -len(item[2]), int(item[0]["id"][3:])))

    candidates = []
    for entry, total, matched in scored:
        obj, _ = _verify_index_entry(root, entry)
        sid = entry["id"]
        candidates.append({
            "id": sid,
            "version": obj["version"],
            "name": obj["name"],
            "description": obj["description"],
            "thumbnail_path": "styles/%s/thumbnail.webp" % sid,
            "thumbnail_alt": obj["thumbnail"]["alt"],
            "matched_terms": matched,
            "score": total,
            "reason": build_reason(matched),
        })
        if len(candidates) >= request["limit"]:
            break

    data = {
        "stage": "candidates",
        "query": request["query"],
        "candidates": candidates,
    }
    return data, []


def cmd_type_search(root, request_obj):
    request = validate_request_obj(request_obj, "type-search")
    index = read_typography_index(root)
    syn_data = load_synonyms(root, domain="typography")

    active_entries = [e for e in index.get("typographies", []) if e.get("status") == "active"]
    vocab = set(syn_data["base_vocab"])
    for entry in active_entries:
        for tag in entry.get("tags", []):
            nt = norm_text(tag)
            if len(nt) >= 2:
                vocab.add(nt)

    terms = []
    for term in request["terms"]:
        normalized = norm_text(term)
        if normalized and normalized not in terms:
            terms.append(normalized)

    scored = []
    for entry in active_entries:
        if request.get("category") and entry.get("category") != request["category"]:
            continue
        total, matched = score_entry(terms, entry, syn_data=syn_data, vocab=vocab)
        if not matched:
            continue
        scored.append((entry, total, matched))
    scored.sort(key=lambda item: (-item[1], -len(item[2]), int(item[0]["id"][1:])))

    candidates = []
    for entry, total, matched in scored:
        obj, _ = _verify_typography_index_entry(root, entry)
        tid = entry["id"]
        candidates.append({
            "id": tid,
            "version": obj["version"],
            "name": obj["name"],
            "category": obj["category"],
            "description": obj["description"],
            "specimen_path": "typography/%s/specimen.webp" % tid,
            "specimen_alt": obj["specimen"]["alt"],
            "recommended_chars": dict(obj["recommended_chars"]),
            "matched_terms": matched,
            "score": total,
            "reason": build_reason(matched),
        })
        if len(candidates) >= request["limit"]:
            break

    data = {
        "stage": "candidates",
        "query": request["query"],
        "candidates": candidates,
    }
    return data, []


def cmd_list(root, options):
    category = options.get("category")
    if category is not None and category not in CATEGORIES:
        raise AixError("INVALID_REQUEST", "--category 非法：%r。" % category)
    tag = options.get("tag")
    if tag is not None:
        _check_str(tag, 1, 40, "tag", "INVALID_REQUEST")
    suitable = options.get("suitable")
    if suitable is not None:
        _check_str(suitable, 1, 80, "suitable", "INVALID_REQUEST")
    limit = _parse_int_option(options["limit"], "limit", 1, 50) if "limit" in options else 20
    offset = _parse_int_option(options["offset"], "offset", 0) if "offset" in options else 0

    index = read_index(root)
    tag_norm = norm_text(tag) if tag is not None else None
    suitable_norm = norm_text(suitable) if suitable is not None else None

    matched = []
    for entry in index.get("styles", []):
        if entry.get("status") != "active":
            continue
        if category and entry.get("category") != category:
            continue
        if tag_norm and not any(tag_norm in norm_text(t) for t in entry.get("tags", [])):
            continue
        if suitable_norm and not any(suitable_norm in norm_text(s) for s in entry.get("suitable_for", [])):
            continue
        matched.append(entry)

    page = matched[offset:offset + limit]
    items = []
    for entry in page:
        obj, _ = _verify_index_entry(root, entry)
        sid = obj["id"]
        items.append({
            "id": sid,
            "version": obj["version"],
            "name": obj["name"],
            "category": obj["category"],
            "description": obj["description"],
            "tags": list(obj["tags"]),
            "suitable_for": list(obj["suitable_for"]),
            "thumbnail_path": "styles/%s/thumbnail.webp" % sid,
            "thumbnail_alt": obj["thumbnail"]["alt"],
        })

    data = {
        "stage": "listed",
        "total": len(matched),
        "offset": offset,
        "limit": limit,
        "filters": {
            "category": category,
            "tag": tag,
            "suitable": suitable,
        },
        "items": items,
    }
    return data, []


def cmd_type_list(root, options):
    category = options.get("category")
    if category is not None and category not in TYPE_CATEGORIES:
        raise AixError("INVALID_REQUEST", "--category 非法：%r。" % category)
    tag = options.get("tag")
    if tag is not None:
        _check_str(tag, 1, 40, "tag", "INVALID_REQUEST")
    suitable = options.get("suitable")
    if suitable is not None:
        _check_str(suitable, 1, 80, "suitable", "INVALID_REQUEST")
    limit = _parse_int_option(options["limit"], "limit", 1, 50) if "limit" in options else 20
    offset = _parse_int_option(options["offset"], "offset", 0) if "offset" in options else 0

    index = read_typography_index(root)
    tag_norm = norm_text(tag) if tag is not None else None
    suitable_norm = norm_text(suitable) if suitable is not None else None

    matched = []
    for entry in index.get("typographies", []):
        if entry.get("status") != "active":
            continue
        if category and entry.get("category") != category:
            continue
        if tag_norm and not any(tag_norm in norm_text(t) for t in entry.get("tags", [])):
            continue
        if suitable_norm and not any(suitable_norm in norm_text(s) for s in entry.get("suitable_for", [])):
            continue
        matched.append(entry)

    page = matched[offset:offset + limit]
    items = []
    for entry in page:
        obj, _ = _verify_typography_index_entry(root, entry)
        tid = obj["id"]
        items.append({
            "id": tid,
            "version": obj["version"],
            "name": obj["name"],
            "category": obj["category"],
            "description": obj["description"],
            "tags": list(obj["tags"]),
            "suitable_for": list(obj["suitable_for"]),
            "recommended_chars": dict(obj["recommended_chars"]),
            "preferred_layouts": list(obj["affinity"]["preferred_layouts"]),
            "specimen_path": "typography/%s/specimen.webp" % tid,
            "specimen_alt": obj["specimen"]["alt"],
        })

    data = {
        "stage": "listed",
        "total": len(matched),
        "offset": offset,
        "limit": limit,
        "filters": {
            "category": category,
            "tag": tag,
            "suitable": suitable,
        },
        "items": items,
    }
    return data, []


def cmd_facets(root):
    index = read_index(root)
    cat_counts = collections.Counter()
    tag_counts = collections.Counter()
    suitable_counts = collections.Counter()
    total_active = 0
    for entry in index.get("styles", []):
        if entry.get("status") != "active":
            continue
        total_active += 1
        cat_counts[entry["category"]] += 1
        for tag in entry.get("tags", []):
            tag_counts[tag] += 1
        for item in entry.get("suitable_for", []):
            suitable_counts[item] += 1

    categories = [
        {"name": cat, "label": CATEGORY_DISPLAY[cat], "count": cat_counts.get(cat, 0)}
        for cat in sorted(CATEGORIES, key=lambda c: (-cat_counts.get(c, 0), c))
    ]
    top_tags = [
        {"tag": tag, "count": count}
        for tag, count in sorted(tag_counts.items(), key=lambda kv: (-kv[1], kv[0]))[:40]
    ]
    top_suitable = [
        {"name": name, "count": count}
        for name, count in sorted(suitable_counts.items(), key=lambda kv: (-kv[1], kv[0]))[:30]
    ]
    data = {
        "stage": "facets",
        "total_active": total_active,
        "categories": categories,
        "top_tags": top_tags,
        "top_suitable_for": top_suitable,
    }
    return data, []


def cmd_type_facets(root):
    index = read_typography_index(root)
    cat_counts = collections.Counter()
    tag_counts = collections.Counter()
    suitable_counts = collections.Counter()
    total_active = 0
    for entry in index.get("typographies", []):
        if entry.get("status") != "active":
            continue
        total_active += 1
        cat_counts[entry["category"]] += 1
        for tag in entry.get("tags", []):
            tag_counts[tag] += 1
        for item in entry.get("suitable_for", []):
            suitable_counts[item] += 1

    categories = [
        {"name": cat, "label": TYPE_CATEGORY_DISPLAY[cat], "count": cat_counts.get(cat, 0)}
        for cat in sorted(TYPE_CATEGORIES, key=lambda c: (-cat_counts.get(c, 0), c))
    ]
    top_tags = [
        {"tag": tag, "count": count}
        for tag, count in sorted(tag_counts.items(), key=lambda kv: (-kv[1], kv[0]))[:40]
    ]
    top_suitable = [
        {"name": name, "count": count}
        for name, count in sorted(suitable_counts.items(), key=lambda kv: (-kv[1], kv[0]))[:30]
    ]
    data = {
        "stage": "facets",
        "total_active": total_active,
        "categories": categories,
        "top_tags": top_tags,
        "top_suitable_for": top_suitable,
    }
    return data, []


def cmd_layouts():
    items = []
    for lid in POSTER_LAYOUT_ORDER:
        info = POSTER_LAYOUTS[lid]
        items.append({
            "id": info["id"],
            "name": info["name"],
            "spatial_rule": info["spatial_zh"],
            "recommended_headline_chars": {
                "min": info["chars"][0],
                "max": info["chars"][1],
            },
            "best_typography_categories": list(info["best_categories"]),
        })
    return {"stage": "layouts", "layouts": items}, []


# --------------------------------------------------------------------------
# Bidirectional Aesthetic Pairing (Style <-> Typography)
# --------------------------------------------------------------------------

def _pair_score_style_and_type(style_obj, type_obj, syn_map):
    """Compute deterministic affinity score and matched cues between a style and a typography."""
    affinity = type_obj["affinity"]
    style_tokens = set()
    for raw in list(style_obj["tags"]) + list(style_obj["suitable_for"]):
        nt = norm_text(raw)
        if nt:
            style_tokens.add(nt)
            style_tokens.update(syn_map.get(nt, ()))
    desc_norm = norm_text(style_obj["description"] + " " + style_obj["name"])

    # Reject or heavily penalize explicit aesthetic clashes
    clashes = []
    for ctag in affinity["clash_tags"]:
        ct = norm_text(ctag)
        if not ct:
            continue
        matched_clash = ct in style_tokens or ct in desc_norm
        if not matched_clash and len(ct) == 4 and not ASCII_TEXT_RE.search(ct):
            left, right = ct[:2], ct[2:]
            matched_clash = (left in style_tokens or left in desc_norm) and (
                right in style_tokens or right in desc_norm
            )
        if matched_clash:
            clashes.append(ctag)
    if clashes:
        return -10, [], clashes

    score = 0
    cues = []
    pref_cats = affinity["preferred_style_categories"]
    if style_obj["category"] in pref_cats:
        rank = pref_cats.index(style_obj["category"])
        score += max(2, 5 - rank)
        cues.append("媒介契合(%s)" % CATEGORY_DISPLAY.get(style_obj["category"], style_obj["category"]))

    matched_tags = []
    for atag in affinity["affinity_tags"]:
        at = norm_text(atag)
        if not at:
            continue
        if at in style_tokens or any(at in st for st in style_tokens):
            score += 4
            matched_tags.append(atag)
        elif at in desc_norm:
            score += 2
            matched_tags.append(atag)
    if matched_tags:
        cues.append("审美共鸣：" + "、".join(matched_tags[:4]))

    poster_fit = any(
        k in norm_text(s) for s in style_obj["suitable_for"] for k in ("海报", "封面", "品牌", "视觉")
    )
    if poster_fit:
        score += 2

    return score, cues, []


def _resolve_host_aspect_ratio(norm_ratio):
    """Return (closest_native_ratio, approximated, is_extreme) for a normalized ratio."""
    if norm_ratio is None:
        return None, False, False
    w_s, h_s = norm_ratio.split(":")
    w, h = int(w_s), int(h_s)
    target_val = w / h
    is_extreme = target_val >= 2.0 or target_val <= 0.5
    if norm_ratio in HOST_NATIVE_RATIOS:
        return norm_ratio, False, is_extreme
    closest = min(
        HOST_NATIVE_RATIOS,
        key=lambda key: abs(math.log(target_val) - math.log(HOST_NATIVE_RATIOS[key][0] / HOST_NATIVE_RATIOS[key][1])),
    )
    return closest, True, is_extreme


def _format_ratio_line(ratio, closest_ratio, ratio_approx, ratio_extreme, lang):
    """Format the aspect-ratio prompt line with host fallback and safe-crop bleed note."""
    prefix = "Aspect ratio: %s" % ratio if lang == "en" else "画幅比例：%s" % ratio
    bleed = POSTER_SAFETY_COPY[lang]["bleed"]
    if ratio_approx:
        if lang == "en":
            return "%s (map to %s if host lacks custom ratios; %s)" % (prefix, closest_ratio, bleed)
        return "%s（若宿主仅支持常规比例可映射为 %s；%s）" % (prefix, closest_ratio, bleed)
    if ratio_extreme:
        return "%s (%s)" % (prefix, bleed) if lang == "en" else "%s（%s）" % (prefix, bleed)
    return prefix


def _split_csv_option(raw, opt_name):
    parts = [part.strip() for part in re.split(r"[,，]", raw) if part.strip()]
    if not parts:
        raise AixError("INVALID_REQUEST", "--%s 不能为空。" % opt_name)
    return parts


def _collect_poster_safety_notes(type_obj, copy_norm, lang, selected_features=None):
    """Build deterministic stroke-integrity and flourish-separation safeguards for poster prompts."""
    pack = POSTER_SAFETY_COPY[lang]
    features = type_obj["features"] if selected_features is None else selected_features
    feature_blob = " ".join(f["text"] for f in features) + " " + type_obj["name"]
    is_structural = (
        type_obj["category"] in ("stone_seal", "geometric_modern")
        or any(cue in feature_blob for cue in STRUCTURAL_TYPE_CUES)
    )
    has_flourish = (
        type_obj["category"] in ("calligraphy", "serif_swash", "pop_ornament")
        or any(cue in feature_blob for cue in FLOURISH_TYPE_CUES)
    )
    has_secondary = bool(copy_norm.get("subheadline") or copy_norm.get("kicker"))

    rules = []
    avoids = []
    if is_structural:
        rules.append(pack["structural"])
        avoids.append(pack["structural_avoid"])
    if has_flourish:
        rules.append(pack["flourish"] if has_secondary else pack["flourish_no_secondary"])
        avoids.append(pack["flourish_avoid"] if has_secondary else pack["flourish_avoid_no_secondary"])
    return rules, avoids


def _build_pair_request_from_options(options):
    has_input = "input" in options
    shortcut_keys = {"style", "type", "limit", "exclude-styles", "exclude-types"}
    has_shortcut = bool(set(options) & shortcut_keys)
    if has_input and has_shortcut:
        raise AixError("INVALID_REQUEST", "pair 不能同时传入 --input 与快捷参数。")
    if not has_input and not has_shortcut:
        raise AixError("INVALID_REQUEST", "pair 需要 --style <编号> 或 --type <编号>（或 --input）。")
    if has_input:
        return load_request(options["input"])
    if ("style" in options) == ("type" in options):
        raise AixError("INVALID_REQUEST", "pair 必须且只能传入 --style 或 --type 之一。")
    limit = _parse_int_option(options["limit"], "limit", 1, 5) if "limit" in options else 3
    payload = {
        "api_version": API_VERSION,
        "operation": "pair",
        "style_id": options.get("style"),
        "typography_id": options.get("type"),
        "limit": limit,
    }
    if "exclude-styles" in options:
        payload["exclude_styles"] = _split_csv_option(options["exclude-styles"], "exclude-styles")
    if "exclude-types" in options:
        payload["exclude_types"] = _split_csv_option(options["exclude-types"], "exclude-types")
    return payload


def cmd_pair(root, request_obj):
    request = validate_request_obj(request_obj, "pair")
    syn_map = load_synonyms(root, domain="style")["synonym_map"]
    limit = request["limit"]
    exclude_styles = {normalize_style_id(item) for item in request.get("exclude_styles", [])}
    exclude_types = {normalize_typography_id(item) for item in request.get("exclude_types", [])}

    if request.get("style_id") is not None:
        sid = normalize_style_id(request["style_id"])
        style_obj, _ = read_style(root, sid)
        _check_style_usable(style_obj, sid)
        t_index = read_typography_index(root)
        scored = []
        for entry in t_index.get("typographies", []):
            if entry.get("status") != "active" or entry["id"] in exclude_types:
                continue
            t_obj, _ = _verify_typography_index_entry(root, entry)
            sc, cues, _ = _pair_score_style_and_type(style_obj, t_obj, syn_map)
            if sc > 0:
                scored.append((t_obj, sc, cues))
        scored.sort(key=lambda item: (-item[1], int(item[0]["id"][1:])))

        # Diversify categories gently if top results all cluster in one family
        picked = []
        seen_cats = collections.Counter()
        overflow = []
        for t_obj, sc, cues in scored:
            if seen_cats[t_obj["category"]] < 2:
                picked.append((t_obj, sc, cues))
                seen_cats[t_obj["category"]] += 1
            else:
                overflow.append((t_obj, sc, cues))
            if len(picked) >= limit:
                break
        while len(picked) < limit and overflow:
            picked.append(overflow.pop(0))

        recs = []
        for t_obj, sc, cues in picked:
            lid = t_obj["affinity"]["preferred_layouts"][0]
            recs.append({
                "id": t_obj["id"],
                "name": t_obj["name"],
                "category": t_obj["category"],
                "description": t_obj["description"],
                "asset_path": "typography/%s/specimen.webp" % t_obj["id"],
                "recommended_layout": lid,
                "score": sc,
                "reason": "；".join(cues) if cues else "通用版式适配",
            })
        data = {
            "stage": "paired",
            "direction": "style_to_typography",
            "anchor": {
                "id": sid,
                "name": style_obj["name"],
                "category": style_obj["category"],
            },
            "recommendations": recs,
        }
        return data, []

    tid = normalize_typography_id(request["typography_id"])
    type_obj, _ = read_typography(root, tid)
    _check_typography_usable(type_obj, tid)
    s_index = read_index(root)
    scored = []
    for entry in s_index.get("styles", []):
        if entry.get("status") != "active" or entry["id"] in exclude_styles:
            continue
        s_obj, _ = _verify_index_entry(root, entry)
        sc, cues, _ = _pair_score_style_and_type(s_obj, type_obj, syn_map)
        if sc > 0:
            scored.append((s_obj, sc, cues))
    scored.sort(key=lambda item: (-item[1], int(item[0]["id"][3:])))

    lid = type_obj["affinity"]["preferred_layouts"][0]
    recs = []
    for s_obj, sc, cues in scored[:limit]:
        recs.append({
            "id": s_obj["id"],
            "name": s_obj["name"],
            "category": s_obj["category"],
            "description": s_obj["description"],
            "asset_path": "styles/%s/thumbnail.webp" % s_obj["id"],
            "recommended_layout": lid,
            "score": sc,
            "reason": "；".join(cues) if cues else "通用视觉适配",
        })
    data = {
        "stage": "paired",
        "direction": "typography_to_style",
        "anchor": {
            "id": tid,
            "name": type_obj["name"],
            "category": type_obj["category"],
        },
        "recommendations": recs,
    }
    return data, []


# --------------------------------------------------------------------------
# Prepare (Standard Image Mode + 3-Axis Poster Fusion Mode)
# --------------------------------------------------------------------------

def _has_garbled_avoid(avoid_list):
    for item in avoid_list:
        low = norm_text(item.get("text", ""))
        if any(marker in low for marker in GARBLED_MARKERS):
            return True
    return False


def _select_features_and_avoid(obj, item_id, strength, exclude_features, exclude_avoid,
                               not_applicable_code, adjusted_code, neg_adjusted_code, warnings):
    tier_set = {
        "light": {"core"},
        "balanced": {"core", "support"},
        "strong": {"core", "support", "accent"},
    }[strength]

    features = [f for f in obj["features"] if f["tier"] in tier_set]
    selected_ids = {f["id"] for f in features}

    omitted_features = []
    for item in exclude_features:
        if item["id"] not in selected_ids:
            raise AixError(
                "INVALID_REQUEST",
                "排除项只能排除当前强度会选中的组件：%s。" % item["id"],
            )
        omitted_features.append({"id": item["id"], "reason": item["reason"]})
    omitted_feature_ids = {item["id"] for item in omitted_features}
    features = [f for f in features if f["id"] not in omitted_feature_ids]
    if not any(f["tier"] == "core" for f in features):
        raise AixError(
            not_applicable_code,
            "%s 的所有核心组件均被排除，无法代表其核心特征；请修改要求或另选编号。" % item_id,
        )
    if omitted_features:
        warnings.append({
            "code": adjusted_code,
            "message": "为保留用户明确要求，省略了 %s 组件：" % item_id
                       + "、".join(item["id"] for item in omitted_features) + "。",
            "related_ids": [item_id],
        })

    avoid_ids = {item["id"] for item in obj["avoid"]}
    omitted_avoid = []
    for item in exclude_avoid:
        if item["id"] not in avoid_ids:
            raise AixError("INVALID_REQUEST", "排除项引用了不存在的避用项：%s。" % item["id"])
        omitted_avoid.append({"id": item["id"], "reason": item["reason"]})
    omitted_avoid_ids = {item["id"] for item in omitted_avoid}
    kept_avoid = [item for item in obj["avoid"] if item["id"] not in omitted_avoid_ids]
    if omitted_avoid:
        warnings.append({
            "code": neg_adjusted_code,
            "message": "为保留用户明确要求，省略了 %s 避用建议：" % item_id
                       + "、".join(item["id"] for item in omitted_avoid) + "。",
            "related_ids": [item_id],
        })
    return features, kept_avoid, omitted_features, omitted_avoid


def _format_poster_copy_zh(copy_obj):
    parts = ["主标题「%s」" % copy_obj["headline"].strip()]
    if copy_obj.get("subheadline"):
        parts.append("副标题「%s」" % copy_obj["subheadline"].strip())
    if copy_obj.get("kicker"):
        parts.append("导语角标「%s」" % copy_obj["kicker"].strip())
    if copy_obj.get("seal_or_badge"):
        parts.append("印章/徽标「%s」" % copy_obj["seal_or_badge"].strip())
    return "；".join(parts)


def _format_poster_copy_en(copy_obj):
    parts = ['Main headline "%s"' % copy_obj["headline"].strip()]
    if copy_obj.get("subheadline"):
        parts.append('Subheadline "%s"' % copy_obj["subheadline"].strip())
    if copy_obj.get("kicker"):
        parts.append('Kicker/caption "%s"' % copy_obj["kicker"].strip())
    if copy_obj.get("seal_or_badge"):
        parts.append('Seal/badge "%s"' % copy_obj["seal_or_badge"].strip())
    return "; ".join(parts)


def cmd_prepare(root, request_path):
    request = validate_request_obj(load_request(request_path), "prepare")
    strength = request["strength"]
    intent = request["intent"]
    target = request["target"]
    lang = "en" if target == "generic-en-v1" else "zh"
    ratio = normalize_ratio(intent["aspect_ratio"]) if intent["aspect_ratio"] is not None else None
    closest_ratio, ratio_approx, ratio_extreme = _resolve_host_aspect_ratio(ratio)
    warnings = []
    if ratio_approx:
        raw_ratio = intent["aspect_ratio"].strip()
        warnings.append({
            "code": "RATIO_APPROXIMATED",
            "message": (
                "请求画幅比例 %s（归一化 %s）不在常规宿主工具直接支持的 7 种比例"
                "（1:1、2:3、3:2、3:4、4:3、9:16、16:9）内；若生图工具不支持自定义比例，"
                "请优先映射至最接近比例 %s 并利用外围安全留白后期裁切。"
            ) % (raw_ratio, ratio, closest_ratio),
            "related_ids": [ratio, closest_ratio],
        })

    style_obj = None
    thumb_bytes = None
    sid = None
    features = []
    kept_avoid = []
    omitted_features = []
    omitted_avoid = []

    if request["style_id"] is not None:
        sid = normalize_style_id(request["style_id"])
        style_obj, thumb_bytes = read_style(root, sid)
        _check_style_usable(style_obj, sid, requested_version=request.get("style_version"))
        features, kept_avoid, omitted_features, omitted_avoid = _select_features_and_avoid(
            style_obj, sid, strength,
            request["resolution"]["exclude_features"],
            request["resolution"]["exclude_avoid"],
            "STYLE_NOT_APPLICABLE", "STYLE_ADJUSTED", "NEGATIVE_ADJUSTED", warnings,
        )
    elif request["resolution"]["exclude_features"] or request["resolution"]["exclude_avoid"]:
        raise AixError("INVALID_REQUEST", "未指定 style_id 时不能传入风格组件排除项。")

    poster_req = request.get("poster")
    if poster_req is None:
        # 100% classic Aix 0.7.0 behavior
        feature_clauses = [_clean_clause(f["text"]) for f in features]
        avoid_clauses = [_clean_clause(item["text"]) for item in kept_avoid]
        if not intent["text_literals"] and not _has_garbled_avoid(style_obj["avoid"]):
            guard = DEFAULT_GARBLED_GUARD_EN if target == "generic-en-v1" else DEFAULT_GARBLED_GUARD_ZH
            avoid_clauses.append(guard)

        if target == "generic-text-v1":
            paragraphs = ["画面内容：%s" % intent["description"]]
            if intent["must_preserve"]:
                paragraphs.append("必须保留：" + "；".join(intent["must_preserve"]))
            if intent["text_literals"]:
                paragraphs.append("画面中的文字（逐字）：" + "；".join(intent["text_literals"]))
            if feature_clauses:
                paragraphs.append("视觉风格：" + "；".join(feature_clauses))
            if ratio is not None:
                paragraphs.append(_format_ratio_line(ratio, closest_ratio, ratio_approx, ratio_extreme, lang))
            if avoid_clauses:
                paragraphs.append("避免出现：" + "；".join(avoid_clauses))
            final_prompt = "\n".join(paragraphs)
            negative_prompt = None
        elif target == "structured-v1":
            paragraphs = ["画面内容：%s" % intent["description"]]
            if intent["must_preserve"]:
                paragraphs.append("必须保留：" + "；".join(intent["must_preserve"]))
            if intent["text_literals"]:
                paragraphs.append("画面中的文字（逐字）：" + "；".join(intent["text_literals"]))
            if feature_clauses:
                paragraphs.append("视觉风格：" + "；".join(feature_clauses))
            if ratio is not None:
                paragraphs.append(_format_ratio_line(ratio, closest_ratio, ratio_approx, ratio_extreme, lang))
            final_prompt = "\n".join(paragraphs)
            negative_prompt = "；".join(avoid_clauses) if avoid_clauses else None
        else:
            en_aliases = [a for a in style_obj["aliases"] if ASCII_TEXT_RE.search(a)]
            style_prefix = ("(%s) " % ", ".join(en_aliases[:2])) if en_aliases else ""
            paragraphs = ["Subject: %s" % intent["description"]]
            if intent["must_preserve"]:
                paragraphs.append("Must preserve: " + "; ".join(intent["must_preserve"]))
            if intent["text_literals"]:
                paragraphs.append("Exact text in image: " + "; ".join(intent["text_literals"]))
            if feature_clauses:
                paragraphs.append("Visual style: %s%s" % (style_prefix, "; ".join(feature_clauses)))
            if ratio is not None:
                paragraphs.append(_format_ratio_line(ratio, closest_ratio, ratio_approx, ratio_extreme, lang))
            final_prompt = "\n".join(paragraphs)
            negative_prompt = "; ".join(avoid_clauses) if avoid_clauses else None

        data = {
            "stage": "prepared",
            "style_id": sid,
            "style_name": style_obj["name"],
            "style_version": style_obj["version"],
            "thumbnail_path": "styles/%s/thumbnail.webp" % sid,
            "target": target,
            "mode": request["mode"],
            "strength": strength,
            "final_prompt": final_prompt,
            "negative_prompt": negative_prompt,
            "requested_parameters": {"aspect_ratio": ratio},
            "tool_parameters": {},
            "applied_feature_ids": [f["id"] for f in features],
            "omitted_features": omitted_features,
            "omitted_avoid": omitted_avoid,
            "provenance": {
                "style_id": sid,
                "style_version": style_obj["version"],
                "library_version": library_version(root),
                "content_hash": content_hash(style_obj, thumb_bytes),
            },
        }
        return data, warnings

    # ---------------- Poster / Typography Fusion Mode ----------------
    tid = normalize_typography_id(poster_req["typography_id"])
    type_obj, spec_bytes = read_typography(root, tid)
    _check_typography_usable(type_obj, tid, requested_version=poster_req.get("typography_version"))

    t_strength = poster_req.get("typography_strength") or strength
    t_features, t_kept_avoid, omitted_t_features, omitted_t_avoid = _select_features_and_avoid(
        type_obj, tid, t_strength,
        request["resolution"].get("exclude_type_features", []),
        request["resolution"].get("exclude_type_avoid", []),
        "TYPOGRAPHY_NOT_APPLICABLE", "TYPOGRAPHY_ADJUSTED", "TYPOGRAPHY_NEGATIVE_ADJUSTED",
        warnings,
    )

    layout_id = poster_req.get("layout") or type_obj["affinity"]["preferred_layouts"][0]
    layout_info = POSTER_LAYOUTS[layout_id]

    copy_raw = poster_req["copy"]
    copy_norm = {
        "headline": copy_raw["headline"].strip(),
        "subheadline": copy_raw.get("subheadline").strip() if copy_raw.get("subheadline") else None,
        "kicker": copy_raw.get("kicker").strip() if copy_raw.get("kicker") else None,
        "seal_or_badge": copy_raw.get("seal_or_badge").strip() if copy_raw.get("seal_or_badge") else None,
    }

    unit_count = _count_headline_units(copy_norm["headline"])
    rec_min = type_obj["recommended_chars"]["min"]
    rec_max = type_obj["recommended_chars"]["max"]
    if unit_count > rec_max:
        warnings.append({
            "code": "HEADLINE_LENGTH_WARNING",
            "message": "主标题有效字词数（%d）超过字体 %s 推荐上限（%d），生图时易出现笔画粘连；建议精炼主标题并将补充信息移入副标题。"
                       % (unit_count, tid, rec_max),
            "related_ids": [tid],
        })

    if style_obj is not None:
        syn_map = load_synonyms(root, domain="style")["synonym_map"]
        _, _, clashes = _pair_score_style_and_type(style_obj, type_obj, syn_map)
        if clashes:
            warnings.append({
                "code": "STYLE_TYPE_CLASH",
                "message": "视觉风格 %s 与字体 %s 存在潜在调性冲突（触发项：%s）；若非刻意反差混搭，可通过 pair 命令查看推荐拍档。"
                           % (sid, tid, "、".join(clashes)),
                "related_ids": [sid, tid],
            })

    use_specimen_ref = bool(poster_req.get("use_specimen_reference", False))
    spec_rel_path = "typography/%s/specimen.webp" % tid
    if use_specimen_ref:
        warnings.append({
            "code": "SPECIMEN_REFERENCE_ENABLED",
            "message": "已启用黑白标准字样卡参考（%s）：宿主传图时仅参考字形骨架，切勿复制样张示例原词或黑白死底。" % spec_rel_path,
            "related_ids": [tid],
        })

    style_clauses = [_clean_clause(f["text"]) for f in features]
    type_clauses = [_clean_clause(f["text"]) for f in t_features]
    avoid_clauses = [_clean_clause(item["text"]) for item in kept_avoid]
    for item in t_kept_avoid:
        clause = _clean_clause(item["text"])
        if clause not in avoid_clauses:
            avoid_clauses.append(clause)

    safety_rules, safety_avoids = _collect_poster_safety_notes(
        type_obj, copy_norm, lang, selected_features=t_features
    )
    for clause in safety_avoids:
        if clause not in avoid_clauses:
            avoid_clauses.append(clause)
    avoid_clauses.append(POSTER_WHITELIST_GUARD_EN if lang == "en" else POSTER_WHITELIST_GUARD_ZH)

    extra_literals = [lit for lit in intent["text_literals"] if lit not in copy_norm.values()]

    if target in ("generic-text-v1", "structured-v1"):
        paragraphs = ["海报画面与主体：%s" % intent["description"]]
        if intent["must_preserve"]:
            paragraphs.append("必须保留：" + "；".join(intent["must_preserve"]))
        copy_line = _format_poster_copy_zh(copy_norm)
        if extra_literals:
            copy_line += "；附加文字：" + "、".join(extra_literals)
        paragraphs.append("海报文字白名单（严格逐字准确渲染，禁止增删改字）：%s" % copy_line)
        paragraphs.append("标题字体设计（%s · %s）：%s" % (tid, type_obj["name"], "；".join(type_clauses)))
        fusion_parts = [layout_info["spatial_zh"]]
        if style_obj is not None:
            fusion_parts.append(MATERIAL_FUSION_ZH)
        fusion_parts.extend(safety_rules)
        header_label = "海报版式与图文融合" if style_obj is not None else "版式构成与字形保护"
        paragraphs.append("%s（%s）：%s" % (header_label, layout_info["name"], "；".join(fusion_parts)))
        if style_obj is not None:
            paragraphs.append("画面视觉风格（%s · %s）：%s" % (sid, style_obj["name"], "；".join(style_clauses)))
        if use_specimen_ref:
            paragraphs.append("字形参考图约束：%s" % SPECIMEN_REF_INSTRUCTION_ZH)
        if ratio is not None:
            paragraphs.append(_format_ratio_line(ratio, closest_ratio, ratio_approx, ratio_extreme, lang))
        if target == "generic-text-v1":
            paragraphs.append("避免出现：" + "；".join(avoid_clauses))
            final_prompt = "\n".join(paragraphs)
            negative_prompt = None
        else:
            final_prompt = "\n".join(paragraphs)
            negative_prompt = "；".join(avoid_clauses)
    else:  # generic-en-v1
        type_en = [a for a in type_obj["aliases"] if ASCII_TEXT_RE.search(a)]
        type_prefix = ("(%s) " % ", ".join(type_en[:2])) if type_en else ""
        paragraphs = ["Poster subject & scene: %s" % intent["description"]]
        if intent["must_preserve"]:
            paragraphs.append("Must preserve: " + "; ".join(intent["must_preserve"]))
        copy_line = _format_poster_copy_en(copy_norm)
        if extra_literals:
            copy_line += "; Additional text: " + ", ".join(extra_literals)
        paragraphs.append("Exact poster text whitelist (render verbatim, no extra words): %s" % copy_line)
        paragraphs.append("Title typography (%s): %s%s" % (tid, type_prefix, "; ".join(type_clauses)))
        fusion_parts = [layout_info["spatial_en"]]
        if style_obj is not None:
            fusion_parts.append(MATERIAL_FUSION_EN)
        fusion_parts.extend(safety_rules)
        header_label = "Poster layout & style-type fusion" if style_obj is not None else "Poster layout & glyph guard"
        paragraphs.append("%s (%s): %s" % (header_label, layout_id, "; ".join(fusion_parts)))
        if style_obj is not None:
            style_en = [a for a in style_obj["aliases"] if ASCII_TEXT_RE.search(a)]
            style_prefix = ("(%s) " % ", ".join(style_en[:2])) if style_en else ""
            paragraphs.append("Visual style (%s): %s%s" % (sid, style_prefix, "; ".join(style_clauses)))
        if use_specimen_ref:
            paragraphs.append("Specimen reference rule: %s" % SPECIMEN_REF_INSTRUCTION_EN)
        if ratio is not None:
            paragraphs.append(_format_ratio_line(ratio, closest_ratio, ratio_approx, ratio_extreme, lang))
        final_prompt = "\n".join(paragraphs)
        negative_prompt = "; ".join(avoid_clauses)

    data = {
        "stage": "prepared",
        "style_id": sid,
        "style_name": style_obj["name"] if style_obj else None,
        "style_version": style_obj["version"] if style_obj else None,
        "thumbnail_path": ("styles/%s/thumbnail.webp" % sid) if sid else None,
        "target": target,
        "mode": request["mode"],
        "strength": strength,
        "final_prompt": final_prompt,
        "negative_prompt": negative_prompt,
        "requested_parameters": {"aspect_ratio": ratio},
        "tool_parameters": {},
        "applied_feature_ids": [f["id"] for f in features],
        "omitted_features": omitted_features,
        "omitted_avoid": omitted_avoid,
        "provenance": {
            "style_id": sid,
            "style_version": style_obj["version"] if style_obj else None,
            "library_version": library_version(root),
            "content_hash": content_hash(style_obj, thumb_bytes) if style_obj else None,
        },
        "poster": {
            "typography_id": tid,
            "typography_name": type_obj["name"],
            "typography_version": type_obj["version"],
            "typography_strength": t_strength,
            "specimen_path": spec_rel_path,
            "layout_id": layout_id,
            "layout_name": layout_info["name"],
            "copy": copy_norm,
            "applied_type_feature_ids": [f["id"] for f in t_features],
            "omitted_type_features": omitted_t_features,
            "omitted_type_avoid": omitted_t_avoid,
            "specimen_reference": {
                "enabled": use_specimen_ref,
                "path": spec_rel_path,
                "polarity": type_obj["specimen"]["polarity"],
                "usage": "glyph_skeleton_only",
                "instruction": SPECIMEN_REF_INSTRUCTION_EN if target == "generic-en-v1" else SPECIMEN_REF_INSTRUCTION_ZH,
            },
            "typography_provenance": {
                "typography_id": tid,
                "typography_version": type_obj["version"],
                "content_hash": content_hash(type_obj, spec_bytes),
            },
        },
    }
    return data, warnings


# --------------------------------------------------------------------------
# Validation & Release Gate
# --------------------------------------------------------------------------

def cmd_validate(root, scope, evidence_root, baseline):
    records = collect_style_records(root)
    entries = [rec[3] for rec in records]
    active_records = [rec for rec in records if rec[3]["status"] == "active"]
    index = read_index(root)
    expected_index = build_index_payload(root, entries=entries)
    if index != expected_index:
        _fail("索引与完整源数据不一致，请重建索引。", "INDEX_STALE")

    typo_records = collect_typography_records(root)
    typo_entries = [rec[3] for rec in typo_records]
    active_typo_records = [rec for rec in typo_records if rec[3]["status"] == "active"]
    expected_typo_index = None
    if typo_records or os.path.isfile(typography_index_path(root)):
        typo_index = read_typography_index(root)
        expected_typo_index = build_typography_index_payload(root, entries=typo_entries)
        if typo_index != expected_typo_index:
            _fail("字体索引与完整字体源数据不一致，请重建索引。", "INDEX_STALE")

    release_info = {}
    warnings = []
    if scope == "release":
        release_info = _validate_release(
            root, records, active_records, index, expected_index,
            typo_records, active_typo_records, expected_typo_index,
            evidence_root, baseline,
        )
        if release_info["release_profile"] == "preview":
            warnings.append({
                "code": "PREVIEW_ONLY",
                "message": "仅通过预览包校验，未认证真实出图、正式素材或 9 分验收。",
                "related_ids": [],
            })
    data = {
        "scope": scope,
        "checked_styles": len(entries),
        "checked_assets": len(records),
        "active_styles": len(active_records),
        "source_digest": expected_index["source_digest"],
        "checked_typographies": len(typo_entries),
        "active_typographies": len(active_typo_records),
        "checked_specimens": len(typo_records),
        "typography_digest": expected_typo_index["source_digest"] if expected_typo_index else None,
        **release_info,
    }
    return data, warnings


def _resolve_within(base, relative, label):
    base = _real(base)
    if (not isinstance(relative, str) or not relative.strip() or os.path.isabs(relative)
            or "\\" in relative or ":" in relative or any(p in ("", ".", "..") for p in relative.split("/"))):
        _fail("%s 必须是规范相对路径。" % label)
    resolved = _real(os.path.join(base, relative))
    if not _is_within(base, resolved):
        _fail("%s 逃逸出评测根目录。" % label)
    return resolved


def _release_dependencies():
    try:
        from jsonschema import Draft202012Validator
        from PIL import Image
    except ImportError:
        _fail("完整发布校验需要开发依赖 jsonschema 与 Pillow；请在开发环境安装 requirements-dev.txt 后重试。",
              "DEPENDENCY_MISSING")
    return Draft202012Validator, Image


def _get_compiled_validator(root, filename, validator_class, cache):
    if filename in cache:
        return cache[filename]
    path = safe_child(root, "references", "schemas", filename)
    schema = load_json_file(path, "SCHEMA_UNSUPPORTED", filename)

    def local_refs(node):
        if isinstance(node, dict):
            for key, item in node.items():
                if key in ("$ref", "$dynamicRef") and (not isinstance(item, str) or not item.startswith("#")):
                    _fail("Schema 仅允许文件内引用。", "SCHEMA_UNSUPPORTED")
                local_refs(item)
        elif isinstance(node, list):
            for item in node:
                local_refs(item)

    local_refs(schema)
    try:
        validator_class.check_schema(schema)
    except Exception:
        _fail("无效的发布 Schema：%s。" % filename, "SCHEMA_UNSUPPORTED")
    compiled = validator_class(schema)
    cache[filename] = compiled
    return compiled


def _schema_validate(root, filename, value, validator_class, cache):
    validator = _get_compiled_validator(root, filename, validator_class, cache)
    error = next(validator.iter_errors(value), None)
    if error is not None:
        _fail("%s 校验失败（%s）：%s。" % (filename, "/".join(map(str, error.path)), error.message))


def _check_image(path, image_module, thumbnail=False):
    import warnings
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", image_module.DecompressionBombWarning)
            with image_module.open(path) as image:
                if getattr(image, "n_frames", 1) != 1:
                    _fail("图片必须是静态图片：%s。" % os.path.basename(path))
                if thumbnail:
                    if image.format != "WEBP" or max(image.size) != 640 or min(image.size) < 320:
                        _fail("缩略图必须是静态 WebP，长边 640px、短边至少 320px。")
                    if os.path.getsize(path) > THUMB_LIMIT_BYTES:
                        _fail("缩略图超过 250 KiB。")
                image.verify()
            with image_module.open(path) as image:
                image.load()
                rgb = image.convert("RGB")
                digest = hashlib.sha256(str(rgb.size).encode("ascii") + rgb.tobytes()).hexdigest()
    except AixError:
        raise
    except Exception:
        _fail("图片无法安全解码：%s。" % os.path.basename(path), "ASSET_MISSING")
    return digest


def _nonempty_file(base, relative, label):
    path = _resolve_within(base, relative, label)
    if not os.path.isfile(path) or os.path.getsize(path) == 0:
        _fail("%s 不存在或为空。" % label)
    return path


def _score(value, label):
    if type(value) is not int or not 1 <= value <= 5:
        _fail("%s 必须是 1～5 整数。" % label)
    return value


def _validate_release(root, records, active_records, index, expected_index,
                      typo_records, active_typo_records, expected_typo_index,
                      evidence_root, baseline):
    validator_class, image_module = _release_dependencies()
    schema_cache = {}
    version = library_version(root)
    profile = "preview" if int(version.split(".")[0]) == 0 else "formal"
    if not evidence_root:
        raise AixError("INVALID_REQUEST", "release 校验需要 --evidence-root。")
    evidence_root = _real(evidence_root)
    if not os.path.isdir(evidence_root):
        raise AixError("INVALID_REQUEST", "evidence-root 不存在或不是目录。")
    if not active_records:
        _fail("发布包至少需要一个 active 风格。", "RELEASE_NOT_READY")
    if any(rec[3]["status"] == "draft" for rec in records):
        _fail("发布包不能包含 draft 风格；请先在 staging 目录组包。", "RELEASE_NOT_READY")
    if any(rec[3]["status"] == "draft" for rec in typo_records):
        _fail("发布包不能包含 draft 字体；请先在 staging 目录组包。", "RELEASE_NOT_READY")
    if profile == "formal" and (len(active_records) < 20 or len({rec[3]["category"] for rec in active_records}) < 3):
        _fail("正式版本需要至少 20 个 active 风格、覆盖至少 3 个分类。", "RELEASE_NOT_READY")

    active_ids = {rec[0] for rec in active_records}
    for sid, obj, _, _ in records:
        _schema_validate(root, "style.schema.json", obj, validator_class, schema_cache)
        _check_image(style_paths(root, sid)[2], image_module, thumbnail=True)
        if obj["replacement_id"] is not None and obj["replacement_id"] not in active_ids:
            _fail("replacement_id 必须指向包内 active 风格。")
    _schema_validate(root, "catalog.schema.json", index, validator_class, schema_cache)

    if typo_records:
        active_tids = {rec[0] for rec in active_typo_records}
        for tid, t_obj, _, _ in typo_records:
            _schema_validate(root, "typography.schema.json", t_obj, validator_class, schema_cache)
            _check_image(typography_paths(root, tid)[2], image_module, thumbnail=True)
            if t_obj["replacement_id"] is not None and t_obj["replacement_id"] not in active_tids:
                _fail("字体 replacement_id 必须指向包内 active 字体。", "TYPOGRAPHY_INVALID")
            t_prov = t_obj["provenance"]
            if t_obj["status"] == "active":
                if t_prov["commercial_use"] != "allowed" or t_prov["source_type"] == "unknown":
                    _fail("release 要求 active 字体 %s 有已知来源且 commercial_use=allowed。" % tid,
                          "TYPOGRAPHY_INVALID")
                t_lic = t_prov["license_ref"].split("#", 1)[0]
                if not t_lic.startswith(("https://", "http://")):
                    _nonempty_file(root, t_lic, "typography license_ref")
        if expected_typo_index is not None:
            _schema_validate(root, "typography_catalog.schema.json", expected_typo_index,
                             validator_class, schema_cache)

    all_style_scores, all_content_scores = [], []
    image_digests = set()
    for sid, obj, _, _ in active_records:
        prov = obj["provenance"]
        if prov["commercial_use"] != "allowed" or prov["source_type"] == "unknown":
            _fail("release 要求 active 风格 %s 有已知来源且 commercial_use=allowed。" % sid)
        source_ref = prov["source_ref"]
        if not source_ref.startswith(("https://", "http://")):
            local_source = source_ref.removeprefix("evaluation/")
            _nonempty_file(evidence_root, local_source, "source_ref")
        license_ref = prov["license_ref"].split("#", 1)[0]
        if not license_ref.startswith(("https://", "http://")):
            _nonempty_file(root, license_ref, "license_ref")
        evidence_ref = obj["quality"]["evidence_ref"]
        resolved = _nonempty_file(evidence_root, evidence_ref, "evidence_ref")
        record = load_json_file(resolved, code="STYLE_INVALID", label=evidence_ref)
        required = {
            "style_id", "style_version", "tested_tool", "tested_at", "reviewer",
            "review_mode", "rights_record", "samples", "versatility_score",
        }
        _check_keys(record, required | {"limitations", "evidence_type"}, "评测记录", "STYLE_INVALID", required)
        if record["style_id"] != sid or record["style_version"] != obj["version"]:
            _fail("风格 %s 的评测记录与当前版本不一致。" % sid)
        for key in ("tested_tool", "tested_at"):
            if record[key] != obj["quality"][key]:
                _fail("评测 %s 与风格 quality 不一致。" % key)
        _check_date(record["tested_at"], "评测 tested_at")
        for key in ("tested_tool", "reviewer"):
            _check_str(record[key], 1, 500, "评测 " + key)
        if "limitations" in record and not isinstance(record["limitations"], str):
            _fail("limitations 必须是字符串。")
        if "evidence_type" in record and record["evidence_type"] not in ("procedural_preview", "image_model"):
            _fail("evidence_type 必须是 procedural_preview 或 image_model。")
        if record["review_mode"] not in ("independent", "self_blind"):
            _fail("review_mode 非法。")
        if record["review_mode"] == "self_blind" and not record.get("limitations", "").strip():
            _fail("self_blind 必须记录评审限制。")
        if profile == "formal" and record.get("evidence_type") != "image_model":
            _fail("正式版本需要 evidence_type=image_model 的真实生成证据。", "RELEASE_NOT_READY")
        versatility = _score(record["versatility_score"], "versatility_score")
        _nonempty_file(evidence_root, record["rights_record"], "rights_record")
        if not isinstance(record["samples"], list) or len(record["samples"]) < 6:
            _fail("风格 %s 至少需要 6 个视觉样例。" % sid)
        case_ids, image_paths = set(), set()
        categories = {"人物": 0, "物体": 0, "场景": 0}
        style_scores, content_scores = [], []
        for sample in record["samples"]:
            sample_keys = {
                "case_id", "subject_category", "prompt", "image_path",
                "style_score", "content_score", "notes",
            }
            _check_keys(sample, sample_keys | {"generation_ref"}, "视觉样例", "STYLE_INVALID", sample_keys)
            for key in ("case_id", "prompt", "notes"):
                _check_str(sample[key], 1, 12000, "样例 " + key)
            if sample["case_id"] in case_ids:
                _fail("视觉样例 case_id 重复。")
            case_ids.add(sample["case_id"])
            category = sample["subject_category"]
            if not isinstance(category, str) or category not in categories:
                _fail("subject_category 必须是人物、物体或场景。")
            categories[category] += 1
            style_scores.append(_score(sample["style_score"], "style_score"))
            content_scores.append(_score(sample["content_score"], "content_score"))
            image = _nonempty_file(evidence_root, sample["image_path"], "样例图片")
            if image in image_paths:
                _fail("视觉样例 image_path 重复。")
            image_paths.add(image)
            digest = _check_image(image, image_module)
            if digest in image_digests:
                _fail("视觉样例图片内容重复，不能作为独立测试结果。")
            image_digests.add(digest)
            if profile == "formal":
                generation_path = _nonempty_file(evidence_root, sample.get("generation_ref"), "generation_ref")
                generation = load_json_file(generation_path)
                keys = {"status", "tool", "prompt", "image_sha256", "parameters"}
                _check_keys(generation, keys, "生成记录", "STYLE_INVALID")
                if (generation["status"] != "generated" or generation["tool"] != record["tested_tool"]
                        or generation["prompt"] != sample["prompt"] or not isinstance(generation["parameters"], dict)):
                    _fail("生成记录未完成或与样例不一致。", "RELEASE_NOT_READY")
                with open(image, "rb") as handle:
                    image_hash = hashlib.file_digest(handle, "sha256").hexdigest()
                if generation["image_sha256"] != image_hash:
                    _fail("生成记录与图片摘要不一致。", "RELEASE_NOT_READY")
        if min(categories.values()) < 2:
            _fail("每个风格人物、物体、场景样例分别至少 2 个。")
        if min(sum(style_scores) / len(style_scores), sum(content_scores) / len(content_scores), versatility) < 4:
            _fail("每风格的风格/内容均分及跨题材评分必须至少为 4。")
        all_style_scores.extend(style_scores)
        all_content_scores.extend(content_scores)
    if sum(s >= 4 for s in all_style_scores) / len(all_style_scores) < 0.9:
        _fail("全库风格一致性达标率不足 90%。")
    if sum(s >= 4 for s in all_content_scores) / len(all_content_scores) < 0.95:
        _fail("全库内容保留达标率不足 95%。")
    if profile == "formal":
        _validate_acceptance(root, evidence_root, expected_index["source_digest"])
    if baseline:
        _compare_baseline(
            root, baseline,
            current_entries=[rec[3] for rec in records],
            current_index=expected_index,
            current_typo_entries=[rec[3] for rec in typo_records],
            current_typo_index=expected_typo_index,
        )
    return {
        "release_profile": profile,
        "visual_samples": len(all_style_scores),
        "formal_evidence_checked": profile == "formal",
    }


def _validate_acceptance(root, evidence_root, expected_digest):
    lib_ver = library_version(root)
    path = _nonempty_file(evidence_root, "results/%s/acceptance.json" % lib_ver, "正式验收记录")
    record = load_json_file(path)
    _check_keys(record, {"library_version", "source_digest", "reviewer", "gates"}, "正式验收记录", "RELEASE_NOT_READY")
    if record["library_version"] != lib_ver or record["source_digest"] != expected_digest:
        _fail("正式验收记录与当前发布内容不一致。", "RELEASE_NOT_READY")
    _check_str(record["reviewer"], 1, 200, "验收人", "RELEASE_NOT_READY")
    names = {"agent_behavior", "search", "host_tool", "portability", "rollback"}
    _check_keys(record["gates"], names, "正式验收 gates", "RELEASE_NOT_READY")
    for name, gate in record["gates"].items():
        _check_keys(gate, {"status", "record_ref", "sha256"}, name, "RELEASE_NOT_READY")
        if gate["status"] != "passed":
            _fail("正式验收项 %s 尚未通过。" % name, "RELEASE_NOT_READY")
        evidence = _nonempty_file(evidence_root, gate["record_ref"], name)
        with open(evidence, "rb") as handle:
            digest = hashlib.file_digest(handle, "sha256").hexdigest()
        if digest != gate["sha256"]:
            _fail("正式验收项 %s 的记录摘要不一致。" % name, "RELEASE_NOT_READY")


def _compare_baseline(root, baseline, current_entries=None, current_index=None,
                      current_typo_entries=None, current_typo_index=None):
    old = read_index(baseline, allow_legacy=True)
    old_has_suitable = all("suitable_for" in e for e in old.get("styles", []))
    expected_old = build_index_payload(baseline, include_suitable=old_has_suitable)
    if old != expected_old:
        _fail("baseline 索引与源数据不一致。", "INDEX_STALE")
    old_map = {entry["id"]: entry for entry in old.get("styles", [])}
    current = current_entries if current_entries is not None else collect_entries(root)
    current_ver = library_version(root)
    old_ver = library_version(baseline)
    if _version_less(current_ver, old_ver):
        _fail("发布库版本不允许回退；回滚应直接恢复旧包。")

    old_typo_digest = None
    if os.path.isfile(typography_index_path(baseline)) or typography_directory_ids(baseline):
        old_typo = read_typography_index(baseline)
        if old_typo != build_typography_index_payload(baseline):
            _fail("baseline 字体索引与源数据不一致。", "INDEX_STALE")
        old_typo_digest = old_typo["source_digest"]
        old_t_map = {entry["id"]: entry for entry in old_typo.get("typographies", [])}
        cur_t = current_typo_entries if current_typo_entries is not None else [
            rec[3] for rec in collect_typography_records(root)
        ]
        for entry in cur_t:
            previous = old_t_map.get(entry["id"])
            if previous is None:
                continue
            if previous["version"] != entry["version"] and _version_less(entry["version"], previous["version"]):
                _fail("字体 %s 版本回退：%s -> %s。" % (entry["id"], previous["version"], entry["version"]))
            if previous["version"] == entry["version"] and previous["content_hash"] != entry["content_hash"]:
                _fail("字体 %s 在同版本下内容被覆盖。" % entry["id"])
        cur_t_ids = {entry["id"] for entry in cur_t}
        for tid, previous in old_t_map.items():
            if previous["status"] != "draft" and tid not in cur_t_ids:
                _fail("已发布字体 %s 在新包中消失。" % tid)

    cur_digest = current_index["source_digest"] if current_index is not None else source_digest(current)
    cur_t_digest = current_typo_index["source_digest"] if current_typo_index is not None else None
    if current_ver == old_ver and (cur_digest != old["source_digest"] or cur_t_digest != old_typo_digest):
        _fail("同一库版本下内容不可覆盖。")

    for entry in current:
        previous = old_map.get(entry["id"])
        if previous is None:
            continue
        if previous["version"] != entry["version"] and _version_less(entry["version"], previous["version"]):
            _fail("风格 %s 版本回退：%s -> %s。" % (entry["id"], previous["version"], entry["version"]))
        if previous["version"] == entry["version"] and previous["content_hash"] != entry["content_hash"]:
            _fail("风格 %s 在同版本下内容被覆盖。" % entry["id"])
    current_ids = {entry["id"] for entry in current}
    for sid, previous in old_map.items():
        if previous["status"] != "draft" and sid not in current_ids:
            _fail("已发布风格 %s 在新包中消失。" % sid)


def _version_less(left, right):
    return tuple(int(part) for part in left.split(".")) < tuple(int(part) for part in right.split("."))


def cmd_build_index(root):
    payload = build_index_payload(root)
    typo_records = collect_typography_records(root)
    typo_payload = None
    if typo_records or os.path.isfile(typography_index_path(root)):
        typo_payload = build_typography_index_payload(root, entries=[rec[3] for rec in typo_records])
    write_index(root, payload)
    if typo_payload is not None:
        write_typography_index(root, typo_payload)
    data = {
        "indexed_styles": len(payload["styles"]),
        "source_digest": payload["source_digest"],
        "catalog_path": "catalog/index.json",
        "indexed_typographies": len(typo_payload["typographies"]) if typo_payload else 0,
        "typography_digest": typo_payload["source_digest"] if typo_payload else None,
        "typography_catalog_path": "catalog/typography.json" if typo_payload else None,
    }
    return data, []


# --------------------------------------------------------------------------
# Envelope / CLI
# --------------------------------------------------------------------------

def make_envelope(operation, status, code, message, data, warnings, mode, elapsed_ms, lib_version):
    return {
        "api_version": API_VERSION,
        "operation": operation,
        "status": status,
        "code": code,
        "message": message,
        "data": data,
        "warnings": warnings,
        "meta": {
            "library_version": lib_version,
            "execution_mode": mode,
            "elapsed_ms": elapsed_ms,
        },
    }


def _parse_options(argv, allowed, required):
    values = {}
    index = 0
    while index < len(argv):
        token = argv[index]
        if not token.startswith("--") or len(token) == 2:
            raise AixError("INVALID_REQUEST", "无法识别的参数：%s。" % token)
        if "=" in token:
            key, value = token[2:].split("=", 1)
        else:
            key = token[2:]
            if index + 1 >= len(argv):
                raise AixError("INVALID_REQUEST", "参数 --%s 缺少取值。" % key)
            value = argv[index + 1]
            index += 1
        if key not in allowed:
            raise AixError("INVALID_REQUEST", "未知参数：--%s。" % key)
        if key in values:
            raise AixError("INVALID_REQUEST", "重复参数：--%s。" % key)
        values[key] = value
        index += 1
    for key in required:
        if key not in values:
            raise AixError("INVALID_REQUEST", "缺少必需参数 --%s。" % key)
    return values


def run(argv, root=None):
    root = root if root is not None else default_skill_root()
    start = time.perf_counter()
    requested_operation = argv[0] if argv else None
    operation = requested_operation if requested_operation in OPERATIONS else "unknown"
    lib_version = None

    def finish(status, code, message, data, warnings):
        elapsed = int(round((time.perf_counter() - start) * 1000))
        return make_envelope(
            operation, status, code, message, data, warnings,
            "script", elapsed, lib_version,
        ), EXIT_CODES.get(code, 6)

    if not argv:
        return finish("error", "INVALID_REQUEST", "缺少子命令。", None, [])

    try:
        lib_version = library_version(root)
        if operation == "get":
            options = _parse_options(argv[1:], {"id", "version"}, {"id"})
            data, warnings = cmd_get(root, options["id"], options.get("version"))
        elif operation == "type-get":
            options = _parse_options(argv[1:], {"id", "version"}, {"id"})
            data, warnings = cmd_type_get(root, options["id"], options.get("version"))
        elif operation == "search":
            options = _parse_options(argv[1:], {"input", "terms", "query", "category", "limit"}, set())
            request_obj = _build_search_request_from_options(options, operation="search")
            data, warnings = cmd_search(root, request_obj)
        elif operation == "type-search":
            options = _parse_options(argv[1:], {"input", "terms", "query", "category", "limit"}, set())
            request_obj = _build_search_request_from_options(options, operation="type-search")
            data, warnings = cmd_type_search(root, request_obj)
        elif operation == "list":
            options = _parse_options(argv[1:], {"category", "tag", "suitable", "limit", "offset"}, set())
            data, warnings = cmd_list(root, options)
        elif operation == "type-list":
            options = _parse_options(argv[1:], {"category", "tag", "suitable", "limit", "offset"}, set())
            data, warnings = cmd_type_list(root, options)
        elif operation == "facets":
            _parse_options(argv[1:], set(), set())
            data, warnings = cmd_facets(root)
        elif operation == "type-facets":
            _parse_options(argv[1:], set(), set())
            data, warnings = cmd_type_facets(root)
        elif operation == "pair":
            options = _parse_options(
                argv[1:], {"input", "style", "type", "limit", "exclude-styles", "exclude-types"}, set()
            )
            request_obj = _build_pair_request_from_options(options)
            data, warnings = cmd_pair(root, request_obj)
        elif operation == "layouts":
            _parse_options(argv[1:], set(), set())
            data, warnings = cmd_layouts()
        elif operation == "prepare":
            options = _parse_options(argv[1:], {"input"}, {"input"})
            data, warnings = cmd_prepare(root, options["input"])
        elif operation == "validate":
            options = _parse_options(
                argv[1:], {"scope", "evidence-root", "baseline"}, {"scope"}
            )
            scope = options["scope"]
            if scope not in ("all", "release"):
                raise AixError("INVALID_REQUEST", "--scope 必须是 all 或 release。")
            if scope == "all" and ("evidence-root" in options or "baseline" in options):
                raise AixError("INVALID_REQUEST", "--scope all 不接受 --evidence-root 或 --baseline。")
            data, warnings = cmd_validate(
                root, scope, options.get("evidence-root"), options.get("baseline")
            )
        elif operation == "build-index":
            _parse_options(argv[1:], set(), set())
            data, warnings = cmd_build_index(root)
        else:
            return finish("error", "INVALID_REQUEST", "未知子命令：%s。" % requested_operation, None, [])
        return finish("ok", "OK", "命令成功。", data, warnings)
    except AixError as exc:
        return finish("error", exc.code, exc.message, None, exc.warnings)
    except OSError as exc:
        return finish("error", "STYLE_INVALID", "资源无法访问：%s。" % exc, None, [])
    except Exception as exc:  # noqa: BLE001 - convert unexpected failures
        sys.stderr.write("aix.py internal error: %r\n" % (exc,))
        return finish("error", "INTERNAL_ERROR", "发生未预期错误，已停止。", None, [])


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="backslashreplace", newline="\n")
    argv = list(sys.argv[1:] if argv is None else argv)
    envelope, exit_code = run(argv)
    sys.stdout.write(dump_json(envelope))
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
