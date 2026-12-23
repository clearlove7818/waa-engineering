# Evolve Reference: First-Time Private Library Bootstrap & `loop_root` Binding Protection

Load ONLY for **Route D (First-Time Private Library Bootstrap)** when the user explicitly requests or authorizes initializing a local private feedback library at a user-specified `<target_dir>` in the current session (e.g., `"/waa-engineering-evolve 在 <目标目录> 初始化经验库"`, or an immediate plain-Chinese approval like `"初始化吧"` in the same uncompacted session after confirming `<target_dir>`).

**Authorization floor**: NEVER invent `<target_dir>`, never choose a path inside a public business repository, and NEVER silently write `~/.config/waa-engineering/loop_root` without explicit user authorization and a user-specified target directory (after `/compact`, re-confirm explicit current-turn authorization per [SKILL.md §1](../SKILL.md)). Authorizing bootstrap never waives the 5 non-overridable duty floors in [SKILL.md §1](../SKILL.md).

## Deterministic Guard, Canonical Path Normalization & Four-Branch `loop_root` Protection

- **Preferred deterministic guard (`scripts/waa_guard.py`)**: when Python 3 and shell execution are available, run `python3 <this_skill_dir>/scripts/waa_guard.py vault-init --target-dir <dir>` (enforces physical caller-skill lock, input/overlap/symlink containment, all 4 pointer branches below, create-only template copy, and read-back verification). Pass `--allow-rebind` **ONLY** after separate explicit user authorization to switch/rebind an existing different-directory `loop_root` (Branch 3). **Graceful inline fallback**: when Python 3 or shell execution is unavailable, execute the exact validation and 4-branch protocol below directly.

Before touching `~/.config/waa-engineering/loop_root` (or an explicitly specified isolated test pointer path during testing):
- **Input validation & forbidden-overlap rejection**:
  - Require a single non-empty path line for both `<target_dir>` and any existing pointer content; reject empty/whitespace-only text, multi-line text, control characters (`\x00`–`\x1f`, `\x7f`), and relative paths (except a leading `~/...` expanded to `$HOME/...`).
  - After canonical normalization, reject any `<target_dir>` overlapping (inside, equal to, or an ancestor containing) a Git repository (`.git`), an installed skill directory (e.g., containing `SKILL.md`), or `~/.config/waa-engineering/` — **STOP immediately** with zero writes and ask the user for a clean private directory.
- **Canonical absolute-path normalization & symlink containment**:
  - Expand any leading `~` to `$HOME`, resolve `.` / `..`, and normalize to a canonical absolute path (resolving symlinks on any existing path prefix) for **both** `<target_dir>` and any valid single-line existing pointer path before comparing Branch 2 vs Branch 3. Never compare raw unnormalized strings.
  - Enforce `lstat` / `O_NOFOLLOW` containment on `<target_dir>`, its 4 subdirectories (`01-待复盘/`, `02-已归结/`, `03-演进记录/`, `模板/`), starter files, and the pointer file so no symlink or dangling symlink escapes `<target_dir>` or redirects writes outside it; on any dangling-symlink or escape detection, **STOP immediately** with zero writes and report the blocker.
- **Sandbox / permission denial halt branch**: if host sandbox or OS permissions block inspecting or writing the pointer file, or block creating subdirectories/starter files under `<target_dir>`, **STOP immediately**—leave any existing pointer file and directories 100% untouched, do NOT write to an alternate path or retry via workarounds, and report the exact platform restriction and untouched state.

Inspect the existing pointer file across **all 4 explicit branches**:

1. **Pointer does not exist (`指针不存在`)**:
   - Non-destructively create missing subdirectories (`<target_dir>/01-待复盘/`, `02-已归结/`, `03-演进记录/`, `模板/`) and copy missing starter files from `assets/loop-template/` (`README.md`, `模板/{经验卡.md, 演进记录.md}`) byte-for-byte in **create-only** mode (never overwrite any pre-existing file).
   - Write the canonical single-line `<target_dir>` to the pointer file (creating parent `~/.config/waa-engineering/` if needed).
   - **Read back** both the pointer file and all 4 subdirectories + 3 starter files on disk to confirm before reporting bootstrap success truthfully per [SKILL.md §7](../SKILL.md) (listing newly copied vs preserved pre-existing files).
2. **Pointer exists and resolves to the same canonical directory (`指向相同目录`)**:
   - Keep the pointer file **untouched** and **ONLY non-destructively backfill missing subdirectories and missing starter files** from `assets/loop-template/`—**never** overwrite any existing `README.md`, template, handbook, or `F-*/E-*` record; read back to confirm and report backfilled vs preserved items.
3. **Pointer exists as a valid single-line path pointing to a different canonical directory (`指向不同目录`)**:
   - Applies ONLY when the existing pointer file is readable, parses cleanly as one non-empty path line, and its canonical path differs from the canonical `<target_dir>`.
   - **Preserve the existing pointer binding 100% untouched!** Never automatically overwrite an existing `loop_root` binding merely because the user authorized initializing a new `<target_dir>` (you may non-destructively initialize `<target_dir>` if requested, or pause before rebinding, while keeping the existing pointer file unchanged and reading it back to confirm).
   - Switching `loop_root` to a different directory requires separate **explicit user authorization to switch/rebind (`明确授权切换绑定`)**. Report the preserved binding clearly per [SKILL.md §7](../SKILL.md).
4. **Pointer is empty, multi-line, relative, control-char, malformed, unreadable, or sandbox-blocked (`空 / 多行 / 相对或异常路径 / 格式异常 / 不可读或沙箱拒读`)**:
   - Applies whenever the existing pointer file is empty/whitespace-only, contains multiple non-empty lines, holds a relative path (other than leading `~/...`), control characters, or malformed/non-path text, or cannot be read/confirmed due to I/O or sandbox restrictions.
   - **Never overwrite or delete** the pointer file; leave the pointer file and directories untouched and report the exact anomaly explicitly per [SKILL.md §7](../SKILL.md).
