# Aix 请求、响应与错误协议

仅在需要构造请求、解释机器输出或处理失败时读取本文件。风格数据字段见 `schemas/style.schema.json`。

## 命令

所有命令使用 Skill 根目录下的脚本绝对路径调用，不假设当前目录：

```text
python <skill-root>/scripts/aix.py get --id 0001 [--version 1.1.0]
python <skill-root>/scripts/aix.py search --terms 柔和,水彩 [--query 柔和水彩] [--category illustration] [--limit 3]
python <skill-root>/scripts/aix.py search --input <request.json | ->
python <skill-root>/scripts/aix.py list [--category photographic] [--tag 胶片] [--suitable 封面] [--limit 20] [--offset 0]
python <skill-root>/scripts/aix.py facets
python <skill-root>/scripts/aix.py prepare --input <request.json | ->
python <skill-root>/scripts/aix.py validate --scope all
python <skill-root>/scripts/aix.py validate --scope release --evidence-root <dir> [--baseline <dir>]
python <skill-root>/scripts/aix.py build-index
```

运行命令（`get`/`search`/`list`/`facets`/`prepare`）只依赖 Python 标准库，不联网、不写入风格库。`search` 与 `prepare` 均支持 `--input -` 直接从 stdin 读取 UTF-8 JSON，无需创建临时请求文件；若使用文件输入，由调用者写入工作目录或临时目录。

## 请求

### `get`
通过 `--id` 直接传编号，`--version` 可选（须为三段版本号 `X.Y.Z`）。

### `search`
支持两种互斥传参方式：
1. **快捷参数**：`--terms` 必填（中/英文逗号分隔，1～8 项），可选 `--query`（缺省时由 `terms` 拼接）、`--category`、`--limit`（1～5，默认 3）。
2. **JSON 输入**（`--input <file>` 或 `--input -`，上限 64 KiB，结构见 `schemas/request.schema.json`）：

```json
{"api_version":"1.0","operation":"search","query":"适合儿童绘本的柔和水彩",
 "terms":["儿童绘本","柔和","水彩"],"category":null,"limit":3}
```

- 检索范围覆盖 `name`、`aliases`、`tags`、`suitable_for`、一级分类中英文名及 `description`，并结合 `references/synonyms.json` 进行同义词扩展与复合短语回退切分。
- 候选必须至少有一项有效命中（≥ 4 分或短语回退命中），且 `score` 与 `matched_terms`、`reason` 严格一致，无黑箱加分。无匹配返回空列表（`status=ok`）。

### `list` 与 `facets`
- `list`：按 ID 数值升序稳定分页列出 `active` 风格。支持 `--category`（合法一级分类）、`--tag`（标签子串匹配）、`--suitable`（适用题材子串匹配）、`--limit`（1～50，默认 20）、`--offset`（≥0，默认 0）。
- `facets`：不接受额外参数，返回全库 `active` 风格的分类统计、高频标签（至多 40 项）与高频适用题材（至多 30 项），用于先览全貌再筛选。

### `prepare`
使用 UTF-8 JSON（`--input <file>` 或 `--input -`，上限 64 KiB）：

```json
{"api_version":"1.0","operation":"prepare","style_id":"0001","style_version":null,
 "mode":"generate","target":"generic-text-v1","strength":"balanced",
 "intent":{"description":"需要保留的完整画面意图","aspect_ratio":"1:1",
           "text_literals":["春日限定"],"must_preserve":["红色机身"]},
 "resolution":{"exclude_features":[{"id":"F02","reason":"排除原因"}],"exclude_avoid":[]}}
```

- `style_id` 由脚本归一化，可写 `0001`、`1`、`Aix0001`。
- `mode` 只表达用户意图，脚本不会自行出图。
- `target` 支持三种目标：
  - `generic-text-v1`：中文单段落文本，`negative_prompt` 固定为 `null`，避用项内联在「避免出现：」行（100% 向后兼容）；
  - `structured-v1`：正向 `final_prompt` 不含避用句，全部避用项与护栏统一输出至 `negative_prompt`；
  - `generic-en-v1`：面向英文优先模型的结构化英文标签提示词，避用项输出至 `negative_prompt`。
- `strength` 必须显式填写：`light`=core，`balanced`=core+support，`strong`=core+support+accent。
- **全局防乱码护栏**：当 `intent.text_literals` 为空时，脚本自动在避用/负向中追加通用防伪文字护栏；当 `text_literals` 非空时自动跳过，避免误伤用户画中文字。
- `intent.description` 及各文本字段拒绝纯空白字符串。`aspect_ratio` 自动约分（`18:32` → `9:16`）。`text_literals` 与 `must_preserve` 去重且逐字保留。
- `exclude_features` 只能排除当前强度原本会选中的组件，否则 `INVALID_REQUEST`。

## 响应信封

