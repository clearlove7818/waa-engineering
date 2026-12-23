# Delegated Adversarial Review Checklist

Load ONLY when the primary agent dispatches an uninvolved review worker under `waa-agent-delegation`. Do NOT instruct the worker to load `waa-engineering-review`, and do NOT access any private experience vault.

## 1. Read-Only Boundary, Ephemeral `/tmp` Cleanup & Fingerprint Integrity

- Treat business files, workspace configs, `.md` delivery/review report files, and real user data as strictly read-only (the primary agent is the sole `.md` report writer).
- Capture and compare the **canonical content version fingerprint** **before and after** review to prove zero drift (authoritative wire spec in [delivery-handoff.md](delivery-handoff.md) §1 and [worker-scheduling.md](worker-scheduling.md) §3 Step 1):
  - *Git*: `(<HEAD-short-sha>|unborn)+<sha256[:12]>` (`git rev-parse --short=7 HEAD`, or `unborn` if no commit) + `clean` / `dirty: <comma-joined active subset in fixed order staged,unstaged,untracked,deleted>`, using `LC_ALL=C git --no-pager -c core.quotepath=false -c diff.noprefix=false -c diff.mnemonicPrefix=false`, excluding `.DS_Store` (`':(exclude).DS_Store' ':(exclude)**/.DS_Store'` + post-filter) and ONLY any single explicitly authorized in-repo non-business `.md` report `<md_rel>` (`':(literal,exclude)<md_rel>'` + post-filter), across `S1` (`git status --porcelain=v1 -z -uall`, keeping paired `R`/`C` records `XY new\0old\0` atomic, filtered by `new` path, raw-byte sorted), `S2c` (`git diff --cached --no-ext-diff --no-color -- . <excl>`, omitting `HEAD`), `S2u` (`git diff --no-ext-diff --no-color -- . <excl>`), and `S3` (`git ls-files --others --exclude-standard -z` hashed as raw-byte SHA-256 hex or `l:<sha256(UTF-8 readlink target)>`, formatted as UTF-8 `<relpath>:<digest>\0` sorted by UTF-8 `<relpath>` bytes); clean `e3b0c44298fc` when all 4 empty, else SHA-256[:12] over `len:bytes`-framed `S1+S2c+S2u+S3`.
  - *Non-Git*: `nogit+<sha256[:12]>` over UTF-8 `<relpath>:<digest>\0` sorted by POSIX `<relpath>` UTF-8 bytes, excluding `.DS_Store`, any single authorized `<md_rel>`, and the closed set `{.git, .hg, .svn, node_modules, dist, build, out, target, .next, .nuxt, .turbo, .cache, __pycache__, .pytest_cache, .mypy_cache, .ruff_cache, .venv, venv, coverage}`.
- Run counterexample probes, isolated test writes, and temporary services exclusively inside a dedicated per-run `/tmp` directory (record `PID + process start time + listening port + working directory` for any self-started temporary server), enforcing all **3 Layer 2 isolation guards**:
  1. **SQLite/file-DB copy isolation**: copy repo SQLite or file-backed DBs to `/tmp` before opening so zero `-wal`/`-shm` or file-mutation drift touches the audited repo.
  2. **Cache/build redirection & zero-worktree rule**: disable or redirect caches out of the repo (`PYTHONDONTWRITEBYTECODE=1`, `TMPDIR=/tmp/...`, `pytest -p no:cacheprovider`, `CARGO_TARGET_DIR=/tmp/...`, `jest --no-cache`, `tsc --noEmit --incremental false`, isolated `/tmp` file copy or `file://` ESM imports — **never** `git worktree`).
  3. **Blocked `/tmp` fail-closed rule**: if `/tmp` writes or runtime execution are blocked, **NEVER** write inside the audited repo as a fallback — downgrade runtime-dependent checks to `静态复核` / `尚未证实` and disclose the exact block.
- On completion, failure, or abort, stop **only** self-started servers AND remove **all** self-created `/tmp` temp directories and artifacts, confirming cleanup and unchanged target fingerprint (never touch pre-existing user previews or user files; never batch-kill by process name).
- If shell or runtime execution is unavailable, explicitly label the report **`静态复核`** and classify runtime-dependent claims as `尚未证实`.
- Audit strictly against the verbatim user prompt and chronological mid-task decisions provided in the packet; do not attempt to self-prove parent-chat completeness, and flag any visible contradiction or missing critical input.

## 2. Adversarial Audit Order

