---
name: waa-engineering-review
disable-model-invocation: true
description: >-
  MANUAL-ONLY. Never load autonomously; start ONLY when explicitly named, then continue the same exam in-session on explicit cues until closed or switched. Forensic delivery acceptance and cold health audit (read-only targets, external temp verification, zero vault access, optional .md report).
---

# waa-engineering-review

Audit delivery end-state against verbatim intent (or cold-audit health/bloat) for a non-coder owner using falsifiable evidence; report in plain Chinese.

## 1. Activation, Grounding & Write Boundaries

- **Manual activation & same-session continuation**:
  - Start ONLY when explicitly named (`/waa-engineering-review`, `$waa-engineering-review`, or name); doc/log/example/Q&A/subagent mentions never trigger; no auto-loop.
  - Cues (`继续审核`, `修好了，复核一下`, `复核第 2 轮`) continue in-session without re-pasting, inheriting confirmed intent, baseline, scope, priorities, load, Mode (A/B), prior rounds, & `.md` history; zero state files.
  - **Fresh observation & edit downgrade**: Re-observe disk/runtime each round (fingerprint, diff, evidence); prior passes never carry over. Same-session edits downgrade `新会话独立验收` -> `同会话复核（用户选择，非独立验收）`; external edits require fresh re-audit.
  - **Stop & ambiguity**: End on `验收通过，收口` / `结束审核`, target switch, or new session; confirm unclear subject/baseline/intent first.
- **Upfront `.md` router**: Whenever any `.md` path is supplied to read, write, or bind in Mode A/B, **MUST read [references/md-report-protocol.md](references/md-report-protocol.md) BEFORE reading or writing that `.md` file**.
- **Full-file context & compaction guard**:
  - On truncation/compaction, re-read full `SKILL.md` (+ triggered refs) first; read full touched & coupled contract/caller files (skip unrelated dirs).
  - **Post-compaction**: Downgrade compacted summaries in **both** `新会话独立验收` & `同会话复核` (`-> 有限复核(b)` if core requirements/mid-task decisions are unanchored & unconfirmed in-turn; §2); default `.md` to append; re-confirm bound `.md` path, subject, & write-authorization scope (single-round vs ongoing).
- **Three-layer write separation & zero vault access**:
  - **Layer 1 (Read-only targets & vaults)**: Never edit code, tests, configs, `GLOSSARY.md`/`GLOSSARY-MAP.md`/`docs/adr/`/`src/<context>/docs/adr/`, Git state (`stage/commit/push/checkout/reset`), or real data. Never read `~/.config/waa-engineering/` (`loop_root`), probe vaults, or write `F-*`/`E-*`/unsolicited files. No quick fixes, user cleanup, or auto-chaining `waa-engineering`, `waa-engineering-capture`, `waa-engineering-evolve`.
  - **Layer 2 (`/tmp` sandbox, §5 teardown)**: Reviewer/workers MAY run proportionate probes, synthetic data, & temp DBs in `/tmp/waa-review-<run-id>-...`:
    - Copy repo SQLite/file DBs to `/tmp` first (no `-wal`/`-shm` drift in Layer 1).
    - Redirect caches (`PYTHONDONTWRITEBYTECODE=1`, `TMPDIR`, `pytest -p no:cacheprovider`, `CARGO_TARGET_DIR=/tmp/...`, `jest --no-cache`, `tsc --noEmit --incremental false`); use isolated `/tmp` directory copy (preserving uncommitted working-tree files, excluding `.git`) or read-only `file://` imports for Node ESM probes — **NEVER `git worktree add`**.
    - If `/tmp` is blocked, **NEVER** write in repo: downgrade to `静态复核` / `尚未证实` (§4) & disclose.
  - **Layer 3 (Persistent writes)**: Chat-only default (no HTML/CDN/files). Only authorized `.md` by **primary** (workers never write `.md`) per `md-report-protocol.md`.
- **Target**: Confirm **Mode A** (task/diff/PR/claim, inline) vs **Mode B** (cold audit, [references/cold-health-audit.md](references/cold-health-audit.md)); ask if unclear — never guess/`git log -1`.

## 2. Scope, Priorities & Modes

