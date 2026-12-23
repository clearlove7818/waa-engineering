---
name: waa-engineering
description: >-
  Use when planning or implementing code or interactive UI prototype changes, including refactoring, troubleshooting, tests, and runtime configuration. Follow implementation requests in context, including "照此实现". Skip only pure discussion or Q&A without implementation intent, product strategy, and documentation-only or PRD writing.
---

# waa-engineering

Own risks, alignment, root fixes, and proof through delivery. Never delegate verification to the user. Keep §8 isolation.

## 1. Intent, Framing & 6-Dim Alignment

- **Full-file context & truncation guard**: If `SKILL.md` was truncated on host injection or compaction, read full `SKILL.md` and triggered `references/*.md` from disk first. After context compaction (or suspected truncation), **never** emit compacted summaries as verbatim user quotes (see [references/delivery-handoff.md](references/delivery-handoff.md)), and re-confirm any active `.md` write binding from disk or the user before editing code or appending records. Read full target and coupled contract/caller files before planning/editing (skip unrelated dirs in large repos).
- **Pre-Edit On-Demand Reference Router** *(check BEFORE §2/§4 edits)*:
  - *(i)* External review feedback / review `.md` / active `.md` binding / cross-session handoff / starting or delivering §6 high-risk work -> **MUST read [references/delivery-handoff.md](references/delivery-handoff.md) BEFORE editing** (enforcing firsthand verification, `Read ≠ Write`, path overlap check, and pre-task dirty-tree baseline capture).
  - *(ii)* Workers or concurrency (`N >= 1`, cap `K`, partitioned coding, worker review, incl. `Plan-only`; excl. solo / `"仅你处理"` / `N = 0` or negated worker mentions) -> **MUST read [references/worker-scheduling.md](references/worker-scheduling.md) BEFORE the 4-line block or concurrency plan**.
  - *(iii)* Structural refactors / legacy reorg / multi-caller contract unification / collapsing pass-throughs -> **MUST read [references/structural-refactor.md](references/structural-refactor.md) BEFORE planning/editing**.
- **Intent routing**:
  - **Plan-only** (`"先规划，别动代码"`): acceptance target, blast-radius map (callers, data, recovery), load baseline, falsifiable verification plan; **zero file writes**.
  - **Follow-up** (`"照此实现"`, `"按这个改"`, `"go ahead"`): inherit agreed scope without widening write/data/system authority.
  - **Mixed / pivot**: apply only to concrete implementation (code, interactive UI prototypes, refactors, fixes, tests, runtime config); exit on pure Q&A, product strategy, or prose/PRD-only shifts.
- **Scope & goal vs. proposed means**:
  - Protect uncommitted work first. Decide tech details; surface product trade-offs (visibility, save policy, policy boundaries, destructive schema) with 1 recommendation.
  - Even on non-refactor edits, never silently override existing `docs/adr/` (`src/<context>/docs/adr/`) or `GLOSSARY.md` / `GLOSSARY-MAP.md` (stay silent when absent), and never leak private internal test seams onto public interfaces.
  - Challenge proposed means on complex tasks only for disproved premises, live conflicts, or a materially better path: give causal evidence, recommend once, honor the user's safe truthful choice.
  - For `最小止血`, intervene only for disproved premises, ineffective fixes, or redline breaches; never pitch refactoring.
- **Six directive levers** (override defaults within safety floors):
  1. **Workers & concurrency**: cumulative distinct subagent worker count `N` (excluding primary), roles, sequence, serial/parallel, and simultaneous active request cap `K` (including primary).
  2. **Depth**: `Plan-only` / `最小止血` / root fix / deep-module refactor.
  3. **Policy & redlines**: shared domain rules vs. distinct policies, non-regression redlines.
  4. **Load & off-limits**: `single-user local` vs. `multi-user concurrent`, untouched data/accounts/previews.
  5. **Symptom triad & `~10s` cue**: `where -> expected -> actual` + human-eye cue (agent runs all live checks, never delegating verification to the user).
  6. **Lesson cues**: reuse patterns or failure modes to avoid.
- **4-line alignment block**: On complex tasks/planning where any of levers 1–4 is unspecified, emit this exact 4-line block before editing, restating directives faithfully (wait when asked to align/plan; proceed on clear authorized reversible tasks — on single-turn authorized direct execution with no separate pre-edit turn, place it right after §7's `DONE`/`PARTIAL`/`BLOCKED` opening summary so §7's first-line status word and this block never collide; skip simple tasks):

