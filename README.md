<p align="center">
  <img src="assets/readme/hero.svg" width="100%" alt="Aix 图片风格与海报字体库 v0.8.0 — 160 种视觉风格、36 款中文标题字体与 6 套海报版式，骨肉分离三轴融合编译器。" />
</p>

<h1 align="center">Aix 图片风格与海报字体库</h1>

<p align="center">
  <strong>把视觉风格与标题字形变成可查询、可配对、可编译的创作语言。</strong><br />
  按编号锁定画风与字体骨相，按需求自动双向配对，端到端编译出文字与画面浑然一体的商业与艺术海报。
</p>

<p align="center">
  <strong>v0.8.0</strong> · <strong>160 种视觉风格</strong> · <strong>36 款标题字体</strong> · <strong>6 套海报版式</strong> · <strong>纯 Skill 轻量仓库（零第三方依赖）</strong><br />
  <strong>在线互动图鉴与选配台：<a href="https://aix-style.vercel.app">aix-style.vercel.app</a></strong> · <strong>授权：MIT（CLI/协议）+ CC BY 4.0（风格/字体数据，详见 <a href="skill/aix-style-library/LICENSE.md">LICENSE.md</a>）</strong>
</p>

<p align="center">
  <a href="#posters">代表海报</a> · <a href="#commercial">商业实战</a> · <a href="#styles">风格案例</a> · <a href="#typography">标题字体</a> · <a href="#engine">三轴原理</a> · <a href="#quick-start">开始使用</a> · <a href="#protocol">CLI 与校验</a>
</p>

<p align="center">
  <img src="assets/readme/poster-showcase.webp" width="100%" alt="Aix 代表性海报实测展：半山煮茶（Aix0012 × T001）、破界造物（Aix0097 × T025）、守中（Aix0099 × T005）、赤色黎明（Aix0160 × T010）、折叠山海（Aix0007 × T020）、微光长路（Aix0082 × T036）与纯艺术字去有风的地方看云（T006）。" />
</p>

<p align="center"><sub>实测海报成品直出：涵盖东方禅意、赛博光轨、黑白极简、红色电影感、3D 字主画辅与纯艺术字稿（支持 7 档原生比例），在线浏览全部 107 张实测海报请访问 <a href="https://aix-style.vercel.app/posters">aix-style.vercel.app/posters</a>。</sub></p>

<a id="posters"></a>
## 01 / 代表性海报实测展（艺术 · 概念 · 纯艺术字）

每一张海报都由 `aix.py prepare` 编译三轴融合提示词并严格锁定文字白名单，风格提供**色彩、光线与材质肌理**，字体字样卡仅传递**笔画骨架与编排节奏**，杜绝生硬贴字与黑底照搬：

| 展示编号 | 主标题 | 视觉风格（肉） | 标题字体（骨） | 版式与画幅 | 亮点说明 |
|---|---|---|---|---|---|
| `#00a` | **半山煮茶** | [Aix0012 · 朱日禅意](skill/aix-style-library/styles/Aix0012/style.json) | [T001 · 重墨苍劲榜书](skill/aix-style-library/typography/T001/type.json) | `negative_space` · `3:4` | 朱红圆日与山石留白托起榜书大字及「茗」字闲章 |
| `#00b` | **破界造物** | [Aix0097 · 光轨虚面](skill/aix-style-library/styles/Aix0097/style.json) | [T025 · 刀锋斜切科技重黑](skill/aix-style-library/typography/T025/type.json) | `depth_interlock` · `2:3` | 金属刀锋切角与红蓝长曝光光轨形成中景景深穿插 |
| `#77` | **守中** | [Aix0099 · 白立方匿名](skill/aix-style-library/styles/Aix0099/style.json) | [T005 · 悬针极简禅书](skill/aix-style-library/typography/T005/type.json) | `central_totem` · `3:4` | 极简冷灰空间中轴悬针竖笔，营造雕塑级安静张力 |
| `#79` | **赤色黎明** | [Aix0160 · 黑白赤城](skill/aix-style-library/styles/Aix0160/style.json) | [T010 · 丝带回环高反差](skill/aix-style-library/typography/T010/type.json) | `depth_interlock` · `2:3` | 版画式红黑都市天际线中嵌入高反差丝带衬线大字 |
| `#46` | **折叠山海** | [Aix0007 · 低多边形渲染](skill/aix-style-library/styles/Aix0007/style.json) | [T020 · 负空间河流巨构黑](skill/aix-style-library/typography/T020/type.json) | `type_hero` · `1:1` | 低多边形三维立体折面直接生长进「折叠山海」S 形笔画 |
| `#85` | **微光长路** | [Aix0082 · 荒原心火](skill/aix-style-library/styles/Aix0082/style.json) | [T036 · 丁达尔射线弥散光影](skill/aix-style-library/typography/T036/type.json) | `central_totem` · `16:9` | 宽屏电影感荒原逆光下，体积星芒射线与标题自然融光 |
| `#98` | **去有风的地方看云** | `null`（纯艺术字模式） | [T006 · 潇洒流行手写](skill/aix-style-library/typography/T006/type.json) | `diagonal_impact` · `3:2` | 不绑定背景画风，纯粹输出白底手写艺术字设计稿 |

