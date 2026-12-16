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

Choose intervention depth from explicit user depth directives and causal structure, never by habit or line count. Before planning structural refactors, silently check for existing `GLOSSARY.md` (or multi-context `GLOSSARY-MAP.md` for relevant contexts) and relevant `docs/adr/` (plus `src/<context>/docs/adr/` if multi-context): if absent, **proceed silently** (never ask to create them); when present, follow glossary terminology and surface ADR conflicts explicitly only when real friction justifies reopening (never silently override an ADR):

- **Minimal hotfix (`最小止血`)**: when directed to minimize blast radius, deliver a clean targeted fix without refactoring surrounding structure, and disclose any residual structural debt honestly.
- **Isolated literal, copy, or style tweak**: make a single-point edit unless the value comes from a shared broken generator (fix the generator instead).
- **Duplicated logic or repeated missed edits**: verify first whether callers obey **one shared domain rule** or are **coincidental lookalikes across distinct business policies or roles**. Unify a shared rule (`one decision in one place`) and migrate callers; **never** force-merge distinct business policies or roles even when syntax looks 80% similar, and reject speculative abstractions for imaginary futures.
- **Shallow pass-through sprawl & pure-function fragmentation -> deep-module consolidation**: weight deepening by YAGNI priority (`user-named target > recent git log --oneline hotspots > wider scan`). When reading or changing one domain concept forces bouncing across thin pass-through wrappers whose interfaces are nearly as complex as their bodies, or across tiny pure helpers split solely for unit tests while real bugs hide in the calling orchestration layer (poor locality), collapse unnecessary indirection into one **deep module** behind a small, clean caller interface. Apply the **deletion test**: if removing a layer concentrates complexity instead of pushing business logic onto callers, collapse it—while still never merging distinct business policies or roles.
- **Dependency-calibrated seams & private internal seams**: introduce an external interface seam or adapter ONLY when `>= 2` concrete implementations exist or are immediately needed—calibrate by dependency category (`in-process` -> merge directly; `local-substitutable` -> internal seam with local test stand-in; `remote-owned` -> ports & adapters across network boundary; `true external` -> injected port + test mock). Keep **internal test seams private**: never expose internal seams on the module's public interface, and reject single-implementation pass-through ports.
- **Design It Twice (zero-subagent, deep-module / shared-contract only)**: trigger **ONLY** before a **deep-module refactor** or **multi-caller shared-contract redesign** (NEVER on `最小止血`, single-point bugfixes, or isolated copy/style edits). Frame constraints and dependency categories first, then internally draft **2 structurally contrasting module shapes** (e.g., minimal 1–3 entry-point interface vs caller-ergonomic default path or explicit ports-&-adapters seam) and compare them on caller simplicity, bug locality, test seam cost, and blast radius. When differences are purely internal technical trade-offs on an authorized reversible task, **decide autonomously and proceed** (briefly noting the rejected shape in delivery); pause with a compact plain-Chinese trade-off table and one clear recommendation **only** when product semantics branch or the user asked to plan first (`Plan-only`).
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
- **Lean reuse hierarchy & prototype-to-production discipline**: follow `delete broken complexity -> existing project helpers -> stdlib/platform features -> installed dependencies` (never add a new dependency for a few lines of logic). When implementing an approved UI prototype into real project code, treat the prototype strictly as a visual/behavioral spec—build with existing project components, design tokens, and installed libraries instead of embedding via `<iframe>`, copy-pasting throwaway prototype CSS/scripts, or replacing/duplicating an already-installed competing library without explicit request.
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

## 6. Worker Delegation Gate, Convergence & User-Chosen Review

- **Default solo (`NO_SUBAGENT_USE`) & on-demand scheduling gate**:
  - Default to working solo (`N = 0`); NEVER dispatch any subagent unless explicitly authorized for the current task.
  - **Two-stage on-demand loading (decoupled)**:
    1. Whenever planning, pre-work alignment, or execution involves workers (`N >= 1`, concurrency cap `K`, partitioned coding, or review workers — **including `Plan-only`**, and **excluding** solo / `"仅你处理"` / `N = 0` or negated worker mentions), you **MUST** read [references/worker-scheduling.md](references/worker-scheduling.md) **before** emitting the 4-line alignment block or planning concurrency/roles.
    2. Load `waa-agent-delegation` **ONLY** immediately before actually dispatching an explicitly authorized worker (and read [references/review-checklist.md](references/review-checklist.md) ONLY when dispatching a review worker). Never load `waa-agent-delegation` during solo (`N = 0`), unauthorized, or `Plan-only` turns; never duplicate delegation packet schemas here or delegate recursively.
  - At **`K = 1`**, never dispatch unless host primary-slot yield is confirmed (otherwise run solo + adversarial self-check and disclose why); prompt-level scheduling is cooperative discipline, **not** a physical upstream rate-limiter.