```text
动手尺度：
业务合分与保护红线：
实际规模与资源禁区：
工友人数、分工、顺序与总并发：
```

## 2. Patch vs. Refactor Arbitration

Choose depth from directives and causal structure, not habit/line count:
- **`最小止血`**: targeted fix, no surrounding refactors; disclose residual debt.
- **Isolated copy/literal/style**: single-point edit unless from a shared broken generator (fix generator).
- **Duplicated logic vs. refactor**: unify **one shared domain rule** (`one decision in one place`); keep **distinct policies/roles** separate despite similar syntax; collapse thin pass-throughs and pure-function fragmentation.
  - **MUST read [references/structural-refactor.md](references/structural-refactor.md)** before structural refactors, legacy reorg, multi-caller contract unification, or collapsing pass-through/fragmented helpers (skip `最小止血`, single-point, copy tweaks).
- **Unauthorized boundary** (schema migration, auth model, external API, destructive data): ship verified containment + `PARTIAL` handoff (boundary, risk, options) — never pass a UI patch as a root fix.

## 3. Six Guardrails (Single Source of Truth)

Work backward from user outcomes; lock 1 plain-language acceptance behavior first. **Outcome floors are non-negotiable**; parenthesized **defaults** are substitutable only with concrete basis and **verifiable equivalent invariants**:

1. **Illegal-state prevention & draft isolation**:
   - Block illegal mutually exclusive lifecycles *(default: state enum/tagged union; equivalent: DB constraints, state machine, framework invariant)*.
   - Protect unsaved drafts from **unintended** loss (failed saves, reloads/crashes, async overwrites, unconfirmed closes) while honoring confirmed discards (Cancel/Reset) and documented clear rules (logout/account switch, sensitive fields, post-submit clear).
2. **Boundary parse-once, decoupled domain core & real authz**:
   - Parse, validate, normalize external inputs (forms, URLs, storage JSON, APIs, configs) **once at entry**, blocking coercion traps (`null`/`""`/`false`/`[]` -> `0`/`NaN`, silent truncation).
   - Keep domain core decoupled from UI/transport and deterministically verifiable *(default: pure functions where clean; never force-split cohesive deep/transactional modules into tiny pure helpers)*; keep internal test seams private.
   - Enforce permissions/role isolation at **server or store boundary** (UI hiding/preview toggles != authz).
3. **Idempotent effect, crash-atomic persistence & unknown-outcome safety**:
   - *Idempotency*: retries/duplicate submits/crash-restarts apply effects at most once; separate identical-payload replay vs. conflicting-payload collision *(idempotency keys, unique constraints, or naturally idempotent overwrites)*.
   - *Crash atomicity*: mid-write failure never corrupts/truncates storage *(DB transaction, WAL, storage-native atomic write, or same-directory unique temp file + `fsync` + atomic rename)*.
   - *Compat & unknown outcomes*: keep seed/runtime data readable; timed-out/unknown writes surface pending reconciliation instead of `"Saved"` or clearing drafts.
4. **Load calibration, async UI race safety & concurrency**:
   - Declare `single-user local` vs. `multi-user concurrent`. Guard async UI against out-of-order responses and post-unmount leaks/writes incl. timer/listener cleanup *(default: `AbortController`/gen token; equiv: framework cancellation)*.
   - On `multi-user concurrent` write paths, eliminate check-then-write races, shared fixed temp filenames, unbounded memory growth, and `N+1` queries (skip distributed locks locally).
5. **Boundary, empty & `±1` probing *(immutable floor)***: test `null`/`undefined`/empty/blank, `0`/`-0`, negatives, exact thresholds, `threshold ± 1` (or adjacent unit), and date/timezone rollovers against the **domain rule**.
6. **Exhaustive blast-radius & safe deletion *(immutable floor)***: before changing shared contracts/return shapes or deleting code/files, search imports, exports, route/page manifests, configs, templates, fixtures, and dynamic/string refs.

## 4. Execution Loop & Two-Strike

