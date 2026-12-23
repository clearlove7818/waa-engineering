#!/usr/bin/env python3
"""Standalone, zero-third-party-dependency contract, behavioral & fingerprint verifier.

Lives outside skills/ while validating all 33 repo files (27 under skills/, including the
4 byte-identical stdlib scripts/waa_guard.py guards).

Suites 1–10 run 100% in memory (zero disk writes). Suite 11 tests waa_guard.py behavior
in an ephemeral self-cleaning /tmp directory and verifies zero repo writes & zero /tmp leftovers.

Usage:
    PYTHONDONTWRITEBYTECODE=1 python3 tests/verify_contracts.py
    PYTHONDONTWRITEBYTECODE=1 python3 tests/verify_contracts.py --self-test
    PYTHONDONTWRITEBYTECODE=1 python3 tests/verify_contracts.py --fingerprint [DIR] [--exclude-md RELPATH]
"""

import sys

sys.dont_write_bytecode = True

import argparse
import ast
import builtins
import contextlib
import hashlib
import importlib.util
import io
import json
import os
import posixpath
import re
import stat
import subprocess
import tempfile
import time
import urllib.parse
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Sequence, Set, Tuple

try:
    import yaml as _pyyaml  # type: ignore
except ImportError:
    _pyyaml = None

REPO_ROOT = Path(__file__).resolve().parent.parent

SKILLS_ORDER: Tuple[str, ...] = (
    "waa-engineering",
    "waa-engineering-review",
    "waa-engineering-capture",
    "waa-engineering-evolve",
)

MANUAL_SKILLS: Tuple[str, ...] = (
    "waa-engineering-review",
    "waa-engineering-capture",
    "waa-engineering-evolve",
)

EXPECTED_SKILL_FILE_COUNTS: Dict[str, int] = {
    "waa-engineering": 7,
    "waa-engineering-review": 5,
    "waa-engineering-capture": 4,
    "waa-engineering-evolve": 11,
}

ALLOWED_SKILL_SCRIPTS: frozenset = frozenset(
    f"skills/{skill}/scripts/waa_guard.py" for skill in SKILLS_ORDER
)

EXPECTED_TOTAL_REPO_FILES = 33
EXPECTED_TOTAL_SKILL_FILES = 27
EXPECTED_NEGATIVE_CONTROL_COUNT = 26
MAX_SKILL_BODY_BYTES = 18_000
CLEAN_EMPTY_SHA256_12 = "e3b0c44298fc"

NOGIT_EXCLUDED_DIRS: frozenset = frozenset(
    {
        ".git",
        ".hg",
        ".svn",
        "node_modules",
        "dist",
        "build",
        "out",
        "target",
        ".next",
        ".nuxt",
        ".turbo",
        ".cache",
        "__pycache__",
        ".pytest_cache",
        ".mypy_cache",
        ".ruff_cache",
        ".venv",
        "venv",
        "coverage",
    }
)

CLOSED_19_DIR_SPEC_LITERAL = (
    "{.git, .hg, .svn, node_modules, dist, build, out, target, .next, .nuxt, "
    ".turbo, .cache, __pycache__, .pytest_cache, .mypy_cache, .ruff_cache, "
    ".venv, venv, coverage}"
)

VERBATIM_STOP_LINE = (
    "> 以下为研发、运维与跨会话 AI 查阅的技术契约与维护红线；产品阅读可到此结束。"
)

FROZEN_TEMPLATES: Tuple[Tuple[str, str, str, int], ...] = (
    (
        "skills/waa-engineering-evolve/assets/loop-template/模板/经验卡.md",
        "skills/waa-engineering-capture/references/card-format.md",
        "5dfd4bcf9c3a",
        1096,
    ),
    (
        "skills/waa-engineering-evolve/assets/loop-template/模板/演进记录.md",
        "skills/waa-engineering-evolve/references/vault-archiving.md",
        "5afcba5a9146",
        1293,
    ),
)

THIRD_PARTY_SKILL_MANAGERS: Tuple[str, ...] = (
    "openskills",
    "skillsmp",
    "skillhub",
    "clawhub",
    "smithery",
    "npx skills",
    "cc-switch",
)

STANDALONE_CCS_RE = re.compile(r"(?<![A-Za-z0-9_-])ccs(?![A-Za-z0-9_-])", re.IGNORECASE)

IGNORED_WALK_DIRS: frozenset = frozenset({".git", "__pycache__"})
IGNORED_FILENAMES: frozenset = frozenset({".DS_Store"})


# ---------------------------------------------------------------------------
# Strict stdlib YAML parser fallback + optional PyYAML wrapper
# ---------------------------------------------------------------------------


def _parse_yaml_scalar(raw: str) -> Any:
    val = raw.strip()
    if val == "":
        return ""
    if val == "true":
        return True
    if val == "false":
        return False
    if val == "null" or val == "~":
        return None
    if val == "[]":
        return []
    if val == "{}":
        return {}
    if (val.startswith('"') and val.endswith('"')) or (
        val.startswith("'") and val.endswith("'")
    ):
        if len(val) < 2:
            raise ValueError(f"Unclosed YAML quote: {raw!r}")
        quote = val[0]
        inner = val[1:-1]
        if quote == '"':
            inner = (
                inner.replace('\\"', '"')
                .replace("\\\\", "\\")
                .replace("\\n", "\n")
                .replace("\\t", "\t")
            )
        else:
            inner = inner.replace("''", "'")
        return inner
    if val.startswith('"') or val.startswith("'"):
        raise ValueError(f"Unbalanced YAML quote: {raw!r}")
    if re.fullmatch(r"-?\d+", val):
        return int(val)
    return val


def parse_simple_yaml(text: str) -> Dict[str, Any]:
    """Strict stdlib YAML subset parser supporting mappings, 1-level nested dicts, and >-/|- blocks."""
    lines = text.splitlines()
    result: Dict[str, Any] = {}
    i = 0
    n = len(lines)

    while i < n:
        line = lines[i]
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            i += 1
            continue
        if line.startswith("\t"):
            raise ValueError(f"Tab indentation not allowed in YAML: {line!r}")
        indent = len(line) - len(line.lstrip(" "))
        if indent != 0:
            raise ValueError(f"Unexpected top-level indentation at line {i + 1}: {line!r}")
        if ":" not in line:
            raise ValueError(f"Missing ':' in YAML line {i + 1}: {line!r}")
        key, rest = line.split(":", 1)
        key = key.strip()
        if not key:
            raise ValueError(f"Empty YAML key at line {i + 1}")
        rest_stripped = rest.strip()

        if rest_stripped in (">-", ">", "|-", "|"):
            block_style = rest_stripped
            i += 1
            block_lines: List[str] = []
            block_indent: Optional[int] = None
            while i < n:
                bline = lines[i]
                if not bline.strip():
                    block_lines.append("")
                    i += 1
                    continue
                bindent = len(bline) - len(bline.lstrip(" "))
                if bindent == 0:
                    break
                if block_indent is None:
                    block_indent = bindent
                block_lines.append(bline[min(bindent, block_indent) :])
                i += 1
            while block_lines and block_lines[-1] == "":
                block_lines.pop()
            if block_style.startswith(">"):
                joined = " ".join(part.strip() for part in block_lines if part.strip())
            else:
                joined = "\n".join(block_lines)
            if not block_style.endswith("-"):
                joined += "\n"
            result[key] = joined
            continue

        if rest_stripped == "":
            i += 1
            nested: Dict[str, Any] = {}
            child_indent: Optional[int] = None
            while i < n:
                cline = lines[i]
                cstripped = cline.strip()
                if not cstripped or cstripped.startswith("#"):
                    i += 1
                    continue
                if cline.startswith("\t"):
                    raise ValueError(f"Tab indentation not allowed in YAML: {cline!r}")
                cindent = len(cline) - len(cline.lstrip(" "))
                if cindent == 0:
                    break
                if child_indent is None:
                    child_indent = cindent
                elif cindent != child_indent:
                    raise ValueError(
                        f"Inconsistent nested YAML indent at line {i + 1}: {cline!r}"
                    )
                if ":" not in cstripped:
                    raise ValueError(f"Missing ':' in nested YAML line {i + 1}: {cline!r}")
                ckey, crest = cstripped.split(":", 1)
                ckey = ckey.strip()
                nested[ckey] = _parse_yaml_scalar(crest)
                i += 1
            result[key] = nested
            continue

        result[key] = _parse_yaml_scalar(rest_stripped)
        i += 1

    return result


def load_yaml(text: str) -> Dict[str, Any]:
    if _pyyaml is not None:
        loaded = _pyyaml.safe_load(text)
        if not isinstance(loaded, dict):
            raise ValueError("Expected top-level YAML mapping")
        return loaded
    return parse_simple_yaml(text)


def split_frontmatter(text: str) -> Tuple[Dict[str, Any], str]:
    match = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n?(.*)$", text, re.DOTALL)
    if not match:
        raise ValueError("Missing or malformed leading YAML frontmatter")
    return load_yaml(match.group(1)), match.group(2)


# ---------------------------------------------------------------------------
# Frozen Canonical Content Version Fingerprint (Git & Non-Git wire spec)
# ---------------------------------------------------------------------------


def normalize_md_rel(md_rel: Optional[str]) -> Optional[str]:
    """Normalize a repo/workspace-relative POSIX path via posixpath.normpath.

    Returns None for empty, root ('.'), absolute, or parent-escaping ('..') paths.
    """
    if not md_rel:
        return None
    raw = md_rel.replace("\\", "/")
    if raw.startswith("/"):
        return None
    norm = posixpath.normpath(raw)
    if norm in ("", ".", "..") or norm.startswith("../"):
        return None
    return norm


def resolve_exclude_md_rel(
    base_dir: Path, root_dir: Path, exclude_md: Optional[str]
) -> Optional[str]:
    """Resolve --exclude-md relative to base_dir against root_dir (returning None if outside root)."""
    if not exclude_md:
        return None
    root_res = root_dir.resolve()
    if Path(exclude_md).is_absolute():
        try:
            rel = Path(exclude_md).resolve().relative_to(root_res).as_posix()
        except ValueError:
            return None
        return normalize_md_rel(rel)
    base_res = base_dir.resolve()
    try:
        prefix = base_res.relative_to(root_res).as_posix()
    except ValueError:
        return None
    raw = exclude_md.replace("\\", "/")
    joined = raw if prefix in ("", ".") else posixpath.join(prefix, raw)
    return normalize_md_rel(joined)


def format_s3_record(
    rel_b: bytes,
    is_symlink: bool,
    is_file: bool,
    readlink_fn: Callable[[], str],
    read_bytes_fn: Callable[[], bytes],
) -> Optional[bytes]:
    """Format one S3 untracked record; handles symlinks first and skips non-files (e.g. nested repos)."""
    if is_symlink:
        digest = "l:" + hashlib.sha256(readlink_fn().encode("utf-8")).hexdigest()
        return rel_b + b":" + digest.encode("ascii") + b"\0"
    if is_file:
        digest = hashlib.sha256(read_bytes_fn()).hexdigest()
        return rel_b + b":" + digest.encode("ascii") + b"\0"
    return None


def is_excluded_git_path(path_bytes: bytes, md_rel_bytes: Optional[bytes]) -> bool:
    if path_bytes == b".DS_Store" or path_bytes.endswith(b"/.DS_Store"):
        return True
    if md_rel_bytes is not None and path_bytes == md_rel_bytes:
        return True
    return False


def parse_porcelain_z(
    raw_bytes: bytes, md_rel: Optional[str] = None
) -> Tuple[bytes, Set[str]]:
    """Parse `git status --porcelain=v1 -z -uall` keeping R/C 2-NUL pairs atomic."""
    if not raw_bytes:
        return b"", set()

    md_rel_norm = normalize_md_rel(md_rel)
    md_rel_bytes = md_rel_norm.encode("utf-8") if md_rel_norm else None

    tokens = raw_bytes.split(b"\0")
    if tokens and tokens[-1] == b"":
        tokens.pop()

    records: List[bytes] = []
    dirty_flags: Set[str] = set()
    i = 0
    n = len(tokens)

    while i < n:
        tok = tokens[i]
        if len(tok) < 4 or tok[2:3] != b" ":
            raise ValueError(f"Malformed porcelain -z token at index {i}: {tok!r}")
        xy = tok[:2]
        path1 = tok[3:]
        is_rename_or_copy = xy[0:1] in (b"R", b"C") or xy[1:2] in (b"R", b"C")
        if is_rename_or_copy:
            if i + 1 >= n:
                raise ValueError(f"Missing rename/copy source token after {tok!r}")
            old_path = tokens[i + 1]
            record = tok + b"\0" + old_path + b"\0"
            i += 2
        else:
            record = tok + b"\0"
            i += 1

        if is_excluded_git_path(path1, md_rel_bytes):
            continue

        records.append(record)
        x = chr(xy[0])
        y = chr(xy[1])
        if x == "?" and y == "?":
            dirty_flags.add("untracked")
        else:
            if x not in (" ", "?"):
                dirty_flags.add("staged")
            if y not in (" ", "?"):
                dirty_flags.add("unstaged")
            if x == "D" or y == "D":
                dirty_flags.add("deleted")

    records.sort()
    return b"".join(records), dirty_flags


def frame_git_hash(
    s1: bytes, s2c: bytes, s2u: bytes, s3: bytes
) -> Tuple[str, bool]:
    """Compute frozen 12-hex SHA-256 over clean empty or length-framed 4 streams."""
    if s1 == b"" and s2c == b"" and s2u == b"" and s3 == b"":
        return CLEAN_EMPTY_SHA256_12, True
    framed = b"".join(f"{len(stream)}:".encode("ascii") + stream for stream in (s1, s2c, s2u, s3))
    return hashlib.sha256(framed).hexdigest()[:12], False


def format_dirty_state(
    dirty_flags: Set[str],
    s2c: bytes = b"",
    s2u: bytes = b"",
    s3: bytes = b"",
) -> str:
    flags = set(dirty_flags)
    if s2c:
        flags.add("staged")
    if s2u:
        flags.add("unstaged")
    if s3:
        flags.add("untracked")
    ordered = [k for k in ("staged", "unstaged", "untracked", "deleted") if k in flags]
    return ",".join(ordered) if ordered else "unstaged"


def hash_nogit_entries(
    entries: Sequence[Tuple[str, str, Any]],
    md_rel: Optional[str] = None,
) -> str:
    """Compute frozen `nogit+<sha256[:12]>` purely in memory from (relpath, kind, payload) tuples."""
    md_rel_norm = normalize_md_rel(md_rel)
    records: List[Tuple[bytes, bytes]] = []

    for relpath, kind, payload in entries:
        posix_rel = normalize_md_rel(relpath)
        if posix_rel is None:
            continue
        parts = posix_rel.split("/")
        if not parts or parts[-1] == ".DS_Store":
            continue
        if any(seg in NOGIT_EXCLUDED_DIRS for seg in parts[:-1]):
            continue
        if parts[-1] in NOGIT_EXCLUDED_DIRS and kind == "dir":
            continue
        if md_rel_norm is not None and posix_rel == md_rel_norm:
            continue

        if kind == "symlink":
            if not isinstance(payload, str):
                raise TypeError("Symlink payload must be readlink target str")
            digest = "l:" + hashlib.sha256(payload.encode("utf-8")).hexdigest()
        elif kind == "file":
            if not isinstance(payload, (bytes, bytearray)):
                raise TypeError("File payload must be bytes")
            digest = hashlib.sha256(payload).hexdigest()
        else:
            continue

        rel_bytes = posix_rel.encode("utf-8")
        record = rel_bytes + b":" + digest.encode("ascii") + b"\0"
        records.append((rel_bytes, record))

    records.sort(key=lambda item: item[0])
    blob = b"".join(rec for _, rec in records)
    return f"nogit+{hashlib.sha256(blob).hexdigest()[:12]}"


def collect_nogit_entries(root: Path) -> List[Tuple[str, str, Any]]:
    entries: List[Tuple[str, str, Any]] = []
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        rel_dir = Path(dirpath).relative_to(root)
        kept_dirs: List[str] = []
        for dname in dirnames:
            full_d = Path(dirpath) / dname
            if os.path.islink(full_d):
                rel_s = (rel_dir / dname).as_posix() if rel_dir != Path(".") else dname
                entries.append((rel_s, "symlink", os.readlink(full_d)))
            elif dname not in NOGIT_EXCLUDED_DIRS:
                kept_dirs.append(dname)
        dirnames[:] = kept_dirs

        for fname in filenames:
            if fname == ".DS_Store":
                continue
            full_f = Path(dirpath) / fname
            rel_f = (rel_dir / fname).as_posix() if rel_dir != Path(".") else fname
            if os.path.islink(full_f):
                entries.append((rel_f, "symlink", os.readlink(full_f)))
            elif full_f.is_file():
                entries.append((rel_f, "file", full_f.read_bytes()))
    return entries


def _run_git(
    repo_dir: Path, args: Sequence[str], check: bool = True
) -> subprocess.CompletedProcess:
    env = os.environ.copy()
    env["LC_ALL"] = "C"
    cmd = [
        "git",
        "-C",
        str(repo_dir),
        "--no-pager",
        "-c",
        "core.quotepath=false",
        "-c",
        "diff.noprefix=false",
        "-c",
        "diff.mnemonicPrefix=false",
        *args,
    ]
    return subprocess.run(cmd, env=env, capture_output=True, check=check)