<a id="commercial"></a>
## 02 / 商业海报实战案例（新消费 · 烘焙咖啡 · AI 峰会 · 城市导视）

<p align="center">
  <img src="assets/readme/poster-commercial.webp" width="100%" alt="Aix 商业海报实测案例：#C02 冰柚冲浪（气泡饮）、#C03 云朵吐司（手作烘焙）、#C04 晨间浅烘（手冲咖啡）、#C08 算力纪元（AI 峰会）、#56 深夜烘焙（暖木店招）、#69 城市漫游（导视视觉）。" />
</p>

覆盖快消饮品、现烤烘焙、精品咖啡、科技大会、社区门店与城市文旅等真实商业场景，一次编译输出主标、副标、角标与印章全要素：

| 展示编号 | 商业行业 / 品牌方向 | 风格 × 字体配方 | 版式与画幅 | 商业设计要点 |
|---|---|---|---|---|
| `#C02` | **潮流气泡饮 · ZINGPOP** | `Aix0043 粉紫潮流特写` × `T032 双层描边波普贴纸` | `diagonal_impact` · `3:4` | Y2K 高饱和赛璐璐碰撞模切波普贴纸字组，社媒首屏吸睛 |
| `#C03` | **现烤手作烘焙 · MALTDO** | `Aix0006 黏土定格` × `T033 软糯果冻奶油泡泡` | `negative_space` · `3:4` | 温润黏土质感搭配 S 形奶油波浪托底，拉满烘焙食欲感 |
| `#C04` | **精品手冲咖啡 · AM08** | `Aix0010 复古丝网印刷` × `T015 刀刻木版茶牌竖体` | `editorial_frame` · `2:3` | 复古专色网点叠加报头框线与圆形「烘」印章，匠人温度鲜明 |
| `#C08` | **AI 开发者峰会 · NEXCORE** | `Aix0083 红蓝全息巨像` × `T027 断笔切口赛博矩阵` | `depth_interlock` · `16:9` | 红蓝全息多面体核心穿透 45° 断笔矩阵大字，适配发布会主屏 |
| `#56` | **社区暖木吐司店** | `Aix0022 暖木深夜` × `T030 日系温润圆尾人文黑` | `depth_interlock` · `3:2` | 90 年代手绘暖木灯光下，前景金色麦穗轻叠笔画构成自然景深 |
| `#69` | **城市漫步导视** | `Aix0152 青橙停站` × `T019 圆环闭环现代等线` | `editorial_frame` · `3:2` | 青橙高对比矢量色块配合严谨网格报头与路线导语角标 |

<a id="styles"></a>
## 03 / 视觉风格案例与跨题材稳定性（160 款 · `Aix0001–Aix0160`）

<p align="center">
  <img src="assets/readme/style-spectrum.webp" width="100%" alt="十大代表性视觉风格案例缩略图：覆盖摄影、插画、平面、绘画、三维五大类别，含 Aix0001 雾青胶片人像、Aix0012 朱日禅意、Aix0003 扁平几何海报、Aix0005 厚涂油画、Aix0006 黏土定格、Aix0008 霓虹雨夜街拍、Aix0009 墨线装饰插画、Aix0010 复古丝网印刷、Aix0111 碎面星爆与 Aix0083 红蓝全息巨像。" />
</p>

全库收录 **160 种去母题化视觉风格**，每款均拆解为 `medium`（媒介）、`line`（线条）、`palette`（色彩）、`lighting`（光线）、`texture`（质感）、`composition`（构图）6 轴特征与避用护栏：

