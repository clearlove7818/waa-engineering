# waa-engineering
<!-- doc-vibe-map
角色与主权：树干；本文唯一维护全局基线与当前状态、仓库目录布局、四项技能分工与门禁契约、核心工程防护、可选物理私人经验库契约及演进里程碑；零代码日常话术与分步场景归属分枝 docs/使用教程.md，上游归属与许可原文归属 THIRD_PARTY_NOTICES.md。
结构与冷热：双区止步线；上半区为面向产品与项目负责人的全景产品视图，下半区为研发与跨会话 AI 查阅的机器契约、唯一基线槽 #baseline 与文末倒序演进节（未拆独立演进台账）。
维护自检：写前重读磁盘最新稿；上半区零代码字面量、路径、配置键、提交号、版本号与跳转链；改标题直刷同树链接、全树仅 #baseline 留 <a id>；外链沉底、零私有路径、零第三方技能管理器名与未公开项目名、纯结果自包含且现役红线零静默丢失。
-->

规则守下限，方法交给模型。本仓库对外分发的四项多客户端标准 Agent 技能各自独立，并内置同一套零第三方依赖的本地确定性校验守卫（零客户端钩子、零第三方依赖、零外网资源、零后台循环），提供工程实施、交付验收与健康体检、经验记录、复盘演进与上游同步四项能力，让不读源码的产品或项目负责人直接用自然语言掌控交付质量与经验沉淀；纯问答、产品战略讨论与纯文档写作默认不触发工程改造。

English overview: waa-engineering distributes four standalone Agent Skills for multi-client coding assistants — engineering planning and implementation, read-only delivery acceptance and health auditing, sanitized experience capture, and conservative retrospective plus component-scoped one-sentence upstream sync — each paired with a built-in zero-dependency local deterministic validation guard and zero client hooks, third-party dependencies, external CDNs, or background loops.

## 四项独立能力与职责边界

四项能力按「一自动、三手动、互不自动串调、各自可独立安装」分工：日常代码与交互原型改动自动进入工程实施，其余三项首次启动均须用户显式唤起，施工结束绝不擅自跑验收或写私库；未压缩的同一会话内，已显式唤起的手动岗位支持用直白中文直接续接下一轮。

| 能力岗位 | 启动方式 | 用户拿到什么 | 核心边界 |
| --- | --- | --- | --- |
| 工程实施 | 自动识别代码与原型规划或改动，也可手动唤起 | 自动感知负载预填的四行对表、代码或原型改动、末次改动后真实验证与反例自查证据、约十秒抽查点、零聊天刷屏的静默本地交接票据与一行即用下一步提示 | 默认静默守护真实数据、既有未提交改动与已开预览；改码即作废旧测试结果须重跑；规划零改文件；达标后默认停改；全程零接触私人经验库 |
| 交付验收与健康体检 | 仅手动首次启动；同会话同考题可自然语言续审 | 交付验收或老项目全仓体检四节中文报告、零粘贴读取本地交接票据（无票据亦可凭一手简述直审）、三态核验表、连续编号问题单、代码级反锚定剥离与预填下一步提示 | 被审业务与私人经验库全程只读；项目外隔离临时沙箱实测并彻底回收；核查末次改动后验证时序；不因等效写法不同误判干净代码；绝不自动循环或串调 |
| 经验记录 | 仅手动显式首次唤起；未压缩同会话拟稿后可直接中文确认入库 | 每次至多提炼一张脱敏经验卡（草稿预览或正式入库）及预填下一步提示，覆盖踩坑、试用复查与已验证正面阵型 | 空白会话无用户提供事实时直接拒写防编造；不审不改代码、不跑构建、不要求先验收；内置确定性本地私库校验守卫，受限时优雅降级内联核验 |
| 复盘演进与上游同步 | 仅手动显式首次唤起；未压缩同会话停等拍板后可直接中文确认执行 | 对待复盘卡片归因并给出至多一条可验证建议或本轮不改；或一句话按组件核对上游更新、给唯一方案与预填回复并停等拍板 | 默认只读零写盘；执行上游适配、安全归档、隔离候选、回放验证、版本切换或新设备建库均须另行授权；内置确定性本地私库校验守卫并支持优雅降级 |

## 零咒语自然语言协同与连续复核体验

不读源码的负责人无需背诵长串指令，用直白中文说清需求即可守住「不放水、不冒充、不乱动既有资产、不为过度设计空转」四条体验底线。

