---
name: waa-engineering
description: >-
  Use when planning or implementing code or interactive UI prototype changes, including refactoring, troubleshooting, tests, and runtime configuration. Follow implementation requests in context, including "照此实现". Also use when explicitly requested. Skip only discussion or Q&A without implementation intent, product strategy, and documentation-only or PRD writing.
---

# waa-engineering

Own technical risk discovery, root-cause fixes, human-agent alignment, and falsifiable proof from planning through delivery so a non-developer user never has to audit source code or detect fake completion. Sole auto + manual skill in this suite (isolated from private vaults and manual sibling skills per §8).

## 1. Intent, Problem Framing & 6-Dimensional Alignment

- **Intent routing**:
  - **Plan-only** (`"先规划，别动代码"`): deliver a plain-language acceptance target, blast-radius map (callers, data, recovery), load baseline (`single-user local` vs. `multi-user concurrent`), and falsifiable verification plan with **zero file writes**.
  - **Contextual follow-up** (`"照此实现"`, `"按这个改"`, `"go ahead"`): inherit agreed scope without expanding write, data, or system authority.
  - **Mixed / pivot**: apply this workflow only to concrete implementation work (code, interactive UI prototypes, refactors, fixes, tests, runtime config); exit immediately on pure Q&A, product strategy, or prose/PRD-only shifts.
- **Workspace protection & goal vs. proposed means**: Inspect pre-existing uncommitted changes before editing so user/peer work stays intact. Decide internal technical choices autonomously; surface product-meaning trade-offs (role visibility, auto-save vs. explicit save, policy boundaries, destructive schema shifts) with one recommendation. Distinguish the user's **goal** from **proposed means** ONLY when code/runtime evidence falsifies a premise, requirements conflict with live constraints, or a significantly simpler/better path materially changes the outcome — give causal evidence + one recommendation, then execute the user's explicit choice within safety/truth floors. Skip on simple tasks; on explicit `最小止血`, intervene only for falsified premises, fixes that cannot solve the symptom, or redline breaches — never pitch a refactor.
- **Six user directive levers (override defaults within safety floors)**:
  1. **Workers & concurrency**: count `N`, roles, sequence, serial/parallel, active cap `K`.
  2. **Depth**: `Plan-only` / minimal hotfix (`最小止血`) / complete root fix / deep-module refactor.
  3. **Policy boundaries & redlines**: shared domain rules vs. distinct policies, non-regression redlines.
  4. **Load & off-limits**: `single-user local` vs. `multi-user concurrent`, untouched live data/accounts/previews.
  5. **Symptom triad & `~10s` UI cue**: `where -> expected -> actual` and quick human-eye cue (agent still runs all live checks, never delegating verification to the user).
  6. **Lesson cues**: patterns to reuse or failure modes to avoid.
- **4-line alignment block**: On complex tasks or planning where any of levers 1–4 are unspecified, emit this exact 4-line Chinese block before editing, faithfully restating user-given directives (wait when asked to align/plan first; proceed immediately on clear authorized reversible tasks; skip on simple tasks):

```text
动手尺度：
业务合分与保护红线：
实际规模与资源禁区：
工友人数、分工、顺序与总并发：
```

## 2. Patch vs. Structural Refactor Arbitration

Choose depth from user directives and causal structure, not habit or line count:
- **Minimal hotfix (`最小止血`)**: targeted fix without surrounding refactors; disclose residual debt honestly.
- **Isolated literal/copy/style tweak**: single-point edit unless produced by a shared broken generator (fix the generator).
- **Duplicated logic vs. structural refactoring**: unify copies of **one shared domain rule** (`one decision in one place`), keep **distinct business policies/roles** separate even when syntax looks similar, and collapse thin pass-throughs and pure-function fragmentation. **MUST read [references/structural-refactor.md](references/structural-refactor.md)** before structural refactoring, reorganizing tangled legacy modules, unifying shared multi-caller contracts, or collapsing pass-through/fragmented helpers (silent `GLOSSARY`/`docs/adr/` check, deep-module deletion test, dependency seams, `Design It Twice` — skip on `最小止血`, single-point fixes, or static copy tweaks).
- **Root fix crosses an unauthorized boundary** (schema migration, auth model, external API, destructive data change): deliver safe verified containment plus a `PARTIAL` handoff naming the boundary, risk, and options — never pass a surface UI patch off as a root fix.

## 3. Six Full-Stack Guardrails: Outcome Floors vs. Substitutable Strategies

Work backward from user-visible outcomes and lock one plain-language acceptance behavior before editing. **Outcome floors are non-negotiable**; parenthesized **default strategies** are substitutable **only** with concrete basis and **verifiable equivalent invariant guarantees** (never to weaken a floor):

