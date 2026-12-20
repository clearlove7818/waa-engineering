# High-Risk Cross-Session Handoff & External-Review Delivery Protocol

Load ONLY when: (a) delivering **high-risk changes** (high-risk persistence/schema/data writes, permission/role/authz or external-boundary changes, or formal milestone sign-offs), (b) the user explicitly requests a **cross-session handoff packet**, or (c) the user supplies **external review feedback / a review `.md` report** or explicitly authorizes **appending delivery records to a `.md` file**. Omit completely on ordinary daily low-risk tasks. Maintain strictly `0` access to `~/.config/waa-engineering/` or any private experience vault, and never auto-invoke `waa-engineering-review`, `waa-engineering-capture`, or `waa-engineering-evolve`.

## 1. Cross-Session Verbatim Handoff Packet & Canonical Content Version Fingerprint

Provide a ready-to-paste chat handoff block whenever the user requests one — or proactively on high-risk tasks covering persistence/schema/data writes, permission/role/authz or external-boundary changes, or formal milestone sign-offs where the user may choose manual new-session `waa-engineering-review` (never auto-invoke `waa-engineering-review` and never disguise internal completion or internal worker review as `新会话独立验收`):

- **(a) Verbatim original prompt**: include the user's exact original requirements verbatim.
- **(b) Chronological mid-task decisions**: include every mid-task user decision **verbatim in chronological order** (never substitute your own paraphrase or summary; state gaps explicitly if unavailable or unsafe to transfer).
- **(c) Workspace & target version**: workspace path and the **canonical content version fingerprint** computed by the recipe below.
- **(d) Workspace change inventory**: pre-existing modifications before the task plus complete current uncommitted change state (`staged / unstaged / untracked / deleted`).
- **(e) Claims & evidence**: primary evidence locations and explicit delivery claims to verify.

Emit verbatim user quotes strictly in chat — never write them into public tracked repository files or private vaults.

When emitting a proactive high-risk handoff packet to a non-developer user, place it at the end under a clearly separated optional heading (e.g., `可选：跨会话独立复核交接包（仅当你打算另开新会话复核时整段复制；直接沿用本结果可忽略）`, or a collapsible `<details>` block where host Markdown supports it) so technical hashes never overwhelm the plain-Chinese delivery summary.

### Canonical Content Version Fingerprint (Exact Recipe)

Compute one deterministic content-based fingerprint for every delivery lock, handoff packet, and review boundary — **never** use branch name, wall-clock timestamp, or `HEAD` SHA alone when the working tree is dirty:

