# High-Risk Cross-Session Handoff & External-Review Delivery Protocol

Load BEFORE editing and on delivery ONLY when: (a) starting or delivering **high-risk changes** (high-risk persistence/schema/data writes, permission/role/authz or external-boundary changes, or formal milestone sign-offs), (b) the user explicitly requests a **cross-session handoff packet**, or (c) the user supplies **external review feedback / a review `.md` report**, has an active `.md` binding, or explicitly authorizes **appending delivery records to a `.md` file**. Omit only when none of (a)–(c) apply. Maintain strictly `0` access to `~/.config/waa-engineering/` or any private experience vault, and never auto-invoke `waa-engineering-review`, `waa-engineering-capture`, or `waa-engineering-evolve`.

## 1. Silent `/tmp` Cross-Session Handoff Ticket & Canonical Content Version Fingerprint

On high-risk delivery (persistence/schema/data writes, permission/role/authz or external-boundary changes, or formal milestone sign-offs) or before review handoff, persist a sanitized `0600` `/tmp/waa-handoff-<ws_id>.json` ticket via `scripts/waa_guard.py` (carved out from `SKILL.md` §8 test-probe cleanup; auto-pruned on 24h TTL; never auto-invoke `waa-engineering-review` and never disguise internal completion or worker review as `新会话独立验收`):

```bash
python3 <this_skill_dir>/scripts/waa_guard.py handoff-write --workspace <dir> [--exclude-md <md_rel>] --json-stdin <<'EOF'
{"original_prompt":"...","mid_task_decisions":[],"declared_load":"single-user local","redlines":"...","baseline_dirty":"...","claims":["..."],"evidence_paths":["..."],"compacted_gap":false,"post_edit_verified":true}
EOF
```

- **Zero chat history spam (default)**: do **NOT** print the 50-line verbatim handoff block in chat by default. Instead, append **ONLY 1 ready-to-copy next-step line** at the bottom of the reply:
  `/waa-engineering-review 验收 <项目绝对路径>`（Codex 用 `$waa-engineering-review 验收 <项目绝对路径>`）
- **Explicit text handoff block / fallback**: emit a full chat handoff code block (starting line 1 with `/waa-engineering-review 新会话独立验收`) **ONLY** when (1) the user explicitly requests a text handoff packet (e.g., `打一份文字交接包` or cross-machine transfer), OR (2) Python 3 or `/tmp` write is blocked.
- **Shared 5-part handoff payload (`(a)`–`(e)`)** (populated into `handoff-write` JSON and, when requested/fallback, the chat code block):
  - **(a) Verbatim original prompt** (`original_prompt`): the user's exact original requirements verbatim.
  - **(b) Chronological mid-task decisions** (`mid_task_decisions`): every mid-task user decision **verbatim in chronological order** (never substitute your own paraphrase; explicitly state `"无中途变更决议（confirmed none）"` when zero mid-task decisions occurred; set `compacted_gap: true` and disclose gaps if unavailable or unsafe to transfer).
  - **(c) Workspace, target version & declared constraints**: workspace path, the **canonical content version fingerprint**, `declared_load` (`single-user local` vs. `multi-user concurrent`), `redlines`, and priorities.
  - **(d) Workspace change inventory & baseline**: pre-existing dirty-tree modifications captured before the task (`baseline_dirty`) plus complete current uncommitted change state (`staged / unstaged / untracked / deleted`) and off-limits resources.
  - **(e) Claims & evidence**: primary `evidence_paths`, explicit `claims` to verify, and `post_edit_verified` (`末次改动后实跑验证通过`).

Never write verbatim user quotes into any file (tracked or untracked) inside a public repository or private vault (the `0600` `/tmp/waa-handoff-<ws_id>.json` ticket lives strictly outside the repo/vault in local `/tmp`).

### Canonical Content Version Fingerprint (Deterministic CLI + Compact Wire-Spec Fallback)

Compute one deterministic content-based fingerprint for every delivery lock, handoff ticket, and review boundary — **never** use branch name, wall-clock timestamp, or `HEAD` SHA alone when the working tree is dirty:

