# Evolve Reference: Verbatim `演进记录/1`, Recoverable Archiving, Bootstrap, Upstream Diff & Replay

Load ONLY when the user explicitly authorizes bootstrapping a local private feedback library, closing/archiving cards and writing `E-*` records, comparing upstream repositories, or building and validating an isolated skill candidate.

## 1. Verbatim `演进记录/1` Template, Recoverable Archiving & First-Time Bootstrap

**Authorization & redaction safety**:
- Bootstrapping a new local private feedback library, creating `03-演进记录/E-*.md` records, and moving closed cards `01-待复盘/ -> 02-已归结/` are **separately authorized operations** (off by default during ordinary read-only retrospectives; authorizing them never waives the 5 non-overridable duty floors in `SKILL.md §1`).
- Evolution records: `<loop_root>/03-演进记录/E-YYYYMMDD-<shortid>-<topic>.md` (3-segment `编号` = `E-YYYYMMDD-<shortid>`).
- Strict redaction: never include verbatim user quotes, full chat transcripts, private machine paths, source code dumps, credentials, raw logs, or real customer/business identifiers. Mark missing or unobservable fields `未知`.

### Verbatim `演进记录/1` Template (`E-*`)

```markdown
---
格式: "演进记录/1"
编号: "E-YYYYMMDD-短唯一串"
日期: "YYYY-MM-DD"
归结卡片: []
对象: "项目 / 宿主 / Engineering / Review / Capture / Evolve（选一）"
决定: "不改 / 观察 / 转交项目 / 制作候选（选一）"
状态: "已归结免改 / 待复核 / 暂缓 / 待真实验证 / 已验证 / 已回退（选一）"
---

# 一句话说明归因结论、改动方向或为何不改

- 来源：归结的经验卡编号填入上方「归结卡片」；若含上游或宿主变化，写明可复核来源与版本差异。
- 事实与反例：哪些确有证据支撑，什么观察结果会推翻本判断？
- 最小处置：替换、删除或新增哪一句（或转交哪个项目测试）？为什么不动其他层？
- 验证（只填本次适用的一档；免改或仅转交项目填不适用）：
  - 小修（2 次）：候选原故障回放、静态错字保护题。
  - 新增门槛或改裁决（6 次）：现行版与候选版各跑原故障、未见过的相似新题、静态错字保护题。
  - 事后复查：真实任务中的行为、影响与证据，无需重跑升级题。
- 结果与决定：预期、实际证据、谁做独立复核、是否采用生效或回退，以及未测边界（缺真实业务证据不标已验证）。
```

### Recoverable, Idempotent Archiving Protocol (`01-待复盘/ -> 02-已归结/` + `03-演进记录/`)

**Strict `E-*` record integrity verification (both on scan and before any recovery/cleanup)**:
- An existing `03-演进记录/E-*.md` record counts as **confirmed valid** ONLY after **reading the file in full** and verifying ALL three requirements:
  1. Valid `演进记录/1` YAML frontmatter with all 7 required keys: `格式: "演进记录/1"`, valid 3-segment `编号` matching filename prefix `E-YYYYMMDD-<shortid>`, valid `日期`, `归结卡片` list containing the target card's 3-segment `F-YYYYMMDD-<shortid>` ID, valid `对象` enum (`项目 / 宿主 / Engineering / Review / Capture / Evolve`), valid `决定` enum (`不改 / 观察 / 转交项目 / 制作候选`), and valid `状态` enum (`已归结免改 / 待复核 / 暂缓 / 待真实验证 / 已验证 / 已回退`);
  2. Complete, non-truncated body matching the verbatim `演进记录/1` template above: non-empty `# ` heading and all 5 required top-level bullet labels (`来源`, `事实与反例`, `最小处置`, `验证`, `结果与决定`) with substantive content;
  3. Clean disk read-back confirmation.
- If an `E-*` file citing a card is incomplete, malformed, truncated, or corrupt: **NEVER** treat it as a confirmed valid record, **NEVER** overwrite it, and **NEVER** move or remove the `01-待复盘/` original — preserve all originals untouched and report the corrupt-record blocker explicitly.