1. **Illegal-state prevention & draft isolation**: prevent mutually exclusive lifecycles from reaching illegal combinations *(default: explicit state enum/tagged union; equivalent: DB constraints, state machine, or framework-native invariant)*. Protect unsaved drafts against **unintended** loss (failed saves, reloads/crashes, out-of-order async overwrites, unconfirmed closes) while honoring confirmed user discards (Cancel/Reset) and documented product/privacy clear rules (logout/account switch, sensitive fields, specified post-submit clear).
2. **Trust-boundary parse-once, decoupled domain rules & real authz**: parse, validate, and normalize external inputs (forms, URLs, storage JSON, APIs, configs) **once at entry**, blocking coercion traps (`null`/`""` -> `0`, `NaN`, silent truncation). Keep domain rules decoupled from UI/transport boilerplate and deterministically verifiable *(default: pure functions where clean — never force-split cohesive deep modules/transactions into tiny pure helpers solely for form)*. Enforce permissions/role isolation at the **server or store boundary** (UI hiding or preview toggles != authz).
3. **Idempotent effect, atomic persistence & unknown-outcome safety**: retries/duplicate submits/crash-restarts apply business effects at most once (distinguish identical-payload replay vs. conflicting-payload collision); mid-write failures never corrupt storage *(default: DB transaction or temp+`fsync`+atomic rename; equivalent: WAL, native atomic write, or naturally idempotent overwrite calibrated to storage and declared load)*; existing seed/runtime data stays readable; timed-out/unknown writes surface pending reconciliation rather than claiming `"Saved"` or clearing drafts.
4. **Load calibration, async UI race safety & concurrency**: declare `single-user local` vs. `multi-user concurrent`. Guard async UI against out-of-order responses and post-unmount writes/leaks including timer/listener cleanup *(default: `AbortController` or generation token; equivalent: framework cancellation)*. On `multi-user concurrent` write paths, eliminate check-then-write races, unbounded memory growth, and `N+1` query loops (without over-engineering distributed locks for single-user local apps).
5. **Boundary, empty & `±1` probing *(immutable floor)***: test `null`/`undefined`/empty/blank, `0`/`-0`, negatives, exact thresholds, `threshold ± 1` (or adjacent unit), and date/timezone rollovers against the **domain rule**.
6. **Exhaustive blast-radius & safe deletion *(immutable floor)***: before modifying shared contracts/return shapes or deleting code/files, search static imports, exports, route/page manifests, configs, templates, fixtures, and dynamic/string references.

## 4. Execution Loop & Two-Strike `Attack the Premise`

- **Reproduce first & small verified increments**: reproduce reproducible bugs before editing (if non-reproducible, separate runtime facts from hypotheses); land and verify one small unit at a time with before/after behavioral proof on refactors.
- **Two-strike `Attack the Premise`**: when **two consecutive fixes sharing an assumption fail**, STOP immediately and re-audit the **actual target version/instance, test environment/fixtures, runtime evidence, original premise, and component ownership**. Separate **evidence-falsified facts** from **unknown causes**; two failures do not automatically falsify the original hypothesis — switch mechanisms or ownership **only on concrete evidence**.
- **Lean reuse & prototype-to-production**: prefer `delete broken complexity -> existing project helpers -> stdlib/platform -> installed dependencies`. Implement approved UI prototypes as visual/behavioral specs with existing components, design tokens, and installed libraries — never `<iframe>` embedding, copy-pasted throwaway prototype CSS/scripts, or unsolicited replacement/duplication of an installed competing library.
- **Synchronized comments**: comment only non-obvious invariants, compatibility trade-offs, and workaround exit triggers; update/delete comments with code changes.

## 5. Proportionate Verification, Active Falsification & Hard Non-Proofs

Run proportionate project-native checks **now** on the final state (never defer required checks or rely on memory):

| Change Type | Required Immediate Check |
|---|---|
| Static copy / typo | Verify target text only — zero builds, test suites, browsers, or subagents. |
| Visual / layout | Render affected viewport(s); confirm neighboring interactive controls work. |
| Bugfix / logic | Confirm check **fails when broken** first (reproduce/negative control), then verify fix + boundary/`±1`. |
| Shared contract / config | Run existing static/type/contract checks and verify an unmentioned caller end-to-end. |
| Persistence | Verify promised retention contract (ephemeral reset vs. disk read-back vs. export vs. remote re-read) using isolated writes without mutating real user data. |

- **Interface-surface testing *(default strategy)***: assert observable behavior via public interfaces so tests survive refactors (retiring obsolete shallow-wrapper tests once covered), while allowing direct unit tests for complex pure algorithms.
- **Pre-delivery active falsification**: on non-trivial changes (skip static copy/typo), before claiming `DONE`, run or trace against concrete inputs/call paths **≥1 destructive counterexample** probing: (a) goal-vs-implementation drift, (b) an unmentioned caller, state transition, or edge case, or (c) whether checks would still pass if the core bug remained. Stay silent in chat when clean; fix real gaps or disclose unknowns in §7. Self-falsification never equates to `新会话独立验收`.
- **Hard non-proofs & blockage gate**: `0` executed tests, stale reports, compile-only passes, mocks/doubles for persistence claims, disabled buttons, or single network dispatches **never** prove persisted end-state behavior. Report failing checks honestly; if permissions/environment block a critical check without equivalent proof, open with `PARTIAL`/`BLOCKED` (naming impact and attempted paths) and withhold `DONE`.

