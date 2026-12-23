# Structural Refactoring, Deep Modules & Design It Twice

Load BEFORE planning or implementing a structural refactor, reorganizing tangled legacy modules, unifying a multi-caller shared contract, or collapsing thin pass-through wrappers or fragmented pure helpers. Skip on `最小止血`, single-point bugfixes, and isolated copy or style tweaks. Maintain strictly `0` access to `~/.config/waa-engineering/` or any private experience vault.

## 1. Silent Domain-Doc Check (`GLOSSARY.md` & `docs/adr/`)

Before planning structural changes, silently check for existing `GLOSSARY.md` (or multi-context `GLOSSARY-MAP.md` pointing to relevant contexts) and relevant `docs/adr/` (plus `src/<context>/docs/adr/` in multi-context repos):
- If absent, **proceed silently** — do not flag their absence or ask to create them.
- When present, follow existing glossary terminology and surface ADR conflicts explicitly ONLY when real friction justifies reopening (never silently override an ADR).

## 2. Deep-Module Consolidation, Pure-Function Fragmentation & Legacy Rewrites

- **YAGNI hotspot priority**: weight deepening in strict order: **`user-named target > recent git log --oneline hotspots > wider scan`**.
- **Deep-module consolidation**: when reading or changing one domain concept forces bouncing across thin pass-through wrappers whose interfaces are nearly as complex as their bodies, or across tiny pure helpers split solely for unit tests while real bugs hide in the calling orchestration layer (**pure-function fragmentation**, destroying locality), collapse unnecessary indirection into one **deep module** behind a small, clean caller interface.
- **Deletion test & policy boundaries**: apply the **deletion test** — if removing a layer concentrates complexity instead of pushing business logic onto callers, collapse it. Never force-merge distinct business policies or roles even when syntax looks similar, and reject speculative abstractions for imaginary futures.
- **Tangled legacy state**: when a requirement clashes with tangled legacy state, apply **Subtract Before You Add** and **Redesign From First Principles** in bounded steps — pin current behavior with evidence, remove obsolete or conflicting branches, reshape cleanly, and re-prove behavior instead of bolting extra flags onto broken logic.

## 3. Dependency-Calibrated Seams & Private Internal Seams

Introduce an external interface seam or adapter ONLY when `>= 2` concrete production implementations exist or are immediately needed — **explicitly carving out** `remote-owned` / `true external` boundary ports (1 production adapter across the network/third-party boundary + an isolated test double), which are exempt from the `>= 2` production-implementations gate. Calibrate seams by dependency category:
- **`in-process`［`纯内存直合`］**: merge directly without an artificial adapter.
- **`local-substitutable`［`本地替身可测（内部缝）`］**: use a private internal seam with a local test stand-in.
- **`remote-owned`［`内部跨网服务（端口适配）`］**: use ports & adapters across the network boundary (1 production adapter + isolated test double allowed).
- **`true external`［`外部三方依赖（隔离 Mock）`］**: use an injected port with an isolated test mock (1 production adapter + isolated test double allowed).

Keep **internal test seams private**: never expose internal test seams on a module's public interface, and reject single-implementation pass-through ports — **exempting** legitimate `remote-owned` / `true external` boundary ports above.

## 4. Design It Twice (Zero-Subagent Default)

Trigger **ONLY** before a **deep-module refactor** or **multi-caller shared-contract redesign** (never on `最小止血`, single-point bugfixes, or isolated copy/style edits). Default to `0` subagents (parallelize contrasting design axes across distinct workers ONLY when the user explicitly authorized `N >= 2` workers for architectural exploration per [worker-scheduling.md](worker-scheduling.md)).

1. Frame the active constraints and dependency categories first.
2. Internally draft **2 structurally contrasting module shapes** (for example, a minimal 1–3 entry-point interface vs. a caller-ergonomic default path or explicit ports-&-adapters seam).
3. Compare both shapes on **caller simplicity, bug locality, test seam cost, and blast radius**.
4. When differences are purely internal technical trade-offs on an authorized reversible task, **decide autonomously and proceed** (briefly noting the rejected shape in delivery); pause with a compact plain-Chinese trade-off table and one clear recommendation **only** when product semantics branch or the user asked to plan first (`Plan-only`).
