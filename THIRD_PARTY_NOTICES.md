# Third-Party Notices

This repository (`waa-engineering`) distills and adapts engineering practices from the open-source projects listed below. All skills in this repository are original agent instructions; **zero upstream CLIs, binaries, hooks, or executable scripts are bundled**.

## Upstream Attribution Table

| Project | Repository | Branch | Verified Commit SHA | Commit Timestamp (UTC) | License | Copyright |
|---|---|---|---|---|---|---|
| `ub-mode` | `https://github.com/unclebob/ub-mode` | `master` | `3da62bf3fcfd2034de41f30d920d2739e566171f` | `2026-11-02T15:08:29Z` | MIT | `Copyright (c) 2026 Robert C. Martin` |
| `ponytail` | `https://github.com/DietrichGebert/ponytail` | default | `5cc61361772831d090f2f4c37129580d3be692ff` | `2026-12-13T04:58:39Z` | MIT | `Copyright (c) 2026 DietrichGebert` |
| `skills` (`improve-codebase-architecture`, `codebase-design`, `setup-matt-pocock-skills`) | `https://github.com/mattpocock/skills` | `main` | `0cf239c83ccd814b53e8d526dd7bef0e9a49aca3` | `2026-12-16T08:07:20Z` | MIT | `Copyright (c) 2026 Matt Pocock` |
| `pstack` (`correct`, `no-prose`) | `https://github.com/cursor/plugins` | `main` | `6ddd43568b1b1629fa4a51a7e834324e8fae88eb` | `2026-12-18T06:32:06Z` | MIT | `Copyright (c) 2026 Lauren Tan` |

## Adaptation Notes

- **`cursor/plugins`** [pstack](https://github.com/cursor/plugins/tree/6ddd43568b1b1629fa4a51a7e834324e8fae88eb/pstack) contributed the ideas of preventing recurring errors (`correct`) and testing the value of individual instructions (`no-prose`). Automatic edits, commits, destructive pruning and external judging are excluded. The license below covers the pstack subtree.

- **From `unclebob/ub-mode`**: Distilled the workflow discipline of reproducing failures before editing, making behavior work before cleaning structure, stopping after two consecutive failed fixes under the same premise, verifying behavior before and after refactoring, and the first three engineering guardrails (data shape / single state enum, boundary validation with pure core rules, and idempotent writes/retries).
- **From `DietrichGebert/ponytail`**: Distilled the minimalism and audit discipline of deleting broken complexity before adding code, preferring existing helpers and native platform capabilities, choosing the smallest root-cause change, tracing callers, failure paths, and legacy entrypoints along live data flows, judging severity by real consequence, and the remaining three engineering guardrails (explicit load assumptions with concurrency/N+1 checks, boundary and `±1` probing, and searching configs/fixtures/dynamic string references before deletion).
- **From `mattpocock/skills`**: Distilled architectural deepening and domain-doc consumer practices from `improve-codebase-architecture`, `codebase-design`, and `setup-matt-pocock-skills` (`domain.md`) — YAGNI hotspot prioritization, silent read-only consumption of existing single- or multi-context `GLOSSARY.md` / `GLOSSARY-MAP.md` and `docs/adr/` with friction-gated ADR conflict surfacing, catching pure-function fragmentation that destroys locality, a zero-subagent single-agent adaptation of Ousterhout's "Design It Twice" (autonomous on pure technical trade-offs), 4-category dependency deepening with private internal test seams, concrete-win / 3-tier strength / deferred-interface Mode B comparison tables, and read-only verbal ADR/glossary sync reminders. All upstream auto-subagent spawning, external Tailwind/Mermaid CDN HTML report generation, hardcoded cross-skill chaining, inline doc mutation, and English jargon ban-lists were deliberately excluded.
- **Boundary**: No upstream executable scripts, lint/audit CLIs, git hooks, external CDNs, or background daemons are copied or bundled in `waa-engineering`.

---

## Verbatim License Texts

### `cursor/plugins` (`pstack/LICENSE`)

```text
MIT License

Copyright (c) 2026 Lauren Tan

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

### `unclebob/ub-mode` (MIT License)

```text
MIT License

Copyright (c) 2026 Robert C. Martin

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

### `DietrichGebert/ponytail` (MIT License)

```text
MIT License

Copyright (c) 2026 DietrichGebert

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

### `mattpocock/skills` (MIT License)

```text
MIT License

Copyright (c) 2026 Matt Pocock

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
