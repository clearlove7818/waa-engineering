# Evolve Reference: Verbatim `演进记录/1` & Recoverable Card Archiving

Load ONLY for **Route C (Closing/Archiving Cards & Writing `E-*` Records, or Recovering Interrupted Moves)** when explicitly authorized by the user in the current session.

**Authorization & redaction safety**:
- Creating `03-演进记录/E-*.md` records and moving closed cards `01-待复盘/ -> 02-已归结/` (or cleaning verified leftover duplicates) are **separately authorized operations** (off by default during ordinary read-only retrospectives; authorizing them never waives the 5 non-overridable duty floors in [SKILL.md §1](../SKILL.md)).
- Evolution records: `<loop_root>/03-演进记录/E-YYYYMMDD-<shortid>-<topic>.md` (3-segment `编号` = `E-YYYYMMDD-<shortid>`).
- Strict redaction: never include verbatim user quotes, full chat transcripts, private machine paths, source code dumps, credentials, raw logs, or real customer/business identifiers. Mark missing or unobservable fields `未知`.

## 1. Verbatim `演进记录/1` Template (`E-*`)

*(Byte-frozen schema matching `assets/loop-template/模板/演进记录.md` verbatim. Under `结果与决定`, record `谁做独立复核` truthfully as `新会话独立验收` or `同会话复核（用户选择，非独立验收）` as applicable without altering template keys or bullet labels.)*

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

## 2. Strict `E-*` Integrity Verification & Interrupted-Archiving Detection

- An existing `03-演进记录/E-*.md` record counts as **confirmed valid** ONLY after **reading the file in full** and verifying ALL three requirements:
  1. Valid `演进记录/1` YAML frontmatter with all 7 required keys: `格式: "演进记录/1"`, valid 3-segment `编号` matching filename prefix `E-YYYYMMDD-<shortid>`, valid `日期`, `归结卡片` list containing the target card's 3-segment `F-YYYYMMDD-<shortid>` ID, valid `对象` enum (`项目 / 宿主 / Engineering / Review / Capture / Evolve`), valid `决定` enum (`不改 / 观察 / 转交项目 / 制作候选`), and valid `状态` enum (`已归结免改 / 待复核 / 暂缓 / 待真实验证 / 已验证 / 已回退`);
  2. Complete, non-truncated body matching the verbatim `演进记录/1` template above: non-empty `# ` heading and all 5 required top-level bullet labels (`来源`, `事实与反例`, `最小处置`, `验证`, `结果与决定`) with substantive content;
  3. Clean disk read-back confirmation.