- **Git workspace**: `<HEAD-short-sha>+<sha256[:12]>` (use `unborn` if no commit exists yet) plus explicit working-tree state (`clean` vs. `dirty: staged/unstaged/untracked/deleted`), where `<sha256[:12]>` is the first 12 lowercase hex chars of SHA-256 over the deterministic concatenation of:
  1. Sorted entries from `git status --porcelain=v1 -z` (excluding `.DS_Store` and **ONLY** any single explicitly authorized in-repo `.md` report path under §3 Guardrail #4),
  2. Staged (`git diff --cached`) and unstaged (`git diff`) diffs (excluding that same single authorized in-repo `.md` report path if tracked), and
  3. Sorted `<relpath>:<sha256>` file hashes of all untracked non-ignored files (excluding `.DS_Store` and that single authorized in-repo `.md` report path).
- **Non-Git workspace**: `nogit+<sha256[:12]>`, where `<sha256[:12]>` is the first 12 lowercase hex chars of SHA-256 over sorted `<relpath>:<sha256>` entries of all in-scope non-ignored files (excluding `.DS_Store`, `.git/`, build/cache dirs such as `node_modules/`, `dist/`, `build/`, `__pycache__/`, and **ONLY** any single explicitly authorized in-workspace `.md` report path).

## 2. External Review Response, Compaction Recovery & Independent Verification

When responding to external review findings (pasted in chat or read from a user-supplied `.md` report):

- **Stateless same-task inheritance**: within the same session for the same task, inherit confirmed requirements, acceptance baseline, scope, redlines, and declared load without creating persistent state files.
- **Compaction recovery**: after context compaction (or any suspected session truncation/task shift), **re-read this file (`delivery-handoff.md`) from disk** and re-confirm the active `.md` binding state, authorization scope, and baseline requirements from disk (existing `.md` history where safe) or directly from the user before editing code or appending any delivery record.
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
3. **Canonical Path Safety, Vault Isolation & Quote Hygiene**:
   - Accept plain Markdown (`.md`) paths ONLY (never HTML/CDN or non-`.md`).
   - **Before** writing or binding, canonically normalize the candidate path (expand leading `~`, collapse lexical `./` and `../` segments, and resolve symlinks on existing path prefixes where safe, without creating directories or probing vaults) and confirm **zero overlap** with: business files, tests, configs, `GLOSSARY.md`, `GLOSSARY-MAP.md`, `docs/adr/`, `src/<context>/docs/adr/`, or `~/.config/waa-engineering/` / private experience vault paths (`01-待复盘/`, `02-已归结/`, `03-演进记录/`, `F-*`/`E-*` — **still NEVER reading `~/.config/waa-engineering/loop_root`** or probing any vault). Refuse invalid, non-`.md`, or overlapping paths (leave untouched and do not bind), ask for a separate `.md` path, and output safely in chat.
   - Never write credentials, API keys, tokens, or secrets into the `.md` file; inside a public tracked repository, condense verbatim user quotes into neutral acceptance statements while keeping technical facts and verification evidence complete.
4. **Out-of-Repo Preferred & Git-Fingerprint Pollution Guard**:
   - Strongly recommend placing shared or bound `.md` report files **outside** the audited Git repository (and outside private vaults) so appending records never dirties `git status` or invalidates the locked delivery fingerprint.
   - If the user explicitly insists on an in-repo non-business `.md` path (passing Guardrail #3's canonical overlap check and public-repo quote hygiene), explicitly exclude **that exact single `.md` report path** from the locked business diff and canonical content version fingerprint, and name the excluded path in the delivery record so external review verifies the identical business scope.
5. **Strict Append-Only, Read-Before-Append, Source-Distinguished Heading, Read-Back & Stop-Edit**:
   - **Create-if-absent & mandatory read-before-append**: create the `.md` file only when absent; whenever the file exists, read it first from disk to verify existing headings and derive the next monotonically increasing round number `<N>` (e.g., `max existing 交付与整改记录 round + 1`, or `1` if none exist yet).
   - **Zero alteration of prior history**: NEVER overwrite, edit, reword, annotate inline, check off, truncate, or delete any existing content in the `.md` file (especially prior external audit sections).
   - **Append only at EOF** under a clear, non-verdict **source-distinguished heading**:
     `## 交付与整改记录 · 第 <N> 轮 · <YYYY-MM-DD>`
     including: delivery status (`DONE` / `PARTIAL` / `BLOCKED` — **never** `可放行` or `新会话独立验收`), locked canonical target content fingerprint and touched business scope (noting any excluded in-repo report path), item-by-item verified fixes and firsthand counterevidence for disputed items, fresh behavioral verification evidence (real isolated storage vs. mocks), and unverified boundaries or open decisions.
   - **Mandatory post-write read-back**: Immediately read back the `.md` file from disk to confirm persistence, completeness, and **100% byte preservation of all prior content**. If write or read-back fails, never claim disk persistence — disclose the exact failure honestly and deliver the full record in chat.
   - **Concise chat receipt**: Once read-back succeeds, return a concise plain-Chinese chat summary instead of duplicating the full entry — stating delivery status, round number, fixed/disputed counts, written `.md` path + authorization state (`当轮单次` / `本任务持续绑定，可随时切换或取消`), appended heading, read-back confirmation, locked canonical fingerprint, and `~10s` UI check cue when applicable.
   - **Stop-edit freeze (`交付停笔`) & serial handoff**: Immediately **stop editing business code** after locking the final canonical fingerprint and completing delivery/append so subsequent external review inspects the exact frozen state. Never write concurrently to the same `.md` file while an external reviewer is writing, and never auto-invoke `waa-engineering-review`.