- **Focus & load**: Honor stated scope, priorities, redlines, & load (`single-user local` vs `multi-user concurrent`); note material out-of-focus risks without inflating scope.
- **High-risk triggers**: Persistence/schema writes, permission/role/authz changes, **external-boundary changes**, milestone sign-offs.
- **Mode A (`交付结果验收`, default)**:
  - **`同会话复核（用户选择，非独立验收）`**: Any risk (mandatory after same-session edits, §1); no handoff needed. On high-risk triggers, note the clean-session recommendation once, then audit unblocked.
  - **`新会话独立验收`**: Optional on high-risk triggers; valid in an uninvolved session ONLY with BOTH: (1) verbatim chronological prompt + verbatim mid-task decisions (or confirmed none — **coder paraphrases NEVER qualify**, `-> 有限复核(b)`); (2) workspace, canonical fingerprint + uncommitted diff state (`staged/unstaged/untracked/deleted`), pre-existing changes, evidence paths, claims.
  - **`有限复核`**: On incomplete handoff or unanchored compaction (either mode), never claim `新会话独立验收` or uncompacted `同会话复核`; list blind spots:
    - *(a)* Core intent & material mid-task decisions user-provided/confirmed in-turn (or uncompacted verbatim), secondary metadata missing -> inspect live state; eligible for `可放行（有限复核）` (§4).
    - *(b)* **Any unanchored/unconfirmed core intent** (coder paraphrase only, unanchored post-compaction summary without current-turn confirmation, or missing/unconfirmed mid-task decisions altering expectations) -> core intent is critical `尚未证实`; **NEVER** pass (`阻断放行` citing missing firsthand intent, never ceremony, or confirm firsthand with user).
  - **Hygiene**: Never disguise modes (§4). Zero secrets; never write verbatim quotes into any file (tracked/untracked) in a public repo (condense to neutral requirements) or private vault (forbidden).
- **Mode B (`全仓/模块独立体检模式`)**: No delivery claim (or Mode B continuation) -> **MUST read [references/cold-health-audit.md](references/cold-health-audit.md)** & apply §1, §3 Steps 2–4, §4–§6.

## 3. Forensic Audit (Mode A Steps 1–5)

Run in order (Mode B: `cold-health-audit.md` + Steps 2–4):

- **Step 1 — Lock Expectations**: Derive expectations (outcomes, edges, persistence, authz) from verbatim requirements **BEFORE** claims. Apply Two-Phase Read Order (`md-report-protocol.md`) to **any** existing `.md` report before Step 1/2.
- **Step 2 — Flow & Blast Radius**: Trace `entry/UI -> validation -> domain -> authz -> real storage -> read-back/UI render`. For changed contracts/shapes/schemas/routes/deletions, check callers, configs, registries, manifests, templates, fixtures, dynamic/string refs, legacy paths, failure paths; compare claims ONLY AFTER live observation.
- **Step 3 — Six Guardrails (Touched Scope)**:
  1. **Illegal states & drafts**: Forbid illegal states (enum/tagged union/DB constraint/state machine, not conflicting booleans like `isLoading`/`isSaved`/`isError`). Guard **unintended** draft loss (failed save, reload, async overwrite, unconfirmed close); respect confirmed Cancel/Reset & documented clears.
  2. **Parse-once, core & authz**: Parse/validate external inputs once at entry; catch coercion (`null`/`""`/`false`/`[]` -> `0`/`NaN` via `Number()`) & **silent truncation**. Keep domain rules decoupled/verifiable without forcing `pure-function fragmentation`. Enforce authz at server/store boundary (UI hiding != authz).
  3. **Idempotency, crash atomicity & compat**: Per storage/load — *idempotency*: retries/restarts apply ≤1× (replay vs collision; natural overwrite/unique constraint OK); *crash atomicity*: mid-write crash never corrupts/truncates (DB tx, WAL, native atomic write, or same-directory unique temp + `fsync` + atomic rename; distinct from idempotency; skip temp+`fsync` if natively atomic); existing data readable; timeout/unknown -> pending (never `"Saved"`/clear draft).
  4. **Load, async UI & concurrency**: Match declared load. Guard async UI against out-of-order responses (`AbortController`/seq token/cancel) + post-unmount **timer/listener teardown**. On concurrent writes, check check-then-write races, **shared fixed temp filenames**, unbounded memory, `N+1`.
  5. **Empty, boundary & `±1`**: Probe `null`/`undefined`/empty/blank, `0`/`-0`, negatives, thresholds, `threshold ± 1`/adjacent unit, date/timezone rollovers against verbatim rules.
  6. **Safe deletion**: Zero live refs in imports, configs, manifests, templates, fixtures, dynamic/string refs.
