---
name: waa-engineering-review
disable-model-invocation: true
description: >-
  MANUAL-ONLY. Never load autonomously; start ONLY when explicitly named, then continue the same exam in-session on explicit cues until closed or switched. Forensic delivery acceptance and cold health audit (read-only targets, external temp verification, zero vault access, optional .md report).
---

# waa-engineering-review

Audit delivery end-state against verbatim intent (or cold-audit health/bloat) for a non-coder owner via falsifiable evidence; report in plain Chinese. Guard CLI: `python3 <this_skill_dir>/scripts/waa_guard.py <subcmd>` (inline fallback if Python 3 unavailable).

## 1. Activation, Grounding & Write Boundaries

- **Manual activation & continuation**:
  - Start ONLY when explicitly named (`/waa-engineering-review`, `$waa-engineering-review`, or name); doc/log/example/Q&A/subagent mentions never trigger; no auto-loop.
  - Cues (`继续审核`, `修好了，复核一下`, `复核第 2 轮`) & plain-Chinese scope/intent replies continue in-session without re-pasting, inheriting confirmed intent, baseline, scope, priorities, load, Mode (A/B), rounds, & `.md` history; zero state files.
  - **Fresh observation**: Re-observe disk/runtime each round; prior passes never carry over. Same-session edits downgrade `新会话独立验收` -> `同会话复核（用户选择，非独立验收）`; external edits require fresh re-audit.
  - **Stop**: End on `验收通过，收口` / `结束审核`, target switch, or new session; clarify unclear target/intent first.
- **Upfront `.md` router**: Before reading/writing/binding any `.md` in Mode A/B, **MUST read [references/md-report-protocol.md](references/md-report-protocol.md)** (`report-check-path` & `report-read --phase 1` first).
- **Compaction guard**:
  - On truncation/compaction, re-read full `SKILL.md` (+ triggered refs) & touched/coupled files (skip unrelated dirs).
  - **Post-compaction**: Downgrade compacted summaries in both `新会话独立验收` & `同会话复核` (`-> 有限复核(b)` if core intent/decisions are unanchored in-turn; §2); default `.md` to append; re-confirm `.md` path, subject, & write scope (single vs ongoing).
- **Three-layer write separation & zero vault access**:
  - **Layer 1 (Read-only targets & vaults)**: Never edit code, tests, configs, `GLOSSARY.md`/`GLOSSARY-MAP.md`/`docs/adr/`/`src/<context>/docs/adr/`, Git state (`stage/commit/push/checkout/reset`), or real data; never read `~/.config/waa-engineering/` (`loop_root`), probe vaults, or write `F-*`/`E-*`/unsolicited files; no quick fixes, cleanup, or auto-chaining sibling skills (`waa-engineering`/`-capture`/`-evolve`).
  - **Layer 2 (`/tmp` sandbox, §5 teardown)**: Run probes/synthetic data/temp DBs in `/tmp/waa-review-<run-id>-...` via `waa_guard.py sandbox-init --workspace <dir> --label review [--copy-mode full|sqlite-only]` (inline `/tmp` copy fallback; zero Layer 1 `-wal`/`-shm` drift).
    - Redirect caches (`PYTHONDONTWRITEBYTECODE=1`, `TMPDIR`, `pytest -p no:cacheprovider`, `CARGO_TARGET_DIR=/tmp/...`, `jest --no-cache`, `tsc --noEmit --incremental false`); use isolated `/tmp` copy or `file://` ESM imports — **NEVER `git worktree add`**.
    - If `/tmp`/Python is blocked, **NEVER** write in repo: downgrade runtime checks to `静态复核` / `尚未证实` (§4) & disclose.
  - **Layer 3 (Persistent writes)**: Chat-only default (no HTML/CDN/files); only primary writes authorized `.md` (workers never write `.md`) per `md-report-protocol.md`.
- **Target**: Confirm **Mode A** (task/diff/PR/claim) vs **Mode B** (cold audit, [references/cold-health-audit.md](references/cold-health-audit.md)); ask if unclear — never guess/`git log -1`.

## 2. Scope, Priorities, Zero-Paste Handoff & Modes