- **静默安全默认与自动负载感知**：日常开发直接提需求，系统默认静默开启真实数据与未提交改动保护、既有预览存活保护、非微调改动破坏性反例自查与有界面时的约十秒抽查点，并按项目架构自动判断单机本地或多人并发预填四行对表卡；仅在涉及真实产品语义分岔时用白话双选方案请负责人拍板，需要控并发派工友或划定最小止血与合分红线时再按需叠加一两句条件即可。
- **改码作废旧测试、背景保真零刷屏与双层收敛**：代码、配置或运行脚本只要发生新改动，先前测试结果立即作废，必须于最后一次改动后重跑验证并明示「末次改动后实跑验证通过」；实施方死守非法状态、草稿保护、入口校验与真实鉴权、幂等与崩溃原子落盘、并发与边界等结果底线，同因复发两次及以上优先用工程防护，有真实阻塞缺陷零妥协修到过、达标即停改。内部派工友复核时在后台原字传递需求与拍板，聊天界面绝不把历史对话刷屏回吐（仅会话压缩致缺口时单行提示）；高风险交付自动写入静默本地临时交接票据，聊天文末仅附一行可复制的跨窗验收命令，无待办的干净收口则静默止步。
- **零粘贴跨窗验收、物理反锚定与共享报告往返**：新开干净窗口只需复制一行命令即可自动读取本地临时交接票据完成跨会话独立验收（票据过期或缺失时，直接给出一手需求短句也能有限复核直审，不因缺票据卡死）；审阅共享报告时先由确定性守卫在代码层物理剥离施工方自述段落，让验收方先看一手需求与旧验收报告再查代码，彻底杜绝先入为主。同会话同考题可用直白中文连续复核，每轮新鲜核查代码与实测时序；给实施方读报告绝不等于授权写入，仅获显式授权才在文末非破坏性追加并立即停笔；高风险推荐新会话独立验收，最终由用户自选窗口。

## 可选本地经验库与零代码上手边界

整套能力对环境零侵入，不强制建库，也不绑定特定客户端工作流。

- **本地经验库完全可选与同会话直白续接**：不建库时，工程实施、交付验收与体检、草稿记卡、脱敏材料复盘与一句话上游同步均完整可用；未获当次明确授权与目录前，绝不猜路径、不建目录、不改配置。记卡拟出草稿后或复盘给出主推方案后，在未压缩的同一会话里直接回复「存起来」「按主推方案执行」「归档吧」即可推进，无需重敲复杂前缀；压缩或换题后自动恢复显式唤起保护。
- **脱敏沉淀、确定性私库守卫与可恢复归档**：新设备可一键按内置起步模板建库且原样保护既有不同目录绑定；卡片须两周后仍独立可读并严格脱敏；本地确定性守卫在物理层锁定只有记卡与进化岗位可触达私库，归档先写妥并回读演进记录再安全移卡，零丢卡不覆盖，环境受限时自动回退内联规则。
- **零代码教程分工**：日常零咒语短句、开工并发补丁、一行跨窗验收与多轮复核复制模板统一维护于本仓使用教程分枝，可在文末关联模块进入。

---
> 以下为研发、运维与跨会话 AI 查阅的技术契约与维护红线；产品阅读可到此结束。

<a id="baseline"></a>
## 全局基线与当前状态

本节为全树唯一全局基线槽，其余分枝与文档仅引用 `#baseline`，不复写版本横幅或基线表。

