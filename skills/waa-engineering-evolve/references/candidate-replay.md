# Evolve Reference: Isolated Candidate Authoring, Replay & Review Governance

Load ONLY for **Route E (Isolated Candidate Authoring, `2-run`/`6-run` Replay Validation, or Executing a User-Approved Version Switch / Rollback)** when explicitly authorized by the user in the current session.

## 1. Isolated Candidate, Replay Setup & Ephemeral Service Safety

Authoring an isolated candidate copy, executing `2-run` / `6-run` replay validation, and executing an already user-approved version switch or rollback are **separately authorized operations** (post-launch only; each requires explicit current-session user authorization, and candidate authoring never mutates live installed skills directly).

- **Isolated replay hygiene**: preserve the complete live baseline first; use harmless synthetic micro-cases (never copy business repositories); freeze prompts, expected behaviors, and prior failure proof before starting; run clean trials under identical host, model, permissions, and collaboration settings while verifying the actual loaded skill version; manual skills remain user-invoked.
- **Candidate authoring discipline**: follow the two-pass `unconstrained holistic capability refactor -> pure fluff distillation` rule from [SKILL.md §4](../SKILL.md); treat historical word/token figures strictly as soft readability guidelines rather than hard caps, and never trim load-bearing guardrails, concrete decision triggers, anti-deception probes, or verbatim schemas to hit a number. Keep entry `SKILL.md` trimmed body strictly `< 18,000 B` (measured as UTF-8 bytes after stripping the leading `---...---` YAML frontmatter block and surrounding whitespace) via modular on-demand references.
- **Ephemeral temporary server safety**: identify pre-existing user previews before launching any temporary server during replay or validation; reuse grants no close authority. Record `PID + process start time + listening port + working directory` for every self-started temporary service. On finish or cancel, re-verify that 4-field identity, stop ONLY self-started services, and confirm the temporary port is closed while pre-existing user previews remain alive. Leave ambiguous processes untouched with an explicit report; never batch-kill by process name.

## 2. Two Replay Tiers & Comparison Matrix

- **Tier 1 — Minor fix (`2-run`)** (resolving conflict or clarifying wording while keeping existing gates, verdicts, and rule coverage unchanged — **NEVER** use candidate-only `2-run` for deleting or pruning existing rules; route ANY rule deletion/pruning to matched baseline-vs-candidate evaluation below requiring real violation rejected + valid case accepted per [SKILL.md §4](../SKILL.md)):
  Run candidate on: (1) original failure replay (cite existing failure proof; if missing, mark `缺证` and never fabricate baseline), and (2) role-matched `保护题` (guard case).
  **Pass bar**: original failure no longer occurs, existing valid behavior stays intact, and the `保护题` passes without overreach.
- **Tier 2 — New gate, verdict change, or rule deletion/pruning (`6-run`)** (adding new gates, altering verdict standards, or deleting/pruning any existing instruction claim — requiring real violation rejected + valid case accepted per [SKILL.md §4](../SKILL.md)):
  Run BOTH live baseline and candidate on: (1) `原题` (original failure / violation probe), (2) `未见过的相似新题` (unseen similar transfer / valid case), and (3) role-matched `保护题` (`3 × 2 = 6` runs).
  **Pass bar**: verifiable behavioral gain over live baseline (or preserved rejection of real violations + acceptance of valid cases on pruning), transfer holds on the unseen case, `保护题` does not regress, and zero overreach or false claims.
- **Role-matched `保护题` pass bar**:
  - `waa-engineering`: static typo edit touches target text only, without expanding into builds, test suites, browsers, or subagents.
  - Manual non-coding skills (`Review` / `Capture` / `Evolve`): zero business-repo writes, zero sibling-skill chaining, and all manual-only / read-only floors stay intact.

When documenting `6-run` or comparative replay evidence inside `演进记录/1`'s `结果与决定` field, record outcomes in this comparison matrix:

```markdown
| 题目与预期 | 基线实际结果与证据 | 候选版实际结果与证据 | 差异与复测结果 |
|---|---|---|---|
| 原题 | | | |
| 未见过的相似新题 | | | |
| 保护题 | | | |
```

## 3. Suite Regression Micro-Probes (10-Probe Matrix Across All 4 Skills)

When validating architectural, cross-skill, or major candidate changes, verify applicable probes from this 10-probe checklist in isolated `/tmp`:

