<div align="center">

<img src="assets/readme/hero.svg" width="100%" alt="Aix Style Library — Find the look. Keep the intent. 为创作找到风格，保留画面本意。" />

# Aix 图片风格库

**把视觉灵感变成可查询、可复用、可验证的风格语言。**

按编号找到风格，按描述探索方向，把选中的视觉特征带进你的下一次创作。

**0.7.0 Preview** · **160 个风格** · **5 类视觉语言** · **纯 Skill 轻量仓库（~8 MiB）**

**授权：CLI 与协议采用 MIT；风格数据采用 CC BY 4.0；缩略图授权详见 [LICENSE.md](skill/aix-style-library/LICENSE.md)。** 代码许可不自动覆盖图片资源。

[开始使用](#quick-start) · [浏览风格](#gallery) · [CLI 与协议](#protocol) · [可靠性](#reliability) · [文档导航](#docs)

</div>

<img src="assets/readme/style-spectrum.webp" width="100%" alt="五种真实风格缩略图，从左至右为 Aix0001 雾青胶片人像、Aix0012 朱日禅意、Aix0003 扁平几何海报、Aix0111 碎面星爆、Aix0006 黏土定格。" />

<p align="center"><sub>同一套调用方式，五种视觉语言。以上图片直接取自库内风格缩略图资源。</sub></p>

> **当前为预览版（纯 Skill 本体仓库）。** 0.7.0 已通过本地 91 项自动化测试（13.3 秒）、30 正例 + 10 负例搜索基准（Hit@3 100%）、160 个风格的全库结构/索引/缩略图校验与 0.6.0 基线兼容检查。大体积评测原图与历史发布包不再随 Git 正文分发，以保持仓库轻量可秒级克隆。

<a id="overview"></a>
## 01 / 从「喜欢这张图」到「复用这种风格」

Aix 是一个面向创作者与 AI Agent 的结构化图片风格库 Skill。每种风格拥有稳定编号、去母题化的三层视觉组件（`core` / `support` / `accent`）、代表缩略图、适用题材、已知弱项和避用建议。

```text
使用 $aix-style-library 的 0002 风格，
画一只坐在窗边读书的小狐狸，竖版 9:16。
保留红色围巾，画面不要出现文字。
```

| 你想做什么 | Aix 提供什么 |
|---|---|
| 找回已经选过的风格 | `Aix0002` 等稳定 ID；支持简写 `0002`、`2`、`aix-0002` |
| 按想法或题材探索方向 | 支持名称/别名/标签/适用题材/分类与内置同义词检索，以及 `list`、`facets` 浏览 |
| 将风格用于自己的画面 | 纯视觉、去母题化的三层组件；保留主体、动作、文字、画幅与明确约束 |
| 适配不同图像生成模型 | 支持 `generic-text-v1`（单文本）、`structured-v1`（正负分离）、`generic-en-v1`（英文优先） |
| 接入现有创作工作流 | 标准 JSON 协议（支持 `--input -` 免临时文件）、零第三方运行时依赖 |
| 维护或分发风格包 | 索引一致性检查、路径越界防护、Schema 校验与不可覆盖发布构建 |

**Skill 负责选风格与准备提示词，实际出图交给宿主提供的图像工具。** `get`、`search`、`list`、`facets`、`prepare` 均不联网、不读取生成密钥，也不修改风格库。

<a id="gallery"></a>
## 02 / 风格图谱

| 视觉类别 | 数量 | 上方图谱中的风格 | 适合先探索的方向 |
|---|---:|---|---|
| `photographic` · 摄影 | 4 | [Aix0001 · 雾青胶片人像](skill/aix-style-library/styles/Aix0001/style.json) | 胶片、光线、摄影质感 |
| `illustration` · 插画 | 62 | [Aix0012 · 朱日禅意](skill/aix-style-library/styles/Aix0012/style.json) | 绘本、叙事、概念表达 |
| `graphic` · 平面 | 54 | [Aix0003 · 扁平几何海报](skill/aix-style-library/styles/Aix0003/style.json) | 海报、图形、视觉构成 |
| `painting` · 绘画 | 30 | [Aix0111 · 碎面星爆](skill/aix-style-library/styles/Aix0111/style.json) | 绘画肌理、抽象与超现实 |
| `3d` · 三维 | 10 | [Aix0006 · 黏土定格](skill/aix-style-library/styles/Aix0006/style.json) | 体积、材质、空间与造型 |

当前编号范围为 **Aix0001–Aix0160**（全部 160 个风格均已完成去母题化精修并配备完整 `core / support / accent` 三层视觉组件）。库版本读取自 [library.json](skill/aix-style-library/library.json)，可验证索引位于 [catalog/index.json](skill/aix-style-library/catalog/index.json)。

<a id="quick-start"></a>
## 03 / 开始使用

### 安装 Skill

从本仓库克隆或从 GitHub Releases 下载运行包后，将完整的 [skill/aix-style-library/](skill/aix-style-library/) 目录复制到宿主实际使用的 Skills 目录，然后让宿主重新发现 Skill（仅需 Python 3.11+ 标准库，无需安装任何第三方运行时依赖）。

安装后可以这样说：

```text
查看 Aix0001 风格，告诉我它的视觉特点与适用题材。
```

```text
使用 $aix-style-library，帮我找 3 个适合儿童绘本的柔和水彩风格。
先推荐，不生成。
```

```text
使用 $aix-style-library 的 Aix0002，画一只坐在窗边读书的小狐狸。
竖版 9:16，保留红色围巾，不出现文字。请使用当前可用的图像工具生成。
```

`$aix-style-library` 是 Codex 中的显式调用写法；其他宿主（Claude Code、Cursor、Antigravity 等）使用各自支持的 Skill 调用方式。

### 直接运行 CLI

```bash
git clone https://github.com/pixox24/aix-style-library-project.git
cd aix-style-library-project

# 精确读取指定编号
python3 skill/aix-style-library/scripts/aix.py get --id 0001

# 快捷关键词检索（免写临时 JSON 文件；支持同义词与复合短语切分）
python3 skill/aix-style-library/scripts/aix.py search --terms 柔和,水彩 --limit 3

# 浏览全库分类与高频标签，或按分类/题材分页列出
python3 skill/aix-style-library/scripts/aix.py facets
python3 skill/aix-style-library/scripts/aix.py list --category photographic

# 使用 JSON 请求文件（亦支持 --input - 从 stdin 直接传入）
python3 skill/aix-style-library/scripts/aix.py search \
  --input tests/fixtures/requests/search-soft.json

python3 skill/aix-style-library/scripts/aix.py prepare \
  --input tests/fixtures/requests/prepare-coffee.json
```

> 安装后调用脚本时，请使用实际 Skill 根目录下的绝对路径，不依赖当前工作目录。

<a id="workflow"></a>
## 04 / 从选择到生成，阶段始终清楚

```mermaid
flowchart LR
    A[用户的画面要求] --> B{已有风格编号?}
    B -->|有| C[get · 精确读取]
    B -->|没有| D[search / list / facets · 发现候选]
    D --> E[选择风格]
    C --> F[Agent 判断意图与冲突]
    E --> F
    F --> G[prepare · 提示词计划]
    G --> H[宿主图像工具]
    H --> I[实际返回图片后交付]
```

| 阶段 | 含义 | 不能据此声称 |
|---|---|---|
| `resolved` | 已读取指定风格 | 图片已生成 |
| `candidates` / `listed` / `facets` | 搜索或浏览返回候选/统计 | 用户已经选定其中一个 |
| `prepared` | 已完成提示词计划 | 已调用模型或已经拿到图片 |
| `generated` | 宿主实际返回图片资源后的交付状态 | 仅凭排队或提示词准备成功就完成出图 |

### 三档强度（全部 160 个风格真实生效）

| 参数 | 选中范围 | 含义 |
|---|---|---|
| `light` | `core` | 只带入核心媒介与色彩特征，给用户构图最大自由度 |
| `balanced` | `core` + `support` | 加入光影、肌理与构图倾向等支持特征（默认推荐） |
| `strong` | `core` + `support` + `accent` | 追加颗粒、微光晕、边缘收尾等点睛特征 |

### 多模型提示词目标（`target`）

| `target` | 适用宿主/模型 | 正负向组织方式 |
|---|---|---|
| `generic-text-v1` | 单文本中文指令良好模型（默认） | 避用项内联在「避免出现：」段，`negative_prompt=null` |
| `structured-v1` | 支持独立 `negative_prompt` 的绘图工具 | `final_prompt` 纯正向，避用项独立输出到 `negative_prompt` |
| `generic-en-v1` | 英文优先模型（Flux / SDXL / Midjourney / Imagen） | 英文结构化段落标签 + 独立 `negative_prompt` |

当 `intent.text_literals` 为空时，`prepare` 自动追加全局防乱码护栏；若用户要求画中文字则自动跳过，避免误伤文字生成。

<a id="protocol"></a>
## 05 / CLI 命令一览

| 命令 | 用途 | 写入行为 |
|---|---|---|
| `get --id <编号> [--version X.Y.Z]` | 精确查询指定风格及版本 | 只读 |
| `search --terms <词> \| --input <JSON \| ->` | 按名称、别名、标签、适用题材、分类及内置同义词检索 | 只读 |
| `list [--category] [--tag] [--suitable] [--limit] [--offset]` | 按分类、标签或适用题材稳定分页浏览 active 风格 | 只读 |
| `facets` | 返回全库分类统计、高频标签与高频适用题材 | 只读 |
| `prepare --input <JSON \| ->` | 应用风格、冲突消解并生成提示词计划 | 只读 |
| `validate --scope all` | 结构、资源、路径与完整索引一致性检查 | 只读 |
| `validate --scope release --evidence-root <dir> [--baseline <dir>]` | 结合外部评测档案执行完整发布校验 | 只读 |
| `build-index` | 从风格数据重建 `catalog/index.json` | 更新索引（维护用） |

完整请求/响应契约、错误码与降级规则见 [protocol.md](skill/aix-style-library/references/protocol.md) 及 `references/schemas/` 下的 4 份 JSON Schema。

<a id="examples"></a>
## 06 / 一种风格，三类主体

<img src="assets/readme/cross-subject.webp" width="100%" alt="Aix0006 黏土定格的真实生成样例，从左至右为人物、物体、场景，展示同一套视觉组件在不同主体上的应用。" />

<p align="center"><sub>Aix0006 · 黏土定格 — 人物 / 物体 / 场景跨题材示意</sub></p>

<a id="reliability"></a>
## 07 / 可靠性与本地验证

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt

python -m unittest discover -s tests -v
python skill/aix-style-library/scripts/aix.py validate --scope all
```

- **91 / 91 自动化测试通过（~13 秒）**，覆盖异常协议、空白字符串、路径与符号链接逃逸、索引漂移、图片规格、旧版基线兼容、三种 `target`、`list`/`facets`/`--input -` 与组包防覆盖等回归用例。
- **搜索基准 Hit@3 = 30 / 30（100%）**，10 条库外负例全部为空（见 [tests/cases.json](tests/cases.json)）。
- CI 矩阵覆盖 Linux / macOS / Windows × Python 3.11 / 3.14，见 [.github/workflows/verify.yml](.github/workflows/verify.yml)。

<a id="structure"></a>
## 08 / 仓库结构（纯 Skill 本体）

```text
aix-style-library-project/
├── README.md                          # 项目说明
├── requirements-dev.txt               # 开发测试与校验依赖（jsonschema / Pillow）
├── assets/readme/                     # README 视觉头图与图谱（~130 KiB）
├── skill/aix-style-library/           # 可直接安装的独立 Skill 运行包（~7.6 MiB）
│   ├── SKILL.md                       # Agent 入口与行为约定
│   ├── LICENSE.md                     # 分对象授权边界
│   ├── library.json                   # 库版本与协议版本（0.7.0）
│   ├── agents/openai.yaml             # Codex 元数据
│   ├── catalog/index.json             # 自动构建的可验证索引（含 suitable_for）
│   ├── scripts/aix.py                 # 零依赖确定性 CLI
│   ├── references/                    # 协议、合成、宿主映射、发布规范、同义词表与 Schema
│   └── styles/Aix0001..Aix0160/       # 每个编号一个目录：style.json + thumbnail.webp
├── tests/                             # 自动化测试套件、30+10 搜索基准与请求夹具
└── tools/                             # 性能基准与运行包构建脚本
```

<a id="docs"></a>
## 09 / 文档导航

| 文档 | 什么时候读 |
|---|---|
| [SKILL.md](skill/aix-style-library/SKILL.md) | 理解 Agent 如何选择、浏览、应用与交付风格 |
| [protocol.md](skill/aix-style-library/references/protocol.md) | 接入 CLI、使用 `--input -` / `list` / `facets`、处理错误与降级 |
| [composition.md](skill/aix-style-library/references/composition.md) | 保留用户意图，处理三档强度、多 `target` 与冲突消解 |
| [host-tools.md](skill/aix-style-library/references/host-tools.md) | 按宿主绘图工具能力选择 `target` 与规范交接 |
| [release.md](skill/aix-style-library/references/release.md) | 维护风格、对接外部评测档案执行 release 校验与打包 |
| [LICENSE.md](skill/aix-style-library/LICENSE.md) | 查看 CLI/协议（MIT）、风格数据（CC BY 4.0）与缩略图授权边界 |

---

<p align="center"><strong>Find the look. Keep the intent.</strong><br /><sub>让风格服务于画面，让每次调用都有据可查。</sub></p>