- **发布基线与当前状态**：最近发布标签为 **`v0.6.1`（`21b8194`，2026-12-21）**，远端主线已合入 GitHub **`PR #1`（`main@6fb4918`，2026-12-23）**，托管于公开仓库 [clearlove7818/waa-engineering][repo]；当前主干增量更新（基于 `main@6fb4918`）已完成 Option A 确定性守卫与零咒语体验机制重构（尚未另行打标发布）。全仓共 **33 个公开文件**（根目录 4 份 + `docs/` 1 份 + `tests/` 1 份开发维护期自检门禁 `tests/verify_contracts.py` + `skills/` **27 份**分发载荷 = 23 份 Markdown/YAML 指令配置 + 4 份逐字节一致的零依赖 Python 3 标准库守卫 `scripts/waa_guard.py`，对应四客户端 `4 × 4 = 16` 个启用项），零客户端 Hook、零第三方依赖、零外网 CDN、零编译二进制、零后台循环。
- **入口体积与常驻元数据**：`skills/` 精确含 **4 份 `SKILL.md`**，`assets/loop-template/` 含 **0 份 `SKILL.md`**（多技能递归发现精确命中 4 项）。四份入口裁剪正文与整文件均严格 `< 18,000 B`（且全部压入 `< 16.6 KB`，彻底消除 24 KB 宿主截断隐患）：`waa-engineering` `103 行 / 16,562 B`（裁剪正文 `16,172 B`）、`waa-engineering-review` `94 行 / 16,342 B`（裁剪正文 `15,960 B`）、`waa-engineering-capture` `74 行 / 12,937 B`（裁剪正文 `12,450 B`）、`waa-engineering-evolve` `92 行 / 16,066 B`（裁剪正文 `15,599 B`）。4 项常驻元数据（`name + " " + description`）合计 **`180 词 / 1,469 字符`**，纯文本估算约 **`234–367 Token`**（不含宿主包装）。
- **四份 `agents/openai.yaml`**：`waa-engineering` 配备 `agents/openai.yaml`（`short_description` **61 字符**，仅含 `interface`、**不含** `policy.allow_implicit_invocation`），为 Codex 提供 `/skills` 与 `$waa-engineering` 显式入口的同时保持唯一自动 + 手动触发；`waa-engineering-review`（**57 字符**）、`waa-engineering-capture`（**55 字符**，默认提示词采用草稿优先，仅在显式要求时入库 `01-待复盘/`）、`waa-engineering-evolve`（**52 字符**）维持 `allow_implicit_invocation: false` 三重手动锁。
- **上游归属**：采用 4 项 MIT 上游（`unclebob/ub-mode`、`DietrichGebert/ponytail`、`mattpocock/skills`、`cursor/plugins` `pstack` 子目录），固定 Commit SHA 与完整 MIT 许可原文见 [第三方声明与上游许可](THIRD_PARTY_NOTICES.md)。
- **已验与未验边界**：已完成全仓 33 文件 11 项自动化契约与 `waa_guard.py` 行为门禁（`PYTHONDONTWRITEBYTECODE=1 python3 tests/verify_contracts.py --self-test` 全过，含 Suites 1–10 内存契约与负对照、4 份 `waa_guard.py` 逐字节一致与 AST 标准库审计，以及 Suite 11 隔离 `/tmp` 全 13 项子命令真实 CLI 子进程实测且 0 仓内写盘、0 `/tmp` 残留），以及 Antigravity CLI 端 `v0.6.0` 全四项技能 8 子场景隔离零历史实跑验证（实跑抓出的 3 处摩擦已于 `v0.6.1` 收口）；以下四项仍**未验证／延后**：① OpenCode、Claude Code、Codex 桌面端三端真机端到端安装、发现、手动锁与调用矩阵；② Antigravity 多子代理真机派发及交互式终端手动 `/waa-engineering-review` 原生斜杠注入 UI 层实测；③ 当前 Option A 机制重构版安装后四端端到端演练、按需参考召回率与真实模型上下文消耗；④ 上线后完整 `2/6` 次候选升级回放。

## 仓库 33 文件结构与四项技能契约

四项技能采用工具无关的 `skills/<skill-name>/` 独立布局，各自可单独安装、零同级目录依赖；每项技能各自随附一份逐字节一致的零第三方依赖 Python 3 标准库守卫 `scripts/waa_guard.py`（环境无 Python 3 或沙箱受限时优雅降级内联规则）。单兵（`N = 0`）零外部技能依赖，四项技能仅在获当次显式授权派发工友（`N >= 1`）时按需依赖客户端已安装的 `waa-agent-delegation`——若未安装，四项技能均**绝不临时拼凑协议，统一自动退回单兵执行并如实披露**（`Engineering` 同步补跑破坏性反例自查）。

### 仓库 33 文件布局

```text
waa-engineering/
├── README.md
├── LICENSE
├── THIRD_PARTY_NOTICES.md
├── .gitignore
├── docs/
│   └── 使用教程.md
├── tests/
│   └── verify_contracts.py
└── skills/
    ├── waa-engineering/
    │   ├── SKILL.md
    │   ├── agents/
    │   │   └── openai.yaml
    │   ├── scripts/
    │   │   └── waa_guard.py
    │   └── references/
    │       ├── delivery-handoff.md
    │       ├── review-checklist.md
    │       ├── structural-refactor.md
    │       └── worker-scheduling.md
    ├── waa-engineering-review/
    │   ├── SKILL.md
    │   ├── agents/
    │   │   └── openai.yaml
    │   ├── scripts/
    │   │   └── waa_guard.py
    │   └── references/
    │       ├── cold-health-audit.md
    │       └── md-report-protocol.md
    ├── waa-engineering-capture/
    │   ├── SKILL.md
    │   ├── agents/
    │   │   └── openai.yaml
    │   ├── scripts/
    │   │   └── waa_guard.py
    │   └── references/
    │       └── card-format.md
    └── waa-engineering-evolve/
        ├── SKILL.md
        ├── agents/
        │   └── openai.yaml
        ├── scripts/
        │   └── waa_guard.py
        ├── references/
        │   ├── candidate-replay.md
        │   ├── upstream-sync.md
        │   ├── vault-archiving.md
        │   ├── vault-bootstrap.md
        │   └── vault-retrospective.md
        └── assets/
            └── loop-template/
                ├── README.md
                └── 模板/
                    ├── 经验卡.md
                    └── 演进记录.md
```