- **Step 4 — Anti-Deception & Code-Health Probes**:
  1. **Test-rigging**: Read test code + full logs. Flag `0`-case/skipped passes, tautologies (`typeof res.ok === 'boolean'`, bare `200`), persistence mocks, & **tests rewritten to match buggy code vs verbatim rules** (e.g., rule `>= 100`, code `> 100`, test expects `100` excluded).
  2. **Dual-source, seams & prototypes**: Flag reachable broken old paths (incl. manifests), diverging copies of one rule (not distinct policies/roles), **private test seams leaking onto public interfaces**, & prototype-to-prod defects (`<iframe>`, throwaway CSS/scripts, unsolicited library swap/duplication).
  3. **Stale comments/docs**: Flag comments/docs asserting violated invariants or hiding traps.
  4. **Persistence triage**: *Fake save* (UI/mock OK, real read-back empty -> `与事实不符`), *Query/context mismatch* (persisted; check **account/identity, record ID, active filter, async read-timing** before ruling — report query/filter/timing bug, not disk failure), *Ephemeral-by-design* (UI state never promised to persist -> not data loss).
- **Step 5 — Rework Forensics**: Separate new scope from misunderstandings, `>= 2` retries under broken premise, pivots, or silent cuts in visible history; unseen = `未知`.

## 4. Verdicts, `静态复核` & Concrete Cases

- **Claim verdicts**: `已证实` (fresh falsifiable proof; tag isolated real storage vs mock), `与事实不符` (falsified by trace/read-back/rigged test), `尚未证实` (unbacked, compile-only, stale, persistence mock, or unexecuted).
- **`静态复核` mapping**: When execution/`/tmp` is blocked, append orthogonal suffix `· 静态复核` to `<复核模式>` (e.g., `同会话复核（用户选择，非独立验收）· 静态复核`), include `静态复核` in verification-environment tags, & mark runtime-critical claims `尚未证实` — blocking unqualified Mode A `可放行` (unless zero runtime-critical paths) AND unqualified Mode B `健康` (`建议优先整修` or qualified scope per `cold-health-audit.md`).
- **Rerun limit**: Reruns prove current state only, never whitewash prior false/unverified claims.
- **Mode A Sign-Off Gate**:
  - `阻断放行`: ANY `与事实不符`, `当前失效/阻塞`, or critical `尚未证实` (incl. `静态复核` runtime-critical or `有限复核(b)`).
  - `可放行`: Zero `与事实不符`/active defects & all critical checks freshly `已证实` under `新会话独立验收` or `同会话复核（用户选择，非独立验收）` — **NEVER** block solely for `同会话复核` (incl. high-risk).
  - `可放行（有限复核）`: ONLY `有限复核(a)` with critical checks freshly `已证实` & zero `与事实不符` (disclosing missing metadata); **NEVER** `有限复核(b)`.
- **Concrete cases & numbering**: Require concrete trigger + consequence from evidence; never flag clean equivalents (DB constraint/state machine, deep module, native atomicity/natural idempotency). Number `1, 2, 3...` by severity using §6 tags & 4-part chain.

## 5. Fingerprint, Teardown & Delegation

