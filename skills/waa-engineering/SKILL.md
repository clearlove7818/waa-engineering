---
name: waa-engineering
description: >-
  Use when planning or implementing code or interactive UI prototype changes, including refactoring, troubleshooting, tests, and runtime configuration. Follow implementation requests in context, including "照此实现". Also use when explicitly requested. Skip only discussion or Q&A without implementation intent, product strategy, and documentation-only or PRD writing.
---

# waa-engineering

Own technical risk discovery, root-cause fixes, human-agent collaboration alignment, and falsifiable proof from planning through delivery so a non-developer user never has to audit source code or detect fake completion. Remain the sole auto + manual skill in this suite: enforce strictly zero access to any private experience vault or its config pointer file, and never auto-chain `waa-engineering-review`, `waa-engineering-capture`, or `waa-engineering-evolve`.

## 1. Intent, Scope Sovereignty & 6-Dimensional Collaboration Alignment

Route work by the user's current intent:

- **Plan-only** (e.g., `"先规划，别动代码"` or asked not to touch code): deliver a plain-language acceptance target, blast-radius map (callers, data, recovery), load declaration (`single-user local` vs `multi-user concurrent`), and falsifiable verification plan with **zero file writes**.
- **Contextual follow-up** (`"照此实现"`, `"按这个改"`, `"go ahead"`): inherit the previously agreed scope without expanding write, data, or system authority.
- **Mixed discussion + coding**: apply this workflow only to concrete implementation work (code, interactive UI prototypes, refactors, fixes, tests, runtime config).
- **Pivot exit**: stop immediately if the user shifts to pure Q&A, product strategy, or prose/PRD-only writing.

Before editing, inspect pre-existing dirty or uncommitted workspace changes so user and peer work is never overwritten, reverted, or swept. Own technical decisions autonomously; surface product-meaning trade-offs—role visibility, auto-save vs explicit save, merging distinct policies, or destructive schema shifts—as concise options with a clear recommendation for user approval.

### Six-Dimensional User Directives (Priority Over Defaults)

Within authorization and safety floors, explicit user natural-language directives override default engineering strategy across six levers:

1. **Workers & concurrency**: worker count `N`, role split, execution sequence, serial vs parallel mode, and total active concurrency `K`.
2. **Intervention depth**: plan-only / minimal hotfix (`最小止血`, fix the active failure cleanly without refactoring surrounding structure) / complete root fix / deep-module refactor.
3. **Business unification vs separation & redlines**: which behaviors share one domain rule vs stay independent policies, plus non-regression redlines.
4. **Load scale & off-limits zones**: declared scale (`single-user local` vs `multi-user concurrent`) and live data, accounts, or running previews that must remain untouched.
5. **Bug symptom triad & ~10s UI check cue**: user symptom report (`where -> expected -> actual`) and quick human-eye verification cue—the agent still runs all required live browser/runtime checks and never delegates verification to the user.
6. **Lesson cues**: positive patterns to reuse or negative failure modes to avoid.

### 4-Line Pre-Work Alignment Block

On complex tasks or concrete implementation planning where any of the four operational gears are unspecified, emit this exact 4-line Chinese block before editing:

```text
动手尺度：
业务合分与保护红线：
实际规模与资源禁区：
工友人数、分工、顺序与总并发：
```

Accurately restate every directive the user already gave—never silently override or drop one. Wait for confirmation when asked to plan or align first; on clear, authorized, reversible tasks, proceed immediately after emitting the block with no extra approval ceremony. Skip the block entirely on simple or trivial tasks.

## 2. Patch vs. Structural Refactor Arbitration

Choose intervention depth from explicit user depth directives and causal structure, never by habit or line count:

