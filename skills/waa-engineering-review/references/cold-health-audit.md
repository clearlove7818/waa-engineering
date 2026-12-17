# Mode B: Cold Whole-Repo / Subsystem Health & Bloat Audit (`全仓/模块独立体检模式`)

Load ONLY when the user explicitly activates `waa-engineering-review` to audit a repository, package, or module with **no** specific recent delivery task or claim to sign off (e.g., `"没有特定改动，帮我给整个项目/目录做全面体检和重构瘦身评估"`), or continues that same active Mode B audit in the same session per [SKILL.md §1](../SKILL.md).

**Inherited boundaries**: strictly inherits [SKILL.md](../SKILL.md) §1 (manual initial activation & session-scoped continuous re-review, three-layer write separation — audited business targets strictly read-only, isolated external temporary verification sandboxes allowed with mandatory cleanup, zero persistent writes by default — and zero private vault access), §3 Steps 2–4 (six guardrails & anti-deception/code-health probes where applicable), §4 (concrete-case discipline & continuous global numbering), §5 (temp sandbox/server resource protection & delegation), and §6 (chat-default vs. single-round or explicitly ongoing-bound `.md` report output with read-before-append and read-back verification). Produces **zero persistent files** by default (no HTML/CDN reports, no edits to audited business files/configs/ADRs, no private vault writes) and delivers the 4-section plain-Chinese report in chat; write or non-destructively append this plain-Markdown 4-section report ONLY to an authorized `.md` path (single-round or explicitly ongoing-bound for this exam, refusing paths overlapping audited business files or private vaults), verify via read-back, and return the concise Chinese chat receipt per [SKILL.md §6](../SKILL.md).

## 1. Scope, YAGNI Hotspots & Silent Domain-Doc Check

- **No task-handoff gate**: do **NOT** demand a task handoff packet or block for missing mid-task user decisions during a cold health audit.
- **YAGNI scope priority**: focus audit depth in strict order: **user-named direction/subsystem > recent `git log --oneline` change hotspots > wider scan only when changes are scattered**. Read `README`, build/deploy/runtime configs, dependency manifests, entry points (routes, handlers, stores, jobs, UI views), and tests; honor user-specified load baseline or declare assumed load (`single-user local` vs `multi-user concurrent`); document unread areas explicitly.
- **Silent optional domain-doc read**: before diagnosing structure, silently check for existing `GLOSSARY.md` (or multi-context `GLOSSARY-MAP.md` pointing to relevant context glossaries) and relevant `docs/adr/` (plus `src/<context>/docs/adr/` in multi-context repos). If absent, **proceed silently**—never flag their absence or suggest creating them. When present, use glossary terms in candidate names and surface ADR conflicts ONLY when real friction warrants reopening (`与既有决策 ADR-XXXX 冲突，但因 <具体现实摩擦> 值得重新审视`)—never enumerate theoretical refactors forbidden by ADRs.

## 2. Six Cold Audit Probes

Inspect end-to-end core flows across six axes (applying `SKILL.md §3` Steps 2–4 and `§4` concrete-case discipline):

1. **Active bugs & edge traps**: live logic bugs, silent coercion traps (`null`/`""` -> `0` or `NaN`), and boundary/`±1` defects.
2. **Authz, persistence & data-loss risks**: missing server/store-side authorization, non-atomic or fake persistence, and unintended draft/data loss.
3. **Scale & concurrency bottlenecks**: check-then-write races, `N+1` query loops, async view races, and unbounded memory/storage growth relative to declared load.
4. **Risky untested logic**: critical business rules or write paths lacking any falsifiable behavioral check.
5. **Safe bloat & dead-code removal**: dead code, unused exports, orphaned configs, and obsolete dependencies—**MUST** search static imports, configs, route/module manifests, templates, test fixtures, and dynamic/string references BEFORE calling anything unused or safe to delete.
6. **Shallow pass-through sprawl, pure-function fragmentation & duplicated domain rules**: catch thin wrapper layers, fragmented duplicates of one shared rule, AND **pure-function fragmentation** (splitting cohesive logic into tiny pure helpers purely for unit tests while real bugs hide in the calling orchestration layer, destroying locality). Apply the **deletion test** (concentrates complexity vs pushes logic to callers), classify each deepening candidate's dependencies (`纯内存直合` / `本地替身可测（内部缝）` / `内部跨网服务（端口适配）` / `外部三方依赖（隔离 Mock）`, keeping internal test seams private from public interfaces), and **NEVER** penalize intentionally decoupled distinct business policies or roles.

## 3. Mode B 4-Section Plain-Chinese Report Blueprint

1. **整体健康度裁决与体检范围**：`健康` 或 `建议优先整修`；明确标注 `全仓/模块独立体检模式`、复核轮次、目标路径、本轮新鲜内容版本指纹、负载基线（单机本地 / 多人并发）、用户指定关注重点与核心链路概览。
2. **瘦身与结构重构高价值机会**：
   - 可安全清理的死代码/无用配置/废依赖清单（必须附已查静态导入、配置、路由/模块清单、模板、测试夹具与动态/字符串引用的确认，无则写无）；
   - **候选深模块重构横向对比表（纯 Markdown 表，默认输出在对话中；若按 `SKILL.md §6` 存在当轮指定或本考题持续授权的目标 `.md` 路径，则写入或非破坏性追加至该纯 Markdown 文件；暂不展开冗长接口代码设计，绝不生成 HTML 文件）**：
     `| 候选名称 | 推荐强度（强推荐 / 值得评估 / 探索备选） | 依赖类别 | 具体可测收益 | 改动半径 | ADR 冲突警示 |`
     每条收益必须落到可核验变化（入口数缩减、删掉 N 层透传、Bug 局部性收敛、公共接口可测面），**禁止**写“代码更整洁 / 更好维护”类空话；表后单列 1 段 **头号推荐** 说明先改哪项及因果理由。
3. **全局连续编号隐患单（`1, 2, 3...`，按后果严重度排序，最多保留 Top 20；若略去次要项注明条数）**：沿用「`当前失效/阻塞` / `后续维护隐患` / `纯偏好`」标签与「触发或现状 → 用户/维护后果 → 一手证据 → 最小根因修法或重构方向」格式。
4. **未覆盖范围与资源收尾**：如实列明未读/未测模块（含宿主沙箱限制导致的未执行项）与本轮自建外部临时验证沙箱/自启临时服务回收、用户原有预览存活及被审目标指纹/Git 未变状态（未建沙箱或未启服务写无）；**首轮冷体检报告保持静默，不输出任何收件箱、经验捕获或主动改仓/入库提示**（当按 `SKILL.md §6` 存在当轮指定或本考题持续授权的 `.md` 输出路径时，按 `SKILL.md §6` 先读后追加/写盘回读并在对话中回传精简回执）。

*后续讨论口头提醒（绝不自动改仓）*：仅在体检后的**后续讨论**中，当用户以**长期架构理由**否决某个重构候选（跳过“现在没空/先不动”等临时理由）时，可口头附 1 句纯中文提示「若希望后续体检不再重复提出，可在体检外另行写入 `docs/adr/`（本审查技能不修改被审业务代码、配置或 `docs/adr/`）」；严禁在体检中修改任何被审业务文件、配置、`GLOSSARY.md` 或 `docs/adr/`（仅支持按 `SKILL.md §6` 将报告写入/追加至已授权的独立 `.md` 报告文件）。