| 视觉类别 | 数量 | 代表风格案例 | 核心视觉与适用场景 |
|---|---:|---|---|
| `photographic` · 摄影 | 4 | [Aix0001 · 雾青胶片人像](skill/aix-style-library/styles/Aix0001/style.json) / [Aix0008 · 霓虹雨夜街拍](skill/aix-style-library/styles/Aix0008/style.json) | 胶片色温、光学景深、霓虹湿地面反光与纪实质感 |
| `illustration` · 插画 | 62 | [Aix0012 · 朱日禅意](skill/aix-style-library/styles/Aix0012/style.json) / [Aix0009 · 墨线装饰插画](skill/aix-style-library/styles/Aix0009/style.json) | 东方留白意境、细腻线描版画、水彩绘本与叙事插图 |
| `graphic` · 平面 | 54 | [Aix0003 · 扁平几何海报](skill/aix-style-library/styles/Aix0003/style.json) / [Aix0010 · 复古丝网印刷](skill/aix-style-library/styles/Aix0010/style.json) | 丝网叠印网点、几何构成海报、波普色彩与杂志版面 |
| `painting` · 绘画 | 30 | [Aix0005 · 厚涂油画](skill/aix-style-library/styles/Aix0005/style.json) / [Aix0111 · 碎面星爆](skill/aix-style-library/styles/Aix0111/style.json) | 笔触厚涂、水墨宣纸渗化、强肌理与高张力艺术表现 |
| `3d` · 三维 | 10 | [Aix0006 · 黏土定格](skill/aix-style-library/styles/Aix0006/style.json) / [Aix0083 · 红蓝全息巨像](skill/aix-style-library/styles/Aix0083/style.json) | 黏土手作体积、全息材质、低多边形与超现实棚拍光影 |

### 跨题材稳定性验证：换题材不失风格，保留你的画面本意

<p align="center">
  <img src="assets/readme/cross-subject.webp" width="100%" alt="Aix0006 黏土定格风格在人物、物体、场景三类不同题材下的实测输出：画面主体按需求自由切换，黏土指纹肌理、圆润倒角与柔和影棚光始终一致。" />
</p>

<p align="center"><sub>以 <code>Aix0006 黏土定格</code> 为例：从「人物（山坡旅人）」到「物体（早餐盘）」再到「场景（街角面包店）」，只继承风格特征而不复制示例图母题。</sub></p>

<a id="typography"></a>
## 04 / 精选标题字体与字样卡（36 款 · `T001–T036`）

<p align="center">
  <img src="assets/readme/typography-spectrum.webp" width="100%" alt="六大家族代表黑白标准字样卡：T001 重墨苍劲榜书、T008 卷草星芒花体宋、T018 飞檐碑刻古韵等线、T020 负空间河流巨构黑、T025 刀锋斜切科技重黑、T031 高亮涂抹导视斜黑。" />
</p>

从 200+ 商业标题字与字组版式中蒸馏出 **6 大家族 × 6 款母型**，均附 `core / support / accent` 骨相规则与 640×480 无水印黑白标准字样卡（`specimen.webp`）：

| 字体家族 | 编号范围 | 代表母型 | 典型骨相特征与适用海报 |
|---|---|---|---|
| `calligraphy` · 东方书道 | `T001–T006` | [T001 · 重墨苍劲榜书](skill/aix-style-library/typography/T001/type.json) / `T002 疾风飞白行草` / `T005 悬针极简禅书` | 枯笔飞白、山水散锋、文人行书、流行手写；适茶酒、文旅、节气与音乐封面 |
| `serif_swash` · 宋韵游丝 | `T007–T012` | [T008 · 卷草星芒花体宋](skill/aix-style-library/typography/T008/type.json) / `T007 斜切飘带细宋` / `T010 丝带回环高反差` | 高反差衬线、长弧丝带撇捺、卷草花饰、钢笔游丝；适美妆、电影、文学书封 |
| `stone_seal` · 碑拓徽章 | `T013–T018` | [T018 · 飞檐碑刻古韵等线](skill/aix-style-library/typography/T018/type.json) / `T015 刀刻木版茶牌竖体` / `T017 团花海棠窗格徽章` | 金石拓片、老字号招牌隶、盘长篆线、窗格印框；适咖啡茶饮、非遗与博物馆 |
| `geometric_modern` · 几何构成 | `T019–T024` | [T020 · 负空间河流巨构黑](skill/aix-style-library/typography/T020/type.json) / `T019 圆环闭环现代等线` / `T023 中轴流线夹心衬线` | 正圆闭环、S 形负空间通道、极简意象线构、中缝竖排西文；适建筑展、户外与 3C |
| `heavy_display` · 锋芒重黑 | `T025–T030` | [T025 · 刀锋斜切科技重黑](skill/aix-style-library/typography/T025/type.json) / `T027 断笔切口赛博矩阵` / `T030 日系温润圆尾人文黑` | 鹰嘴刀锋、闪电折角、45° 断笔切口、治愈圆尾；适 AI 峰会、新能源与动画海报 |
| `pop_ornament` · 波普字组 | `T031–T036` | [T031 · 高亮涂抹导视斜黑](skill/aix-style-library/typography/T031/type.json) / `T032 双层描边波普贴纸` / `T033 软糯果冻奶油泡泡` | 胶囊高亮底托、双层贴纸描边、Q 弹奶油字、体积光晕；适快消潮饮、烘焙与社媒封面 |

