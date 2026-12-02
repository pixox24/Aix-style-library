# 发布校验与打包

本文件仅供维护者发布时读取。运行命令 `get`/`search`/`list`/`facets`/`type-*`/`pair`/`layouts`/`prepare` 不安装依赖、不联网、不修改库。

## 运行检查

- `validate --scope all`：校验全部 160 个视觉风格（`styles/`）与全部 36 款标题字体（`typography/`）的结构、资源路径、文件大小，以及 `catalog/index.json` 与 `catalog/typography.json` 双索引完整性。修改任何风格或字体数据后须先运行 `build-index`。
- `validate --scope release --evidence-root <evaluation> [--baseline <旧包根目录>]`：额外执行全部 JSON Schema（含 `typography.schema.json` 与 `typography_catalog.schema.json`）、静态 WebP 图像解码、尺寸与体积（长边 640px、短边 ≥320px、≤250 KiB）、来源授权字段及评测记录检查。需要开发依赖 `jsonschema` 与 Pillow。
- `--baseline` 向后兼容尚未包含 `typography/` 的旧版基线（如 `0.6.0`/`0.7.0`），同时对含字体库的基线拦截已发布 `Txxx` 消失、版本倒退与同版本内容篡改。

## 视觉风格与标题字体资产规范

1. **视觉风格（`styles/Aix0001..`）**：
   - `features[*].text` 纯视觉化、去母题化，完整配备 `core` / `support` / `accent` 三层；
   - 缩略图 `thumbnail.webp` 为静态 WebP（长边 640px，短边 ≥320px，≤250 KiB）。
2. **标题字体（`typography/T001..`）**：
   - `features[*].text` 去文案化、**色彩与背景中立化**，完整配备 `core`（`skeleton`/`stroke`）、`support`（`lockup`/`rhythm`）、`accent`（`ornament`）三层；
   - `specimen.webp` 为去水印、灰阶归一化的黑白标准字样卡（静态 WebP，640×480，≤250 KiB），`specimen.polarity` 如实标注 `light_card`（白底黑字）或 `dark_card`（暗底发光字）；
   - `affinity` 明确声明适配的风格分类、审美共鸣标签、推荐版式与冲突标签。

## 组包

开发仓库运行 `python tools/build_release.py --evidence-root evaluation [--baseline <旧包根目录>]`。

工具按白名单复制固定运行资源（含 `references/poster-layouts.md`、全部 6 份 Schema 与 `references/synonyms.json`）以及 `active`/`deprecated` 的视觉风格和标题字体到临时 staging，排除 `draft` 与临时文件；在 staging 重建双索引、执行 release 校验、生成可复现 ZIP 并解包执行风格、字体、配对、版式与准备命令全套冒烟测试。
