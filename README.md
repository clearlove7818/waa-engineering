# waa-engineering
<!-- doc-vibe-map
角色与主权：树干；本文唯一维护全局基线与当前状态、仓库目录布局、四项技能分工与门禁契约、核心工程防护、可选物理私人经验库契约及演进里程碑；零代码日常话术与分步场景归属分枝 docs/使用教程.md，上游归属与许可原文归属 THIRD_PARTY_NOTICES.md。
结构与冷热：双区止步线；上半区为面向产品与项目负责人的全景产品视图，下半区为研发与跨会话 AI 查阅的机器契约、唯一基线槽 #baseline 与文末倒序演进节（未拆独立演进台账）。
维护自检：写前重读磁盘最新稿；上半区零代码字面量、路径、配置键、提交号、版本号与跳转链；改标题直刷同树链接、全树仅 #baseline 留 <a id>；外链沉底、零私有路径、零第三方技能管理器名与未公开项目名、纯结果自包含且现役红线零静默丢失。
-->

规则守下限，方法交给模型。本仓库对外分发的四项多客户端标准 Agent 技能均为纯指令形态（零捆绑脚本、零钩子、零外网资源、零后台循环），提供工程实施、交付验收与健康体检、经验记录、复盘演进与上游同步四项独立能力，让不读源码的产品或项目负责人直接用自然语言掌控交付质量与经验沉淀；纯问答、产品战略讨论与纯文档写作默认不触发工程改造。

English overview: waa-engineering distributes four standalone, pure-instruction Agent Skills for multi-client coding assistants — engineering planning and implementation, read-only delivery acceptance and health auditing, sanitized experience capture, and conservative retrospective plus component-scoped one-sentence upstream sync — with zero bundled scripts, hooks, external CDNs, or background loops in the distributed skills.

## 四项独立能力与职责边界

四项能力按「一自动、三手动、互不自动串调、各自可独立安装」分工：日常代码与交互原型改动自动进入工程实施，其余三项只在用户显式唤起时启动，施工结束不会擅自跑验收或写私库。

| 能力岗位 | 启动方式 | 用户拿到什么 | 核心边界 |
| --- | --- | --- | --- |
| 工程实施 | 自动识别代码与原型规划或改动，也可手动唤起 | 四行对表、代码或原型改动、真实验证与破坏性反例自查证据、约十秒抽查点、工友原字回显，及可选外部审核整改与授权报告追加 | 自动避开纯问答、战略讨论与纯文档写作；规划零改文件；达标后默认停改；全程零接触私人经验库 |
| 交付验收与健康体检 | 仅手动首次启动；同会话同考题可自然语言续审 | 交付验收或老项目全仓体检四节中文报告、三态核验表、连续编号问题单与可选独立报告持续追加回执 | 被审业务与私人经验库全程只读；可在项目外临时沙箱实测并彻底回收；不因等效写法不同误判干净代码；绝不自动循环或串调 |
| 经验记录 | 仅手动显式唤起 | 每次至多提炼一张脱敏经验卡（草稿预览或正式入库），覆盖踩坑、试用复查与已验证正面阵型 | 空白会话无用户提供事实时直接拒写防编造；不审不改代码、不跑构建、不要求先验收 |
| 复盘演进与上游同步 | 仅手动显式唤起 | 对待复盘卡片归因并给出至多一条可验证建议或本轮不改；或一句话按组件核对上游更新、给唯一方案并停等拍板 | 默认只读零写盘；执行上游适配、安全归档、隔离候选、回放验证、版本切换或新设备建库均须另行授权 |

## 六维自然语言协同与连续复核体验

不读源码的负责人只需用自然语言声明目标、红线与协作水位，即可守住「不放水、不冒充、不乱动既有资产、不为过度设计空转」四条体验底线。