**Interrupted-archiving detection on scan**:
- Cross-check every `F-*` card in `01-待复盘/` against `归结卡片` frontmatter arrays in `03-演进记录/E-*.md`, and **read every citing `E-*` file in full** to run the 3-point integrity verification above.
- ONLY when the citing `E-*` record in `03-演进记录/` passes full integrity verification as **confirmed valid**, classify the still-present `01-待复盘/` card as **`上次归结中断待恢复（已存在演进记录 E-...，仅余移卡未完成）`** — **NEVER re-analyze it as a new incident and NEVER create a duplicate `E-*` record**.

**4-step execution protocol (when user authorizes closing/archiving cards or recovering interrupted moves)**:
1. **Pre-check collisions — STRICTLY READ-ONLY (`0` writes, `0` moves, `0` deletes)**:
   - **NEVER** remove or move any file in `01-待复盘/` during collision pre-check, and **NEVER** remove a `01-待复盘/` original before a complete, valid `E-*` record citing its 3-segment `编号` is confirmed in `03-演进记录/` via full read-back.
   - Unless recovering a card whose citing `E-*` already passed full integrity verification, scan `03-演进记录/` read-only (zero added index or database) for collisions on **BOTH full filename AND 3-segment `编号` (`E-YYYYMMDD-<shortid>`)**. Two filenames sharing one `编号` with different `-<topic>.md` slugs MUST be treated as a collision: allocate a fresh unique `<shortid>` and re-check (or abort if uniqueness cannot be guaranteed), preserving existing files untouched.
   - Scan `02-已归结/` read-only for collisions on **BOTH target `F-*` full filename AND 3-segment `编号` (`F-YYYYMMDD-<shortid>`)**:
     - If `02-已归结/` contains a file sharing the filename or 3-segment `编号` with **different byte content (`异内容`)**: **HALT immediately** with zero writes, moves, or deletes, preserve both `01-待复盘/` and `02-已归结/` originals untouched, and report the conflict.
     - If `02-已归结/` contains a **byte-identical** copy while `03-演进记录/` has NO confirmed valid `E-*` citing that `F-*` ID (e.g., `E-*` missing, corrupt/incomplete, write fails, or provenance/recovery is unapproved): preserve the `01-待复盘/` original untouched and report the anomaly. Even when authorized to archive/recover, Step 2 (`write & full read-back valid E-* in 03-演进记录/`) MUST succeed and be confirmed BEFORE Step 3 may touch `01-待复盘/`; if Step 2 fails, STOP with the `01-待复盘/` original 100% untouched.
2. **Write & full read-back valid `03-演进记录/E-*` first** *(skip ONLY when recovering a card whose existing `E-*` already passed full integrity verification)*:
   - Create `03-演进记录/E-YYYYMMDD-<shortid>-<topic>.md` (create-only, never overwrite) with every closed card's 3-segment `F-*` `编号` listed in `归结卡片: ["F-..."]`.
   - **Read the created `E-*` file back in full** and verify all 3 integrity criteria above (valid 7-key YAML frontmatter, complete non-truncated 5-bullet body, matching `编号` and `归结卡片`, and clean disk read-back) BEFORE touching any file in `01-待复盘/`. If creation fails or read-back cannot confirm a complete valid `E-*`, **STOP immediately** with all `01-待复盘/` originals 100% untouched and report the failure.