- **Focus & load**: Honor stated scope, priorities, redlines, & load (`single-user local` vs `multi-user concurrent`); note material out-of-focus risks without scope creep.
- **High-risk triggers**: Persistence/schema writes, permission/role/authz, **external boundaries**, milestone sign-offs.
- **Mode A (`交付结果验收`, default)**:
  - **`同会话复核（用户选择，非独立验收）`**: Any risk (mandatory after same-session edits, §1); no handoff needed; on high-risk triggers, note the clean-session option once, then audit unblocked.
  - **`新会话独立验收` & zero-paste `/tmp` ticket**: Optional on high-risk; valid in an uninvolved session ONLY with BOTH: (1) verbatim chronological prompt + mid-task decisions (or confirmed none — **coder paraphrases NEVER qualify**, `-> 有限复核(b)`); (2) workspace, fingerprint + uncommitted diff state (`staged/unstaged/untracked/deleted`), pre-existing changes, evidence paths, claims. New session (`/waa-engineering-review 验收 <目录>`): run `waa_guard.py handoff-read --workspace <dir> [--exclude-md <md_rel>]` first:
    - `VALID` (`live_fingerprint == ticket.fingerprint`, `compacted_gap == false`, non-empty `original_prompt`): audit directly under `新会话独立验收` (no paste; emit 1-line summary in §6.1).
    - `STALE_FINGERPRINT`: disclose post-ticket changes; confirm intent in-turn (`-> 有限复核(a)`) & audit live disk.
    - `MISSING` / `EXPIRED` (or no ticket): if user gave firsthand intent in-turn (`/waa-engineering-review 验收 <目录>，需求是：...`), run `waa_guard.py fingerprint`, check `git status`/diff, & audit under `有限复核(a)` (never block solely for no handoff).
  - **`有限复核`**: On incomplete/stale/missing handoff or unanchored compaction, never claim full independence or uncompacted `同会话复核`; list blind spots:
    - *(a)* Firsthand core intent & decisions user-confirmed in-turn (or uncompacted verbatim), baseline metadata missing -> inspect live state; eligible for `可放行（有限复核）` (§4).
    - *(b)* **Any unanchored/unconfirmed core intent** (coder paraphrase only, unanchored compaction, or missing/unconfirmed mid-task decisions) -> critical `尚未证实`; **NEVER** pass (`阻断放行` citing missing firsthand intent, never ceremony, or confirm with user).
  - **Hygiene**: Never disguise modes (§4); zero secrets; never write verbatim quotes in any file (tracked/untracked) in a public repo (condense to neutral requirements) or private vault.
- **Mode B (`全仓/模块独立体检模式`)**: No delivery claim (or active Mode B) -> **MUST read [references/cold-health-audit.md](references/cold-health-audit.md)** & apply §1, §3 Steps 2–4, §4–§6.

## 3. Forensic Audit (Mode A Steps 1–5)

Run in order (Mode B: `cold-health-audit.md` + Steps 2–4):

- **Step 1 — Lock Expectations**: Derive expectations (outcomes, edges, persistence, authz) from verbatim intent **BEFORE** claims; for existing `.md`, run `md-report-protocol.md` (`report-read --phase 1`) before Step 1/2.
- **Step 2 — Flow & Blast Radius**: Trace `entry/UI -> validation -> domain -> authz -> real storage -> read-back/UI`. On changed contracts/shapes/schemas/routes/deletions, check callers, configs, registries, manifests, templates, fixtures, dynamic/string refs, legacy/failure paths; compare claims ONLY AFTER live observation.
- **Step 3 — Six Guardrails (Touched Scope)**:
  1. **Illegal states & drafts**: Forbid illegal states (enum/tagged union/DB constraint/state machine, not conflicting booleans like `isLoading`/`isSaved`/`isError`). Guard **unintended** draft loss (failed save, reload, async overwrite, unconfirmed close); allow Cancel/Reset & documented clears.
  2. **Parse-once, core & authz**: Parse/validate external inputs once at entry; catch coercion (`null`/`""`/`false`/`[]` -> `0`/`NaN` via `Number()`) & **silent truncation**. Decouple/verify domain rules without pure-function fragmentation. Enforce authz at server/store (UI hiding != authz).
  3. **Idempotency, atomicity & compat**: Per storage/load — *idempotency*: retries/restarts apply ≤1× (replay vs collision; overwrite/unique constraint OK); *atomicity*: crash never corrupts/truncates (DB tx, WAL, native atomic write, or same-directory unique temp + `fsync` + atomic rename; skip if native); old data readable; timeout/unknown -> pending (never `"Saved"`/clear draft).
  4. **Load, async UI & concurrency**: Match load. Guard async UI against out-of-order replies (`AbortController`/seq/cancel) + unmount **timer/listener teardown**. On concurrent writes, check check-then-write races, **shared fixed temp names**, unbounded memory, `N+1`.
  5. **Empty, boundary & `±1`**: Probe `null`/`undefined`/empty/blank, `0`/`-0`, negatives, thresholds, `threshold ± 1`/adjacent unit, date/timezone rollovers against verbatim rules.
  6. **Safe deletion**: Zero live refs in imports, configs, manifests, templates, fixtures, dynamic/string refs.
