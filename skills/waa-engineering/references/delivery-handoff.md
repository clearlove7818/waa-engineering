# High-Risk Cross-Session Handoff & External-Review Delivery Protocol

Load BEFORE editing and on delivery ONLY when: (a) starting or delivering **high-risk changes** (high-risk persistence/schema/data writes, permission/role/authz or external-boundary changes, or formal milestone sign-offs), (b) the user explicitly requests a **cross-session handoff packet**, or (c) the user supplies **external review feedback / a review `.md` report**, has an active `.md` binding, or explicitly authorizes **appending delivery records to a `.md` file**. Omit only when none of (a)–(c) apply. Maintain strictly `0` access to `~/.config/waa-engineering/` or any private experience vault, and never auto-invoke `waa-engineering-review`, `waa-engineering-capture`, or `waa-engineering-evolve`.

## 1. Cross-Session Verbatim Handoff Packet & Canonical Content Version Fingerprint

Provide a ready-to-paste chat handoff block whenever the user requests one — or proactively on high-risk tasks covering persistence/schema/data writes, permission/role/authz or external-boundary changes, or formal milestone sign-offs where the user may choose manual new-session `waa-engineering-review` (never auto-invoke `waa-engineering-review` and never disguise internal completion or internal worker review as `新会话独立验收`):

- **(a) Verbatim original prompt**: include the user's exact original requirements verbatim.
- **(b) Chronological mid-task decisions**: include every mid-task user decision **verbatim in chronological order** (never substitute your own paraphrase or summary; explicitly state `"无中途变更决议（confirmed none）"` when zero mid-task decisions occurred, and state gaps explicitly if any decision is unavailable or unsafe to transfer).
- **(c) Workspace, target version & declared constraints**: workspace path, the **canonical content version fingerprint** computed by the recipe below, and the declared load (`single-user local` vs. `multi-user concurrent`), non-regression redlines, and priorities.
- **(d) Workspace change inventory & baseline**: pre-existing dirty-tree modifications captured before the task started plus complete current uncommitted change state (`staged / unstaged / untracked / deleted`), noting any off-limits resources tied to the declared load, redlines, and priorities.
- **(e) Claims & evidence**: primary evidence locations and explicit delivery claims to verify.

Emit verbatim user quotes strictly in chat — never write them into any file (tracked or untracked) inside a public repository or private vault.

When emitting a proactive high-risk handoff packet to a non-developer user, place it at the end under a clearly separated optional heading (e.g., `可选：跨会话独立复核交接包（仅当你打算另开新会话复核时整段复制；直接沿用本结果可忽略）`, or a collapsible `<details>` block where host Markdown supports it) so technical hashes never overwhelm the plain-Chinese delivery summary.

### Canonical Content Version Fingerprint (Exact Recipe)

Compute one deterministic content-based fingerprint for every delivery lock, handoff packet, and review boundary — **never** use branch name, wall-clock timestamp, or `HEAD` SHA alone when the working tree is dirty:

- **Git workspace**: `(<HEAD-short-sha>|unborn)+<sha256[:12]>` plus explicit working-tree state (`clean` vs. `dirty: <comma-joined active subset in fixed order staged,unstaged,untracked,deleted>`).
  - `<HEAD-short-sha>` = `git rev-parse --short=7 HEAD` (`unborn` if no commit exists yet).
  - Run all Git commands with `LC_ALL=C git --no-pager -c core.quotepath=false -c diff.noprefix=false -c diff.mnemonicPrefix=false`.
  - Excluded paths `<excl>`: `.DS_Store` at any depth (`':(exclude).DS_Store' ':(exclude)**/.DS_Store'` plus exact path post-filter) and **ONLY** any single explicitly authorized in-repo non-business `.md` report `<md_rel>` under §3 Guardrail #4 (`':(literal,exclude)<md_rel>'` plus exact repo-relative path post-filter).
  - Build 4 byte streams:
    1. `S1` from `git status --porcelain=v1 -z -uall`, parsed into atomic records keeping 2-NUL-token `R`/`C` rename/copy pairs (`XY new\0old\0`) together as one record (`XY path\0` for all others), filtering out `<excl>` (by `new` path on `R`/`C`), sorted lexicographically by raw bytes and joined (`b"".join(records)`);
    2. `S2c` = raw bytes of `git diff --cached --no-ext-diff --no-color -- . <excl>` (omit `HEAD` so both born and `unborn` branches work);
    3. `S2u` = raw bytes of `git diff --no-ext-diff --no-color -- . <excl>`;
    4. `S3` from `git ls-files --others --exclude-standard -z` (filtering out `<excl>`), hashing each repo-relative POSIX `<relpath>` as raw-byte lowercase SHA-256 hex for regular files or `l:<sha256(UTF-8 readlink target)>` for symlinks, formatted as UTF-8 `<relpath>:<digest>\0`, sorted by UTF-8 `<relpath>` bytes and joined.
  - Clean vs. dirty digest: when `S1`, `S2c`, `S2u`, and `S3` are all empty (`b""`), state is `clean` and `<sha256[:12]>` is `e3b0c44298fc` (`sha256(b"")[:12]`); otherwise state is `dirty: <comma-joined active subset in fixed order staged,unstaged,untracked,deleted>` and `<sha256[:12]>` is the first 12 lowercase hex chars of SHA-256 over decimal-byte-length-framed `f"{len(S1)}:".encode()+S1 + f"{len(S2c)}:".encode()+S2c + f"{len(S2u)}:".encode()+S2u + f"{len(S3)}:".encode()+S3`.
