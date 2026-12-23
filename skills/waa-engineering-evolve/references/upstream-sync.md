# Evolve Reference: One-Sentence Upstream Skill Sync (`一句话上游升级闭环`)

Load ONLY for **Route B (Upstream Skill Sync)** when the user's current message explicitly invokes `waa-engineering-evolve` and mentions an upstream skill or repository update (e.g., `"/waa-engineering-evolve 上游 improve-codebase-architecture 有更新"`, `"核对上游 ub-mode"`).

**Zero private-vault prerequisite**: Route B does **NOT** require `~/.config/waa-engineering/loop_root` or pending cards in `01-待复盘/` (never run `vault-*` commands in Route B when unbound/abnormal). Across all six absent/abnormal states of `~/.config/waa-engineering/loop_root` or the vault (`unbound`, `empty`, `malformed`, `broken-target`, `unreadable`, `sandbox-blocked`), **silently skip** optional local vault deduplication and proceed smoothly—**NEVER** emit `无法读取` or `空库` errors and **NEVER** prompt the user for `~/.config` directory access in Route B (optionally cross-check `01-待复盘/` for overlapping gaps ONLY when already validly bound and readable under current permissions). Never modify live skills, repository docs, installed copies, or vault records before explicit user approval at State 3.

## 1. Five-State Closed-Loop Protocol (`State 0 -> State 4`)

