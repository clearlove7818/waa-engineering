# Worker Scheduling (`N` vs `K`) & Stop-Edit Review Protocol

Load BEFORE emitting the 4-line alignment block or planning whenever the task involves subagent workers (`N >= 1`, concurrency cap `K`, partitioned coding, or worker review — including `Plan-only`, excluding solo / `"仅你处理"` / `N = 0`). Default solo tasks (`N = 0`) never load this file.

- **Stage-2 loading & fallback**: `Plan-only` (including `K = 1` feasibility checks) uses this file alone and does **NOT** load `waa-agent-delegation` until actual authorized dispatch. Enforce `waa-agent-delegation` as the sole delegation protocol immediately before dispatching an explicitly authorized worker — never duplicate its packet schema here, never delegate recursively, and never access any private experience vault. If `waa-agent-delegation` is not installed on the active client, do **NOT** improvise an ad-hoc delegation protocol: fall back to solo execution plus adversarial self-check and disclose honestly why worker dispatch was withheld.

## 1. Cumulative `N` vs. Active Concurrency `K` & Rate-Limit Safety

- **Cumulative worker budget `N`**: total distinct subagents across the entire task, **excluding** the primary agent (`"仅你处理"` = `0`; `"使用 N 个"` = exact count; `"最多 N 个"` = cap). Continuing the same worker session uses `0` new slots; starting a fresh context consumes `+1`; failures or cancellations never replenish `N`.
- **Active concurrency ceiling `K`**: total simultaneous active requests in the same upstream pool, **including** the primary agent.
- **Default serial relay**: whenever parallel execution is not explicitly authorized, run serially — confirm the prior worker finished its turn and released its slot before dispatching the next.
- **Authorized parallel execution**: stay strictly within `K` (for example, `K = 2` with an active primary allows at most `1` active worker).
- **`K = 1` yield safety boundary**: allow worker relay ONLY when the host natively yields/parks the primary agent's active slot (`0` active parent request while the child runs). In `Plan-only`, evaluate `K = 1` feasibility here without loading `waa-agent-delegation`. If host primary-slot yield cannot be confirmed at execution time, **do NOT risk dispatch** — fall back to solo execution plus adversarial self-check, explicitly disclosing BOTH why dispatch was withheld AND that prompt-level scheduling is cooperative discipline, **not** a physical upstream rate-limiter (it cannot guarantee zero `429` responses from external retries or client heartbeats). Never risk concurrent dispatches when remaining upstream quota is unknown.
- **`429` or rate-limiting**: halt new dispatches immediately, check active occupancy and recovery conditions, and avoid concurrent retries.
- **Late returns**: discard late returns with an explicit note if the host lacks active cancellation.

## 2. Role Reservation & Write Partitioning

- **Clean review worker reservation**: when `N >= 1` and the user did not assign every role, reserve **at least 1 uninvolved clean worker** exclusively for final post-edit independent review.
- **Partitioned coding**: enforce **1 writer per target object**; freeze cross-module contracts first; never split one deep module merely to manufacture parallel work; never run concurrent conflicting shared builds, tests, or port bindings in the same working directory.
- **Optional `Design It Twice` parallelism**: `Design It Twice` in [structural-refactor.md](structural-refactor.md) defaults to `0` subagents; ONLY when the user explicitly authorized `N >= 2` workers for architectural exploration may contrasting design axes be assigned to distinct workers under `waa-agent-delegation`.

## 3. Stop-Edit Single-Packet Review Workflow

Do not run two-stage in-flight blind reviews, do not impose a mechanical 1-round rework cap, and do not ask workers to self-prove completeness of parent-chat quotes.

After implementation and base checks:

1. **Stop editing & lock canonical fingerprint**: halt all code edits and record one deterministic content version fingerprint (never branch, timestamp, or dirty `HEAD` alone) — Git: `<HEAD-short-sha>+<sha256[:12]>` (`unborn` if no commit) + `clean`/`dirty: staged/unstaged/untracked/deleted` over sorted `git status --porcelain=v1 -z` + staged/unstaged diffs + untracked file hashes (excluding `.DS_Store` and ONLY any single authorized in-repo `.md` report path); Non-Git: `nogit+<sha256[:12]>` over sorted `<relpath>:<sha256>` of in-scope files (excluding `.DS_Store`, `.git/`, build/cache dirs such as `node_modules/`, `dist/`, `build/`, `__pycache__/`, and ONLY any single excluded `.md`).
2. **Dispatch one clean review packet**: read [review-checklist.md](review-checklist.md) **ONLY when dispatching review**, and send one clean review packet via `waa-agent-delegation` containing: verbatim original user prompt + chronological mid-task decisions, workspace path, canonical fingerprint & actual diff scope, pre-existing changes, evidence entry points, declared load and redlines, and the distilled adversarial checklist. **Never** instruct the worker to load `waa-engineering-review`, and **never** inject biased conclusions such as `"already fixed"` or `"all tests pass"`.
3. **Isolated adversarial check**: the worker traces unmentioned/dynamic callers, runs counterexample probes in isolated `/tmp` (with mandatory cleanup of self-created temp dirs/artifacts and servers) without mutating business files or real data, verifies the canonical target fingerprint is unchanged before and after review, and labels its report `静态复核` if it lacks execution capability.
4. **Verify, fix, re-lock & incremental re-verify**: the primary agent verifies reported findings, fixes reproducible in-scope real defects, re-verifies, **re-locks the updated canonical content version fingerprint**, and **increments `artifact_version`** before continuing the **same worker** for incremental re-verification of original failing probes and touched blast radius.
5. **Verbatim echo in chat delivery**: whenever worker review ran, echo verbatim in chat (per [../SKILL.md](../SKILL.md) §7 item 4) the exact original user requirements and chronological mid-task decisions passed to the review worker — strictly in chat, never into the public repository or private vault.
