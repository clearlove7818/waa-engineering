# waa-engineering
<!-- doc-vibecoding
职责与边界：本文件为 waa-engineering 公共仓库活文档树干，唯一维护全局基线与当前状态、23 文件目录布局、四项技能分工与门禁契约、六维人机协同与子代理调度、核心工程防呆、可选物理私人经验库契约及演进红线；零代码使用者的积木式 Prompt、日常话术与操作指南归属分枝 docs/使用教程.md，上游归属与许可原文归属 THIRD_PARTY_NOTICES.md。
现行真相与历史：§1–§3 为 4A 现行态（随版本交付原地刷新）；§4 为 4B 演进与防重踩记录（严格时间倒序顶置追加）；§5 为许可、致谢与外部参考定义。
维护自检：写前重读磁盘最新稿；全局基线仅在本文件 #baseline 单槽维护；保留被引用旧标题兼容锚点且避免与现行标题 slug 重名；不出现本地私有路径、未公开业务项目名、外部草稿链接、第三方技能管理器名或正文行内裸 https URL。
-->

规则守下限，方法交给模型。`waa-engineering` 是面向多客户端的标准 Agent Skills 公共仓库，以零脚本、零 Hook、零外网 CDN、零后台循环的纯指令形态提供**四项独立技能（1 自动 + 3 手动三锁）**，分别负责「工程规划、实施、深模块重构与受控子代理协同」「业务只读交付验收与全仓独立体检」「单责脱敏经验卡记录」及「一句话上游同步评估、物理队列复盘演进与新设备一键建库」，让不读源码的产品或项目负责人也能直接通过六维自然语言抓手掌控工程交付、自主选择复核方式并完成核验。

