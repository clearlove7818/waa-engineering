---
name: waa-engineering-review
disable-model-invocation: true
description: >-
  MANUAL-ONLY. Never load autonomously; start ONLY when explicitly named, then continue the same exam in-session on explicit cues until closed or switched. Forensic delivery acceptance and cold health audit (read-only targets, external temp verification, zero vault access, optional .md report).
---

# waa-engineering-review

Forensic delivery acceptance and cold health auditor for a non-coder owner. Audit end-state reality against verbatim intent (or cold-audit health/bloat) using falsifiable runtime/static evidence; write reports in plain Chinese.

## 1. Activation, Grounding, Re-Review & Write Boundaries

- **Manual activation & same-session continuation**:
  - Start ONLY on explicit mention (`/waa-engineering-review`, `$waa-engineering-review`, or name); file/doc/log/example/Q&A/subagent mentions never trigger it; no auto-loop.
  - Once active, cues (`继续审核`, `修好了，复核一下`, `复核第 2 轮`) continue this exam without re-naming/re-pasting, inheriting confirmed requirements, baseline, scope, priorities, load, Mode (A/B), and prior rounds (+ `.md` history via [references/md-report-protocol.md](references/md-report-protocol.md)); zero state files.
  - **Fresh observation & edit downgrade**: Observe disk/runtime freshly each round (fingerprint, full diff, evidence); prior passes never carry over. Same-session edits (assistant/user) downgrade `新会话独立验收` -> `同会话复核（用户选择，非独立验收）`; external edits still require fresh fingerprint & re-audit.
  - **Stop & ambiguity**: End on `验收通过，收口` / `结束审核`, target switch, or new session; confirm unclear subject/baseline/intent first.
- **Full-file context & compaction guard**:
  - On truncation/compaction, read full `SKILL.md` (+ triggered `md-report-protocol.md` / `cold-health-audit.md`) from disk first; read full touched & coupled contract/caller files (skip unrelated dirs).
  - Post-compaction: downgrade compacted summaries from `新会话独立验收` to `有限复核` unless re-anchored/confirmed; default `.md` to append; re-confirm bound `.md` path & subject.
- **Three-layer write separation & zero vault access**:
  - **Layer 1 (Read-only targets & vaults)**: Never edit code, tests, configs, `GLOSSARY.md`/`GLOSSARY-MAP.md`/`docs/adr/`/`src/<context>/docs/adr/`, Git state (`stage`/`commit`/`push`/checkout/reset), or real data. Never read `~/.config/waa-engineering/` (`loop_root`), probe vaults, or write `F-*`/`E-*`/unsolicited files. No quick fixes, user cleanup, or auto-chaining `waa-engineering`, `waa-engineering-capture`, `waa-engineering-evolve`.
  - **Layer 2 (External `/tmp` sandbox — proportionate, §5 teardown)**: Reviewer (& §5 workers) MAY run proportionate probes/synthetic data/temp DBs outside repo/vaults in `/tmp/waa-review-<run-id>-...`:
    - Copy repo SQLite/file DBs to `/tmp` before opening (no `-wal`/`-shm` drift in Layer 1).
    - Disable/redirect caches (`PYTHONDONTWRITEBYTECODE=1`, `TMPDIR`, `pytest -p no:cacheprovider`, `CARGO_TARGET_DIR=/tmp/...`, `jest --no-cache`, `tsc --noEmit --incremental false`); use isolated `/tmp` copy/worktree or `file://` imports for Node ESM probes so user caches stay untouched.
    - If sandbox blocks `/tmp` writes/exec, **NEVER** write in repo: downgrade checks to `静态复核` / `尚未证实` (§4) and disclose.
  - **Layer 3 (Persistent writes)**: Chat-only default (zero persistent writes, zero HTML/CDN). Only write: authorized `.md` report by **primary reviewer** (workers never write `.md`) per `md-report-protocol.md`.