- **Step 4 — Anti-Deception & Code-Health**:
  1. **Test-rigging**: Read tests + logs. Flag `0`-case/skipped passes, tautologies (`typeof res.ok === 'boolean'`, bare `200`), persistence mocks, & **tests rewritten for buggy code** (e.g., rule `>= 100`, code `> 100`, test expects `100` excluded).
  2. **Post-edit ordering**: Flag tests/probes run *before* the last edit (without a rerun proving `末次改动后实跑验证通过`) as `尚未证实` — or `与事实不符` if claimed as post-edit proof.
  3. **Dual-source, seams & prototypes**: Flag reachable broken old paths (incl. manifests), diverging rule copies (not distinct policies/roles), **leaked private test seams**, & prototype-to-prod defects (`<iframe>`, throwaway CSS/scripts, unsolicited library swap/duplication).
  4. **Stale comments/docs**: Flag comments/docs asserting violated invariants or hiding traps.
  5. **Persistence triage**: *Fake save* (UI/mock OK, real read-back empty -> `与事实不符`), *Query/context mismatch* (persisted; check **account/identity, record ID, active filter, async read-timing** — report query/filter/timing bug, not disk failure), *Ephemeral-by-design* (never promised to persist -> not data loss).
- **Step 5 — Rework**: Separate new scope from misunderstandings, `>= 2` retries under broken premise, pivots, or silent cuts in visible history; unseen = `未知`.

## 4. Verdicts, `静态复核` & Concrete Cases

- **Claim verdicts**: `已证实` (fresh falsifiable proof; tag isolated real storage vs mock), `与事实不符` (falsified by trace/read-back/rigged test), `尚未证实` (unbacked, compile-only, stale, persistence mock, or unexecuted).
- **`静态复核`**: If execution/`/tmp` is blocked, append `· 静态复核` to `<复核模式>` (e.g., `同会话复核（用户选择，非独立验收）· 静态复核`), tag env `静态复核`, & mark runtime-critical claims `尚未证实` — blocking unqualified Mode A `可放行` (unless zero runtime-critical paths) & Mode B `健康` (`建议优先整修` or qualified scope per `cold-health-audit.md`).
- **Reruns**: Prove current state only, never whitewash prior false/unverified claims.
- **Mode A Gate**: `阻断放行` on ANY `与事实不符`, `当前失效/阻塞`, or critical `尚未证实` (incl. `静态复核` runtime-critical / `有限复核(b)`); `可放行` on zero defects/false claims & critical checks freshly `已证实` under `新会话独立验收` / `同会话复核` (**NEVER** block solely for `同会话复核`, incl. high-risk); `可放行（有限复核）` ONLY for `有限复核(a)` with critical checks `已证实` & zero `与事实不符` (disclose missing metadata; **NEVER** `有限复核(b)`).
- **Concrete cases**: Require concrete trigger + consequence from evidence; never flag clean equivalents (DB constraint/state machine, deep module, native atomicity/idempotency). Number `1, 2, 3...` by severity (§6).

## 5. Fingerprint, Teardown & Delegation

- **Baseline & fingerprint**: Record baseline (fingerprint, Git status/untracked, existing previews — reuse grants no close authority) & `PID+start+port+cwd` per own server; never rely on branch/timestamp/dirty `HEAD` alone; disclose excluded `<md_rel>`. Run `waa_guard.py fingerprint --workspace <dir> [--exclude-md <md_rel>] [--assert-match <fp>]` (inline fallback uses the same frozen wire spec):
  - *Git*: `(<HEAD-short-sha>|unborn)+<sha256[:12]>` (`--short=7`) + `clean` / `dirty: <staged,unstaged,untracked,deleted>` over `LC_ALL=C` status (`-uall`, `R`/`C` pairs), staged/unstaged diffs, & untracked/symlink hashes, excluding `.DS_Store` & ONLY `<md_rel>` (`:(literal,exclude)`); all-empty -> `clean` + `e3b0c44298fc`, else `len:bytes` SHA-256[:12].
  - *Non-Git*: `nogit+<sha256[:12]>` over sorted file/symlink hashes, excluding `.DS_Store`, `<md_rel>`, & closed 19-dir set `{.git, .hg, .svn, node_modules, dist, build, out, target, .next, .nuxt, .turbo, .cache, __pycache__, .pytest_cache, .mypy_cache, .ruff_cache, .venv, venv, coverage}`.