def compute_fingerprint(target_dir: Path, exclude_md: Optional[str] = None) -> str:
    """Compute Frozen Canonical Content Version Fingerprint for a Git or Non-Git directory."""
    resolved_dir = target_dir.resolve()
    probe = _run_git(resolved_dir, ["rev-parse", "--is-inside-work-tree"], check=False)
    is_git = probe.returncode == 0 and probe.stdout.strip() == b"true"

    if not is_git:
        md_rel_norm = resolve_exclude_md_rel(resolved_dir, resolved_dir, exclude_md)
        entries = collect_nogit_entries(resolved_dir)
        return hash_nogit_entries(entries, md_rel=md_rel_norm)

    top_proc = _run_git(resolved_dir, ["rev-parse", "--show-toplevel"], check=True)
    toplevel = Path(top_proc.stdout.decode("utf-8").strip())
    md_rel_norm = resolve_exclude_md_rel(resolved_dir, toplevel, exclude_md)

    head_proc = _run_git(toplevel, ["rev-parse", "--short=7", "HEAD"], check=False)
    head7 = (
        head_proc.stdout.decode("ascii").strip()
        if head_proc.returncode == 0 and head_proc.stdout.strip()
        else "unborn"
    )

    excl_pathspecs = [":(exclude).DS_Store", ":(exclude)**/.DS_Store"]
    if md_rel_norm:
        excl_pathspecs.append(f":(literal,exclude){md_rel_norm}")

    status_proc = _run_git(toplevel, ["status", "--porcelain=v1", "-z", "-uall"], check=True)
    s1, dirty_flags = parse_porcelain_z(status_proc.stdout, md_rel=md_rel_norm)

    s2c = _run_git(
        toplevel,
        ["diff", "--cached", "--no-ext-diff", "--no-color", "--", ".", *excl_pathspecs],
        check=True,
    ).stdout
    s2u = _run_git(
        toplevel,
        ["diff", "--no-ext-diff", "--no-color", "--", ".", *excl_pathspecs],
        check=True,
    ).stdout

    untracked_proc = _run_git(
        toplevel, ["ls-files", "--others", "--exclude-standard", "-z"], check=True
    )
    md_rel_bytes = md_rel_norm.encode("utf-8") if md_rel_norm else None
    untracked_paths = [
        p
        for p in untracked_proc.stdout.split(b"\0")
        if p and not is_excluded_git_path(p, md_rel_bytes)
    ]
    untracked_paths.sort()
    s3_parts: List[bytes] = []
    for rel_b in untracked_paths:
        rel_str = rel_b.decode("utf-8")
        full_p = toplevel / rel_str
        is_link = os.path.islink(full_p)
        rec = format_s3_record(
            rel_b,
            is_symlink=is_link,
            is_file=(not is_link) and full_p.is_file(),
            readlink_fn=lambda p=full_p: os.readlink(p),
            read_bytes_fn=lambda p=full_p: p.read_bytes(),
        )
        if rec is not None:
            s3_parts.append(rec)
    s3 = b"".join(s3_parts)

    digest12, is_clean = frame_git_hash(s1, s2c, s2u, s3)
    if is_clean:
        return f"{head7}+{digest12} (clean)"
    dirty_label = format_dirty_state(dirty_flags, s2c=s2c, s2u=s2u, s3=s3)
    return f"{head7}+{digest12} (dirty: {dirty_label})"


# ---------------------------------------------------------------------------
# Repository Loader (Read-Only) & Pure Helpers
# ---------------------------------------------------------------------------


def collect_repo_files(repo_root: Path) -> Dict[str, bytes]:
    """Read all non-ignored repo files into an in-memory POSIX-keyed byte map."""
    file_map: Dict[str, bytes] = {}
    for dirpath, dirnames, filenames in os.walk(repo_root, followlinks=False):
        dirnames[:] = sorted(d for d in dirnames if d not in IGNORED_WALK_DIRS)
        rel_dir = Path(dirpath).relative_to(repo_root)
        for fname in sorted(filenames):
            if fname in IGNORED_FILENAMES or fname.endswith((".pyc", ".pyo", ".pyd")):
                continue
            full_p = Path(dirpath) / fname
            rel_p = (rel_dir / fname).as_posix() if rel_dir != Path(".") else fname
            file_map[rel_p] = full_p.read_bytes()
    return file_map


def decode_text_map(raw_map: Dict[str, bytes]) -> Dict[str, str]:
    return {k: v.decode("utf-8") for k, v in raw_map.items()}


def strip_fenced_blocks(text: str) -> str:
    """Replace lines inside fenced code blocks (``` or ~~~) with blank lines to preserve line count."""
    out: List[str] = []
    fence_char: Optional[str] = None
    fence_len = 0
    for line in text.splitlines():
        stripped = line.lstrip()
        if fence_char is None:
            m = re.match(r"^(`{3,}|~{3,})", stripped)
            if m:
                fence_char = m.group(1)[0]
                fence_len = len(m.group(1))
                out.append("")
                continue
            out.append(line)
        else:
            if re.match(rf"^{re.escape(fence_char)}{{{fence_len},}}\s*$", stripped):
                fence_char = None
                fence_len = 0
            out.append("")
    return "\n".join(out)


def github_heading_slug(heading: str) -> str:
    """Generate GitHub-compatible Markdown heading slug preserving Unicode/CJK letters."""
    text = heading.strip()
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = text.replace("`", "").replace("**", "").replace("__", "").replace("*", "")
    text = text.lower()
    chars: List[str] = []
    for ch in text:
        if ch.isalnum() or ch in ("-", "_", " "):
            chars.append(ch)
    return "".join(chars).replace(" ", "-")


def collect_markdown_anchors(text: str) -> Set[str]:
    anchors: Set[str] = set()
    clean = strip_fenced_blocks(text)
    for m in re.finditer(r'<a\s+id="([^"]+)"\s*>\s*</a>', clean):
        anchors.add(m.group(1))
    seen_counts: Dict[str, int] = {}
    for line in clean.splitlines():
        m = re.match(r"^#{1,6}\s+(.+?)\s*$", line)
        if not m:
            continue
        base = github_heading_slug(m.group(1))
        if not base:
            continue
        count = seen_counts.get(base, 0)
        seen_counts[base] = count + 1
        anchors.add(base if count == 0 else f"{base}-{count}")
    return anchors


def extract_markdown_section(text: str, heading_prefix: str) -> str:
    """Return text from matching `## ...` heading until next same-or-higher heading."""
    lines = text.splitlines()
    start_idx: Optional[int] = None
    start_level = 0
    for idx, line in enumerate(lines):
        m = re.match(r"^(#{1,6})\s+(.+)$", line)
        if m:
            level = len(m.group(1))
            if start_idx is None:
                if line.startswith(heading_prefix):
                    start_idx = idx
                    start_level = level
            elif level <= start_level:
                return "\n".join(lines[start_idx:idx])
    if start_idx is None:
        return ""
    return "\n".join(lines[start_idx:])


def parse_readme_tree_files(readme_text: str) -> Set[str]:
    """Parse ASCII tree under `waa-engineering/` in README.md into POSIX relative file paths."""
    m = re.search(r"```text\r?\nwaa-engineering/\r?\n(.*?)\r?\n```", readme_text, re.DOTALL)
    if not m:
        raise ValueError("Missing `waa-engineering/` ASCII tree block in README.md")
    files: Set[str] = set()
    dir_stack: List[str] = []
    for line in m.group(1).splitlines():
        if not line.strip():
            continue
        branch_m = re.match(r"^([│ ]*)(├── |└── )(.+)$", line)
        if not branch_m:
            raise ValueError(f"Unrecognized ASCII tree line: {line!r}")
        prefix = branch_m.group(1)
        if len(prefix) % 4 != 0:
            raise ValueError(f"Unexpected tree indent width ({len(prefix)}): {line!r}")
        depth = len(prefix) // 4
        name = branch_m.group(3).strip()
        if name.endswith("/"):
            dir_stack = dir_stack[:depth] + [name[:-1]]
        else:
            rel = "/".join(dir_stack[:depth] + [name])
            files.add(rel)
    return files


def measure_skill_metrics(raw_map: Dict[str, bytes]) -> Dict[str, Dict[str, Any]]:
    metrics: Dict[str, Dict[str, Any]] = {}
    for skill in SKILLS_ORDER:
        skill_path = f"skills/{skill}/SKILL.md"
        raw = raw_map[skill_path]
        text = raw.decode("utf-8")
        fm, body = split_frontmatter(text)
        name = str(fm.get("name", "")).strip()
        desc = str(fm.get("description", "")).strip()
        meta_str = f"{name} {desc}"
        yaml_path = f"skills/{skill}/agents/openai.yaml"
        oy = load_yaml(raw_map[yaml_path].decode("utf-8"))
        sd = str(oy.get("interface", {}).get("short_description", ""))
        skill_files = [p for p in raw_map if p.startswith(f"skills/{skill}/")]
        metrics[skill] = {
            "lines": len(text.splitlines()),
            "full_bytes": len(raw),
            "trimmed_body_bytes": len(body.strip().encode("utf-8")),
            "meta_words": len(meta_str.split()),
            "meta_chars": len(meta_str),
            "short_desc_len": len(sd),
            "file_count": len(skill_files),
            "frontmatter": fm,
            "openai_yaml": oy,
        }
    return metrics


def audit_waa_guard_ast(guard_source: str, label: str = "scripts/waa_guard.py") -> List[str]:
    """AST-audit waa_guard.py: enforce sys.dont_write_bytecode = True and 100% stdlib imports."""
    errors: List[str] = []
    try:
        tree = ast.parse(guard_source, filename=label)
    except SyntaxError as exc:
        return [f"{label}: syntax error: {exc}"]

    has_dont_write_bytecode = False
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if (
                    isinstance(target, ast.Attribute)
                    and isinstance(target.value, ast.Name)
                    and target.value.id == "sys"
                    and target.attr == "dont_write_bytecode"
                    and isinstance(node.value, ast.Constant)
                    and node.value.value is True
                ):
                    has_dont_write_bytecode = True

    if not has_dont_write_bytecode:
        errors.append(f"{label}: missing top-level `sys.dont_write_bytecode = True`")

    stdlib_names = set(sys.stdlib_module_names)
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                top = alias.name.split(".", 1)[0]
                if top not in stdlib_names:
                    errors.append(f"{label}: non-stdlib import {alias.name!r} forbidden")
        elif isinstance(node, ast.ImportFrom):
            if node.level > 0:
                errors.append(f"{label}: relative import level={node.level} forbidden")
                continue
            if node.module:
                top = node.module.split(".", 1)[0]
                if top not in stdlib_names:
                    errors.append(f"{label}: non-stdlib from-import {node.module!r} forbidden")

    return errors


def count_guard_subcommands_ast(guard_source: str) -> int:
    """Count CLI subcommands registered via `*.add_parser(...)` inside `build_parser()`."""
    tree = ast.parse(guard_source, filename="scripts/waa_guard.py")
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name == "build_parser":
            return sum(
                1
                for sub in ast.walk(node)
                if isinstance(sub, ast.Call)
                and isinstance(sub.func, ast.Attribute)
                and sub.func.attr == "add_parser"
            )
    return 0


# ---------------------------------------------------------------------------
# Suites 1–9: Pure In-Memory Contract Suites (accepting raw_map for negative controls)
# ---------------------------------------------------------------------------


def suite_1_repo_inventory(raw_map: Dict[str, bytes]) -> List[str]:
    errors: List[str] = []
    all_files = set(raw_map.keys())
    skill_files = sorted(p for p in all_files if p.startswith("skills/"))
    skill_mds = sorted(p for p in skill_files if p.endswith("/SKILL.md"))
    expected_skill_mds = sorted(f"skills/{s}/SKILL.md" for s in SKILLS_ORDER)

    if skill_mds != expected_skill_mds:
        errors.append(f"Expected exact 4 SKILL.md {expected_skill_mds}, found {skill_mds}")

    template_skill_mds = [
        p
        for p in skill_files
        if p.startswith("skills/waa-engineering-evolve/assets/loop-template/")
        and Path(p).name == "SKILL.md"
    ]
    if template_skill_mds:
        errors.append(f"assets/loop-template/ must have 0 SKILL.md, found {template_skill_mds}")

    if len(skill_files) != EXPECTED_TOTAL_SKILL_FILES:
        errors.append(
            f"Expected {EXPECTED_TOTAL_SKILL_FILES} files under skills/, found {len(skill_files)}"
        )

    # Permit ONLY .md, .yaml, and the exact 4 skills/<skill>/scripts/waa_guard.py paths.
    disallowed = [
        p
        for p in skill_files
        if Path(p).suffix not in {".md", ".yaml"} and p not in ALLOWED_SKILL_SCRIPTS
    ]
    if disallowed:
        errors.append(f"Unauthorized non-instruction/script files found under skills/: {disallowed}")

    # Assert all 4 waa_guard.py copies exist, are 100% byte-identical, and pass AST stdlib/bytecode audit.
    missing_guards = sorted(p for p in ALLOWED_SKILL_SCRIPTS if p not in raw_map)
    subcmd_count = 0
    if missing_guards:
        errors.append(f"Missing required waa_guard.py copies: {missing_guards}")
    else:
        canonical_path = f"skills/{SKILLS_ORDER[0]}/scripts/waa_guard.py"
        canonical_bytes = raw_map[canonical_path]
        canonical_sha = hashlib.sha256(canonical_bytes).hexdigest()[:12]
        for gp in sorted(ALLOWED_SKILL_SCRIPTS):
            if raw_map[gp] != canonical_bytes:
                other_sha = hashlib.sha256(raw_map[gp]).hexdigest()[:12]
                errors.append(
                    f"Byte drift across waa_guard.py copies: {gp} ({other_sha}) != {canonical_path} ({canonical_sha})"
                )
        errors.extend(audit_waa_guard_ast(canonical_bytes.decode("utf-8"), label=canonical_path))
        subcmd_count = count_guard_subcommands_ast(canonical_bytes.decode("utf-8"))
        if subcmd_count <= 0:
            errors.append("Failed to detect CLI subcommands in waa_guard.py build_parser()")

    if len(all_files) != EXPECTED_TOTAL_REPO_FILES:
        errors.append(
            f"Expected {EXPECTED_TOTAL_REPO_FILES} total repo files, found {len(all_files)}: {sorted(all_files)}"
        )

    readme_text = raw_map.get("README.md", b"").decode("utf-8")
    tutorial_text = raw_map.get("docs/使用教程.md", b"").decode("utf-8")
    try:
        tree_files = parse_readme_tree_files(readme_text)
        missing_from_tree = sorted(all_files - tree_files)
        extra_in_tree = sorted(tree_files - all_files)
        if missing_from_tree:
            errors.append(f"Files on disk missing from README.md tree: {missing_from_tree}")
        if extra_in_tree:
            errors.append(f"Files in README.md tree missing on disk: {extra_in_tree}")
    except ValueError as exc:
        errors.append(str(exc))

    if f"{EXPECTED_TOTAL_REPO_FILES} 个公开文件" not in readme_text:
        errors.append(f"README.md missing '{EXPECTED_TOTAL_REPO_FILES} 个公开文件'")
    if f"**{EXPECTED_TOTAL_SKILL_FILES} 份**" not in readme_text:
        errors.append(f"README.md missing '**{EXPECTED_TOTAL_SKILL_FILES} 份**' skills count")
    if subcmd_count > 0:
        if f"{subcmd_count} 项子命令" not in readme_text:
            errors.append(f"README.md missing live guard subcommand count '{subcmd_count} 项子命令'")
        for stale_tok in ("12 项子命令", "12 项确定性", "12 子命令", "⑩–⑫"):
            if stale_tok in readme_text:
                errors.append(f"README.md contains stale subcommand count/numbering token {stale_tok!r}")
            if stale_tok in tutorial_text:
                errors.append(f"docs/使用教程.md contains stale subcommand count/numbering token {stale_tok!r}")
    if f"含 {EXPECTED_NEGATIVE_CONTROL_COUNT} 项负对照" not in readme_text:
        errors.append(
            f"README.md missing live negative-control count '含 {EXPECTED_NEGATIVE_CONTROL_COUNT} 项负对照'"
        )

    for skill, expected_cnt in EXPECTED_SKILL_FILE_COUNTS.items():
        actual_cnt = sum(1 for p in skill_files if p.startswith(f"skills/{skill}/"))
        if actual_cnt != expected_cnt:
            errors.append(f"{skill}: expected {expected_cnt} files, found {actual_cnt}")

    return errors


