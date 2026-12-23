# Markdown Report Persistence, Bilateral Read Order & Fingerprint Protocol

Load ONLY when the user designates a `.md` path (single-round or ongoing-bound) OR supplies an existing/shared `.md` report to read in Mode A or Mode B. Inherits [SKILL.md](../SKILL.md) §1 (business targets read-only, zero HTML/CDN, zero private vault access).

## 1. Read ≠ Write, Binding & Overwrite Refusal

- **Read ≠ Write**: Supplying a `.md` path to read authorizes **reading ONLY**, never writing/appending without explicit write authorization.
- **Output modes**:
  - *Unbound default*: chat-only 4-section report, zero persistent writes.
  - *Single-round path*: naming `.md` without ongoing wording (`"写入/追加到 <路径>.md"`) authorizes **this round only**; never binds later rounds.
  - *Ongoing binding*: explicit ongoing wording (`"持续追加到 <路径>.md"`, `"后续复核沿用 <路径>.md"`) binds that exact path for same-session rounds of **this exam** until close (`验收通过，收口` / `结束审核`), target switch, or new session. Echo path & binding in every receipt; user may switch/revoke anytime.
- **Sole writer & overwrite guards**: The **primary reviewer** is the sole persistent writer of audit sections (workers never write `.md`). **NEVER inherit one-time overwrite authorization** — subsequent & post-compaction rounds MUST default to append. On a **shared `.md` containing bilateral `交付与整改记录` history**, refuse single-party overwrite unless the user explicitly acknowledges wiping bilateral history in that turn (default to non-destructive append).

## 2. Normalized Path Overlap, Vault Refusal & Hygiene

- **`.md` only & deterministic 2-phase path safety**: Accept plain `.md` only (zero HTML/CDN). Before reading, writing, or binding ANY `.md` path, run `python3 <this_skill_dir>/scripts/waa_guard.py report-check-path --file <md_path> --workspace <dir>` (if Python 3 is unavailable, execute the exact 2 phases inline):
  1. **Phase 1 (Lexical normalization & zero-stat refusal)**: Purely in memory (zero `stat`/`lstat`/`realpath`/`ls`/`read` calls), expand leading `~` and collapse lexical `./` and `../` segments. Immediately refuse if the normalized lexical path overlaps `~/.config/waa-engineering/` (including `loop_root`), private vault patterns (`01-待复盘/`, `02-已归结/`, `03-演进记录/`, `F-*`/`E-*`), audited business source/tests/configs/targets under review, or domain docs (`GLOSSARY.md`, `GLOSSARY-MAP.md`, `docs/adr/`, `src/<context>/docs/adr/`).
  2. **Phase 2 (Non-vault `realpath` without `mkdir` & overlap re-check)**: ONLY after Phase 1 clears, resolve `realpath` on the longest existing non-vault path prefix (NEVER calling `mkdir` or creating parent directories, and NEVER probing refused config/vault paths), re-join any non-existent trailing suffix lexically, and re-check zero overlap against all forbidden sets above.
- **Refusal**: Leave invalid/overlapping targets untouched, do not bind, ask for a separate `.md` path, and output in chat.
- **Out-of-repo & hygiene**: Prefer out-of-repo `.md` paths. If explicitly in-repo (passing 2-phase overlap & hygiene), exclude **ONLY that exact single repo-relative `.md` path** (`<md_rel>`) from the canonical diff/fingerprint while keeping all business files, tests, configs, glossaries, and ADRs untouched. Zero secrets; for **any file (tracked or untracked) inside a public repo**, condense verbatim user quotes into neutral acceptance requirements.

## 3. Two-Phase Anti-Anchoring Read Order & Atomic Append

Applies to Mode A & Mode B for **any** existing/shared `.md` (graceful inline fallback using identical fence-aware & atomic rules if Python 3 is unavailable):