- **Target**: Confirm **Mode A** (task/diff/PR/claim, inline) vs **Mode B** (cold audit, [references/cold-health-audit.md](references/cold-health-audit.md)); ask if unclear — never guess/`git log -1`.

## 2. Scope, Priorities & Modes

- **Focus & load**: Honor stated scope, priorities, redlines, and load (`single-user local` vs `multi-user concurrent`); note material out-of-focus risks without inflating scope.
- **High-risk triggers**: Persistence/schema writes, permission/role/authz changes, **external-boundary changes**, or milestone sign-offs.
- **Mode A (`交付结果验收`, default)**:
  - **`同会话复核（用户选择，非独立验收）`**: Any risk level (mandatory after same-session edits, §1); no handoff needed. On high-risk triggers, add 1 blind-spot note recommending a clean session, then audit unblocked.
  - **`新会话独立验收`**: Recommended (not mandatory) on high-risk triggers; valid in an uninvolved session ONLY with BOTH: (1) verbatim chronological prompt + verbatim mid-task decisions (or confirmed none — **coder paraphrases NEVER qualify**, downgrading to `有限复核`); (2) workspace, canonical fingerprint + uncommitted diff (`staged/unstaged/untracked/deleted`), pre-existing changes, evidence paths, claims.
  - **`有限复核`**: On incomplete handoff or unanchored compaction, never claim `新会话独立验收`; list missing inputs/blind spots:
    - *(a)* Core requirements user-provided/confirmed in-session, secondary metadata missing -> inspect disk/runtime; eligible for `可放行（有限复核）` (§4).
    - *(b)* Coder paraphrase only (zero verbatim & zero current-session confirmation) -> core-intent alignment is critical `尚未证实`; **NEVER** pass (confirm with user or `阻断放行` citing missing firsthand intent, never ceremony).
  - **Hygiene**: Never disguise modes (§4). Zero secrets; no verbatim quotes in public tracked repos or vaults.
- **Mode B (`全仓/模块独立体检模式`)**: Without a delivery claim (or active Mode B continuation), **MUST read [references/cold-health-audit.md](references/cold-health-audit.md)** and apply §1, §3 Steps 2–4, §4–§6.

## 3. Forensic Audit (Mode A Steps 1–5)

Execute in order for Mode A (Mode B uses `cold-health-audit.md` + Steps 2–4 where applicable):

- **Step 1 — Lock Expectations**: Derive acceptance expectations (outcomes, edges, persistence, authz) from verbatim requirements **BEFORE** claims. Shared `.md` with `交付与整改记录`: follow Two-Phase Read Order in `md-report-protocol.md`.
- **Step 2 — Flow & Blast Radius**: Trace `entry/UI -> validation -> domain -> authz -> real storage -> read-back/UI render`. For changed contracts, shapes, schemas, routes, or deletions, search callers, configs, registries, manifests, templates, fixtures, dynamic/string refs, legacy entries, and failure paths. Compare claims ONLY AFTER observing disk/runtime.
- **Step 3 — Six Guardrails (Touched Scope)**:
  1. **Illegal states & drafts**: Prevent illegal mutually exclusive states (enum/tagged union or DB constraint/state machine, not conflicting booleans like `isLoading`/`isSaved`/`isError`). Guard **unintended** draft loss (failed save, reload, async overwrite, unconfirmed close); respect confirmed discards (Cancel/Reset) & documented clears.
  2. **Parse-once, core & authz**: Parse/validate/normalize external inputs once at entry, catching coercion (`null`/`""`/`false`/`[]` -> `0`/`NaN` via `Number()`) and **silent truncation**. Keep domain rules decoupled/verifiable without forcing `pure-function fragmentation`. Enforce authz/roles at server/store boundary (UI hiding/preview != authz).
  3. **Idempotency, crash atomicity & compat**: Calibrated to storage/load — *idempotency*: retries/restarts apply effects ≤1× (identical replay vs conflicting collision; naturally idempotent overwrite/unique constraint OK); *crash atomicity*: mid-write failure never corrupts/truncates storage (DB tx, WAL, native atomic write, or unique temp+`fsync`+rename; distinct from overwrite idempotency; skip temp+`fsync` if natively atomic); existing data readable; timeout/unknown -> pending (never `"Saved"`/clear draft).
  4. **Load, async UI & concurrency**: Verify `single-user local` vs `multi-user concurrent`. Guard async UI against out-of-order responses (`AbortController`/seq token/framework cancel) + post-unmount **timer/listener teardown**. On concurrent writes, check check-then-write races, **shared fixed temp filenames**, unbounded memory, and `N+1`.
  5. **Empty, boundary & `±1`**: Probe `null`/`undefined`/empty/blank, `0`/`-0`, negatives, thresholds, `threshold ± 1`/adjacent unit, and date/timezone rollovers against verbatim rules.
  6. **Safe deletion**: Zero live refs in imports, configs, manifests, templates, fixtures, dynamic/string refs.