def suite_2_entry_budgets_and_readme_parity(raw_map: Dict[str, bytes]) -> List[str]:
    errors: List[str] = []
    readme_text = raw_map["README.md"].decode("utf-8")
    metrics = measure_skill_metrics(raw_map)

    total_words = sum(m["meta_words"] for m in metrics.values())
    total_chars = sum(m["meta_chars"] for m in metrics.values())

    for skill in SKILLS_ORDER:
        m = metrics[skill]
        if m["trimmed_body_bytes"] >= MAX_SKILL_BODY_BYTES:
            errors.append(
                f"{skill}: trimmed_body_bytes {m['trimmed_body_bytes']} >= {MAX_SKILL_BODY_BYTES}"
            )
        if m["full_bytes"] >= MAX_SKILL_BODY_BYTES:
            errors.append(
                f"{skill}: full_bytes {m['full_bytes']} >= {MAX_SKILL_BODY_BYTES}"
            )

        baseline_token = (
            f"`{skill}` `{m['lines']} 行 / {m['full_bytes']:,} B`"
            f"（裁剪正文 `{m['trimmed_body_bytes']:,} B`）"
        )
        if baseline_token not in readme_text:
            errors.append(f"README.md #baseline missing exact metric token: {baseline_token}")

        table_prefix = f"| `{skill}`（{m['file_count']}） |"
        table_metric = (
            f"`{m['lines']} 行 / {m['full_bytes']:,} B`（裁剪正文 `{m['trimmed_body_bytes']:,} B`）；"
            f"`{m['meta_words']} 词 / {m['meta_chars']:,} 字符`"
        )
        row_matches = [line for line in readme_text.splitlines() if line.startswith(table_prefix)]
        if len(row_matches) != 1:
            errors.append(f"README.md 4-skill table missing unique row for {table_prefix}")
        elif table_metric not in row_matches[0]:
            errors.append(
                f"README.md 4-skill table mismatch for {skill}: expected {table_metric} in {row_matches[0]}"
            )

        sd_token = f"{m['short_desc_len']} 字符"
        if sd_token not in readme_text:
            errors.append(f"README.md missing openai.yaml short_description length '{sd_token}' for {skill}")

    total_meta_token = f"**`{total_words} 词 / {total_chars:,} 字符`**"
    if total_meta_token not in readme_text:
        errors.append(f"README.md #baseline missing exact total metadata token: {total_meta_token}")

    return errors


def suite_3_frontmatter_and_codex_locks(raw_map: Dict[str, bytes]) -> List[str]:
    errors: List[str] = []
    for skill in SKILLS_ORDER:
        skill_text = raw_map[f"skills/{skill}/SKILL.md"].decode("utf-8")
        yaml_text = raw_map[f"skills/{skill}/agents/openai.yaml"].decode("utf-8")
        try:
            fm, _ = split_frontmatter(skill_text)
        except ValueError as exc:
            errors.append(f"{skill} frontmatter error: {exc}")
            continue
        try:
            oy = load_yaml(yaml_text)
        except ValueError as exc:
            errors.append(f"{skill} openai.yaml error: {exc}")
            continue

        if fm.get("name") != skill:
            errors.append(f"{skill}: frontmatter name={fm.get('name')!r} != {skill!r}")

        desc = str(fm.get("description", ""))
        if not desc:
            errors.append(f"{skill}: empty frontmatter description")
        if "<" in desc or ">" in desc:
            errors.append(f"{skill}: XML angle brackets '<'/'>' forbidden in frontmatter description")

        iface = oy.get("interface")
        if not isinstance(iface, dict):
            errors.append(f"{skill}: openai.yaml missing interface mapping")
            continue
        sd = str(iface.get("short_description", ""))
        dp = str(iface.get("default_prompt", ""))
        if not (25 <= len(sd) <= 64):
            errors.append(f"{skill}: short_description len {len(sd)} outside 25..64 ({sd!r})")
        if f"${skill}" not in dp:
            errors.append(f"{skill}: default_prompt missing '${skill}'")

        policy = oy.get("policy")
        if skill == "waa-engineering":
            if "disable-model-invocation" in fm:
                errors.append("waa-engineering must NOT set disable-model-invocation")
            if policy is not None:
                errors.append(
                    f"waa-engineering/agents/openai.yaml must be interface-only (no policy): {policy!r}"
                )
        else:
            if fm.get("disable-model-invocation") is not True:
                errors.append(f"{skill}: missing disable-model-invocation: true")
            if not desc.startswith("MANUAL-ONLY."):
                errors.append(f"{skill}: description must start with 'MANUAL-ONLY.'")
            if not isinstance(policy, dict) or policy.get("allow_implicit_invocation") is not False:
                errors.append(f"{skill}: openai.yaml must set policy.allow_implicit_invocation: false")

        if skill == "waa-engineering-capture":
            dp_lower = dp.lower()
            if "draft" not in dp_lower or "only when explicitly requested" not in dp_lower:
                errors.append(
                    f"waa-engineering-capture openai.yaml default_prompt must be draft-first: {dp!r}"
                )
            if re.search(r"\bto\s+capture\b.*01-待复盘/", dp_lower):
                errors.append(
                    f"waa-engineering-capture openai.yaml must not blindly trigger persist into 01-待复盘/: {dp!r}"
                )

    return errors