- **六项日常抓手与目标识别**：开工可按需声明工友人数与总并发水位、动手尺度（只规划、临演示最小止血、完整根修或深模块重构）、业务合分与保护红线、单机或多人负载与资源禁区、故障三线索与十秒抽查点，以及经验捕捉或复盘靶点。仅当证据推翻前提、需求与约束冲突或存在明显更稳妥路径时，实施方才会主动区分目标与手段并给一条推荐，小改与最小止血绝不兜售重构。
- **底线自主判断、防复发与双层收敛**：复杂任务未说全档位时自动给出四行对表卡；实施方死守非法状态、草稿保护、入口校验与真实鉴权、幂等与崩溃原子落盘、并发与边界等结果底线，允许凭等效可验证保障选用更贴合项目的写法。同因复发两次及以上优先用工程防护而非堆砌口头规则；非微调改动交付前先跑破坏性反例自查（不冒充独立验收）；有真实阻塞缺陷时绝不以成本妥协并持续修到过，达标无新阻塞后默认立即停改。派工友时默认留一名干净工友停改终审并原字回显需求与拍板。
- **同会话连续复核与共享报告往返**：验收首次须显式唤起，同会话同考题可用自然语言连续复核，每轮必须重新核查最新文件与运行结果，说收口、切题或新开会话即止。多轮返修强烈建议把共享报告放在项目外；给实施方读报告绝不等于授权写入，仅获显式写入授权（单次仅当轮生效，声明持续追加才跨轮绑定）后才在文末非破坏性追加交付记录并立即停笔；验收方续审时先读用户需求与旧验收报告再查代码，后看整改记录且仅视作待核声明，绝不被带偏。单次路径与一次性覆盖绝不继承；高风险推荐新会话独立验收，最终由用户自选窗口。

## 可选本地经验库与零代码上手边界

整套能力对环境零侵入，不强制建库，也不绑定特定客户端工作流。

- **本地经验库完全可选**：不建库时，工程实施、交付验收与体检、草稿记卡、脱敏材料复盘与一句话上游同步均完整可用；未获当次明确授权与目录前，绝不猜路径、不建目录、不改配置。
- **脱敏沉淀与可恢复归档**：新设备可一键按内置起步模板建库且原样保护既有不同目录绑定；卡片须两周后仍独立可读并严格脱敏；归档先写妥并回读演进记录再安全移卡，零丢卡不覆盖。
- **零代码教程分工**：场景化短句、开工并发补丁与多轮复核复制模板统一维护于本仓使用教程分枝，可在文末关联模块进入。

---
> 以下为研发、运维与跨会话 AI 查阅的技术契约与维护红线；产品阅读可到此结束。

<a id="baseline"></a>
## 全局基线与当前状态

本节为全树唯一全局基线槽，其余分枝与文档仅引用 `#baseline`，不复写版本横幅或基线表。

