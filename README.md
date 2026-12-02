<div align="center">

<img src="assets/readme/hero.svg" width="100%" alt="Aix Style Library — Find the look. Keep the intent. 为创作找到风格，保留画面本意。" />

# Aix 图片风格与海报字体库

**把视觉灵感与标题字形变成可查询、可配对、可融合的海报创作语言。**

按编号锁定风格与字体，按想法自动审美配对，端到端编译出风格与文字浑然一体的海报与画面。

**0.8.0 Preview** · **160 个视觉风格** · **36 款精选标题字体** · **6 套海报版式原型** · **纯 Skill 轻量仓库（~8.1 MiB）**

**授权：CLI 与协议采用 MIT；风格与字体规则数据采用 CC BY 4.0；缩略图与字样卡授权详见 [LICENSE.md](skill/aix-style-library/LICENSE.md)。**

[开始使用](#quick-start) · [视觉风格图谱](#gallery) · [标题字体图谱](#typography) · [三轴海报引擎](#poster-engine) · [CLI 与协议](#protocol) · [可靠性](#reliability)

</div>

<img src="assets/readme/style-spectrum.webp" width="100%" alt="五种真实风格缩略图，从左至右为 Aix0001 雾青胶片人像、Aix0012 朱日禅意、Aix0003 扁平几何海报、Aix0111 碎面星爆、Aix0006 黏土定格。" />

<p align="center"><sub>160 种去母题化画面风格 × 36 款色彩中立标题字体 × 6 套海报构图骨架，单包零依赖即装即用。</sub></p>

> **0.8.0 升级亮点（海报与字体一体化升级）：** 在完整保留 `0.7.0` 全部 160 个视觉风格与 100% 向后兼容协议的基础上，新增 **36 款中文商业标题字体母型（`T001–T036`）**、黑白标准字样卡（`specimen.webp`）、**风格×字体双向亲和度配对（`pair`）**、**6 大海报版式原型（`layouts`）** 以及端到端三轴海报融合编译器（支持可选字样卡字形参考交接）。

<a id="overview"></a>
## 01 / 从「好看的画」进化到「完美的海报」

普通文生图做海报之所以容易显廉价，是因为只给模型一句“写上某某文字”，模型只能贴上呆板的默认黑体，或者把参考字体的黑底色硬搬进画面。Aix `0.8.0` 用**「骨肉分离，三轴融合」**彻底解决这一痛点：

- **视觉风格（`Aix0001–Aix0160`）管“肉”**：提供媒介语言、主色调、光影层次与纸纹/胶片/版画肌理；
- **标题字体（`T001–T036`）管“骨”**：提供去文案化、色彩中立的 `core`（字形骨架）、`support`（主副标编排）与 `accent`（印章/游丝/底托/星芒挂件），并配备统一干净的 640×480 黑白标准字样卡；
- **海报版式（6 套 `layout`）管“空间与染色”**：规划画面留白与前景穿插遮挡，强制字体色彩与边缘肌理从当前画面风格中自然生长，同时开启文字白名单与防伪设计师签名水印护栏。

<a id="gallery"></a>
## 02 / 视觉风格图谱（160 款 · `Aix0001–Aix0160`）

| 视觉类别 | 数量 | 代表风格 | 适合方向 |
|---|---:|---|---|
| `photographic` · 摄影 | 4 | [Aix0001 · 雾青胶片人像](skill/aix-style-library/styles/Aix0001/style.json) | 胶片、光线、摄影纪实感 |
| `illustration` · 插画 | 62 | [Aix0012 · 朱日禅意](skill/aix-style-library/styles/Aix0012/style.json) | 绘本、东方意境、叙事海报 |
| `graphic` · 平面 | 54 | [Aix0003 · 扁平几何海报](skill/aix-style-library/styles/Aix0003/style.json) | 海报、丝网印、几何构成 |
| `painting` · 绘画 | 30 | [Aix0111 · 碎面星爆](skill/aix-style-library/styles/Aix0111/style.json) | 水墨、厚涂油画、艺术肌理 |
| `3d` · 三维 | 10 | [Aix0006 · 黏土定格](skill/aix-style-library/styles/Aix0006/style.json) | 黏土、潮玩体积、三维光影 |

<a id="typography"></a>
## 03 / 精选标题字体图谱（36 款 · `T001–T036`）

<img src="assets/readme/typography-spectrum.webp" width="100%" alt="六大家族代表黑白标准字样卡：T001 重墨苍劲榜书、T008 卷草星芒花体宋、T018 飞檐碑刻古韵等线、T020 负空间河流巨构黑、T025 刀锋斜切科技重黑、T031 高亮涂抹导视斜黑。" />

从 200+ 商业标题字与主副标字组设计中聚类蒸馏出 **6 大家族 × 6 款母型**，每款均含三层结构规则与无水印黑白标准字样卡 `specimen.webp`：

| 字体家族 | 编号范围 | 代表母型 | 典型视觉特征与适用海报 |
|---|---|---|---|
| `calligraphy` · 东方书道 | `T001–T006` | [T001 · 重墨苍劲榜书](skill/aix-style-library/typography/T001/type.json) / `T002 疾风飞白行草` / `T005 悬针极简禅书` | 枯笔飞白、山水散锋、文人行书、流行歌名手写；适文旅、节气、茶酒、武侠与音乐海报 |
| `serif_swash` · 宋韵游丝 | `T007–T012` | [T007 · 斜切飘带细宋](skill/aix-style-library/typography/T007/type.json) / `T008 卷草星芒花体宋` / `T011 银幕字幕连笔细体` | 高反差衬线、长弧丝带撇捺、卷草花饰、钢笔游丝；适电影封面、旅行、美妆与文学书封 |
| `stone_seal` · 碑拓徽章 | `T013–T018` | [T018 · 飞檐碑刻古韵等线](skill/aix-style-library/typography/T018/type.json) / `T013 摩崖斑驳石拓重黑` / `T017 团花海棠窗格徽章` | 金石拓片、老字号招牌隶、盘长篆线、海棠印框、古建飞檐；适博物馆、非遗、新中式品牌 |
| `geometric_modern` · 几何构成 | `T019–T024` | [T020 · 负空间河流巨构黑](skill/aix-style-library/typography/T020/type.json) / `T021 禅意单线意象篆构` / `T023 中轴流线夹心衬线` | 正圆闭环、S形负空间通道、极简意象线构、中缝竖排西文；适艺术双年展、户外露营、新茶饮 |
| `heavy_display` · 锋芒重黑 | `T025–T030` | [T025 · 刀锋斜切科技重黑](skill/aix-style-library/typography/T025/type.json) / `T026 闪电折角机能潮玩` / `T030 日系温润圆尾人文黑` | 鹰嘴刀锋、街头闪电折线、赛博断笔切口、包豪斯斜切、治愈圆尾；适 AI 峰会、潮玩电竞、动画海报 |
| `pop_ornament` · 波普字组 | `T031–T036` | [T031 · 高亮涂抹导视斜黑](skill/aix-style-library/typography/T031/type.json) / `T033 软糯果冻奶油泡泡` / `T036 丁达尔射线弥散光影` | 胶囊高亮底托+箭头、双层描边贴纸、Q弹奶油字、露营涂鸦字组、体积光晕；适小红书封面与活动宣发 |

<a id="poster-engine"></a>
## 04 / 三轴海报融合工作流

```mermaid
flowchart LR
    A["用户海报需求<br/>(画面 / 标题文案 / 画幅)"] --> B{"已选风格与字体?"}
    B -->|"仅选其一"| C["pair · 双向亲和度配对"]
    B -->|"均未指定"| D["search + type-search · 发现候选"]
    B -->|"双编号齐备"| E["get + type-get · 精确读取"]
    C --> F["选定版式原型 (6 套 Layout)"]
    D --> F
    E --> F
    F --> G["prepare (poster) · 骨肉分离编译 + 字数/冲突护栏"]
    G --> H["宿主图像工具 (可选挂载 specimen.webp 字形参考)"]
```

内置 6 套海报版式原型（详见 [poster-layouts.md](skill/aix-style-library/references/poster-layouts.md)）：`negative_space`（三分留白意境型）、`depth_interlock`（巨字景深穿插型）、`editorial_frame`（杂志画框报头型）、`central_totem`（中轴仪式图腾型）、`diagonal_impact`（斜向破格动势型）、`type_hero`（字主画辅概念型）。

<a id="quick-start"></a>
## 05 / 开始使用

将完整的 [skill/aix-style-library/](skill/aix-style-library/) 目录复制到宿主 Skills 目录即可使用（仅需 Python 3.11+ 标准库，零第三方运行时依赖）。

### 自然语言调用示例

```text
使用 $aix-style-library 的 Aix0012 风格 + T001 重墨苍劲榜书，
做一张竖版 3:4 海报，主标题「山野秋茶」，副标「AUTUMN TEA」，印章「茗」。
画面是一只盛着热茶的粗陶碗立于雾气山石上，允许把字体黑白标准字样卡作为字形参考。
```

```text
使用 $aix-style-library，我要做一张「AI 创作者大会」主视觉海报，主标题「智启星辰」，
帮我推荐 3 套最登对的视觉风格 + 标题字体组合，先推荐不生成。
```

```text
使用 $aix-style-library 的 T018 飞檐碑刻古韵等线，单独生成一张白底黑字的「紫禁秋色」艺术字设计稿。
```

<a id="protocol"></a>
## 06 / CLI 命令一览

```bash
# 1. 视觉风格查询与检索
python3 skill/aix-style-library/scripts/aix.py get --id 0012
python3 skill/aix-style-library/scripts/aix.py search --terms 禅意,留白 --limit 3

# 2. 标题字体查询、分类统计与检索
python3 skill/aix-style-library/scripts/aix.py type-get --id T001
python3 skill/aix-style-library/scripts/aix.py type-search --terms 书法,飞白 --limit 3
python3 skill/aix-style-library/scripts/aix.py type-list --category serif_swash
python3 skill/aix-style-library/scripts/aix.py type-facets

# 3. 风格×字体双向配对与海报版式列表
python3 skill/aix-style-library/scripts/aix.py pair --style 0012 --limit 3
python3 skill/aix-style-library/scripts/aix.py pair --type T025 --limit 3
python3 skill/aix-style-library/scripts/aix.py layouts

# 4. 全库双索引构建与一致性校验
python3 skill/aix-style-library/scripts/aix.py build-index
python3 skill/aix-style-library/scripts/aix.py validate --scope all
```

完整协议见 [protocol.md](skill/aix-style-library/references/protocol.md)、[composition.md](skill/aix-style-library/references/composition.md)、[poster-layouts.md](skill/aix-style-library/references/poster-layouts.md) 与 [host-tools.md](skill/aix-style-library/references/host-tools.md)。

<a id="reliability"></a>
## 07 / 可靠性与本地验证

```bash
uv run --with pillow --with jsonschema python3 -m unittest discover -s tests -v
python3 skill/aix-style-library/scripts/aix.py validate --scope all
```

---

<p align="center"><strong>Find the look. Shape the type. Keep the intent.</strong><br /><sub>让风格与字形浑然一体，让每张海报都有据可查。</sub></p>