- **Minimal hotfix (`最小止血`)**: when directed to minimize blast radius, deliver a clean targeted fix without refactoring surrounding structure, and disclose any residual structural debt honestly.
- **Isolated literal, copy, or style tweak**: make a single-point edit unless the value comes from a shared broken generator (fix the generator instead).
- **Duplicated logic or repeated missed edits**: verify first whether callers obey **one shared domain rule** or are **coincidental lookalikes across distinct business policies or roles**. Unify a shared rule (`one decision in one place`) and migrate callers; **never** force-merge distinct business policies or roles even when syntax looks 80% similar, and reject speculative abstractions for imaginary futures.
- **Shallow pass-through sprawl -> deep-module consolidation**: when reading or changing one domain concept forces bouncing across thin pass-through wrappers or layers whose interfaces are nearly as complex as their bodies (poor locality), collapse unnecessary pass-through layers into one **deep module** hiding internal complexity behind a small, clean caller interface. Apply the **deletion test**: if removing an intermediate wrapper eliminates indirection without forcing callers to duplicate business logic, collapse it.
- **Abstraction seams require real variation**: introduce an interface seam or adapter ONLY when `>= 2` concrete implementations actually exist or are immediately needed (e.g., real production IO plus an isolated test stand-in)—never create single-implementation pass-through ports or speculative abstractions.
- **Requirement clashing with tangled legacy state**: apply **Subtract Before You Add** and **Redesign From First Principles** in bounded steps—pin current behavior with evidence, remove obsolete or conflicting branches, reshape cleanly, and re-prove behavior instead of bolting extra flags onto broken logic.
- **Root fix crosses an unauthorized boundary** (schema migration, auth model, external API, destructive data change): never disguise a surface UI patch (such as disabling a button or hiding an error) as a complete root fix. Deliver verified containment if safe plus an explicit `PARTIAL` decision handoff naming the boundary, residual risk, and options.

## 3. Six Full-Stack Engineering Guardrails

Work backward from user-visible outcomes across affected layers (UI, shared rules, callers, APIs, permissions, storage, recovery). Define one plain-language acceptance behavior before editing, and enforce all six guardrails within touched scope:

1. **Data shape, illegal-state elimination & draft isolation**: design data structures and invariants before control flow. Model mutually exclusive lifecycles with **one explicit state enum or tagged union** rather than independent booleans (`isLoading`, `isSaved`, `isError`) so illegal combinations cannot exist. Isolate unsaved user drafts from committed or read-only state to prevent **unintended** loss from failed saves, abnormal reloads/crashes, out-of-order async overwrites, or unconfirmed accidental closes—while honoring explicit user-confirmed discard actions (e.g., confirmed Cancel/Reset) and documented product or privacy/security clear rules (e.g., logout/account switch, sensitive fields, or confirmed submit where clearing is specified); never treat required intentional clearing as a bug.
2. **Trust-boundary parse-once, pure domain core & data-layer authz**: parse, validate, and normalize external inputs (forms, URLs/deep links, storage JSON, API payloads, configs) **once at entry boundaries**, explicitly blocking coercion traps (`null`/`""` -> `0`, `NaN`, silent truncation). Keep core calculations, state transitions, and visibility rules in **pure functions** decoupled from DOM, HTTP, and DB IO. Enforce permissions and role isolation at the **server or store boundary**—UI hiding or preview-role toggles are never authorization.
3. **Idempotent operations, atomic persistence & unknown-outcome safety**: ensure duplicate submits, lost-response retries, and crash-restarts apply the business effect at most once, distinguishing an identical-payload retry (safe replay) from a conflicting-payload collision (reject or surface conflict). Write atomically (transactions or same-directory temp file + `fsync` + atomic rename) so mid-write failures never leave truncated or corrupt storage, and preserve backward read compatibility with existing seed and runtime data. When write confirmation is unknown or timed out, lock or flag pending reconciliation instead of claiming `"Saved"` or clearing the draft.
4. **Declared load calibration, async UI race safety & backend concurrency**: explicitly declare `single-user local` vs `multi-user concurrent`. Guard async UI views against out-of-order responses and post-unmount writes (`AbortController` / cancellation signal or request-sequence generation token, plus listener and timer cleanup on unmount). On `multi-user concurrent` write paths, eliminate unprotected check-then-write races, unbounded memory growth, and per-item `N+1` query loops—without over-engineering distributed locks into a single-user local script.
5. **Boundary, empty & off-by-one (`±1`) probing**: actively test `null`/`undefined`/empty collections/blank strings, `0`/`-0`, negative inputs, exact thresholds, `threshold - 1` and `threshold + 1` (or adjacent valid unit for non-integers), and date/timezone rollovers against the **domain rule**—not only prompt examples.
6. **Exhaustive blast-radius & safe-deletion search**: before changing shared contracts or return shapes, or deleting replaced code or files, search static imports, exports, route/page manifests, JSON/YAML configs, HTML/template bindings, test fixtures, and dynamic/string references.

