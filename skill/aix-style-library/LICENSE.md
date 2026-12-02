# Aix 图片风格与海报字体库 · 授权边界

本文件区分三类对象的授权，三者不自动互相覆盖。

## 1. 软件与协议文本

`scripts/aix.py`、`references/`、`catalog/` 的软件、版式定义、同义词映射、Schema 与协议描述文本采用 MIT 许可，允许在保留版权与许可声明的前提下使用、修改和再分发。

## 2. 风格与字体结构化规则数据

`styles/*/style.json` 的去母题化视觉组件与 `typography/*/type.json` 的去文案化笔画骨架、字组编排及亲和度配对文本均由本库维护者创作，采用 CC BY 4.0。再分发时须保留对应编号、名称与来源说明。

## 3. 风格缩略图与字体黑白标准字样卡

- `styles/*/thumbnail.webp` 与开发仓库 `evaluation/` 内的评测样例图片均为图像模型（`gpt-image-2`）经标准 OpenAI 兼容 Images API 生成、由本项目维护者选定，无第三方素材，`source_type=original`，`commercial_use=allowed`，允许商用，无需署名；具体生成批次与核验记录保存在开发仓库 `evaluation/rights/` 中。
- `typography/*/specimen.webp` 为维护者经去水印裁剪、极性归一与灰阶标准化制成的黑白标准字样卡（640×480 静态 WebP），专用于字体风格预览与可选的纯字形骨架参考（`glyph_skeleton_only`），`source_type=original`，`commercial_use=allowed`。在交接给图像模型时严禁复制样张中的示例文字。

## 4. 不构成承诺的部分

- 授权字段记录的是资源使用事实，不构成对生成模型输出跨模型一致性的承诺。
- 填写 `commercial_use=allowed` 本身不构成完整授权证据链；正式发行前须由发布检查核对 `evaluation/rights/` 中的来源记录。
- 本预览版不包含第三方受版权保护的字库文件（`.ttf`/`.otf`）或第三方商业摄影原图。

## 5. 商标

"Aix" 为本项目编号前缀，不声明任何商标权。