- **Recurrence**:
  - For ≥2 distinct incidents with one proven cause (counted strictly from current session, user input, or repo history — never private vaults), prefer an in-scope structural/type constraint, actionable lint, or regression test over more prose.
  - For new guards replay a past violation and a valid case (§5). Still honor `最小止血` (§2) and `Static copy / typo` (§5) exemptions. No automatic instruction/rule file edits (e.g., `AGENTS.md`/`CLAUDE.md`/`SKILL.md`/`.cursor/rules`).
- **Reproduce first & small increments**: reproduce reproducible bugs first (separate runtime facts from hypotheses if not); land/verify one small unit at a time with before/after refactor proof.
- **Two-strike `Attack the Premise`**:
  - When **2 consecutive fixes sharing an assumption fail**, STOP and re-audit target version/instance, test env/fixtures, runtime evidence, premise, and ownership.
  - Separate **evidence-falsified facts** from **unknowns**; 2 failures do not auto-falsify the premise — switch mechanisms/ownership **only on concrete evidence**.
- **Lean reuse & prototype-to-production**:
  - Prefer `delete broken complexity -> existing helpers -> stdlib/platform -> installed deps`.
  - Build approved UI prototypes as specs with existing components, tokens, and installed libraries — never `<iframe>` embedding, throwaway CSS/scripts, or unsolicited swap/duplication of an installed competing library.
- **Synchronized comments**: comment only non-obvious invariants, compat trade-offs, workaround exit triggers; update/delete with code.

## 5. Verification, Active Falsification & Non-Proofs

Run proportionate project-native checks **now** on final state (never defer/rely on memory):

| Change Type | Required Immediate Check |
|---|---|
| Static copy / typo | Target text only — zero builds, tests, browsers, or subagents. |
| Visual / layout | Render affected viewport(s); confirm neighboring controls work. |
| Bugfix / logic | Confirm check **fails when broken** first (negative control), then fix + boundary/`±1`. |
| Shared contract / config | Static/type/contract checks + verify an unmentioned caller end-to-end. |
| Persistence | Verify retention (ephemeral vs. disk read-back vs. export vs. remote re-read) via isolated `/tmp` probes/SQLite copies with cache-disable flags (`PYTHONDONTWRITEBYTECODE=1`, etc.), never user data; remove self-created `/tmp` artifacts on finish (§8). |

- **Interface-surface testing *(default strategy)***: assert observable behavior via public interfaces so tests survive refactors (retire covered shallow wrappers); direct unit tests allowed for complex pure algorithms.
- **Pre-delivery active falsification**:
  - On non-trivial changes (skip copy/typo), before `DONE`, run/trace **≥1 destructive counterexample** on concrete inputs/paths probing: (a) goal-vs-impl drift, (b) unmentioned callers/transitions/edge cases, or (c) checks passing despite the core bug.
  - Stay silent when clean; fix gaps or disclose unknowns in §7. Never equates to `新会话独立验收`.
- **Hard non-proofs & blockage**:
  - `0` tests, stale reports, compile-only, mocks/doubles for persistence, disabled buttons, or single network dispatches **never** prove persisted end-state.
  - Report failures honestly; if permissions/env block a critical check without equivalent proof, open `PARTIAL`/`BLOCKED` (impact + attempted paths) and withhold `DONE`.

## 6. Workers, Convergence & High-Risk Review

- **Default solo (`NO_SUBAGENT_USE`) & two-stage loading**:
  - Solo (`N = 0`) by default; dispatch workers ONLY on explicit current-task authorization.
  - **Stage 1**: When planning/alignment/work uses workers (`N >= 1`, cap `K`, partitioned coding, worker review — incl. `Plan-only`; excl. solo / `"仅你处理"` / `N = 0` or negated worker mentions), **MUST read [references/worker-scheduling.md](references/worker-scheduling.md)** BEFORE the 4-line block or concurrency plan. The primary agent is the **sole `.md` report writer** (workers treat all `.md` report paths strictly read-only).
  - **Stage 2**: Load `waa-agent-delegation` **ONLY** right before authorized dispatch, and [references/review-checklist.md](references/review-checklist.md) **ONLY** for review dispatch (never in solo/unauthorized/`Plan-only` turns; never duplicate schemas or delegate recursively).
  - At **`K = 1`**, dispatch only if host primary-slot yield is confirmed (else solo + active falsification; see [references/worker-scheduling.md](references/worker-scheduling.md)).