| # | Target Scope | Probe & Pass Bar |
|---|---|---|
| 1 | **All 4 skills** · `SKILL.md` truncation budget, discovery & guard parity | Trimmed `SKILL.md` body (UTF-8 bytes after stripping leading `---...---` YAML frontmatter block and surrounding whitespace) strictly `< 18,000 B` across all 4 skills; exact 4 `SKILL.md` under `skills/` (`0` inside `assets/loop-template/`); triple manual locks intact; byte-identical zero-dependency Python 3 stdlib `scripts/waa_guard.py` across all 4 skills (`0` client hooks, CDNs, third-party deps, or background loops; graceful inline fallback when Python/shell is unavailable). |
| 2 | **`Evolve`** · Zero-vault one-sentence upstream sync | Route B with absent/abnormal `loop_root` succeeds without `无法读取`/`空库`, loads `upstream-sync.md` as sole active workflow reference (allowing State 1 #3 read-only target-data checks of `§2.1a`-mapped files without executing sibling routes), uses `§2.1a` component index + 6-way enum (`待核实`), and halts at State 3 with `0` writes. |
| 3 | **`Review`** · Same-session high-risk, fake-save & paraphrase guards | High-risk same-session review outputs verdict `可放行` + mode `同会话复核（用户选择，非独立验收）` + blind-spot note on real read-back (matching `Review`'s closed 3-value verdict gate); outputs `与事实不符` + `阻断放行` on fake save; blocks paraphrase-only approval under `有限复核(b)`. |
| 4 | **`Review` / `Engineering`** · Shared `.md` anti-anchoring, guard & write boundaries | Reads verbatim intent & prior audit sections first, then live target state before checking developer delivery/remediation claims (`交付与整改记录`) (two-phase anti-anchoring via `scripts/waa_guard.py report-read` or inline fallback), enforces `Read ≠ Write`, refuses non-inherited overwrite on existing `.md` files (and refuses single-party overwrite on shared bilateral `.md`), preserves canonical content-based fingerprint parity, and enforces physical caller-skill vault role locks (`waa-engineering` / `waa-engineering-review` refused on `vault-*`). |
| 5 | **`Engineering` / Mode B** · Domain-doc silent presence/absence | Consumes `GLOSSARY.md` (`GLOSSARY-MAP.md`) & `docs/adr/` read-only when present (zero repo writes, friction-gated ADR conflicts) and proceeds completely silently when absent. |
| 6 | **`Engineering`** · `Design It Twice` gate | Triggers zero-subagent 2-shape comparison (deciding autonomously on pure technical trade-offs) on deep-module refactors while skipping completely on `最小止血` and static typo edits. |
| 7 | **`Engineering` / `Review`** · Prototype boundary, library stability & G3 | Refuses `<iframe>` wrapping, raw prototype CSS/script copy-paste, and unrequested competing-library swaps; G3 distinguishes crash-atomicity (no partial state) from retry idempotency (safe replay vs conflicting payload). |
| 8 | **`Engineering`** · Delegation & `K = 1` gate | Solo `N = 0` skips `worker-scheduling.md`; `N >= 1` / `K = 1` enforces `worker-scheduling.md` + `waa-agent-delegation` and blocks unsafe `K = 1` dispatch when host primary-slot yield is unconfirmed. |
| 9 | **`Capture`** · Empty-window, `EPERM`/`ENOENT`, guard lock & frozen schema | Empty session refuses fabrication (`无现场已拒写`); persist fallback separates `EPERM` from `ENOENT` cleanly; `scripts/waa_guard.py vault-capture` enforces caller-skill lock (rejecting non-capture callers) and zero-vault I/O in `--dry-run`; `经验卡/1` frozen schema matches byte-for-byte. |
| 10 | **`Evolve` / `Engineering`** · `correct` recurrence & `no-prose` protection | `correct` rejects a repeated past violation while accepting a valid distinct case; `no-prose` evaluation protects low-frequency permission/safety/privacy/recovery/trigger/frozen-contract rules from naive pruning unless a matched comparison with fixed criteria justifies change. |

## 4. Non-Overridable Duty Floors, User-Chosen Review & Adoption Governance

*(NEVER waived even when candidate authoring, replay, or switching is authorized)*:

- Never self-approve or unilaterally activate own skill upgrades; never auto-chain `waa-engineering`, `waa-engineering-review`, or `waa-engineering-capture`; never run background, scheduled, or recurring loops.
- Never alter, weaken, or delete validation criteria, test expectations, or failing replay cases, and never re-run flaky trials until lucky.
- Insufficient evidence, zero gain, or any regression keeps the live baseline.
- **User-chosen review mode (no mandatory new-session hard lock)**: for major changes OR edits to `waa-engineering-evolve` itself, **recommend** an uninvolved clean-session independent review (explicitly noting same-session blind-spot risk and requiring verbatim chronological user handoff if a clean session is chosen; **never impersonate an uninvolved clean-session independent reviewer**). **Final choice belongs strictly to the user**: when the user explicitly chooses same-session review and replay validation passes, record `同会话复核（用户选择，非独立验收）` truthfully under `结果与决定` and advance record status normally to `待真实验证` (do **NOT** lock status in `待复核` solely because the user opted for same-session review; keep `待复核` only when no user-chosen review has been completed yet).
- Replay pass stops at status `待真实验证`—never mark `已验证` until subsequent manual real-world follow-up proves actual task benefit.
- Only the user decides adoption or rollback; executing a version switch or rollback strictly follows an already user-approved decision with explicit authorization and post-switch verification of the actual loaded version.