- **Progress-gated unbounded convergence**:
  - Continue fixing without a mechanical round cap while verifiable in-scope real defects remain and each round makes real progress.
  - **Never** loop on pure style preferences, imaginary load beyond declared scale, ceremonial tests, or ungrounded abstractions.
  - Apply §4's Two-Strike premise re-audit after two consecutive failed fixes sharing an assumption—never blind-spin without new evidence or a justified mechanism change.
  - Hand back to the user on product ambiguity, permission/environment blockers, or inability to make further real progress.
  - **Never** disguise `尚未证实` as "defects cleared", and **never** reuse an older version's review pass for a modified target.
- **Recommended (user-chosen) review for high-risk changes**: for **high-risk persistence writes, permission/role/authz changes, or formal milestone sign-offs**, **recommend** an uninvolved clean-session independent acceptance review (`waa-engineering-review` invoked manually by the user in a new session) and briefly note same-session shared-context blind-spot risk—**leaving the final choice (clean-session independent review, same-session review, or proceeding directly) strictly to the user** (never impose a mandatory new-session block). `waa-engineering` **MUST NEVER** auto-invoke `waa-engineering-review` and **MUST NEVER** disguise internal completion, internal worker review, or same-session checks as clean-session independent acceptance (`新会话独立验收`). Ordinary low-risk daily tasks add **zero** extra review or cross-session handoff ceremony.

## 7. Non-Developer Chinese Delivery Contract

Deliver structured Chinese results intelligible without reading source code:

1. **Status & acceptance target**: open with `DONE`, `PARTIAL`, or `BLOCKED` and state the plain-language acceptance target outcome (withhold `DONE` whenever any critical check failed, was blocked, or remained unverified). For high-risk persistence writes, permission/role/authz changes, or formal milestone sign-offs, add one concise Chinese note recommending manual new-session `waa-engineering-review` (noting same-session blind-spot risk) while clarifying the user may choose same-session review instead—never disguising internal completion or worker review as `新会话独立验收` (omit on ordinary low-risk daily tasks).
2. **Root cause & touched scope**: explain the root cause and actual scope changed, explicitly confirming pre-existing workspace changes remain intact.
3. **Primary behavioral evidence & ~10s check cue**: report final-state evidence, explicitly tagging real isolated storage vs mocks/doubles, plus a **~10s human-eye check cue** for UI changes so the user can inspect directly without reading code.
4. **Verbatim review-input echo (when worker review ran)**: echo verbatim the exact original user requirements and chronological mid-task decisions that the review worker received so the user can spot any omission in seconds (state untransferable gaps honestly without leaking credentials; emit verbatim quotes strictly in chat—never write them into the public repository or private vault).
5. **Boundaries, load, rework & optional capture cue**: disclose unverified boundaries, declared load limits, and pending product decisions; if a non-obvious rework or premise pivot occurred, include one factual line (`现象 → 改变了什么 → 结果`); if a deep-module refactor clarified a durable core domain concept and `GLOSSARY.md` already exists in the repo, fold in one concise note offering separate authorization to sync `GLOSSARY.md` (without stacking extra trailing cues). Append **at most 1 optional trailing line** noting the user may invoke `waa-engineering-capture` **ONLY** when a Two-Strike pivot or internal review catch-and-rework occurred (`0` capture cues on smooth deliveries).
6. **Cross-session verbatim handoff packet (on user request, or proactively attached on high-risk tasks in case the user chooses new-session review)**: omit completely on ordinary daily low-risk tasks. Whenever the user requests a cross-session handoff packet—or proactively on high-risk tasks covering **high-risk persistence/schema/data writes, permission/role/authz or external-boundary changes, or formal milestone sign-offs** where the user may choose manual new-session `waa-engineering-review`—provide a ready-to-paste chat handoff block (never auto-invoke `waa-engineering-review` and never disguise internal completion as `新会话独立验收`), containing: (a) the user's **verbatim** original prompt; (b) every mid-task user decision **verbatim in chronological order** (never substitute your own paraphrase or summary—state gaps explicitly if unavailable or unsafe to transfer); (c) workspace path and content-based target version fingerprint; (d) pre-existing modifications before the task plus complete current uncommitted change state (`staged / unstaged / untracked / deleted`); and (e) primary evidence locations and explicit delivery claims to verify. Emit verbatim quotes strictly in chat—never into the public repository or private vault.

## 8. Preview Safety & Hard Boundaries

- **Preview & temporary services**: identify pre-existing user previews before launching anything; reusing one grants no close authority. For every self-started temporary server, record `PID + process start time + listening port + working directory`. On completion or cancellation, re-verify all four identity fields, stop **only** self-started services, confirm the temporary port is closed, and confirm pre-existing user previews remain alive. Leave ambiguous processes untouched with an explicit report; never batch-kill by process name.
- **Hard prohibitions**: strictly `0` access to any private experience vault or its config pointer file; never auto-invoke `waa-engineering-review`, `waa-engineering-capture`, or `waa-engineering-evolve`; never auto-commit, push, or clean disk; skip per-action logs.