1. **Phase 1 — Physical anti-anchoring stripping (Mode A: before Step 1 & Step 2; Mode B: before `cold-health-audit.md` §1 scope lock & §2 live inspection)**:
   - Run `python3 <this_skill_dir>/scripts/waa_guard.py report-read --file <md_path> --phase 1 --mode <A|B> --workspace <dir>`.
   - This **physically strips `## 交付与整改记录` sections in code** via a **fence-aware** top-level `^## ` scan (ignoring `^## ` lines inside ` ``` ` or `~~~` fenced code blocks), returning ONLY verbatim user requirements (if present) and prior matching audit report ranges (`独立验收报告` for Mode A / `全仓/模块独立体检报告` for Mode B) to lock expectations/scope and track open items.
2. **Phase 2 — Deferred developer-claim read (Mode A: after Step 1 & Step 2; Mode B: after `cold-health-audit.md` §1 & §2)**:
   - Run `python3 <this_skill_dir>/scripts/waa_guard.py report-read --file <md_path> --phase 2 --workspace <dir>` ONLY AFTER live inspection completes; treat returned `## 交付与整改记录` ranges strictly as **unverified developer claims** (never firsthand intent or proof; prior history never replaces fresh checks).
3. **Create-if-absent, role-locked atomic append & monotonic `<N>`**:
   - Write/append via `python3 <this_skill_dir>/scripts/waa_guard.py report-append --file <md_path> --role <review-a|review-b> --workspace <dir> --session-round <N> --review-mode <mode> --body-stdin` (passing `--allow-one-time-overwrite` and, if bilateral history exists, `--confirm-wipe-bilateral` ONLY when explicitly authorized in the current turn per §1).
   - Monotonic `<N> = max(current_session_round_for_exam, max_existing_matching_audit_heading_round + 1)` over fence-aware matching audit headings (`0` if file is absent or has none), preserving monotonic `<N>` on authorized one-time overwrite when `current_session_round_for_exam > 1`. Append at EOF preserving **100%** of prior content; never write concurrently with an implementer.
   - Mode A: `## 独立验收报告 · 第 <N> 轮 · <YYYY-MM-DD>（<复核模式>）`
   - Mode B: `## 全仓/模块独立体检报告 · 第 <N> 轮 · <YYYY-MM-DD>（<复核模式>）` (i.e., `全仓/模块独立体检模式` or `全仓/模块独立体检模式 · 静态复核`)

## 4. Canonical Content Version Fingerprint

- **Single source of truth**: Compute the fresh canonical content version fingerprint via `waa_guard.py fingerprint` strictly per [SKILL.md](../SKILL.md) §5 (whose frozen Git and Non-Git wire spec is byte-for-byte identical to `waa-engineering/references/delivery-handoff.md` §1); never substitute branch name, timestamp, or dirty `HEAD` alone.
- **Authorized `.md` exclusion**: Exclude ONLY the single explicitly authorized in-repo/in-workspace non-business `.md` report `<md_rel>` (and `.DS_Store`) per [SKILL.md](../SKILL.md) §5, and disclose `<md_rel>` whenever excluded.

## 5. Mandatory Read-Back & Concise Chinese Chat Receipt

- **Read-back**: Before claiming `100% preserved prior content` on append, verify post-write prefix byte-length + SHA-256 against the pre-write file verbatim plus read-back of the appended section (enforced automatically by `report-append`, or perform full-file read-back / prefix SHA-256 + appended read-back inline on fallback). On create/overwrite, perform full-file read-back to confirm persistence and completeness. On any failure (incl. sandbox block or hash/content mismatch), never claim persistence — disclose exact failure and output the 4-section report in chat.
- **4-bullet Chinese chat receipt** (skip re-pasting full report after read-back passes):
  1. 裁决（Mode A：`可放行` / `可放行（有限复核）` / `阻断放行`；Mode B：`健康` / `建议优先整修`，`静态复核` 时不得给无限定 `健康`）、轮次、复核模式与本轮指纹；
  2. 计数（Mode A：声明 `已证实`、`与事实不符`、`尚未证实` 与问题 `当前失效/阻塞`、`后续维护隐患`、`纯偏好`；Mode B：隐患分级计数 + 一句话头号推荐）；
  3. `.md` 路径、授权状态（`当轮单次` / `本考题持续绑定，可随时切换或取消`）、写入方式（`新建写入` / `追加写入` / `当轮显式覆盖（后续仍默认追加）`）、章节标题及回读确认；
  4. 未核边界与资源收尾（自建 `/tmp` 临时目录清理、自启服务/端口关闭、既有预览存活、目标指纹与 Git 未变，仓内唯一 `.md` 仅排除该路径；Mode A 仅在 `阻断放行` 或抓出已证实失实声明/关联回归时最多附 1 句 `waa-engineering-capture` 提示，Mode A 顺畅通过与 Mode B 全部轮次均静默省略；有待办收尾项时附预填 1–2 行平实中文下一步命令）。