### 四项技能契约与按需分层总表

启用技能仅授予发现能力，绝不跨项自动串调。三项手动技能统一配置三重锁（`disable-model-invocation: true` + `agents/openai.yaml` `allow_implicit_invocation: false` + `MANUAL-ONLY.` 前缀），文档、日志、注释或子代理输出中提及技能名均绝不触发，首次启动须用户当前消息显式调用：Claude Code 须行首 `/技能名`，Codex 须 `$技能名` 或 `/skills`，纯文本显式点名仅适用于未设硬前缀锁的宿主；首次显式唤起后在未压缩的同一会话内，允许直白中文续接（压缩或切题后重置）。

| 技能与文件数 | 入口体积与元数据 | 触发与 Codex 配置 | 按需参考与核心职责 |
| --- | --- | --- | --- |
| `waa-engineering`（7） | `103 行 / 16,562 B`（裁剪正文 `16,172 B`）；`42 词 / 347 字符` | **唯一自动 + 手动**；`openai.yaml` 61 字符（仅 `interface`，支持 `/skills` 与 `$waa-engineering`）；自动避开纯问答/战略/纯文档；物理角色锁阻断私库访问 | 正文承载静默安全默认、自动负载感知、改码前前置路由、4 行对表、G1–G6 底线、改码作废旧验证（`末次改动后实跑验证通过`）、零聊天刷屏背景传包与静默 `0600` `/tmp` 交接票据、预填下一步与双层收敛。按需：`scripts/waa_guard.py`、`worker-scheduling.md`、`review-checklist.md`、`structural-refactor.md`、`delivery-handoff.md` |
| `waa-engineering-review`（5） | `94 行 / 16,342 B`（裁剪正文 `15,960 B`）；`41 词 / 316 字符` | **仅手动首次启动（三锁）** + 同会话同考题自然中文续审；`openai.yaml` 57 字符；三层写入隔离；物理角色锁阻断私库访问 | 正文内联前置 `.md` 路由、零粘贴 `handoff-read`（含无票据一手直审）、Mode A 交付验收、三层写入隔离（`sandbox-init`/`sandbox-clean`，禁 `git worktree add`）、G1–G6 与等效豁免、5 反作假探针（含改码后验证时序）、`静态复核` 与预填下一步。按需：`scripts/waa_guard.py`、`cold-health-audit.md`、`md-report-protocol.md`（代码级 Phase 1 物理剥离） |
| `waa-engineering-capture`（4） | `74 行 / 12,937 B`（裁剪正文 `12,450 B`）；`53 词 / 411 字符` | **仅手动首次启动（三锁）** + 未压缩同会话拟稿后直白中文确认入库；`openai.yaml` 55 字符（草稿优先）；不审不改代码、不跑构建、不写 `~/.config` | 正文承载空窗拒写、草稿 `--dry-run` / 入库 `vault-capture` 分流（含内联降级）、跨目录双重查重与写后并发复扫、`ENOENT`/`EPERM` 分流、符号链接 containment、7 类脱敏与预填下一步。按需：`scripts/waa_guard.py`、`card-format.md`（冻结 `经验卡/1`） |
| `waa-engineering-evolve`（11） | `92 行 / 16,066 B`（裁剪正文 `15,599 B`）；`44 词 / 395 字符` | **仅手动首次启动（三锁）** + 未压缩同会话停等拍板后直白中文确认执行；`openai.yaml` 52 字符；双只读默认入口；5 条不可豁免底线 vs 6 项另行授权 | 正文承载最小责任层、`vault-status`/`vault-archive`/`vault-init`（含内联降级）、`E-*` 3 点校验与 `结案`/`暂缓` 生命周期、`no-prose` 逐条校验、5 路由分发与预填下一步。按需：`scripts/waa_guard.py`、`vault-retrospective.md`、`upstream-sync.md`、`vault-archiving.md`、`vault-bootstrap.md`、`candidate-replay.md` 及 3 份起步模板 |

### 维护者契约口径与自检门禁

