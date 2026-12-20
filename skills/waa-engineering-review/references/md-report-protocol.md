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

- **`.md` only & canonical normalization**: Accept plain `.md` only (zero HTML/CDN). Expand leading `~`, collapse lexical `./` and `../` segments, and resolve symlinks on existing path prefixes where safe **BEFORE** confirming zero overlap with:
  - audited business source, tests, configs, or target files under review;
  - `GLOSSARY.md`, `GLOSSARY-MAP.md`, `docs/adr/`, `src/<context>/docs/adr/`;
  - `~/.config/waa-engineering/` or private vaults (`01-待复盘/`, `02-已归结/`, `03-演进记录/`, `F-*`/`E-*` — **NEVER** read `~/.config/waa-engineering/loop_root`).
- **Refusal**: Leave invalid/overlapping targets untouched, do not bind, ask for a separate `.md` path, and output in chat.
- **Out-of-repo & hygiene**: Prefer out-of-repo `.md` paths. If explicitly in-repo (passing overlap & hygiene), exclude **ONLY that exact single `.md` path** from canonical diff/fingerprint while keeping all business files, tests, configs, glossaries, and ADRs untouched. Zero secrets; in public tracked repos, condense verbatim user quotes into neutral acceptance requirements.

## 3. Two-Phase Anti-Anchoring Read Order & Append Format

Applies to Mode A & Mode B for any existing/shared `.md`:

1. **Phase 1 (Before Step 1/Step 2)**: Scan headings only (`rg -n '^## '` or line-index read) to map ranges. Read **ONLY** verbatim user requirements (if present) and prior `独立验收报告` / `全仓/模块独立体检报告` ranges during Step 1 to lock expectations & track open items.
2. **Phase 2 (After Step 1 & Step 2)**: Defer reading `交付与整改记录` ranges until **AFTER** Step 1 expectation locking and Step 2 live end-state observation; treat strictly as **unverified developer claims** (never firsthand intent or proof; prior history never replaces fresh checks).
3. **Create-if-absent, read-before-append & monotonic `<N>`**: Create under `第 1 轮` if absent. On `"追加"` or existing files without valid overwrite (§1 bilateral refusal applies), derive monotonic `<N>` = max existing matching audit heading (`独立验收报告` or `全仓/模块独立体检报告`) round + 1, or `1` if none exist yet, and **append at EOF**, preserving **100%** of prior content without altering/truncating earlier sections. Never write concurrently with an implementer.
   - Mode A: `## 独立验收报告 · 第 <N> 轮 · <YYYY-MM-DD>（<复核模式>）`
   - Mode B: `## 全仓/模块独立体检报告 · 第 <N> 轮 · <YYYY-MM-DD>（全仓/模块独立体检模式）`

## 4. Canonical Content Version Fingerprint Recipe

Canonical recipe lives in [SKILL.md](../SKILL.md) §5 and matches `delivery-handoff.md` identically (never use branch name, timestamp, or `HEAD` SHA alone when dirty):

- **Git**: `<HEAD-short-sha>+<sha256[:12]>` (`unborn` if no commit) + state (`clean` vs `dirty: staged/unstaged/untracked/deleted`), hashing: (1) sorted `git status --porcelain=v1 -z` excluding `.DS_Store` & ONLY any single authorized in-repo `.md` report; (2) staged (`git diff --cached`) + unstaged (`git diff`) diffs excluding that `.md`; (3) sorted `<relpath>:<sha256>` of untracked non-ignored files excluding `.DS_Store` & that `.md`. Name any excluded `.md`.
- **Non-Git**: `nogit+<sha256[:12]>` over sorted `<relpath>:<sha256>` of in-scope non-ignored files (excluding `.DS_Store`, `.git/`, build/cache dirs such as `node_modules/`, `dist/`, `build/`, `__pycache__/`, & ONLY any single excluded `.md`).

## 5. Mandatory Read-Back & Concise Chinese Chat Receipt

- **Read-back**: Immediately read back the written/appended section from disk to confirm persistence, completeness, and 100% preserved prior content. On failure (incl. sandbox block), never claim persistence — disclose exact failure and output the 4-section report in chat.
- **4-bullet Chinese chat receipt** (skip re-pasting full report after read-back passes):
  1. 裁决（Mode A：`可放行` / `可放行（有限复核）` / `阻断放行`；Mode B：`健康` / `建议优先整修`）、轮次、复核模式与本轮指纹；
  2. 计数（Mode A：声明 `已证实/与事实不符/尚未证实` 与问题 `当前失效/阻塞 / 后续维护隐患 / 纯偏好`；Mode B：隐患分级计数 + 一句话头号推荐）；
  3. `.md` 路径、授权状态（`当轮单次` / `本考题持续绑定，可随时切换或取消`）、写入方式（`新建写入` / `追加写入` / `当轮显式覆盖（后续仍默认追加）`）、章节标题及回读确认；
  4. 未核边界与资源收尾（外部沙箱/自启服务回收、原有预览存活、目标指纹/Git 未变，仓内唯一 `.md` 仅排除该路径；Mode A 仅在 `阻断放行` 或抓出已证实失实声明/关联回归时最多附 1 句 `waa-engineering-capture` 提示，Mode A 顺畅通过与 Mode B 首轮静默省略）。