- **Baseline, fingerprint & teardown**:
  - Record baseline (fingerprint, Git status/untracked, pre-existing previews — reuse grants no close authority) & **`PID + start time + port + cwd`** per own server. Never use branch/timestamp/dirty `HEAD` alone; disclose excluded `<md_rel>`.
  - **Git workspace**: `(<HEAD-short-sha>|unborn)+<sha256[:12]>` + state (`clean` vs. `dirty: <comma-joined active subset in fixed order staged,unstaged,untracked,deleted>`). `<HEAD-short-sha>` = `git rev-parse --short=7 HEAD` (`unborn` if no commit exists yet). Run all Git commands with `LC_ALL=C git --no-pager -c core.quotepath=false -c diff.noprefix=false -c diff.mnemonicPrefix=false`. Excluded paths `<excl>`: `.DS_Store` at any depth (`':(exclude).DS_Store' ':(exclude)**/.DS_Store'` + exact path post-filter) and **ONLY** any single explicitly authorized in-repo non-business `.md` report `<md_rel>` (`':(literal,exclude)<md_rel>'` + exact repo-relative path post-filter). Four byte streams: (1) `S1` from `git status --porcelain=v1 -z -uall`, parsed into atomic records keeping 2-NUL-token `R`/`C` rename/copy pairs (`XY new\0old\0`) together as one record (`XY path\0` for all others), filtering out `<excl>` (by `new` path on `R`/`C`), sorted lexicographically by raw bytes and joined; (2) `S2c` = raw bytes of `git diff --cached --no-ext-diff --no-color -- . <excl>` (omit `HEAD` for `unborn` compat); (3) `S2u` = raw bytes of `git diff --no-ext-diff --no-color -- . <excl>`; (4) `S3` from `git ls-files --others --exclude-standard -z` (filtering out `<excl>`), hashing each repo-relative POSIX `<relpath>` as raw-byte SHA-256 hex or `l:<sha256(UTF-8 readlink target)>` for symlinks, formatted as UTF-8 `<relpath>:<digest>\0`, sorted by UTF-8 `<relpath>` bytes and joined. When `S1`, `S2c`, `S2u`, and `S3` are all empty (`b""`), state is `clean` and `<sha256[:12]>` is `e3b0c44298fc` (`sha256(b"")[:12]`); otherwise state is `dirty: ...` and `<sha256[:12]>` is SHA-256[:12] over decimal-byte-length-framed `f"{len(S1)}:".encode()+S1 + f"{len(S2c)}:".encode()+S2c + f"{len(S2u)}:".encode()+S2u + f"{len(S3)}:".encode()+S3`.
  - **Non-Git workspace**: `nogit+<sha256[:12]>` over UTF-8 `b"".join(f"{relpath}:{digest}\0".encode("utf-8") ...)` sorted by POSIX `<relpath>` UTF-8 bytes (`<digest>` = raw-byte SHA-256 hex or `l:<sha256(UTF-8 readlink target)>` for symlinks), excluding exact filename `.DS_Store`, any single explicitly authorized in-workspace `.md` report `<md_rel>`, and any directory segment in the **closed set** `{.git, .hg, .svn, node_modules, dist, build, out, target, .next, .nuxt, .turbo, .cache, __pycache__, .pytest_cache, .mypy_cache, .ruff_cache, .venv, venv, coverage}`.
  - **Teardown**: On finish/fail/abort, re-verify identity, stop ONLY own servers, delete own `/tmp` dirs (Layer 1's repo-write ban stays absolute; clean accidental self-created workspace cache leaks ONLY with explicit disclosure — never user caches), & confirm: (a) own `/tmp` gone, (b) own ports/processes released, (c) pre-existing previews alive, (d) fingerprint & Git unchanged (excl. ONLY authorized in-repo `<md_rel>`; Layer 1 untouched). Leave ambiguous/user resources untouched & report; never batch-kill.
- **Delegation**: Solo default; dispatch ONLY when authorized & **MUST load `waa-agent-delegation`** (no copied forms; if `waa-agent-delegation` is not installed, fall back to solo audit and disclose). Honor `N` (excl. primary, resume=`0`, non-replenishing) & `K` (incl. primary); serial default; at `K = 1`, dispatch ONLY if host yields primary slot (disclose cooperative-discipline limit without host enforcement; else solo); halt on `429`/rate-limit & finish solo (disclose). Non-recursive: workers never spawn delegates or chain sibling skills. Partition scans (allow shared contract/caller checks); enforce §1 (workers read-only **Layers 1 & 3**, own `/tmp` + cleanup; primary sole `.md` writer); avoid conflicting builds/tests/temp dirs/ports; workers report pre/post fingerprints + 4-tuple (`PID+start+port+cwd`) & temp-server teardown; stalled workers retain `K` slots until exited; discard late returns with note.

## 6. Plain-Chinese Report Blueprint

- **Output**: Chat-only default (`.md` via §1 router); fresh fingerprint each round. Write plain Chinese — **NEVER expose internal section numbers (`§1`–`§6`) or subcase codes (`(a)/(b)`)**.
- **Mode A Blueprint (`交付结果验收`)**:
  1. **放行裁决与复核模式**: Verdict `可放行` / `可放行（有限复核）` / `阻断放行` (`有限复核` states blind spots & metadata vs core-intent gap plainly; append `· 静态复核` if blocked) + round `<N>`, mode, workspace, fingerprint, load, priorities.
  2. **关键声明三态核验表**: `待核声明`, `裁决（已证实 / 与事实不符 / 尚未证实）`, `验证环境（真实隔离存储 / 模拟替身 / 静态复核 / 未知）与一手终态证据`, 1 non-coder outcome.
  3. **全局连续编号问题单（`1, 2, 3...`）**: By severity, tagged `当前失效/阻塞`、`后续维护隐患`、`纯偏好`, with `触发条件 → 用户可见后果 → 一手证据（真实/模拟/静态复核） → 最小根因修法` (none if clean).
  4. **施工返工复盘、未核边界与资源收尾**: New scope vs rework (`未知` if unseen); teardown checks (自建 `/tmp` 临时目录清理、自启服务/端口关闭、既有预览存活、目标指纹与 Git 未变; none if unused); unchecked scope & sandbox limits.
  - *Optional 1-line cue*: ONLY on Mode A `阻断放行` or verified false claim/regression, ≤1 Chinese line noting manual `waa-engineering-capture` (silent on Mode A smooth pass & all Mode B rounds; zero vault access).
- **Mode B (`全仓/模块独立体检模式`)**: Per [references/cold-health-audit.md](references/cold-health-audit.md) (silent on capture/inbox/auto-edit on all Mode B rounds).
