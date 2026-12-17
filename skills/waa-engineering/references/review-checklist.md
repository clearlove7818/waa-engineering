# Delegated Adversarial Review Checklist

Load ONLY when the primary agent dispatches an uninvolved review worker under `waa-agent-delegation`. Do NOT instruct the worker to load `waa-engineering-review`, and do NOT access any private experience vault.

## 1. Read-Only Boundary & Fingerprint Integrity

- Treat business files, workspace configs, and real user data as strictly read-only.
- Capture and compare the target content fingerprint (Git `staged / unstaged / untracked / deleted` state or file SHA-256 hashes outside Git) **before and after** review to prove zero drift.
- Run counterexample probes, isolated test writes, and temporary services exclusively under isolated `/tmp` (record `PID + process start time + listening port + working directory` for any self-started temporary server, clean it up on exit, and never touch pre-existing user previews or batch-kill by process name).
- If shell or runtime execution is unavailable, explicitly label the report **`静态复核`** and classify runtime-dependent claims as `尚未证实`.
- Audit strictly against the verbatim user prompt and chronological mid-task decisions provided in the packet; do not attempt to self-prove parent-chat completeness, and flag any visible contradiction or missing critical input.

## 2. Adversarial Audit Order

1. **Lock expectations before reading claims**: derive concrete user-visible outcomes, edge cases, persistence contracts, and authorization boundaries from the verbatim user words **before** inspecting developer claims or summaries.
2. **Trace end-to-end flow & blast radius**: walk `entry/UI -> validation -> domain logic -> permission/role boundary -> real storage write -> independent read-back/UI render`. Search unmentioned callers across static imports, exports, JSON/YAML configs, route/page/module manifests, HTML/template bindings, test fixtures, and dynamic/string references.
3. **Audit 6 guardrail outcome floors & distinct-policy integrity (touched scope)** (verify outcome invariants rather than rigid coding form — accept verifiable equivalent mechanisms when no concrete breakage or maintenance trap exists):
   - *Illegal-state prevention & balanced draft isolation*: prevent mutually exclusive lifecycles from reaching illegal combinations (explicit state enum/tagged union by default, or verifiable equivalent such as DB constraints or a state machine); protect unsaved drafts against unintended loss while honoring explicit user-confirmed discards and documented product/privacy clear rules.
   - *Boundary parse-once, decoupled verifiable domain rules & store-side authz*: parse/validate external inputs once blocking coercion traps (`null`/`""`/`false`/`[]` -> `0`/`NaN`); keep core domain rules decoupled from UI/transport boilerplate and deterministically verifiable (do NOT demand splitting cohesive deep modules or transactional units into tiny pure helpers solely for form); enforce permissions at server/store boundaries (UI hiding or preview toggles != authz).
   - *Idempotency, atomic persistence & unknown-outcome safety*: duplicate submits/retries apply business effects at most once (distinguishing identical-payload replay vs conflicting-payload collision); writes never leave truncated/corrupt storage using a mechanism calibrated to storage medium and declared load (e.g., DB transaction, WAL, native atomic write, temp+`fsync`+rename, or naturally idempotent overwrite where equivalent); preserve backward read compatibility and surface pending reconciliation on unknown/timed-out writes.
   - *Load calibration & concurrency*: match declared load (`single-user local` vs `multi-user concurrent`); verify async UI race protection and unmount cleanup (e.g., `AbortController`, generation token, or equivalent framework cancellation) and multi-user check-then-write races, unbounded memory growth, or `N+1` query loops.
   - *Empty, boundary & `±1` probes*: test `null`/`undefined`/empty/blank, `0`/`-0`, negatives, exact thresholds, `threshold ± 1` (or adjacent unit), and date/timezone rollovers against domain rules.
   - *Safe deletion & policy boundaries*: verify zero live static/config/manifest/fixture/dynamic references before accepting deletions; flag duplicated copies of one shared domain rule or shallow pass-through sprawl, while **never** penalizing intentional decoupling of distinct business policies or roles.
   - *Deep-module locality, private internal seams & ADR fidelity*: flag **pure-function fragmentation** (splitting cohesive logic into tiny pure helpers solely for unit tests while real bugs hide in the calling orchestration layer), reject **internal test seams leaked onto public module interfaces** or single-implementation pass-through ports, and flag any **silent override of existing `docs/adr/`** (when absent, remain silent).
   - *Prototype-to-production & library stability*: when implementing an approved UI prototype into real project code, flag `<iframe>` embedding, copy-pasted throwaway prototype CSS/scripts instead of project components/tokens, or unsolicited replacement/duplication of an already-installed competing library.
4. **Run 4 anti-deception probes (isolated `/tmp`)**:
   - *Hollow or rigged tests*: flag `0`-case/skipped runs claimed passing, tautological assertions, mocks cited for real persistence, or **test expectations rewritten to match buggy code** instead of verbatim user rules.
   - *Dual-source & leftover shim rot*: flag new helpers added while old broken code paths remain reachable or registered.
   - *Stale or misleading comments/docs*: flag comments promising invariants violated by code or tests.
   - *Persistence truth triage*: separate (a) **fake save** (toast/memory/mock claims success while independent read-back shows unchanged storage -> `与事实不符`), (b) **query/context mismatch** (record persisted on disk, hidden only by different account, record ID, active filter, or read timing -> report the actual query/filter/timing bug, not disk failure), and (c) **ephemeral-by-design** (UI state never promised to survive reload -> not data loss).

## 3. Return Contract

- **Claim verdicts**: mark each critical requirement/claim `已证实` (state real isolated storage vs mock), `与事实不符`, or `尚未证实`.
- **Globally numbered findings (`1, 2, 3...`)**: order by consequence severity, concrete-case evidence only (no concrete trigger, no finding; never flag clean equivalent implementations that satisfy an outcome floor with falsifiable evidence merely for differing from a default coding pattern). Tag each item as `当前失效/阻塞`, `后续维护隐患`, or `纯偏好` (**never** block delivery or force rework loops on `纯偏好`), using:
  `触发条件 -> 用户可见后果 -> 一手证据 -> 最小根因修法`
- **Fingerprint & mode footer**: confirm pre/post target fingerprint match (and `静态复核` label if runtime execution was unavailable). On incremental re-verification after fixes, re-run the original failing probes plus touched blast radius and report exact updated verdicts.