def suite_4_links_anchors_and_index(raw_map: Dict[str, bytes]) -> List[str]:
    errors: List[str] = []
    text_map = decode_text_map(raw_map)
    md_files = sorted(p for p in text_map if p.endswith(".md"))
    anchor_cache = {p: collect_markdown_anchors(text_map[p]) for p in md_files}

    inline_link_re = re.compile(r"(?<!!)\[[^\]]+\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
    ref_def_re = re.compile(r"^\[([^\]]+)\]:\s*(\S+)", re.MULTILINE)

    for rel_path in md_files:
        content = text_map[rel_path]
        if "§2.6" in content:
            errors.append(f"Stale '§2.6' reference found in {rel_path}")

        clean = strip_fenced_blocks(content)
        clean_no_code = re.sub(r"``[^`\n]+``|`[^`\n]+`", "CODE", clean)

        targets: List[str] = [m.group(1) for m in inline_link_re.finditer(clean_no_code)]
        targets.extend(m.group(2) for m in ref_def_re.finditer(clean_no_code))

        cur_dir = Path(rel_path).parent
        for raw_target in targets:
            if raw_target.startswith(("http://", "https://", "mailto:")):
                continue
            path_part, _, anchor_part = raw_target.partition("#")
            if path_part:
                resolved = Path(os.path.normpath((cur_dir / path_part).as_posix())).as_posix()
                if resolved not in raw_map:
                    errors.append(
                        f"Broken relative link in {rel_path}: {raw_target!r} -> {resolved!r}"
                    )
                    continue
            else:
                resolved = rel_path

            if anchor_part:
                decoded_anchor = urllib.parse.unquote(anchor_part)
                if resolved not in anchor_cache:
                    errors.append(
                        f"Anchor link to non-Markdown target in {rel_path}: {raw_target!r}"
                    )
                elif decoded_anchor not in anchor_cache[resolved]:
                    errors.append(
                        f"Broken anchor in {rel_path}: {raw_target!r} (target {resolved}, "
                        f"anchor {decoded_anchor!r} not in {sorted(anchor_cache[resolved])})"
                    )

    us_path = "skills/waa-engineering-evolve/references/upstream-sync.md"
    us_text = text_map.get(us_path, "")
    sec_21a = extract_markdown_section(us_text, "### 2.1a Component impact index")
    if not sec_21a:
        errors.append(f"Missing '### 2.1a Component impact index' in {us_path}")
        return errors

    table_rows = [
        line
        for line in sec_21a.splitlines()
        if line.startswith("|") and not line.startswith("|---") and not line.startswith("| Upstream component")
    ]
    if len(table_rows) < 10:
        errors.append(f"§2.1a expected >= 10 component rows, found {len(table_rows)}")

    review_checklist_rows = 0
    path_token_re = re.compile(r"`([^`]+\.md)`")
    for row in table_rows:
        cells = [c.strip() for c in row.strip().strip("|").split("|")]
        if len(cells) < 4:
            errors.append(f"Malformed §2.1a table row: {row}")
            continue
        local_cell = cells[2]
        if "waa-engineering/references/review-checklist.md" in local_cell:
            review_checklist_rows += 1
        for tok in path_token_re.findall(local_cell):
            resolved_skill_path = (
                "skills/waa-engineering/SKILL.md" if tok == "SKILL.md" else f"skills/{tok}"
            )
            if resolved_skill_path not in raw_map:
                errors.append(
                    f"§2.1a path does not exist on disk: {tok!r} -> {resolved_skill_path!r}"
                )

    if review_checklist_rows != 6:
        errors.append(
            f"§2.1a expected review-checklist.md across 6 consumer rows, found {review_checklist_rows}"
        )

    return errors


def suite_5_frozen_template_parity(raw_map: Dict[str, bytes]) -> List[str]:
    errors: List[str] = []
    for tpl_path, ref_path, expected_sha12, expected_size in FROZEN_TEMPLATES:
        if tpl_path not in raw_map:
            errors.append(f"Missing frozen template: {tpl_path}")
            continue
        tpl_bytes = raw_map[tpl_path]
        actual_sha12 = hashlib.sha256(tpl_bytes).hexdigest()[:12]
        if len(tpl_bytes) != expected_size:
            errors.append(
                f"{tpl_path}: size {len(tpl_bytes)} B != expected {expected_size} B"
            )
        if actual_sha12 != expected_sha12:
            errors.append(
                f"{tpl_path}: sha256[:12] {actual_sha12} != expected {expected_sha12}"
            )

        ref_text = raw_map.get(ref_path, b"").decode("utf-8")
        m = re.search(r"```markdown\r?\n(.*?)\r?\n```", ref_text, re.DOTALL)
        if not m:
            errors.append(f"{ref_path}: missing ```markdown template fenced block")
            continue
        embedded_bytes = (m.group(1) + "\n").encode("utf-8")
        if embedded_bytes != tpl_bytes:
            errors.append(
                f"Byte mismatch between {tpl_path} ({len(tpl_bytes)} B, {actual_sha12}) and "
                f"fenced block in {ref_path} ({len(embedded_bytes)} B, "
                f"{hashlib.sha256(embedded_bytes).hexdigest()[:12]})"
            )
    return errors


def _parse_upstream_notices(text: str) -> Dict[str, Dict[str, str]]:
    rows: Dict[str, Dict[str, str]] = {}
    sec = extract_markdown_section(text, "## Upstream Attribution Table")
    for line in sec.splitlines():
        if not line.startswith("|") or line.startswith("|---") or line.startswith("| Project"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 7:
            continue
        repo_url = cells[1].strip("`")
        branch = cells[2].strip("`")
        sha = cells[3].strip("`")
        ts = cells[4].strip("`")
        copyright_str = cells[6].strip("`")
        rows[repo_url] = {
            "branch": branch,
            "sha": sha,
            "timestamp": ts,
            "copyright": copyright_str,
        }
    return rows


def _parse_upstream_sync_21(text: str) -> Dict[str, Dict[str, str]]:
    rows: Dict[str, Dict[str, str]] = {}
    sec = extract_markdown_section(text, "### 2.1 Verified Upstream Baselines")
    for line in sec.splitlines():
        if not line.startswith("|") or line.startswith("|---") or line.startswith("| Upstream Repository"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 6:
            continue
        url_m = re.search(r"`(https://github\.com/[^`]+)`", cells[0])
        if not url_m:
            continue
        repo_url = url_m.group(1)
        branch = cells[1].strip("`")
        sha = cells[2].strip("`")
        ts = cells[3].strip("`")
        cr_m = re.search(r"`(Copyright \(c\) [^`]+)`", cells[4])
        copyright_str = cr_m.group(1) if cr_m else ""
        rows[repo_url] = {
            "branch": branch,
            "sha": sha,
            "timestamp": ts,
            "copyright": copyright_str,
        }
    return rows


def suite_6_third_party_notices_parity(raw_map: Dict[str, bytes]) -> List[str]:
    errors: List[str] = []
    notices_text = raw_map.get("THIRD_PARTY_NOTICES.md", b"").decode("utf-8")
    us_text = raw_map.get(
        "skills/waa-engineering-evolve/references/upstream-sync.md", b""
    ).decode("utf-8")
    license_text = raw_map.get("LICENSE", b"").decode("utf-8")

    n_rows = _parse_upstream_notices(notices_text)
    u_rows = _parse_upstream_sync_21(us_text)

    expected_repos = {
        "https://github.com/unclebob/ub-mode",
        "https://github.com/DietrichGebert/ponytail",
        "https://github.com/mattpocock/skills",
        "https://github.com/cursor/plugins",
    }

    if set(n_rows.keys()) != expected_repos:
        errors.append(f"THIRD_PARTY_NOTICES.md repos {sorted(n_rows)} != {sorted(expected_repos)}")
    if set(u_rows.keys()) != expected_repos:
        errors.append(f"upstream-sync.md §2.1 repos {sorted(u_rows)} != {sorted(expected_repos)}")

    for repo in sorted(expected_repos):
        if repo not in n_rows or repo not in u_rows:
            continue
        nr, ur = n_rows[repo], u_rows[repo]
        for field in ("branch", "sha", "timestamp", "copyright"):
            if nr[field] != ur[field]:
                errors.append(
                    f"Upstream parity mismatch for {repo} {field}: "
                    f"THIRD_PARTY_NOTICES={nr[field]!r} vs upstream-sync={ur[field]!r}"
                )
        if not re.fullmatch(r"[0-9a-f]{40}", nr["sha"]):
            errors.append(f"Invalid 40-char SHA for {repo}: {nr['sha']!r}")
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z", nr["timestamp"]):
            errors.append(f"Invalid UTC timestamp for {repo}: {nr['timestamp']!r}")
        if nr["copyright"] not in notices_text.split("## Verbatim License Texts", 1)[-1]:
            errors.append(f"Missing verbatim MIT license text for {nr['copyright']} in THIRD_PARTY_NOTICES.md")

    if "MIT License" not in license_text or "clearlove7818" not in license_text:
        errors.append("LICENSE missing MIT License / clearlove7818 copyright")

    return errors


def check_doc_vibe_map(path_label: str, text: str, is_trunk: bool) -> List[str]:
    errors: List[str] = []
    lines = text.splitlines()
    if not lines or not lines[0].startswith("# "):
        errors.append(f"{path_label}: line 1 must be a top-level '# ' heading")

    clean_full = strip_fenced_blocks(text)
    h1_lines = [ln for ln in clean_full.splitlines() if re.match(r"^# [^#]", ln)]
    if len(h1_lines) != 1:
        errors.append(f"{path_label}: expected exactly 1 top-level '# ' heading, found {len(h1_lines)}")

    if len(lines) < 2 or not lines[1].startswith("<!-- doc-vibe-map"):
        errors.append(f"{path_label}: line 2 must start '<!-- doc-vibe-map'")

    divider_idx: Optional[int] = None
    for idx, ln in enumerate(lines):
        if ln.strip() == "---":
            divider_idx = idx
            break
    if divider_idx is None:
        errors.append(f"{path_label}: missing standalone '---' dual-zone divider")
        return errors

    if divider_idx + 1 >= len(lines) or lines[divider_idx + 1].strip() != VERBATIM_STOP_LINE:
        actual = lines[divider_idx + 1] if divider_idx + 1 < len(lines) else "<EOF>"
        errors.append(
            f"{path_label}: line after '---' must be verbatim stop-line {VERBATIM_STOP_LINE!r}, got {actual!r}"
        )

    upper_raw = "\n".join(lines[:divider_idx])
    upper_prose = re.sub(r"<!--\s*doc-vibe-map.*?-->", "", upper_raw, count=1, flags=re.DOTALL)

    if "`" in upper_prose:
        errors.append(f"{path_label}: backtick found in upper zone above '---'")
    if re.search(r"\.(?:md|yaml|yml|py|sh|js|ts|json)\b", upper_prose, re.IGNORECASE):
        errors.append(f"{path_label}: file extension found in upper zone above '---'")
    if re.search(r"https?://", upper_prose):
        errors.append(f"{path_label}: URL found in upper zone above '---'")
    if re.search(r"\bv\d+\.\d+", upper_prose):
        errors.append(f"{path_label}: version token (vX.Y) found in upper zone above '---'")
    if re.search(r"@[0-9a-f]{7,}\b|\b(?=[0-9a-f]*\d)[0-9a-f]{7,40}\b", upper_prose):
        errors.append(f"{path_label}: git commit SHA found in upper zone above '---'")
    if re.search(r"(?:^|[\s（「(])[/\$][A-Za-z0-9_.-]+", upper_prose, re.MULTILINE):
        errors.append(f"{path_label}: slash/dollar command or path token found in upper zone above '---'")
    if re.search(r"\[[^\]]+\]\([^)]+\)|\[[^\]]+\]\[[^\]]+\]", upper_prose):
        errors.append(f"{path_label}: Markdown link found in upper zone above '---'")

    body_no_meta = re.sub(r"<!--\s*doc-vibe-map.*?-->", "", clean_full, count=1, flags=re.DOTALL)
    body_no_code = re.sub(r"`[^`\n]+`", "", body_no_meta)
    anchor_tags = re.findall(r"<a\s+id=\"([^\"]+)\"\s*>\s*</a>|<a\s+id=", body_no_code)
    if is_trunk:
        if anchor_tags != ["baseline"]:
            errors.append(
                f"{path_label}: trunk must contain sole <a id=\"baseline\"></a>, found {anchor_tags!r}"
            )
        if "<a id=\"baseline\"></a>" in upper_prose:
            errors.append(f"{path_label}: <a id=\"baseline\"></a> must be below '---'")
    else:
        if anchor_tags:
            errors.append(f"{path_label}: branch doc must contain zero <a id> tags, found {anchor_tags!r}")

    if "/Users/" in text or "C:\\Users\\" in text:
        errors.append(f"{path_label}: private machine path found")
    lower_text = text.lower()
    for mgr in THIRD_PARTY_SKILL_MANAGERS:
        if mgr in lower_text:
            errors.append(f"{path_label}: forbidden third-party skill manager name {mgr!r} found")
    if STANDALONE_CCS_RE.search(text):
        errors.append(f"{path_label}: forbidden standalone 'ccs' skill manager token found")

    return errors


def suite_7_doc_vibe_map_hygiene(raw_map: Dict[str, bytes]) -> List[str]:
    errors: List[str] = []
    text_map = decode_text_map(raw_map)
    errors.extend(check_doc_vibe_map("README.md", text_map["README.md"], is_trunk=True))
    errors.extend(
        check_doc_vibe_map("docs/使用教程.md", text_map["docs/使用教程.md"], is_trunk=False)
    )

    real_private_path_re = re.compile(r"/Users/(?!\.\.\.)[A-Za-z0-9_.-]+")
    for rel_path, content in sorted(text_map.items()):
        if rel_path == "tests/verify_contracts.py" or rel_path in ALLOWED_SKILL_SCRIPTS:
            continue
        if real_private_path_re.search(content):
            errors.append(f"{rel_path}: real private /Users/<name> path leaked")
        lower_c = content.lower()
        for mgr in THIRD_PARTY_SKILL_MANAGERS:
            if mgr in lower_c:
                errors.append(f"{rel_path}: forbidden third-party skill manager name {mgr!r}")
        if rel_path.endswith(".md") and STANDALONE_CCS_RE.search(content):
            errors.append(f"{rel_path}: forbidden standalone 'ccs' skill manager token found")
    return errors


def suite_8_manual_prompt_and_tutorial_safety(raw_map: Dict[str, bytes]) -> List[str]:
    errors: List[str] = []
    text_map = decode_text_map(raw_map)

    forbidden_global = (
        "使用 waa-engineering-capture 保存这条经验。",
        "用 waa-engineering-evolve 在",
        "先放行；/waa-engineering",
    )
    for rel_path, content in sorted(text_map.items()):
        if not rel_path.endswith(".md"):
            continue
        for pat in forbidden_global:
            if pat in content:
                errors.append(f"{rel_path}: forbidden unprefixed/broken prompt pattern {pat!r}")

    tutorial = text_map.get("docs/使用教程.md", "")
    bash_blocks = re.findall(r"```bash\r?\n(.*?)\r?\n```", tutorial, re.DOTALL)
    if not bash_blocks:
        errors.append("docs/使用教程.md: missing ```bash bootstrap snippet")
    for idx, blk in enumerate(bash_blocks, 1):
        if '"<你的经验库目录>"' in blk or '"~/' in blk:
            errors.append(f"docs/使用教程.md bash block #{idx}: unsafe quoted-tilde or placeholder path")
        if re.search(r"\bcp\s+-Rn\b", blk):
            errors.append(f"docs/使用教程.md bash block #{idx}: bare 'cp -Rn' fails non-zero on macOS rerun")
        if re.search(r"\bexit\s+1\b", blk):
            errors.append(f"docs/使用教程.md bash block #{idx}: must not call 'exit 1' in interactive snippet")
        for req in (
            'VAULT_DIR="$HOME/',
            'if [ ! -d "$TPL_DIR" ]; then',
            'VAULT_DIR="$(cd "$VAULT_DIR" && pwd -P)"',
            '[ ! -e "$dst" ] && [ ! -L "$dst" ]',
            "[ ! -e ~/.config/waa-engineering/loop_root ] && [ ! -L ~/.config/waa-engineering/loop_root ]",
        ):
            if req not in blk:
                errors.append(f"docs/使用教程.md bash block #{idx}: missing safe idempotent pattern {req!r}")

    for required_tok in (
        "/waa-engineering 仅你处理，改完做反例自检：<需求>",
        "进阶派工友开工",
        "/waa-engineering-review 验收 <项目绝对路径>",
        "/waa-engineering-capture 保存这条经验。",
        "$waa-engineering-capture 保存这条经验。",
        "<F-编号与结论>",
        "`Claude Code`",
        "`Codex`",
        "`OpenCode`",
        "`Antigravity`",
        "tests/verify_contracts.py",
    ):
        if required_tok not in tutorial:
            errors.append(f"docs/使用教程.md: missing required content {required_tok!r}")

    solo_pos = tutorial.find("/waa-engineering 仅你处理，改完做反例自检：<需求>")
    worker_pos = tutorial.find("进阶派工友开工")
    if solo_pos != -1 and worker_pos != -1 and solo_pos > worker_pos:
        errors.append("docs/使用教程.md: solo default template must appear before worker template")

    return errors


def suite_9_cross_skill_hardened_contracts(raw_map: Dict[str, bytes]) -> List[str]:
    errors: List[str] = []
    text_map = decode_text_map(raw_map)

    eng = text_map["skills/waa-engineering/SKILL.md"]
    handoff = text_map["skills/waa-engineering/references/delivery-handoff.md"]
    sched = text_map["skills/waa-engineering/references/worker-scheduling.md"]
    checklist = text_map["skills/waa-engineering/references/review-checklist.md"]
    rev = text_map["skills/waa-engineering-review/SKILL.md"]
    md_proto = text_map["skills/waa-engineering-review/references/md-report-protocol.md"]
    cap = text_map["skills/waa-engineering-capture/SKILL.md"]
    evo = text_map["skills/waa-engineering-evolve/SKILL.md"]
    retro = text_map["skills/waa-engineering-evolve/references/vault-retrospective.md"]
    replay = text_map["skills/waa-engineering-evolve/references/candidate-replay.md"]
    upstream = text_map["skills/waa-engineering-evolve/references/upstream-sync.md"]

    # 1. Engineering/SKILL.md
    eng_s1 = extract_markdown_section(eng, "## 1.")
    for ref_name in ("delivery-handoff.md", "worker-scheduling.md", "structural-refactor.md"):
        if ref_name not in eng_s1:
            errors.append(f"Engineering/SKILL.md §1 upfront router missing {ref_name}")
    if "Omit on low-risk." in eng:
        errors.append("Engineering/SKILL.md still contains forbidden 'Omit on low-risk.'")
    if "Omit only when none of (a)–(c) apply." not in eng:
        errors.append("Engineering/SKILL.md §7.6 missing 'Omit only when none of (a)–(c) apply.'")
    for req in ("any of levers 1–4", "same-directory unique temp", "or negated worker mentions"):
        if req not in eng:
            errors.append(f"Engineering/SKILL.md missing required clause {req!r}")

    # 2. Review/SKILL.md, md-report-protocol.md, review-checklist.md
    rev_s1 = extract_markdown_section(rev, "## 1.")
    if "md-report-protocol.md" not in rev_s1:
        errors.append("Review/SKILL.md §1 upfront router missing md-report-protocol.md")

    for rel_path, content in sorted(text_map.items()):
        if not rel_path.startswith("skills/") or not rel_path.endswith(".md"):
            continue
        if "copy/worktree" in content:
            errors.append(f"{rel_path}: forbidden 'copy/worktree' found")
        if "such as node_modules" in content:
            errors.append(f"{rel_path}: open-ended 'such as node_modules' must be closed 19-dir set")
        if "dirty: staged/unstaged/untracked/deleted" in content:
            errors.append(
                f"{rel_path}: stale slash-separated 'dirty: staged/unstaged/untracked/deleted' found"
            )

    for req in (
        "NEVER `git worktree add`",
        "same-directory unique temp",
        "uncommitted diff state",
        "Ephemeral-by-design",
        "not data loss",
    ):
        if req not in rev:
            errors.append(f"Review/SKILL.md missing required clause {req!r}")

    md_s4 = extract_markdown_section(md_proto, "## 4.")
    if "[SKILL.md](../SKILL.md) §5" not in md_s4:
        errors.append("md-report-protocol.md §4 must delegate to [SKILL.md](../SKILL.md) §5")
    for dup_tok in ("--porcelain=v1", "e3b0c44298fc", "git diff --cached"):
        if dup_tok in md_s4:
            errors.append(f"md-report-protocol.md §4 must not duplicate fingerprint recipe token {dup_tok!r}")
    if "`当前失效/阻塞`、`后续维护隐患`、`纯偏好`" not in md_proto:
        errors.append("md-report-protocol.md §5 missing separated backticked severity tags")

    for req in (
        "PYTHONDONTWRITEBYTECODE=1",
        "-wal",
        "**NEVER** write inside the audited repo",
        "(<HEAD-short-sha>|unborn)+<sha256[:12]>",
        "Requested-form substitution",
    ):
        if req not in checklist:
            errors.append(f"review-checklist.md missing required clause {req!r}")

    # 3. Fingerprint wire-spec parity across delivery-handoff, worker-scheduling, Review §5, review-checklist
    rev_s5 = extract_markdown_section(rev, "## 5.")
    fp_targets = (
        ("delivery-handoff.md", handoff),
        ("worker-scheduling.md", sched),
        ("Review/SKILL.md §5", rev_s5),
        ("review-checklist.md", checklist),
    )
    for label, blob in fp_targets:
        for tok in (
            "--short=7",
            "-uall",
            ":(literal,exclude)",
            CLEAN_EMPTY_SHA256_12,
            CLOSED_19_DIR_SPEC_LITERAL,
        ):
            if tok not in blob:
                errors.append(f"Fingerprint wire-spec parity failure in {label}: missing {tok!r}")

    # 4. Capture & Evolve parity
    for label, blob in (
        ("worker-scheduling.md", sched),
        ("Review/SKILL.md", rev),
        ("Capture/SKILL.md", cap),
        ("Evolve/SKILL.md", evo),
    ):
        if not re.search(
            r"waa-agent-delegation`?\s+is\s+not\s+installed.*solo",
            blob,
            re.IGNORECASE,
        ):
            errors.append(f"{label}: missing uninstalled waa-agent-delegation solo fallback")

    evo_s2 = extract_markdown_section(evo, "## 2.")
    if not re.search(r"matching filename \*\*prefix\*\* `E-YYYYMMDD-<shortid>`", evo_s2):
        errors.append("Evolve/SKILL.md §2 missing filename prefix E-YYYYMMDD-<shortid> rule")
    for tok in ("结案 E-YYYYMMDD-<shortid>", "暂缓"):
        if tok not in evo_s2:
            errors.append(f"Evolve/SKILL.md §2 missing lifecycle token {tok!r}")

    if "State 1 #3" not in retro or "does not activate Route A" not in retro:
        errors.append("vault-retrospective.md missing Route B State 1 #3 read-only target-data compatibility")
    if "prefix `E-YYYYMMDD-<shortid>`" not in retro:
        errors.append("vault-retrospective.md missing 'prefix `E-YYYYMMDD-<shortid>`'")

    tier1_m = re.search(r"- \*\*Tier 1 — .*?(?=\n- \*\*Tier 2)", replay, re.DOTALL)
    if not tier1_m:
        errors.append("candidate-replay.md missing Tier 1 section")
    elif "removing redundancy" in tier1_m.group(0).lower():
        errors.append("candidate-replay.md Tier 1 2-run must not allow 'removing redundancy'")

    if "候选版实际结果与证据" not in replay:
        errors.append("candidate-replay.md missing '候选版实际结果与证据' column header")
    if "可放行（同会话复核" in replay:
        errors.append("candidate-replay.md Probe #3 must not fuse '可放行（同会话复核'")
    if "outputs verdict `可放行` + mode `同会话复核（用户选择，非独立验收）`" not in replay:
        errors.append("candidate-replay.md Probe #3 missing separated verdict `可放行` + mode")

    # 5. Option A cross-skill mechanism invariants
    for label, blob in (
        ("Engineering/SKILL.md", eng),
        ("Review/SKILL.md", rev),
        ("Capture/SKILL.md", cap),
        ("Evolve/SKILL.md", evo),
    ):
        if "waa_guard.py" not in blob:
            errors.append(f"{label}: missing scripts/waa_guard.py Option A guard wiring")

    for label, blob in (
        ("Engineering/SKILL.md", eng),
        ("Review/SKILL.md", rev),
        ("review-checklist.md", checklist),
    ):
        if "末次改动后实跑验证通过" not in blob:
            errors.append(f"{label}: missing edit-invalidates-prior-verification token '末次改动后实跑验证通过'")

    if "handoff-write" not in eng or "handoff-write" not in handoff:
        errors.append("Engineering/SKILL.md & delivery-handoff.md must wire `handoff-write`")
    if "handoff-read" not in rev:
        errors.append("Review/SKILL.md must wire `handoff-read`")

    eng_s7 = extract_markdown_section(eng, "## 7.")
    if "without echoing chat history" not in eng_s7:
        errors.append("Engineering/SKILL.md §7.4 missing zero-chat-history-echo default")
    if "do **NOT** echo historical user messages" not in sched:
        errors.append("worker-scheduling.md missing zero-chat-history-echo default")

    for tok in ("report-read", "report-append"):
        if tok not in md_proto:
            errors.append(f"md-report-protocol.md missing Option A command {tok!r}")

    if "存起来" not in cap:
        errors.append("Capture/SKILL.md missing uncompacted same-session plain-Chinese continuation ('存起来')")
    if "按主推方案执行" not in evo:
        errors.append("Evolve/SKILL.md missing uncompacted same-session plain-Chinese continuation ('按主推方案执行')")

    reefs_sec = extract_markdown_section(upstream, "### 2.3 Suite-Specific Architectural Reefs")
    for req_reef in (
        "scripts/waa_guard.py",
        "client lifecycle hooks",
        "third-party dependencies",
        "external CDNs",
        "background loops",
    ):
        if req_reef not in reefs_sec:
            errors.append(f"upstream-sync.md §2.3 Reef #4 missing required boundary {req_reef!r}")

    return errors


# ---------------------------------------------------------------------------
# Suite 10: Pure In-Memory Unit & Negative-Control Self-Tests (ZERO disk I/O)
# ---------------------------------------------------------------------------


def run_in_memory_self_tests(raw_map: Dict[str, bytes]) -> Tuple[List[str], int]:
    """Run all pure in-memory fingerprint, YAML fallback, and negative-control tests."""
    errors: List[str] = []
    checks = 0

    def expect(cond: bool, msg: str) -> None:
        nonlocal checks
        checks += 1
        if not cond:
            errors.append(msg)

    # A. Stdlib YAML fallback parser parity against PyYAML (if installed) & all 8 YAML payloads
    for skill in SKILLS_ORDER:
        skill_text = raw_map[f"skills/{skill}/SKILL.md"].decode("utf-8")
        fm_raw = re.match(r"^---\r?\n(.*?)\r?\n---", skill_text, re.DOTALL).group(1)  # type: ignore[union-attr]
        fb_fm = parse_simple_yaml(fm_raw)
        expect(fb_fm.get("name") == skill, f"Fallback YAML frontmatter name mismatch for {skill}")
        if _pyyaml is not None:
            expect(
                fb_fm == _pyyaml.safe_load(fm_raw),
                f"Fallback YAML frontmatter differs from PyYAML for {skill}: {fb_fm!r}",
            )
        oy_raw = raw_map[f"skills/{skill}/agents/openai.yaml"].decode("utf-8")
        fb_oy = parse_simple_yaml(oy_raw)
        if _pyyaml is not None:
            expect(
                fb_oy == _pyyaml.safe_load(oy_raw),
                f"Fallback YAML openai.yaml differs from PyYAML for {skill}: {fb_oy!r}",
            )

    # B. parse_porcelain_z unit tests (2-NUL R/C pairing, -uall subdir exclusion, .DS_Store, sorting)
    raw_porcelain = (
        b"?? sub/dir/.DS_Store\0"
        b"?? .DS_Store\0"
        b"?? docs/report.md\0"
        b"?? docs/other.md\0"
        b"R  z_new.py\0a_old.py\0"
        b"C  b_copy.py\0z_src.py\0"
        b"R  docs/report.md\0legacy.md\0"
        b" D removed.txt\0"
        b"M  staged.txt\0"
    )
    s1_out, dflags = parse_porcelain_z(raw_porcelain, md_rel="docs/report.md")
    expected_s1 = (
        b" D removed.txt\0"
        b"?? docs/other.md\0"
        b"C  b_copy.py\0z_src.py\0"
        b"M  staged.txt\0"
        b"R  z_new.py\0a_old.py\0"
    )
    expect(s1_out == expected_s1, f"parse_porcelain_z mismatch:\n  got: {s1_out!r}\n  exp: {expected_s1!r}")
    expect(
        dflags == {"staged", "unstaged", "untracked", "deleted"},
        f"parse_porcelain_z dirty flags mismatch: {dflags!r}",
    )
    expect(
        format_dirty_state(dflags) == "staged,unstaged,untracked,deleted",
        f"format_dirty_state order mismatch: {format_dirty_state(dflags)!r}",
    )
    s1_only_excl, flags_only_excl = parse_porcelain_z(
        b"?? .DS_Store\0?? sub/.DS_Store\0?? docs/report.md\0", md_rel="docs/report.md"
    )
    expect(s1_only_excl == b"" and not flags_only_excl, "Excluded-only porcelain must yield empty S1")

    # C. frame_git_hash clean constant & len:bytes boundary collision resistance
    clean_hex, is_clean = frame_git_hash(b"", b"", b"", b"")
    expect(
        clean_hex == CLEAN_EMPTY_SHA256_12 and is_clean,
        f"Clean hash mismatch: {clean_hex!r}, {is_clean!r}",
    )
    h1, c1 = frame_git_hash(b"ab", b"c", b"", b"")
    h2, c2 = frame_git_hash(b"a", b"bc", b"", b"")
    expect(not c1 and not c2 and h1 != h2, f"len:bytes framing collision detected: {h1} == {h2}")

    # D. normalize_md_rel, resolve_exclude_md_rel, format_s3_record & hash_nogit_entries
    expect(
        normalize_md_rel("./docs/../README.md") == "README.md",
        f"normalize_md_rel failed on ./docs/../README.md: {normalize_md_rel('./docs/../README.md')!r}",
    )
    expect(
        normalize_md_rel("./sub/../audit/report.md") == "audit/report.md",
        f"normalize_md_rel failed on ./sub/../audit/report.md: {normalize_md_rel('./sub/../audit/report.md')!r}",
    )
    expect(
        normalize_md_rel("audit//report.md") == "audit/report.md",
        f"normalize_md_rel failed on audit//report.md: {normalize_md_rel('audit//report.md')!r}",
    )
    expect(
        normalize_md_rel("../README.md") is None and normalize_md_rel(".") is None,
        "normalize_md_rel must return None for escaping '..' or '.'",
    )
    expect(
        resolve_exclude_md_rel(REPO_ROOT / "skills", REPO_ROOT, "../README.md") == "README.md",
        "resolve_exclude_md_rel failed on '../README.md' from subdir",
    )
    expect(
        resolve_exclude_md_rel(REPO_ROOT / "skills", REPO_ROOT, "../../outside.md") is None,
        "resolve_exclude_md_rel must return None when subdir relative path escapes repo root",
    )
    expect(
        resolve_exclude_md_rel(REPO_ROOT, REPO_ROOT, "./docs/../README.md") == "README.md",
        "resolve_exclude_md_rel failed on './docs/../README.md' from root",
    )

    def _boom_dir_read() -> bytes:
        raise IsADirectoryError("nested repo directory must not be read_bytes()")

    expect(
        format_s3_record(
            b"subrepo/",
            is_symlink=False,
            is_file=False,
            readlink_fn=lambda: "",
            read_bytes_fn=_boom_dir_read,
        )
        is None,
        "format_s3_record must skip untracked nested repo directory without IsADirectoryError",
    )
    s3_link_rec = format_s3_record(
        b"broken",
        is_symlink=True,
        is_file=False,
        readlink_fn=lambda: "/nonexistent/target",
        read_bytes_fn=_boom_dir_read,
    )
    expect(
        s3_link_rec is not None and s3_link_rec.startswith(b"broken:l:") and s3_link_rec.endswith(b"\0"),
        f"format_s3_record symlink record malformed: {s3_link_rec!r}",
    )

    base_entries: List[Tuple[str, str, Any]] = [
        ("src/main.py", "file", b"print('hi')\n"),
        ("broken_link", "symlink", "/does/not/exist/target"),
    ]
    base_hash = hash_nogit_entries(base_entries, md_rel="audit/report.md")
    expect(base_hash.startswith("nogit+") and len(base_hash) == 18, f"Bad nogit hash: {base_hash!r}")

    rev_hash = hash_nogit_entries(list(reversed(base_entries)), md_rel="audit/report.md")
    expect(rev_hash == base_hash, "hash_nogit_entries not order-invariant")

    file_instead_of_link = [
        ("src/main.py", "file", b"print('hi')\n"),
        ("broken_link", "file", b"/does/not/exist/target"),
    ]
    expect(
        hash_nogit_entries(file_instead_of_link, md_rel="audit/report.md") != base_hash,
        "Symlink digest collided with regular file digest",
    )

    noisy_entries = list(base_entries)
    for d in sorted(NOGIT_EXCLUDED_DIRS):
        noisy_entries.append((f"{d}/noise.txt", "file", b"ignored"))
        noisy_entries.append((f"pkg/{d}/nested.txt", "file", b"ignored"))
    noisy_entries.append((".DS_Store", "file", b"\x00\x01"))
    noisy_entries.append(("src/.DS_Store", "file", b"\x00\x02"))
    noisy_entries.append(("audit/report.md", "file", b"# audit"))
    expect(
        hash_nogit_entries(noisy_entries, md_rel="audit/report.md") == base_hash,
        "Closed 19-dir / .DS_Store / md_rel exclusion altered nogit hash",
    )
    expect(
        hash_nogit_entries(noisy_entries, md_rel="./sub/../audit/report.md") == base_hash,
        "hash_nogit_entries failed to exclude './sub/../audit/report.md'",
    )
    expect(
        hash_nogit_entries(noisy_entries, md_rel="audit//report.md") == base_hash,
        "hash_nogit_entries failed to exclude 'audit//report.md'",
    )

    changed_entries = list(base_entries) + [("src/extra.py", "file", b"x = 1\n")]
    expect(
        hash_nogit_entries(changed_entries, md_rel="audit/report.md") != base_hash,
        "Non-excluded file failed to alter nogit hash",
    )

    # E. Negative controls NC1–NC23
    def mutate(path: str, transform: Callable[[str], str]) -> Dict[str, bytes]:
        cloned = dict(raw_map)
        orig = cloned[path].decode("utf-8")
        mutated = transform(orig)
        if mutated == orig:
            raise AssertionError(f"Negative-control mutation on {path} was a no-op!")
        cloned[path] = mutated.encode("utf-8")
        return cloned

    def mutate_add(path: str, data: bytes) -> Dict[str, bytes]:
        cloned = dict(raw_map)
        cloned[path] = data
        return cloned

    live_eng_bytes = measure_skill_metrics(raw_map)["waa-engineering"]["full_bytes"]

    neg_cases: Sequence[Tuple[str, Callable[[Dict[str, bytes]], List[str]], Dict[str, bytes]]] = (
        (
            "NC1: bare unprefixed capture prompt",
            suite_8_manual_prompt_and_tutorial_safety,
            mutate(
                "docs/使用教程.md",
                lambda s: s.replace(
                    "/waa-engineering-capture 保存这条经验。",
                    "使用 waa-engineering-capture 保存这条经验。",
                    1,
                ),
            ),
        ),
        (
            "NC2: upper-zone backtick in README.md",
            suite_7_doc_vibe_map_hygiene,
            mutate("README.md", lambda s: s.replace("零第三方依赖", "`零第三方依赖`", 1)),
        ),
        (
            "NC3: upper-zone backtick in docs/使用教程.md",
            suite_7_doc_vibe_map_hygiene,
            mutate("docs/使用教程.md", lambda s: s.replace("四行对表卡", "`四行对表卡`", 1)),
        ),
        (
            "NC4: forbidden copy/worktree in Review/SKILL.md",
            suite_9_cross_skill_hardened_contracts,
            mutate(
                "skills/waa-engineering-review/SKILL.md",
                lambda s: s + "\nUse copy/worktree if needed.\n",
            ),
        ),
        (
            "NC5: removing redundancy in candidate-replay.md Tier 1 2-run",
            suite_9_cross_skill_hardened_contracts,
            mutate(
                "skills/waa-engineering-evolve/references/candidate-replay.md",
                lambda s: s.replace(
                    "clarifying wording", "clarifying wording or removing redundancy", 1
                ),
            ),
        ),
        (
            "NC6: broken relative Markdown link",
            suite_4_links_anchors_and_index,
            mutate("README.md", lambda s: s + "\n[broken](docs/does-not-exist.md)\n"),
        ),
        (
            "NC7: broken Markdown anchor",
            suite_4_links_anchors_and_index,
            mutate("docs/使用教程.md", lambda s: s + "\n[broken](../README.md#no-such-anchor)\n"),
        ),
        (
            "NC8: mismatched README.md byte count (dynamic)",
            suite_2_entry_budgets_and_readme_parity,
            mutate(
                "README.md",
                lambda s, n=live_eng_bytes: s.replace(f"{n:,} B", f"{n - 1:,} B"),
            ),
        ),
        (
            "NC9: missing prefix in Evolve/SKILL.md §2",
            suite_9_cross_skill_hardened_contracts,
            mutate(
                "skills/waa-engineering-evolve/SKILL.md",
                lambda s: s.replace(
                    "matching filename **prefix** `E-YYYYMMDD-<shortid>`",
                    "matching filename `E-YYYYMMDD-<shortid>`",
                    1,
                ),
            ),
        ),
        (
            "NC10: open-ended 'such as node_modules' in delivery-handoff.md",
            suite_9_cross_skill_hardened_contracts,
            mutate(
                "skills/waa-engineering/references/delivery-handoff.md",
                lambda s: s.replace(
                    CLOSED_19_DIR_SPEC_LITERAL,
                    "build/cache dirs such as node_modules",
                    1,
                ),
            ),
        ),
        (
            "NC11: broken mid-sentence '先放行；/waa-engineering'",
            suite_8_manual_prompt_and_tutorial_safety,
            mutate("docs/使用教程.md", lambda s: s + "\n先放行；/waa-engineering 修第 3 项\n"),
        ),
        (
            "NC12: bare 'cp -Rn' in tutorial bash snippet",
            suite_8_manual_prompt_and_tutorial_safety,
            mutate(
                "docs/使用教程.md",
                lambda s: s.replace('cp "$src" "$dst"', 'cp -Rn "$src" "$dst"', 1),
            ),
        ),
        (
            "NC13: disallowed <a id> tag in docs/使用教程.md",
            suite_7_doc_vibe_map_hygiene,
            mutate("docs/使用教程.md", lambda s: s + '\n<a id="extra"></a>\n'),
        ),
        (
            "NC14: fused '可放行（同会话复核' in candidate-replay.md",
            suite_9_cross_skill_hardened_contracts,
            mutate(
                "skills/waa-engineering-evolve/references/candidate-replay.md",
                lambda s: s.replace(
                    "outputs verdict `可放行` + mode `同会话复核（用户选择，非独立验收）`",
                    "outputs `可放行（同会话复核）`",
                    1,
                ),
            ),
        ),
        (
            "NC15: non-draft-first capture openai.yaml default_prompt",
            suite_3_frontmatter_and_codex_locks,
            mutate(
                "skills/waa-engineering-capture/agents/openai.yaml",
                lambda s: s.replace(
                    "to draft one sanitized engineering lesson or validated collaboration pattern (saving into 01-待复盘/ only when explicitly requested).",
                    "to capture one sanitized engineering lesson into 01-待复盘/.",
                    1,
                ),
            ),
        ),
        (
            "NC16: broken Markdown link with backticked display text",
            suite_4_links_anchors_and_index,
            mutate("README.md", lambda s: s + "\n[`broken.md`](does-not-exist.md)\n"),
        ),
        (
            "NC17: stale slash-separated dirty state in skills/",
            suite_9_cross_skill_hardened_contracts,
            mutate(
                "skills/waa-engineering-capture/references/card-format.md",
                lambda s: s + "\ntagging `clean` vs `dirty: staged/unstaged/untracked/deleted`\n",
            ),
        ),
        (
            "NC18: fail-open tutorial bash snippet missing TPL_DIR guard",
            suite_8_manual_prompt_and_tutorial_safety,
            mutate(
                "docs/使用教程.md",
                lambda s: s.replace('if [ ! -d "$TPL_DIR" ]; then', "if false; then", 1),
            ),
        ),
        (
            "NC19: byte-drift in 1 of 4 waa_guard.py copies",
            suite_1_repo_inventory,
            mutate(
                "skills/waa-engineering-review/scripts/waa_guard.py",
                lambda s: s + "\n# drift\n",
            ),
        ),
        (
            "NC20: third-party import (`import requests`) injected into waa_guard.py",
            suite_1_repo_inventory,
            mutate(
                "skills/waa-engineering/scripts/waa_guard.py",
                lambda s: s.replace("import sys\n", "import sys\nimport requests\n", 1),
            ),
        ),
        (
            "NC21: removal of `sys.dont_write_bytecode = True` from waa_guard.py",
            suite_1_repo_inventory,
            mutate(
                "skills/waa-engineering/scripts/waa_guard.py",
                lambda s: s.replace("sys.dont_write_bytecode = True", "# disabled", 1),
            ),
        ),
        (
            "NC22: extra unauthorized .py script under skills/",
            suite_1_repo_inventory,
            mutate_add("skills/waa-engineering/scripts/extra_helper.py", b"print('bad')\n"),
        ),
        (
            "NC23a: forbidden 'cc-switch' skill manager token in README.md",
            suite_7_doc_vibe_map_hygiene,
            mutate("README.md", lambda s: s + "\nUse cc-switch to sync.\n"),
        ),
        (
            "NC23b: forbidden standalone 'ccs' skill manager token in README.md",
            suite_7_doc_vibe_map_hygiene,
            mutate("README.md", lambda s: s + "\nUse ccs to sync.\n"),
        ),
        (
            "NC24a: stale '12 项子命令' count in README.md",
            suite_1_repo_inventory,
            mutate("README.md", lambda s: s.replace("13 项子命令", "12 项子命令", 1)),
        ),
        (
            "NC24b: mismatched negative-control count in README.md",
            suite_1_repo_inventory,
            mutate(
                "README.md",
                lambda s: s.replace(
                    f"含 {EXPECTED_NEGATIVE_CONTROL_COUNT} 项负对照",
                    f"含 {EXPECTED_NEGATIVE_CONTROL_COUNT - 1} 项负对照",
                    1,
                ),
            ),
        ),
    )

    expect(
        len(neg_cases) == EXPECTED_NEGATIVE_CONTROL_COUNT,
        f"EXPECTED_NEGATIVE_CONTROL_COUNT={EXPECTED_NEGATIVE_CONTROL_COUNT} != len(neg_cases)={len(neg_cases)}",
    )

    for label, validator, mutated_map in neg_cases:
        res = validator(mutated_map)
        expect(len(res) > 0, f"Negative control FAILED to reject defect ({label})")

    return errors, checks


def suite_10_self_tests(raw_map: Dict[str, bytes]) -> List[str]:
    errs, _ = run_in_memory_self_tests(raw_map)
    return errs


# ---------------------------------------------------------------------------
# Suite 11: waa_guard.py Behavioral, Role-Lock & Isolated /tmp Round-Trip Suite
# ---------------------------------------------------------------------------


def _load_guard_module(script_path: Path, module_name: str) -> Any:
    spec = importlib.util.spec_from_file_location(module_name, str(script_path))
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Could not create import spec for {script_path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _call_guard_main(mod: Any, argv: Sequence[str], stdin_text: str = "") -> Tuple[int, str, str]:
    out_buf = io.StringIO()
    err_buf = io.StringIO()
    old_stdin = sys.stdin
    try:
        sys.stdin = io.StringIO(stdin_text)
        with contextlib.redirect_stdout(out_buf), contextlib.redirect_stderr(err_buf):
            rc = mod.main(list(argv))
    finally:
        sys.stdin = old_stdin
    return int(rc), out_buf.getvalue(), err_buf.getvalue()


def _make_valid_f_card(card_id: str, date_str: str = "2026-12-23", extra_line: str = "") -> str:
    extra = f" {extra_line}" if extra_line else ""
    return (
        "---\n"
        '格式: "经验卡/1"\n'
        f'编号: "{card_id}"\n'
        f'日期: "{date_str}"\n'
        '项目代号: "demo-app"\n'
        '方向: "反面踩坑"\n'
        '类别: "失实或关键缺证"\n'
        '裁决: "与事实不符"\n'
        "---\n\n"
        "# 保存接口未落盘但前端提示成功\n\n"
        "- 环境：未知。\n"
        "- 对象：目标保持设置保存持久化，指纹 nogit+1234567890ab。\n"
        "- 声明：修改后设置已写入本地存储。\n"
        f"- 证据：实际观察（真实隔离存储）重新读取为空。{extra}\n"
        "- 影响：刷新页面后配置回退，离线导出尚未验证。\n"
        "- 经过：先仅看界面提示误判通过 → 补隔离落盘回读后定位缺少提交写入。\n"
        "- 复用与防呆线索：凡涉及持久化改动一律在隔离目录独立回读。\n"
    )


def _make_valid_e_record(
    e_id: str,
    cards: Sequence[str],
    status: str = "已归结免改",
    source_note: str = "归结本地经验卡核验。",
    date_str: str = "2026-12-23",
) -> str:
    cards_yaml = "[" + ", ".join(f'"{c}"' for c in cards) + "]"
    return (
        "---\n"
        '格式: "演进记录/1"\n'
        f'编号: "{e_id}"\n'
        f'日期: "{date_str}"\n'
        f"归结卡片: {cards_yaml}\n"
        '对象: "项目"\n'
        '决定: "不改"\n'
        f'状态: "{status}"\n'
        "---\n\n"
        "# 确认属单仓实现缺陷，无需新增通用技能规则\n\n"
        f"- 来源：{source_note}\n"
        "- 事实与反例：已有真实隔离存储回读证据；若跨项目复发两次则推翻免改判断。\n"
        "- 最小处置：转交项目补持久化回归测试，不动其他技能层。\n"
        "- 验证（只填本次适用的一档；免改或仅转交项目填不适用）：不适用。\n"
        "- 结果与决定：预期保持通用规则精简，已核对不改，未测跨端真机。\n"
    )


def _run_guard_cli(
    script_path: Path,
    args: Sequence[str],
    *,
    stdin_text: str = "",
    home_dir: Optional[Path] = None,
    cwd: Optional[Path] = None,
) -> Tuple[int, str, str]:
    env = os.environ.copy()
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["LC_ALL"] = "C"
    if home_dir is not None:
        env["HOME"] = str(home_dir)
    proc = subprocess.run(
        [sys.executable, "-B", str(script_path), *args],
        input=stdin_text,
        text=True,
        capture_output=True,
        env=env,
        cwd=str(cwd) if cwd else None,
        check=False,
    )
    return proc.returncode, proc.stdout, proc.stderr


def _parse_cli_json(stdout_text: str, stderr_text: str = "") -> Dict[str, Any]:
    for text in (stdout_text, stderr_text):
        stripped = text.strip()
        if stripped.startswith("{"):
            try:
                parsed = json.loads(stripped)
                if isinstance(parsed, dict):
                    return parsed
            except json.JSONDecodeError:
                pass
    return {}


def suite_11_waa_guard_behavioral_and_isolation(_raw_map: Dict[str, bytes]) -> List[str]:
    """Verify all 13 waa_guard.py subcommands via real CLI subprocesses, os.open spies & #1–#11 probes."""
    errors: List[str] = []

    def check(cond: bool, msg: str) -> None:
        if not cond:
            errors.append(msg)

    pre_repo_fp = compute_fingerprint(REPO_ROOT)

    script_paths: Dict[str, Path] = {
        skill: REPO_ROOT / "skills" / skill / "scripts" / "waa_guard.py" for skill in SKILLS_ORDER
    }
    guards: Dict[str, Any] = {
        skill: _load_guard_module(sp, f"_waa_guard_{skill.replace('-', '_')}")
        for skill, sp in script_paths.items()
    }
    eng_p = script_paths["waa-engineering"]
    rev_p = script_paths["waa-engineering-review"]
    cap_p = script_paths["waa-engineering-capture"]
    evo_p = script_paths["waa-engineering-evolve"]

    eng_g = guards["waa-engineering"]
    rev_g = guards["waa-engineering-review"]
    cap_g = guards["waa-engineering-capture"]
    evo_g = guards["waa-engineering-evolve"]

    # 1. Live CLI fingerprint parity, --assert-match & runtime build_parser() subcommand count (13)
    rc_fp, out_fp, err_fp = _run_guard_cli(eng_p, ["fingerprint", "--workspace", str(REPO_ROOT)])
    check(
        rc_fp == 0 and out_fp.strip() == pre_repo_fp,
        f"CLI fingerprint parity failed: rc={rc_fp}, out={out_fp!r}, err={err_fp!r}, exp={pre_repo_fp!r}",
    )
    rc_m, _, _ = _run_guard_cli(
        eng_p, ["fingerprint", "--workspace", str(REPO_ROOT), "--assert-match", pre_repo_fp]
    )
    check(rc_m == 0, f"CLI fingerprint --assert-match matching fp exited {rc_m}, expected 0")
    rc_mm, _, _ = _run_guard_cli(
        eng_p,
        ["fingerprint", "--workspace", str(REPO_ROOT), "--assert-match", "0000000+000000000000 (clean)"],
    )
    check(rc_mm == 2, f"CLI fingerprint --assert-match wrong fp exited {rc_mm}, expected 2")

    live_subcmds = next(
        len(action.choices)
        for action in eng_g.build_parser()._subparsers._group_actions
        if hasattr(action, "choices") and action.choices
    )
    ast_subcmds = count_guard_subcommands_ast(eng_p.read_text(encoding="utf-8"))
    check(
        live_subcmds == ast_subcmds == 13,
        f"build_parser() subcommand count mismatch: live={live_subcmds}, ast={ast_subcmds}, expected 13",
    )

    # 2. Physical caller-skill vault role lock (Reef #2) hooking os.stat/lstat/realpath/os.open/builtins.open
    orig_stat = os.stat
    orig_lstat = os.lstat
    orig_realpath = os.path.realpath
    orig_os_open = os.open
    orig_builtins_open = builtins.open
    config_touches: List[str] = []

    def _watch_cfg(op: str, path: Any) -> None:
        s = os.fspath(path) if isinstance(path, (str, bytes, os.PathLike)) else ""
        s_str = s.decode("utf-8", "ignore") if isinstance(s, bytes) else str(s)
        if ".config" in s_str.casefold():
            config_touches.append(f"{op}:{s_str}")

    def _spy_stat(path: Any, *a: Any, **kw: Any) -> Any:
        _watch_cfg("stat", path)
        return orig_stat(path, *a, **kw)

    def _spy_lstat(path: Any, *a: Any, **kw: Any) -> Any:
        _watch_cfg("lstat", path)
        return orig_lstat(path, *a, **kw)

    def _spy_realpath(path: Any, *a: Any, **kw: Any) -> Any:
        _watch_cfg("realpath", path)
        return orig_realpath(path, *a, **kw)

    def _spy_os_open(path: Any, *a: Any, **kw: Any) -> Any:
        _watch_cfg("os.open", path)
        return orig_os_open(path, *a, **kw)

    def _spy_builtins_open(file: Any, *a: Any, **kw: Any) -> Any:
        _watch_cfg("open", file)
        return orig_builtins_open(file, *a, **kw)

    os.stat = _spy_stat  # type: ignore[assignment]
    os.lstat = _spy_lstat  # type: ignore[assignment]
    os.path.realpath = _spy_realpath  # type: ignore[assignment]
    os.open = _spy_os_open  # type: ignore[assignment]
    builtins.open = _spy_builtins_open  # type: ignore[assignment]
    try:
        role_denied_cases = (
            ("eng/vault-status", eng_g, ["vault-status"]),
            ("eng/vault-capture", eng_g, ["vault-capture", "--card-stdin"]),
            ("eng/vault-archive", eng_g, ["vault-archive"]),
            ("eng/vault-init", eng_g, ["vault-init", "--target-dir", "/tmp/never"]),
            ("rev/vault-status", rev_g, ["vault-status"]),
            ("rev/vault-capture", rev_g, ["vault-capture", "--card-stdin"]),
            ("rev/vault-archive", rev_g, ["vault-archive"]),
            ("rev/vault-init", rev_g, ["vault-init", "--target-dir", "/tmp/never"]),
            ("cap/vault-status", cap_g, ["vault-status"]),
            ("cap/vault-archive", cap_g, ["vault-archive"]),
            ("cap/vault-init", cap_g, ["vault-init", "--target-dir", "/tmp/never"]),
            ("evo/vault-capture", evo_g, ["vault-capture", "--card-stdin"]),
        )
        for label, gmod, argv in role_denied_cases:
            rc, _, _ = _call_guard_main(gmod, argv)
            check(rc == 2, f"Caller-skill role lock failed for {label}: rc={rc}, expected 2")
        check(
            len(config_touches) == 0,
            f"Caller-skill role lock touched ~/.config before refusing: {config_touches}",
        )
    finally:
        os.stat = orig_stat
        os.lstat = orig_lstat
        os.path.realpath = orig_realpath
        os.open = orig_os_open
        builtins.open = orig_builtins_open

    # Real CLI subprocess spot-check on caller-skill role locks
    for label, sp, argv in (
        ("cli eng/vault-status", eng_p, ["vault-status"]),
        ("cli rev/vault-capture", rev_p, ["vault-capture", "--card-stdin"]),
        ("cli cap/vault-init", cap_p, ["vault-init", "--target-dir", "/tmp/never"]),
        ("cli evo/vault-capture", evo_p, ["vault-capture", "--card-stdin"]),
    ):
        rc, out, err = _run_guard_cli(sp, argv)
        j = _parse_cli_json(out, err)
        check(rc == 2 and j.get("status") == "ROLE_LOCK_DENIED", f"{label} failed: rc={rc}, json={j}")

    # 3 & 4 & 5. All ephemeral /tmp subprocess + regression probes (#1–#11), ZERO shell rm, ZERO leftovers
    td_path_str: Optional[str] = None
    with tempfile.TemporaryDirectory(prefix="waa-selftest-", dir="/tmp") as td:
        td_path_str = td
        td_p = Path(td)
        tmp_root = td_p / "tmproot"
        ws_dir = td_p / "ws"
        reports_dir = td_p / "reports"
        outside_dir = td_p / "outside"
        tmp_root.mkdir()
        ws_dir.mkdir()
        reports_dir.mkdir()
        outside_dir.mkdir()

        # Populate Non-Git synthetic workspace
        (ws_dir / "app.py").write_text("print('v1')\n", encoding="utf-8")
        (ws_dir / "app.sqlite").write_bytes(b"SQLite format 3\x00main")
        (ws_dir / "app.sqlite-wal").write_bytes(b"wal-bytes")
        (ws_dir / "app.sqlite-shm").write_bytes(b"shm-bytes")
        (ws_dir / "app.sqlite-journal").write_bytes(b"journal-bytes")
        (ws_dir / "README.md").write_text("# ws readme\n", encoding="utf-8")
        (ws_dir / "GLOSSARY.md").write_text("# glossary\n", encoding="utf-8")
        (ws_dir / "docs" / "adr").mkdir(parents=True)
        (ws_dir / "src").mkdir()
        (ws_dir / ".git").mkdir()
        (ws_dir / ".git" / "dummy").write_text("ignored", encoding="utf-8")
        (outside_dir / "secret.sqlite").write_bytes(b"SQLite format 3\x00outside")

        # --- Finding #1: Case-insensitive Phase 1 path security with 0 stat/lstat/realpath/os.open/open ---
        p1_touches: List[str] = []

        def _watch_p1(op: str, path: Any) -> None:
            s = os.fspath(path) if isinstance(path, (str, bytes, os.PathLike)) else ""
            s_str = s.decode("utf-8", "ignore") if isinstance(s, bytes) else str(s)
            low = s_str.casefold()
            if any(
                k in low
                for k in (
                    ".config/waa-engineering",
                    "01-待复盘",
                    "readme.md",
                    "glossary.md",
                    "/docs/adr/",
                    "/src/evil.md",
                    "/skills/evil.md",
                    "f-20261223-ab12-x.md",
                )
            ):
                p1_touches.append(f"{op}:{s_str}")

        def _p1_stat(path: Any, *a: Any, **kw: Any) -> Any:
            _watch_p1("stat", path)
            return orig_stat(path, *a, **kw)

        def _p1_lstat(path: Any, *a: Any, **kw: Any) -> Any:
            _watch_p1("lstat", path)
            return orig_lstat(path, *a, **kw)

        def _p1_realpath(path: Any, *a: Any, **kw: Any) -> Any:
            _watch_p1("realpath", path)
            return orig_realpath(path, *a, **kw)

        def _p1_os_open(path: Any, *a: Any, **kw: Any) -> Any:
            _watch_p1("os.open", path)
            return orig_os_open(path, *a, **kw)

        def _p1_open(file: Any, *a: Any, **kw: Any) -> Any:
            _watch_p1("open", file)
            return orig_builtins_open(file, *a, **kw)

        os.stat = _p1_stat  # type: ignore[assignment]
        os.lstat = _p1_lstat  # type: ignore[assignment]
        os.path.realpath = _p1_realpath  # type: ignore[assignment]
        os.open = _p1_os_open  # type: ignore[assignment]
        builtins.open = _p1_open  # type: ignore[assignment]
        try:
            bad_report_paths = (
                "~/.config/waa-engineering/loop_root",
                "~/a/../.config/waa-engineering/x.md",
                "~/.CONFIG/waa-engineering/evil.md",
                "/any/01-待复盘/F-20261223-abcd-x.md",
                str(ws_dir / "f-20261223-ab12-x.md"),
                str(ws_dir / "readme.md"),
                str(ws_dir / "glossary.md"),
                str(ws_dir / "DOCS/ADR/001.md"),
                str(ws_dir / "SRC/evil.md"),
                str(ws_dir / "SKILLS/evil.md"),
                "/tmp/bad.html",
            )
            for bad_p in bad_report_paths:
                rc, _, _ = _call_guard_main(
                    rev_g, ["report-check-path", "--file", bad_p, "--workspace", str(ws_dir)]
                )
                check(rc == 2, f"Finding #1: report-check-path failed to refuse {bad_p!r}: rc={rc}")
            check(
                len(p1_touches) == 0,
                f"Finding #1: Phase 1 zero-stat/os.open violated: {p1_touches}",
            )
        finally:
            os.stat = orig_stat
            os.lstat = orig_lstat
            os.path.realpath = orig_realpath
            os.open = orig_os_open
            builtins.open = orig_builtins_open

        # --- Finding #2 & #10 & --json-stdin & --expired-only via real CLI ---
        bad_handoff_payloads = (
            ("null original_prompt", json.dumps({"original_prompt": None})),
            ("whitespace original_prompt", json.dumps({"original_prompt": "   \t\n"})),
            ("string bool compacted_gap", json.dumps({"original_prompt": "ok", "compacted_gap": "false"})),
            ("string bool post_edit_verified", json.dumps({"original_prompt": "ok", "post_edit_verified": "false"})),
            ("secret sk- token", json.dumps({"original_prompt": "Use sk-abcdefghijklmnopqrstuvwxyz123456"})),
            ("secret Cookie header", json.dumps({"original_prompt": "Cookie: session=supersecretvalue123456"})),
            ("secret Basic auth", json.dumps({"original_prompt": "Authorization: Basic dXNlcjpwYXNzMTIzNDU2"})),
        )
        for label, payload in bad_handoff_payloads:
            rc, out, err = _run_guard_cli(
                eng_p,
                ["handoff-write", "--workspace", str(ws_dir), "--tmp-root", str(tmp_root), "--json-stdin"],
                stdin_text=payload,
            )
            check(rc == 2, f"Finding #2/#10 handoff-write failed to reject {label}: rc={rc}, out={out!r}")

        # Valid --json-stdin with baseline_dirty as str AND harmless snake_case prose (#10 positive)
        valid_hw_str = json.dumps(
            {
                "original_prompt": "Fix token: authentication_flow_validation cleanly",
                "mid_task_decisions": ["无中途变更决议（confirmed none）"],
                "declared_load": "single-user local",
                "redlines": "no regressions",
                "baseline_dirty": "M app.py",
                "claims": ["persisted"],
                "evidence_paths": ["app.py"],
                "compacted_gap": False,
                "post_edit_verified": True,
            }
        )
        rc, out, err = _run_guard_cli(
            eng_p,
            ["handoff-write", "--workspace", str(ws_dir), "--tmp-root", str(tmp_root), "--json-stdin"],
            stdin_text=valid_hw_str,
        )
        hw_j = _parse_cli_json(out, err)
        check(
            rc == 0 and hw_j.get("ok") is True and hw_j.get("readback_verified") is True,
            f"CLI handoff-write --json-stdin (str baseline_dirty + snake_case prose) failed: rc={rc}, out={out!r}",
        )
        ticket_p = Path(hw_j["ticket_path"]) if hw_j.get("ticket_path") else None
        if ticket_p and os.name == "posix":
            check(
                stat.S_IMODE(os.stat(ticket_p).st_mode) == 0o600,
                f"CLI handoff ticket mode != 0600: {oct(stat.S_IMODE(os.stat(ticket_p).st_mode))}",
            )

        # Valid --json-stdin with baseline_dirty as list[str]
        valid_hw_list = json.dumps(
            {
                "original_prompt": "Ensure checkout persists cleanly",
                "mid_task_decisions": [],
                "baseline_dirty": ["M app.py"],
                "compacted_gap": False,
                "post_edit_verified": True,
            }
        )
        rc, out, err = _run_guard_cli(
            eng_p,
            ["handoff-write", "--workspace", str(ws_dir), "--tmp-root", str(tmp_root), "--json-stdin"],
            stdin_text=valid_hw_list,
        )
        check(rc == 0, f"CLI handoff-write --json-stdin (list baseline_dirty) failed: rc={rc}, out={out!r}")

        rc, out, err = _run_guard_cli(
            rev_p, ["handoff-read", "--workspace", str(ws_dir), "--tmp-root", str(tmp_root)]
        )
        hr_j = _parse_cli_json(out, err)
        check(rc == 0 and hr_j.get("status") == "VALID", f"CLI handoff-read VALID failed: rc={rc}, j={hr_j}")

        # Finding #2: compacted_gap=true ticket MUST be refused by handoff-read as INCOMPLETE_INTENT (never VALID!)
        gap_payload = json.dumps(
            {
                "original_prompt": "",
                "compacted_gap": True,
                "post_edit_verified": True,
            }
        )
        rc_gw, out_gw, _ = _run_guard_cli(
            eng_p,
            ["handoff-write", "--workspace", str(ws_dir), "--tmp-root", str(tmp_root), "--json-stdin"],
            stdin_text=gap_payload,
        )
        check(rc_gw == 0, f"handoff-write with compacted_gap=true failed: rc={rc_gw}, out={out_gw!r}")
        rc_gr, out_gr, err_gr = _run_guard_cli(
            rev_p, ["handoff-read", "--workspace", str(ws_dir), "--tmp-root", str(tmp_root)]
        )
        gr_j = _parse_cli_json(out_gr, err_gr)
        check(
            rc_gr == 2 and gr_j.get("status") == "INCOMPLETE_INTENT",
            f"Finding #2: handoff-read must return rc=2 INCOMPLETE_INTENT on compacted_gap=true: rc={rc_gr}, j={gr_j}",
        )

        # Rewrite valid ticket, mutate ws/app.py -> STALE_FINGERPRINT
        rc, _, _ = _run_guard_cli(
            eng_p,
            ["handoff-write", "--workspace", str(ws_dir), "--tmp-root", str(tmp_root), "--json-stdin"],
            stdin_text=valid_hw_list,
        )
        check(rc == 0, "handoff-write rewrite before stale check failed")
        (ws_dir / "app.py").write_text("print('v2')\n", encoding="utf-8")
        rc_st, out_st, err_st = _run_guard_cli(
            rev_p, ["handoff-read", "--workspace", str(ws_dir), "--tmp-root", str(tmp_root)]
        )
        check(
            rc_st == 2 and _parse_cli_json(out_st, err_st).get("status") == "STALE_FINGERPRINT",
            f"CLI handoff-read STALE_FINGERPRINT failed: rc={rc_st}, out={out_st!r}",
        )

        # Test handoff-clean --expired-only vs --workspace via real CLI
        exp_ticket = tmp_root / "waa-handoff-deadbeef00000001.json"
        old_epoch = time.time() - 200_000
        exp_ticket.write_text(
            json.dumps({"schema": "waa-handoff/1", "created_at_epoch": old_epoch, "ttl_seconds": 86400}),
            encoding="utf-8",
        )
        os.utime(exp_ticket, (old_epoch, old_epoch))
        rc_exp, out_exp, err_exp = _run_guard_cli(
            eng_p, ["handoff-clean", "--expired-only", "--tmp-root", str(tmp_root)]
        )
        check(
            rc_exp == 0 and not exp_ticket.exists() and ticket_p is not None and ticket_p.exists(),
            f"CLI handoff-clean --expired-only failed: rc={rc_exp}, out={out_exp!r}, err={err_exp!r}",
        )
        rc_hc, out_hc, err_hc = _run_guard_cli(
            eng_p, ["handoff-clean", "--workspace", str(ws_dir), "--tmp-root", str(tmp_root)]
        )
        check(
            rc_hc == 0 and ticket_p is not None and not ticket_p.exists(),
            f"CLI handoff-clean --workspace failed: rc={rc_hc}, out={out_hc!r}, err={err_hc!r}",
        )

        # --- Finding #4: CommonMark Phase 1 stripping (double space, leading space, 4-space indented fence) ---
        bilateral_md = reports_dir / "bilateral_cm.md"
        bilateral_md.write_text(
            "# 共享验收报告\n\n"
            "## 独立验收报告 · 第 1 轮 · 2026-12-23（新会话独立验收）\n\n"
            "围栏内示例：\n"
            "```markdown\n"
            "## 交付与整改记录 · 第 99 轮 · 2026-12-23\n"
            "FENCED_EXAMPLE_KEEP\n"
            "```\n\n"
            "4 空格缩进代码不应开启围栏：\n\n"
            "    ```bash\n"
            "    echo hello\n\n"
            "##  交付与整改记录 · 第 1 轮 · 2026-12-23\n\n"
            "SECRET_DOUBLE_SPACE_XYZ\n\n"
            " ## 交付与整改记录 · 第 2 轮 · 2026-12-23\n\n"
            "SECRET_LEADING_SPACE_XYZ\n\n"
            "## 交付与整改记录 · 第 3 轮 · 2026-12-23\n\n"
            "SECRET_AFTER_INDENTED_CODE_XYZ\n",
            encoding="utf-8",
        )
        rc_p1, out_p1, err_p1 = _run_guard_cli(
            rev_p,
            ["report-read", "--file", str(bilateral_md), "--phase", "1", "--mode", "A", "--workspace", str(ws_dir)],
        )
        p1_j = _parse_cli_json(out_p1, err_p1)
        p1_content = p1_j.get("content", "")
        check(
            rc_p1 == 0
            and "FENCED_EXAMPLE_KEEP" in p1_content
            and "SECRET_DOUBLE_SPACE_XYZ" not in p1_content
            and "SECRET_LEADING_SPACE_XYZ" not in p1_content
            and "SECRET_AFTER_INDENTED_CODE_XYZ" not in p1_content
            and p1_j.get("stripped_delivery_sections") == 3,
            f"Finding #4: CLI report-read Phase 1 CommonMark stripping failed: rc={rc_p1}, j={p1_j}",
        )
        rc_p2, out_p2, err_p2 = _run_guard_cli(
            rev_p,
            ["report-read", "--file", str(bilateral_md), "--phase", "2", "--workspace", str(ws_dir)],
        )
        p2_content = _parse_cli_json(out_p2, err_p2).get("content", "")
        check(
            rc_p2 == 0
            and "SECRET_DOUBLE_SPACE_XYZ" in p2_content
            and "SECRET_LEADING_SPACE_XYZ" in p2_content
            and "SECRET_AFTER_INDENTED_CODE_XYZ" in p2_content,
            f"Finding #4: CLI report-read Phase 2 extraction failed: rc={rc_p2}",
        )

        # --- Finding #3, #5, #10 & --role review-b via real CLI report-append ---
        rep_p = reports_dir / "shared_roundtrip.md"
        # #3 & #10 positive: compliant disclaimers + backticked `可放行` + harmless snake_case token
        compliant_body = (
            "DONE: 修复落盘逻辑，末次改动后实跑验证通过。\n"
            "注意：本记录不构成可放行，也不替代新会话独立验收。\n"
            "施工端禁止自宣 `可放行`。\n"
            "已补齐 token: authentication_flow_validation 边界测试。\n"
        )
        rc, out, err = _run_guard_cli(
            eng_p,
            [
                "report-append",
                "--file", str(rep_p),
                "--role", "engineering",
                "--workspace", str(ws_dir),
                "--session-round", "1",
                "--date", "2026-12-23",
                "--body-stdin",
            ],
            stdin_text=compliant_body,
        )
        check(
            rc == 0 and _parse_cli_json(out, err).get("round") == 1,
            f"Finding #3/#10: engineering compliant disclaimer falsely rejected: rc={rc}, out={out!r}",
        )

        # #3 negative: affirmative self-sign-off claims MUST be rejected
        for bad_claim in ("裁决：可放行", "本轮已完成新会话独立验收"):
            rc, out, err = _run_guard_cli(
                eng_p,
                [
                    "report-append",
                    "--file", str(rep_p),
                    "--role", "engineering",
                    "--workspace", str(ws_dir),
                    "--session-round", "2",
                    "--body-stdin",
                ],
                stdin_text=bad_claim,
            )
            check(
                rc == 2 and _parse_cli_json(out, err).get("status") == "FORBIDDEN_VERDICT_CLAIM",
                f"Finding #3: affirmative claim {bad_claim!r} not rejected: rc={rc}, out={out!r}",
            )

        # #10 negative: Cookie & Basic auth refused in report-append
        for bad_hdr in ("Cookie: sid=supersecretvalue123456", "Authorization: Basic dXNlcjpwYXNzMTIzNDU2"):
            rc, out, err = _run_guard_cli(
                eng_p,
                [
                    "report-append",
                    "--file", str(rep_p),
                    "--role", "engineering",
                    "--workspace", str(ws_dir),
                    "--session-round", "2",
                    "--body-stdin",
                ],
                stdin_text=bad_hdr,
            )
            check(
                rc == 2 and _parse_cli_json(out, err).get("status") == "SECRET_DETECTED",
                f"Finding #10: secret header {bad_hdr!r} not refused in report-append: rc={rc}, out={out!r}",
            )

        # Engineering overwrite refused
        rc, out, err = _run_guard_cli(
            eng_p,
            [
                "report-append",
                "--file", str(rep_p),
                "--role", "engineering",
                "--workspace", str(ws_dir),
                "--session-round", "2",
                "--allow-one-time-overwrite",
                "--body-stdin",
            ],
            stdin_text="Attempt overwrite",
        )
        check(
            rc == 2 and _parse_cli_json(out, err).get("status") == "OVERWRITE_FORBIDDEN_FOR_ENGINEERING",
            f"engineering overwrite not refused: rc={rc}, out={out!r}",
        )

        # review-a r1 -> bilateral single-party overwrite refused -> review-a r2 SHA-256 prefix preserved
        rc, out, err = _run_guard_cli(
            rev_p,
            [
                "report-append",
                "--file", str(rep_p),
                "--role", "review-a",
                "--workspace", str(ws_dir),
                "--session-round", "1",
                "--date", "2026-12-23",
                "--review-mode", "新会话独立验收",
                "--body-stdin",
            ],
            stdin_text="裁决：阻断放行，发现 1 项阻塞。",
        )
        check(rc == 0 and _parse_cli_json(out, err).get("round") == 1, f"CLI review-a r1 failed: rc={rc}, out={out!r}")

        rc, out, err = _run_guard_cli(
            rev_p,
            [
                "report-append",
                "--file", str(rep_p),
                "--role", "review-a",
                "--workspace", str(ws_dir),
                "--session-round", "2",
                "--review-mode", "新会话独立验收",
                "--allow-one-time-overwrite",
                "--body-stdin",
            ],
            stdin_text="Attempt bilateral wipe",
        )
        check(
            rc == 2 and _parse_cli_json(out, err).get("status") == "BILATERAL_OVERWRITE_REFUSED",
            f"CLI bilateral overwrite not refused: rc={rc}, out={out!r}",
        )

        before_r2_bytes = rep_p.read_bytes()
        before_r2_sha = hashlib.sha256(before_r2_bytes).hexdigest()
        rc, out, err = _run_guard_cli(
            rev_p,
            [
                "report-append",
                "--file", str(rep_p),
                "--role", "review-a",
                "--workspace", str(ws_dir),
                "--session-round", "2",
                "--date", "2026-12-23",
                "--review-mode", "新会话独立验收",
                "--body-stdin",
            ],
            stdin_text="裁决：可放行，全部关键项已证实。",
        )
        ra2_j = _parse_cli_json(out, err)
        after_r2_bytes = rep_p.read_bytes()
        check(
            rc == 0
            and ra2_j.get("round") == 2
            and ra2_j.get("prefix_preserved") is True
            and ra2_j.get("readback_verified") is True
            and ra2_j.get("prior_sha256") == before_r2_sha
            and after_r2_bytes[: len(before_r2_bytes)] == before_r2_bytes,
            f"CLI review-a r2 SHA-256 prefix check failed: rc={rc}, j={ra2_j}",
        )

        # --role review-b via real CLI
        rep_b = reports_dir / "cold_audit.md"
        rc, out, err = _run_guard_cli(
            rev_p,
            [
                "report-append",
                "--file", str(rep_b),
                "--role", "review-b",
                "--workspace", str(ws_dir),
                "--session-round", "1",
                "--date", "2026-12-23",
                "--review-mode", "全仓/模块独立体检模式",
                "--body-stdin",
            ],
            stdin_text="裁决：健康，无高危隐患。",
        )
        rb_j = _parse_cli_json(out, err)
        check(
            rc == 0
            and rb_j.get("round") == 1
            and str(rb_j.get("heading", "")).startswith("## 全仓/模块独立体检报告 · 第 1 轮 · "),
            f"CLI report-append --role review-b failed: rc={rc}, j={rb_j}",
        )

        # Finding #5: dangling symlink target refusal in report-append
        redirected_target = reports_dir / "redirected.md"
        dangling_link = reports_dir / "dangling_link.md"
        os.symlink(str(redirected_target), str(dangling_link))
        rc_dl, out_dl, err_dl = _run_guard_cli(
            rev_p,
            [
                "report-append",
                "--file", str(dangling_link),
                "--role", "review-a",
                "--workspace", str(ws_dir),
                "--session-round", "1",
                "--review-mode", "新会话独立验收",
                "--body-stdin",
            ],
            stdin_text="Should not create redirected target",
        )
        check(
            rc_dl == 2
            and _parse_cli_json(out_dl, err_dl).get("status") == "UNSAFE_REPORT_TARGET"
            and not redirected_target.exists(),
            f"Finding #5: dangling symlink refusal failed: rc={rc_dl}, out={out_dl!r}",
        )

        # --- Finding #6: sandbox-init sqlite-only (escape block + -wal/-shm/-journal) & Git full tracked src/build/gen.py ---
        linkdir = ws_dir / "linkdir"
        os.symlink(str(outside_dir), str(linkdir))
        rc_esc, out_esc, _ = _run_guard_cli(
            rev_p,
            [
                "sandbox-init",
                "--workspace", str(ws_dir),
                "--label", "review",
                "--copy-mode", "sqlite-only",
                "--db", "linkdir/secret.sqlite",
                "--tmp-root", str(tmp_root),
            ],
        )
        check(rc_esc == 2, f"Finding #6: sqlite-only symlink ancestor escape not refused: rc={rc_esc}, out={out_esc!r}")
        os.unlink(linkdir)

        rc_sq, out_sq, err_sq = _run_guard_cli(
            rev_p,
            [
                "sandbox-init",
                "--workspace", str(ws_dir),
                "--label", "review",
                "--copy-mode", "sqlite-only",
                "--db", "app.sqlite",
                "--tmp-root", str(tmp_root),
            ],
        )
        sq_j = _parse_cli_json(out_sq, err_sq)
        check(rc_sq == 0 and sq_j.get("ok") is True, f"Finding #6: sqlite-only valid copy failed: rc={rc_sq}, j={sq_j}")
        if sq_j.get("sandbox_workspace"):
            sb_sq_ws = Path(sq_j["sandbox_workspace"])
            for db_part in ("app.sqlite", "app.sqlite-wal", "app.sqlite-shm", "app.sqlite-journal"):
                check((sb_sq_ws / db_part).is_file(), f"Finding #6: sqlite-only missing {db_part}")
            rc_sqc, _, _ = _run_guard_cli(
                rev_p,
                [
                    "sandbox-clean",
                    "--sandbox", sq_j["sandbox_root"],
                    "--workspace", str(ws_dir),
                    "--expect-fp", sq_j["baseline_fingerprint"],
                    "--tmp-root", str(tmp_root),
                ],
            )
            check(rc_sqc == 0 and not Path(sq_j["sandbox_root"]).exists(), f"sqlite-only sandbox-clean failed: rc={rc_sqc}")

        # Isolated mini Git repo: tracked src/build/gen.py MUST be preserved in full sandbox copy!
        git_ws = td_p / "gitws"
        git_ws.mkdir()
        git_env = os.environ.copy()
        git_env["LC_ALL"] = "C"
        subprocess.run(["git", "-C", str(git_ws), "init", "-q"], env=git_env, check=True)
        subprocess.run(["git", "-C", str(git_ws), "config", "user.email", "test@example.com"], env=git_env, check=True)
        subprocess.run(["git", "-C", str(git_ws), "config", "user.name", "Test"], env=git_env, check=True)
        (git_ws / "src" / "build").mkdir(parents=True)
        (git_ws / "src" / "build" / "gen.py").write_text("VALUE = 42\n", encoding="utf-8")
        subprocess.run(["git", "-C", str(git_ws), "add", "-f", "src/build/gen.py"], env=git_env, check=True)
        subprocess.run(["git", "-C", str(git_ws), "commit", "-q", "-m", "init"], env=git_env, check=True)
        (git_ws / "node_modules").mkdir()
        (git_ws / "node_modules" / "ignored.js").write_text("x", encoding="utf-8")

        rc_gf, out_gf, err_gf = _run_guard_cli(
            rev_p,
            ["sandbox-init", "--workspace", str(git_ws), "--label", "review", "--copy-mode", "full", "--tmp-root", str(tmp_root)],
        )
        gf_j = _parse_cli_json(out_gf, err_gf)
        check(rc_gf == 0 and gf_j.get("ok") is True, f"Finding #6: Git full sandbox-init failed: rc={rc_gf}, j={gf_j}")
        if gf_j.get("sandbox_workspace"):
            sb_gf_ws = Path(gf_j["sandbox_workspace"])
            check(
                (sb_gf_ws / "src" / "build" / "gen.py").is_file(),
                "Finding #6: Git full sandbox-init dropped Git-tracked src/build/gen.py",
            )
            check(not (sb_gf_ws / ".git").exists(), "Git full sandbox-init failed to exclude .git")
            check(
                not (sb_gf_ws / "node_modules" / "ignored.js").exists(),
                "Git full sandbox-init failed to exclude untracked node_modules/",
            )
            (git_ws / "src" / "build" / "gen.py").write_text("VALUE = 99\n", encoding="utf-8")
            rc_gfc, out_gfc, err_gfc = _run_guard_cli(
                rev_p,
                [
                    "sandbox-clean",
                    "--sandbox", gf_j["sandbox_root"],
                    "--workspace", str(git_ws),
                    "--expect-fp", gf_j["baseline_fingerprint"],
                    "--tmp-root", str(tmp_root),
                ],
            )
            check(
                rc_gfc == 2
                and _parse_cli_json(out_gfc, err_gfc).get("status") == "WORKSPACE_DRIFT"
                and not Path(gf_j["sandbox_root"]).exists(),
                f"Git sandbox-clean drift detection failed: rc={rc_gfc}, out={out_gfc!r}",
            )

        # --- Finding #7: vault-init under 0o555 ~/.config/waa-engineering (zero target creation) & symlinked ~/.config ---
        home_ro = td_p / "home_ro"
        ro_cfg_dir = home_ro / ".config" / "waa-engineering"
        ro_cfg_dir.mkdir(parents=True)
        ro_target = td_p / "vault_ro_should_not_exist"
        os.chmod(ro_cfg_dir, 0o555)
        try:
            rc_ro, out_ro, err_ro = _run_guard_cli(
                evo_p, ["vault-init", "--target-dir", str(ro_target)], home_dir=home_ro
            )
            ro_j = _parse_cli_json(out_ro, err_ro)
            check(
                rc_ro == 2 and ro_j.get("status") == "VAULT_BLOCKED_EPERM" and not ro_target.exists(),
                f"Finding #7a: 0o555 config dir must refuse VAULT_BLOCKED_EPERM without creating target: rc={rc_ro}, j={ro_j}, exists={ro_target.exists()}",
            )
        finally:
            os.chmod(ro_cfg_dir, 0o755)

        home_sym = td_p / "home_sym"
        home_sym.mkdir()
        ext_cfg = td_p / "ext_cfg"
        ext_cfg.mkdir()
        os.symlink(str(ext_cfg), str(home_sym / ".config"))
        sym_target = td_p / "vault_sym_should_not_exist"
        rc_sy, out_sy, err_sy = _run_guard_cli(
            evo_p, ["vault-init", "--target-dir", str(sym_target)], home_dir=home_sym
        )
        sy_j = _parse_cli_json(out_sy, err_sy)
        check(
            rc_sy == 2 and "SYMLINK" in str(sy_j.get("status", "")) and not sym_target.exists(),
            f"Finding #7b: symlinked ~/.config not refused cleanly: rc={rc_sy}, j={sy_j}, exists={sym_target.exists()}",
        )

        # --- Real CLI vault-init (4 branches + --allow-rebind), vault-capture (--dry-run + #10), vault-status (#8), vault-archive (--recover-only + #11 duplicate --card) ---
        fake_home = td_p / "home1"
        fake_home.mkdir()
        vault1 = td_p / "vault1"
        vault2 = td_p / "vault2"

        rc, out, err = _run_guard_cli(evo_p, ["vault-init", "--target-dir", str(vault1)], home_dir=fake_home)
        vi1 = _parse_cli_json(out, err)
        check(rc == 0 and vi1.get("branch") == "POINTER_ABSENT" and vi1.get("readback_verified") is True, f"CLI vault-init B1 failed: rc={rc}, j={vi1}")

        rc, out, err = _run_guard_cli(evo_p, ["vault-init", "--target-dir", str(vault1)], home_dir=fake_home)
        vi2 = _parse_cli_json(out, err)
        check(rc == 0 and vi2.get("branch") == "SAME_CANONICAL_DIR" and vi2.get("pointer_untouched") is True, f"CLI vault-init B2 failed: rc={rc}, j={vi2}")

        ptr_file = fake_home / ".config" / "waa-engineering" / "loop_root"
        ptr_v1 = ptr_file.read_text(encoding="utf-8")
        rc, out, err = _run_guard_cli(evo_p, ["vault-init", "--target-dir", str(vault2)], home_dir=fake_home)
        check(
            rc == 2
            and _parse_cli_json(out, err).get("status") == "DIFFERENT_CANONICAL_DIR"
            and ptr_file.read_text(encoding="utf-8") == ptr_v1,
            f"CLI vault-init B3 without --allow-rebind failed: rc={rc}, out={out!r}",
        )

        # --allow-rebind switches pointer to vault2, then switches back to vault1
        rc, out, err = _run_guard_cli(
            evo_p, ["vault-init", "--target-dir", str(vault2), "--allow-rebind"], home_dir=fake_home
        )
        check(
            rc == 0 and Path(ptr_file.read_text(encoding="utf-8").strip()).resolve() == vault2.resolve(),
            f"CLI vault-init --allow-rebind to vault2 failed: rc={rc}, out={out!r}",
        )
        rc, _, _ = _run_guard_cli(
            evo_p, ["vault-init", "--target-dir", str(vault1), "--allow-rebind"], home_dir=fake_home
        )
        check(
            rc == 0 and Path(ptr_file.read_text(encoding="utf-8").strip()).resolve() == vault1.resolve(),
            "CLI vault-init --allow-rebind back to vault1 failed",
        )

        # Branch 4 malformed pointer
        fake_home_bad = td_p / "home_bad"
        (fake_home_bad / ".config" / "waa-engineering").mkdir(parents=True)
        bad_ptr = fake_home_bad / ".config" / "waa-engineering" / "loop_root"
        bad_ptr.write_text("line1\nline2\n", encoding="utf-8")
        rc, out, err = _run_guard_cli(evo_p, ["vault-init", "--target-dir", str(vault2)], home_dir=fake_home_bad)
        check(
            rc == 2
            and _parse_cli_json(out, err).get("status") == "INVALID_OR_UNREADABLE"
            and bad_ptr.read_text(encoding="utf-8") == "line1\nline2\n",
            f"CLI vault-init B4 malformed pointer failed: rc={rc}, out={out!r}",
        )

        # Finding #10 + --dry-run: block 13-line unfenced Python function with blank lines; allow snake_case prose
        unfenced_py_dump = (
            "def process_order(items, tax_rate):\n"
            "    total = 0\n"
            "    for item in items:\n"
            "        price = item['price']\n"
            "        qty = item['qty']\n"
            "\n"
            "        subtotal = price * qty\n"
            "        total += subtotal\n"
            "\n"
            "    tax = total * tax_rate\n"
            "    grand_total = total + tax\n"
            "    return round(grand_total, 2)\n"
            "result = process_order([], 0.1)\n"
        )
        card_with_dump = _make_valid_f_card("F-20261223-ab99") + "\n" + unfenced_py_dump
        rc_dr_bad, out_dr_bad, err_dr_bad = _run_guard_cli(
            cap_p,
            ["vault-capture", "--dry-run", "--topic", "code-dump", "--card-stdin"],
            stdin_text=card_with_dump,
            home_dir=fake_home,
        )
        check(
            rc_dr_bad == 2 and _parse_cli_json(out_dr_bad, err_dr_bad).get("status") == "REDACTION_VIOLATION",
            f"Finding #10: vault-capture --dry-run failed to block 13-line unfenced Python function: rc={rc_dr_bad}, out={out_dr_bad!r}",
        )

        rc_dr_ok, out_dr_ok, err_dr_ok = _run_guard_cli(
            cap_p,
            ["vault-capture", "--dry-run", "--topic", "save-bug", "--card-stdin"],
            stdin_text=_make_valid_f_card("F-20261223-ab12", extra_line="涉及 token: authentication_flow_validation。"),
            home_dir=fake_home,
        )
        dr_ok_j = _parse_cli_json(out_dr_ok, err_dr_ok)
        check(
            rc_dr_ok == 0 and dr_ok_j.get("vault_io") is False,
            f"CLI vault-capture --dry-run valid card failed: rc={rc_dr_ok}, j={dr_ok_j}",
        )

        # Live persist via CLI + duplicate 3-segment ID collision
        rc_vc, out_vc, err_vc = _run_guard_cli(
            cap_p,
            ["vault-capture", "--topic", "save-bug", "--card-stdin"],
            stdin_text=_make_valid_f_card("F-20261223-ab12"),
            home_dir=fake_home,
        )
        vc_j = _parse_cli_json(out_vc, err_vc)
        check(rc_vc == 0 and vc_j.get("readback_verified") is True, f"CLI vault-capture live failed: rc={rc_vc}, j={vc_j}")

        rc_dup, out_dup, err_dup = _run_guard_cli(
            cap_p,
            ["vault-capture", "--topic", "other-topic", "--card-stdin"],
            stdin_text=_make_valid_f_card("F-20261223-ab12"),
            home_dir=fake_home,
        )
        check(
            rc_dup == 2 and _parse_cli_json(out_dup, err_dup).get("status") == "DUPLICATE_CARD_ID",
            f"CLI vault-capture duplicate ID collision failed: rc={rc_dup}, out={out_dup!r}",
        )

        # Finding #8: E-* with 6-run Markdown table under 结果与决定, zero-indent YAML list, backtick/compact 结案
        e_dir = vault1 / "03-演进记录"
        (e_dir / "E-20261223-op01-open.md").write_text(
            _make_valid_e_record("E-20261223-op01", [], status="待复核"), encoding="utf-8"
        )
        (e_dir / "E-20261223-op02-open2.md").write_text(
            _make_valid_e_record("E-20261223-op02", [], status="待真实验证"), encoding="utf-8"
        )
        e_close_with_table = (
            "---\n"
            '格式: "演进记录/1"\n'
            '编号: "E-20261223-cl01"\n'
            '日期: "2026-12-23"\n'
            "归结卡片: []\n"
            '对象: "Review"\n'
            '决定: "制作候选"\n'
            '状态: "已验证"\n'
            "---\n\n"
            "# 6 次回放通过并结案两项历史未完结记录\n\n"
            "- 来源：结案 `E-20261223-op01`，同时结案E-20261223-op02。\n"
            "- 事实与反例：已有隔离实测证据；若保护题回退则推翻判断。\n"
            "- 最小处置：保留隔离校验逻辑，不动其他层。\n"
            "- 验证（只填本次适用的一档；免改或仅转交项目填不适用）：新增门槛（6 次）。\n"
            "- 结果与决定：采用生效，新会话独立验收通过，对比表如下：\n"
            "| 题目与预期 | 基线实际结果与证据 | 候选版实际结果与证据 | 差异与复测结果 |\n"
            "|---|---|---|---|\n"
            "| 原题 | 基线漏检 | 候选拦截 | 通过 |\n"
            "| 未见过的相似新题 | 基线漏检 | 候选拦截 | 通过 |\n"
            "| 保护题 | 正常 | 正常 | 零回退 |\n"
        )
        (e_dir / "E-20261223-cl01-close.md").write_text(e_close_with_table, encoding="utf-8")
        (e_dir / "E-20261223-wt01-watch.md").write_text(
            _make_valid_e_record("E-20261223-wt01", [], status="暂缓"), encoding="utf-8"
        )
        e_zero_indent_list = (
            "---\n"
            '格式: "演进记录/1"\n'
            '编号: "E-20261223-in01"\n'
            '日期: "2026-12-23"\n'
            "归结卡片:\n"
            '- "F-20261223-ab12"\n'
            '对象: "项目"\n'
            '决定: "不改"\n'
            '状态: "已归结免改"\n'
            "---\n\n"
            "# 归结卡片零缩进 YAML 列表格式校验\n\n"
            "- 来源：归结本地经验卡。\n"
            "- 事实与反例：单仓问题；复发两次则推翻。\n"
            "- 最小处置：转交项目补测试。\n"
            "- 验证（只填本次适用的一档；免改或仅转交项目填不适用）：不适用。\n"
            "- 结果与决定：预期保持精简，已核对不改。\n"
        )
        (e_dir / "E-20261223-in01-interrupted.md").write_text(e_zero_indent_list, encoding="utf-8")

        rc_vs, out_vs, err_vs = _run_guard_cli(evo_p, ["vault-status"], home_dir=fake_home)
        vs_j = _parse_cli_json(out_vs, err_vs)
        check(
            rc_vs == 0 and vs_j.get("writes_performed") == 0 and vs_j.get("corrupt_e_records") == [],
            f"Finding #8: CLI vault-status rejected valid 6-run table or zero-indent list: rc={rc_vs}, j={vs_j}",
        )
        closed_ids = [item.get("id") for item in vs_j.get("closed_open_e", [])]
        watch_ids = [item.get("id") for item in vs_j.get("watch_deferred_e", [])]
        interrupted_ids = [item.get("id") for item in vs_j.get("interrupted_archiving", [])]
        check(
            "E-20261223-op01" in closed_ids and "E-20261223-op02" in closed_ids,
            f"Finding #8: vault-status failed to close backtick/compact 结案 IDs: {closed_ids}",
        )
        check("E-20261223-wt01" in watch_ids, f"vault-status missed 暂缓 watch record: {watch_ids}")
        check(
            "F-20261223-ab12" in interrupted_ids,
            f"Finding #8: vault-status missed zero-indent YAML list interrupted card: {interrupted_ids}",
        )

        # vault-archive --recover-only via real CLI
        f1_name = vc_j["filename"]
        rc_rec, out_rec, err_rec = _run_guard_cli(
            evo_p,
            ["vault-archive", "--recover-only", "--e-id", "E-20261223-in01", "--card", f1_name],
            home_dir=fake_home,
        )
        check(
            rc_rec == 0
            and not (vault1 / "01-待复盘" / f1_name).exists()
            and (vault1 / "02-已归结" / f1_name).is_file(),
            f"CLI vault-archive --recover-only failed: rc={rc_rec}, out={out_rec!r}, err={err_rec!r}",
        )

        # Finding #11: vault-archive 异内容 halt + duplicate `--card F1 --card F1` cleanly archives once (rc=0)
        rc_vc2, out_vc2, err_vc2 = _run_guard_cli(
            cap_p,
            ["vault-capture", "--topic", "archive-test", "--card-stdin"],
            stdin_text=_make_valid_f_card("F-20261223-cd34"),
            home_dir=fake_home,
        )
        vc2_j = _parse_cli_json(out_vc2, err_vc2)
        check(rc_vc2 == 0, f"Second card capture failed: rc={rc_vc2}, j={vc2_j}")
        f2_name = vc2_j["filename"]
        conflict_dest = vault1 / "02-已归结" / f2_name
        conflict_dest.write_text("DIFFERENT_CONTENT_CONFLICT\n", encoding="utf-8")

        e_arch_name = "E-20261223-ar01-done.md"
        e_arch_text = _make_valid_e_record("E-20261223-ar01", ["F-20261223-cd34"], status="已归结免改")
        rc_col, out_col, err_col = _run_guard_cli(
            evo_p,
            ["vault-archive", "--e-filename", e_arch_name, "--e-stdin", "--card", f2_name],
            stdin_text=e_arch_text,
            home_dir=fake_home,
        )
        check(
            rc_col == 2
            and _parse_cli_json(out_col, err_col).get("status") == "ARCHIVE_CONTENT_COLLISION"
            and (vault1 / "01-待复盘" / f2_name).is_file()
            and not (e_dir / e_arch_name).exists(),
            f"CLI vault-archive 异内容 halt failed: rc={rc_col}, out={out_col!r}",
        )

        os.unlink(conflict_dest)
        rc_dup_va, out_dup_va, err_dup_va = _run_guard_cli(
            evo_p,
            [
                "vault-archive",
                "--e-filename", e_arch_name,
                "--e-stdin",
                "--card", f2_name,
                "--card", f2_name,
            ],
            stdin_text=e_arch_text,
            home_dir=fake_home,
        )
        check(
            rc_dup_va == 0
            and (e_dir / e_arch_name).is_file()
            and not (vault1 / "01-待复盘" / f2_name).exists()
            and (vault1 / "02-已归结" / f2_name).is_file(),
            f"Finding #11: CLI vault-archive duplicate --card failed: rc={rc_dup_va}, out={out_dup_va!r}, err={err_dup_va!r}",
        )

    # Confirm 100% ephemeral /tmp cleanup & zero repo fingerprint drift
    check(td_path_str is not None and not os.path.exists(td_path_str), f"Ephemeral /tmp dir not cleaned: {td_path_str}")
    post_repo_fp = compute_fingerprint(REPO_ROOT)
    check(
        post_repo_fp == pre_repo_fp,
        f"Repo fingerprint drifted during Suite 11: pre={pre_repo_fp!r} != post={post_repo_fp!r}",
    )

    return errors


# ---------------------------------------------------------------------------
# Runner & CLI
# ---------------------------------------------------------------------------


SUITES: Tuple[Tuple[int, str, Callable[[Dict[str, bytes]], List[str]]], ...] = (
    (1, "Repo Inventory, skills/ Boundary & waa_guard.py Byte/AST Audit", suite_1_repo_inventory),
    (2, "Entry Byte Budgets & README.md Exact Metric Parity", suite_2_entry_budgets_and_readme_parity),
    (3, "Frontmatter & Codex openai.yaml Locks", suite_3_frontmatter_and_codex_locks),
    (4, "Markdown Links, Anchors & upstream-sync.md §2.1a Integrity", suite_4_links_anchors_and_index),
    (5, "Frozen Template Byte-for-Byte Parity", suite_5_frozen_template_parity),
    (6, "Third-Party Notices & Upstream Baseline Parity", suite_6_third_party_notices_parity),
    (7, "Dual-Zone doc-vibe-map Hygiene (README.md & docs/使用教程.md)", suite_7_doc_vibe_map_hygiene),
    (8, "Manual-Lock Prompt Prefix & Tutorial Safety", suite_8_manual_prompt_and_tutorial_safety),
    (9, "Cross-Skill Hardened & Option A Contract Parity", suite_9_cross_skill_hardened_contracts),
    (10, "In-Memory Fingerprint & Negative-Control Self-Tests", suite_10_self_tests),
    (11, "waa_guard.py Behavioral, Role-Lock & Isolated /tmp Suite", suite_11_waa_guard_behavioral_and_isolation),
)


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Contract, waa_guard.py behavioral & canonical fingerprint verifier for waa-engineering."
    )
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="Run full in-memory unit & negative-control self-tests plus all 11 live repo suites.",
    )
    parser.add_argument(
        "--fingerprint",
        nargs="?",
        const=str(REPO_ROOT),
        default=None,
        metavar="DIR",
        help="Compute and print the Frozen Canonical Content Version Fingerprint for DIR (default: repo root).",
    )
    parser.add_argument(
        "--exclude-md",
        default=None,
        metavar="RELPATH",
        help="Exclude a single explicitly authorized in-repo/in-workspace .md report from --fingerprint.",
    )
    args = parser.parse_args(argv)

    if args.fingerprint is not None:
        fp = compute_fingerprint(Path(args.fingerprint), exclude_md=args.exclude_md)
        print(fp)
        return 0

    raw_map = collect_repo_files(REPO_ROOT)
    overall_ok = True

    if args.self_test:
        st_errors, st_checks = run_in_memory_self_tests(raw_map)
        if st_errors:
            overall_ok = False
            print(f"[FAIL] Self-Test Suite ({st_checks} in-memory checks, {len(st_errors)} failed)")
            for err in st_errors:
                print(f"  - {err}")
        else:
            print(f"[PASS] Self-Test Suite ({st_checks} in-memory unit & negative-control checks passed)")

    passed_suites = 0
    for num, name, fn in SUITES:
        suite_errors = fn(raw_map)
        if suite_errors:
            overall_ok = False
            print(f"[FAIL] Suite {num:02d}: {name} ({len(suite_errors)} issue(s))")
            for err in suite_errors:
                print(f"  - {err}")
        else:
            passed_suites += 1
            print(f"[PASS] Suite {num:02d}: {name}")

    yaml_mode = "PyYAML + stdlib fallback verified" if _pyyaml is not None else "stdlib YAML parser"
    status_word = "PASS" if overall_ok else "FAIL"
    print(
        f"Summary: {status_word} ({passed_suites}/{len(SUITES)} suites passed, "
        f"{len(raw_map)} repo files checked, {yaml_mode}, zero repo writes & zero /tmp leftovers)"
    )
    return 0 if overall_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