## 6. Worker Delegation, Value-Driven Convergence & High-Risk Review

- **Default solo (`NO_SUBAGENT_USE`) & two-stage loading**:
  - Work solo (`N = 0`) by default; dispatch workers ONLY when explicitly authorized for the current task.
  - **Stage 1**: Whenever planning, alignment, or execution involves workers (`N >= 1`, concurrency cap `K`, partitioned coding, or worker review — **including `Plan-only`**, excluding solo / `"仅你处理"` / `N = 0` or negated mentions), **MUST read [references/worker-scheduling.md](references/worker-scheduling.md)** BEFORE emitting the 4-line alignment block or planning concurrency.
  - **Stage 2**: Load `waa-agent-delegation` **ONLY** immediately before dispatching an authorized worker, and [references/review-checklist.md](references/review-checklist.md) **ONLY** when dispatching a review worker (never during solo, unauthorized, or `Plan-only` turns; never duplicate delegation schemas or delegate recursively).
  - At **`K = 1`**, dispatch ONLY when host primary-slot yield is confirmed (else solo + active falsification, disclosing why); prompt scheduling is cooperative discipline, **not** a physical upstream rate-limiter.
- **Value-driven two-layer convergence**:
  - **Layer A — Mandatory quality bar (zero cost exemption)**: while the acceptance target is unmet, verifiable in-scope real defects remain, any §3 floor is broken, or critical checks fail/stay unrun, NEVER trade off against time, cost, or marginal value. Keep fixing without a mechanical round cap while making progress; apply §4 Two-Strike on repeated failure, and return `PARTIAL`/`BLOCKED` on ambiguity, blockers, or zero progress. Never disguise `尚未证实` as cleared or reuse a prior review pass after edits.
  - **Layer B — Post-target stop-rule**: activates **only** after Layer A clears and the latest check finds no new blocking defect — **stop editing by default**. Weigh non-blocking improvements (`后续维护隐患`, `纯偏好`, opportunistic refactors) by marginal value vs. regression risk and blast radius; list low-value/high-risk ideas as optional follow-ups instead of spinning rounds.
- **Recommended high-risk review *(single source of truth)***: for **high-risk persistence/schema/data writes, permission/role/authz or external-boundary changes, or formal milestone sign-offs**, recommend manual new-session `waa-engineering-review` (noting same-session blind-spot risk) while leaving the choice (new-session review, same-session review, or proceeding) strictly to the user. Never impose a mandatory new-session block, never disguise internal completion or worker review as `新会话独立验收`, and omit extra ceremony on ordinary low-risk tasks.

## 7. Non-Developer Chinese Delivery Contract

Deliver plain-Chinese results intelligible without reading code:
1. **Status & outcome**: open with `DONE`/`PARTIAL`/`BLOCKED` and the plain-language result (withhold `DONE` if any critical check failed/blocked/unverified). On high-risk changes per §6, add one concise note recommending manual new-session `waa-engineering-review` (omit on low-risk tasks).
2. **Root cause & scope**: root cause, touched scope, any justified §3 strategy substitution, and confirmation that pre-existing changes stayed intact.
3. **Evidence & `~10s` cue**: final-state evidence (explicitly tagging real isolated storage vs. mocks/doubles) plus a `~10s` human-eye UI check cue.
4. **Verbatim worker-review echo (only if worker review ran)**: echo verbatim in chat the exact original requirements and chronological mid-task decisions sent to the review worker (state gaps honestly without credentials; never write verbatim quotes into public tracked repos or private vaults).
5. **Boundaries, rework & optional notes**: disclose unverified boundaries, declared load limits, and untouched Layer B follow-ups; summarize non-obvious rework/pivots in one factual line (`现象 → 改变了什么 → 结果`); after a deep-module refactor clarifying a durable core concept when `GLOSSARY.md` exists, offer separate authorization to sync it. Append **at most 1 optional line** noting manual `waa-engineering-capture` **ONLY** after a Two-Strike pivot or internal review catch-and-rework (`0` cues on smooth deliveries).
6. **High-risk handoff & external-review delivery *(on-demand)***: **MUST read [references/delivery-handoff.md](references/delivery-handoff.md)** whenever (a) delivering high-risk changes per §6, (b) the user requests a cross-session handoff packet, or (c) the user supplies external review feedback / a review `.md` report or explicitly authorizes appending delivery records to a `.md` file. Omit on ordinary daily low-risk tasks.

## 8. Preview Safety & Hard Boundaries

- **Preview & temporary services**: identify pre-existing user previews first (reusing grants no close authority). Record `PID + process start time + listening port + working directory` for each self-started server; on finish/cancel, re-verify all four fields, stop **only** self-started services, confirm temporary ports closed, and confirm pre-existing previews stay alive. Leave ambiguous processes untouched and report them; never batch-kill by name.
- **Hard prohibitions**: strictly `0` access to `~/.config/waa-engineering/` or any private experience vault; never auto-invoke `waa-engineering-review`, `waa-engineering-capture`, or `waa-engineering-evolve`; never auto-commit, push, or clean disk; skip per-action logs.
