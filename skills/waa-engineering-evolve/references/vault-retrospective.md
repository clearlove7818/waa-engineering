# Evolve Reference: Private Vault Retrospective (`私库卡片复盘`)

Load as the active workflow ONLY for **Route A (Private Vault Retrospective)** when the user explicitly invokes `waa-engineering-evolve` to inspect `01-待复盘/` and open `03-演进记录/` (or user-supplied sanitized materials) (read-only target-data inspection under Route B [upstream-sync.md](upstream-sync.md) State 1 #3 does not activate Route A or any vault read). Inherits all entry gates, duty floors, `无法读取` vs `空库` / `无待办（含 N 条暂缓观察项）` rules, untrusted-data boundaries, 3-point `E-*` integrity & closure/`暂缓` rules, and immutability from [SKILL.md §1–§2](../SKILL.md).

## 1. Physical Folder Triage, Open `E-*` Supersession & Interrupted-Archiving Check

- **Preferred deterministic triage guard (`scripts/waa_guard.py`)**: when Python 3 and shell execution are available, run `python3 <this_skill_dir>/scripts/waa_guard.py vault-status` (read-only, zero writes; enforces physical caller-skill lock, canonical `loop_root` containment, 3-point `E-*` check, `结案`/`暂缓`/`上次归结中断待恢复`, and `空库` vs `无待办（含 N 条暂缓观察项）`), then read only the surfaced pending `F-*` / relevant `E-*` files needed for analysis. **Graceful inline fallback**: when Python 3 or shell execution is unavailable, perform the exact manual triage below with identical invariants.
- **Physical queue & readability first (ZERO YAML queue deduction)**:
  - Scan `03-演进记录/E-*.md` frontmatter first to surface open (`状态: 待复核` / `待真实验证`) and watch (`状态: 暂缓`) records AND collect every 3-segment `F-*` `编号` listed in `归结卡片`.
  - Pending cards are strictly the `F-*` files physically present in `<loop_root>/01-待复盘/`. Before analysis, verify each pending `01-待复盘/F-*` file is readable and non-truncated (valid `经验卡/1` frontmatter + body); if any `F-*` file is unreadable, 0-byte, or truncated/corrupt, preserve it untouched and report the corrupt-card blocker explicitly rather than guessing missing fields. Skip `02-已归结/` during routine retrospectives unless tracing a specific ID or running read-only archiving pre-checks. Read non-citing historical bodies on demand only when relevant to the current judgment or user focus.
- **Open `E-*` supersession (`结案`) & `暂缓` watch surfacing**:
  - Whenever any `03-演进记录/E-*.md` has `状态: 待复核` or `待真实验证`, inspect `- 来源：` lines of newer `状态: 已验证` / `已回退` / `已归结免改` records (verifying each candidate closing record with [SKILL.md §2](../SKILL.md)'s authoritative 3-point `E-*` integrity check): an open `E-*` counts as **active open** iff no newer confirmed-valid `E-*` cites `结案 E-YYYYMMDD-<shortid>` matching its 3-segment `编号`.
  - Surface all confirmed `状态: 暂缓` watch records separately and cross-check their topics/layers against incoming `01-待复盘/F-*` cards to spot recurring signals. Apply [SKILL.md §2](../SKILL.md)'s strict `空库` vs `无待办（含 N 条暂缓观察项）` distinction.
- **Mandatory inline interrupted-archiving & corrupt-`E-*` check** *(runs during read-only Route A without loading [vault-archiving.md](vault-archiving.md))*:
  - Whenever a `01-待复盘/F-*` card's 3-segment `编号` appears in any `03-演进记录/E-*.md` `归结卡片`, **read that citing `E-*` in full** and apply [SKILL.md §2](../SKILL.md)'s authoritative 3-point `E-*` integrity check (verifying valid 7-key `演进记录/1` YAML with valid 3-segment `编号` matching filename prefix `E-YYYYMMDD-<shortid>` and target `F-*` ID in `归结卡片`, complete non-truncated `# ` heading + 5 substantive bullets, and clean disk read-back).
  - **Confirmed valid**: classify as **`上次归结中断待恢复（已存在演进记录 E-...，仅余移卡未完成）`**—never re-analyze as a new incident or create a duplicate `E-*`.
  - **Incomplete / malformed / corrupt**: **never** treat as valid, overwrite it, or move/remove the `01-待复盘/` original—preserve all originals untouched and report the corrupt-record blocker explicitly.

## 2. Deduplication, Fact Hygiene & Attribution Fairness

- **Single-incident & cross-path deduplication**: count duplicate retellings or split notes of one underlying incident **once** (when identity is uncertain, keep records separate without inflating counts). Merge cross-path overlaps (upstream change + local `F-*`, or incidents across two skills pointing to one gap) into **one** case linking all sources—never double-count urgency or add overlapping rules.
- **Positive & negative evidence bar**: evaluate both pitfalls (`反面踩坑`) and validated positive patterns (`正面经验`, including effective `N/K` setups) on concrete evidence; one isolated success never justifies broad generalization.
- **Fact hygiene & handoff integrity**: verify original goal, user-visible loss/gain, turning point, code/skill version fingerprint, and evidence gaps. Separate **user preference** from **engineering fact**, and business project IDs from skill names; mark missing/unobservable fields `未知`. For user-chosen cross-session independent acceptance, require verbatim chronological user prompts and mid-task decisions—never substitute a retrospective summary or copy verbatim quotes into the private vault or public repo.
- **Review-defect fairness & version alignment**: distinguish honest bounded review from review failure—never misclassify an item already marked `尚未证实` or scoped out as unverified as a false pass (`误放行`). Never assign blame across mismatched code, runtime config, or loaded skill versions; verify fingerprints first.

## 3. Single Testable Cause Per Cycle

Apply [SKILL.md §3–§4](../SKILL.md) (smallest responsible layer, instruction-claim evaluation, quality-first authoring, anti-gaming). Recommend **at most one** change per retrospective with all 4 elements:
1. Target layer (`对象`) and exact rule to add, edit, or delete (plus why other layers stay untouched);
2. Expected observable behavior delta on real tasks;
3. Concrete falsification condition;
4. Next verification step.

When evidence is weak, conflicting, single-anecdote, or already covered, output **`本轮不改`** and stop cleanly.

## 4. Output Blueprint

Format the retrospective report using the 4-section Route A/C/D/E Chinese Output Blueprint in [SKILL.md §7](../SKILL.md), ending non-terminal recommendations with 1–2 pre-filled plain-Chinese next-step replies carrying real `F-*`/`E-*` IDs (or **无待办即止** when terminal; in the current uncompacted session, a direct plain-Chinese follow-up executes the bounded next step without re-typing `/waa-engineering-evolve`).