所有命令向 stdout 输出一个 JSON 对象（Schema 见 `schemas/response.schema.json`）：

```json
{"api_version":"1.0","operation":"get","status":"ok","code":"OK","message":"...",
 "data":{},"warnings":[],"meta":{"library_version":"0.7.0",
 "execution_mode":"script","elapsed_ms":4}}
```

- `status` 为 `ok` 或 `error`；失败时 `data` 为 `null`。
- `execution_mode` 为 `script` 或 `manual_fallback`；人工降级时 `elapsed_ms` 与未计算的摘要为 `null`。
- stdout 只有一个 JSON 对象；调试信息在 stderr，默认无堆栈。

## 错误码与应做的事

| 错误码 | 退出码 | Agent 行为 |
|---|---:|---|
| `INVALID_REQUEST` | 2 | 修正可确定的格式/参数问题；缺实质意图时澄清 |
| `INVALID_STYLE_ID` | 2 | 请用户核对编号，不猜号 |
| `STYLE_NOT_FOUND` | 3 | 明确不存在；有视觉描述时可另做搜索，不自动代用 |
| `STYLE_NOT_ACTIVE` | 3 | 说明尚未发布，不拿草稿执行 |
| `STYLE_DEPRECATED` | 3 | 展示 `REPLACEMENT_SUGGESTED` 的替代编号（`get`/`prepare` 均返回），等用户选择 |
| `STYLE_VERSION_UNAVAILABLE` | 3 | 说明可用版本，不静默替代、不联网下载 |
| `STYLE_INVALID` | 4 | 停止该风格，指出维护问题 |
| `ASSET_MISSING` | 4 | 正式流程停止，不声称风格完整可用 |
| `PATH_OUTSIDE_LIBRARY` | 4 | 停止并报告资源问题 |
| `SCHEMA_UNSUPPORTED` | 4 | 告知需要匹配版本，不自改数据 |
| `INDEX_MISSING` / `INDEX_STALE` | 4 | 告知维护者重建；编号调用仍可独立使用 |
| `DEPENDENCY_MISSING` | 4 | 发布校验缺少开发依赖；由维护者安装，不自动安装 |
| `RELEASE_NOT_READY` | 4 | 正式发布门槛或证据不完整，保留失败原因，不降为预览绕过 |
| `STYLE_NOT_APPLICABLE` | 5 | 说明核心冲突，请用户改需求或另选风格 |
| `TARGET_UNSUPPORTED` | 5 | 回到受支持目标（`generic-text-v1` / `structured-v1` / `generic-en-v1`） |
| `INTERNAL_ERROR` | 6 | 一次简明报告，不无限重试 |

## 警告码

脚本只产生自己有证据的警告；宿主能力相关警告由 Agent 交接层补充。

| 警告码 | 含义 |
|---|---|
| `STYLE_ADJUSTED` | 为保留明确要求而省略了风格组件 |
| `NEGATIVE_ADJUSTED` | 为保留用户要求而省略了避用建议 |
| `WEAK_FIT` | 题材落在 `weak_for`，由 Agent 判断并说明 |
| `IMAGE_NOT_VIEWED` | 仅使用文本/alt，未实际打开缩略图 |
| `UNVERIFIED_FALLBACK` | 无脚本，未完成 Schema、摘要等确定性检查 |
| `GENERATION_UNAVAILABLE` | 用户要求出图但无可用工具 |
| `RATIO_APPROXIMATED` | 工具只能近似尺寸，实际比例不同 |
| `REPLACEMENT_SUGGESTED` | 弃用风格给出已登记替代，仍需用户确认 |
| `PREVIEW_ONLY` | 仅通过预览发布校验，未认证真实出图或正式质量 |

警告不能掩盖应返回 error 的情况。维护命令细节见 `release.md`。坏库元数据返回 `SCHEMA_UNSUPPORTED` 且 `meta.library_version` 为 `null`；未知子命令在响应中使用 `operation="unknown"`。

## 降级

| 环境问题 | 允许行为 | 禁止声称 |
|---|---|---|
| 无 Python/禁止脚本 | 按规范 ID 直接读取 `styles/<ID>/style.json`，按合成规则处理；标记 `manual_fallback`，`content_hash=null`，附 `UNVERIFIED_FALLBACK` | 已执行 Schema、hash 或完整路径校验 |
| 无视觉工具 | 使用名称、description、alt、features | 已观看缩略图 |
| 无图像生成工具 | 返回提示词与 `GENERATION_UNAVAILABLE` | 已生成图片 |
| 图片无法显示 | 提供可访问路径与文字描述 | 图片已成功展示 |
| 缩略图缺失 | 脚本失败；人工模式只说明数据不完整 | 完整可用风格、视觉验证通过 |
| 资源不可读取 | 明确说明不能访问，停在事实层 | 根据编号凭空猜风格 |