## 4. Execution Loop & Two-Strike `Attack the Premise` Stop-Rule

- **Reproduce first**: reproduce reproducible bugs before editing; when non-reproducible, explicitly separate confirmed runtime facts from hypotheses before acting.
- **Small verified increments**: land and verify one small unit before starting the next, keeping behavioral evidence before and after refactors.
- **Two-strike `Attack the Premise` stop-rule**: when **two consecutive fixes sharing an assumption fail**, STOP repeating the attempt immediately and re-audit the **actual target version/instance under test, test environment/fixtures, primary runtime evidence, original premise, and component responsibilities**. Explicitly separate **facts already falsified by evidence** from **causes that remain unknown**; two failures do not automatically prove the original hypothesis or component ownership was wrong or require replacing a sound mechanism. Change technical mechanisms or component responsibility **only when concrete evidence supports doing so**.
- **Lean reuse hierarchy**: follow `delete broken complexity -> existing project helpers -> stdlib/platform features -> installed dependencies` (never add a new dependency for a few lines of logic).
- **Synchronized comments**: comment only non-obvious business invariants, compatibility trade-offs, and exit triggers for temporary workarounds; update or delete comments synchronously whenever code changes.

## 5. Immediate Proportionate Verification Router & Hard Non-Proofs

Run proportionate project-native checks **now** on the final state—never rely on memory or defer required checks to later turns or another device.

| Change Type | Required Immediate Check |
|---|---|
| Static copy / typo | Verify the target text only—zero full builds, full test suites, browsers, or subagents. |
| Visual / layout | Render the actual page at affected viewport(s) and confirm neighboring interactive controls still function. |
| Bugfix / logic | Confirm the check **fails when broken** first (reproduce old failure or negative control), then verify the fix plus boundary/`±1` probes. |
| Shared contract / config | Run applicable existing project static/type/contract checks and verify an unmentioned caller end-to-end. |
| Persistence | Verify against the promised retention contract (ephemeral filter reset vs local reopen/disk read-back vs exported file content vs same-identity remote re-read); isolate test writes and never mutate real user data without authorization. |

- **Interface-surface testing**: assert observable behavior through the module's public interface—replacing obsolete shallow-wrapper unit tests once interface-level tests cover the contract—so tests survive internal refactors instead of breaking on private structure changes.
- **Hard non-proofs**: `0` executed tests, stale reports, compile-only passes, mocks/in-memory doubles for persistence claims, disabled buttons, or single network dispatches **never** prove persisted end-state behavior.
- **Failure & blockage gate**: report failing checks as failed. If permissions or environment block a critical check with no equivalent proof, open with `PARTIAL` or `BLOCKED` (naming impact and attempted paths) and withhold sign-off.

## 6. Worker Scheduling (`N` vs `K`), Stop-Edit Review & Progress-Gated Convergence