- **Non-Git workspace**: `nogit+<sha256[:12]>` over UTF-8 `b"".join(f"{relpath}:{digest}\0".encode("utf-8") ...)` sorted by POSIX `<relpath>` UTF-8 bytes (`<digest>` = raw-byte lowercase SHA-256 hex for regular files or `l:<sha256(UTF-8 readlink target)>` for symlinks), excluding exact filename `.DS_Store`, any single explicitly authorized in-workspace `.md` report `<md_rel>`, and any directory segment in the **closed set** `{.git, .hg, .svn, node_modules, dist, build, out, target, .next, .nuxt, .turbo, .cache, __pycache__, .pytest_cache, .mypy_cache, .ruff_cache, .venv, venv, coverage}`.

## 2. External Review Response, Compaction Recovery & Independent Verification

When responding to external review findings (pasted in chat or read from a user-supplied `.md` report):

- **Stateless same-task inheritance**: within the same session for the same task, inherit confirmed requirements, acceptance baseline, scope, redlines, and declared load without creating persistent state files.
- **Compaction recovery**: after context compaction (or any suspected session truncation/task shift), **re-read this file (`delivery-handoff.md`) from disk** and re-confirm the active `.md` binding state, authorization scope, and baseline requirements from disk (existing `.md` history where safe) or directly from the user before editing code or appending any delivery record. **Never** reconstruct or emit `"verbatim"` user quotes from compacted session summaries — if original wording is unavailable, state the gap explicitly or ask the user to re-supply it.
- **Verify findings firsthand before editing**: check every reported finding directly against live code, runtime behavior, and confirmed user requirements:
  - *Confirmed real defect or unverified gap*: fix at root cause and prove with fresh falsifiable evidence.
  - *False positive, misdiagnosis, or finding conflicting with confirmed user requirements*: **never** blindly modify working code to appease external feedback; document concrete firsthand code/runtime counterevidence so the user or subsequent review can arbitrate on facts.

## 3. Authorized `.md` Delivery-Record Append Protocol

Apply all five guardrails whenever a `.md` report path is involved in multi-round external-review delivery:

1. **Read ≠ Write Authorization**: Supplying a `.md` review report path to read feedback authorizes **reading only** — it NEVER authorizes writing or appending to that file. Without explicit write authorization, deliver your findings and response in chat with **zero report-file writes**.
2. **Unbound Default, Single-Round vs. Explicit Ongoing Binding**:
   - *Unbound default*: chat-only output (zero persistent report-file writes).
   - *Single-round write path*: designating a `.md` path without explicit ongoing wording (e.g., `"把本次交付记录追加到 <路径>.md"`) authorizes **this round only** and does **NOT** silently bind subsequent rounds.
   - *Explicit ongoing task-scoped binding*: designating a `.md` path with explicit ongoing wording (e.g., `"持续追加到 <路径>.md"`, `"后续交付沿用 <路径>.md"`) binds that **exact** `.md` path for subsequent same-session rounds of **this same task**. Echo the bound path and authorization state in every concise chat receipt; the user may switch paths or revoke back to chat-only at any time.
   - *Strict termination & append-only rule*: binding ends immediately on switching tasks, explicit close (e.g., `验收通过，收口` / `结束交付`), or entering a new session. Delivery records are **strictly append-only** — **never overwrite an existing `.md` file** (create only if absent; if the file exists, mandatory read-before-append and compute a monotonically increasing round `<N>` from existing headings).