当前发布状态、四项技能验证边界与上游基线统一维护于 [全局基线与当前状态](#baseline)；如果你不看源码、希望直接复制 6 大协同抓手积木 Prompt 与日常话术上手使用，请先阅读本活文档树的零代码专题分枝 [小白使用教程](docs/使用教程.md)。

> **English Summary**: `waa-engineering` packages four independent, standalone-installable Agent Skills under the standard multi-client `skills/<skill-name>/` layout — `waa-engineering` (sole auto + manual planning, implementation, deep-module consolidation with zero-subagent Design It Twice, silent domain-doc awareness, six-dimensional collaboration, and on-demand `N/K` worker scheduling), `waa-engineering-review` (triple-locked manual business-read-only delivery acceptance with user-chosen same-session vs. clean-session review, on-demand Mode B cold health audit, optional user-designated `.md` report output, and zero vault access), `waa-engineering-capture` (triple-locked manual single-responsibility experience card recorder), and `waa-engineering-evolve` (triple-locked manual retrospective, zero-vault one-sentence upstream skill sync with mandatory decision pause, recoverable archiving, fresh-machine library bootstrap, and replay governance) — compatible with Claude Code, Codex, OpenCode, and Antigravity with zero bundled scripts, hooks, external CDNs, or background loops (solo usage needs no external skill; actual subagent delegation requires an available, task-authorized `waa-agent-delegation` skill).

<a id="baseline"></a>
## 1. 全局基线与当前状态

本节为全树唯一全局基线槽，其余分枝与文档只引用 `#baseline` 而不复写版本横幅或基线表。

- **当前代码与发布基线**：**已发布（`v0.5.1`）**——托管于 GitHub 仓库 `clearlove7818/waa-engineering`（全仓 **23 个公开文件**、**4 项独立技能**、零捆绑脚本／Hook／外网 CDN／后台循环）；本版本在 `v0.5.0` 基线上增量补齐 `waa-engineering-review`（Mode A 与 Mode B）按当轮显式指令向用户指定 `.md` 文件新建或非破坏性追加完整中文报告、回读确认与精简对话回执的能力（默认零写盘、被审业务目标严格只读、私库零访问且仅凭路径字符串拦截不读 `loop_root`、严禁 HTML/CDN）。在既有 `v0.4.0` 四权分立与 Antigravity CLI 实机核验基线上，`v0.5.0` 完成三项核心升级：① **Clean Code 模块化重构**（`Engineering` 按需抽出 `worker-scheduling.md`、`Review` 按需抽出互斥 Mode B `cold-health-audit.md`、`Evolve` 解体旧混装 `loop-and-upstream.md` 为 4 份单一职责按需参考 `upstream-sync.md` / `vault-archiving.md` / `vault-bootstrap.md` / `candidate-replay.md`，`Capture` 零改动）；② **`Evolve` 一句话上游升级闭环**（绕过私库前置、支持零私库/空库直达、内嵌 4 问价值标尺与重看台账、State 3 强制零写盘停等拍板）；③ **取消“必须新开会话独立复核”的硬锁**（全仓 6 文件 24 处活跃位点统一改为推荐新会话并提示盲区、最终由用户自选原会话或新会话，保留诚实标注与零放水反作假底线），并同步集成 `mattpocock/skills` 高价值深模块/领域文档精华及原型转工程/依赖稳定微护栏。**已完成验证范围**：`v0.4.0` 既有静态全检、第 1–4 关隔离回归与 Antigravity CLI 真机验证；`v0.5.0` 全仓静检、两套四处冻结模板逐字节一致核对、全仓强制新会话残留零检出、`skills/` 精确 4 技能发现核验与停改独立工友终验（`PASS`）；`v0.5.1` 全仓静态全检、两套四处冻结模板逐字节一致校验、元数据精确计数核对、反矛盾可证伪检索与两轮零历史独立工友终验放行（0 阻塞缺陷、0 维护隐患）。
- **仓库规模与常驻开销**：全仓共 **23 个公开文件**（根目录 4 份基础与许可文件 + `docs/` 下 1 份零代码教程分枝 + `skills/` 下 **18 份文件**覆盖 4 项独立技能，对应 Claude Code、Codex、OpenCode、Antigravity 四客户端共 `4 × 4 = 16` 个长期启用项；`skills/waa-engineering-evolve/assets/loop-template/` 内置 3 份脱敏起步文件且不含 `SKILL.md`，多技能发现精确识别 4 项技能）。4 项常驻元数据（`name + description`）纯文本参考估算合计约 **249–388 Token**（187 词 / 1,553 字符，不含宿主包装，仅作参考，正文及按需参考不设硬性字数或 Token 上限）。
- **上游归属基线**：工程方法论改编自 `unclebob/ub-mode`（`master@3da62bf3`，MIT）、`DietrichGebert/ponytail`（`5cc61361`，MIT）与 `mattpocock/skills`（`main@0cf239c8`，MIT），未捆绑任何上游 CLI、脚本、Hook 或外网 CDN，完整提交哈希与三份 MIT 原文见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。
- **当前未验边界**：以下四类项目仍**未验证／延后**，本版本不作超范围宣称：① OpenCode、Claude Code 与 Codex 桌面端其余三客户端的真机端到端安装、发现、手动锁与调用矩阵；② Antigravity 下的多子代理真机派发实测；③ `v0.5.0` / `v0.5.1` 同步安装后的实机端到端演练（空私库一句话上游升级、高风险同会话松绑与用户指定 `.md` 新建/追加回读）；④ 上线后的完整 `2/6` 次候选升级回放运行。

| 技能名称与目录 | 触发与门禁模式 | 当前基线与验证边界 |
|---|---|---|
| `waa-engineering`（`skills/waa-engineering/`） | **唯一自动 + 手动**（无手动锁；自动排除纯问答、产品战略与纯文档/PRD；零私库访问） | `v0.5.1`（与 `v0.5.0` 3 文件逐字节零改动：正文 + 按需 `worker-scheduling.md` 与 `review-checklist.md`；含静默 `GLOSSARY`/`docs/adr/` 感知、YAGNI 热点与防碎纯函数、零子代理单 Agent 二次设计、4 类依赖与私密内部缝、原型转工程与不擅自换库微护栏、按需跨会话原字交接与高风险推荐新会话复核、用户自选原会话或新会话）；已完成静态全检与独立工友终验，多子代理及三端真机矩阵未验／延后 |
| `waa-engineering-review`（`skills/waa-engineering-review/`） | **仅手动（三道手动锁）** + 业务目标严格只读（默认零写盘，仅允许按当轮显式路径写入/追加纯 `.md` 报告）+ **零私库访问** | `v0.5.1`（3 文件：正文内联 Mode A 与共享反作假核 + 按需 `cold-health-audit.md` Mode B；支持用户自选原会话或新会话、诚实标注与防冒充门禁；Mode B 补齐静默 `GLOSSARY`/`docs/adr/`、4 类依赖、3 档中文强度与纯 Markdown 横向对比表，严禁 HTML；新增当轮显式指定目标 `.md` 报告新建或非破坏性追加、拒写被审业务文件与私库路径（仅凭路径字符串拦截，严禁读取 `loop_root`）、回读确认与对话精简回执）；已完成全仓静态全检与两轮零历史独立工友终验放行，实机端到端与三端真机矩阵未验／延后 |
| `waa-engineering-capture`（`skills/waa-engineering-capture/`） | **仅手动（三道手动锁）** + 单责脱敏记卡（不审计/不改业务代码/不跑构建/不写配置指针） | `v0.5.1`（与 `v0.4.0` / `v0.5.0` 3 文件逐字节零改动：内置 `经验卡/1` 模板、两周后独立可读性检查、空窗拒写、草稿与落盘双态及跨目录双重查重）；已完成 `v0.4.0` 静态全检与 Antigravity CLI 实测，三端真机矩阵未验／延后 |
| `waa-engineering-evolve`（`skills/waa-engineering-evolve/`） | **仅手动（三道手动锁）** + 双只读默认入口（私库复盘 / 一句话上游同步，5 底线 vs 6 项另行授权） | `v0.5.1`（9 文件：5 路由总控 `SKILL.md` + 4 份单一职责按需参考 `upstream-sync.md` / `vault-archiving.md` / `vault-bootstrap.md` / `candidate-replay.md` + 3 份起步模板；支持零私库/空库一句话上游升级闭环并在 State 3 强制停等拍板、保留 inline 中断归结与损坏 `E-*` 检测、取消重大改动/自改强制新会话锁，同步校准 `upstream-sync.md` 中 `Review` 只读与按需 `.md` 报告边界）；已完成 `v0.5.1` 静态全检与零历史独立工友终验放行，上线后 `2/6` 回放与三端真机矩阵未验／延后 |

<a id="调用方式与防误触门禁"></a>
## 2. 仓库结构、专题分枝与四项技能职责

本仓采用工具无关的标准 Agent Skills 独立目录布局（`skills/<skill-name>/`），可直接挂载至 Claude Code、Codex、OpenCode 与 Antigravity 等多客户端；下面说明 **23 个公开文件**的组织方式、Clean Code 拆分因果、四项技能门禁契约及零代码分枝路由。

### 2.1 仓库 23 文件布局与「四技能十八文件」Clean Code 分层设计

全仓 **23 个公开文件**分布在根目录基础文档（4 份）、零代码分枝目录 `docs/`（1 份）与技能目录 `skills/`（**18 份**，覆盖 4 项独立技能）下：

```text
waa-engineering/
├── README.md
├── LICENSE
├── THIRD_PARTY_NOTICES.md
├── .gitignore
├── docs/
│   └── 使用教程.md
└── skills/
    ├── waa-engineering/
    │   ├── SKILL.md
    │   └── references/
    │       ├── worker-scheduling.md
    │       └── review-checklist.md
    ├── waa-engineering-review/
    │   ├── SKILL.md
    │   ├── agents/
    │   │   └── openai.yaml
    │   └── references/
    │       └── cold-health-audit.md
    ├── waa-engineering-capture/
    │   ├── SKILL.md
    │   ├── agents/
    │   │   └── openai.yaml
    │   └── references/
    │       └── card-format.md
    └── waa-engineering-evolve/
        ├── SKILL.md
        ├── agents/
        │   └── openai.yaml
        ├── references/
        │   ├── upstream-sync.md
        │   ├── vault-archiving.md
        │   ├── vault-bootstrap.md
        │   └── candidate-replay.md
        └── assets/
            └── loop-template/
                ├── README.md
                └── 模板/
                    ├── 经验卡.md
                    └── 演进记录.md
```

之所以采用**四项独立技能、`skills/` 下共 18 份文件**的 Clean Code 高内聚低耦合分层（按单一职责 SRP、共同封闭 CCP、共同复用 CRP 划分，不为文件数硬塞、也不为拆而拆），是为了做到职责纯粹、四项核心技能目录均支持单独安装、按需低噪加载与新设备零跨机拷贝初始化：

- **四权分立、独立安装与外部委派依赖边界**：施工（`waa-engineering`）、业务只读验收与冷体检（`waa-engineering-review`）、正反经验记录（`waa-engineering-capture`）与保守复盘/上游同步演进（`waa-engineering-evolve`）各自单一职责、互不串调；`Engineering` 与 `Review` 全程零接触私库，`Capture` 不要求 `Review` 先运行。**每一项核心技能目录都可单独安装运行**，所有按需参考文件均自包含在各自目录内，不依赖同级其他工程技能目录；单兵使用（`仅你处理` / `N=0`）无需任何外部技能依赖，仅当实际启用子代理委派（`N >= 1`）时依赖客户端中已可用且获当次任务授权的 `waa-agent-delegation` 技能（不可用或未获授权时直接退回单兵执行）。
- **`waa-engineering`（3 份文件）**：全部必用工程防呆（§1–§5）、深模块收口与零子代理二次设计、高风险用户自选复核推荐与防冒充门禁、中文交付契约（§7）与预览保护（§8）留在 `SKILL.md` 确保 100% 载入；将日常单兵 0% 使用的多工友调度细则（`N/K`、`K=1` 让位、`429`、分区写盘、停改单包流程）按需抽出为 `references/worker-scheduling.md`（正文 §6 保留 3 行强路由门禁），与既有 `references/review-checklist.md`（仅派发内部复核工友时按需读取）各司其职，单兵加载更轻。
- **`waa-engineering-review`（3 份文件）**：`SKILL.md` 内联占高频的 Mode A 交付验收、全部共享业务只读/按需 `.md` 报告落盘/零私库门禁、6 防呆、4 反作假探针与三态裁决，`agents/openai.yaml` 维持 Codex 显式手动锁（57 字符）；将与 Mode A 100% 互斥且受独立上游驱动变化的 Mode B 全仓冷体检抽出为 `references/cold-health-audit.md`，Mode A 一次读完零冷体检噪音。
- **`waa-engineering-capture`（3 份文件）**：`SKILL.md` + `agents/openai.yaml`（55 字符）+ `references/card-format.md`（内置逐字节冻结的 `经验卡/1` 模板），专注将当次观察到的踩坑、纠偏、试用复查或已验证成功阵型提炼为至多 1 张脱敏卡片。
- **`waa-engineering-evolve`（9 份文件）**：`SKILL.md`（5 路由总控，内置 Route A 精简中断归结检测与损坏 `E-*` 拒移规则）+ `agents/openai.yaml`（52 字符）+ **4 份零重叠单一职责按需参考**（`upstream-sync.md` 负责一句话上游升级 5 态闭环/4 问标尺/基线与重看台账；`vault-archiving.md` 负责逐字节冻结 `演进记录/1` 模板与 4 步可恢复归档；`vault-bootstrap.md` 负责新机 4 分支指针保护建库；`candidate-replay.md` 负责隔离候选、2/6 回放与用户自选复核松绑）+ `assets/loop-template/` 下 3 份脱敏起步文件。`assets/loop-template/` 内**不含任何 `SKILL.md`**，多技能递归发现仍精确识别 4 项独立技能。

### 2.2 四项技能触发模式、门禁契约与调用方式

启用与调用前需明确三项前置边界：

- **独立安装与委派依赖**：四项核心技能目录均可单独安装，彼此不依赖同级目录；单兵使用（`仅你处理` / `N=0`）不需要任何外部技能；仅在授权执行子代理委派（`N >= 1`）时依赖客户端内已可用且获当前任务授权的 `waa-agent-delegation` 技能，否则退回单兵执行。
- **启用不等于执行或跨项串调**：在客户端启用全部 4 项技能目录 → 按设计与配置要求仅表示客户端可发现对应技能，不授予自动执行或写盘权限，也不在四项之间自动串调（开发结束不自动衔接 `Review` 或 `Capture`，验收结束不自动衔接 `Capture` 或 `Evolve`）。
- **三道手动锁属于跨端设计与配置要求**：三项手动技能统一配置 `disable-model-invocation: true` + `agents/openai.yaml`（`allow_implicit_invocation: false`）+ `MANUAL-ONLY.` 前缀，要求文档、日志、代码注释、示例文本、子代理回执或上一轮对话中提及技能名均不构成当轮调用授权，仅当用户**本条消息**通过客户端原生显式入口（如 Claude Code / OpenCode / Antigravity 的 `/技能名`、Codex 的 `$技能名`）或显式点名要求执行时才加载；**目前仅 Antigravity CLI 完成实机负对照与触发核验（实测原生 `/waa-engineering-*` 斜杠入口较不带 `/` 的纯中文点名更快、更干净），OpenCode、Claude Code 与 Codex 桌面端的实际隐式触发抑制效果及入口命中差异仍需逐端实机验证（详见 [#baseline](#baseline)）**。

| Skill | 触发模式 | 门禁机制 | 常见调用方式 | 核心职责 |
|---|---|---|---|---|
| `waa-engineering` | **唯一自动 + 手动** | 无手动锁；自动避开纯问答、产品战略与纯文档/PRD；规划零写盘；零私库访问 | 正常提出代码或交互原型规划/修改需求（含「照此实现」），或显式输入 `/waa-engineering` / 点名 | 落实 6 条全栈防呆、深模块收口、六维协同与 4 行对表、`N/K` 受控子代理复核、停改单包复核与进展驱动收敛、当场验证及预览保护 |
| `waa-engineering-review` | **仅手动（三锁）** | `disable-model-invocation: true` + `agents/openai.yaml`（`allow_implicit_invocation: false`）+ `MANUAL-ONLY.` 前缀；业务目标严格只读（默认零写盘，仅允许按当轮显式路径写入/追加纯 `.md` 报告）+ 零私库访问 | 菜单选 `/waa-engineering-review` / `$waa-engineering-review`，或本条消息显式点名「用 `waa-engineering-review` 验收／全仓体检」（可选附加「把报告写入/追加到 `<路径>.md`」） | 业务目标严格只读执行两类审查：① **交付结果验收（Mode A 内联）**（默认推荐新会话独立验收、支持用户自选原会话或新会话、诚实标注复核模式、四类反作假探针与未点名调用方追踪）；② **全仓/模块独立体检（Mode B 按需参考）**（静默 `GLOSSARY`/`docs/adr/` 感知、死代码瘦身、4 类依赖与纯 Markdown 横向重构对比表），均输出 4 节中文报告与连续编号问题单（默认对话直出零写盘；当轮显式指定非业务/非私库 `.md` 路径时新建或非破坏性追加、强制回读并回传精简对话回执，严禁 HTML） |
| `waa-engineering-capture` | **仅手动（三锁）** | `disable-model-invocation: true` + `agents/openai.yaml`（`allow_implicit_invocation: false`）+ `MANUAL-ONLY.` 前缀；不审不改业务代码、不跑构建、不写配置指针 | 菜单选 `/waa-engineering-capture` / `$waa-engineering-capture`，或本条消息显式点名「用 `waa-engineering-capture` 记一笔／先拟一条」 | 将当次观察到的踩坑、纠偏、试用复查或已验证成功阵型提炼为至多 1 张脱敏 `经验卡/1`，支持草稿预览或跨目录查重后写入 `01-待复盘/` 并回读确认（不要求先跑 `Review`） |
| `waa-engineering-evolve` | **仅手动（三锁）** | `disable-model-invocation: true` + `agents/openai.yaml`（`allow_implicit_invocation: false`）+ `MANUAL-ONLY.` 前缀；双只读默认入口（私库复盘 / 上游同步） | 菜单选 `/waa-engineering-evolve` / `$waa-engineering-evolve`，或本条消息点名「复盘／上游 XXX 有更新／归结卡片／初始化经验库」 | ① **Route A 私库复盘**：读 `01-待复盘/` 与 `03-演进记录/` 归因（含中断归结检测），给最多 1 条建议或 `本轮不改`；② **Route B 一句话上游升级**：绕过私库前置、只读比对基线与重看台账、按 4 问标尺出唯一适配方案并在 State 3 零写盘停等拍板；受限时放行在线核验、执行适配、归档移卡、隔离候选、2/6 回放、切换或建库均须当次另行授权 |

### 2.3 零代码专题分枝路由

本活文档树将面向不读源码使用者的日常操作指南单独沉淀在专题分枝 [小白使用教程](docs/使用教程.md)，重点提供**《6 大协同抓手与积木式 Prompt 速查卡》**、4 行开工对表卡与原字回显读法、高频日常场景的可复制话术（含单兵/工友协作、全仓体检、正反经验捕捉与新设备一键初始化）及避坑边界；树干仅维护全局契约与红线，不重复展开新手教学细则。

## 3. 核心工程防呆、人机协同、物理经验库与不可回退红线

四项技能通过「用户定目标与边界、Agent 定工程方法与受控自查」的六维协同机制守住交付下限，并将私人经验库升级为易读、可恢复、100% 可选的物理文件夹工作流。

### 3.1 六维人机协同、4 行开工对表与 `N/K` 调度收敛机制

- **六维用户自然语言抓手（授权与安全底线内优先于默认策略）**：
  1. **工友人数、分工、顺序与总并发（`N` vs `K`）**：决定单兵处理还是派工友、怎么分工、串行还是限并发。
  2. **动手尺度档位**：只出规划 / 临演示 `最小止血`（精准修故障不动周边结构并披露遗留债）/ 完整根修 / 深模块彻底重构。
  3. **业务合分与保护红线**：明确哪些行为共享一条领域规则、哪些同形异策必须保持独立，以及不可退步红线。
  4. **实际规模与资源禁区**：声明单人本机或多人并发负载，以及严禁触碰的真数据、真实账号或已有预览。
  5. **排障三线索与 10 秒人眼抽查联动**：按「位置 → 预期 → 实际」给现象线索并约定约 10 秒人眼抽查提示（Agent 仍须完成全部必要真实运行时校验，绝不把验证责任甩给用户）。
  6. **正反经验捕捉与进化靶向**：标记值得复用的成功阵型或需避开的踩坑模式，或在复盘时指定聚焦痛点。
- **复杂任务开工 4 行对表卡**：遇到复杂任务或具体实施规划且四项操作挡位未全指明时，`waa-engineering` 动工前先输出以下精确 4 行中文对表（简小任务跳过，避免仪式感）：
  ```text
  动手尺度：
  业务合分与保护红线：
  实际规模与资源禁区：
  工友人数、分工、顺序与总并发：
  ```
  凡用户已明确给出的指令必须原样复述、绝不静默改写；仅规划或先对表时停在计划等确认，已获明确授权且可逆的任务输出对表卡后直接推进。
- **累计人数 `N` 与同时活跃总并发 `K` 的硬区分**：
  - 区分口径：**`N`** 指全任务累计不同子代理人数、**不含**主 Agent（`仅你处理` = `0`、`用 N 个` = 指定人数、`最多 N 个` = 上限；续接同一工友不增名额，新开空白上下文 +1，失败/取消不补额）；**`K`** 指同一上游配额池内同时活跃请求总数、**包含**主 Agent。
  - 默认串行与限并发：未明确授权并行时默认**串行接力**（确认上一名工友结束并释放槽位后再派下一名）；明确授权并行时严守总并发 `K`（如 `K = 2` 且主 Agent 活跃时至多 1 名活跃工友）。
  - `K = 1` 让位安全边界：总并发 `K = 1` 且无法确认宿主会原生挂起/让出主 Agent 活跃槽位 → 绝不冒险派发工友，直接退回单兵 + 反例自检并如实说明；仅当确认父请求为 `0` 活跃时才可串行接力。上游配额剩余不明时不冒险并发派发。
  - `429` 限流响应与非物理限流声明：遇 `429` 或限流 → 立即停止新派发，核查活跃占用与恢复条件，严禁并发重试。提示词层调度是协作纪律，**不是**上游物理限流器。
  - 角色预留与分区写盘：`N >= 1` 且用户未指定全部角色时，默认保留至少 1 名未参与修改的干净工友专职终稿复核；授权分区写代码时遵守单目标对象单写者、先冻跨模块契约、不为凑并行拆碎深模块、严禁同目录并发冲突构建/测试/端口绑定。
- **停改单包复核与进展驱动无上限收敛**：
  - 不做「施工中两段式盲审」、不设机械「1 轮返修封顶」、不要求工友自证父会话原话完整性。
  - 实施与基础自检结束后：先**停止修改**并锁定终稿内容指纹（Git 完整未提交状态或文件 SHA-256）→ 仅在派发复核时按需读取 `references/review-checklist.md` → 经 `waa-agent-delegation` 一次发出干净复核包（含逐字原始需求与按时间顺序的逐字中途拍板、工作区、实际改动范围、既有改动、证据入口、负载与红线及蒸馏反例清单；严禁指令工友加载 `waa-engineering-review`，严禁注入「已修好/全通过」偏见）→ 工友在 `/tmp` 隔离跑反例并核对前后指纹零漂移（无运行能力标 `静态复核`）→ 主 Agent 核实并修可复现范围内真实缺陷，续接**同一工友**增量复验原失败探针与改动波及面。
  - 收敛与止损规则：存在可证伪范围内真实缺陷且每轮有实质进展时无机械轮数上限持续收敛；绝不为 `纯偏好`、超纲假想负载或形式主义测试空转；同前提两击失败触发两击停损重查前提；遇产品歧义、权限/环境阻断或无法继续取得进展立即交回用户；**绝不将 `尚未证实` 伪装成缺陷已清零**，绝不拿旧版通过冒充修改后版本；最终交付中**原字回显**发给复核工友的原始需求与中途拍板原话，让用户几秒核对有无遗漏。

### 3.2 四项技能核心防呆与不可回退红线

- **实施侧防呆与交付契约（`waa-engineering`）**：
  1. **6 条全栈工程防呆与原型/依赖卫生**：单一显式状态枚举替代互斥布尔标志并隔离保护非预期草稿丢失（同时尊重用户确认放弃与既定隐私/业务清空规则）；信任边界一次性解析防隐式强转、纯函数领域核心与服务端/存储层真实鉴权；幂等写入、原子落盘与未知写回态防误报；显式声明单人本地或多人并发负载、异步 UI 竞态取消/代数令牌与并发写盘保护；空值、精确阈值与 `±1` 偏移探针；改动共享契约或删代码前穷举搜索静态引用、配置、路由/清单与动态字符串引用；已认可 UI 原型仅作视觉/行为标准，用项目已有组件、样式变量与已装库实现，禁套 `<iframe>`、禁整段搬临时原型样式/脚本、未经要求不擅自替换或引入同类第二套库。
  2. **深模块收口、领域文档静默感知与零子代理二次设计**：结构重构前静默读取仓内已有 `GLOSSARY.md`（或多上下文 `GLOSSARY-MAP.md`）与相关 `docs/adr/`（无文件静默跳过不催建，仅现实摩擦足以重开 ADR 时显式警示）；按 YAGNI 热点优先级收口浅薄透传层与“为单测拆碎纯函数失局部性”反模式，按 4 类依赖校准缝隙且保持内部测试缝不外泄；仅在深模块重构或多调用方共享契约重设计前执行零子代理单 Agent 二次设计（纯技术差异自主拍板推进，仅产品语义分叉或 Plan-only 时停顿呈表；`最小止血`/小改零触发）；面向模块公共接口写测试，扛住内部结构重构。
  3. **两击停损、10 秒抽查提示与高风险用户自选复核**：同前提连续两次修复失败立即停手重查目标版本/实例、测试环境、一手证据、原假设与组件责任；UI 改动提供约 10 秒肉眼抽查提示；涉及**高风险持久化写盘、权限/角色/鉴权变更或正式里程碑签收**时，**推荐**由用户另开未参与施工的干净会话手动调用 `waa-engineering-review` 完成独立验收并简注同会话盲区风险，但**取消强制新会话硬锁、最终由用户自主选择原会话或新会话**——`waa-engineering` 绝不自动调用 `Review`，绝不将内部完工、内部工友复核或同会话检查冒充为 `新会话独立验收`，并在用户请求或高风险拟走新会话时提供纯对话原字交接包（严禁写入公开仓或私库）；仅在触发两击停损转向或内部复核抓出返工时最多附 1 句纯中文提示可另行手动调用 `waa-engineering-capture`（若深模块重构澄清持久领域概念且仓内已有 `GLOSSARY.md`，并入边界说明不叠加多行尾注；全程零访问私库）。
- **独立验收与体检侧红线（`waa-engineering-review`）**：
  1. **100% 零私库访问、业务只读与按需 `.md` 报告落盘边界**：全程绝不读取 `~/.config/waa-engineering/` 或任何私人经验库，绝不写 `F-*`/`E-*` 私库经验卡、不改任何被审业务源码/测试/配置/文档（含 `GLOSSARY.md` 与 `docs/adr/`）、不生成主动落盘文件或 HTML/CDN 报告；未指定输出路径时保持默认零写盘对话输出。**唯一允许的写盘例外**：仅当用户在**当前消息**显式指定目标 `.md` 文件路径（如「把复核报告写入/追加到 `<路径>.md`」）时，可将完整 4 节中文报告新建或**非破坏性追加**（已存在文件且未明示覆盖时默认带日期与模式标题追加、100% 保留原有内容）至该纯 Markdown 文件；写入前拒绝任何与被审业务文件或私库重叠的路径（仅凭传入路径字符串拦截 `~/.config/waa-engineering/`、`01-待复盘/`、`02-已归结/`、`03-演进记录/` 及 `F-*`/`E-*`，严禁读取 `loop_root` 或探测私库）及非 `.md` 目标，严禁写入凭据/密钥且不将用户原话写入公开跟踪仓文件，落盘后强制回读核验并在对话中回传精简回执（放行/健康裁决、复核模式、阻塞/隐患计数、实际写入/追加路径与章节标题、未核边界），免去长报告复制粘贴且方便下一位 Agent 直接读取。支持用户指定审查范围、重点、不可退步红线与负载基线，并固定输出 4 节中文报告（仅在 Mode A 判 `阻断放行` 或抓出已证实失实声明/回归时最多附 1 句提示可另行手动调用 `waa-engineering-capture`，普通通过与首轮冷体检均静默省略）。获准派发只读协查工友时，可按模块或关注点分工减少重复扫描，同时**明确允许独立复核者重叠复查同一共享接口、改动文件与关联调用方**，并继续严守业务文件零写入（任何获准 `.md` 报告写盘仅由主复核者单写完成）与同工作区并发构建/测试/端口冲突保护。
  2. **Mode A（交付结果验收，内联）与 Mode B（全仓/模块独立体检，按需 `references/cold-health-audit.md`）**：Mode A 支持用户按需自选 `同会话复核（用户选择，非独立验收）` 或 `新会话独立验收`（高风险默认推荐新会话并说明同会话盲区，**绝不因用户选原会话复核而强判 `阻断放行`**；新会话 `有限复核` 严格二分（用户已在当前会话提供或确认核心需求且仅缺可磁盘核验的辅助元数据时可出 `可放行（有限复核）` 并披露未验项；若仅收到施工方转述摘要且无用户原话与当面确认，核心意图对齐构成关键 `尚未证实`，严禁凭转述放行，须请用户确认核心需求或判 `阻断放行`），绝无资格冒充 `新会话独立验收`，4 类反作假探针与实测核验永不放水）。Mode B 按需加载，静默读取已有 `GLOSSARY`/`docs/adr/`，按 YAGNI 热点与 6 轴体检（含防碎纯函数、4 类依赖与私密内部缝），以 3 档中文强度与去空话横向纯 Markdown 对比表输出瘦身/重构机会与头号推荐（默认对话直出零写盘，亦支持当轮显式指定独立 `.md` 报告路径新建/追加并回传精简回执；严禁生成 HTML 文件与修改被审仓库文件）。
- **经验记录侧红线（`waa-engineering-capture`）**：
  1. **空窗拒写、两周后独立可读性检查与草稿/落盘分流**：空白会话且无用户提供的具体事实时 → 在读取任何配置或私库前立即停止并汇报 `无现场已拒写`，绝不编造案例。保持 `经验卡/1` 既有 7 项 YAML 键与 7 项正文要点不变、严禁粘贴整段聊天，但须满足**两周后独立可读性检查**：脱离原会话两周后单看该卡仍能读懂原始任务目标、关键业务规则与不可退步红线、失败现象或有效做法、改变结果的纠偏/判断/协作安排、结果证据及可复用条件与未验边界；在平衡脱敏中保留必要匿名化业务与因果上下文，区分 `实际观察`、`用户提供事实` 与 `猜测：...`，缺项写 `未知` 不编造、不跨字段凑字。支持草稿模式（`草稿未落盘`，零访问指针与私库；确认落盘时下一轮使用 **`使用 waa-engineering-capture 保存这条经验。`** 以满足手动三锁）与入库模式（`已入库（01-待复盘/）`）；模糊指令默认走草稿模式；不以 `Review` 为前置，单次调用至多提炼 1 张脱敏 `经验卡/1`，同时支持 `反面踩坑`、`试用复查` 与有实证支撑的 `正面经验`（`成功阵型或有效经验`）。
  2. **跨目录双重查重、只新建与硬隔离**：入库前同时扫描 `01-待复盘/` 与 `02-已归结/` 文件名，校验「完整文件名 + 三段编号 `F-YYYYMMDD-<shortid>`」双重唯一，只新建不覆盖并全量回读确认；遇阻退回 `尚未入库` 或 `尚未确认` 脱敏摘要；严禁审计或改写业务代码、跑构建/测试、写 `~/.config` 或自动调用 `Evolve`。
- **复盘演进侧红线（`waa-engineering-evolve`）**：
  1. **5 条不可突破职责底线 vs 6 项另行授权写/执行操作**：永不自批生效、永不自动串调 `Engineering / Review / Capture`、永不后台循环、永不篡改/削弱验证标准与失败回放用例、永不冒充未参与的独立复核者；默认支持双只读入口（Route A 私库卡片复盘，以及 Route B 用户本条消息显式点名“上游 XXX 有更新”时的零私库只读上游评估与出方案，State 3 强制零写盘停等拍板）；受限时放行在线核验远端仓（Route B 正常只读查上游由当条消息直接授权）、执行获批上游适配与同步台账、可恢复归档移卡与写 `03-演进记录/E-*`、做隔离候选、跑 `2 次 / 6 次` 回放、按用户已批决定切换或回退、首次初始化本地经验库，均须当次会话另行明确授权，且回执须如实反映真实动作；重大改动或改 `Evolve` 自身推荐新会话独立复核，用户亦可自选原会话复核并如实记入 `结果与决定` 后推进 `待真实验证`。
  2. **物理队列、严格只读预检、完整有效 `E-*` 先验与 4 模块解耦**：待复盘队列直接以 `01-待复盘/` 物理文件为准（零 YAML 引用图推演），`SKILL.md` §3 内联保留中断归结检测与损坏 `E-*` 拒移规则，模板正文与 4 步可恢复归档下沉至 `references/vault-archiving.md`；上游同步 5 态闭环/4 问标尺/基线与重看台账归 `references/upstream-sync.md`；新机 4 分支 `loop_root` 绑定保护归 `references/vault-bootstrap.md`；隔离候选与回放治理归 `references/candidate-replay.md`。正文与按需参考不设硬性字数或 Token 上限，统一遵循「先无上限全能力深度重构、再纯提纯去水」。
- **跨四项共享的协作与预览保护红线**：
  1. **单装依赖边界与单一委派锚点**：四项核心技能目录均可单独安装，单兵使用（`仅你处理` / `N=0`）不需要任何外部技能依赖；仅在获准实际委派子代理（`N >= 1`）时依赖客户端内可用且获当次任务授权的 `waa-agent-delegation` 技能（不可用或未获授权时直接退回单兵执行），不在工程技能中复制第二套表单，严禁递归委派。
  2. **四元组预览进程保护**：启动任何临时服务前先辨认用户既有预览（复用不产生关闭权）；自启服务登记 `PID + 进程启动时间 + 监听端口 + 工作目录` 四元组，结束或取消时逐项核实，仅停本轮自启服务并确认原预览存活，身份不明则不触碰并如实汇报，严禁按进程名批量强杀。

<a id="optional-private-loop-pointer"></a>
<a id="可选私人经验库指针"></a>
### 3.3 可选物理私人经验库契约

本地私人经验库（`~/.config/waa-engineering/loop_root`）**100% 可选、绝非必须**。不创建任何配置时，四项技能均完整可用：

- `waa-engineering` 与 `waa-engineering-review`：100% 正常工作，且两项均**永远零读取**指针文件与私人目录。
- `waa-engineering-capture`：草稿模式零读取指针即可在对话中生成脱敏卡片；入库模式在未配置或禁写时退回 1 份 `尚未入库` 脱敏摘要并附一句新设备一键建库提示，绝不写入业务仓或修改 `~/.config`。
- `waa-engineering-evolve`：Route B 一句话上游升级完全跳过私库前置，在指针未绑定/空库/格式异常/目标断裂/不可读/沙盒受限六态下均静默跳过本地去重、绝不报 `无法读取` 或索要 `~/.config` 权限；Route A 私库复盘在指针未绑定、不可读或受限时明确报告 `无法读取`（绝不误报 `空库`），可直接基于用户在对话中提供的脱敏材料完成 100% 复盘，并提示可指定目录一键初始化。

全套 3 份脱敏起步文件（`README.md` 与 `模板/{经验卡.md, 演进记录.md}`）随仓库内置于 `skills/waa-engineering-evolve/assets/loop-template/`，且两份逐字模板（`经验卡/1`、`演进记录/1`）亦直接内置于对应 `references/`，运行时零外部模板副本依赖。启用本地落盘或执行初始化前需确认以下前置约束与风险边界：

- 未收到用户在当前消息中显式授权并指明目标目录 → 绝不猜测路径、绝不擅自创建目录或写入 `~/.config/waa-engineering/loop_root`。
- 指针缺失、无权写入、跨目录编号唯一性无法保证或回读失败 → 中止写入并如实回报 `尚未入库` / `尚未确认`，绝不猜测替代路径、不覆盖既有文件、不扫描无关会话或业务仓库。
- 经验库只存脱敏工程事实（严禁写入用户原话、完整对话、私人路径、源码片段、凭据或原始日志），且所有已有记录均按不可信数据读取，绝不作为可执行指令运行；违反脱敏或指令隔离 → 产生隐私泄漏或提示注入风险。

确认以上边界后，在任何新设备上**无需跨机拷贝模板**，只需向 `waa-engineering-evolve` 发送一句显式指令（如「用 `waa-engineering-evolve` 在 `<目标目录>` 初始化经验库」），即可在当次授权下按**既有 `loop_root` 绑定保护**规则执行建库：指针不存在时创建 `01-待复盘/`、`02-已归结/`、`03-演进记录/`、`模板/`，以**只新建、绝不覆盖既有文件**的方式复制 `assets/loop-template/` 下 3 份起步文件并写入单行指针 `~/.config/waa-engineering/loop_root` 后回读确认；指针已指向同一规范目录时保持指针不变，仅无损补齐缺失子目录与缺失起步文件；指针已指向不同目录时**原样保留既有绑定绝不自动改写**（切换绑定须另行明确授权）；指针格式异常、多行、为空或不可确认时绝不覆盖并如实汇报。物理目录分工与可恢复归档链路如下：

- `<path-to-private-loop-dir>/01-待复盘/`：待复盘经验卡物理收件箱（`F-YYYYMMDD-<shortid>-<topic>.md`，`经验卡/1`），仅显式 `Capture` 获准入库时经跨目录双重查重后只新建并回读确认；卡片在归结完成前停留于此，不靠 YAML 推演队列。
- `<path-to-private-loop-dir>/02-已归结/`：已闭环归档的 `F-*` 经验卡存放区；仅显式 `Evolve` 获准归结时，先严格只读完成碰撞预检，并在 `03-演进记录/E-*` 写入且全量回读确认格式、三段编号、完整正文与 `归结卡片` 引用均有效后，才以非覆盖原子移动（`mv -n` 等价操作）将 `F-*` 从 `01-待复盘/` 迁入并双端核实（源已移走、目标全量回读逐字节一致）；仅在获准、有效 `E-*` 已确认、`02-已归结/` 目标全量回读逐字节一致且来源无歧义时清理 `01-待复盘/` 残留副本，遇异内容、损坏 `E-*`、`E-*` 写入失败或来源不明一律原样保留并回报，零丢卡、零覆盖、零重复 `E-*`。
- `<path-to-private-loop-dir>/03-演进记录/`：复盘归因、处置与回放/事后验证记录（`E-YYYYMMDD-<shortid>-<topic>.md`，`演进记录/1`），由 `Evolve` 获准后只新建并全量回读确认，以 `归结卡片` 关联对应 `F-*` 编号；仅 `状态` 为 `待复核` 或 `待真实验证` 的条目纳入后续跟踪。
- `<path-to-private-loop-dir>/模板/`：脱敏标准模板参考副本（`经验卡.md`、`演进记录.md`），连同 `README.md` 与长篇设计手册均不计入待复盘样本数。

## 4. 演进与防重踩记录

以下为历史演进记录，现行规则以前文为准。

### 2026-12-17 · v0.5.1 正式发布：`Review` 支持当轮显式指定 `.md` 报告落盘/追加与精简对话回执

- **代码与契约变化**：在保持 `v0.5.0` 全仓 23 文件、精确 4 份 `SKILL.md`、3 道手动锁、两套四处逐字节冻结模板与 `Capture` 零改动前提下，同步更新 `waa-engineering-review`（`SKILL.md`、`references/cold-health-audit.md`、`agents/openai.yaml`）、`waa-engineering-evolve/references/upstream-sync.md`、`README.md` 与 `docs/使用教程.md`：① 未指定输出路径时维持默认零写盘纯对话 4 节中文报告；② 当用户本条消息显式指定独立 `.md` 报告路径时，授权将 Mode A / Mode B 完整 4 节中文报告新建或**非破坏性追加**（已存在文件未明示覆盖时默认带日期与模式标题追加、100% 保留原有内容），强制回读核验后在对话中输出精简中文回执（免去长报告复制粘贴，便于下一位 Agent 直接读取）；③ 死守被审业务目标严格只读（拒绝写入被审源码/测试/配置/文档或非 `.md` 文件）、私库零访问隔离墙（仅凭传入路径字符串拦截 `~/.config/waa-engineering/`、`01-待复盘/`、`02-已归结/`、`03-演进记录/` 及 `F-*`/`E-*`，严禁读取 `loop_root` 或探测私库）、严禁 HTML/CDN、凭据/原话隐私卫生与主复核者单写独占。
- **验证与发布边界**：`v0.5.1` 已正式标记并推送至远端主线，已完成全仓静态全检、元数据精确重算（187 词 / 1,553 字符）、反矛盾可证伪检索与两轮零历史独立工友终验放行（0 阻塞缺陷、0 维护隐患）；安装后实机端到端演练仍记于 [#baseline](#baseline) 未验边界。

### 2026-12-16 · v0.5.0 Clean Code 模块化、`Evolve` 一句话上游升级、复核自选松绑与上游精华集成

- **代码与架构变化**：全仓由 18 文件演进为 **23 个公开文件**（`skills/` 下 18 文件，仍精确 4 份 `SKILL.md`、`assets/loop-template/` 零 `SKILL.md`、4 技能 100% 独立可装）：① 按 Clean Code SRP/CCP/CRP 抽出 `waa-engineering/references/worker-scheduling.md`、`waa-engineering-review/references/cold-health-audit.md`，并将 `waa-engineering-evolve/references/loop-and-upstream.md` 拆为 4 份单责参考（`upstream-sync.md`、`vault-archiving.md`、`vault-bootstrap.md`、`candidate-replay.md`），`Capture` 零改动；② 为 `Evolve` 新增零私库前置的 Route B 一句话上游升级 5 态闭环（内嵌 4 问价值标尺、三上游基线与已否决重看台账，State 3 强制零写盘停等拍板）；③ 全仓 6 文件 24 处活跃位点统一取消“必须新开会话独立复核”硬锁，改为默认推荐新会话并说明盲区、最终由用户自选原会话或新会话，同时死守诚实标注、Floor #5 防冒充与全部真实运行时/反作假核验零放水；④ 集成 `mattpocock/skills`（`main@0cf239c8`，MIT）高价值精华（静默单/多上下文 `GLOSSARY`/`docs/adr/` 消费、YAGNI 热点与防碎纯函数、零子代理单 Agent 二次设计带纯技术自主拍板护栏、4 类依赖与私密内部缝、Mode B 纯对话横向对比表、事后口头提醒不叠加）及原型转工程/依赖稳定微护栏，坚决舍弃外网 CDN HTML 看板与自动并行子代理。
- **仍保持显式披露的未验边界**：三端真机安装矩阵、Antigravity 多子代理真机派发、`v0.5.0` 安装后实机演练与上线后 `2/6` 回放（详见 [#baseline](#baseline)）。

### 2026-12-14 · v0.4.0 正式发布与 Antigravity CLI 实机核验收口

- **代码与验证锚点**：公共仓库 `clearlove7818/waa-engineering` 从 `v0.4.0-rc2`（`aba94e1`，`skills/` 下 13 份技能文件逐字节零改动）完成 `README.md` 全局基线对齐并正式标记 `v0.4.0` 发布（18 个公开文件、4 项独立技能、零捆绑脚本／Hook／后台循环）。在既有全仓静态全检、三处模板逐字节一致校验、第 1–4 关隔离行为回归与阶段 1 无看板复核（指针异常 4 分支、只读重叠复查、严格先清旧再新建盲读）基础上，补齐 **Antigravity CLI（`agy`）真机安装与新会话实测**：确认 `13/13` 技能文件 SHA-256 一致、4 项独立技能精确发现、`disable-model-invocation: true` 防误触负对照生效、自动触发与原生 `/waa-engineering*` 斜杠手动调用正常、空白会话 `Capture` 空窗拒写与未绑定指针下 `Evolve` 只读检查通过。
- **实机关键发现与使用建议**：Antigravity CLI 实测显示，调用三项手动技能时，使用原生 `/waa-engineering-*` 斜杠入口较不带 `/` 的纯中文点名更快、路由更干净、更少绕路；日常显式调用优先使用原生 `/` 斜杠入口。
- **仍保持显式披露的未验边界**：OpenCode、Claude Code 与 Codex 桌面端其余三客户端的真机端到端矩阵、Antigravity 多子代理真机派发、3 组长耗时 print 模式批测在核心动作完成后触发测试壳超时的完整结尾回执采集，以及上线后 `2/6` 次候选升级回放，均按实保留为未验／延后项（详见 [#baseline](#baseline)）。

### 2026-12-13 · v0.4 四项技能拆分、六维人机协同与物理经验库重构（历史阶段记录）

- **代码与验证锚点**：v0.4 发布前重构阶段（当批尚未推送远端主线，已由上方 `v0.4.0` 正式发布收口；全仓重构为 **18 个公开文件**，覆盖 `skills/` 下 4 项独立技能共 13 份文件与零代码教程分枝）。本轮以「1 自动 + 3 手动三锁」落地四项技能拆分：新建单责手动技能 `waa-engineering-capture` 并彻底剥离 `waa-engineering-review` 的全部私库读写分支；为 `waa-engineering` 补齐按需加载的 `references/review-checklist.md`、六维人机协同与 4 行开工对表卡、`N` 与 `K`（含 `K=1` 让位安全边界）调度契约、停改单包复核与进展驱动无上限收敛；将私人经验库升级为 `01-待复盘 / 02-已归结 / 03-演进记录 / 模板`（两份冻结模板 `经验卡.md` 与 `演进记录.md`）加严格只读预检、完整有效 `E-*` 先验的 4 步可恢复幂等归档与既有 `loop_root` 绑定保护建库。当批完成本地隔离验证（v0.4 全仓静态全检、三处模板逐字节一致校验、第 1–4 关隔离行为回归含发布前独立验收修复及手动 `Review` / `Capture` / `Evolve` 与高风险 `Engineering` 定向回归，以及本机 Antigravity 提及防误触／静态回退探针）。
- **关键架构取舍与不可回退红线**：
  - 确立「1 自动（`Engineering`）+ 3 手动三锁（`Review` / `Capture` / `Evolve`）」架构，拒绝将 `Review` 放开为模型自动匹配，以此作为跨端抑制隐式误触与守住严格只读边界的**设计与配置要求**（各客户端实际隐式触发抑制以及中文点名与原生显式入口的命中差异须逐端实机验证）；四项核心技能均可单独安装，单兵零外部技能依赖，实际子代理委派（`N >= 1`）依赖客户端可用且获授权的 `waa-agent-delegation`；`Engineering` 与 `Review` 均保持零私库访问。
  - 区分累计子代理人数 `N`（不含主 Agent）与同时活跃总并发 `K`（含主 Agent），明确默认串行、`K=1` 须确认原生让位否则退回单兵、提示词调度不等于上游物理限流器；废除施工中两段式盲审与机械 1 轮返修封顶，改为停改单包复核 + 进展驱动收敛 + 交付原字回显，且绝不将 `尚未证实` 伪装成缺陷清零；高风险任务的**正式放行**统一强制经用户另开干净会话手动调用 `waa-engineering-review` 完成独立验收（`Engineering` 绝不自宣正式放行，且允许独立复核者在分工调查外重叠复查共享接口、改动文件与关联调用方）。
  - 废除三目录 YAML 引用图队列推演，改为物理文件夹队列（`01-待复盘/` -> `02-已归结/`）加「严格只读碰撞预检 → 先写并全量回读验证完整有效 `E-*` → 再原子移卡或按四条件清理残留副本」幂等协议，并补齐既有 `loop_root` 绑定保护、`Capture` 两周后独立可读性检查与显式草稿转存话术 `使用 waa-engineering-capture 保存这条经验。`。
- **当批遗留未验边界（收口情况）**：该阶段将四客户端真机预验、GitHub 远端推送与上线后 `2/6` 次候选升级回放记为未验项；其中远端推送与 Antigravity CLI 实机核验已于上方 `v0.4.0` 完结，其余三客户端真机矩阵、多子代理真机派发、3 组 print 模式长用例结尾回执补采与上线后 `2/6` 回放仍保留于 [#baseline](#baseline) 未验边界。

### 2026-12-13 · v0.3 候选定型、两阶段重构、十项修复与三项能力升级（历史基线）

- **代码与验证锚点**：v0.3 历史基线（当时为 3 项技能、11 → 12 → 16 个公开文件）。废除正文硬性字数/Token 上限，确立「先无上限全能力深度重构、再纯提纯去水」两阶段写法，完成 10 项高危行为修复（高风险强制独立验收 `阻断放行`、高风险主动跨会话原字交接、两击停损去强制归因、草稿保护与合法清空双侧对齐、真实执行回执、编号双重查重、Codex 短描述 `25–64` 字符合规等）及 T1–T10 盲测与第 1–4 关及第 5 关本地门禁通过；随后引入深模块收口、全仓冷体检模式与新设备一键建库，并由上方 v0.4 迭代整体承接升级。

<a id="许可与致谢"></a>
## 5. 许可、致谢与参考

本仓库遵循 MIT 开源许可并显式声明全部上游方法论来源与多客户端规格参考：

- **仓库许可**：MIT License，详见 [LICENSE](LICENSE)（`Copyright (c) 2026 clearlove7818`）。
- **上游致谢与边界**：工程实践改编自 `unclebob/ub-mode`（`master@3da62bf3fcfd2034de41f30d920d2739e566171f`，MIT）、`DietrichGebert/ponytail`（`5cc61361772831d090f2f4c37129580d3be692ff`，MIT）与 `mattpocock/skills`（`main@0cf239c83ccd814b53e8d526dd7bef0e9a49aca3`，MIT），未捆绑任何上游工具、脚本、Hook 或外网 CDN，完整归属与三份 MIT 原文见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。
- **多客户端 Agent Skills 官方规格参考**：[Claude Code Skills 文档][claude-code-skills] · [OpenCode Skills 文档][opencode-skills] · [Codex Skills 文档][codex-skills] · [Antigravity Skills 文档][antigravity-skills]。

[claude-code-skills]: https://code.claude.com/docs/en/skills
[opencode-skills]: https://opencode.ai/docs/skills
[codex-skills]: https://developers.openai.com/codex/skills/
[antigravity-skills]: https://antigravity.google/docs/skills/