以下维护口径直接内联于本仓库，新维护者无需依赖任何外部私有规则即可独立校验全仓：

- **裁剪正文 `< 18,000 B` 计算公式**：去除 `SKILL.md` 文件开头 `---...---` YAML frontmatter 区块及首尾空白字符后的 UTF-8 字节数须严格 `< 18,000 B`（且整文件同步守 `< 18,000 B`）。
- **唯一确定性守卫脚本边界（Reef #4）**：`skills/` 下仅允许 `.md`、`.yaml` 及 4 份逐字节一致的 `skills/<skill>/scripts/waa_guard.py`（100% Python 3 标准库、AST 验证零第三方依赖、强制 `sys.dont_write_bytecode = True`、仅按需 CLI 调用、含物理调用方目录私库锁、无 Python 3 时优雅降级内联规则）；严禁任何其他脚本、客户端生命周期 Hook、外网 CDN、编译二进制或后台循环。
- **双区文档卫生规范**：`README.md` 与 `docs/使用教程.md` 统一以独占 `---` 及原样止步线切分上下两区——`---` 上半区仅用直白业务中文，严禁出现反引号、文件后缀、内部路径、斜杠或美元符命令前缀、提交号、版本号及跳转链接；`---` 下半区承载机器契约与红线，全仓仅 `README.md` 保留唯一 `<a id="baseline"></a>` 锚点，严禁出现本机私有路径或第三方技能管理器名。
- **一键 11 套件契约与行为自检**：改稿或改动任意技能/守卫后运行 `PYTHONDONTWRITEBYTECODE=1 python3 tests/verify_contracts.py --self-test`（纯 Python 3 标准库；Suites 1–10 纯内存执行零写盘，含 26 项负对照（`NC1`–`NC24b`）与 AST/字节一致审计；Suite 11 使用自清理隔离 `/tmp` 目录经真实 CLI 子进程实测 `waa_guard.py` 全部 13 项子命令并核实 0 仓内写盘、0 `/tmp` 残留、0 `__pycache__`；另支持 `--fingerprint` 并与 `waa_guard.py fingerprint` 逐字节对齐）。
- **可选委派协议与全套件单兵退回**：四项技能在单兵模式（`N = 0`）下零外部依赖；派发工友（`N >= 1`）按需依赖客户端已安装的 `waa-agent-delegation`，未安装时四项技能统一退回单兵执行并如实披露，严禁临时自造委派协议。

## 核心工程防护与协作机制