- If an `E-*` file citing a card is incomplete, malformed, truncated, or corrupt: **NEVER** treat it as a confirmed valid record, **NEVER** overwrite it, and **NEVER** move or remove the `01-待复盘/` original—preserve all originals untouched and report the corrupt-record blocker explicitly.
- Cross-check every `F-*` card in `01-待复盘/` against `归结卡片` frontmatter arrays in `03-演进记录/E-*.md` (same 3-point integrity rule used inline during read-only Route A — no need to load Route A's reference), reading every citing `E-*` file in full. ONLY when confirmed valid, classify the still-present `01-待复盘/` card as **`上次归结中断待恢复（已存在演进记录 E-...，仅余移卡未完成）`**—**NEVER re-analyze it as a new incident and NEVER create a duplicate `E-*` record**.

## 3. Four-Step Recoverable, Idempotent Archiving Protocol

Execute strictly in order when the user authorizes closing/archiving cards or recovering interrupted moves:

1. **Pre-check collisions — STRICTLY READ-ONLY (`0` writes, `0` moves, `0` deletes)**:
   - **NEVER** remove or move any file in `01-待复盘/` during collision pre-check, and **NEVER** remove a `01-待复盘/` original before a complete, valid `E-*` record citing its 3-segment `编号` is confirmed in `03-演进记录/` via full read-back.
   - Unless recovering a card whose citing `E-*` already passed full integrity verification, scan `03-演进记录/` read-only (zero added index or database) for collisions on **BOTH full filename AND 3-segment `编号` (`E-YYYYMMDD-<shortid>`)**. Two filenames sharing one `编号` with different `-<topic>.md` slugs MUST be treated as a collision: allocate a fresh unique `<shortid>` and re-check (or abort if uniqueness cannot be guaranteed), preserving existing files untouched.
   - Scan `02-已归结/` read-only for collisions on **BOTH target `F-*` full filename AND 3-segment `编号` (`F-YYYYMMDD-<shortid>`)**:
     - If `02-已归结/` contains a file sharing the filename or 3-segment `编号` with **different byte content (`异内容`)**: **HALT immediately** with zero writes, moves, or deletes, preserve both `01-待复盘/` and `02-已归结/` originals untouched, and report the conflict.
     - If `02-已归结/` contains a **byte-identical** copy while `03-演进记录/` has NO confirmed valid `E-*` citing that `F-*` ID (e.g., `E-*` missing, corrupt/incomplete, write fails, or provenance/recovery is unapproved): preserve the `01-待复盘/` original untouched and report the anomaly. Even when authorized to archive/recover, Step 2 (`write & full read-back valid E-* in 03-演进记录/`) MUST succeed and be confirmed BEFORE Step 3 may touch `01-待复盘/`; if Step 2 fails, STOP with the `01-待复盘/` original 100% untouched.
2. **Write & full read-back valid `03-演进记录/E-*` first** *(skip ONLY when recovering a card whose existing `E-*` already passed full integrity verification)*:
   - Create `03-演进记录/E-YYYYMMDD-<shortid>-<topic>.md` (create-only, never overwrite) with every closed card's 3-segment `F-*` `编号` listed in `归结卡片: ["F-..."]`.
   - **Read the created `E-*` file back in full** and verify all 3 integrity criteria above (valid 7-key YAML frontmatter, complete non-truncated 5-bullet body, matching `编号` and `归结卡片`, and clean disk read-back) BEFORE touching any file in `01-待复盘/`. If creation fails or read-back cannot confirm a complete valid `E-*`, **STOP immediately** with all `01-待复盘/` originals 100% untouched and report the failure.
3. **Move closed card or clean verified leftover duplicate (`01-待复盘/ -> 02-已归结/`) — platform-portable & sandbox-safe**:
   - **Normal archive** (when `02-已归结/` has no copy and a complete valid `E-*` citing the card's 3-segment `编号` is confirmed in `03-演进记录/` via full read-back): verify the destination does not exist first, then perform a non-overwriting same-filesystem atomic rename (`01-待复盘/F-*` -> `02-已归结/F-*`), confirming BOTH that the source is gone from `01-待复盘/` AND that `02-已归结/F-*` reads back byte-identical. If moving across filesystems where atomic rename is unsupported: verify destination absent -> create-only copy to `02-已归结/F-*` -> read back and verify 100% byte-identical SHA-256 match -> ONLY THEN move the `01-待复盘/` source to non-destructive host trash (if host trash is unavailable or blocked by sandbox, **STOP safely**, keep `01-待复盘/` untouched, and report manual cleanup needed).
   - **Leftover duplicate cleanup**: allowed **ONLY** when ALL FOUR hold—(1) user explicitly authorized recovery/archiving, (2) a complete, valid `E-*` record citing the card's 3-segment `编号` is confirmed in `03-演进记录/` via full read-back, (3) the `02-已归结/` target is read back in full and verified 100% byte-identical (exact SHA-256 match) to the `01-待复盘/` copy, and (4) provenance is unambiguous (no content/ID mismatch or corrupt record)—move ONLY the redundant leftover duplicate in `01-待复盘/` to non-destructive host trash if available and permitted by the sandbox, then verify `02-已归结/` reads back intact. **NEVER fall back to `rm`, `unlink`, or `rm -rf`** when host trash is unavailable or blocked by sandbox—keep `01-待复盘/` untouched and report manual cleanup needed.
   - **Sandbox / permission denial halt branch**: if host sandbox or OS permissions block reading, writing `E-*`, renaming/moving, or moving to host trash, **STOP immediately** with all originals untouched (zero destructive fallback deletes and zero writes to alternate paths) and report the exact platform restriction.
   - In every other case (content mismatch, corrupt/incomplete/missing `E-*`, failed `E-*` write, or ambiguous provenance), preserve all originals untouched and report explicitly.
4. **Honest partial-failure & recovery reporting**:
   - On partial failure, corrupt `E-*`, collision, sandbox/permission block, mid-way exit, or repeat runs, unclosed or unmoved originals remain safely untouched in `01-待复盘/`. Report exact state truthfully per [SKILL.md §7](../SKILL.md): which valid `E-*` record wrote and read back, which `F-*` cards moved to `02-已归结/` (or had verified leftover duplicates trashed), and which remain untouched in `01-待复盘/` with exact blocker, sandbox restriction, or recovery status. Guarantee zero overwrites, zero lost cards, and zero duplicate archiving.
