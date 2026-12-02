# Aix 请求、响应与错误协议

仅在需要构造请求、解释机器输出或处理失败时读取本文件。风格字段见 `schemas/style.schema.json`，字体字段见 `schemas/typography.schema.json`。

## 命令

所有命令使用 Skill 根目录下的脚本绝对路径调用，不假设当前目录：

```text
# 视觉风格查询与检索（Aix0001..Aix0160）
python <skill-root>/scripts/aix.py get --id 0001 [--version 1.2.0]
python <skill-root>/scripts/aix.py search --terms 柔和,水彩 [--query 柔和水彩] [--category illustration] [--limit 3]
python <skill-root>/scripts/aix.py search --input <request.json | ->
python <skill-root>/scripts/aix.py list [--category photographic] [--tag 胶片] [--suitable 封面] [--limit 20] [--offset 0]
python <skill-root>/scripts/aix.py facets

# 标题字体查询与检索（T001..T036）
python <skill-root>/scripts/aix.py type-get --id T001 [--version 1.0.0]
python <skill-root>/scripts/aix.py type-search --terms 书法,飞白 [--query 苍劲飞白书法] [--category calligraphy] [--limit 3]
python <skill-root>/scripts/aix.py type-search --input <request.json | ->
python <skill-root>/scripts/aix.py type-list [--category calligraphy] [--tag 飞白] [--suitable 海报] [--limit 20] [--offset 0]
python <skill-root>/scripts/aix.py type-facets

# 海报双向配对、版式原型与提示词编译
python <skill-root>/scripts/aix.py pair --style 0012 [--limit 3] [--exclude-types T005,T011]
python <skill-root>/scripts/aix.py pair --type T001 [--limit 3] [--exclude-styles Aix0004,Aix0012]
python <skill-root>/scripts/aix.py pair --input <request.json | ->
python <skill-root>/scripts/aix.py layouts
python <skill-root>/scripts/aix.py prepare --input <request.json | ->

# 校验与索引维护
python <skill-root>/scripts/aix.py validate --scope all
python <skill-root>/scripts/aix.py validate --scope release --evidence-root <dir> [--baseline <dir>]
python <skill-root>/scripts/aix.py build-index
```

全部运行命令均只依赖 Python 3.11+ 标准库，不联网、不写入库文件。`search`、`type-search`、`pair` 与 `prepare` 均支持 `--input -` 从 stdin 读取 UTF-8 JSON。

## 请求契约

### `get` 与 `type-get`
- `get --id <编号>`：支持 `0001`、`1`、`Aix0001`、`aix-0001` 归一化为 `Aix0001`。
- `type-get --id <编号>`：支持 `T001`、`t1`、`T-001`、`AixT001`、`type-001`、`001` 归一化为 `T001`。

### `search` 与 `type-search`
支持快捷参数（`--terms` 必填，逗号分隔 1～8 项，可选 `--query`、`--category`、`--limit` 1～5）或 JSON 输入（`operation` 分别为 `"search"` 与 `"type-search"`）。
- `type-search` 支持的 `category`：`calligraphy`（东方书道）、`serif_swash`（宋韵游丝）、`stone_seal`（碑拓徽章）、`geometric_modern`（几何构成）、`heavy_display`（锋芒重黑）、`pop_ornament`（波普字组）。

### `pair`（风格 × 字体双向亲和度配对）
必须且只能指定 `--style <编号>` 或 `--type <编号>` 之一（可选 `--limit` 1～5，默认 3；并支持 `--exclude-styles` / `--exclude-types` 逗号分隔列表或在 JSON 请求中传 `exclude_styles` / `exclude_types` 用于系列图去重）：
- `style_to_typography`：根据风格的媒介分类、标签、适用题材及字体的 `affinity` / `clash_tags` 评分，过滤排除列表后返回最匹配的字体候选、推荐海报版式 `recommended_layout` 及匹配理由；自动对字体大类做适度多样性均衡。
- `typography_to_style`：过滤排除列表后反向推荐最契合该字体的视觉风格候选。

### `prepare`（兼容普通画面模式与海报三轴融合模式）

