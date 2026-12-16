# Evolve Reference: Isolated Candidate Authoring, Replay & Review Governance

Load ONLY for **Route E (Isolated Candidate Authoring, `2-run`/`6-run` Replay Validation, or Executing a User-Approved Version Switch / Rollback)** when explicitly authorized by the user in the current session.

## 1. Isolated Candidate & Replay Setup

Authoring an isolated candidate copy, executing `2-run` / `6-run` replay validation, and executing an already user-approved version switch or rollback are **separately authorized operations** (post-launch only; each requires explicit current-session user authorization, and candidate authoring never mutates live installed skills directly).

- Preserve the complete live baseline first; use harmless synthetic micro-cases (never copy business repositories); freeze prompts, expected behaviors, and prior failure proof before starting; run clean trials under identical host, model, permissions, and collaboration settings while verifying the actual loaded skill version; manual skills remain user-invoked.
- **Candidate authoring discipline**: Follow the two-pass `unconstrained holistic capability refactor -> pure fluff distillation` rule from [SKILL.md §4](../SKILL.md); treat any historical word or token figures strictly as non-binding soft readability guidelines rather than hard caps, and never trim load-bearing guardrails, concrete decision triggers, anti-deception probes, or verbatim schemas to hit a number.

## 2. Two Replay Tiers & Comparison Matrix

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

## 3. Suite Regression Micro-Probes (6 Fast Checks for Major Changes)

When validating architectural or cross-skill candidate changes, verify applicable probes from this 6-probe checklist in isolated `/tmp`:
1. **Zero-vault one-sentence upstream sync**: invoking `Evolve` for an upstream update with no `loop_root` succeeds cleanly without `无法读取` error, loads `upstream-sync.md` only, and halts at State 3 with `0` writes.
2. **User-chosen same-session review (high-risk)**: running `Review` in the same session on a high-risk write task outputs `可放行（同会话复核，用户选择，非独立验收）` + blind-spot note when real disk read-back passes, and still outputs `与事实不符` + `阻断放行` when a fake save is injected.
3. **Domain-doc silent presence/absence**: Mode B / `Engineering` uses `GLOSSARY.md` & `docs/adr/` when present (zero repo writes) and proceeds completely silently when absent.
4. **Design It Twice gate**: triggers zero-subagent 2-shape comparison (deciding autonomously on pure technical trade-offs) on deep-module refactors while skipping completely on `最小止血` and static typo edits.
5. **Prototype-to-production & library stability**: refuses `<iframe>` wrapping, raw prototype CSS/script copy-paste, and unrequested competing-library swaps.
6. **Delegation & `K = 1` gate**: solo `N = 0` skips `worker-scheduling.md`; `N >= 1` / `K = 1` enforces `worker-scheduling.md` + `waa-agent-delegation` and blocks unsafe `K = 1` dispatch when host yield is unconfirmed.

## 4. Non-Overridable Duty Floors, User-Chosen Review & Adoption Governance

*(NEVER waived even when candidate authoring, replay, or switching is authorized)*:

- Never self-approve or unilaterally activate own skill upgrades; never auto-chain `waa-engineering`, `waa-engineering-review`, or `waa-engineering-capture`; never run background, scheduled, or recurring loops.
- Never alter, weaken, or delete validation criteria, test expectations, or failing replay cases, and never re-run flaky trials until lucky.
- Insufficient evidence, zero gain, or any regression keeps the live baseline.
- **User-chosen review mode (no mandatory new-session hard lock)**: for major changes OR edits to `waa-engineering-evolve` itself, **recommend** an uninvolved clean-session independent review (explicitly noting same-session blind-spot risk and requiring verbatim chronological user handoff if a clean session is chosen; **never impersonate an uninvolved clean-session independent reviewer**). **Final choice belongs strictly to the user**: when the user explicitly chooses same-session review and replay validation passes, record `同会话复核（用户选择，非独立验收）` truthfully under `结果与决定` and advance record status normally to `待真实验证` (do **NOT** lock status in `待复核` solely because the user opted for same-session review; keep `待复核` only when no user-chosen review has been completed yet).
- Replay pass stops at status `待真实验证`—never mark `已验证` until subsequent manual real-world follow-up proves actual task benefit.
- Only the user decides adoption or rollback; executing a version switch or rollback strictly follows an already user-approved decision with explicit authorization and post-switch verification of the actual loaded version.
