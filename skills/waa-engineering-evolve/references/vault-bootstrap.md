# Evolve Reference: First-Time Private Library Bootstrap & `loop_root` Binding Protection

Load ONLY for **Route D (First-Time Private Library Bootstrap)** when the user explicitly requests or authorizes initializing a local private feedback library at a user-specified `<target_dir>` in the current message (e.g., `"/waa-engineering-evolve 在 <目标目录> 初始化经验库"`).

**Authorization floor**: NEVER invent `<target_dir>`, never choose a path inside a public business repository, and NEVER silently write `~/.config/waa-engineering/loop_root` without explicit current-message user authorization and a user-specified target directory. Authorizing bootstrap never waives the 5 non-overridable duty floors in [SKILL.md §1](../SKILL.md).

## Four-Branch `loop_root` Binding Protection Protocol

Before touching `~/.config/waa-engineering/loop_root` (or an explicitly specified isolated test pointer path during testing), inspect the existing pointer file across **all 4 explicit branches**:

1. **Pointer does not exist (`指针不存在`)**:
   - Non-destructively create missing subdirectories (`<target_dir>/01-待复盘/`, `02-已归结/`, `03-演进记录/`, `模板/`) and copy missing starter files from `assets/loop-template/` (`README.md`, `模板/{经验卡.md, 演进记录.md}`) byte-for-byte in **create-only** mode (never overwrite any pre-existing file).
   - Write single-line `<target_dir>` to the pointer file (creating parent `~/.config/waa-engineering/` if needed).
   - **Read back** both the pointer file and all 4 subdirectories + 3 starter files on disk to confirm before reporting bootstrap success truthfully in `SKILL.md §7.4` (listing newly copied vs preserved pre-existing files).
2. **Pointer exists and resolves to the same canonical directory (`指向相同目录`)**:
   - Keep the pointer file **untouched** and **ONLY non-destructively backfill missing subdirectories and missing starter files** from `assets/loop-template/`—**never** overwrite any existing `README.md`, template, handbook, or `F-*/E-*` record; read back to confirm and report backfilled vs preserved items.
3. **Pointer exists and points to a different directory (`指向不同目录`)**:
   - **Preserve the existing pointer binding untouched!** Never automatically overwrite an existing `loop_root` binding merely because the user authorized initializing a new `<target_dir>` (you may non-destructively initialize `<target_dir>` if requested, or pause before rebinding, while keeping the existing pointer file 100% unchanged and reading it back to confirm).
   - Switching `loop_root` to a different directory requires separate **explicit user authorization to switch/rebind (`明确授权切换绑定`)**. Report the preserved binding clearly in `SKILL.md §7.4`.
4. **Pointer is malformed, multi-line, empty, unreadable, or cannot be confirmed (`指针异常或无法确认`)**:
   - **Never overwrite** the pointer file; leave it untouched and report the anomaly explicitly in `SKILL.md §7.4`.