#### 1. 普通画面模式（不传 `poster` 字段，与 0.7.0 完全一致）
```json
{"api_version":"1.0","operation":"prepare","style_id":"0001","style_version":null,
 "mode":"generate","target":"generic-text-v1","strength":"balanced",
 "intent":{"description":"需要保留的完整画面意图","aspect_ratio":"1:1",
           "text_literals":["春日限定"],"must_preserve":["红色机身"]},
 "resolution":{"exclude_features":[],"exclude_avoid":[]}}
```

#### 2. 海报融合模式（传入 `poster` 对象）
```json
{"api_version":"1.0","operation":"prepare","style_id":"0012","style_version":null,
 "mode":"generate","target":"generic-text-v1","strength":"balanced",
 "intent":{"description":"粗陶茶碗立于雾气山石之上，远处层峦留白","aspect_ratio":"3:4",
           "text_literals":[],"must_preserve":["粗陶茶碗"]},
 "poster":{
   "typography_id":"T001",
   "typography_version":null,
   "typography_strength":"strong",
   "layout":"negative_space",
   "use_specimen_reference":false,
   "copy":{
     "headline":"山野秋茶",
     "subheadline":"AUTUMN MOUNTAIN TEA",
     "kicker":"甲辰秋日 · 寻味山林",
     "seal_or_badge":"茗"
   }
 },
 "resolution":{
   "exclude_features":[],
   "exclude_avoid":[],
   "exclude_type_features":[],
   "exclude_type_avoid":[]
 }}
```

- **纯艺术字模式**：当传入 `poster` 时，允许将 `style_id` 设为 `null`，生成不绑定插画/摄影风格的独立艺术字标题提示词。未传入 `poster` 时 `style_id` 仍为必填字符串。
- **`typography_strength`**：缺省为 `null` 时继承顶层 `strength`；当背景细节极丰富时可单独设为 `light` 或 `balanced` 收起 `accent` 装饰挂件，大留白海报可设为 `strong`。
- **`layout`**：支持 `negative_space`、`depth_interlock`、`editorial_frame`、`central_totem`、`diagonal_impact`、`type_hero`；缺省为 `null` 时自动取所选字体的首选版式。
- **`use_specimen_reference`**：默认 `false`；设为 `true` 时在响应 `data.poster.specimen_reference` 中标记启用，并在提示词内追加严格的“仅参考笔画骨架、禁止抄袭样张原词与黑白底色”护栏。

## 错误码与警告码

新增字体与海报相关错误码（其余与 0.7.0 一致，详见 `schemas/response.schema.json`）：

| 错误码 | 退出码 | 含义与 Agent 行为 |
|---|---:|---|
| `INVALID_TYPOGRAPHY_ID` | 2 | 字体编号格式非法，请核对 `T001` 等编号，不猜号 |
| `TYPOGRAPHY_NOT_FOUND` | 3 | 指定字体不存在；可改用 `type-search` 检索候选，不静默替换 |
| `TYPOGRAPHY_NOT_ACTIVE` / `TYPOGRAPHY_DEPRECATED` | 3 | 草稿或已弃用字体，展示替代建议等用户确认 |
| `TYPOGRAPHY_VERSION_UNAVAILABLE` | 3 | 指定字体版本不在当前包内 |
| `TYPOGRAPHY_INVALID` | 4 | 字体 JSON 结构或规则不合法 |
| `TYPOGRAPHY_NOT_APPLICABLE` | 5 | 所选字体的全部 `core` 骨架组件均被排除 |

新增海报警告码：
- `TYPOGRAPHY_ADJUSTED` / `TYPOGRAPHY_NEGATIVE_ADJUSTED`：因用户明确要求省略了字体组件或字体避用项。
- `HEADLINE_LENGTH_WARNING`：`poster.copy.headline` 有效字词数超出该字体 `recommended_chars.max`，提醒精炼主标题防粘连。
- `STYLE_TYPE_CLASH`：所选视觉风格触发了字体的 `clash_tags` 调性冲突提醒。
- `SPECIMEN_REFERENCE_ENABLED`：已开启黑白标准字样卡参考，提醒交接层遵守仅参考字形骨架规则。
- `RATIO_APPROXIMATED`：`intent.aspect_ratio` 不在常规 7 种宿主原生比例（`1:1`、`2:3`、`3:2`、`3:4`、`4:3`、`9:16`、`16:9`）内，提示最接近映射比例及安全留白裁切建议。