- **Primary command**:
  `python3 <this_skill_dir>/scripts/waa_guard.py fingerprint --workspace <dir> [--exclude-md <md_rel>] [--assert-match <fp>]`
- **Graceful inline wire-spec fallback** *(when Python 3 or shell execution is unavailable)*:
  - **Git workspace**: `(<HEAD-short-sha>|unborn)+<sha256[:12]>` (`git rev-parse --short=7 HEAD`, or `unborn` if no commit) + `clean` / `dirty: <comma-joined active subset in fixed order staged,unstaged,untracked,deleted>`. Run all Git commands with `LC_ALL=C git --no-pager -c core.quotepath=false -c diff.noprefix=false -c diff.mnemonicPrefix=false`, excluding `<excl>` = `.DS_Store` at any depth (`':(exclude).DS_Store' ':(exclude)**/.DS_Store'` + exact post-filter) and **ONLY** any single explicitly authorized in-repo non-business `.md` report `<md_rel>` (`':(literal,exclude)<md_rel>'` + exact post-filter). Build 4 byte streams: `S1` from `git status --porcelain=v1 -z -uall` (keeping 2-NUL-token `R`/`C` pairs `XY new\0old\0` atomic, filtered by `new` path, raw-byte sorted); `S2c` = raw bytes of `git diff --cached --no-ext-diff --no-color -- . <excl>` (omit `HEAD`); `S2u` = raw bytes of `git diff --no-ext-diff --no-color -- . <excl>`; `S3` from `git ls-files --others --exclude-standard -z` (filtered by `<excl>`, regular file raw-byte lowercase SHA-256 hex or symlink `l:<sha256(UTF-8 readlink target)>`, formatted as UTF-8 `<relpath>:<digest>\0` sorted by UTF-8 `<relpath>` bytes). If all 4 streams are empty (`b""`), state is `clean` and `<sha256[:12]>` is `e3b0c44298fc`; else state is `dirty: ...` and `<sha256[:12]>` is SHA-256[:12] over decimal-byte-length-framed `f"{len(S1)}:".encode()+S1 + f"{len(S2c)}:".encode()+S2c + f"{len(S2u)}:".encode()+S2u + f"{len(S3)}:".encode()+S3`.
  - **Non-Git workspace**: `nogit+<sha256[:12]>` over UTF-8 `b"".join(f"{relpath}:{digest}\0".encode("utf-8") ...)` sorted by POSIX `<relpath>` UTF-8 bytes (`<digest>` = raw-byte lowercase SHA-256 hex or symlink `l:<sha256(UTF-8 readlink target)>`), excluding `.DS_Store`, any single explicitly authorized `<md_rel>`, and any directory segment in the **closed set** `{.git, .hg, .svn, node_modules, dist, build, out, target, .next, .nuxt, .turbo, .cache, __pycache__, .pytest_cache, .mypy_cache, .ruff_cache, .venv, venv, coverage}`.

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
   - **Primary deterministic check**: run `python3 <this_skill_dir>/scripts/waa_guard.py report-check-path --file <md_path> --workspace <dir>` before writing or binding.
   - **Graceful inline fallback** *(when Python 3 or shell is unavailable)* — enforce **2-phase path safety**:
     - *Phase 1 (lexical check, zero-stat)*: expand leading `~` and collapse lexical `./` and `../` segments purely in memory; immediately refuse **without calling `stat`/`realpath` or probing disk** if the normalized path hits `~/.config/waa-engineering/` (never read `~/.config/waa-engineering/loop_root`) or private experience vault patterns (`01-待复盘/`, `02-已归结/`, `03-演进记录/`, `F-*`/`E-*`), or is non-`.md`.
     - *Phase 2 (`realpath` symlink check, zero `mkdir`)*: resolve symlinks via `realpath` on existing non-vault prefixes only (without creating directories) and **re-check zero overlap** with business files, tests, configs, `GLOSSARY.md`, `GLOSSARY-MAP.md`, `docs/adr/`, `src/<context>/docs/adr/`, `~/.config/waa-engineering/`, and private vault patterns (`01-待复盘/`, `02-已归结/`, `03-演进记录/`, `F-*`/`E-*`).
     - Refuse invalid, non-`.md`, or overlapping paths (leave untouched and do not bind), ask for a separate `.md` path, and output safely in chat.
   - Never write credentials, API keys, tokens, or secrets into the `.md` file; for **any file (tracked or untracked) inside a public repository or private vault**, never write verbatim user quotes — condense them into neutral acceptance statements while keeping technical facts and verification evidence complete.