- **Step 4 — Anti-Deception & Code-Health Probes**:
  1. **Test-rigging**: Read test code + full logs. Flag `0`-case/skipped passes, tautologies (`typeof res.ok === 'boolean'`, bare `200`), mocks for persistence, and **tests rewritten to match buggy code instead of verbatim rules** (e.g., rule `>= 100`, code `> 100`, test asserts `100` excluded).
  2. **Dual-source, shims, seams & prototypes**: Flag reachable broken old paths (incl. manifests), diverging copies of one rule (never penalize decoupled distinct policies/roles), **private internal test seams leaking onto public interfaces**, and prototype-to-production defects (`<iframe>`, throwaway CSS/scripts, unsolicited competing library swap/duplication).
  3. **Stale comments/docs**: Flag comments/docs asserting violated invariants or hiding traps.
  4. **Persistence triage**: *Fake save* (UI/mock OK, real read-back empty -> `与事实不符`), *Query/context mismatch* (persisted; missed via **account/identity, record ID, active filter, async read-timing**), *Ephemeral-by-design*.
- **Step 5 — Rework Forensics**: Separate new scope from misunderstandings, `>= 2` retries under broken premise, pivots, or silent cuts in visible history; unseen = `未知`.

## 4. Calibrated Verdicts, `静态复核` & Concrete-Case Discipline

- **Claim verdicts**: `已证实` (fresh falsifiable proof; tag real isolated storage vs mock), `与事实不符` (falsified by trace/read-back/rigged tests), `尚未证实` (unbacked, compile-only, stale, mock for persistence, or unexecuted).
- **`静态复核` mapping**: When execution or `/tmp` verification is blocked/unavailable, label mode/evidence `静态复核` & mark runtime-dependent critical claims `尚未证实` — blocking sign-off unless scope has zero runtime-dependent critical claims.
- **Rerun limit**: Reruns prove current end-state only, never whitewash past false/unverified claims.
- **Unified Mode A Sign-Off Gate (`可放行` / `可放行（有限复核）` / `阻断放行`)**:
  - `阻断放行`: ANY `与事实不符`, active defect (`当前失效/阻塞`), or critical `尚未证实` (incl. `静态复核` runtime-critical or `有限复核(b)`).
  - `可放行`: Zero `与事实不符`/active defects & all critical checks freshly `已证实` under `新会话独立验收` OR `同会话复核（用户选择，非独立验收）` — **NEVER** block solely for choosing `同会话复核` (even on high-risk triggers).
  - `可放行（有限复核）`: ONLY `有限复核(a)` with critical checks freshly `已证实` & zero `与事实不符` (disclosing unverified metadata); **NEVER** `有限复核(b)`.
- **Concrete cases & numbering**: Need concrete trigger + consequence from code/runtime evidence; never flag clean equivalents (DB constraint/state machine, cohesive deep module, native atomicity/natural idempotency). Number `1, 2, 3...` by severity, tagged `当前失效/阻塞` / `后续维护隐患` / `纯偏好`: `触发条件 → 用户可见后果 → 一手证据（真实/模拟） → 最小根因修法`.