### State 0 — Direct Route B Entry
- Confirm the user's current message explicitly invoked `waa-engineering-evolve` and named an upstream skill, repository, or sync check.
- Load this file as the sole active Route B **workflow** reference (do not load or execute retrospective, archiving, bootstrap, or replay workflows during read-only evaluation; reading a `§2.1a`-mapped local reference section strictly as **read-only target data** per State 1 #3 to check pointers/wording does not execute that route or grant vault/write access).

### State 1 — Read-Only Discovery, Diff & Provenance Gate (Zero Fabrication)
1. **Check §2.1 Verified Baselines & §2.2 Revisit Ledger**:
   - Resolve the requested component through §2.1a. For a repository request include all its tracked components. Compare each against its own verified §2.1 SHA, including shared inputs, renames, deletions and licensing changes. Check §2.2 revisit triggers. Distinguish new components from unrelated changes. Never infer adoption from a shared repository name.
   - If unregistered (e.g., a newly named local skill or repository), record its baseline as `未登记` and inspect the local copy or authorized repo metadata.
2. **Provenance integrity floor**:
   - Invoking Route B with a named upstream update in the current message already authorizes **read-only** remote upstream inspection where host network/sandbox allows: verify actual repository URL, branch, exact Commit SHA, commit timestamp (UTC), and license text directly.
   - If online lookup is unavailable or denied by host network/sandbox **AND a local upstream snapshot or user-pasted diff is available**, **never fabricate a SHA or guess a license**—label the diff explicitly as `本地快照比对（远端精确 SHA 与开源协议未在线核验）` and include "1-time read-only online SHA/license verification" in State 3's approval checklist.
   - **Offline / zero-input halt branch**: if **BOTH** online remote query is unavailable/denied **AND** no local upstream snapshot or user-pasted diff/changelog is available, **STOP immediately** with zero writes and report **`无法获取上游差异，严禁凭记忆补编`** (never invent upstream changes, Commit SHAs, or license terms from memory), giving three concrete recovery options: (a) authorize a 1-time read-only online query / lift host network block, (b) provide a local upstream snapshot path, or (c) paste the upstream diff or changelog directly. When helpful to frame that decision, you MAY still list already-registered local `§2.1`/`§2.1a` baselines and `§2.2`/`§2.3` boundaries marked `待核实` (strictly from local files, never inferring any remote delta, SHA, or license change).
3. **Behavioral diff**:
   - Read the matching `§2.1a` owner/consumer sections strictly as read-only data, without invoking sibling skills or executing other routes; follow changed guarantees to affected consumers only.
   - Check each live local rule against both upstream revisions and apply [SKILL.md §4](../SKILL.md) to any proposed cut.
   - Populate the 7-column rubric precisely: source path + observable delta in column 3, owner file + heading + affected consumers in column 5, and positive/negative probes + load delta in column 7.
   - If unchanged, report scope and evidence with `本轮不改`.
   - Treat any missing target, ambiguous alias, incomplete diff, or conflicting pin as `待核实` (never `已有覆盖`); resolve by tracing the behavior in authorized sources or report the gap explicitly.
4. **Optional local overlap dedup**: ONLY if `~/.config/waa-engineering/loop_root` is already validly bound and readable under current permissions, check `01-待复盘/` for local `F-*` cards pointing to the same underlying gap and merge overlapping items into one unified case (never double-count urgency). Across all six absent/abnormal vault states listed in the header above, **silently skip** local vault dedup—never emit `无法读取` or `空库` and never prompt for `~/.config` access.

### State 2 — Essence vs. Slop Extraction (4-Question Value Rubric)

Evaluate every substantive upstream delta against all four questions—guided by the principle **"rules guard the non-negotiable floor and guide the model's upper bound; never shackle model capability with brittle boilerplate, client hooks, or third-party scripts"**:

| Step | Core Question | Pass Bar & Anti-Bias Guard |
|---|---|---|
| **Q1 剥壳看内核** | Strip away upstream packaging/slop (auto-subagents, external CDNs, hardcoded cross-skill calls, unasked repo writes, upstream CLIs, client lifecycle hooks, third-party deps, background loops): does the underlying methodology solve a **real, recurring engineering failure mode**? | Never reject genuine methodology merely because upstream implementation is messy or because our last release was recent (anti-conservative-miss). |
| **Q2 载体选最轻** | What is the lightest vehicle that preserves full value? Prefer `delete redundancy (subject to SKILL.md §4 violation-rejected + valid-case proof before deleting any claim) / improve routing > 1 concise guiding rule > on-demand reference module > new file` (reserve deterministic stdlib logic in `scripts/waa_guard.py` strictly for mechanical invariants like hashes, locks, and atomic I/O—never subjective judgment). | Never codify a permanent template file for formats modern models generate cleanly on demand; keep rules lean so they guide upper-bound judgment instead of micromanaging (anti-bloat). |
| **Q3 正反例与冲突** | Does the adapted rule stay zero-regression on daily fast paths (`最小止血`, static typo guard, solo `N = 0`, Mode A vs Mode B isolation, autonomous internal technical decisions)? | Reject or add an explicit boundary guardrail whenever an upstream rule creates false friction or conflicts with existing contracts. |
| **Q4 红线与合规** | Does it preserve all suite invariants (§2.3 reefs), keep frontmatter lean, and satisfy upstream license/attribution requirements? | Any redline breach or missing license/SHA check must be resolved or gated before editing. |

Classify every substantive delta in this **7-Column Evaluation Rubric** using one of 6 verdicts (`采纳适配` / `降级留原则` / `已有覆盖` / `暂缓观察` / `坚决舍弃` / `待核实`):

| 上次核实基线 | 本次核实提交 | 来源路径 + 行为变化（精华内核 vs 剥离糟粕） | 解决的实见问题 / 高频盲区 | 目标模块（归属文件 + 章节 + 受影响使用方） | 处置 | 正反例探针、加载增量、代价与重看条件 |
|---|---|---|---|---|---|---|
| `<baseline-sha 或 未登记>` | `<new-sha 或 本地快照>` | `<upstream path + observable essence vs discarded slop>` | `<F-* ID / 真实盲区 / 暂无>` | `<owner file + heading + affected consumers / 无>` | `<六选一>` | `<positive/negative probes + load/byte delta + cost + exact revisit trigger>` |

### State 3 — Decision Brief & Mandatory HARD STOP (`⏸ 等待用户拍板`)
Present a concise, plain-Chinese decision brief for a non-developer owner:
1. **上游更新摘要与溯源状态**：上游名称、基线 SHA vs 本次版本（或标明本地快照未在线核验）、协议状态与实质变化概览；
2. **逐项精华/糟粕拆解与 7 列裁决表**；
3. **唯一推荐适配蓝图**（绝不甩模糊 A/B/C 菜单让用户猜）：给出 1 套主推方案，写清精确目标文件、预计字节与常驻影响、零回退护栏，以及主推方案最可能错在哪里的**最强反驳点**；
4. **待拍板清单与预填下一步**：① 是否按主推方案落地（或单条覆写）；② 若缺远端 SHA/协议，是否放行 1 次只读在线核验；③ 是否授权进入 State 4 执行、验证与台账同步。末尾附 1–2 行带真实上游/目标名的预填纯中文回复（本会话未压缩可直接回复，如 `按主推方案执行 <上游名> 适配与台账同步` 或 `同意，先只做在线 SHA 与协议核验`；严格宿主/跨回合可加 `/waa-engineering-evolve` / `$waa-engineering-evolve` 前缀）。

**HARD STOP**: end the turn with **ZERO writes** to skills, repository docs, installed copies, or the private vault. Proposing a plan never grants write authorization.

### State 4 — Authorized Execution, Verification & Bookkeeping Sync
Proceed ONLY after explicit user approval in a subsequent turn (in the same **uncompacted** session paused at State 3, a direct plain-Chinese approval like `"按主推方案执行"` or `"同意，执行吧"` executes that exact bounded proposal without re-typing `/waa-engineering-evolve`; after `/compact`, re-confirm explicit current-turn authorization before writing per [SKILL.md §1](../SKILL.md)):
1. If remote SHA/license verification was pending, run the authorized read-only check first (never fabricate).
2. Recheck approved source SHA, license, local owner text and scope. If they drifted, return to State 3 with the changed evidence before writing. Execute only the approved adaptation (or author an isolated candidate per [candidate-replay.md](candidate-replay.md) when requested).
3. Run proportionate isolated verification / replay (per [candidate-replay.md](candidate-replay.md), honoring user-chosen same-session vs clean-session review mode and never impersonating an uninvolved reviewer).
4. **Synchronized bookkeeping (ONLY after passing positive and negative probes — past violation rejected + valid case accepted)**:
   - Sync approved records together; split a shared `§2.1` row before advancing a subset and keep every untouched component at its prior SHA.
   - For mixed or incomplete decisions within one component, retain the earlier comparison point until all deltas are accounted for.
   - Update `§2.1a` owners on moves, `§2.2` decisions, and `THIRD_PARTY_NOTICES.md` for adopted sources; sync `README.md` (`#baseline` and latest entry) and `docs/使用教程.md` for behavior changes.
   - Verify every affected mapping resolves and attribution matches; flag partial writes and withhold advancement on failure.
   - Use [vault-archiving.md](vault-archiving.md) for optional `03-演进记录/E-*` ONLY with a bound vault and explicit recording authority.
5. Report truthful execution receipt (actual changed files, byte deltas, verification evidence, review mode label, and whether syncing external installs or `git commit/push` awaits separate authorization).

## 2. Verified Upstream Baselines, Revisit Ledger & Architectural Reefs

### 2.1 Verified Upstream Baselines

| Upstream Repository | Branch | Verified Commit SHA | Commit Timestamp (UTC) | License | Adopted Core Practices |
|---|---|---|---|---|---|
| `unclebob/ub-mode` (`https://github.com/unclebob/ub-mode`) | `master` | `3da62bf3fcfd2034de41f30d920d2739e566171f` | `2026-11-02T15:08:29Z` | MIT (`Copyright (c) 2026 Robert C. Martin`) | Reproduce -> make work -> clean structure; 2-strike premise stop; pre/post-refactor behavior proof; data shape/single state enum, boundary parse-once + pure core, idempotent writes/retries |
| `DietrichGebert/ponytail` (`https://github.com/DietrichGebert/ponytail`) | default | `5cc61361772831d090f2f4c37129580d3be692ff` | `2026-12-13T04:58:39Z` | MIT (`Copyright (c) 2026 DietrichGebert`) | Delete broken complexity first; reuse existing/native code; smallest root-cause fix; data-flow caller/failure/legacy audit; severity by consequence; load/concurrency/N+1, boundary/`±1`, config/fixture/dynamic-ref search |
| `mattpocock/skills` (`https://github.com/mattpocock/skills`) | `main` | `0cf239c83ccd814b53e8d526dd7bef0e9a49aca3` | `2026-12-16T08:07:20Z` | MIT (`Copyright (c) 2026 Matt Pocock`) | From `improve-codebase-architecture`, `codebase-design`, and `setup-matt-pocock-skills` (`domain.md`): YAGNI hotspot priority; silent single/multi-context `GLOSSARY`/`docs/adr/` read & friction-gated ADR conflict surfacing; pure-function fragmentation anti-pattern; zero-subagent single-Agent Design It Twice (autonomous on pure technical choices); 4-category dependency deepening & private internal test seams; Mode B 3-tier Chinese strength, concrete-win & deferred-interface Markdown comparison table; read-only verbal ADR/glossary reminders |
| `cursor/plugins` (`https://github.com/cursor/plugins`) | `main` | `6ddd43568b1b1629fa4a51a7e834324e8fae88eb` | `2026-12-18T06:32:06Z` | `pstack/LICENSE` MIT (`Copyright (c) 2026 Lauren Tan`) | `correct`, `no-prose` |

### 2.1a Component impact index

Match the exact component name or repo-scoped path (`owner/repo:path`) in its upstream repository. Local targets are relative to `skills/`. A bare `SKILL.md` denotes `waa-engineering/SKILL.md`. Locate the heading by meaning if its number changes and flag stale pointers. These are maintenance pointers, never runtime dependencies.

| Upstream component | Behavior | Local owner → check also | Required contrast |
|---|---|---|---|
| `unclebob/ub-mode:SKILL.md` | premise and reproduction | `SKILL.md` §4 Execution Loop → §5 | two failed fixes with the same assumption vs two separate incidents |
| `unclebob/ub-mode:SKILL.md` | state, parsing, retries | `SKILL.md` §3 guards 1–3 → `waa-engineering-review/SKILL.md` Step 3, `waa-engineering-review/references/cold-health-audit.md` §2, and `waa-engineering/references/review-checklist.md` | replay vs conflicting payload |
| `DietrichGebert/ponytail:skills/ponytail/` | smallest fix and reuse | `SKILL.md` §2 and §4 → `waa-engineering-review/SKILL.md` Step 4 and `waa-engineering/references/review-checklist.md` | shared rule vs separate policies |
| `DietrichGebert/ponytail:skills/ponytail-review/` | evidence and severity | `waa-engineering-review/SKILL.md` Steps 2–4 and §4 → `waa-engineering/references/review-checklist.md` | real read-back vs fake save |
| `DietrichGebert/ponytail:skills/ponytail-audit/` | load, boundaries, deletion | `SKILL.md` §3 guards 4–6 → `waa-engineering-review/SKILL.md` Step 3, `waa-engineering-review/references/cold-health-audit.md` §2, and `waa-engineering/references/review-checklist.md` | orphan vs dynamic caller |
| `mattpocock/skills:skills/engineering/codebase-design/` | seams and cohesion | `waa-engineering/references/structural-refactor.md` §2–3 → `SKILL.md` §2, `SKILL.md` §3 G2, `waa-engineering-review/SKILL.md` §3–§4, `waa-engineering-review/references/cold-health-audit.md` §2 Probe 6, and `waa-engineering/references/review-checklist.md` | useful seam vs pass-through |
| `mattpocock/skills:skills/engineering/improve-codebase-architecture/` | alternative designs and audit | `waa-engineering/references/structural-refactor.md` §4 → `waa-engineering-review/references/cold-health-audit.md` §1–3 | deep change vs minimal fix |
| `mattpocock/skills:skills/engineering/setup-matt-pocock-skills/domain.md` | domain docs | `waa-engineering/references/structural-refactor.md` §1 → `SKILL.md` §7.5, `waa-engineering-review/references/cold-health-audit.md` §1 and §3, and `waa-engineering/references/review-checklist.md` | present vs absent glossary |
| `cursor/plugins:pstack/skills/correct/SKILL.md` | recurrence | `SKILL.md` §4 Recurrence → §5 and `waa-engineering-evolve/references/vault-retrospective.md` | distinct incidents vs duplicate accounts |
| `cursor/plugins:pstack/skills/no-prose/SKILL.md` | claim removal | `waa-engineering-evolve/SKILL.md` §4 → State 2 here | enforced duplicate vs rarely used permission |

One §2.1 row covers all indexed components of that repo until split. After a split list exact component paths in each corresponding practices cell. Use the same scope in notices. Resolve historical file locations at both commits before narrowing the diff. Unindexed components start at `未登记`; trace their behavior before adding a row on verified adoption. Specifically, while interface-surface testing in `waa-engineering/SKILL.md` §5 already reflects anti-refactor testing principles, the upstream `mattpocock/skills` `tdd` component itself remains `未登记` pending a formal diff and pin. When editing local rules, reverse-check the affected owners for other upstream influences without advancing unrelated pins.

### 2.2 Rejected & Deferred Upstream Revisit Ledger (`已否决与暂缓重看台账`)

| Upstream Item | Verdict | Core Reason | Revisit Trigger |
|---|---|---|---|
| `correct` automatic commits and instruction edits | `坚决舍弃` | Recurrence grants no write authority | Permanent |
| `no-prose` automatic deletion, mandatory external judges and fixed experiment counts | `坚决舍弃` | Scope, privacy and safety take precedence over scores | Permanent. Consider a bounded comparison separately when authorized |
| `mattpocock/skills` · `HTML-REPORT.md` 离线/外网 CDN 架构 HTML 报告 | `坚决舍弃` | External Tailwind/Mermaid CDNs break offline; unsolicited HTML report generation violates `Review`'s zero-persistent-write default and plain-Markdown-only report boundary (ephemeral external `/tmp` sandboxes are for self-cleaned verification only, and the sole persistent file write is an authorized plain `.md` report — single-round or explicitly ongoing-bound); multi-candidate comparison dimensions already folded cleanly into Mode B Markdown table (`cold-health-audit.md`) | Only if the user later explicitly requests a recurring browser-side visual card dashboard |
| `mattpocock/skills` · 自动派发探索及 `3+` 并行 `design-it-twice` 子代理 | `坚决舍弃` | Violates `NO_SUBAGENT_USE` and `N/K` (especially `K = 1`) concurrency safety floors | Permanent unless global user delegation floor changes |
| `mattpocock/skills` · 硬编码跨技能串调（`codebase-design`/`grilling`/`domain-modeling`）、行内自动改写 `GLOSSARY.md`/`docs/adr/` 与强制英文术语禁用表 | `坚决舍弃` | Breaks 4-skill standalone installability, `Review` strict business-target read-only boundary, and non-developer Chinese readability | Permanent |
| `unclebob/ub-mode` & `DietrichGebert/ponytail` · Upstream CLIs, scripts, hooks, background loops | `坚决舍弃` | Violates Reef #4 (upstream CLIs, client lifecycle hooks, third-party deps, and background loops remain permanently rejected; only the single byte-identical stdlib `scripts/waa_guard.py` deterministic guard is permitted in `skills/`) | Permanent |

### 2.3 Suite-Specific Architectural Reefs (`本仓不可碰暗礁`)

1. **Four-skill standalone installability & exact discovery**: each `skills/waa-engineering*/` folder must work standalone with zero sibling-skill dependencies; `skills/` must contain **exact 4 `SKILL.md`** files (1 auto-invocable core skill `waa-engineering` + 3 manual-only skills; `assets/loop-template/` must stay zero-`SKILL.md`).
2. **Zero private-vault contamination**: `waa-engineering` and `waa-engineering-review` must maintain strictly `0` reads/writes to `~/.config/waa-engineering/` or any private vault.
3. **Triple manual locks & Codex metadata boundary**: `Review`, `Capture`, and `Evolve` must preserve `disable-model-invocation: true`, `agents/openai.yaml` (`allow_implicit_invocation: false`), and `MANUAL-ONLY.` prefix verbatim; `waa-engineering` carries Codex `agents/openai.yaml` **without** `allow_implicit_invocation: false` so the core engineering skill stays auto-invocable.
4. **Zero client hooks, third-party dependencies, external CDNs, compiled binaries, or background loops in `skills/` payloads**: distributed skills consist strictly of standalone Markdown/YAML instructions paired solely with the single byte-identical, zero-dependency Python 3 stdlib deterministic guard `scripts/waa_guard.py` (`sys.dont_write_bytecode = True`, on-demand CLI invocation only, physical caller-skill vault role lock, graceful fallback when shell/Python is unavailable); upstream CLIs, client lifecycle hooks, external CDNs, and background loops remain permanently rejected.
5. **User-chosen review mode & anti-impersonation**: never re-introduce mandatory clean-session hard blocks, and never impersonate an uninvolved independent reviewer or disguise same-session review as `新会话独立验收`.