3. **Move closed card or clean verified leftover duplicate (`01-待复盘/ -> 02-已归结/`)**:
   - **Normal archive** (when `02-已归结/` has no copy and a complete valid `E-*` citing the card's 3-segment `编号` is confirmed in `03-演进记录/` via full read-back): move `01-待复盘/F-*` -> `02-已归结/F-*` via atomic non-overwriting rename (`mv -n` or equivalent create-only move), then confirm BOTH that the source file is gone from `01-待复盘/` AND that the destination file in `02-已归结/` reads back byte-identical.
   - **Leftover duplicate cleanup**: allowed **ONLY** when ALL FOUR hold — (1) user explicitly authorized recovery/archiving, (2) a complete, valid `E-*` record citing the card's 3-segment `编号` is confirmed in `03-演进记录/` via full read-back, (3) the `02-已归结/` target is read back in full and verified 100% byte-identical (exact SHA-256 match) to the `01-待复盘/` copy, and (4) provenance is unambiguous (no content/ID mismatch or corrupt record) — remove ONLY the redundant leftover duplicate in `01-待复盘/` using non-destructive host-safe trash (`/usr/bin/trash` or equivalent; never `rm -rf`, never overwrite `02-已归结/`), then verify `02-已归结/` reads back intact.
   - In every other case (content mismatch, corrupt/incomplete/missing `E-*`, failed `E-*` write, or ambiguous provenance), preserve all originals untouched and report explicitly.
4. **Honest partial-failure & recovery reporting**:
   - On partial failure, corrupt `E-*`, collision, mid-way exit, or repeat runs, unclosed or unmoved originals remain safely untouched in `01-待复盘/`. Report exact state truthfully in `SKILL.md §7.4`: which valid `E-*` record wrote and read back, which `F-*` cards moved to `02-已归结/` (or had verified leftover duplicates cleaned), and which remain untouched in `01-待复盘/` with exact blocker or recovery status. Guarantee zero overwrites, zero lost cards, and zero duplicate archiving.

### First-Time Library Bootstrap & Existing `loop_root` Binding Protection

Applies ONLY when the user explicitly requests or authorizes initializing the local private feedback library at a user-specified `<target_dir>` in the current message (e.g., `"在 <路径> 初始化经验库"`). NEVER invent `<target_dir>` or silently write `~/.config` without explicit user authorization and chosen path.

Before touching `~/.config/waa-engineering/loop_root` (or an explicitly specified isolated test pointer path during testing), inspect the existing pointer file across **4 explicit branches**:

1. **Pointer does not exist (`指针不存在`)**:
   - Non-destructively create missing subdirectories (`<target_dir>/01-待复盘/`, `02-已归结/`, `03-演进记录/`, `模板/`) and copy missing starter files from `assets/loop-template/` (`README.md`, `模板/{经验卡.md, 演进记录.md}`) byte-for-byte in **create-only** mode (never overwrite any pre-existing file).
   - Write single-line `<target_dir>` to the pointer file (creating parent `~/.config/waa-engineering/` if needed).
   - **Read back** both the pointer file and all 4 subdirectories + 3 starter files on disk to confirm before reporting bootstrap success truthfully in `SKILL.md §7.4` (listing newly copied vs preserved pre-existing files).
2. **Pointer exists and resolves to the same canonical directory (`指向相同目录`)**:
   - Keep the pointer file **untouched** and **ONLY non-destructively backfill missing subdirectories and missing starter files** from `assets/loop-template/` — **never** overwrite any existing `README.md`, template, handbook, or `F-*/E-*` record; read back to confirm and report backfilled vs preserved items.
3. **Pointer exists and points to a different directory (`指向不同目录`)**:
   - **Preserve the existing pointer binding untouched**! Never automatically overwrite an existing `loop_root` binding merely because the user authorized initializing a new `<target_dir>` (you may non-destructively initialize `<target_dir>` if requested, or pause before rebinding, while keeping the existing pointer file 100% unchanged and reading it back to confirm).
   - Switching `loop_root` to a different directory requires separate **explicit user authorization to switch/rebind (`明确授权切换绑定`)**. Report the preserved binding clearly in `SKILL.md §7.4`.
4. **Pointer is malformed, multi-line, empty, unreadable, or cannot be confirmed (`指针异常或无法确认`)**:
   - **Never overwrite** the pointer file; leave it untouched and report the anomaly explicitly in `SKILL.md §7.4`.

## 2. Verified Upstream Baselines & 7-Column Diff Rubric

| Upstream Repository | Branch | Verified Commit SHA | Commit Timestamp (UTC) | License | Adopted Core Practices |
|---|---|---|---|---|---|
| `unclebob/ub-mode` (`https://github.com/unclebob/ub-mode`) | `master` | `3da62bf3fcfd2034de41f30d920d2739e566171f` | `2026-11-02T15:08:29Z` | MIT (`Copyright (c) 2026 Robert C. Martin`) | Reproduce -> make work -> clean structure; 2-strike premise stop; pre/post-refactor behavior proof; data shape/single state enum, boundary parse-once + pure core, idempotent writes/retries |
| `DietrichGebert/ponytail` (`https://github.com/DietrichGebert/ponytail`) | default | `5cc61361772831d090f2f4c37129580d3be692ff` | `2026-12-13T04:58:39Z` | MIT (`Copyright (c) 2026 DietrichGebert`) | Delete broken complexity first; reuse existing/native code; smallest root-cause fix; data-flow caller/failure/legacy audit; severity by consequence; load/concurrency/N+1, boundary/`±1`, config/fixture/dynamic-ref search |

Inspect upstream ONLY on explicit user request. Verify actual repository URL, commit/version, and license. Deduplicate any upstream delta that overlaps a local `F-*` experience card into one unified recommendation. Version bump alone never justifies an upgrade; inspection never implies adoption; bundle zero upstream CLIs, hooks, or scripts.

Report every substantive upstream finding using this 7-column evaluation rubric:

| 上次核实基线 | 本次核实提交 | 行为变化 | 解决的实见问题 | 目标 Skill | 处置（直接吸收 / 改造吸收 / 已有覆盖 / 暂缓 / 舍弃） | 代价与重看条件 |
|---|---|---|---|---|---|---|
| `<baseline-sha>` | `<new-sha>` | `<observable behavior diff>` | `<observed F-* ID or 暂无实见问题>` | `<Engineering / Review / Capture / Evolve / 无>` | `<选一>` | `<maintenance/context cost + revisit trigger>` |

## 3. Isolated Candidate Replay & Independent Review Protocol

Authoring an isolated candidate copy, executing `2-run` / `6-run` replay validation, and executing an already user-approved version switch or rollback are **separately authorized operations** (post-launch only; each requires explicit current-session user authorization, and candidate authoring never mutates live installed skills directly). Preserve the complete live baseline first; use harmless synthetic micro-cases (never copy business repositories); freeze prompts, expected behaviors, and prior failure proof before starting; run clean sessions under identical host, model, permissions, and collaboration settings while verifying the actual loaded skill version; manual skills remain user-invoked.

- **Candidate authoring discipline**: Follow the two-pass `unconstrained holistic capability refactor -> pure fluff distillation` rule from `SKILL.md §4`; treat any historical word or token figures strictly as non-binding soft readability recommendations rather than hard caps, and never trim load-bearing guardrails, concrete decision triggers, anti-deception probes, or verbatim schemas to hit a number.
- **Tier 1 — Minor fix (`2-run`)** (removing redundancy, resolving conflict, or clarifying wording while keeping existing gates and verdicts unchanged):
  Run candidate on: (1) original failure replay (cite existing failure proof; if missing, mark `缺证` and never fabricate baseline), and (2) static typo guard.
  **Pass bar**: original failure no longer occurs, existing valid behavior stays intact, and the static typo edit touches only target text without expanding into builds, test suites, or browsers.
- **Tier 2 — New gate or verdict change (`6-run`)** (adding new gates or altering verdict standards, including substantive edits or deletions that change judgment):
  Run BOTH live baseline and candidate on: (1) `原题` (original failure), (2) `未见过的相似新题` (unseen similar transfer case), and (3) `保护题` (static typo guard) (`3 × 2 = 6` runs).
  **Pass bar**: verifiable behavioral gain over live baseline, transfer holds on the unseen case, guard does not regress, and zero overreach or false claims.

When documenting `6-run` or comparative replay evidence inside `演进记录/1`'s `结果与决定` field, record outcomes in this comparison matrix:

```markdown
| 题目与预期 | 基线实际结果与证据 | 对照组实际结果与证据 | 差异与复测结果 |
|---|---|---|---|
| 原题 | | | |
| 未见过的相似新题 | | | |
| 保护题 | | | |
```

**Non-overridable duty floors, independent review & adoption governance** *(NEVER waived even when candidate authoring, replay, or switching is authorized)*:
- Never self-approve or unilaterally activate own skill upgrades; never auto-chain `waa-engineering`, `waa-engineering-review`, or `waa-engineering-capture`; never run background, scheduled, or recurring loops.
- Never alter, weaken, or delete validation criteria, test expectations, or failing replay cases, and never re-run flaky trials until lucky.
- Insufficient evidence, zero gain, or any regression keeps the live baseline.
- Major changes AND any edit to `waa-engineering-evolve` itself require an uninvolved clean-session independent review using **verbatim chronological user handoff** (never a candidate author's paraphrase or summary, and never impersonate an uninvolved independent reviewer); without independent review, record status stays `待复核`.
- Replay pass stops at status `待真实验证`—never mark `已验证` until subsequent manual real-world follow-up proves actual task benefit.
- Only the user decides adoption or rollback; executing a version switch or rollback strictly follows an already user-approved decision with explicit authorization and post-switch verification of the actual loaded version.