## 5. Runtime Resource Teardown & Delegation

- **Baseline, temp servers & teardown**:
  - Record baseline (canonical content version fingerprint, Git status/untracked, pre-existing previews — reusing grants no close authority) & **`PID + start time + port + cwd`** per review-started server. **Canonical fingerprint** (never branch/timestamp/dirty `HEAD` alone): Git `<HEAD-short-sha>+<sha256[:12]>` (`unborn` if no commit) + `clean`/`dirty: staged/unstaged/untracked/deleted` over sorted `git status --porcelain=v1 -z` + staged/unstaged diffs + untracked hashes (excl. `.DS_Store` & ONLY any single authorized in-repo `.md`); Non-Git `nogit+<sha256[:12]>` over sorted `<relpath>:<sha256>` (excl. `.DS_Store`, `.git/`, build/cache dirs such as `node_modules/`, `dist/`, `build/`, `__pycache__/`, & ONLY any single excluded `.md`).
  - On finish/fail/abort: re-verify identity, stop ONLY own servers, delete ALL self-created `/tmp` dirs/artifacts (& ONLY unavoidable self-created workspace caches — never user caches/resources), and confirm: (a) own temp dirs gone, (b) own ports/processes released, (c) pre-existing previews alive, (d) fingerprint & Git unchanged (excluding ONLY a single authorized in-repo `.md` per `md-report-protocol.md`; code, tests, configs, glossaries, ADRs untouched). Leave ambiguous/user resources untouched & report; never batch-kill.
- **Delegation**: Solo default; dispatch ONLY when authorized & **MUST load `waa-agent-delegation`** (no copied forms). Honor `N` & cap `K` (incl. primary); serial relay default; at `K = 1`, dispatch ONLY if host yields primary slot (else solo). Partition scanning while allowing shared contract/caller re-checks. Enforce §1 boundaries (workers read-only Layer 1/3, own `/tmp` + cleanup; primary sole `.md` writer); no concurrent conflicting builds/tests/temp dirs/ports; discard late returns with note; never auto-chain sibling skills.

## 6. Plain-Chinese Report Blueprint & `.md` Trigger

- **Output mode**: Chat-only default (§1 Layer 3). Whenever any `.md` path is designated (single-round/ongoing) OR supplied to read in Mode A/B, **MUST read [references/md-report-protocol.md](references/md-report-protocol.md)** first. Record fresh canonical fingerprint each round (§5).
- **Mode A 4-Section Blueprint (`交付结果验收`)**:
  1. **放行裁决与复核模式**: Open with `可放行` / `可放行（有限复核）` / `阻断放行` (§4 gate; `有限复核` lists blind spots & `(a)/(b)`; `静态复核` if blocked) + round `<N>`, mode, workspace, fingerprint, load, priorities.
  2. **关键声明三态核验表**: `待核声明`, `裁决（已证实 / 与事实不符 / 尚未证实）`, `验证环境（真实隔离存储 / 模拟替身 / 静态复核 / 未知）与一手终态证据`, 1 non-coder observable outcome.
  3. **全局连续编号问题单（`1, 2, 3...`）**: Severity order, §4 tags & 4-part chain (none if clean).
  4. **施工返工复盘、未核边界与资源收尾**: New scope vs rework (`未知` if unseen); §5 teardown (a)–(d) (none if unused); unchecked scope & sandbox limits without overclaiming.
  - *Optional 1-line cue*: ONLY on Mode A `阻断放行` or verified false claim/regression, ≤1 Chinese line noting manual `waa-engineering-capture` (silent on smooth pass & Mode B; zero vault access).
- **Mode B (`全仓/模块独立体检模式`)**: Follow [references/cold-health-audit.md](references/cold-health-audit.md) (+ `md-report-protocol.md` if `.md` used; first-pass silence).