<a id="engine"></a>
## 05 / 骨肉分离，三轴融合机制

<p align="center">
  <img src="assets/readme/triad-anatomy.webp" width="100%" alt="三轴融合对比实例：Pair 01 展示 Aix0012 朱日禅意 + T001 重墨苍劲榜书 + negative_space 版式融合为 #00a 半山煮茶海报；Pair 02 展示 Aix0083 红蓝全息巨像 + T027 断笔切口赛博矩阵 + depth_interlock 版式融合为 #C08 算力纪元海报。" />
</p>

为什么直接让文生图模型“写上大字”或“参考某张字体图”常常会贴出违和黑框或照搬样张原词？Aix `0.8.0` 把三个正交维度解耦再编译：

1. **视觉风格管“肉”**：提供媒介、配色、光影与材质肌理，自动剥离参考图原有的无关母题。
2. **标准字样卡管“骨”**：只传递 `core` 笔画骨架、`support` 主副标编排与 `accent` 装饰挂件，并在提示词中硬性禁止抄写样张原词与黑白死底。
3. **海报版式管“空间与染色”**：内置 6 套版式原型（详见 [poster-layouts.md](skill/aix-style-library/references/poster-layouts.md)），控制留白让位、前景穿插遮挡与文字白名单护栏。

<p align="center">
  <img src="assets/readme/workflow.svg" width="100%" alt="Aix 三轴海报编译流程：01 输入海报意图 → 02 检索与双向配对 → 03 三轴编译与护栏 → 04 宿主图像生成。" />
</p>

> 6 套内置版式原型：`negative_space`（三分留白意境型）· `depth_interlock`（巨字景深穿插型）· `editorial_frame`（杂志画框报头型）· `central_totem`（中轴仪式图腾型）· `diagonal_impact`（斜向破格动势型）· `type_hero`（字主画辅概念型）

<a id="quick-start"></a>
## 06 / 开始使用

将完整的 [skill/aix-style-library/](skill/aix-style-library/) 目录复制到你的 Agent / 宿主 Skills 路径即可使用（纯 Python 3.11+ 标准库构建，零第三方运行时依赖）。

### 对话式自然语言调用

```text
使用 $aix-style-library 的 Aix0012 风格 + T001 重墨苍劲榜书，
做一张竖版 3:4 海报，主标题「半山煮茶」，副标「MOUNTAIN TEA CEREMONY」，印章「茗」。
画面是一只盛着热茶的粗陶茶席立于雾气山石与朱红圆日之间，允许把字体黑白标准字样卡作为字形参考。
```

```text
使用 $aix-style-library，我要做一张「AI 开发者峰会」16:9 横屏主视觉，主标题「算力纪元」，
帮我推荐 3 套最登对的视觉风格 + 标题字体组合，先推荐方案不生图。
```

```text
使用 $aix-style-library 的 T006 潇洒流行手写，单独生成一张白底黑字的「去有风的地方看云」纯艺术字设计稿。
```

<a id="protocol"></a>
## 07 / CLI 命令与本地校验

```bash
# 1. 查询与检索视觉风格
python3 skill/aix-style-library/scripts/aix.py get --id 0012
python3 skill/aix-style-library/scripts/aix.py search --terms 禅意,留白 --limit 3

# 2. 查询、统计与检索标题字体
python3 skill/aix-style-library/scripts/aix.py type-get --id T001
python3 skill/aix-style-library/scripts/aix.py type-search --terms 书法,飞白 --limit 3
python3 skill/aix-style-library/scripts/aix.py type-facets

# 3. 风格 × 字体双向亲和度配对 & 版式原型
python3 skill/aix-style-library/scripts/aix.py pair --style 0012 --limit 3
python3 skill/aix-style-library/scripts/aix.py pair --type T027 --limit 3
python3 skill/aix-style-library/scripts/aix.py layouts

# 4. 全库索引重建与一致性校验
python3 skill/aix-style-library/scripts/aix.py build-index
python3 skill/aix-style-library/scripts/aix.py validate --scope all

# 5. 运行完整单元测试
uv run --with pillow --with jsonschema python3 -m unittest discover -s tests -v
```

完整开发与集成协议详见 [protocol.md](skill/aix-style-library/references/protocol.md)、[composition.md](skill/aix-style-library/references/composition.md)、[poster-layouts.md](skill/aix-style-library/references/poster-layouts.md) 与 [host-tools.md](skill/aix-style-library/references/host-tools.md)。

---

<p align="center">
  <strong>Find the look. Shape the type. Keep the intent.</strong><br />
  <sub>让每一种画风都能跨题材复用，让每一张海报的文字与画面浑然一体 · <a href="https://aix-style.vercel.app">在线浏览 aix-style.vercel.app</a></sub>
</p>