- **零依赖确定性守卫 `scripts/waa_guard.py`（13 项子命令 + 物理角色锁 + 优雅降级）**：四项技能各自携带完全相同的零第三方依赖 Python 3 标准库脚本 `scripts/waa_guard.py`（首行 `sys.dont_write_bytecode = True`，零网络调用、零后台常驻、零 shell `rm` 改用纯 Python `os.unlink`/`os.rmdir`），涵盖 13 项确定性子命令：① `fingerprint`（含 `--assert-match`）；②–④ `handoff-write` / `handoff-read` / `handoff-clean`（`0600` `/tmp/waa-handoff-<ws_id>.json`、严格 JSON 类型校验与 `INCOMPLETE_INTENT` 语义守门、密钥扫描拒写、24h TTL 自动清过期）；⑤–⑦ `report-check-path` / `report-read` / `report-append`（大小写无关两阶段零 `stat` 路径拦截、CommonMark 围栏感知代码级 Phase 1 物理剥离 `## 交付与整改记录`、悬空符号链接拒写、角色锁与上下文感知裁决词校验、双侧覆写拒写、前缀 SHA-256 回读）；⑧–⑨ `sandbox-init` / `sandbox-clean`（`/tmp` 隔离拷贝含 `.sqlite` 及 `-wal`/`-shm`/`-journal` 排除 `.git`、保留 Git 已跟踪源码、纯 Python 清理与指纹漂移检测）；⑩–⑬ `vault-capture` / `vault-status` / `vault-archive` / `vault-init`。物理调用方角色锁基于 `Path(__file__).resolve().parent.parent.name` 在读取任何 `~/.config` 前即以退出码 `2` 拦截非法越权（`Engineering`/`Review` 永不可调任何 `vault-*`；`Capture` 仅限 `vault-capture`；`Evolve` 仅限 `vault-status`/`vault-archive`/`vault-init`）。宿主无 Python 3 或沙箱受限时，四项技能无缝回退内联规则。
- **六条结果底线（G1–G6）、静默安全默认与自动负载感知**：实施与验收共享同一套底线，具备可证伪等效保障的干净实现不因写法不同被误判：① **G1 非法状态与草稿平衡**；② **G2 入口一次解析、领域解耦与真实鉴权**（防隐式强转与静默截断，不强拆高内聚模块，鉴权落服务端或存储层）；③ **G3 幂等性 vs 崩溃原子性分离**（同目录唯一临时文件 + `fsync` + 原子重命名、事务/WAL 或原生原子写；超时/未知态不误报已保存）；④ **G4 自动感知负载与并发**（未指明时按仓内架构自动判断 `single-user local` 或 `multi-user concurrent` 预填四行对表卡，防异步 UI 乱序与卸载残留，多人写盘消除竞态、固定临时名与 `N+1`）；⑤ **G5 空值、精确阈值与 `±1`（不可替代）**；⑥ **G6 变更共享契约或删代码前穷举全类引用（不可替代）**。真实数据保护、既有预览存活、`≥ 1` 破坏性反例自查与有界面时的约十秒抽查点均为静默默认，零用户咒语负担。
- **改码作废旧验证时序门禁、前置路由与截断保护**：任何对代码、配置、Schema 或运行脚本的新改动（豁免极小静态错字）立即作废先前测试结果——`Engineering` 必须在最后一次改动后重跑验证并在交付中明示 `末次改动后实跑验证通过`，`Review`（§3 Step 4.2）与 `review-checklist.md`（§2.5）同步配备过期预改验证反作假探针，将改码前测试结果判为 `尚未证实`（冒充改后实测判 `与事实不符`）。四项技能均内置截断与压缩守卫及改码/读写 `.md` 前置按需路由（`Engineering` §1 路由 `delivery-handoff.md`/`worker-scheduling.md`/`structural-refactor.md`，`Review` §1 路由 `md-report-protocol.md`）。
- **零聊天刷屏、静默 `/tmp` 交接票据与零粘贴跨窗验收**：内部工友复核在后台任务包原字传递原始需求与中途拍板，聊天回复不再刷屏回吐历史对话（仅 `/compact` 导致未恢复缺口时单行明示）。高风险交付通过 `waa_guard.py handoff-write` 落盘 `0600` `/tmp/waa-handoff-<ws_id>.json`（24h TTL，排除于常规 `/tmp` 沙箱清理，绝不写入公开仓或私库），文末仅附 1 行可复制命令 `/waa-engineering-review 验收 <项目绝对路径>`（Codex 用 `$waa-engineering-review`）；仅在用户主动索要文字交接包或 `/tmp` 受阻时回退聊天文字块。`Review` 新窗口先跑 `handoff-read`：`VALID` 直接零粘贴进入 `新会话独立验收`（仅列 1 行 `本次核对目标：...`），`STALE_FINGERPRINT` 披露漂移并当面确认进入 `有限复核`，`MISSING`/`EXPIRED` 允许用户一句一手需求直审而不因缺票据卡死。所有非终态回复末尾附 1–2 行带真实路径/编号的预填中文下一步，干净终态遵循 `无待办即止`。
- **Layer 2 `/tmp` 沙箱、字节级确定性指纹与代码级物理反锚定**：`Review` 严守 Layer 1 业务与私库只读、Layer 2 项目外 `/tmp` 沙箱（优先 `sandbox-init`/`sandbox-clean`，SQLite 先拷防 `-wal`/`-shm` 漂移、禁/重定向工具链缓存、**严禁 `git worktree add`**，受阻降级 `静态复核`/`尚未证实` 并阻断 Mode A 无限定 `可放行` 与 Mode B 无限定 `健康`）、Layer 3 默认对话零落盘禁 HTML。跨技能共用字节级确定性规范化内容指纹规约（`waa_guard.py fingerprint` 与内联回退一致）：Git 端 `(<HEAD-short-sha>|unborn)+<sha256[:12]>`（`--short=7`、`LC_ALL=C`、`-z -uall` 保持双 NUL `R`/`C` 成对记录、`git diff --cached` 省略 `HEAD`、仅排除 `.DS_Store` 及最多 1 份获授权仓内 `.md` 的 `:(literal,exclude)`，空态 `e3b0c44298fc (clean)`，脏态按 `len:bytes` 分帧 SHA-256 与固定序逗号状态 `staged,unstaged,untracked,deleted`）；非 Git 端 `nogit+<sha256[:12]>` 配合封闭 **19 个目录名**排除集与断链安全符号链接 `l:<sha256(readlink)>`。共享 `.md` 经 `report-read --phase 1` 在代码层物理剥离 `## 交付与整改记录` 后再进入验收，`report-append` 强校验只追加、双侧覆写拒写与前缀 SHA-256 回读。
- **可选物理私库、未压缩同会话中文续接与四上游互补张力**：`~/.config/waa-engineering/loop_root` 100% 可选（`Engineering`/`Review` 物理角色锁零接触，`Evolve` Route B 绕过全部 6 种缺库/异常态）。`Capture` 与 `Evolve` 严守首次三重手动锁，同时在未压缩同一会话中拟稿或停等拍板后允许直白中文续接（如 `存起来`、`按主推方案执行`、`归档吧`），压缩或切题后自动恢复显式唤起；`vault-capture`/`vault-status`/`vault-archive`/`vault-init` 落地双目录查重、3 点 `E-*` 完整性校验、`结案 E-YYYYMMDD-<shortid>` 闭环、`暂缓` 独立呈现、同目录暂存原子发布、非破坏性移卡与 4 分支 `loop_root` 保护。四项 MIT 上游（`ub-mode`、`ponytail`、`mattpocock/skills`、`cursor/plugins` `pstack`）持续通过 `upstream-sync.md` `§2.1a`（含 6 处 `review-checklist.md` 使用方映射）按组件追踪，`correct` 重复错误优先工程防护、`no-prose` 删减规则强制双向回放门禁。