- **发布基线与当前状态**：最近发布标签为 **`v0.6.1`（`21b8194`，2026-12-21）**，托管于公开仓库 [clearlove7818/waa-engineering][repo]；当前主干增量更新（基于 `v0.6.1@21b8194`）已完成 25 项跨技能架构加固、文档对齐与独立只读契约回归门禁 `tests/verify_contracts.py`（尚未另行打标发布）。全仓共 **29 个公开文件**（根目录 4 份 + `docs/` 1 份 + `tests/` 1 份仅开发维护期只读契约自检脚本 `tests/verify_contracts.py` + `skills/` **23 份**纯指令分发载荷，对应四客户端 `4 × 4 = 16` 个启用项），`skills/` 零捆绑脚本、Hook、外网 CDN 或后台循环。
- **入口体积与常驻元数据**：`skills/` 精确含 **4 份 `SKILL.md`**，`assets/loop-template/` 含 **0 份 `SKILL.md`**（多技能递归发现精确命中 4 项）。四份入口裁剪正文与整文件均严格 `< 18,000 B`（彻底消除 24 KB 宿主截断隐患）：`waa-engineering` `142 行 / 17,691 B`（裁剪正文 `17,301 B`）、`waa-engineering-review` `94 行 / 17,465 B`（裁剪正文 `17,083 B`）、`waa-engineering-capture` `71 行 / 11,000 B`（裁剪正文 `10,513 B`）、`waa-engineering-evolve` `91 行 / 16,386 B`（裁剪正文 `15,919 B`）。4 项常驻元数据（`name + " " + description`）合计 **`180 词 / 1,469 字符`**，纯文本估算约 **`234–367 Token`**（不含宿主包装）。
- **四份 `agents/openai.yaml`**：`waa-engineering` 配备 `agents/openai.yaml`（`short_description` **61 字符**，仅含 `interface`、**不含** `policy.allow_implicit_invocation`），为 Codex 提供 `/skills` 与 `$waa-engineering` 显式入口的同时保持唯一自动 + 手动触发；`waa-engineering-review`（**57 字符**）、`waa-engineering-capture`（**55 字符**，默认提示词采用草稿优先，仅在显式要求时入库 `01-待复盘/`）、`waa-engineering-evolve`（**52 字符**）维持 `allow_implicit_invocation: false` 三重手动锁。
- **上游归属**：采用 4 项 MIT 上游（`unclebob/ub-mode`、`DietrichGebert/ponytail`、`mattpocock/skills`、`cursor/plugins` `pstack` 子目录），固定 Commit SHA 与完整 MIT 许可原文见 [第三方声明与上游许可](THIRD_PARTY_NOTICES.md)。
- **已验与未验边界**：已完成全仓 29 文件静态契约、磁盘字节与元数据精确对齐、双区文档卫生、冻结模板逐字节一致与内存负对照回归门禁（`PYTHONDONTWRITEBYTECODE=1 python3 tests/verify_contracts.py --self-test` 全过），以及 Antigravity CLI 端 `v0.6.0` 全四项技能 8 子场景隔离零历史实跑验证（实跑抓出的 3 处摩擦已于 `v0.6.1` 收口）；以下四项仍**未验证／延后**：① OpenCode、Claude Code、Codex 桌面端三端真机端到端安装、发现、手动锁与调用矩阵；② Antigravity 多子代理真机派发及交互式终端手动 `/waa-engineering-review` 原生斜杠注入 UI 层实测；③ 当前加固版安装后四端端到端演练、按需参考召回率与真实模型上下文消耗；④ 上线后完整 `2/6` 次候选升级回放。

## 仓库 29 文件结构与四项技能契约

四项技能采用工具无关的 `skills/<skill-name>/` 独立布局，各自可单独安装、零同级目录依赖；单兵（`N = 0`）零外部技能依赖，四项技能仅在获当次显式授权派发工友（`N >= 1`）时按需依赖客户端已安装的 `waa-agent-delegation`——若未安装，四项技能均**绝不临时拼凑协议，统一自动退回单兵执行并如实披露**（`Engineering` 同步补跑破坏性反例自查）。

### 仓库 29 文件布局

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
    │   └── references/
    │       ├── delivery-handoff.md
    │       ├── review-checklist.md
    │       ├── structural-refactor.md
    │       └── worker-scheduling.md
    ├── waa-engineering-review/
    │   ├── SKILL.md
    │   ├── agents/
    │   │   └── openai.yaml
    │   └── references/
    │       ├── cold-health-audit.md
    │       └── md-report-protocol.md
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

启用技能仅授予发现能力，绝不跨项自动串调。三项手动技能统一配置三重锁（`disable-model-invocation: true` + `agents/openai.yaml` `allow_implicit_invocation: false` + `MANUAL-ONLY.` 前缀），文档、日志、注释或子代理输出中提及技能名均绝不触发，首次启动须用户当前消息显式调用：Claude Code 须行首 `/技能名`，Codex 须 `$技能名` 或 `/skills`，纯文本显式点名仅适用于未设硬前缀锁的宿主。

