# Delegated Adversarial Review Checklist

Load ONLY when the primary agent dispatches an uninvolved review worker under `waa-agent-delegation`. Do NOT instruct the worker to load `waa-engineering-review`, and do NOT access any private experience vault.

## 1. Read-Only Boundary, Ephemeral `/tmp` Cleanup & Fingerprint Integrity

- Treat business files, workspace configs, and real user data as strictly read-only.
- Capture and compare the **canonical content version fingerprint** (`<HEAD-short-sha>+<sha256[:12]>` / `unborn` + clean/dirty state, or `nogit+<sha256[:12]>`, per [worker-scheduling.md](worker-scheduling.md) §3 Step 1) **before and after** review to prove zero drift.
- Run counterexample probes, isolated test writes, and temporary services exclusively inside a dedicated per-run `/tmp` directory (record `PID + process start time + listening port + working directory` for any self-started temporary server). On completion, failure, or abort, stop **only** self-started servers AND remove **all** self-created `/tmp` temp directories and artifacts, confirming cleanup and unchanged target fingerprint (never touch pre-existing user previews or user files; never batch-kill by process name).
- If shell or runtime execution is unavailable, explicitly label the report **`静态复核`** and classify runtime-dependent claims as `尚未证实`.
- Audit strictly against the verbatim user prompt and chronological mid-task decisions provided in the packet; do not attempt to self-prove parent-chat completeness, and flag any visible contradiction or missing critical input.

## 2. Adversarial Audit Order

1. **Lock expectations before reading claims**: derive concrete user-visible outcomes, edge cases, persistence contracts, and authorization boundaries from the verbatim user words **before** inspecting developer claims or summaries.
2. **Trace end-to-end flow & blast radius**: walk `entry/UI -> validation -> domain logic -> permission/role boundary -> real storage write -> independent read-back/UI render`. Search unmentioned callers across static imports, exports, JSON/YAML configs, route/page/module manifests, HTML/template bindings, test fixtures, and dynamic/string references.
3. **Audit G1–G6 outcome floors (Single Source of Truth: [../SKILL.md](../SKILL.md) §3)**:
   - Enforce every G1–G6 outcome floor defined in [../SKILL.md](../SKILL.md) §3 across touched scope (illegal-state & draft balance; parse-once coercion safety, decoupled verifiable domain core & server/store authz; separate idempotency vs. crash atomicity, backward compatibility & unknown-outcome safety; declared load, async UI race/unmount cleanup & multi-user races including shared fixed temp filenames; empty/boundary/`±1` probing; exhaustive blast-radius & safe deletion).
   - Judge **outcome invariants** rather than rigid coding form: accept verifiable equivalent mechanisms when no concrete breakage or maintenance trap exists, and **never** penalize intentional decoupling of distinct business policies or roles.
4. **Review-specific structural & integration deltas**:
   - *Deep-module locality & anti-pure-function-fragmentation*: flag **pure-function fragmentation** (splitting cohesive logic into tiny pure helpers solely for unit tests while real bugs hide in the calling orchestration layer), duplicated copies of one shared domain rule, and shallow pass-through sprawl; never demand splitting cohesive deep modules or transactional units solely for form.
   - *Private internal test seams*: reject **internal test seams leaked onto public module interfaces** and single-implementation pass-through ports.
   - *Silent `docs/adr/` fidelity*: flag any **silent override of existing `docs/adr/`** (or `src/<context>/docs/adr/`); when absent, remain silent without flagging absence.
   - *Prototype-to-production & library stability*: when implementing an approved UI prototype into real project code, flag `<iframe>` embedding, copy-pasted throwaway prototype CSS/scripts instead of existing components/tokens, or unsolicited replacement/duplication of an already-installed competing library.
5. **Run all 4 anti-deception probes (isolated `/tmp`)**:
   - *Hollow or rigged tests*: flag `0`-case/skipped runs claimed passing, tautological assertions, mocks cited for real persistence, or **test expectations rewritten to match buggy code** instead of verbatim user rules.
   - *Dual-source & leftover shim rot*: flag new helpers added while old broken code paths remain reachable or registered.
   - *Stale or misleading comments/docs*: flag comments promising invariants violated by code or tests.
   - *Persistence truth triage*: separate (a) **fake save** (toast/memory/mock claims success while independent read-back shows unchanged storage -> `与事实不符`), (b) **query/context mismatch** (record persisted on disk, hidden only by different account/identity, record ID, active filter, or read timing -> report the actual query/filter/timing bug, not disk failure), and (c) **ephemeral-by-design** (UI state never promised to survive reload -> not data loss).

## 3. Return Contract

- **Opening status line (`waa-agent-delegation` alignment)**: open with `ACCEPTED / <DONE|PARTIAL|FAILED>` on the first status line (following the active `waa-agent-delegation` packet's identity and completion fields without redefining its schema here).
- **3-state claim verdicts**: mark each critical requirement/claim `已证实` (state real isolated storage vs. mock), `与事实不符`, or `尚未证实`.
- **Globally numbered findings (`1, 2, 3...`)**: order by consequence severity, concrete-case evidence only (no concrete trigger, no finding; never flag clean equivalent implementations that satisfy an outcome floor with falsifiable evidence merely for differing from a default coding pattern). Tag each item as `当前失效/阻塞`, `后续维护隐患`, or `纯偏好` (**never** block delivery or force rework loops on `纯偏好`), using:
  `触发条件 -> 用户可见后果 -> 一手证据 -> 最小根因修法`
- **Pre/post canonical fingerprint & cleanup footer**: confirm pre/post canonical target fingerprint match, removal of all self-created `/tmp` temp directories/artifacts and stop of any self-started temp servers, and include the `静态复核` label if runtime execution was unavailable. On incremental re-verification after fixes, re-run the original failing probes plus touched blast radius against the updated locked fingerprint and report exact updated verdicts.