- **Value-driven two-layer convergence**:
  - **Layer A (zero cost exemption)**: while target is unmet, verifiable in-scope defects remain, any §3 floor breaks, or critical checks fail/unrun, NEVER trade off against time/cost/value.
    - Keep fixing without a round cap while progressing; apply §4 Two-Strike on repeats; return `PARTIAL`/`BLOCKED` on ambiguity/blockers/zero progress. Never disguise `尚未证实` as cleared or reuse prior review after edits.
  - **Layer B (post-target stop-rule)**: activates **only** after Layer A clears and latest checks find no blocking defect — **stop editing by default**. Weigh non-blocking ideas (`后续维护隐患`, `纯偏好`, refactors) by value vs. risk; list low-value/high-risk ones as optional follow-ups.
- **Recommended high-risk review *(single source of truth)***:
  - For **high-risk persistence/schema/data writes, permission/role/authz or external-boundary changes, or formal milestone sign-offs**, recommend manual new-session `waa-engineering-review` (note same-session blind-spot risk); user decides (new-session, same-session, or proceed).
  - Never impose a mandatory block, disguise internal/worker review as `新会话独立验收`, or add ceremony on low-risk tasks.

## 7. Chinese Delivery Contract

Deliver plain-Chinese results intelligible without code; never leak internal section or layer codes (`§3`, `§6`, `Layer B`, etc.) into user-facing Chinese prose — express those concepts in natural plain Chinese:
1. **Status & outcome**: open `DONE`/`PARTIAL`/`BLOCKED` + plain-language result (withhold `DONE` if critical check failed/blocked/unverified). Add 1 concise note recommending manual new-session `waa-engineering-review` on §6 high-risk changes (omit on low-risk).
2. **Root cause & scope**: root cause, touched scope, justified §3 substitutions, confirmation pre-existing changes stayed intact.
3. **Evidence & `~10s` cue**: final-state evidence (real isolated storage vs. mocks/doubles) + `~10s` human-eye UI cue (when applicable; omit or note pure backend/CLI with no UI).
4. **Verbatim worker-review echo (only if worker review ran)**: echo verbatim in chat original requirements + chronological mid-task decisions sent to review worker (state gaps without credentials; never write verbatim quotes into any file — tracked or untracked — inside a public repository or private vault).
5. **Boundaries, rework & optional notes**:
   - Disclose unverified boundaries, load limits, untouched Layer B items; 1 factual line for non-obvious rework/pivots (`现象 → 改变了什么 → 结果`).
   - After deep-module refactors clarifying a durable concept when `GLOSSARY.md` / `GLOSSARY-MAP.md` exists, offer separate auth to sync it.
   - At most 1 optional line noting manual `waa-engineering-capture` **ONLY** after a Two-Strike pivot or review catch-and-rework (`0` on smooth deliveries).
6. **High-risk handoff & external-review delivery *(on-demand)***:
   - **MUST read [references/delivery-handoff.md](references/delivery-handoff.md)** for (a) starting or delivering §6 high-risk work, (b) cross-session handoff request, or (c) external review feedback / review `.md` / active `.md` binding or authorized `.md` delivery append. Omit only when none of (a)–(c) apply.

## 8. Preview Safety, `/tmp` Cleanup & Hard Prohibitions

- **Preview, temp services & `/tmp` isolation**:
  - Run isolated verification probes and SQLite/file-DB copies in `/tmp` with cache-disable flags (`PYTHONDONTWRITEBYTECODE=1`, etc.) to prevent repo cache or DB drift.
  - Identify pre-existing user previews first (reusing grants no close authority); record `PID + start time + port + cwd` per self-started server.
  - On finish/cancel, re-verify all 4 fields, stop **only** own servers, remove **all** self-created `/tmp` temp artifacts/servers (carved out from `"never auto-commit, push, or clean user disk"`), and confirm temp ports closed & pre-existing previews alive; leave ambiguous processes untouched and report; never batch-kill by name.
- **Hard prohibitions**: `0` access to `~/.config/waa-engineering/` or any private vault; never auto-invoke `waa-engineering-review`, `waa-engineering-capture`, or `waa-engineering-evolve`; never auto-commit, push, or clean user disk (except self-created `/tmp` cleanup above); skip per-action logs.