## 演进与防重踩记录

以下为历史演进记录，现行规则以前文为准。

- **`2026-12-23 · Option A 机制重构（基于 main@6fb4918）`**：确定性守卫与零咒语体验机制重构（全仓演进至 **33 份文件**，`skills/` **27 份** = 23 份 Markdown/YAML + 4 份逐字节一致的零依赖 Python 3 标准库 `scripts/waa_guard.py`）——① 落地 13 项确定性 CLI 子命令（`fingerprint`、`handoff-write/read/clean`、`report-check-path/read/append`、`sandbox-init/clean`、`vault-capture/status/archive/init`），配备 `sys.dont_write_bytecode = True`、物理调用方目录私库锁（阻断 `Engineering`/`Review` 任何 `~/.config` 访问）与优雅内联降级，同步更新 `upstream-sync.md` Reef #4；② 落地零咒语体验：静默安全默认、自动负载感知、改码作废旧验证时序门禁（`末次改动后实跑验证通过`）、内部复核零聊天历史刷屏、高风险静默 `0600` `/tmp` 交接票据与 1 行跨窗验收命令、`Review` 零粘贴收票/一手直审与代码级 Phase 1 物理剥离、`Capture`/`Evolve` 未压缩同会话直白中文续接及全套件预填下一步（`无待办即止`），4 份入口 `SKILL.md` 全压 `< 16.6 KB`；③ `tests/verify_contracts.py` 升级至 **11 套件**（增补 4 份守卫逐字节一致与 AST 标准库门禁、26 项负对照及 Suite 11 全 13 项子命令真实 CLI 子进程隔离 `/tmp` 实测，0 仓内写入、0 `/tmp` 残留）。未验边界见 [全局基线与当前状态](#baseline)。
- **`2026-12-23 · PR #1（main@6fb4918，基于 v0.6.1@21b8194）`**：25 项跨技能架构加固与独立契约门禁合入主线——强化 `Engineering`/`Review` 前置按需路由与压缩恢复、冻结字节级确定性指纹规约、禁用 `Review` `git worktree add` 并同步 `review-checklist.md` Layer 2 隔离、补齐四项技能未装 `waa-agent-delegation` 统一单兵退回、`Capture` 草稿优先 `openai.yaml`、`Evolve` `结案`/`暂缓`/原子发布 `E-*` 与 `no-prose` 双向回放门禁，并新增 `skills/` 外只读契约自检 `tests/verify_contracts.py`（全仓 29 文件）。
- **`2026-12-21 · v0.6.1`（`21b8194`）**：基于 Antigravity CLI 零历史 8 场景冷跑实证打磨 3 处体验与边界细节（零架构改动、28 份文件不变）：① `Review` Mode B 冷体检将「全局连续编号隐患单」前置到「瘦身与结构重构高价值机会」之前，更贴合非开发者先避险再优化的拍板顺序；② `Evolve` Route B 明确 State 0 仅管工作流路由，按 State 1 #3 纯数据只读核对 `§2.1a` 映射文件不构成跨路由执行（同步更新 `candidate-replay.md` 探针 #2），并允许离线零输入停机时附带已登记本地基线与禁区边界（标 `待核实`）；③ `Engineering` 澄清单轮直通 4 行对表卡排布、纯后端抽查点适用性及高风险交接包非开发者文末可选分区，`Capture` 对称补齐 `与事实不符` 用户实证口径并消除回执对内部编号 `§5` 的裸露。未验边界见 [全局基线与当前状态](#baseline)。
- **`2026-12-21 · v0.6.0`（`9b84ada`）**：公开文件演进至 **28 份**（`skills/` 23 份）；四份入口 `SKILL.md` 全压 `< 18 KB`（元数据 `180 词 / 1,469 字符`）；新增 `waa-engineering/agents/openai.yaml`（61 字符、`interface`-only）补齐 Codex `$waa-engineering` 入口；拆出 `md-report-protocol.md` 与 `vault-retrospective.md`，补强全文件截断防护、G3 幂等与崩溃原子分离、SQLite `/tmp` 拷贝与缓存禁用、两阶段反锚定读序、`ENOENT`/`EPERM` 分流、10 项回归探针及非破坏性归档；单源瘦身双根文档并清零 `doc-vibe-map` 告警与第三方工具名。
- **`2026-12-19 · main@569b445`**：适配 `cursor/plugins` `pstack`（`6ddd4356`，MIT），新增同因复发防护（`correct`）、逐条规则价值校验（`no-prose`）与 `upstream-sync.md` 组件影响索引（`§2.1a`），并同步 `THIRD_PARTY_NOTICES.md`。
- **`2026-12-17 · v0.5.2`（`9c5b0aa`）**：全仓 25 文件；`Engineering` 落地目标 vs 手段、主动证伪、Layer A/B 收敛、6 条结果底线与 `structural-refactor.md`/`delivery-handoff.md`；`Review` 建立三层写入隔离、同会话连续复核、共享 `.md` 反锚定与等效豁免；双根文档迁入 `doc-vibe-map` 双区规范。
- **`2026-12-17 · v0.5.1`（`6459ee2`）**：`Review` Mode A/B 新增单次指定独立 `.md` 路径新建/非破坏性追加、回读核验与精简回执，守住业务只读与私库零访问。
- **`2026-12-16 · v0.5.0`（`057373d`）**：按 Clean Code 模块化拆出按需参考；新增 `Evolve` 零私库一句话上游升级 5 态闭环（State 3 停等拍板）；取消高风险强制新会话硬锁改为用户自选；集成 `mattpocock/skills`（`0cf239c8`，MIT）深模块、静默域文档与零子代理 `Design It Twice` 精华。
- **`2026-12-14 · v0.4.0`（`57c67ba`）**：确立「1 自动 + 3 手动三锁」四权分立架构、六维协同与 `N/K`（含 `K = 1`）调度、物理私库可恢复归档与 `loop_root` 4 分支保护，完成 Antigravity CLI 基础真机安装、发现、三锁负对照与原生斜杠入口实测。