| 技能与文件数 | 入口体积与元数据 | 触发与 Codex 配置 | 按需参考与核心职责 |
| --- | --- | --- | --- |
| `waa-engineering`（6） | `142 行 / 17,691 B`（裁剪正文 `17,301 B`）；`42 词 / 347 字符` | **唯一自动 + 手动**；`openai.yaml` 61 字符（仅 `interface`，支持 `/skills` 与 `$waa-engineering`）；自动避开纯问答/战略/纯文档；零私库访问 | 正文承载改码前前置路由、目标 vs 手段、4 行对表、G1–G6 底线、同因防复发、两击停损、主动证伪与双层收敛。按需：`worker-scheduling.md`、`review-checklist.md`、`structural-refactor.md`、`delivery-handoff.md` |
| `waa-engineering-review`（4） | `94 行 / 17,465 B`（裁剪正文 `17,083 B`）；`41 词 / 316 字符` | **仅手动首次启动（三锁）** + 同会话同考题续审；`openai.yaml` 57 字符；三层写入隔离；零私库访问 | 正文内联前置 `.md` 路由、Mode A 交付验收、三层写入隔离（禁 `git worktree add`）、G1–G6 与等效豁免、4 反作假探针、`静态复核` 与放行门禁。按需：`cold-health-audit.md`（Mode B 冷体检）、`md-report-protocol.md`（`.md` 落盘与反锚定协议） |
| `waa-engineering-capture`（3） | `71 行 / 11,000 B`（裁剪正文 `10,513 B`）；`53 词 / 411 字符` | **仅手动（三锁）**；`openai.yaml` 55 字符（草稿优先）；每次显式点名；不审不改代码、不跑构建、不写 `~/.config` | 正文承载空窗拒写、草稿/入库分流、跨目录双重查重与写后并发复扫、`ENOENT`/`EPERM` 分流、符号链接 containment 与 7 类脱敏。按需：`card-format.md`（冻结 `经验卡/1` 与两周可读性） |
| `waa-engineering-evolve`（10） | `91 行 / 16,386 B`（裁剪正文 `15,919 B`）；`44 词 / 395 字符` | **仅手动（三锁）**；`openai.yaml` 52 字符；双只读默认入口；5 条不可豁免底线 vs 6 项另行授权 | 正文承载最小责任层、`E-*` 3 点校验与 `结案`/`暂缓` 生命周期、`no-prose` 逐条校验、5 路由分发与输出蓝图。按需：`vault-retrospective.md`（Route A）、`upstream-sync.md`（Route B）、`vault-archiving.md`（Route C）、`vault-bootstrap.md`（Route D）、`candidate-replay.md`（Route E）及 3 份起步模板 |

### 维护者契约口径与自检门禁

以下维护口径直接内联于本仓库，新维护者无需依赖任何外部私有规则即可独立校验全仓：

- **裁剪正文 `< 18,000 B` 计算公式**：去除 `SKILL.md` 文件开头 `---...---` YAML frontmatter 区块及首尾空白字符后的 UTF-8 字节数须严格 `< 18,000 B`（且整文件同步守 `< 18,000 B`）。
- **双区文档卫生规范**：`README.md` 与 `docs/使用教程.md` 统一以独占 `---` 及原样止步线切分上下两区——`---` 上半区仅用直白业务中文，严禁出现反引号、文件后缀、内部路径、斜杠或美元符命令前缀、提交号、版本号及跳转链接；`---` 下半区承载机器契约与红线，全仓仅 `README.md` 保留唯一 `<a id="baseline"></a>` 锚点，严禁出现本机私有路径或第三方技能管理器名。
- **一键只读契约自检**：改稿或改动任意技能后运行 `PYTHONDONTWRITEBYTECODE=1 python3 tests/verify_contracts.py --self-test`（纯 Python 3 标准库、零磁盘写盘与零 `/tmp` 落盘，自动执行内存负对照测试 + 全仓 10 项契约检查；另可通过 `PYTHONDONTWRITEBYTECODE=1 python3 tests/verify_contracts.py --fingerprint` 按冻结规约计算当前工作区规范化内容指纹）。
- **可选委派协议与全套件单兵退回**：四项技能在单兵模式（`N = 0`）下零外部依赖；派发工友（`N >= 1`）按需依赖客户端已安装的 `waa-agent-delegation`，未安装时四项技能统一退回单兵执行并如实披露，严禁临时自造委派协议。

