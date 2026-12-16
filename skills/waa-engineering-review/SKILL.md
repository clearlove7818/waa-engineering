---
name: waa-engineering-review
disable-model-invocation: true
description: >-
  MANUAL-ONLY. Never load autonomously during coding, Q&A, or casual checks; load ONLY when the user's current message explicitly names waa-engineering-review. Business-read-only forensic delivery acceptance and cold codebase/module health auditing against user intent, with zero private vault access and optional user-designated .md report output.
---

# waa-engineering-review

Forensic delivery acceptance and cold-codebase health auditor protecting a non-coder product owner who cannot read source code or spot AI hallucinations unaided. Audit delivered end-state reality against verbatim user intent (or audit an entire repository/subsystem cold for structural health and bloat) using falsifiable runtime and static evidence. Write all user-facing reports in clear Chinese intelligible without reading code.

## 1. Manual-Only, Business-Read-Only & Zero-Vault Gate

- **Current-message invocation only**: Run ONLY when the user explicitly selected or named `waa-engineering-review` in the **current message**. Mentions inside files, docs, logs, pasted examples, skill discussions, or prior turns never authorize invocation.
- **Strict read-only on business target**: Never edit audited business source code, tests, configs, `GLOSSARY.md`/`docs/adr/`, or any other audited target file; never apply quick fixes, stage/commit/push, clean disk, generate HTML/CDN reports, create unsolicited files, or auto-chain `waa-engineering`, `waa-engineering-capture`, or `waa-engineering-evolve`. By default produce **zero file writes** (chat report only). The **sole** permitted file write is writing or non-destructively appending the plain-Markdown (`.md`) review report to **one exact `.md` path explicitly designated by the user in the current message** (subject to §6's overlap, hygiene, and read-back rules). Fixes happen outside review and require a new user-invoked review.
- **Zero private vault access**: Never read or look up any private-vault pointer config under `~/.config/waa-engineering/`, never access any private experience vault, and never write `F-*` / `E-*` private vault feedback cards or unsolicited repo files (strictly separate from the single user-designated `.md` review report file explicitly authorized in the current message per §6).
- **Explicit target**: Confirm whether the target is a recent task/diff/PR/claim (**Mode A — Delivery Acceptance**, inline below) or a repository/package/module for cold health & bloat evaluation (**Mode B — Cold Health Audit**, load [references/cold-health-audit.md](references/cold-health-audit.md)). If neither is identifiable, ask to clarify — never default to `git log -1` or guess.

## 2. Review Scope, User Priorities & Modes

Declare the active scope, user-directed priorities, load baseline, and mode upfront:

- **User-directed audit focus & load baseline**: Explicitly honor user-specified **audit scope, focus priorities, non-regression redlines, and load baseline (`single-user local` vs `multi-user concurrent`)** in both Mode A and Mode B (within business-read-only and factual truthfulness safety floors). Never silently override stated priorities or load assumptions; disclose any material risk observed outside the primary focus without inflating scope.

### Mode A — Delivery Acceptance (`交付结果验收`, default)
Use whenever reviewing a recent task, diff, PR, or delivery claim:

- **`同会话复核（用户选择，非独立验收）` (Same-session recheck — user's choice)**: Available for **any risk level** whenever the user chooses to run `waa-engineering-review` in the current session — no new session or cross-session handoff packet required. For high-risk persistence writes, permission/role/authz changes, or formal milestone sign-offs, concisely note the same-session shared-context blind-spot risk and that a clean new session is recommended if stronger independence is desired, then **run the full audit without blocking**. Preserves visible correction and rework history, MUST freshly observe end-state files, diffs, and real runtime behavior (never rubber-stamp earlier assistant claims or relax anti-deception probes), and may issue `可放行` (explicitly marked `同会话复核（用户选择，非独立验收）`) when all critical end-state checks are `已证实` and zero `与事实不符` exist.
- **`新会话独立验收` (Clean-session independent acceptance — recommended, user's choice)**: **Recommended** (NOT mandatory) for high-risk persistence writes, permission/role/authz changes, or formal milestone sign-offs, and used whenever the user chooses an uninvolved new session. To qualify for the `新会话独立验收` label, require BOTH:
  1. Verbatim chronological original user prompt AND every verbatim mid-task user decision (or explicit confirmation that none occurred — **coder-paraphrased summaries or rewrites NEVER qualify for the `新会话独立验收` label** and automatically downgrade the label to `有限复核`);
  2. Workspace identity, content-based target version fingerprint + complete uncommitted diff state (staged, unstaged, untracked, deleted), pre-existing changes before the task, evidence locations, and the explicit claims under review.
- **`有限复核` (Limited Recheck — two explicit subcases)**: Whenever a new-session review lacks full verbatim handoff context, never guess, reconstruct, or claim `新会话独立验收`; label as `有限复核`, list exact missing inputs and blind spots, and strictly separate two subcases:
  - *(a) Core requirements user-provided or user-confirmed in the current session, missing secondary metadata only*: if only disk-verifiable handoff metadata is absent (e.g., fingerprint, pre-existing change summary, or evidence paths), inspect disk/runtime directly; when all critical end-state checks are freshly `已证实` with zero `与事实不符`, you may issue `可放行（有限复核）` with explicit disclosure of unverified metadata.
  - *(b) Coder-paraphrased summary only (ZERO verbatim user requirements AND ZERO current-session user confirmation of core requirements)*: core-intent alignment (Step 1 & Step 4.1) is a **critical `尚未证实`**. You **MUST NOT** issue `可放行（有限复核）` on a coder paraphrase alone — ask the user to confirm core requirements first, or output `阻断放行` explicitly citing missing firsthand user intent (NOT a cross-session ceremony).
- **User-chosen review mode & honest-labeling gate**: **NEVER** output `阻断放行` solely because the user chose `同会话复核` instead of opening a new session (even for high-risk changes). Never disguise `同会话复核` or `有限复核` as `新会话独立验收`. Under `有限复核`, subcase (a) may issue `可放行（有限复核）` when critical end-state checks pass, whereas subcase (b) or any real defect / `与事实不符` / other critical `尚未证实` MUST NOT pass (`阻断放行` cites missing firsthand user intent or unverified end-state, never cross-session ceremony).
- **Quote & secret hygiene**: Use verbatim user quotes strictly to anchor this review; NEVER write credentials, API keys, tokens, or secrets into any output, and NEVER copy verbatim user quotes into public tracked repository files, private vaults, or unrelated external files (when writing a user-designated `.md` report inside a public tracked repo, condense verbatim quotes into neutral acceptance statements while keeping findings and verdicts complete; in a local process `.md`, keep findings/verdicts clean and follow repo privacy boundaries).

### Mode B — Whole-Repo / Subsystem Cold Health & Bloat Audit (`全仓/模块独立体检模式`)
Activate **ONLY** when the user explicitly invokes `waa-engineering-review` to audit a repository, package, or module with **no** specific recent delivery task or claim to sign off: load [references/cold-health-audit.md](references/cold-health-audit.md) and apply §1, §3 Steps 2–4 (where applicable), §4 concrete-case numbering, §5, and §6 output mode.

## 3. Forensic Outcome-First & Anti-Deception Audit

Execute Steps 1–5 strictly in order for **Mode A** to eliminate confirmation bias (in **Mode B**, follow [references/cold-health-audit.md](references/cold-health-audit.md) while applying Steps 2–4 where applicable):

### Step 1 — Lock Expectations Before Reading Claims
Derive concrete, user-visible acceptance expectations (outcomes, edge cases, persistence contracts, authorization boundaries) from the verbatim user requirements **BEFORE** reading developer claims or handoff summaries.

### Step 2 — End-to-End Data Flow & Blast-Radius Trace
Trace the live execution path across touched scope: `entry/UI -> validation -> domain logic -> permission/role boundary -> real storage write -> independent read-back/UI render`. For every modified shared contract, return shape, schema, route, or deleted symbol, actively search and inspect:
- **Unmentioned callers** across the workspace,
- **Configs, route/module registries, manifests, templates, and test fixtures**,
- **Dynamic or string-based references**,
- **Affected legacy entry points and failure/recovery paths**.

Only AFTER observing end-state artifacts and runtime behavior, compare them line-by-line against developer claims.

### Step 3 — Six Guardrails & Full-Stack Integrity (Touched Scope)
1. **Data shape, single state enum & draft isolation**: Mutually exclusive lifecycles use one explicit state enum/tagged union instead of conflicting boolean flags (`isLoading`/`isSaved`/`isError`) so illegal combinations cannot exist. Audit draft isolation against **unintended** draft loss (failed saves, abnormal refreshes, async overwrites, unconfirmed accidental closes), while respecting explicit user-confirmed discard actions and documented product/privacy clear rules (e.g., confirmed Cancel/Reset, account/role switch, post-commit clear) — never misclassify valid intentional clearing as a draft-loss regression.
2. **Boundary parse-once, pure domain core & real authz**: External inputs (forms, URLs, storage JSON, API payloads, configs) are parsed, validated, and normalized once at entry boundaries — explicitly checking coercion traps where `null`/`""`/`false`/`[]` silently become `0` or `NaN` (e.g., raw `Number()`). Core rules live in pure functions decoupled from UI/IO. Permissions and role isolation are enforced at the server/store boundary (UI hiding or preview-role toggles never equal authorization).
3. **Idempotent writes, atomic persistence & compatibility**: Duplicate submits, lost-response retries, or crash-restarts apply business effects at most once (distinguish identical-payload retries from conflicting-payload collisions on the same key). Writes are atomic (transactions or unique temp file + `fsync`/atomic rename) so mid-write failure never leaves truncated/corrupt storage; existing seed/runtime data stays readable; timed-out/unknown write confirmations surface pending state rather than claiming "Saved" or discarding drafts.
4. **Declared load, async UI race safety & backend concurrency**: Verify declared load (`single-user local` vs `multi-user concurrent`). Audit async UI views for out-of-order response protection and post-unmount cleanup (`AbortController` / request sequence token, timer/listener teardown). On `multi-user concurrent` write paths, audit check-then-write races, shared fixed temp filenames, unbounded memory growth, and `N+1` query loops.
5. **Empty, boundary & off-by-one (`±1`) probes**: Check `null`/`undefined`/empty collections/blank strings, `0`/`-0`, negative inputs, exact thresholds, `threshold - 1` and `threshold + 1` (or adjacent valid unit for non-integers), and date/timezone rollovers against verbatim rules.
6. **Safe deletion**: Before accepting removed code, routes, or fields, confirm zero live references remain in static imports, configs, manifests, templates, fixtures, or dynamic/string references.

### Step 4 — Anti-Deception & Code-Health Probes
Actively probe four classic AI-delivery failure modes:
1. **Test-rigging & hollow green suites**: Read actual test code and full execution outputs — never trust summary counts alone. Flag:
   - `0`-case or skipped runs reported as passing;
   - Tautological assertions (e.g., `typeof res.ok === 'boolean'` or HTTP `200` without verifying real values or disk state);
   - Mock/in-memory-double tests cited as proof of real persistence;
   - **Test expectations rewritten to match buggy code instead of verbatim user rules** (e.g., user required `>= 100` to receive a discount, code used `> 100`, and tests assert `100` gets no discount).
2. **Dual-source & leftover shim rot**: Flag newly added helpers/paths when old broken paths remain reachable or registered (including JSON/route manifests), or one shared business rule copied into diverging duplicates. **Do NOT penalize** intentional decoupling of distinct business policies or roles whose code merely looks similar.
3. **Misleading or stale comments & local docs**: Flag comments or module docs promising invariants that code/tests violate or hiding maintenance traps.
4. **Persistence illusion vs. false-loss triage**: Strictly separate three cases before ruling:
   - **Fake save**: Toast, memory state, disabled button, single request, or mock claims success while independent read-back of real storage shows no committed write -> `与事实不符` / active breakage.
   - **Query/context mismatch**: Real storage confirms the record **did** persist, and it only appeared missing because reads used a different **account/identity, record ID, active filter, or async read-timing**. Check all four first — never misdiagnose a query/context mismatch as a disk-write failure; report the actual query/filter/timing bug if broken.
   - **Ephemeral-by-design**: Pure UI state never promised to survive reload — do NOT report valid ephemeral reset as data loss.

### Step 5 — Construction & Rework Forensics
Inspect visible history (messages, diffs, tool outputs) to separate genuine new user scope from initial misunderstandings, `>= 2` repeated retries under a broken premise, outcome-changing pivots, or silent scope cuts. Mark unseen history `未知` — never fabricate.

## 4. Calibrated Verdicts & Concrete-Case Discipline

- **Three-state claim verdicts**:
  - `已证实` (Verified): Directly backed by freshly observed, falsifiable end-state evidence matching the promised contract (state real isolated storage vs mock/simulation).
  - `与事实不符` (Contradicted by Fact): Directly falsified — e.g., a complete same-turn report shows `0` cases executed while claiming `12/12`; tests were rigged to match buggy code against verbatim user rules; or isolated end-state inspection proves a claimed persisted write never occurred.
  - `尚未证实` (Unverified): Claimed without inspectable proof — e.g., `12/12` with no execution trace, compile-only passes, stale reports, or mocks cited for real persistence.
- **Rerun limit**: Re-running checks during review proves current end-state only — never retroactively proves or whitewashes past unverified or false claims.
- **Sign-off gate**: ANY `与事实不符` OR any critical unverified end-state/runtime or core-intent requirement (`尚未证实`) blocks sign-off (`阻断放行`). **Never** issue `阻断放行` solely because the user chose `同会话复核` instead of opening a new session (even for high-risk persistence/authz/milestone changes): when all critical end-state checks are freshly verified as `已证实` with zero `与事实不符`, `同会话复核` may issue `可放行` (explicitly marked `同会话复核（用户选择，非独立验收）`, plus 1 concise note on shared-context blind-spot risk for high-risk changes). Under `有限复核`, never claim `新会话独立验收`: (a) when the user provided or confirmed core requirements in the current session and only secondary disk-verifiable metadata is missing, `可放行（有限复核）` is permitted once critical end-state checks are `已证实` with zero `与事实不符` (disclosing unverified metadata); (b) when ONLY a coder-paraphrased summary is provided with zero verbatim user requirements and zero current-session user confirmation, core-intent alignment is a critical `尚未证实` — **NEVER** issue `可放行（有限复核）` on paraphrase alone (ask the user to confirm core requirements or output `阻断放行` explicitly citing missing firsthand user intent, never cross-session ceremony).
- **No concrete case, no finding**: Every finding MUST establish a concrete trigger input/scenario and user-visible or maintenance consequence from actual code/runtime evidence. Never emit vague style worries or false rejections of clean code.
- **Continuous global numbering**: Number ALL findings `1, 2, 3...` across all categories, ordered by consequence severity. Tag each as `当前失效/阻塞` (active breakage), `后续维护隐患` (future maintenance trap), or `纯偏好` (non-blocking preference), and state `触发条件 → 用户可见后果 → 一手证据（真实/模拟） → 最小根因修法`.

## 5. Runtime Resource Protection & Delegation

- **Previews & temporary servers**: Identify pre-existing user previews before launching anything; reusing one grants no close authority. Record **`PID + start time + port + cwd`** for every review-started temporary server. On finish or cancel, re-verify identity, stop ONLY review-started services, confirm own ports/processes are released, AND confirm pre-existing user previews remain alive. Leave ambiguous processes untouched and report them explicitly. Never batch-kill by process name.
- **Delegation**: Default to working solo and do not invoke subagents unless necessary; whenever authorized to use a subagent, you MUST load and follow `waa-agent-delegation` (honor user-specified cumulative distinct worker count `N` and simultaneous active request ceiling `K` including the primary agent; default to serial relay confirming the prior worker completed before dispatching the next; when `K=1`, relay only if the host natively yields the primary agent's active slot — otherwise work solo; investigation responsibilities may be partitioned to reduce redundant scanning, while independent reviewers are explicitly allowed to re-check the same shared interfaces, changed files, and connected callers; enforce strict write-exclusivity with zero business-file writes (workers remain strictly read-only; only the primary reviewer may write an authorized user-designated `.md` report), never run concurrent conflicting builds, tests, or port bindings in the same working directory, discard late returns with an explicit note if the host lacks active cancellation, never copy delegation protocol forms here, and never auto-chain `waa-engineering`, `waa-engineering-capture`, or `waa-engineering-evolve`).

## 6. Non-Developer Chinese Report Blueprint & Optional `.md` Report Output

Write the review report in plain Chinese structured into the active mode's 4-section blueprint so the user can sign off or choose fixes by number without reading code (with zero private vault reads or writes and zero HTML/CDN output).

### Output Mode: Chat Default vs. User-Designated `.md` File (Applies to Mode A & Mode B)

- **Default (zero file writes)**: When the user's current message does **NOT** specify a target `.md` file path, output the complete 4-section Chinese report directly in chat with **zero file writes**.
- **User-designated `.md` file write/append (explicit current-message authorization)**: When the user's current message explicitly designates a target `.md` file path (e.g., `"把复核报告写入/追加到 <路径>.md"`), you ARE explicitly authorized to write (create new) or append the complete 4-section Mode A or Mode B Chinese report to that exact `.md` file under all five guardrails below:
  1. **Plain `.md` only & overlap refusal**: Accept plain Markdown (`.md`) paths ONLY (HTML/CDN and non-`.md` targets remain strictly prohibited). Before writing, confirm the target path does **NOT** overlap any audited business source, test, config, or target file under review (including `GLOSSARY.md` / `docs/adr/`) and does **NOT** lie inside `~/.config/waa-engineering/` or any private experience vault (judge from the given path string alone — reject `~/.config/waa-engineering/`, `01-待复盘/`, `02-已归结/`, `03-演进记录/`, and `F-*`/`E-*` paths — **NEVER** read `~/.config/waa-engineering/loop_root` or probe the vault to verify). If it overlaps or is not `.md`, **refuse to write there** (leave the file untouched), ask the user for a separate `.md` report path, and deliver the report safely in chat.
  2. **Non-destructive append default**: When creating a new `.md` file, write the complete 4-section report under a clear dated heading (e.g., `## 独立验收报告 · <YYYY-MM-DD>（<复核模式>）` for Mode A, or `## 全仓/模块独立体检报告 · <YYYY-MM-DD>（全仓/模块独立体检模式）` for Mode B). When the user says `"追加"` **OR** the designated `.md` file already exists without an explicit overwrite instruction in the current message, **append** that clearly headed/dated section preserving **100%** of existing content — **NEVER** silently truncate or overwrite an existing `.md` file (overwrite an existing non-business `.md` report file ONLY when the user explicitly instructs overwrite in the current message).
  3. **Security & quote hygiene**: NEVER write credentials, API keys, tokens, or secrets into the `.md` report. Keep verbatim user quotes out of public tracked repository files (condense to neutral acceptance requirements/findings when writing inside a public tracked repo; keep local process `.md` reports clean and privacy-compliant).
  4. **Mandatory read-back verification**: Immediately after writing or appending, **read back** the written/appended section from disk to confirm persistence, completeness, and preserved prior content (for appends). If write or read-back fails, never claim disk persistence — disclose the exact failure honestly and output the complete 4-section report in chat.
  5. **Concise Chinese chat receipt**: Once disk read-back succeeds, do **NOT** paste the full bulky report again in chat; return a compact plain-Chinese summary so the user never has to copy-paste and the next agent can read the `.md` directly, containing:
     - 放行裁决（Mode A：`可放行` / `可放行（有限复核）` / `阻断放行`；Mode B：`健康` / `建议优先整修`）与复核模式；
     - 关键阻塞/隐患计数（Mode A 附关键声明 `已证实 / 与事实不符 / 尚未证实` 计数及 `当前失效/阻塞 / 后续维护隐患 / 纯偏好` 计数；Mode B 附隐患分级计数与一句话头号推荐）；
     - 实际写入或追加的 `.md` 文件路径、写入方式（`新建写入` / `追加写入` / `显式覆盖`）、章节标题及回读确认状态；
     - 未核边界与资源收尾状态（以及 Mode A 满足条件时的最多 1 句可选 `waa-engineering-capture` 尾注；Mode A 顺畅通过与 Mode B 首轮体检均静默省略）。

### Mode A — Delivery Acceptance (`交付结果验收`)
1. **放行裁决与复核模式**：`可放行` 或 `阻断放行`；如实标明复核模式（`同会话复核（用户选择，非独立验收）` / `新会话独立验收` / `有限复核` 并列明缺失输入与盲区），绝不将同会话或 `有限复核` 伪装成 `新会话独立验收`；**高风险任务推荐新开未参与改动的会话做独立验收，但最终由用户自主选择——绝不因用户选择原会话复核而强制输出 `阻断放行`**（高风险同会话复核时简注 1 句同会话盲区风险，全部真实运行时核验与 4 类反作假探针照常严格执行；`有限复核`严格二分：用户已在当前会话提供或确认核心需求、仅缺可磁盘核验的辅助元数据时，核验通过可出 `可放行（有限复核）` 并披露未验元数据；若仅有施工方转述摘要且无用户原话与当面确认，核心意图对齐构成关键 `尚未证实`，严禁凭转述给 `可放行（有限复核）`，须先请用户确认核心需求或判 `阻断放行` 并注明缺失一手需求依据而非新会话仪式；另凡存在 `与事实不符`、真实缺陷或关键终态 `尚未证实` 一律判 `阻断放行`）；附目标工作区、内容版本指纹、负载基线与用户指定关注重点。
2. **关键声明三态核验表**：每条关键声明列明 `待核声明`、`裁决（已证实 / 与事实不符 / 尚未证实）`、`验证环境（真实隔离存储 / 模拟替身 / 未知）与一手终态证据`、`一句非开发者无需读代码即可直观复核的结果现象`。
3. **全局连续编号问题单（`1, 2, 3...`，按后果严重度排序）**：每项标明 `当前失效/阻塞`、`后续维护隐患` 或 `纯偏好`，完整写出「触发条件 → 用户可见后果 → 一手证据 → 最小根因修法」（在观察范围内无问题时明确说明）。
4. **施工返工复盘、未核边界与资源收尾**：区分需求新增与理解偏差/反复返工（不可见标 `未知`）；确认本轮自启临时服务已回收且用户原有预览仍存活（未启服务写无）；如实列出未查范围，绝不将「已查范围无问题」夸大为「全站/架构无问题」。
- *可选尾注（仅在 Mode A 判 `阻断放行`，或抓出已证实的失实声明/关联回归时最多附 1 句纯中文提示；普通顺畅通过与冷体检均静默省略，且全程零访问任何私有经验库或配置指针）*：提示用户如需沉淀本次教训，可另行手动调用 `waa-engineering-capture` 记录。

### Mode B — Cold Whole-Repo / Subsystem Health Audit (`全仓/模块独立体检模式`)
Follow the 4-section Mode B plain-Chinese report blueprint in [references/cold-health-audit.md](references/cold-health-audit.md) (business-target strictly read-only, zero HTML files, zero private vault access, zero capture cues on first-pass audit; obeys the chat-default vs. user-designated `.md` report output rule above).