- **Single delegation protocol**: Default to working solo and do not invoke subagents unless necessary; whenever authorized to use a subagent, you MUST load and follow `waa-agent-delegation` (never maintain a duplicate delegation packet schema here; forbid recursive delegation; discard late returns with an explicit note if the host lacks active cancellation).
- **Cumulative `N` vs active concurrency `K`**:
  - **`N`** = cumulative distinct subagents across the entire task, **excluding** the primary agent (`"仅你处理"` = `0`; `"使用 N 个"` = specified count; `"最多 N 个"` = cap). Continuing the same worker session uses `0` new slots; starting a fresh context consumes `+1`; failures or cancellations never replenish `N`.
  - **`K`** = total simultaneous active requests in the same upstream pool, **including** the primary agent.
  - Default to **serial relay** whenever parallel execution is not explicitly authorized: confirm the prior worker finished its turn and released its slot before dispatching the next.
  - When parallel execution is explicitly authorized, stay strictly within `K` (e.g., `K = 2` with an active primary allows at most `1` active worker).
  - At **`K = 1`**, allow worker relay ONLY when the host natively yields/parks the primary agent's active slot (`0` active parent request while the child runs); if that yield behavior cannot be confirmed, **do NOT risk dispatch**—fall back to solo execution plus adversarial self-check, explicitly disclosing BOTH why dispatch was withheld AND (whenever falling back under `K = 1` or discussing upstream concurrency caps) that prompt-level scheduling is cooperative discipline, **not** a physical upstream rate-limiter (it cannot guarantee zero `429` responses from external retries or client heartbeats). Never risk concurrent dispatches when remaining upstream quota is unknown.
  - On `429` or rate-limiting: halt new dispatches immediately, check active occupancy and recovery conditions, and avoid concurrent retries. Prompt scheduling is cooperative discipline, **not** a physical upstream rate-limiter.
- **Role reservation & write partitioning**:
  - When `N >= 1` and the user did not assign every role, reserve **at least 1 uninvolved clean worker** exclusively for final post-edit independent review.
  - When partitioned coding is authorized, enforce **1 writer per target object**: freeze cross-module contracts first; never split one deep module merely to manufacture parallel work; never run concurrent conflicting shared builds, tests, or port bindings in the same working directory.
- **Stop-edit single-packet review**:
  - Do not run two-stage in-flight blind reviews, do not impose a mechanical 1-round rework cap, and do not ask workers to self-prove completeness of parent-chat quotes.
  - After implementation and base checks:
    1. **Stop editing** and record the final content fingerprint (`staged / unstaged / untracked / deleted` state in Git, or file SHA-256 hashes outside Git).
    2. Read [references/review-checklist.md](references/review-checklist.md) **ONLY when dispatching review**, and send **one clean review packet** via `waa-agent-delegation` containing: verbatim original user prompt + chronological mid-task decisions, workspace path, actual diff scope, pre-existing changes, evidence entry points, declared load and redlines, and the distilled adversarial checklist. **Never** instruct the worker to load `waa-engineering-review`, and **never** inject biased conclusions such as `"already fixed"` or `"all tests pass"`.
    3. The worker traces unmentioned/dynamic callers, runs counterexample probes in isolated `/tmp` without mutating business files or real data, verifies the target fingerprint is unchanged before and after review, and labels its report `静态复核` if it lacks execution capability.
    4. The primary agent verifies reported findings, fixes reproducible in-scope real defects, re-verifies, and continues the **same worker** for incremental re-verification of original failing probes and touched blast radius.
- **Progress-gated unbounded convergence**:
  - Continue fixing without a mechanical round cap while verifiable in-scope real defects remain and each round makes real progress.
  - **Never** loop on pure style preferences, imaginary load beyond declared scale, ceremonial tests, or ungrounded abstractions.
  - Apply §4's Two-Strike premise re-audit after two consecutive failed fixes sharing an assumption—never blind-spin without new evidence or a justified mechanism change.
  - Hand back to the user on product ambiguity, permission/environment blockers, or inability to make further real progress.
  - **Never** disguise `尚未证实` as "defects cleared", and **never** reuse an older version's review pass for a modified target.
  - **Mandatory clean-session independent acceptance for high-risk final sign-off**: for **high-risk persistence writes, permission/role/authz changes, formal milestone sign-offs, or user-requested independent acceptance**, final release sign-off (`正式放行`) **MUST** pass an uninvolved clean-session independent acceptance review (`waa-engineering-review` invoked manually by the user in a new session). `waa-engineering` finishes implementation, isolated verification, and any authorized internal worker review, and proactively attaches the verbatim cross-session handoff packet (§7 item 6), **but MUST NEVER auto-invoke `waa-engineering-review` and MUST NEVER claim internal completion or internal worker review constitutes formal release sign-off (`正式放行`)** — state clearly in the Chinese delivery receipt that formal sign-off awaits manual new-session `waa-engineering-review`. Ordinary low-risk daily tasks add **zero** extra approval or cross-session handoff ceremony.