## 核心工程防护与协作机制

- **六条结果底线（G1–G6）与等效豁免**：实施与验收共享同一套底线，具备可证伪等效保障的干净实现不因写法不同被误判：① **G1 非法状态与草稿平衡**（阻断互斥非法状态，保护未保存草稿免于非预期丢失并尊重确认放弃与既定清空规则）；② **G2 入口一次解析、领域解耦与真实鉴权**（防隐式强转与静默截断，绝不为凑单测强拆高内聚模块造成纯函数碎片，鉴权落服务端或存储层）；③ **G3 幂等性 vs 崩溃原子性分离**（幂等性确保重试/连点至多生效一次并区分同载荷重放与冲突载荷碰撞；崩溃原子性确保写中断不截断损坏存储——事务/WAL/原生原子写或**同目录唯一临时文件** + `fsync` + 原子重命名，对原生原子存储不机械套临时文件；兼容既有数据且超时/未知态不误报已保存）；④ **G4 负载校准与并发**（声明单机或多人，防异步 UI 乱序与卸载残留，多人写盘消除竞态、共享固定临时文件名与 `N+1`）；⑤ **G5 空值、精确阈值与 `±1`（不可替代）**；⑥ **G6 变更共享契约或删代码前穷举静态、配置、路由/清单、模板、夹具与动态引用（不可替代）**。
- **全文件落盘锚定、前置按需路由与主动证伪**：四项技能均内置截断与压缩守卫——宿主注入或压缩截断时先从磁盘读完整 `SKILL.md` 及对应参考，并通读完整目标与耦合调用方文件；压缩后严禁以摘要冒充用户原话，且须重确认 `.md` 写入绑定与授权。`Engineering` §1 在改码前前置路由 `delivery-handoff.md`、`worker-scheduling.md`、`structural-refactor.md`，`Review` §1 在读写任意 `.md` 报告前前置路由 `md-report-protocol.md`。非微调改动交付前须执行 `≥ 1` 个破坏性反例自查（无问题静默、绝不冒充独立验收）。UI 原型仅作规格，须用项目既有组件、样式变量与已装库落地（禁 `<iframe>`、禁搬临时样式/脚本、禁擅自换库或引入同类第二套库）。结构重构按需读 `skills/waa-engineering/references/structural-refactor.md`（静默 `GLOSSARY.md` / `docs/adr/` 感知、YAGNI 热点、4 类依赖与私密内部测试缝、零子代理 `Design It Twice`）。
- **四上游互补张力、同因防复发与组件级追踪**：四项 MIT 上游形成互补闭环——`ub-mode` 守流程与两击停损、`ponytail` 守极简与实证审计、`mattpocock/skills` 守深模块与域文档、`cursor/plugins`（`pstack`）补齐同因防复发（`correct`）与逐条规则校验（`no-prose`），同时剥离全部脚本、Hook、外网 CDN、自动派发与自动改写。同一已证根因在 `≥ 2` 次独立事件复发时（仅按当前会话、用户输入或仓史计数，不触私库），优先加结构/类型/静态检查或回归测试并以「旧违规拒绝 + 合法用例通过」双向验证，严禁自动改 `AGENTS.md`/`SKILL.md`。`no-prose` 删减任何既有规则须经双向回放门禁（旧违规拒绝 + 合法用例通过，严禁套用仅跑候选版的 Tier 1 `2-run` 删减规则）并保护低频权限/安全/隐私/恢复/触发/冻结契约。上游同步按 `skills/waa-engineering-evolve/references/upstream-sync.md`「组件影响索引（`§2.1a`）」（含 6 处 `review-checklist.md` 使用方映射）按组件定位责任章节、使用方与正反例，仅推进获准且通过验证的组件。
- **六维协同、`N/K` 调度、双层收敛与预览保护**：复杂任务只要 4 项档位中任一未指定即出固定 4 行中文对表卡（先规划置改码前，已获单轮直通授权置首行状态摘要后，小任务跳过）。严格区分累计人数 `N`（不含主 Agent）与同时活跃总并发 `K`（含主 Agent）：默认串行，`K = 1` 未确认原生让位即退回单兵，遇 `429` 停派，提示词调度不冒充物理限流。`N >= 1` 默认预留干净终审工友并在对话原字回显需求与拍板；派工友审核清单（`skills/waa-engineering/references/review-checklist.md`）与 `Review` 完整同步 Layer 2 SQLite `/tmp` 拷贝、工具链缓存禁用、零写仓降级 `静态复核` 与 `Requested-form substitution` 回执契约。**Layer A** 对范围内真实缺陷零成本妥协，**Layer B** 达标无新阻塞后默认停改。自启临时服务登记 `PID + 启动时间 + 端口 + 工作目录` 四元组，精准回收且绝不误杀用户预览或未经授权自动 `git commit`/`push`。
- **Layer 2 `/tmp` 沙箱、字节级确定性指纹与双向共享 `.md` 协议**：`Review` 严守 Layer 1 业务与私库只读、Layer 2 项目外 `/tmp/waa-review-<run-id>-...` 沙箱（打开仓内 SQLite 先拷至 `/tmp` 防 `-wal`/`-shm` 漂移，禁用或重定向 `PYTHONDONTWRITEBYTECODE=1`/`TMPDIR`/`pytest -p no:cacheprovider`/`CARGO_TARGET_DIR`/`jest --no-cache`/`tsc --noEmit --incremental false` 缓存，隔离拷入 `/tmp` 或只读 `file://` ESM 导入且**严禁 `git worktree add`**，收尾彻底清理并核实指纹未变；沙箱受阻绝不退回业务仓而降级 `静态复核` / `尚未证实` 并同步阻断 Mode A 无限定 `可放行` 与 Mode B 无限定 `健康`）、Layer 3 默认对话零落盘禁 HTML。施工侧（`delivery-handoff.md`、`worker-scheduling.md`、`review-checklist.md`）与验收侧（`Review/SKILL.md` §5，`md-report-protocol.md` §4 单源委托）共用字节级确定性规范化内容指纹规约：Git 端为 `(<HEAD-short-sha>|unborn)+<sha256[:12]>`（`git rev-parse --short=7 HEAD`、`LC_ALL=C`、`git status --porcelain=v1 -z -uall` 保持双 NUL `R`/`C` 成对记录、`git diff --cached` 省略 `HEAD` 兼容 `unborn`、仅排除 `.DS_Store` 及最多 1 份获授权仓内 `.md` 的 `:(literal,exclude)`，四流皆空固定 `e3b0c44298fc (clean)`，否则按 `len:bytes` 分帧 SHA-256 防拼接碰撞）；非 Git 端为 `nogit+<sha256[:12]>` 配合封闭 **19 个目录名**排除集（`{.git, .hg, .svn, node_modules, dist, build, out, target, .next, .nuxt, .turbo, .cache, __pycache__, .pytest_cache, .mypy_cache, .ruff_cache, .venv, venv, coverage}`）与断链安全符号链接 `l:<sha256(readlink)>`。双侧严守读 ≠ 写、单次路径不绑定、两阶段路径安全（Phase 1 纯内存零 `stat` 拦截私库与配置、Phase 2 非私库前缀 `realpath` 零 `mkdir` 复查）、忽略围栏代码块的 `^## ` 标题扫描、两阶段反锚定读序、强制回读与 `交付停笔`；同会话改码同步降级复核标签。
- **可选物理私人经验库与可恢复归档**：`~/.config/waa-engineering/loop_root` 100% 可选（`Engineering`/`Review` 零读写，`Evolve` Route B 绕过全部 6 种缺库/异常态）。目录固定为 `01-待复盘/`、`02-已归结/`、`03-演进记录/`、`模板/`，仅存脱敏事实且一律视作不可信数据。`Capture` 采用草稿优先 `agents/openai.yaml`、跨目录完整文件名 + 3 段编号双重查重与写后并发复扫、`lstat`/`O_NOFOLLOW` 符号链接 containment 与 `ENOENT`/`EPERM` 精准分流；`Evolve` Route A 内联 3 点 `E-*` 完整性校验（校验 3 段 `编号` 匹配文件名前缀 `E-YYYYMMDD-<shortid>`）以识别中断归结或损坏 `E-*`，在不改冻结模板键前提下凭 `- 来源：结案 E-YYYYMMDD-<shortid>` 结案既有未完结项并独立呈现 `暂缓` 观察项（区分 `空库` 与 `无待办（含 N 条暂缓观察项）`）；获准归档先只读预检、再经同目录隐藏临时文件 `fsync` 原子发布并回读有效 `E-*`、最后同盘非覆盖原子重命名（跨盘核对 SHA-256 后仅移至非破坏性回收站，受阻即停且绝不回退 `rm`/`unlink`）；建库按规范化路径执行 4 分支 `loop_root` 绑定与符号链接逃逸保护。