## 许可与致谢

- **仓库许可**：MIT License，详见 [MIT 开源许可](LICENSE)（`Copyright (c) 2026 clearlove7818`）。
- **上游归属与开源许可**：适配自 `unclebob/ub-mode`、`DietrichGebert/ponytail`、`mattpocock/skills` 与 `cursor/plugins`（`pstack` 子目录）四项 MIT 上游方法论，零捆绑上游 CLI、客户端 Hook、第三方依赖或外网 CDN；完整 Commit SHA、时间戳、改编边界与 MIT 原文见 [第三方声明与上游许可](THIRD_PARTY_NOTICES.md)。
- **多客户端官方规格**：[Claude Code Skills 文档][claude-code-skills] · [OpenCode Skills 文档][opencode-skills] · [Codex Skills 文档][codex-skills] · [Antigravity Skills 文档][antigravity-skills]。

## 关联模块

以下同树文档按单点主权分工维护，查阅场景操作、上游归属或开源许可请直接跳转：

| 文档 | 角色 | 唯一维护范围 |
| --- | --- | --- |
| [小白使用教程](docs/使用教程.md) | 零代码专题分枝 | 零咒语日常用法、开工并发模板、一行跨窗验收与连续复核话术、安装更新与现役红线 |
| [第三方声明与上游许可](THIRD_PARTY_NOTICES.md) | 上游归属声明 | 四项 MIT 上游完整 Commit SHA、改编边界与许可原文 |
| [MIT 开源许可](LICENSE) | 许可协议 | 本仓库 MIT License 完整授权原文 |

[repo]: https://github.com/clearlove7818/waa-engineering
[claude-code-skills]: https://code.claude.com/docs/en/skills
[opencode-skills]: https://opencode.ai/docs/skills
[codex-skills]: https://developers.openai.com/codex/skills/
[antigravity-skills]: https://antigravity.google/docs/skills/