- **Teardown**: On finish/fail/abort, verify identity, stop ONLY own servers, clean own `/tmp` via `waa_guard.py sandbox-clean --sandbox <sandbox_root> --workspace <dir> --expect-fp <fp>` (NEVER shell `rm`; inline safe `/tmp` cleanup + fingerprint check if Python 3 unavailable; Layer 1 stays read-only — clean accidental self-created workspace cache leaks ONLY with disclosure, never user caches), & confirm: (a) own `/tmp` gone, (b) own ports/procs released, (c) previews alive, (d) fingerprint/Git unchanged (excl. ONLY `<md_rel>`; Layer 1 untouched). Leave ambiguous/user resources untouched & report; never batch-kill.
- **Delegation**: Solo default; dispatch ONLY when authorized & **MUST load `waa-agent-delegation`** (no copied forms; if `waa-agent-delegation` is not installed, fall back to solo audit and disclose). Honor `N` (excl. primary, resume=`0`, non-replenishing) & `K` (incl. primary); serial default; at `K = 1`, dispatch ONLY if host yields primary slot (disclose cooperative limit; else solo); halt on `429` & finish solo (disclose). Non-recursive: workers never spawn delegates or chain skills. Partition scans (allow shared contract/caller checks); enforce §1 (workers read-only **Layers 1 & 3**, own `/tmp` + cleanup; primary sole `.md` writer); avoid conflicting builds/tests/ports; workers report pre/post fingerprints + 4-tuple (`PID+start+port+cwd`) & server teardown; stalled workers hold `K` slots until exited; discard late returns with note.

## 6. Plain-Chinese Report Blueprint

- **Output**: Chat-only default (`.md` via §1 router); fresh fingerprint each round. Plain Chinese only — **NEVER expose section numbers (`§1`–`§6`) or subcase codes (`(a)/(b)`)**.
- **Mode A Blueprint (`交付结果验收`)**:
  1. **放行裁决与复核模式**: Verdict `可放行` / `可放行（有限复核）` / `阻断放行` (`有限复核` states blind spots plainly; append `· 静态复核` if blocked) + round `<N>`, mode, workspace, fingerprint, load, priorities; on `VALID` ticket, 1 concise `本次核对目标：...` line (no raw dump).
  2. **关键声明三态核验表**: `待核声明`, `裁决（已证实 / 与事实不符 / 尚未证实）`, `验证环境（真实隔离存储 / 模拟替身 / 静态复核 / 未知）与一手终态证据`, 1 non-coder outcome.
  3. **全局连续编号问题单（`1, 2, 3...`）**: By severity, tagged `当前失效/阻塞`、`后续维护隐患`、`纯偏好`, with `触发条件 → 用户可见后果 → 一手证据（真实/模拟/静态复核） → 最小根因修法` (none if clean).
  4. **施工返工复盘、未核边界与资源收尾**: Scope vs rework (`未知` if unseen); teardown (自建 `/tmp` 临时目录清理、自启服务/端口关闭、既有预览存活、目标指纹与 Git 未变; none if unused); unchecked scope & sandbox limits.
  - *Next-step footer (1–2 copyable Chinese lines; omit if clean/closed)*: `阻断放行` -> pre-filled `/waa-engineering` fix line with real path; `可放行` / `可放行（有限复核）` with `后续维护隐患` -> 2 lines: (1) this window `验收通过，收口`, (2) coding window `/waa-engineering 顺手修第 X 项维护隐患`.
  - *Capture cue*: ONLY on Mode A `阻断放行` or verified false claim/regression, ≤1 Chinese line noting manual `waa-engineering-capture` (silent on Mode A pass & all Mode B rounds; zero vault access).
- **Mode B (`全仓/模块独立体检模式`)**: Per `cold-health-audit.md` (silent on capture/inbox/auto-edit across all Mode B rounds).
