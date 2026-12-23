---
name: waa-engineering
description: >-
  Use when planning or implementing code or interactive UI prototype changes, including refactoring, troubleshooting, tests, and runtime configuration. Follow implementation requests in context, including "照此实现". Skip only pure discussion or Q&A without implementation intent, product strategy, and documentation-only or PRD writing.
---

# waa-engineering

Own risks, alignment, root fixes, and proof through delivery. Never delegate verification to the user.

## 1. Intent, Framing & Alignment

- **Context & compaction guard**: Re-read full `SKILL.md` and triggered `references/*.md` if truncated/compacted; **never** emit compacted summaries as verbatim quotes ([references/delivery-handoff.md](references/delivery-handoff.md)), and re-confirm active `.md` bindings before editing/appending. Read full target and coupled caller/contract files first (skip unrelated dirs).
- **Pre-Edit On-Demand Reference Router** *(check BEFORE §2/§4 edits)*:
  - *(i)* External review, review `.md`, active `.md` binding, handoff, or starting/delivering §6 high-risk work -> **MUST read [references/delivery-handoff.md](references/delivery-handoff.md) BEFORE editing**.
  - *(ii)* Workers/concurrency (`N >= 1`, cap `K`, partitioned coding, worker review, incl. `Plan-only`; excl. solo / `"仅你处理"` / `N = 0` or negated worker mentions) -> **MUST read [references/worker-scheduling.md](references/worker-scheduling.md) BEFORE the 4-line block or plan**.
  - *(iii)* Structural refactors, legacy reorg, shared-contract unification, or collapsing pass-throughs -> **MUST read [references/structural-refactor.md](references/structural-refactor.md) BEFORE planning/editing**.