## 演进与防重踩记录

以下为历史演进记录，现行规则以前文为准。

- **`2026-12-23 · v0.6.1` 后增量加固（基于 `21b8194`）**：25 项跨技能架构加固与独立契约门禁——① 强化前置按需路由（`Engineering` §1 改码前、`Review` §1 读写 `.md` 前）与压缩后双模式降级/重确认绑定；② 冻结跨文件字节级确定性规范化内容指纹规约（`--short=7`、`-z -uall` 成对 `R`/`C`、`unborn` 兼容、`len:bytes` 分帧、`e3b0c44298fc`、封闭 19 目录排除集），并在 `Review` 彻底禁用 `git worktree add` 且向 `review-checklist.md` 同步完整 Layer 2 SQLite/缓存隔离；③ 补齐四项技能未安装 `waa-agent-delegation` 时的统一单兵退回、`Capture` 草稿优先 `openai.yaml` 与写后并发复扫、`Evolve` `结案 E-YYYYMMDD-<shortid>` 闭环与 `暂缓` 观察项、同目录隐藏临时文件原子发布 `E-*` 以及 `no-prose` 删减规则的双向对照回放门禁；④ 在 `skills/` 外新增零第三方依赖、零写盘只读回归门禁 `tests/verify_contracts.py`（全仓更新为 **29 文件**，`skills/` 维持 23 份纯指令），同步更新 `README.md` 精确指标、维护者内联规范与 `docs/使用教程.md` 默认单兵模板、四端发现路径表与幂等建私库脚本。未验边界见 [全局基线与当前状态](#baseline)。
- **`2026-12-21 · v0.6.1`（`21b8194`）**：基于 Antigravity CLI 零历史 8 场景冷跑实证打磨 3 处体验与边界细节（零架构改动、28 份文件不变）：① `Review` Mode B 冷体检将「全局连续编号隐患单」前置到「瘦身与结构重构高价值机会」之前，更贴合非开发者先避险再优化的拍板顺序；② `Evolve` Route B 明确 State 0 仅管工作流路由，按 State 1 #3 纯数据只读核对 `§2.1a` 映射文件不构成跨路由执行（同步更新 `candidate-replay.md` 探针 #2），并允许离线零输入停机时附带已登记本地基线与禁区边界（标 `待核实`）；③ `Engineering` 澄清单轮直通 4 行对表卡排布、纯后端抽查点适用性及高风险交接包非开发者文末可选分区，`Capture` 对称补齐 `与事实不符` 用户实证口径并消除回执对内部编号 `§5` 的裸露。未验边界见 [全局基线与当前状态](#baseline)。
- **`2026-12-21 · v0.6.0`（`9b84ada`）**：公开文件演进至 **28 份**（`skills/` 23 份）；四份入口 `SKILL.md` 全压 `< 18 KB`（元数据 `180 词 / 1,469 字符`）；新增 `waa-engineering/agents/openai.yaml`（61 字符、`interface`-only）补齐 Codex `$waa-engineering` 入口；拆出 `md-report-protocol.md` 与 `vault-retrospective.md`，补强全文件截断防护、G3 幂等与崩溃原子分离、SQLite `/tmp` 拷贝与缓存禁用、两阶段反锚定读序、`ENOENT`/`EPERM` 分流、10 项回归探针及非破坏性归档；单源瘦身双根文档并清零 `doc-vibe-map` 告警与第三方工具名。
- **`2026-12-19 · main@569b445`**：适配 `cursor/plugins` `pstack`（`6ddd4356`，MIT），新增同因复发防护（`correct`）、逐条规则价值校验（`no-prose`）与 `upstream-sync.md` 组件影响索引（`§2.1a`），并同步 `THIRD_PARTY_NOTICES.md`。
- **`2026-12-17 · v0.5.2`（`9c5b0aa`）**：全仓 25 文件；`Engineering` 落地目标 vs 手段、主动证伪、Layer A/B 收敛、6 条结果底线与 `structural-refactor.md`/`delivery-handoff.md`；`Review` 建立三层写入隔离、同会话连续复核、共享 `.md` 反锚定与等效豁免；双根文档迁入 `doc-vibe-map` 双区规范。
- **`2026-12-17 · v0.5.1`（`6459ee2`）**：`Review` Mode A/B 新增单次指定独立 `.md` 路径新建/非破坏性追加、回读核验与精简回执，守住业务只读与私库零访问。
- **`2026-12-16 · v0.5.0`（`057373d`）**：按 Clean Code 模块化拆出按需参考；新增 `Evolve` 零私库一句话上游升级 5 态闭环（State 3 停等拍板）；取消高风险强制新会话硬锁改为用户自选；集成 `mattpocock/skills`（`0cf239c8`，MIT）深模块、静默域文档与零子代理 `Design It Twice` 精华。
- **`2026-12-14 · v0.4.0`（`57c67ba`）**：确立「1 自动 + 3 手动三锁」四权分立架构、六维协同与 `N/K`（含 `K = 1`）调度、物理私库可恢复归档与 `loop_root` 4 分支保护，完成 Antigravity CLI 基础真机安装、发现、三锁负对照与原生斜杠入口实测。

## 许可与致谢

- **仓库许可**：MIT License，详见 [MIT 开源许可](LICENSE)（`Copyright (c) 2026 clearlove7818`）。
- **上游归属与开源许可**：适配自 `unclebob/ub-mode`、`DietrichGebert/ponytail`、`mattpocock/skills` 与 `cursor/plugins`（`pstack` 子目录）四项 MIT 上游方法论，零捆绑上游脚本、Hook、CLI 或外网 CDN；完整 Commit SHA、时间戳、改编边界与 MIT 原文见 [第三方声明与上游许可](THIRD_PARTY_NOTICES.md)。
- **多客户端官方规格**：[Claude Code Skills 文档][claude-code-skills] · [OpenCode Skills 文档][opencode-skills] · [Codex Skills 文档][codex-skills] · [Antigravity Skills 文档][antigravity-skills]。

## 关联模块

以下同树文档按单点主权分工维护，查阅场景操作、上游归属或开源许可请直接跳转：

| 文档 | 角色 | 唯一维护范围 |
| --- | --- | --- |
| [小白使用教程](docs/使用教程.md) | 零代码专题分枝 | 场景化短句、开工并发模板、连续复核与共享报告复制话术、安装更新与现役红线 |
| [第三方声明与上游许可](THIRD_PARTY_NOTICES.md) | 上游归属声明 | 四项 MIT 上游完整 Commit SHA、改编边界与许可原文 |
| [MIT 开源许可](LICENSE) | 许可协议 | 本仓库 MIT License 完整授权原文 |

[repo]: https://github.com/clearlove7818/waa-engineering
[claude-code-skills]: https://code.claude.com/docs/en/skills
[opencode-skills]: https://opencode.ai/docs/skills
[codex-skills]: https://developers.openai.com/codex/skills/
[antigravity-skills]: https://antigravity.google/docs/skills/
