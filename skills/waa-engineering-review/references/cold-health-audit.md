# Mode B: Cold Whole-Repo / Subsystem Health & Bloat Audit (`全仓/模块独立体检模式`)

Load ONLY when explicitly auditing a repo, package, or module with **no** specific recent delivery claim to sign off (e.g., `"没有特定改动，帮我给整个项目/目录做全面体检和重构瘦身评估"`), or continuing that active Mode B audit in-session per [SKILL.md](../SKILL.md) §1.

**Inherited boundaries**: Strictly inherits [SKILL.md](../SKILL.md) §1 (manual activation, re-review, full-file grounding, three-layer read-only + `/tmp` sandbox via `waa_guard.py sandbox-init`/`sandbox-clean`, zero vault access), §3 Steps 2–4, §4 (concrete-case discipline, `静态复核` & global numbering), §5 (fingerprint via `waa_guard.py fingerprint`, teardown & delegation), and §6 (chat-only default, zero HTML/CDN). Whenever any `.md` path is read, written, or bound, you **MUST read [md-report-protocol.md](md-report-protocol.md)** first (running `report-check-path` and `report-read --phase 1 --mode B` before §1–§2).

## 1. Scope, YAGNI Hotspots & Silent Domain-Doc Check

- **No task-handoff gate**: Never demand a task handoff packet or block for missing mid-task decisions.
- **YAGNI hotspot priority**: Prioritize **user-named direction/subsystem > recent `git log --oneline` hotspots > wider scan only when scattered**. Read `README`, build/deploy/runtime configs, dependency manifests, entry points (routes, handlers, stores, jobs, UI views), and tests (complete files for inspected modules; skip unrelated dirs). Honor stated load baseline or declare assumed load (`single-user local` vs `multi-user concurrent`); disclose unread areas.
- **Silent optional domain-doc read**: Silently check `GLOSSARY.md` (or `GLOSSARY-MAP.md` pointing to context glossaries) and `docs/adr/` (plus `src/<context>/docs/adr/`). If absent, **proceed silently** — never flag absence or suggest creating them. When present, use glossary terms in candidate names and surface ADR conflicts ONLY when concrete friction warrants reopening (`与既有决策 ADR-XXXX 冲突，但因 <具体现实摩擦> 值得重新审视`) — never list theoretical refactors forbidden by ADRs.

## 2. Six Cold Audit Probes

Inspect core flows end-to-end across six axes (applying [SKILL.md](../SKILL.md) §3 Steps 2–4 and §4):

1. **Active bugs & edge traps**: Live logic bugs, silent coercion (`null`/`""`/`false`/`[]` -> `0`/`NaN`), silent truncation, and boundary/`±1` defects.
2. **Authz, persistence & data-loss risks**: Missing server/store authz, non-atomic or fake persistence, and unintended draft/data loss.
3. **Scale & concurrency bottlenecks**: Check-then-write races, shared fixed temp filenames, `N+1` queries, async view races (incl. missing timer/listener teardown), and unbounded memory/storage growth for declared load.
4. **Risky untested logic**: Critical rules or write paths lacking falsifiable behavioral checks.
5. **Safe bloat & dead-code removal**: Dead code, unused exports, orphaned configs, obsolete dependencies — **MUST** search static imports, configs, route/module manifests, templates, test fixtures, and dynamic/string refs BEFORE calling anything safe to delete.
6. **Shallow pass-throughs, pure-function fragmentation & duplicated rules**: Catch thin wrappers, diverging copies of one shared rule, AND **pure-function fragmentation** (splitting cohesive logic into tiny pure helpers for unit tests while bugs hide in orchestration, destroying locality). Apply the **deletion test** (concentrates complexity vs pushes logic to callers), classify each deepening candidate's dependencies (`纯内存直合` / `本地替身可测（内部缝）` / `内部跨网服务（端口适配）` / `外部三方依赖（隔离 Mock）`, keeping internal test seams private from public interfaces), and **NEVER** penalize intentionally decoupled distinct policies or roles.

## 3. Mode B 4-Section Plain-Chinese Report Blueprint

（用户可见报告全篇使用平实中文，严禁暴露内部章节编号。）

1. **整体健康度裁决与体检范围**：`健康` 或 `建议优先整修`；当运行态核心链路受阻无法执行（`静态复核`）时，在模式后追加 `· 静态复核`（即 `全仓/模块独立体检模式 · 静态复核`）并**扣留无限定 `健康` 裁决**（改判 `建议优先整修`，或明确限定未验证的运行态范围，绝不给出无限定 `健康`）。标注复核模式、轮次、目标路径、新鲜内容版本指纹（按 [SKILL.md](../SKILL.md) 规范计算）、负载基线（单机本地 / 多人并发）、关注重点与核心链路概览。
2. **全局连续编号隐患单（`1, 2, 3...`，按严重度排序，最多 Top 20；略去次要项注明条数）**：沿用 `当前失效/阻塞` / `后续维护隐患` / `纯偏好` 标签与「触发或现状 → 用户/维护后果 → 一手证据 → 最小根因修法或重构方向」。
3. **瘦身与结构重构高价值机会**：
   - 可安全清理的死代码/无用配置/废依赖清单（附静态导入、配置、路由/模块清单、模板、测试夹具与动态/字符串引用排查确认，无则写无）；
   - 候选深模块重构横向对比表（纯 Markdown 表，不展开冗长接口设计，绝不生成 HTML）：
     `| 候选名称 | 推荐强度（强推荐 / 值得评估 / 探索备选） | 依赖类别 | 具体可测收益 | 改动半径 | ADR 冲突警示 |`
     收益须落到可核验变化（入口数缩减、删掉 N 层透传、Bug 局部性收敛、公共接口可测面），**禁止**“代码更整洁 / 更好维护”类空话；表后单列 1 段 **头号推荐** 综合上面最紧急的隐患与最高收益重构，说明先改哪项及因果理由。
4. **未覆盖范围与资源收尾**：列明未读/未测模块（含沙箱限制/`静态复核`）与四项平实中文收尾确认（自建 `/tmp` 临时目录清理、自启服务/端口关闭、既有预览存活、目标指纹与 Git 未变；未建/未启写无；仓内经授权写入唯一 `.md` 时仅排除该路径）；**所有 Mode B 冷体检报告（无论首轮或后续复核轮次）均对 `waa-engineering-capture`、收件箱、经验捕获及主动改仓/入库提示保持静默**（涉及 `.md` 输出时按 [md-report-protocol.md](md-report-protocol.md) 回读并回传精简回执）。
- *预填下一步命令（1 行可复制平实中文；仅在裁决为 `建议优先整修` 时附加，`健康` 且无待办时省略）*：给 1 行预填真实目标/报告路径与头号推荐的 `/waa-engineering` 整修命令（例如：`/waa-engineering 按 <项目目录或报告路径> 的头号推荐先处理：<头号推荐简述>`）；绝不附加任何经验捕获、收件箱或自动改仓提示。

*后续讨论口头提醒（绝不自动改仓）*：仅在体检后**后续讨论**中，用户以**长期架构理由**否决候选（跳过“现在没空/先不动”等临时理由）时，可口头附 1 句纯中文「若希望后续体检不再重复提出，可在体检外另行写入 `docs/adr/`（本审查技能不修改被审业务代码、配置或 `docs/adr/`）」；体检中严禁修改被审业务文件、配置、`GLOSSARY.md`/`GLOSSARY-MAP.md` 或 `docs/adr/`/`src/<context>/docs/adr/`。