4. **Out-of-Repo Preferred & Git-Fingerprint Pollution Guard**:
   - Strongly recommend placing shared or bound `.md` report files **outside** the audited Git repository (and outside private vaults) so appending records never dirties `git status` or invalidates the locked delivery fingerprint.
   - If the user explicitly insists on an in-repo non-business `.md` path (passing Guardrail #3's canonical overlap check and public-repo quote hygiene), explicitly pass `--exclude-md <md_rel>` to `waa_guard.py fingerprint` / `handoff-write` (or exclude **that exact single `.md` report path** in inline fallback), and name the excluded path in the delivery record so external review verifies the identical business scope.
5. **Strict Append-Only, Sole Writer, Read-Before-Append, Source-Distinguished Heading, Read-Back & Stop-Edit**:
   - **Sole `.md` writer**: the primary agent is the **sole `.md` report writer**; workers treat all `.md` report paths strictly read-only and never write or append to them.
   - **Primary deterministic append**: pipe the Markdown body (without heading) into:
     `python3 <this_skill_dir>/scripts/waa_guard.py report-append --file <md_path> --role engineering --workspace <dir> --session-round <N> --body-stdin <<'EOF' ... EOF`
     (which enforces 2-phase path safety, fence-aware round calculation, EOF-only append under `## 交付与整改记录 · 第 <N> 轮 · <YYYY-MM-DD>`, atomic write, and byte-preservation read-back).
   - **Graceful inline fallback** *(when Python 3 or shell is unavailable)*:
     - *Create-if-absent & mandatory read-before-append*: create the `.md` file only when absent; whenever it exists, read it first from disk to scan `^## ` headings while **ignoring fenced code blocks (`` ``` `` / `~~~`)**, and compute `<N> = max(current_session_round_for_task, max_existing_交付与整改记录_round + 1)` (or `1` on round 1 when none exists).
     - *Zero alteration of prior history*: NEVER overwrite, edit, reword, annotate inline, check off, truncate, or delete any existing content in the `.md` file (especially prior external audit sections).
     - *Append only at EOF* under `## 交付与整改记录 · 第 <N> 轮 · <YYYY-MM-DD>`, including: delivery status (`DONE` / `PARTIAL` / `BLOCKED` — **never** `可放行` or `新会话独立验收`), locked canonical target content fingerprint and touched business scope (noting any excluded in-repo report path), item-by-item verified fixes and firsthand counterevidence for disputed items, fresh post-edit verification evidence (`末次改动后实跑验证通过`, real isolated storage vs. mocks), and unverified boundaries or open decisions.
     - *Mandatory post-write read-back*: immediately read back the `.md` file from disk to confirm persistence, completeness, and **100% byte preservation of all prior content**. If write or read-back fails, never claim disk persistence — disclose the exact failure honestly and deliver the full record in chat.
   - **Concise chat receipt**: once read-back succeeds, return a concise plain-Chinese chat summary instead of duplicating the full entry — stating delivery status, round number, fixed/disputed counts, written `.md` path + authorization state (`当轮单次` / `本任务持续绑定，可随时切换或取消`), appended heading, read-back confirmation, locked canonical fingerprint, and `~10s` UI check cue when applicable, **while preserving required chat-only §7 items** (any `/compact` quote-gap disclosure when applicable — zero chat history echo when intact — plus the 1–2 line pre-filled next-step footer and optional review/capture notes, expressed in natural plain Chinese without leaking internal section/layer codes).
   - **Stop-edit freeze (`交付停笔`) & serial handoff**: immediately **stop editing business code** after locking the final canonical fingerprint and completing delivery/append so subsequent external review inspects the exact frozen state. Never write concurrently to the same `.md` file while an external reviewer is writing, and never auto-invoke `waa-engineering-review`.