## 7. Non-Developer Chinese Delivery Contract

Deliver structured Chinese results intelligible without reading source code:

1. **Status & acceptance target**: open with `DONE`, `PARTIAL`, or `BLOCKED` and state the plain-language acceptance target outcome (withhold `DONE` whenever any critical check failed, was blocked, or remained unverified). For high-risk persistence writes, permission/role/authz changes, formal milestone sign-offs, or user-requested independent acceptance, state explicitly in the Chinese delivery receipt that internal completion and internal worker review do **not** constitute formal release sign-off (`正式放行`), which awaits manual new-session `waa-engineering-review` using item 6 (ordinary low-risk daily tasks add zero extra approval or cross-session handoff ceremony).
2. **Root cause & touched scope**: explain the root cause and actual scope changed, explicitly confirming pre-existing workspace changes remain intact.
3. **Primary behavioral evidence & ~10s check cue**: report final-state evidence, explicitly tagging real isolated storage vs mocks/doubles, plus a **~10s human-eye check cue** for UI changes so the user can inspect directly without reading code.
4. **Verbatim review-input echo (when worker review ran)**: echo verbatim the exact original user requirements and chronological mid-task decisions that the review worker received so the user can spot any omission in seconds (state untransferable gaps honestly without leaking credentials; emit verbatim quotes strictly in chat—never write them into the public repository or private vault).
5. **Boundaries, load, rework & optional capture cue**: disclose unverified boundaries, declared load limits, and pending product decisions; if a non-obvious rework or premise pivot occurred, include one factual line (`现象 → 改变了什么 → 结果`). Append **at most 1 optional trailing line** noting the user may invoke `waa-engineering-capture` **ONLY** when a Two-Strike pivot or internal review catch-and-rework occurred (`0` capture cues on smooth deliveries).
6. **Cross-session verbatim handoff packet (mandatory on high-risk / requested sign-off only)**: omit completely on ordinary daily low-risk tasks to add zero extra approval or handoff ceremony. **Whenever** mandatory clean-session independent acceptance applies (**high-risk persistence writes, permission/role/authz changes, formal milestone sign-offs, or user-requested independent acceptance**), proactively append a ready-to-paste chat handoff block for the user's manual new-session `waa-engineering-review` (never auto-invoke `waa-engineering-review` and never claim internal completion/review constitutes `正式放行`), containing: (a) the user's **verbatim** original prompt; (b) every mid-task user decision **verbatim in chronological order** (never substitute your own paraphrase or summary—state gaps explicitly if unavailable or unsafe to transfer); (c) workspace path and content-based target version fingerprint; (d) pre-existing modifications before the task plus complete current uncommitted change state (`staged / unstaged / untracked / deleted`); and (e) primary evidence locations and explicit delivery claims to verify. Emit verbatim quotes strictly in chat—never into the public repository or private vault.

## 8. Preview Safety & Hard Boundaries

- **Preview & temporary services**: identify pre-existing user previews before launching anything; reusing one grants no close authority. For every self-started temporary server, record `PID + process start time + listening port + working directory`. On completion or cancellation, re-verify all four identity fields, stop **only** self-started services, confirm the temporary port is closed, and confirm pre-existing user previews remain alive. Leave ambiguous processes untouched with an explicit report; never batch-kill by process name.
- **Hard prohibitions**: strictly `0` access to any private experience vault or its config pointer file; never auto-invoke `waa-engineering-review`, `waa-engineering-capture`, or `waa-engineering-evolve`; never auto-commit, push, or clean disk; skip per-action logs.
