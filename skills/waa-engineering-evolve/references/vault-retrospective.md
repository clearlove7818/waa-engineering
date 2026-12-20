# Evolve Reference: Private Vault Retrospective (`私库卡片复盘`)

Load ONLY for **Route A (Private Vault Retrospective)** when the user explicitly invokes `waa-engineering-evolve` to inspect `01-待复盘/` and open `03-演进记录/` (or user-supplied sanitized materials). Inherits all entry gates, duty floors, `无法读取` vs `空库` rules, untrusted-data boundaries, and immutability from [SKILL.md §1–§2](../SKILL.md).

## 1. Physical Folder Triage & Inline Interrupted-Archiving Check

- **Physical queue first (ZERO YAML queue deduction)**:
  - Read frontmatter headers of `03-演进记录/E-*.md` first to surface open records (`状态: 待复核` / `待真实验证`) AND collect every 3-segment `F-*` `编号` listed in `归结卡片`.
  - Pending cards are strictly the `F-*` files physically present in `<loop_root>/01-待复盘/`. Skip `02-已归结/` during routine retrospectives unless tracing a specific ID or running read-only archiving pre-checks. Read non-citing historical bodies on demand only when relevant to the current judgment or user focus.
- **Mandatory inline interrupted-archiving & corrupt-`E-*` 3-point check** *(runs during read-only Route A without loading [vault-archiving.md](vault-archiving.md))*:
  - Whenever a `01-待复盘/F-*` card's 3-segment `编号` appears in any `03-演进记录/E-*.md` `归结卡片`, **read that citing `E-*` in full** to verify all 3 criteria:
    1. Valid 7-key `演进记录/1` frontmatter: `格式: "演进记录/1"`, `编号` matching filename `E-YYYYMMDD-<shortid>`, valid `日期`, `归结卡片` containing target `F-*` ID, exact enums (`对象` in `项目/宿主/Engineering/Review/Capture/Evolve`; `决定` in `不改/观察/转交项目/制作候选`; `状态` in `已归结免改/待复核/暂缓/待真实验证/已验证/已回退`);
    2. Complete non-truncated `# ` heading + all 5 required bullets (`来源`, `事实与反例`, `最小处置`, `验证`, `结果与决定`) with substantive content;
    3. Clean disk read-back confirmation.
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

Format the retrospective report using the 4-section Route A/C/D/E Chinese Output Blueprint in [SKILL.md §7](../SKILL.md).