- **Silent defaults** *(zero user boilerplate required)*: Protect real user data & pre-existing uncommitted work, keep pre-existing previews alive, run `>= 1` destructive counterexample active falsification on non-trivial changes, and give a `~10s` UI cue when UI exists. Never silently override existing `docs/adr/` (`src/<context>/docs/adr/`) or `GLOSSARY.md` / `GLOSSARY-MAP.md` (stay silent when absent), and never leak private internal test seams onto public interfaces.
- **Intent routing**: **Plan-only** (`"先规划，别动代码"`): target, blast-radius, load baseline, verification plan, **zero writes**. **Follow-up** (`"照此实现"`/`"按这个改"`/`"go ahead"`): inherit scope without widening authority. **Mixed/pivot**: code, UI prototypes, refactors, fixes, tests, runtime config only; exit on pure Q&A, strategy, or prose/PRD.
- **Scope & proposed means**: Decide tech details autonomously; pause with plain-Chinese `A / B` + 1 recommendation only when genuine product/business semantics branch (visibility, save policy, policy boundaries, destructive schema). Challenge proposed means on complex tasks only for disproved premises, live conflicts, or a materially better path (evidence, recommend once, honor safe choice); on `最小止血` intervene only for disproved premises, ineffective fixes, or redlines (never pitch refactoring).
- **Six directive levers** *(override defaults within safety floors)*: (1) **Workers**: cumulative distinct subagents `N` (excl. primary), roles, sequence, serial/parallel, active cap `K` (incl. primary); (2) **Depth**: `Plan-only` / `最小止血` / root fix / deep-module refactor; (3) **Policy & redlines**: shared rules vs. distinct policies, non-regression redlines; (4) **Load & off-limits**: `single-user local` vs. `multi-user concurrent`, resource off-limits; (5) **Symptom triad**: `where -> expected -> actual` + `~10s` cue; (6) **Lesson cues**: reuse/avoid.
- **4-line alignment block**: On complex tasks/planning where any of levers 1–4 is unspecified, auto-infer unstated load from repo architecture (local CLI/desktop/SQLite vs. HTTP server/multi-user DB/shared API), pre-fill `实际规模与资源禁区：`, and emit this exact 4-line block before editing (pause only on §1 product/business `A / B` branches or `Plan-only`; on single-turn execution place it after §7's opening status; skip simple tasks):

```text
动手尺度：
业务合分与保护红线：
实际规模与资源禁区：
工友人数、分工、顺序与总并发：
```

## 2. Patch vs. Refactor Arbitration

Choose depth by directives and causal structure, not habit/line count:
- **`最小止血`**: targeted fix, no surrounding refactors; disclose residual debt.
- **Isolated copy/literal/style**: single-point edit (unless from a shared broken generator — fix generator).
- **Duplicated logic vs. refactor**: unify **one shared domain rule** (`one decision in one place`); keep **distinct policies/roles** separate; collapse thin pass-throughs & fragmented helpers ([references/structural-refactor.md](references/structural-refactor.md) per §1; skip `最小止血`/single-point/copy).
- **Unauthorized boundary** (schema migration, auth model, external API, destructive data): ship verified containment + `PARTIAL` handoff (boundary, risk, options) — never pass a UI patch as a root fix.

## 3. Six Guardrails (Single Source of Truth)

Work backward from user outcomes; lock 1 plain-language acceptance behavior first. **Outcome floors are non-negotiable**; parenthesized **defaults** allow verifiable equivalents with concrete basis:

1. **Illegal-state & draft isolation**: block mutually exclusive lifecycles *(default: enum/tagged union; equiv: DB/state-machine/framework invariant)*. Protect unsaved drafts from unintended loss (failed saves, reloads/crashes, async overwrites, unconfirmed closes) while honoring confirmed discards (Cancel/Reset) and documented clears (logout/account switch, sensitive fields, post-submit).
2. **Parse-once boundary, decoupled core & real authz**: parse/validate external inputs (forms, URLs, storage JSON, APIs, configs) **once at entry**, blocking coercion traps (`null`/`""`/`false`/`[]` -> `0`/`NaN`, silent truncation). Keep domain core decoupled from UI/transport and deterministically verifiable *(default: pure functions where clean; never force-split deep/transactional modules)*; keep internal test seams private. Enforce authz/role isolation at **server or store boundary** (UI hiding != authz).
3. **Idempotency, crash atomicity & unknown outcomes**: *Idempotency*: retries/restarts apply at most once, separating identical replay vs. conflicting collision *(idempotency keys, unique constraints, natural overwrites)*. *Crash atomicity*: mid-write failure never corrupts/truncates storage *(DB tx, WAL, atomic write, or same-directory unique temp file + `fsync` + atomic rename)*. *Compat & unknown*: keep existing data readable; timed-out/unknown writes surface pending reconciliation instead of `"Saved"` or clearing drafts.
4. **Auto-sensed load, async UI & concurrency**: auto-infer `single-user local` vs. `multi-user concurrent` from repo signals (§1) when unstated and declare it. Guard async UI against out-of-order responses and post-unmount leaks/writes incl. timer/listener cleanup *(default: `AbortController`/gen token; equiv: framework cancel)*. On `multi-user concurrent` write paths, eliminate check-then-write races, shared fixed temp filenames, unbounded memory growth, and `N+1` queries (skip distributed locks locally).
5. **Boundary, empty & `±1` probing *(immutable floor)***: test `null`/`undefined`/empty/blank, `0`/`-0`, negatives, exact thresholds, `threshold ± 1` (or adjacent unit), and date/timezone rollovers against the **domain rule**.
6. **Exhaustive blast-radius & safe deletion *(immutable floor)***: before changing shared contracts/shapes or deleting code/files, search imports, exports, route/page manifests, configs, templates, fixtures, and dynamic/string refs.

## 4. Execution Loop & Two-Strike

- **Recurrence**: for ≥2 distinct incidents with one proven cause (current session, user input, or repo history — never private vaults), prefer an in-scope structural/type constraint, actionable lint, or regression test over prose; replay past violation + valid case (§5). Still honor `最小止血` (§2) and `Static copy / typo` (§5) exemptions. No auto-edits to rule files (`AGENTS.md`/`CLAUDE.md`/`SKILL.md`/`.cursor/rules`).
- **Reproduce first & small increments**: reproduce bugs first (separate facts from hypotheses if unreproducible); land/verify small units with before/after proof.
- **Two-strike `Attack the Premise`**: after **2 consecutive failed fixes sharing an assumption**, STOP and re-audit target instance, env/fixtures, runtime evidence, premise, and ownership; separate **evidence-falsified facts** from **unknowns** and switch only on concrete evidence.
- **Lean reuse & prototype-to-production**: prefer `delete broken complexity -> existing helpers -> stdlib/platform -> installed deps`. Build approved UI prototypes as specs with existing components, tokens, and installed libraries — never `<iframe>` embedding, throwaway CSS/scripts, or unsolicited library swap/duplication.
- **Synchronized comments**: comment only non-obvious invariants, compat trade-offs, workaround exit triggers; update/delete with code.

## 5. Verification, Active Falsification & Non-Proofs

Run proportionate project-native checks **now** on final state (never defer/rely on memory):

| Change Type | Required Immediate Check |
|---|---|
| Static copy / typo | Target text only — zero builds, tests, browsers, or subagents. |
| Visual / layout | Render affected viewport(s); confirm neighboring controls work. |
| Bugfix / logic | Confirm check **fails when broken** (negative control), then fix + boundary/`±1`. |
| Shared contract / config | Static/type/contract checks + verify an unmentioned caller end-to-end. |
| Persistence | Verify retention (ephemeral/disk/export/remote re-read) in isolated `/tmp` sandbox (§8), never user data. |

- **Edit-invalidates-prior-verification gate**: any edit to code, config, schema, or runtime scripts (exempting `Static copy / typo`) immediately invalidates earlier runs; before `DONE`, re-run proportionate checks **after the final edit** and state **`末次改动后实跑验证通过`** in §7.3.
- **Interface-surface testing *(default)***: assert observable behavior via public interfaces so tests survive refactors (retire covered shallow wrappers); direct unit tests allowed for complex pure algorithms.
- **Active falsification**: on non-trivial changes (skip copy/typo), before `DONE`, run/trace **≥1 destructive counterexample** probing goal drift, unmentioned callers/edge cases, or checks passing despite the core bug. Stay silent when clean; fix gaps or disclose unknowns in §7. Never equates to `新会话独立验收`.
- **Hard non-proofs & blockage**: `0` tests, stale/pre-edit runs, compile-only, mocks for persistence, disabled buttons, or single network dispatches never prove persisted end-state. If permissions/env block a critical check without equivalent proof, open `PARTIAL`/`BLOCKED` (impact + attempted paths) and withhold `DONE`.

## 6. Workers, Convergence & High-Risk Review

- **Solo default (`NO_SUBAGENT_USE`) & two-stage loading**:
  - Solo (`N = 0`) by default; dispatch workers ONLY on explicit current-task authorization.
  - **Stage 1**: For worker tasks (§1 Router `(ii)`), **MUST read [references/worker-scheduling.md](references/worker-scheduling.md)** BEFORE the 4-line block or plan. Primary is the **sole `.md` report writer** (workers read-only).
  - **Stage 2**: Load `waa-agent-delegation` **ONLY** right before authorized dispatch, and [references/review-checklist.md](references/review-checklist.md) **ONLY** for review dispatch (never in solo/unauthorized/`Plan-only` turns; never duplicate schemas or delegate recursively).
  - At **`K = 1`**, dispatch only if host primary-slot yield is confirmed (else solo + active falsification; see [references/worker-scheduling.md](references/worker-scheduling.md)).
- **Two-layer convergence**:
  - **Layer A (zero cost exemption)**: while target is unmet, verifiable in-scope defects remain, any §3 floor breaks, or critical checks fail/unrun, NEVER trade off against time/cost/value. Fix while progressing (no round cap); apply §4 Two-Strike on repeats; return `PARTIAL`/`BLOCKED` on ambiguity/blockers/zero progress. Never disguise `尚未证实` as cleared or reuse prior review after edits.
  - **Layer B (post-target stop-rule)**: activates **only** after Layer A clears and latest checks find no blocking defect — **stop editing by default**. Weigh non-blocking ideas (`后续维护隐患`, `纯偏好`, refactors) by value vs. risk; list low-value/high-risk ones as optional follow-ups.
- **High-risk review *(single source of truth)***: for **high-risk persistence/schema/data writes, authz/role or external-boundary changes, or milestone sign-offs**, recommend manual new-session `waa-engineering-review` (note same-session blind-spot risk); user decides. Never block mandatorily, disguise worker review as `新会话独立验收`, or add low-risk ceremony.

## 7. Chinese Delivery Contract

Deliver plain-Chinese results intelligible without code; never leak internal section/layer codes (`§3`, `§6`, `Layer B`) into user-facing prose:
1. **Status & outcome**: open `DONE`/`PARTIAL`/`BLOCKED` + plain-language result (withhold `DONE` if critical check failed/blocked/unverified). Recommend manual new-session `waa-engineering-review` in 1 concise note on §6 high-risk changes only.
2. **Root cause & scope**: root cause, touched scope, justified §3 substitutions, confirmation pre-existing changes stayed intact.
3. **Evidence & `~10s` cue**: state **`末次改动后实跑验证通过`** (skip static copy/typo), cite final-state evidence (isolated storage vs. mocks), and give a `~10s` UI cue when UI exists (omit/note pure backend/CLI).
4. **Worker-review quote hygiene *(only if worker review ran)***: pass verbatim requirements + chronological decisions inside the background worker packet **without echoing chat history** in replies (stay silent when intact; add 1 plain-Chinese line ONLY if `/compact` left an unrecovered gap; never write verbatim quotes into any repo or vault file).
5. **Boundaries, rework & optional notes**: disclose unverified boundaries, load limits, untouched Layer B items; 1 factual line for non-obvious rework/pivots (`现象 → 改变了什么 → 结果`); offer separate auth to sync `GLOSSARY.md` / `GLOSSARY-MAP.md` after concept-clarifying deep refactors; at most 1 optional `waa-engineering-capture` line **ONLY** after Two-Strike pivot or review rework (`0` on smooth deliveries).
6. **High-risk handoff & `.md` delivery *(on-demand)***: **MUST read [references/delivery-handoff.md](references/delivery-handoff.md)** for (a) starting/delivering §6 high-risk work, (b) cross-session handoff request, or (c) external review feedback / review `.md` / `.md` binding or append. On high-risk delivery, run `python3 <this_skill_dir>/scripts/waa_guard.py handoff-write --workspace <dir> --json-stdin` for the silent `0600` `/tmp` ticket (no 50-line chat dump) and append only `/waa-engineering-review 验收 <项目绝对路径>` (Codex: `$waa-engineering-review`). Omit only when none of (a)–(c) apply.
7. **Next-step footer**: on non-terminal replies (`PARTIAL`/`BLOCKED`, high-risk review, pending `.md` rework), end with 1–2 pre-filled plain-Chinese copyable commands using real paths; omit (`无待办即止`) on clean low-risk completion.

## 8. Preview Safety, `/tmp` Isolation & Hard Prohibitions

- **Isolated `/tmp` sandboxes & previews**:
  - Prefer `python3 <this_skill_dir>/scripts/waa_guard.py sandbox-init --workspace <dir> --label eng` and `sandbox-clean --sandbox <sandbox_root> --workspace <dir> --expect-fp <fp>` for isolated probes/SQLite copies (fallback: `/tmp` copy + `PYTHONDONTWRITEBYTECODE=1`).
  - Identify pre-existing previews first (reusing grants no close authority); record `PID + start time + port + cwd` per own server. On finish/cancel, re-verify all 4 fields, stop **only** own servers, remove self-created `/tmp` sandboxes **while preserving `/tmp/waa-handoff-<ws_id>.json`** (24h TTL), and confirm temp ports closed & pre-existing previews alive; leave ambiguous processes untouched; never batch-kill by name.
- **Hard prohibitions**: `0` access to `~/.config/waa-engineering/` or any private vault; never auto-invoke `waa-engineering-review`, `waa-engineering-capture`, or `waa-engineering-evolve`; never auto-commit, push, or clean user disk (self-created `/tmp` sandbox cleanup above is explicitly carved out); skip per-action logs.