1. **Lock expectations before reading claims**: derive concrete user-visible outcomes, edge cases, persistence contracts, and authorization boundaries from the verbatim user words **before** inspecting developer claims or summaries.
2. **Trace end-to-end flow & blast radius**: walk `entry/UI -> validation -> domain logic -> permission/role boundary -> real storage write -> independent read-back/UI render`. Search unmentioned callers across static imports, exports, JSON/YAML configs, route/page/module manifests, HTML/template bindings, test fixtures, and dynamic/string references.
3. **Audit G1–G6 outcome floors (Single Source of Truth: [../SKILL.md](../SKILL.md) §3)**:
   - Enforce every G1–G6 outcome floor defined in [../SKILL.md](../SKILL.md) §3 across touched scope:
     - *G1*: illegal-state prevention & draft balance;
     - *G2*: parse-once coercion safety (`null`/`""`/`false`/`[]` -> `0`/`NaN`, silent truncation), decoupled verifiable domain core & server/store authz;
     - *G3*: separate idempotency vs. crash atomicity (`same-directory` unique temp file + `fsync` + atomic rename, DB transaction/WAL, or storage-native atomic write), backward compatibility & unknown-outcome safety;
     - *G4*: declared load, async UI race/unmount cleanup & multi-user races (check-then-write, shared fixed temp filenames, `N+1` queries, unbounded memory growth);
     - *G5*: boundary/empty/`±1` probing (`null`/`undefined`/empty/blank, `0`/`-0`, negatives, exact thresholds, `threshold ± 1`/adjacent unit, and date/timezone rollovers);
     - *G6*: exhaustive blast-radius & safe deletion.
   - Judge **outcome invariants** rather than rigid coding form: accept verifiable equivalent mechanisms when no concrete breakage or maintenance trap exists, and **never** penalize intentional decoupling of distinct business policies or roles.
4. **Review-specific structural & integration deltas**:
   - *Deep-module locality & anti-pure-function-fragmentation*: flag **pure-function fragmentation** (splitting cohesive logic into tiny pure helpers solely for unit tests while real bugs hide in the calling orchestration layer), duplicated copies of one shared domain rule, and shallow pass-through sprawl; never demand splitting cohesive deep modules or transactional units solely for form.
   - *Private internal test seams*: reject **internal test seams leaked onto public module interfaces** and single-implementation pass-through ports — **exempting** single-production-adapter `remote-owned` / `true external` boundary ports (1 production adapter + isolated test double, per [structural-refactor.md](structural-refactor.md) §3).
   - *Silent `docs/adr/` fidelity*: flag any **silent override of existing `docs/adr/`** (or `src/<context>/docs/adr/`); when absent, remain silent without flagging absence.
   - *Prototype-to-production & library stability*: when implementing an approved UI prototype into real project code, flag `<iframe>` embedding, copy-pasted throwaway prototype CSS/scripts instead of existing components/tokens, or unsolicited replacement/duplication of an already-installed competing library.
5. **Run all 4 anti-deception probes (isolated `/tmp`)**:
   - *Hollow or rigged tests*: flag `0`-case/skipped runs claimed passing, tautological assertions, mocks cited for real persistence, or **test expectations rewritten to match buggy code** instead of verbatim user rules.
   - *Dual-source & leftover shim rot*: flag new helpers added while old broken code paths remain reachable or registered.
   - *Stale or misleading comments/docs*: flag comments promising invariants violated by code or tests.
   - *Persistence truth triage*: separate (a) **fake save** (toast/memory/mock claims success while independent read-back shows unchanged storage -> `与事实不符`), (b) **query/context mismatch** (record persisted on disk, hidden only by different account/identity, record ID, active filter, or read timing -> report the actual query/filter/timing bug, not disk failure), and (c) **ephemeral-by-design** (UI state never promised to survive reload -> not data loss).

## 3. Return Contract

- **Handshake & opening status line (`waa-agent-delegation` alignment)**:
  - Honor the pre-execution handshake (`ACCEPTED`) whenever required by the packet; if a prerequisite, capability, scope, or permission prevents starting **before execution begins**, do not start and return the exact pre-execution root-cause label (`BLOCKED` | `MISSING_CAPABILITY` | `CAPABILITY_OUT_OF_SCOPE` | `PLATFORM_PERMISSION_BLOCKED`).
  - On delivery, place the status token (`ACCEPTED / <DONE|PARTIAL|FAILED>`) immediately after any packet-declared `mandatory_reply_prefix` (or on line 1 when none is declared), following the active `waa-agent-delegation` packet's identity and completion fields without redefining its schema here.
  - If runtime execution, `/tmp` isolation, or `/tmp` cleanup is blocked **after execution begins**, do not claim `BLOCKED` retroactively or return `DONE`: return `ACCEPTED / PARTIAL` with a concrete `Safest next action`, plus `Requested-form substitution` whenever substituting `静态复核` for runtime verification.
- **3-state claim verdicts**: mark each critical requirement/claim `已证实` (state real isolated storage vs. mock), `与事实不符`, or `尚未证实`.
- **Globally numbered findings (`1, 2, 3...`)**: order by consequence severity, concrete-case evidence only (no concrete trigger, no finding; never flag clean equivalent implementations that satisfy an outcome floor with falsifiable evidence merely for differing from a default coding pattern). Tag each item as `当前失效/阻塞`, `后续维护隐患`, or `纯偏好` (**never** block delivery or force rework loops on `纯偏好`), using:
  `触发条件 -> 用户可见后果 -> 一手证据 -> 最小根因修法`
- **Pre/post canonical fingerprint & cleanup footer**: confirm pre/post canonical target fingerprint match, removal of all self-created `/tmp` temp directories/artifacts and stop of any self-started temp servers, and include the `静态复核` label if runtime execution was unavailable (returning `ACCEPTED / PARTIAL` with `Safest next action` — plus `Requested-form substitution` when substituting `静态复核` for runtime verification — if runtime execution or `/tmp` cleanup was blocked after execution began). On incremental re-verification after fixes, re-run the original failing probes plus touched blast radius against the updated locked fingerprint and report exact updated verdicts.