3. **2-Phase Canonical Path Safety, Vault Isolation & Quote Hygiene**:
   - Accept plain Markdown (`.md`) paths ONLY (never HTML/CDN or non-`.md`).
   - Enforce **2-phase path safety** **before** writing or binding:
     - *Phase 1 (lexical check, zero-stat)*: expand leading `~` and collapse lexical `./` and `../` segments purely in memory; immediately refuse **without calling `stat`/`realpath` or probing disk** if the normalized path hits `~/.config/waa-engineering/` (never read `~/.config/waa-engineering/loop_root`) or private experience vault patterns (`01-待复盘/`, `02-已归结/`, `03-演进记录/`, `F-*`/`E-*`), or is non-`.md`.
     - *Phase 2 (`realpath` symlink check, zero `mkdir`)*: resolve symlinks via `realpath` on existing non-vault prefixes only (without creating directories) and **re-check zero overlap** with business files, tests, configs, `GLOSSARY.md`, `GLOSSARY-MAP.md`, `docs/adr/`, `src/<context>/docs/adr/`, `~/.config/waa-engineering/`, and private vault patterns (`01-待复盘/`, `02-已归结/`, `03-演进记录/`, `F-*`/`E-*`).
     - Refuse invalid, non-`.md`, or overlapping paths (leave untouched and do not bind), ask for a separate `.md` path, and output safely in chat.
   - Never write credentials, API keys, tokens, or secrets into the `.md` file; for **any file (tracked or untracked) inside a public repository or private vault**, never write verbatim user quotes — condense them into neutral acceptance statements while keeping technical facts and verification evidence complete.
4. **Out-of-Repo Preferred & Git-Fingerprint Pollution Guard**:
   - Strongly recommend placing shared or bound `.md` report files **outside** the audited Git repository (and outside private vaults) so appending records never dirties `git status` or invalidates the locked delivery fingerprint.
   - If the user explicitly insists on an in-repo non-business `.md` path (passing Guardrail #3's canonical overlap check and public-repo quote hygiene), explicitly exclude **that exact single `.md` report path** from the locked business diff and canonical content version fingerprint, and name the excluded path in the delivery record so external review verifies the identical business scope.
5. **Strict Append-Only, Sole Writer, Read-Before-Append, Source-Distinguished Heading, Read-Back & Stop-Edit**:
   - **Sole `.md` writer**: the primary agent is the **sole `.md` report writer**; workers treat all `.md` report paths strictly read-only and never write or append to them.
   - **Create-if-absent & mandatory read-before-append**: create the `.md` file only when absent; whenever the file exists, read it first from disk to scan `^## ` headings while **ignoring fenced code blocks (`` ``` `` / `~~~`)**, and compute `<N> = max(current_session_round_for_task, max_existing_交付与整改记录_round + 1)` (or `1` on round 1 when no prior `交付与整改记录` heading exists).
   - **Zero alteration of prior history**: NEVER overwrite, edit, reword, annotate inline, check off, truncate, or delete any existing content in the `.md` file (especially prior external audit sections).
   - **Append only at EOF** under a clear, non-verdict **source-distinguished heading**:
     `## 交付与整改记录 · 第 <N> 轮 · <YYYY-MM-DD>`
     including: delivery status (`DONE` / `PARTIAL` / `BLOCKED` — **never** `可放行` or `新会话独立验收`), locked canonical target content fingerprint and touched business scope (noting any excluded in-repo report path), item-by-item verified fixes and firsthand counterevidence for disputed items, fresh behavioral verification evidence (real isolated storage vs. mocks), and unverified boundaries or open decisions.
   - **Mandatory post-write read-back**: Immediately read back the `.md` file from disk to confirm persistence, completeness, and **100% byte preservation of all prior content**. If write or read-back fails, never claim disk persistence — disclose the exact failure honestly and deliver the full record in chat.
   - **Concise chat receipt**: Once read-back succeeds, return a concise plain-Chinese chat summary instead of duplicating the full entry — stating delivery status, round number, fixed/disputed counts, written `.md` path + authorization state (`当轮单次` / `本任务持续绑定，可随时切换或取消`), appended heading, read-back confirmation, locked canonical fingerprint, and `~10s` UI check cue when applicable, **while preserving all chat-only §7 items** (including §7.4 verbatim worker-review echo when worker review ran, plus any required high-risk/optional notes, expressed in natural plain Chinese without leaking internal section/layer codes).
   - **Stop-edit freeze (`交付停笔`) & serial handoff**: Immediately **stop editing business code** after locking the final canonical fingerprint and completing delivery/append so subsequent external review inspects the exact frozen state. Never write concurrently to the same `.md` file while an external reviewer is writing, and never auto-invoke `waa-engineering-review`.
