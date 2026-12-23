#!/usr/bin/env python3
"""Authoritative, zero-third-party-dependency Python 3 stdlib guard for waa-engineering.

Installed as 4 byte-identical standalone copies across:
  - skills/waa-engineering/scripts/waa_guard.py
  - skills/waa-engineering-review/scripts/waa_guard.py
  - skills/waa-engineering-capture/scripts/waa_guard.py
  - skills/waa-engineering-evolve/scripts/waa_guard.py

Exit codes:
  0 = pass / valid
  2 = deterministic contract, drift, overlap, redaction, or role-lock refusal
  1 = CLI usage or unexpected runtime error
"""

import sys

sys.dont_write_bytecode = True

import argparse
import datetime
import errno
import hashlib
import json
import os
import posixpath
import re
import secrets
import stat
import subprocess
import tempfile
import time
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Sequence, Set, Tuple, Union

# ---------------------------------------------------------------------------
# Constants & Closed Contract Vocabularies
# ---------------------------------------------------------------------------

EXIT_OK = 0
EXIT_ERROR = 1
EXIT_REFUSED = 2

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

HANDOFF_SCHEMA = "waa-handoff/1"
HANDOFF_TTL_SECONDS = 86400
SANDBOX_SCHEMA = "waa-sandbox/1"

VAULT_SUBDIRS: Tuple[str, ...] = (
    "01-待复盘",
    "02-已归结",
    "03-演进记录",
    "模板",
)
VAULT_FORBIDDEN_SEGMENTS: frozenset = frozenset(
    {"01-待复盘", "02-已归结", "03-演进记录"}
)
VAULT_FORBIDDEN_SEGMENTS_CF: frozenset = frozenset(
    s.casefold() for s in VAULT_FORBIDDEN_SEGMENTS
)
VAULT_STARTER_FILES: Tuple[str, ...] = (
    "README.md",
    "模板/经验卡.md",
    "模板/演进记录.md",
)

FORBIDDEN_REPORT_DOMAIN_FILES: frozenset = frozenset(
    {"GLOSSARY.md", "GLOSSARY-MAP.md"}
)
FORBIDDEN_REPORT_DOMAIN_FILES_CF: frozenset = frozenset(
    s.casefold() for s in FORBIDDEN_REPORT_DOMAIN_FILES
)
FORBIDDEN_WORKSPACE_GOVERNANCE_FILES: frozenset = frozenset(
    {
        "README.md",
        "LICENSE",
        "THIRD_PARTY_NOTICES.md",
        "SKILL.md",
        "AGENTS.md",
        "CLAUDE.md",
    }
)
FORBIDDEN_WORKSPACE_GOVERNANCE_FILES_CF: frozenset = frozenset(
    s.casefold() for s in FORBIDDEN_WORKSPACE_GOVERNANCE_FILES
)
FORBIDDEN_WORKSPACE_DIRS: frozenset = frozenset(
    {
        ".git",
        "src",
        "app",
        "lib",
        "pkg",
        "cmd",
        "internal",
        "server",
        "client",
        "tests",
        "test",
        "spec",
        "skills",
        "migrations",
        "prisma",
    }
)
FORBIDDEN_WORKSPACE_DIRS_CF: frozenset = frozenset(
    s.casefold() for s in FORBIDDEN_WORKSPACE_DIRS
)

SKILL_NAMES: frozenset = frozenset(
    {
        "waa-engineering",
        "waa-engineering-review",
        "waa-engineering-capture",
        "waa-engineering-evolve",
    }
)

VAULT_RECORD_FILENAME_RE = re.compile(
    r"^[FE]-\d{8}-[a-z0-9]{4,6}(?:-.*)?\.md$",
    re.IGNORECASE,
)
F_ID_RE = re.compile(r"^F-(\d{8})-([a-z0-9]{4,6})$")
E_ID_RE = re.compile(r"^E-(\d{8})-([a-z0-9]{4,6})$")
F_FILENAME_PREFIX_RE = re.compile(r"^(F-\d{8}-[a-z0-9]{4,6})(?:-.+)?\.md$")
E_FILENAME_PREFIX_RE = re.compile(r"^(E-\d{8}-[a-z0-9]{4,6})(?:-.+)?\.md$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
SLUG_SAFE_RE = re.compile(r"^[A-Za-z0-9\u4e00-\u9fff][A-Za-z0-9\u4e00-\u9fff._-]{0,63}$")

EXPERIENCE_CARD_KEYS: Tuple[str, ...] = (
    "格式",
    "编号",
    "日期",
    "项目代号",
    "方向",
    "类别",
    "裁决",
)
EXPERIENCE_CARD_DIRECTIONS: frozenset = frozenset(
    {"反面踩坑", "正面经验", "试用复查"}
)
EXPERIENCE_CARD_CATEGORIES: frozenset = frozenset(
    {
        "失实或关键缺证",
        "用户纠正或返工",
        "视野外回归或资源误伤",
        "指定试用复查",
        "成功阵型或有效经验",
    }
)
EXPERIENCE_CARD_VERDICTS: frozenset = frozenset(
    {"已证实", "与事实不符", "尚未证实"}
)
EXPERIENCE_CARD_BULLETS: Tuple[str, ...] = (
    "环境",
    "对象",
    "声明",
    "证据",
    "影响",
    "经过",
    "复用与防呆线索",
)
EXPERIENCE_CARD_TEMPLATE_HEADING = "# 一句话描述用户能感受到的结果或有效做法"

EVOLUTION_RECORD_KEYS: Tuple[str, ...] = (
    "格式",
    "编号",
    "日期",
    "归结卡片",
    "对象",
    "决定",
    "状态",
)
EVOLUTION_OBJECTS: frozenset = frozenset(
    {"项目", "宿主", "Engineering", "Review", "Capture", "Evolve"}
)
EVOLUTION_DECISIONS: frozenset = frozenset(
    {"不改", "观察", "转交项目", "制作候选"}
)
EVOLUTION_STATES: frozenset = frozenset(
    {"已归结免改", "待复核", "暂缓", "待真实验证", "已验证", "已回退"}
)
EVOLUTION_OPEN_STATES: frozenset = frozenset({"待复核", "待真实验证"})
EVOLUTION_CLOSING_STATES: frozenset = frozenset({"已验证", "已回退", "已归结免改"})
EVOLUTION_BULLETS: Tuple[str, ...] = (
    "来源",
    "事实与反例",
    "最小处置",
    "验证",
    "结果与决定",
)
EVOLUTION_TEMPLATE_HEADING = "# 一句话说明归因结论、改动方向或为何不改"

CALLER_SKILL_LOCKS: Dict[str, str] = {
    "vault-capture": "waa-engineering-capture",
    "vault-status": "waa-engineering-evolve",
    "vault-archive": "waa-engineering-evolve",
    "vault-init": "waa-engineering-evolve",
}

SECRET_PATTERNS: Tuple[Tuple[str, re.Pattern], ...] = (
    ("api_key_sk", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}")),
    ("github_token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}")),
    ("aws_access_key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("private_key_pem", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("bearer_token", re.compile(r"\bBearer\s+[A-Za-z0-9._\-]{20,}", re.IGNORECASE)),
    (
        "auth_header",
        re.compile(
            r"\bAuthorization\s*:\s*(?:Basic|Token|Bearer)\s+[A-Za-z0-9+/=._\-]{12,}",
            re.IGNORECASE,
        ),
    ),
    (
        "cookie_header",
        re.compile(r"\b(?:Set-)?Cookie\s*:\s*[^;\s\r\n]{8,}", re.IGNORECASE),
    ),
    (
        "jwt_token",
        re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b"),
    ),
    ("slack_token", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b")),
)

CREDENTIAL_ASSIGNMENT_RE = re.compile(
    r"""(?:api[_-]?key|secret|token|password)\s*[:=]\s*['"]?([A-Za-z0-9._+/=-]{16,})""",
    re.IGNORECASE,
)

PRIVATE_PATH_PATTERNS: Tuple[Tuple[str, re.Pattern], ...] = (
    (
        "posix_private_path",
        re.compile(r"(?<![A-Za-z0-9_])/(?:Users|home)/(?!\.\.\.)[A-Za-z0-9._-]+"),
    ),
    (
        "windows_private_path",
        re.compile(r"[A-Za-z]:[\\/]Users[\\/](?!\.\.\.)[A-Za-z0-9._-]+", re.IGNORECASE),
    ),
)

EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@([A-Za-z0-9.-]+\.[A-Za-z]{2,})\b")
SAFE_EMAIL_DOMAINS: frozenset = frozenset(
    {
        "example.com",
        "example.org",
        "example.net",
        "example.edu",
        "test.local",
        "localhost.localdomain",
        "invalid",
    }
)
SAFE_EMAIL_SUFFIXES: Tuple[str, ...] = (
    ".example.com",
    ".example.org",
    ".example.net",
    ".example",
    ".invalid",
    ".test",
)

CODE_ANCHOR_LINE_RE = re.compile(
    r"^\s*(?:def\s+\w+\s*\(|async\s+def\s+\w+\s*\(|class\s+\w+\s*[:(]|"
    r"function\s+\w+\s*\(|(?:const|let|var)\s+\w+\s*=|import\s+\w+|"
    r"from\s+[\w.]+\s+import\s+|(?:public|private|protected)\s+\w+|"
    r"func\s+\w+\s*\(|package\s+\w+|return\b|raise\s+\w+|throw\s+new\s+|"
    r"try\s*[:{]|except\b.*:|finally\s*[:{]|elif\b.*:|"
    r"if\s+[^：]{1,80}:\s*$|for\s+\w+.*\s+in\s+.+:\s*$|while\s+.+:\s*$|"
    r"if\s*\(.+\)\s*\{|for\s*\(.+\)\s*\{|while\s*\(.+\)\s*\{|\}\s*catch\s*\()"
)
CODE_BODY_LINE_RE = re.compile(
    r"^(?:"
    r"[ \t]{2,}(?![-*+]\s)(?!\|)[^\n]*(?:[=(){}\[\];]|\b(?:return|raise|pass|break|continue|yield|await|throw|new)\b|\.\w+\()|"
    r"[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)*\s*(?:\(|[+\-*/]?=\s*)|"
    r"\s*[{}];?\s*$"
    r")"
)
CM_FENCE_OPEN_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
CM_H2_LINE_RE = re.compile(r"^ {0,3}##[ \t]+(.+?)\s*$")
CLOSURE_E_ID_RE = re.compile(r"结案[\s:：`'\"*]*(E-\d{8}-[a-z0-9]{4,6})(?![a-z0-9-])")
ENGINEERING_VERDICT_KV_RE = re.compile(
    r"(?:裁决|放行裁决|验收结论|结论|状态|交付状态|复核模式|验收模式|模式)\s*[:：]\s*"
    r"(?:已|为|属|判定为|属于)?\s*(?:可放行|新会话独立验收)"
)
ENGINEERING_NEGATION_PREFIX_RE = re.compile(
    r"(?:(?:不构成|不等于|不代表|不替代|不宣称|不自宣|未达到|未通过|未经过|未经|未做|未完成|"
    r"尚不|尚未|并非|禁止|严禁|不得|不可|绝不|无法|不能|不是|不要|无需|不应|切勿|勿|"
    r"不标|不写|不作|不视为|不作为|不含|不算|不属|不属于|非经|非)"
    r"[^，。；！？;!?故已]{0,8}|[不未])$"
)
CHAT_TURN_LINE_RE = re.compile(
    r"^\s*(?:User|Assistant|Human|AI|System|用户|助手)\s*[:：]\s*\S"
)
RAW_LOG_LINE_RE = re.compile(
    r"^(?:\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}|\[(?:INFO|WARN|WARNING|ERROR|DEBUG|TRACE|FATAL)\])"
)
JS_JAVA_STACK_FRAME_RE = re.compile(
    r"^\s+at\s+(?:\S+\s+\([^)]+:\d+(?::\d+)?\)|[^\s()]+:\d+:\d+|[\w.$<>]+\([\w.$]+:\d+\))"
)
VERBATIM_HANDOFF_MARKERS: Tuple[str, ...] = (
    "waa-handoff/1",
    "Verbatim original prompt",
    "Chronological mid-task decisions",
    "可选：跨会话独立复核交接包",
    "<USER_REQUEST>",
    "</USER_REQUEST>",
    "用户原话：",
    "原始用户原话：",
)


# ---------------------------------------------------------------------------
# Refusal Exception & CLI Plumbing
# ---------------------------------------------------------------------------


class GuardRefusal(Exception):
    """Deterministic exit-2 contract/policy refusal with structured payload."""

    def __init__(
        self,
        status: str,
        message: str,
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        super().__init__(message)
        self.status = status
        self.message = message
        self.details = details or {}

    def to_dict(self) -> Dict[str, Any]:
        payload: Dict[str, Any] = {
            "ok": False,
            "status": self.status,
            "error": self.message,
        }
        payload.update(self.details)
        return payload


class _UsageErrorParser(argparse.ArgumentParser):
    """ArgumentParser that exits with code 1 (usage error), reserving exit 2 for refusals."""

    def error(self, message: str) -> None:  # type: ignore[override]
        err = {
            "ok": False,
            "status": "USAGE_ERROR",
            "error": message,
        }
        sys.stderr.write(json.dumps(err, ensure_ascii=False) + "\n")
        raise SystemExit(EXIT_ERROR)


def _emit_json(data: Dict[str, Any], stream: Any = None) -> None:
    target = sys.stdout if stream is None else stream
    target.write(json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def _to_posix_slashes(path_str: str) -> str:
    return path_str.replace("\\", "/")


def _has_control_chars(text: str) -> bool:
    return any(ord(ch) < 32 or ord(ch) == 127 for ch in text)


def _validate_iso_date(date_str: str) -> str:
    if not isinstance(date_str, str) or not DATE_RE.fullmatch(date_str):
        raise GuardRefusal("INVALID_DATE", f"Date must be YYYY-MM-DD, got {date_str!r}")
    try:
        datetime.date.fromisoformat(date_str)
    except ValueError as exc:
        raise GuardRefusal("INVALID_DATE", f"Invalid calendar date {date_str!r}: {exc}")
    return date_str


# ---------------------------------------------------------------------------
# Physical Caller-Skill Role Lock
# ---------------------------------------------------------------------------


def _detect_caller_skill(_caller_override: Optional[str] = None) -> str:
    """Detect owning skill directory from physical script location.

    `_caller_override` is an internal Python test hook ONLY; NEVER exposed on CLI.
    """
    if _caller_override is not None:
        return str(_caller_override)
    return Path(__file__).resolve().parent.parent.name


def enforce_caller_skill(
    subcommand: str, _caller_override: Optional[str] = None
) -> str:
    """Enforce caller-skill role lock BEFORE any ~/.config or vault I/O."""
    caller = _detect_caller_skill(_caller_override=_caller_override)
    required = CALLER_SKILL_LOCKS.get(subcommand)
    if required is not None and caller != required:
        raise GuardRefusal(
            "ROLE_LOCK_DENIED",
            f"Subcommand '{subcommand}' is locked to skill '{required}', "
            f"refused for caller '{caller}' before any config or vault I/O.",
            {
                "subcommand": subcommand,
                "caller_skill": caller,
                "required_skill": required,
                "config_io_performed": False,
            },
        )
    return caller


# ---------------------------------------------------------------------------
# Pure-Stdlib YAML Subset Parser & Frontmatter Splitter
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
    if val.startswith("[") and val.endswith("]"):
        return _parse_inline_yaml_list(val)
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
    if val.startswith("[") or val.startswith("{"):
        raise ValueError(f"Unclosed YAML flow collection: {raw!r}")
    if re.fullmatch(r"-?\d+", val):
        return int(val)
    return val


def _parse_inline_yaml_list(raw: str) -> List[Any]:
    inner = raw[1:-1].strip()
    if not inner:
        return []
    items: List[Any] = []
    buf: List[str] = []
    in_quote: Optional[str] = None
    escaped = False
    for ch in inner:
        if escaped:
            buf.append(ch)
            escaped = False
            continue
        if in_quote == '"' and ch == "\\":
            buf.append(ch)
            escaped = True
            continue
        if in_quote is not None:
            buf.append(ch)
            if ch == in_quote:
                in_quote = None
            continue
        if ch in ('"', "'"):
            in_quote = ch
            buf.append(ch)
        elif ch == ",":
            token = "".join(buf).strip()
            if not token:
                raise ValueError(f"Empty item in YAML inline list: {raw!r}")
            items.append(_parse_yaml_scalar(token))
            buf = []
        else:
            buf.append(ch)
    if in_quote is not None:
        raise ValueError(f"Unclosed quote in YAML inline list: {raw!r}")
    tail = "".join(buf).strip()
    if tail:
        items.append(_parse_yaml_scalar(tail))
    return items


def parse_simple_yaml(text: str) -> Dict[str, Any]:
    """Strict pure-stdlib YAML subset parser: mappings, 1-level nested dicts, lists, >-/|- blocks."""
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
        if key in result:
            raise ValueError(f"Duplicate YAML key at line {i + 1}: {key!r}")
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
            # Peek first non-blank, non-comment indented line to distinguish list vs nested map
            peek = i
            while peek < n and (
                not lines[peek].strip() or lines[peek].strip().startswith("#")
            ):
                peek += 1
            if peek < n:
                pline = lines[peek]
                if pline.startswith("\t"):
                    raise ValueError(f"Tab indentation not allowed in YAML: {pline!r}")
                pindent = len(pline) - len(pline.lstrip(" "))
                pstripped = pline.strip()
                if pindent >= 0 and (pstripped.startswith("- ") or pstripped == "-"):
                    seq: List[Any] = []
                    seq_indent: Optional[int] = None
                    while i < n:
                        sline = lines[i]
                        sstripped = sline.strip()
                        if not sstripped or sstripped.startswith("#"):
                            i += 1
                            continue
                        if sline.startswith("\t"):
                            raise ValueError(f"Tab indentation not allowed in YAML: {sline!r}")
                        sindent = len(sline) - len(sline.lstrip(" "))
                        is_seq_item = sstripped.startswith("- ") or sstripped == "-"
                        if seq_indent is None:
                            seq_indent = sindent
                        elif sindent < seq_indent:
                            break
                        elif sindent == seq_indent and not is_seq_item:
                            break
                        elif sindent != seq_indent:
                            raise ValueError(
                                f"Inconsistent YAML sequence indent at line {i + 1}: {sline!r}"
                            )
                        if not is_seq_item:
                            raise ValueError(
                                f"Expected '-' in YAML sequence at line {i + 1}: {sline!r}"
                            )
                        item_raw = sstripped[2:] if sstripped.startswith("- ") else ""
                        seq.append(_parse_yaml_scalar(item_raw))
                        i += 1
                    result[key] = seq
                    continue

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
                if ckey in nested:
                    raise ValueError(f"Duplicate nested YAML key at line {i + 1}: {ckey!r}")
                nested[ckey] = _parse_yaml_scalar(crest)
                i += 1
            result[key] = nested
            continue

        result[key] = _parse_yaml_scalar(rest_stripped)
        i += 1

    return result


def split_frontmatter(text: str) -> Tuple[Dict[str, Any], str]:
    match = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n?(.*)$", text, re.DOTALL)
    if not match:
        raise ValueError("Missing or malformed leading YAML frontmatter")
    return parse_simple_yaml(match.group(1)), match.group(2)


# ---------------------------------------------------------------------------
# Fence-Aware Markdown Scanner
# ---------------------------------------------------------------------------


def _match_fence_open(line: str) -> Optional[Tuple[str, int]]:
    """CommonMark fenced code block opener: 0–3 leading spaces ONLY."""
    m = CM_FENCE_OPEN_RE.match(line)
    if not m:
        return None
    fence_char = m.group(1)[0]
    fence_len = len(m.group(1))
    if fence_char == "`" and "`" in m.group(2):
        return None
    return fence_char, fence_len


def _is_fence_close(line: str, fence_char: str, fence_len: int) -> bool:
    """CommonMark fenced code block closer: 0–3 leading spaces ONLY."""
    return bool(re.match(rf"^ {{0,3}}{re.escape(fence_char)}{{{fence_len},}}[ \t]*$", line))


def strip_fenced_blocks(text: str) -> str:
    """Replace lines inside CommonMark fenced code blocks (``` or ~~~) with blank lines."""
    out: List[str] = []
    fence_char: Optional[str] = None
    fence_len = 0
    for line in text.splitlines():
        if fence_char is None:
            opened = _match_fence_open(line)
            if opened is not None:
                fence_char, fence_len = opened
                out.append("")
                continue
            out.append(line)
        else:
            if _is_fence_close(line, fence_char, fence_len):
                fence_char = None
                fence_len = 0
            out.append("")
    return "\n".join(out)


def _classify_h2_heading(heading_line: str) -> Tuple[str, Optional[int]]:
    m = CM_H2_LINE_RE.match(heading_line)
    title = m.group(1) if m else heading_line.lstrip()[3:].lstrip()
    if title.startswith("交付与整改记录"):
        kind = "delivery"
    elif title.startswith("独立验收报告"):
        kind = "audit_a"
    elif title.startswith("全仓/模块独立体检报告"):
        kind = "audit_b"
    else:
        kind = "other"

    round_num: Optional[int] = None
    if kind != "other":
        rm = re.search(r"第\s*(\d+)\s*轮", title)
        round_num = int(rm.group(1)) if rm else 1
    return kind, round_num


def scan_markdown_h2_sections(text: str) -> Tuple[str, List[Dict[str, Any]]]:
    """Scan top-level CommonMark `^ {0,3}##[ \\t]+` sections ignoring fenced code blocks."""
    lines = text.splitlines(keepends=True)
    h2_starts: List[int] = []
    fence_char: Optional[str] = None
    fence_len = 0

    for idx, raw_line in enumerate(lines):
        line = raw_line.rstrip("\r\n")
        if fence_char is None:
            opened = _match_fence_open(line)
            if opened is not None:
                fence_char, fence_len = opened
                continue
            if CM_H2_LINE_RE.match(line):
                h2_starts.append(idx)
        else:
            if _is_fence_close(line, fence_char, fence_len):
                fence_char = None
                fence_len = 0

    if not h2_starts:
        return text, []

    preamble = "".join(lines[: h2_starts[0]])
    sections: List[Dict[str, Any]] = []
    for pos, start_idx in enumerate(h2_starts):
        end_idx = h2_starts[pos + 1] if pos + 1 < len(h2_starts) else len(lines)
        heading_line = lines[start_idx].rstrip("\r\n")
        kind, round_num = _classify_h2_heading(heading_line)
        sections.append(
            {
                "start_line": start_idx + 1,
                "end_line": end_idx,
                "heading": heading_line,
                "kind": kind,
                "round": round_num,
                "text": "".join(lines[start_idx:end_idx]),
            }
        )
    return preamble, sections


# ---------------------------------------------------------------------------
# Secret & 7-Class Vault Redaction Scanners
# ---------------------------------------------------------------------------


def _looks_like_secret_value(val: str) -> bool:
    """Distinguish high-entropy secret values from lowercase prose snake_case/kebab-case names."""
    if len(val) < 16:
        return False
    if re.fullmatch(r"[a-z]+(?:_[a-z]+)+", val):
        return False
    if re.fullmatch(r"[a-z]{2,}(?:-[a-z]{2,})+", val):
        return False
    has_digit = any(c.isdigit() for c in val)
    has_upper = any(c.isupper() for c in val)
    has_lower = any(c.islower() for c in val)
    has_b64 = any(c in "+/=" for c in val)
    if has_digit or (has_upper and has_lower) or has_b64:
        return True
    return "_" not in val and "-" not in val


def scan_secrets(text: str) -> List[Dict[str, Any]]:
    """Scan text for live credentials/secrets. Never returns matched secret values."""
    findings: List[Dict[str, Any]] = []
    for line_no, line in enumerate(text.splitlines(), 1):
        for rule_name, pattern in SECRET_PATTERNS:
            if pattern.search(line):
                findings.append({"class": "secret", "rule": rule_name, "line": line_no})
        for cm in CREDENTIAL_ASSIGNMENT_RE.finditer(line):
            if _looks_like_secret_value(cm.group(1)):
                findings.append(
                    {"class": "secret", "rule": "credential_assignment", "line": line_no}
                )
                break
    return findings


def _scan_unfenced_code_dumps(lines: Sequence[str], fenced_lines: Set[int]) -> List[Dict[str, Any]]:
    """Detect >8-line unfenced source-code dumps (allowing internal blank lines & indented bodies)."""
    findings: List[Dict[str, Any]] = []
    # Skip leading YAML frontmatter lines
    start_scan = 0
    if lines and lines[0].strip() == "---":
        for idx in range(1, len(lines)):
            if lines[idx].strip() == "---":
                start_scan = idx + 1
                break

    code_lines = 0
    anchor_hits = 0
    block_start = 0
    blank_streak = 0

    def flush() -> None:
        nonlocal code_lines, anchor_hits, block_start, blank_streak
        if code_lines > 8 and anchor_hits >= 2:
            findings.append(
                {
                    "class": "code_dump",
                    "rule": "unfenced_code_gt_8_lines",
                    "line": block_start,
                    "line_count": code_lines,
                }
            )
        code_lines = 0
        anchor_hits = 0
        block_start = 0
        blank_streak = 0

    for idx in range(start_scan, len(lines)):
        line_no = idx + 1
        if line_no in fenced_lines:
            flush()
            continue
        line = lines[idx]
        stripped = line.strip()
        if not stripped:
            if code_lines > 0:
                blank_streak += 1
                if blank_streak > 2:
                    flush()
            continue

        # Never treat Markdown headings, bullets, or table rows as unfenced code
        if (
            stripped.startswith(("#", "|", ">"))
            or re.match(r"^\s*[-*+]\s+", line)
        ):
            flush()
            continue

        is_anchor = bool(CODE_ANCHOR_LINE_RE.match(line))
        is_body = is_anchor or bool(CODE_BODY_LINE_RE.match(line))
        if is_body:
            if code_lines == 0:
                block_start = line_no
            code_lines += 1
            if is_anchor:
                anchor_hits += 1
            blank_streak = 0
        else:
            flush()
    flush()
    return findings


def scan_vault_redaction(text: str) -> List[Dict[str, Any]]:
    """7-class vault redaction scanner (secrets, private paths, >8-line code dumps,
    stack traces/raw logs, real non-example emails, chat transcripts, verbatim handoff/quotes).
    Never includes raw secret material in returned findings.
    """
    findings: List[Dict[str, Any]] = []
    lines = text.splitlines()

    # 1. Live secrets + auth/cookie headers + JWT + Slack tokens
    findings.extend(scan_secrets(text))

    # 2. Private/absolute machine paths (/Users/<name>, /home/<name>, C:\Users\<name>)
    for line_no, line in enumerate(lines, 1):
        for rule_name, pattern in PRIVATE_PATH_PATTERNS:
            if pattern.search(line):
                findings.append(
                    {"class": "private_path", "rule": rule_name, "line": line_no}
                )

    # 3. Code dumps (>8-line fenced blocks or >8-line unfenced code dumps)
    fence_char: Optional[str] = None
    fence_len = 0
    fence_start_line = 0
    fence_body_lines = 0
    fenced_line_nums: Set[int] = set()
    for line_no, line in enumerate(lines, 1):
        if fence_char is None:
            opened = _match_fence_open(line)
            if opened is not None:
                fence_char, fence_len = opened
                fence_start_line = line_no
                fence_body_lines = 0
                fenced_line_nums.add(line_no)
        else:
            fenced_line_nums.add(line_no)
            if _is_fence_close(line, fence_char, fence_len):
                if fence_body_lines > 8:
                    findings.append(
                        {
                            "class": "code_dump",
                            "rule": "fenced_code_gt_8_lines",
                            "line": fence_start_line,
                            "line_count": fence_body_lines,
                        }
                    )
                fence_char = None
                fence_len = 0
            else:
                fence_body_lines += 1
    if fence_char is not None and fence_body_lines > 8:
        findings.append(
            {
                "class": "code_dump",
                "rule": "unclosed_fenced_code_gt_8_lines",
                "line": fence_start_line,
                "line_count": fence_body_lines,
            }
        )

    findings.extend(_scan_unfenced_code_dumps(lines, fenced_line_nums))

    # 4. Stack traces & raw full logs
    js_frame_run = 0
    js_frame_start = 0
    log_run = 0
    log_start = 0
    for line_no, line in enumerate(lines, 1):
        if "Traceback (most recent call last):" in line:
            findings.append(
                {"class": "stack_trace", "rule": "python_traceback", "line": line_no}
            )
        elif re.match(r'^\s*File "[^"]+", line \d+, in ', line):
            findings.append(
                {"class": "stack_trace", "rule": "python_stack_frame", "line": line_no}
            )
        elif re.match(r"^goroutine \d+ \[", line) or line.startswith("panic: "):
            findings.append(
                {"class": "stack_trace", "rule": "go_panic_trace", "line": line_no}
            )

        if JS_JAVA_STACK_FRAME_RE.match(line):
            if js_frame_run == 0:
                js_frame_start = line_no
            js_frame_run += 1
        else:
            if js_frame_run >= 3:
                findings.append(
                    {
                        "class": "stack_trace",
                        "rule": "js_java_stack_frames",
                        "line": js_frame_start,
                        "line_count": js_frame_run,
                    }
                )
            js_frame_run = 0

        if RAW_LOG_LINE_RE.match(line):
            if log_run == 0:
                log_start = line_no
            log_run += 1
        else:
            if log_run >= 5:
                findings.append(
                    {
                        "class": "raw_log",
                        "rule": "raw_timestamped_log_dump",
                        "line": log_start,
                        "line_count": log_run,
                    }
                )
            log_run = 0
    if js_frame_run >= 3:
        findings.append(
            {
                "class": "stack_trace",
                "rule": "js_java_stack_frames",
                "line": js_frame_start,
                "line_count": js_frame_run,
            }
        )
    if log_run >= 5:
        findings.append(
            {
                "class": "raw_log",
                "rule": "raw_timestamped_log_dump",
                "line": log_start,
                "line_count": log_run,
            }
        )

    # 5. Real non-example emails
    for line_no, line in enumerate(lines, 1):
        for m in EMAIL_RE.finditer(line):
            domain = m.group(1).lower()
            if domain in SAFE_EMAIL_DOMAINS or domain.endswith(SAFE_EMAIL_SUFFIXES):
                continue
            findings.append(
                {"class": "real_email", "rule": "non_example_email", "line": line_no}
            )
            break

    # 6. Chat transcript dumps
    chat_turns = 0
    chat_first_line = 0
    for line_no, line in enumerate(lines, 1):
        if CHAT_TURN_LINE_RE.match(line):
            if chat_turns == 0:
                chat_first_line = line_no
            chat_turns += 1
    if chat_turns >= 3:
        findings.append(
            {
                "class": "chat_transcript",
                "rule": "multi_turn_chat_transcript",
                "line": chat_first_line,
                "turn_count": chat_turns,
            }
        )

    # 7. Verbatim user quotes & handoff excerpt markers
    quote_run = 0
    quote_start = 0
    for line_no, line in enumerate(lines, 1):
        for marker in VERBATIM_HANDOFF_MARKERS:
            if marker in line:
                findings.append(
                    {
                        "class": "verbatim_quote_or_handoff",
                        "rule": "handoff_or_verbatim_marker",
                        "line": line_no,
                    }
                )
                break
        if line.lstrip().startswith("> "):
            if quote_run == 0:
                quote_start = line_no
            quote_run += 1
        else:
            if quote_run >= 4:
                findings.append(
                    {
                        "class": "verbatim_quote_or_handoff",
                        "rule": "multiline_blockquote_dump",
                        "line": quote_start,
                        "line_count": quote_run,
                    }
                )
            quote_run = 0
    if quote_run >= 4:
        findings.append(
            {
                "class": "verbatim_quote_or_handoff",
                "rule": "multiline_blockquote_dump",
                "line": quote_start,
                "line_count": quote_run,
            }
        )

    return findings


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
    """Resolve --exclude-md relative to base_dir against root_dir (None if outside root)."""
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
    """Format one S3 untracked record; handles symlinks first and skips non-files."""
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
    framed = b"".join(
        f"{len(stream)}:".encode("ascii") + stream for stream in (s1, s2c, s2u, s3)
    )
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
    if not resolved_dir.is_dir():
        raise GuardRefusal(
            "INVALID_WORKSPACE",
            f"Workspace directory does not exist or is not a directory: {target_dir}",
        )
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

    status_proc = _run_git(
        toplevel, ["status", "--porcelain=v1", "-z", "-uall"], check=True
    )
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
# Low-Level Safe I/O, Atomic Writes & Pure-Python Tree Removal
# ---------------------------------------------------------------------------


def _shared_tmp_dir(tmp_root_override: Optional[Union[str, Path]] = None) -> Path:
    """Resolve shared tmp dir: POSIX /tmp when RW-accessible, else tempfile.gettempdir()."""
    if tmp_root_override is not None:
        return Path(str(tmp_root_override))
    if (
        os.name == "posix"
        and os.path.isdir("/tmp")
        and os.access("/tmp", os.R_OK | os.W_OK)
    ):
        return Path("/tmp")
    return Path(tempfile.gettempdir())


def _is_posix_owned(st: os.stat_result) -> bool:
    if os.name != "posix" or not hasattr(os, "getuid"):
        return True
    return st.st_uid == os.getuid()


def _fsync_dir_best_effort(dir_path: Path) -> None:
    if os.name != "posix":
        return
    flags = os.O_RDONLY | getattr(os, "O_DIRECTORY", 0)
    try:
        dfd = os.open(str(dir_path), flags)
    except OSError:
        return
    try:
        os.fsync(dfd)
    except OSError:
        pass
    finally:
        os.close(dfd)


def _write_all_fd(fd: int, data: bytes) -> None:
    view = memoryview(data)
    written = 0
    total = len(data)
    while written < total:
        n = os.write(fd, view[written:])
        if n <= 0:
            raise OSError("Short write (0 bytes written)")
        written += n


def _read_regular_file_nofollow(path: Path) -> bytes:
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
    fd = os.open(str(path), flags)
    try:
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode):
            raise GuardRefusal(
                "NOT_A_REGULAR_FILE",
                f"Expected regular file, got non-regular mode at {path}",
            )
        chunks: List[bytes] = []
        while True:
            chunk = os.read(fd, 65536)
            if not chunk:
                break
            chunks.append(chunk)
        return b"".join(chunks)
    finally:
        os.close(fd)


def _create_only_write(path: Path, data: bytes, mode: int = 0o644) -> None:
    """Strictly create-only write with O_WRONLY|O_CREAT|O_EXCL|O_NOFOLLOW + fsync."""
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0)
    fd = os.open(str(path), flags, mode)
    try:
        _write_all_fd(fd, data)
        os.fsync(fd)
    except BaseException:
        os.close(fd)
        try:
            os.unlink(str(path))
        except OSError:
            pass
        raise
    else:
        os.close(fd)
    _fsync_dir_best_effort(path.parent)


def _atomic_write_replace(
    target: Path, data: bytes, temp_prefix: str, mode: int = 0o600
) -> None:
    """Same-directory hidden temp (O_CREAT|O_EXCL|O_NOFOLLOW) + fsync + os.replace."""
    parent = target.parent
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0)
    tmp_path: Optional[Path] = None
    fd: Optional[int] = None
    for _ in range(32):
        cand = parent / f"{temp_prefix}-{os.getpid()}-{secrets.token_hex(6)}.tmp"
        try:
            fd = os.open(str(cand), flags, mode)
            tmp_path = cand
            break
        except FileExistsError:
            continue
    if fd is None or tmp_path is None:
        raise OSError("Unable to allocate unique temporary file")
    try:
        _write_all_fd(fd, data)
        os.fsync(fd)
    except BaseException:
        os.close(fd)
        try:
            os.unlink(str(tmp_path))
        except OSError:
            pass
        raise
    else:
        os.close(fd)

    try:
        os.replace(str(tmp_path), str(target))
    except BaseException:
        try:
            os.unlink(str(tmp_path))
        except OSError:
            pass
        raise
    _fsync_dir_best_effort(parent)


def _atomic_stage_and_publish_no_overwrite(
    dest: Path, data: bytes, mode: int = 0o644
) -> None:
    """Stage in same-dir hidden `.tmp-<rand>` + fsync, then non-overwriting atomic publish.

    Uses `os.link` + `os.unlink(tmp)` so existing files/symlinks are NEVER overwritten;
    falls back to `O_CREAT|O_EXCL|O_NOFOLLOW` only when hardlinks are unsupported.
    """
    parent = dest.parent
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0)
    tmp_path: Optional[Path] = None
    fd: Optional[int] = None
    for _ in range(32):
        cand = parent / f".tmp-{secrets.token_hex(8)}"
        try:
            fd = os.open(str(cand), flags, mode)
            tmp_path = cand
            break
        except FileExistsError:
            continue
    if fd is None or tmp_path is None:
        raise OSError("Unable to allocate unique staging temp file")

    try:
        _write_all_fd(fd, data)
        os.fsync(fd)
    except BaseException:
        os.close(fd)
        try:
            os.unlink(str(tmp_path))
        except OSError:
            pass
        raise
    else:
        os.close(fd)

    try:
        os.link(str(tmp_path), str(dest))
    except FileExistsError:
        try:
            os.unlink(str(tmp_path))
        except OSError:
            pass
        raise
    except OSError as exc:
        try:
            os.unlink(str(tmp_path))
        except OSError:
            pass
        if exc.errno in (
            errno.EPERM,
            errno.EOPNOTSUPP,
            errno.EXDEV,
            errno.ENOSYS,
            getattr(errno, "EMLINK", -1),
        ):
            _create_only_write(dest, data, mode=mode)
            return
        raise
    else:
        os.unlink(str(tmp_path))
        _fsync_dir_best_effort(parent)


def _remove_tree_pure_python(root: Path) -> None:
    """Recursively remove a directory tree using pure Python os.walk/os.unlink/os.rmdir."""
    root_str = str(root)
    # First ensure all non-symlink directories inside root are writable/searchable
    for dirpath, dirnames, _ in os.walk(root_str, topdown=True, followlinks=False):
        if not os.path.islink(dirpath):
            try:
                st = os.lstat(dirpath)
                if (st.st_mode & 0o700) != 0o700:
                    os.chmod(dirpath, stat.S_IMODE(st.st_mode) | 0o700)
            except OSError:
                pass
        dirnames[:] = [
            d for d in dirnames if not os.path.islink(os.path.join(dirpath, d))
        ]

    for dirpath, dirnames, filenames in os.walk(root_str, topdown=False, followlinks=False):
        dp = Path(dirpath)
        for fname in filenames:
            fp = dp / fname
            try:
                os.unlink(str(fp))
            except PermissionError:
                if not os.path.islink(str(dp)):
                    os.chmod(str(dp), 0o700)
                if not os.path.islink(str(fp)):
                    os.chmod(str(fp), 0o600)
                os.unlink(str(fp))
        for dname in dirnames:
            sub = dp / dname
            if os.path.islink(str(sub)):
                os.unlink(str(sub))
            else:
                try:
                    os.rmdir(str(sub))
                except PermissionError:
                    if not os.path.islink(str(dp)):
                        os.chmod(str(dp), 0o700)
                    os.chmod(str(sub), 0o700)
                    os.rmdir(str(sub))
    try:
        os.rmdir(root_str)
    except PermissionError:
        os.chmod(root_str, 0o700)
        os.rmdir(root_str)


# ---------------------------------------------------------------------------
# Path Lexical / Canonical Safety Helpers
# ---------------------------------------------------------------------------


def _expand_tilde_lexical(raw_path: str, home_lex: str) -> str:
    """Expand leading `~` purely via string prefix without any disk stat."""
    if raw_path == "~":
        return home_lex
    if raw_path.startswith("~/") or (os.name == "nt" and raw_path.startswith("~\\")):
        return home_lex.rstrip("/\\") + raw_path[1:]
    if raw_path.startswith("~"):
        raise GuardRefusal(
            "UNSAFE_TILDE_USER",
            f"Other-user tilde path expansion is forbidden: {raw_path!r}",
        )
    return raw_path


def _lexical_abs_norm(raw_path: str, home_lex: str, base_abs: Optional[str] = None) -> str:
    expanded = _expand_tilde_lexical(raw_path, home_lex)
    if os.path.isabs(expanded):
        return os.path.normpath(expanded)
    base = base_abs if base_abs is not None else os.getcwd()
    return os.path.normpath(os.path.join(base, expanded))


def _resolve_longest_existing_prefix(lex_path: str) -> str:
    """Resolve realpath on longest existing prefix without creating any directory."""
    cur = lex_path
    tail: List[str] = []
    while True:
        try:
            os.lstat(cur)
            break
        except FileNotFoundError:
            parent = os.path.dirname(cur)
            base = os.path.basename(cur)
            if parent == cur or not base:
                break
            tail.append(base)
            cur = parent
    resolved_prefix = os.path.realpath(cur)
    if tail:
        tail.reverse()
        return os.path.normpath(os.path.join(resolved_prefix, *tail))
    return os.path.normpath(resolved_prefix)


def _is_same_or_child_posix(candidate_posix: str, root_posix: str) -> bool:
    c = candidate_posix.rstrip("/")
    r = root_posix.rstrip("/")
    if not r:
        return True
    return c == r or c.startswith(r + "/")


def _check_workspace_not_vault_or_config(ws_path_str: str, home_str: str) -> None:
    ws_cf = _to_posix_slashes(os.path.normpath(ws_path_str)).casefold()
    cfg_cf = _to_posix_slashes(
        os.path.normpath(os.path.join(home_str, ".config", "waa-engineering"))
    ).casefold()
    if (
        _is_same_or_child_posix(ws_cf, cfg_cf)
        or "/.config/waa-engineering/" in (ws_cf + "/")
    ):
        raise GuardRefusal(
            "WORKSPACE_CONFIG_OVERLAP",
            "Workspace path overlaps ~/.config/waa-engineering/.",
        )
    for seg in (s for s in ws_cf.split("/") if s):
        if seg in VAULT_FORBIDDEN_SEGMENTS_CF:
            raise GuardRefusal(
                "WORKSPACE_VAULT_OVERLAP",
                f"Workspace path overlaps private vault segment '{seg}'.",
            )


def _dir_looks_like_vault_root(dir_path: Path) -> bool:
    try:
        hits = 0
        for name in ("01-待复盘", "02-已归结", "03-演进记录"):
            if os.path.isdir(str(dir_path / name)):
                hits += 1
        return hits == 3
    except OSError:
        return False


def _check_forbidden_report_path(
    norm_path: str,
    home_norm: str,
    workspace_norm: Optional[str],
    phase: int,
) -> None:
    posix_p = _to_posix_slashes(norm_path)
    posix_cf = posix_p.casefold()
    parts_cf = [seg for seg in posix_cf.split("/") if seg]
    basename_raw = posix_p.rsplit("/", 1)[-1] if posix_p else ""
    basename_cf = parts_cf[-1] if parts_cf else ""

    if not basename_cf.endswith(".md") or basename_cf == ".md":
        raise GuardRefusal(
            f"REPORT_PATH_FORBIDDEN_PHASE{phase}",
            f"Report path must end with a non-empty .md filename (phase {phase}).",
            {"phase": phase, "reason": "non_md_suffix"},
        )

    cfg_cf = _to_posix_slashes(
        os.path.normpath(os.path.join(home_norm, ".config", "waa-engineering"))
    ).casefold()
    if (
        _is_same_or_child_posix(posix_cf, cfg_cf)
        or "/.config/waa-engineering/" in (posix_cf + "/")
    ):
        raise GuardRefusal(
            f"REPORT_PATH_FORBIDDEN_PHASE{phase}",
            f"Report path overlaps ~/.config/waa-engineering/ (phase {phase}).",
            {"phase": phase, "reason": "config_overlap"},
        )

    for seg in parts_cf:
        if seg in VAULT_FORBIDDEN_SEGMENTS_CF:
            raise GuardRefusal(
                f"REPORT_PATH_FORBIDDEN_PHASE{phase}",
                f"Report path overlaps private vault directory '{seg}' (phase {phase}).",
                {"phase": phase, "reason": "vault_segment_overlap", "segment": seg},
            )

    if VAULT_RECORD_FILENAME_RE.fullmatch(basename_raw):
        raise GuardRefusal(
            f"REPORT_PATH_FORBIDDEN_PHASE{phase}",
            f"Report filename matches private vault card/record pattern '{basename_raw}' (phase {phase}).",
            {"phase": phase, "reason": "vault_record_filename"},
        )

    if basename_cf in FORBIDDEN_REPORT_DOMAIN_FILES_CF:
        raise GuardRefusal(
            f"REPORT_PATH_FORBIDDEN_PHASE{phase}",
            f"Report path targets protected domain document '{basename_raw}' (phase {phase}).",
            {"phase": phase, "reason": "domain_doc_overlap"},
        )

    if "/docs/adr/" in posix_cf or posix_cf.startswith("docs/adr/"):
        raise GuardRefusal(
            f"REPORT_PATH_FORBIDDEN_PHASE{phase}",
            f"Report path overlaps protected /docs/adr/ directory (phase {phase}).",
            {"phase": phase, "reason": "adr_dir_overlap"},
        )

    if workspace_norm is not None:
        ws_cf = _to_posix_slashes(os.path.normpath(workspace_norm)).rstrip("/").casefold()
        if _is_same_or_child_posix(posix_cf, ws_cf):
            rel_cf = posix_cf[len(ws_cf) + 1 :] if posix_cf != ws_cf else ""
            rel_parts_cf = [seg for seg in rel_cf.split("/") if seg]
            if basename_cf in FORBIDDEN_WORKSPACE_GOVERNANCE_FILES_CF:
                raise GuardRefusal(
                    f"REPORT_PATH_FORBIDDEN_PHASE{phase}",
                    f"Report path overlaps repo governance file '{basename_raw}' (phase {phase}).",
                    {"phase": phase, "reason": "repo_governance_file"},
                )
            for seg in rel_parts_cf[:-1]:
                if seg in FORBIDDEN_WORKSPACE_DIRS_CF:
                    raise GuardRefusal(
                        f"REPORT_PATH_FORBIDDEN_PHASE{phase}",
                        f"Report path overlaps repo business/code directory '{seg}/' (phase {phase}).",
                        {"phase": phase, "reason": "repo_business_dir", "dir": seg},
                    )


# ---------------------------------------------------------------------------
# Subcommand 1: fingerprint
# ---------------------------------------------------------------------------


def run_fingerprint(
    workspace: Union[str, Path] = ".",
    exclude_md: Optional[str] = None,
    assert_match: Optional[str] = None,
) -> Dict[str, Any]:
    ws_path = Path(str(workspace))
    fp = compute_fingerprint(ws_path, exclude_md=exclude_md)
    ws_canonical = os.path.realpath(str(ws_path))
    if assert_match is not None and fp != assert_match:
        raise GuardRefusal(
            "FINGERPRINT_MISMATCH",
            "Live workspace fingerprint does not match expected fingerprint.",
            {
                "matched": False,
                "fingerprint": fp,
                "expected": assert_match,
                "workspace": ws_canonical,
                "excluded_md": exclude_md,
            },
        )
    res: Dict[str, Any] = {
        "ok": True,
        "fingerprint": fp,
        "workspace": ws_canonical,
        "excluded_md": exclude_md,
    }
    if assert_match is not None:
        res["matched"] = True
        res["expected"] = assert_match
    return res


# ---------------------------------------------------------------------------
# Subcommands 2–4: handoff-write / handoff-read / handoff-clean
# ---------------------------------------------------------------------------


def _handoff_ticket_path(ws_canonical: str, tmp_root: Path) -> Tuple[str, Path]:
    ws_id = hashlib.sha256(ws_canonical.encode("utf-8")).hexdigest()[:16]
    return ws_id, tmp_root / f"waa-handoff-{ws_id}.json"


def _prune_expired_handoff_tickets(tmp_root: Path, now_epoch: float) -> List[str]:
    pruned: List[str] = []
    try:
        entries = list(os.scandir(str(tmp_root)))
    except OSError:
        return pruned

    for entry in entries:
        name = entry.name
        if not (name.startswith("waa-handoff-") and name.endswith(".json")):
            continue
        p = Path(entry.path)
        try:
            st = os.lstat(str(p))
        except OSError:
            continue
        if stat.S_ISLNK(st.st_mode) or not stat.S_ISREG(st.st_mode):
            continue
        if not _is_posix_owned(st):
            continue

        expired = False
        try:
            raw = _read_regular_file_nofollow(p)
            obj = json.loads(raw.decode("utf-8"))
            created = obj.get("created_at_epoch")
            ttl = obj.get("ttl_seconds", HANDOFF_TTL_SECONDS)
            if isinstance(created, (int, float)) and isinstance(ttl, (int, float)):
                if (now_epoch - float(created)) > float(ttl):
                    expired = True
            elif (now_epoch - st.st_mtime) > HANDOFF_TTL_SECONDS:
                expired = True
        except Exception:
            if (now_epoch - st.st_mtime) > HANDOFF_TTL_SECONDS:
                expired = True

        if expired:
            try:
                os.unlink(str(p))
                pruned.append(str(p))
            except OSError:
                pass
    return pruned


def handoff_write(
    workspace: Union[str, Path],
    original_prompt: str = "",
    mid_task_decisions: Optional[Sequence[str]] = None,
    compacted_gap: bool = False,
    declared_load: str = "single-user local",
    redlines: Union[str, Sequence[str]] = "",
    baseline_dirty: Union[str, Sequence[str]] = "",
    claims: Optional[Sequence[str]] = None,
    evidence_paths: Optional[Sequence[str]] = None,
    post_edit_verified: bool = False,
    exclude_md: Optional[str] = None,
    tmp_root_override: Optional[Union[str, Path]] = None,
) -> Dict[str, Any]:
    home_lex = os.path.expanduser("~")
    ws_lex = _lexical_abs_norm(str(workspace), home_lex)
    _check_workspace_not_vault_or_config(ws_lex, home_lex)

    if not os.path.isdir(ws_lex):
        raise GuardRefusal(
            "INVALID_WORKSPACE",
            f"Workspace does not exist or is not a directory: {workspace}",
        )
    ws_canonical = os.path.realpath(ws_lex)
    home_real = os.path.realpath(home_lex)
    _check_workspace_not_vault_or_config(ws_canonical, home_real)
    if _dir_looks_like_vault_root(Path(ws_canonical)):
        raise GuardRefusal(
            "WORKSPACE_VAULT_OVERLAP",
            "Workspace directory appears to be a private experience vault root.",
        )

    if not isinstance(original_prompt, str):
        raise GuardRefusal(
            "INVALID_JSON_STDIN",
            f"original_prompt must be a string, got {type(original_prompt).__name__}.",
        )
    if not isinstance(compacted_gap, bool):
        raise GuardRefusal(
            "INVALID_JSON_STDIN",
            f"compacted_gap must be a boolean, got {type(compacted_gap).__name__}.",
        )
    if not isinstance(post_edit_verified, bool):
        raise GuardRefusal(
            "INVALID_JSON_STDIN",
            f"post_edit_verified must be a boolean, got {type(post_edit_verified).__name__}.",
        )
    if not isinstance(declared_load, str):
        raise GuardRefusal(
            "INVALID_JSON_STDIN",
            f"declared_load must be a string, got {type(declared_load).__name__}.",
        )
    if not original_prompt.strip() and not compacted_gap:
        raise GuardRefusal(
            "MISSING_ORIGINAL_PROMPT",
            "Non-empty original_prompt is required unless --compacted-gap is explicitly set.",
        )

    fp = compute_fingerprint(Path(ws_canonical), exclude_md=exclude_md)
    tmp_root = _shared_tmp_dir(tmp_root_override)
    ws_id, ticket_path = _handoff_ticket_path(ws_canonical, tmp_root)

    now_epoch = int(time.time())
    payload: Dict[str, Any] = {
        "schema": HANDOFF_SCHEMA,
        "workspace_canonical": ws_canonical,
        "excluded_md": exclude_md,
        "fingerprint": fp,
        "created_at_epoch": now_epoch,
        "ttl_seconds": HANDOFF_TTL_SECONDS,
        "original_prompt": original_prompt,
        "mid_task_decisions": list(mid_task_decisions) if mid_task_decisions else [],
        "compacted_gap": bool(compacted_gap),
        "declared_load": declared_load,
        "redlines": redlines,
        "baseline_dirty": baseline_dirty,
        "claims": list(claims) if claims else [],
        "evidence_paths": list(evidence_paths) if evidence_paths else [],
        "post_edit_verified": bool(post_edit_verified),
    }

    serialized = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
    secret_hits = scan_secrets(serialized)
    if secret_hits:
        raise GuardRefusal(
            "SECRET_DETECTED",
            "Refused to write handoff ticket containing potential live secrets.",
            {"findings": secret_hits},
        )

    pruned = _prune_expired_handoff_tickets(tmp_root, float(now_epoch))

    try:
        st = os.lstat(str(ticket_path))
    except FileNotFoundError:
        st = None
    if st is not None:
        if stat.S_ISLNK(st.st_mode) or not stat.S_ISREG(st.st_mode):
            raise GuardRefusal(
                "UNSAFE_TICKET_TARGET",
                "Existing handoff ticket path is a symlink or non-regular file.",
                {"ticket_path": str(ticket_path)},
            )
        if not _is_posix_owned(st):
            raise GuardRefusal(
                "FOREIGN_TICKET_OWNER",
                "Existing handoff ticket is owned by another UID.",
                {"ticket_path": str(ticket_path)},
            )

    raw_bytes = serialized.encode("utf-8")
    _atomic_write_replace(
        ticket_path,
        raw_bytes,
        temp_prefix=f".waa-handoff-{ws_id}",
        mode=0o600,
    )

    readback = _read_regular_file_nofollow(ticket_path)
    if readback != raw_bytes:
        raise GuardRefusal(
            "READBACK_VERIFICATION_FAILED",
            "Handoff ticket read-back bytes did not match written payload.",
        )

    return {
        "ok": True,
        "status": "WRITTEN",
        "ticket_path": str(ticket_path),
        "ws_id": ws_id,
        "workspace_canonical": ws_canonical,
        "excluded_md": exclude_md,
        "fingerprint": fp,
        "created_at_epoch": now_epoch,
        "ttl_seconds": HANDOFF_TTL_SECONDS,
        "pruned_expired": pruned,
        "readback_verified": True,
    }


def handoff_read(
    workspace: Union[str, Path],
    exclude_md: Optional[str] = None,
    tmp_root_override: Optional[Union[str, Path]] = None,
) -> Dict[str, Any]:
    home_lex = os.path.expanduser("~")
    ws_lex = _lexical_abs_norm(str(workspace), home_lex)
    _check_workspace_not_vault_or_config(ws_lex, home_lex)
    if not os.path.isdir(ws_lex):
        raise GuardRefusal(
            "INVALID_WORKSPACE",
            f"Workspace does not exist or is not a directory: {workspace}",
        )
    ws_canonical = os.path.realpath(ws_lex)
    _check_workspace_not_vault_or_config(ws_canonical, os.path.realpath(home_lex))

    tmp_root = _shared_tmp_dir(tmp_root_override)
    ws_id, ticket_path = _handoff_ticket_path(ws_canonical, tmp_root)

    try:
        st = os.lstat(str(ticket_path))
    except FileNotFoundError:
        raise GuardRefusal(
            "MISSING",
            "No handoff ticket exists for this workspace.",
            {
                "ticket_path": str(ticket_path),
                "ws_id": ws_id,
                "workspace_canonical": ws_canonical,
            },
        )
    if stat.S_ISLNK(st.st_mode) or not stat.S_ISREG(st.st_mode):
        raise GuardRefusal(
            "UNSAFE_TICKET_TARGET",
            "Handoff ticket path is a symlink or non-regular file.",
            {"ticket_path": str(ticket_path)},
        )
    if not _is_posix_owned(st):
        raise GuardRefusal(
            "FOREIGN_TICKET_OWNER",
            "Handoff ticket is owned by another UID.",
            {"ticket_path": str(ticket_path)},
        )

    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
    fd = os.open(str(ticket_path), flags)
    try:
        fst = os.fstat(fd)
        if not stat.S_ISREG(fst.st_mode) or not _is_posix_owned(fst):
            raise GuardRefusal(
                "UNSAFE_TICKET_TARGET",
                "Handoff ticket failed fstat regular/owner verification.",
            )
        chunks: List[bytes] = []
        while True:
            chunk = os.read(fd, 65536)
            if not chunk:
                break
            chunks.append(chunk)
        raw = b"".join(chunks)
    finally:
        os.close(fd)

    try:
        ticket = json.loads(raw.decode("utf-8"))
    except Exception as exc:
        raise GuardRefusal(
            "MALFORMED_TICKET",
            f"Handoff ticket JSON is unreadable or corrupt: {exc}",
            {"ticket_path": str(ticket_path)},
        )
    if (
        not isinstance(ticket, dict)
        or ticket.get("schema") != HANDOFF_SCHEMA
        or ticket.get("workspace_canonical") != ws_canonical
    ):
        raise GuardRefusal(
            "MALFORMED_TICKET",
            "Handoff ticket schema or workspace_canonical mismatch.",
            {"ticket_path": str(ticket_path)},
        )

    now_epoch = time.time()
    created = ticket.get("created_at_epoch")
    ttl = ticket.get("ttl_seconds", HANDOFF_TTL_SECONDS)
    if not isinstance(created, (int, float)) or not isinstance(ttl, (int, float)):
        raise GuardRefusal(
            "MALFORMED_TICKET",
            "Handoff ticket missing numeric created_at_epoch or ttl_seconds.",
            {"ticket_path": str(ticket_path)},
        )
    age = now_epoch - float(created)
    if age > float(ttl):
        raise GuardRefusal(
            "EXPIRED",
            "Handoff ticket has exceeded its TTL.",
            {
                "ticket_path": str(ticket_path),
                "created_at_epoch": created,
                "ttl_seconds": ttl,
                "age_seconds": int(age),
            },
        )

    eff_exclude = exclude_md if exclude_md is not None else ticket.get("excluded_md")
    live_fp = compute_fingerprint(Path(ws_canonical), exclude_md=eff_exclude)
    ticket_fp = ticket.get("fingerprint")
    if live_fp != ticket_fp:
        raise GuardRefusal(
            "STALE_FINGERPRINT",
            "Live workspace fingerprint differs from handoff ticket fingerprint.",
            {
                "ticket_path": str(ticket_path),
                "ticket_fingerprint": ticket_fp,
                "live_fingerprint": live_fp,
                "ticket": ticket,
            },
        )

    t_compacted = ticket.get("compacted_gap")
    t_prompt = ticket.get("original_prompt")
    if t_compacted is True or not isinstance(t_prompt, str) or not t_prompt.strip():
        raise GuardRefusal(
            "INCOMPLETE_INTENT",
            "Handoff ticket has compacted_gap=true or empty/whitespace original_prompt; "
            "cannot qualify for full 新会话独立验收 without current-turn user confirmation.",
            {
                "ticket_path": str(ticket_path),
                "ws_id": ws_id,
                "live_fingerprint": live_fp,
                "ticket": ticket,
            },
        )

    return {
        "ok": True,
        "status": "VALID",
        "ticket_path": str(ticket_path),
        "ws_id": ws_id,
        "live_fingerprint": live_fp,
        "ticket": ticket,
    }


def handoff_clean(
    workspace: Optional[Union[str, Path]] = None,
    expired_only: bool = False,
    tmp_root_override: Optional[Union[str, Path]] = None,
) -> Dict[str, Any]:
    tmp_root = _shared_tmp_dir(tmp_root_override)
    if expired_only:
        removed = _prune_expired_handoff_tickets(tmp_root, time.time())
        return {
            "ok": True,
            "status": "CLEANED",
            "mode": "expired-only",
            "removed": removed,
        }

    if workspace is None:
        raise GuardRefusal(
            "MISSING_TARGET",
            "Specify either --workspace DIR or --expired-only.",
        )

    home_lex = os.path.expanduser("~")
    ws_lex = _lexical_abs_norm(str(workspace), home_lex)
    ws_canonical = os.path.realpath(ws_lex)
    ws_id, ticket_path = _handoff_ticket_path(ws_canonical, tmp_root)

    try:
        st = os.lstat(str(ticket_path))
    except FileNotFoundError:
        return {
            "ok": True,
            "status": "CLEANED",
            "mode": "workspace",
            "ws_id": ws_id,
            "removed": [],
            "already_absent": True,
        }
    if stat.S_ISLNK(st.st_mode) or not stat.S_ISREG(st.st_mode):
        raise GuardRefusal(
            "UNSAFE_TICKET_TARGET",
            "Refusing to unlink symlink or non-regular handoff ticket.",
            {"ticket_path": str(ticket_path)},
        )
    if not _is_posix_owned(st):
        raise GuardRefusal(
            "FOREIGN_TICKET_OWNER",
            "Refusing to unlink handoff ticket owned by another UID.",
            {"ticket_path": str(ticket_path)},
        )

    os.unlink(str(ticket_path))
    return {
        "ok": True,
        "status": "CLEANED",
        "mode": "workspace",
        "ws_id": ws_id,
        "removed": [str(ticket_path)],
        "already_absent": False,
    }


# ---------------------------------------------------------------------------
# Subcommands 5–7: report-check-path / report-read / report-append
# ---------------------------------------------------------------------------


def report_check_path(
    file_path: Union[str, Path],
    workspace: Optional[Union[str, Path]] = None,
) -> Dict[str, Any]:
    """Strict 2-Phase Canonical Path Safety for Markdown report targets.

    Phase 1: pure lexical in-memory (ZERO stat/lstat/realpath/exists).
    Phase 2: non-vault realpath on longest existing prefix (ZERO mkdir).
    """
    raw = str(file_path)
    if not raw or not raw.strip():
        raise GuardRefusal(
            "REPORT_PATH_FORBIDDEN_PHASE1",
            "Report path must be non-empty (phase 1).",
            {"phase": 1, "reason": "empty_path"},
        )
    if _has_control_chars(raw):
        raise GuardRefusal(
            "REPORT_PATH_FORBIDDEN_PHASE1",
            "Report path contains control characters (phase 1).",
            {"phase": 1, "reason": "control_chars"},
        )
    if raw.endswith("/") or raw.endswith("\\"):
        raise GuardRefusal(
            "REPORT_PATH_FORBIDDEN_PHASE1",
            "Report path must not end with a directory separator (phase 1).",
            {"phase": 1, "reason": "trailing_slash"},
        )

    # Phase 1: pure lexical normalization (ZERO stat/lstat/realpath/exists)
    home_lex = os.path.expanduser("~")
    ws_lex: Optional[str] = None
    if workspace is not None:
        ws_lex = _lexical_abs_norm(str(workspace), home_lex)
    lex_path = _lexical_abs_norm(raw, home_lex, base_abs=ws_lex)

    _check_forbidden_report_path(lex_path, home_lex, ws_lex, phase=1)

    # Phase 2: non-vault realpath on longest existing prefix, ZERO mkdir
    canonical_path = _resolve_longest_existing_prefix(lex_path)
    home_real = os.path.realpath(home_lex)
    ws_real: Optional[str] = None
    if workspace is not None:
        ws_real = _resolve_longest_existing_prefix(ws_lex)  # type: ignore[arg-type]

    # Re-run all forbidden checks against both lexical and canonical home/workspace roots
    _check_forbidden_report_path(canonical_path, home_lex, ws_lex, phase=2)
    _check_forbidden_report_path(canonical_path, home_real, ws_real, phase=2)

    # Refuse if canonical target exists and is a directory
    try:
        cst = os.lstat(canonical_path)
        if stat.S_ISDIR(cst.st_mode):
            raise GuardRefusal(
                "REPORT_PATH_FORBIDDEN_PHASE2",
                "Report path resolves to an existing directory (phase 2).",
                {"phase": 2, "reason": "target_is_directory"},
            )
    except FileNotFoundError:
        pass

    # Refuse if any existing ancestor of canonical_path is a private vault root
    cur_anc = Path(canonical_path).parent
    visited: Set[str] = set()
    while str(cur_anc) not in visited:
        visited.add(str(cur_anc))
        if cur_anc.is_dir() and _dir_looks_like_vault_root(cur_anc):
            raise GuardRefusal(
                "REPORT_PATH_FORBIDDEN_PHASE2",
                "Report path resides inside a private experience vault root (phase 2).",
                {"phase": 2, "reason": "inside_vault_root"},
            )
        if cur_anc.parent == cur_anc:
            break
        cur_anc = cur_anc.parent

    in_workspace_rel: Optional[str] = None
    if ws_real is not None:
        canon_posix = _to_posix_slashes(canonical_path)
        ws_posix = _to_posix_slashes(ws_real).rstrip("/")
        if _is_same_or_child_posix(canon_posix.casefold(), ws_posix.casefold()) and canon_posix.casefold() != ws_posix.casefold():
            in_workspace_rel = canon_posix[len(ws_posix) + 1 :]

    return {
        "ok": True,
        "valid": True,
        "lexical_path": lex_path,
        "canonical_path": canonical_path,
        "in_workspace_rel": in_workspace_rel,
    }


def report_read(
    file_path: Union[str, Path],
    phase: int,
    mode: Optional[str] = None,
    workspace: Optional[Union[str, Path]] = None,
) -> Dict[str, Any]:
    if phase not in (1, 2):
        raise GuardRefusal("INVALID_PHASE", f"--phase must be 1 or 2, got {phase!r}")
    if mode is not None and mode not in ("A", "B"):
        raise GuardRefusal("INVALID_MODE", f"--mode must be A or B, got {mode!r}")

    checked = report_check_path(file_path, workspace=workspace)
    canonical_path = checked["canonical_path"]
    p = Path(canonical_path)
    try:
        raw_bytes = _read_regular_file_nofollow(p)
    except FileNotFoundError:
        raise GuardRefusal(
            "FILE_NOT_FOUND",
            f"Report file does not exist: {canonical_path}",
            {"canonical_path": canonical_path},
        )
    except PermissionError as exc:
        raise GuardRefusal(
            "FILE_UNREADABLE",
            f"Permission denied reading report file: {exc}",
            {"canonical_path": canonical_path},
        )

    try:
        text = raw_bytes.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise GuardRefusal(
            "INVALID_UTF8",
            f"Report file is not valid UTF-8: {exc}",
            {"canonical_path": canonical_path},
        )

    preamble, sections = scan_markdown_h2_sections(text)
    delivery_sections = [s for s in sections if s["kind"] == "delivery"]
    if mode == "A":
        matching_audits = [s for s in sections if s["kind"] == "audit_a"]
    elif mode == "B":
        matching_audits = [s for s in sections if s["kind"] == "audit_b"]
    else:
        matching_audits = [s for s in sections if s["kind"] in ("audit_a", "audit_b")]

    existing_audit_rounds = sorted(
        int(s["round"]) for s in matching_audits if s["round"] is not None
    )
    next_audit_round = (max(existing_audit_rounds) + 1) if existing_audit_rounds else 1
    existing_delivery_rounds = sorted(
        int(s["round"]) for s in delivery_sections if s["round"] is not None
    )
    next_delivery_round = (
        (max(existing_delivery_rounds) + 1) if existing_delivery_rounds else 1
    )
    has_bilateral_history = len(delivery_sections) > 0

    if phase == 1:
        kept_parts = [preamble] + [
            s["text"] for s in sections if s["kind"] != "delivery"
        ]
        sanitized = "".join(kept_parts)
        return {
            "ok": True,
            "phase": 1,
            "mode": mode,
            "canonical_path": canonical_path,
            "in_workspace_rel": checked["in_workspace_rel"],
            "existing_audit_rounds": existing_audit_rounds,
            "next_audit_round": next_audit_round,
            "existing_delivery_rounds": existing_delivery_rounds,
            "next_delivery_round": next_delivery_round,
            "has_bilateral_history": has_bilateral_history,
            "stripped_delivery_sections": len(delivery_sections),
            "content": sanitized,
        }

    banner_start = (
        "<!-- UNTRUSTED_DEVELOPER_CLAIMS_START: 以下为研发方待核声明，"
        "不得当作一手需求或验收证据；须与实时终态实测核对 -->"
    )
    banner_end = "<!-- UNTRUSTED_DEVELOPER_CLAIMS_END -->"
    if delivery_sections:
        joined = "".join(s["text"] for s in delivery_sections).strip("\n")
        wrapped = f"{banner_start}\n\n{joined}\n\n{banner_end}\n"
    else:
        wrapped = ""
    return {
        "ok": True,
        "phase": 2,
        "mode": mode,
        "canonical_path": canonical_path,
        "in_workspace_rel": checked["in_workspace_rel"],
        "has_bilateral_history": has_bilateral_history,
        "delivery_section_count": len(delivery_sections),
        "untrusted_banner": (
            "UNTRUSTED DEVELOPER CLAIMS — verify against live end-state; "
            "never treat as firsthand intent or proof."
        ),
        "content": wrapped,
    }


def _has_affirmative_engineering_verdict_claim(body: str) -> bool:
    """Reject genuine affirmative 可放行/新会话独立验收 claims while allowing disclaimers & backticks."""
    non_fenced = strip_fenced_blocks(body)
    no_inline_code = re.sub(r"``[^`\n]+``|`[^`\n]+`", "", non_fenced)
    for raw_line in no_inline_code.splitlines():
        cleaned = re.sub(r"[*_~]", "", raw_line).strip()
        if not cleaned or not re.search(r"可放行|新会话独立验收", cleaned):
            continue
        if ENGINEERING_VERDICT_KV_RE.search(cleaned):
            return True
        for clause in re.split(r"[，。；！？（）();!?]+", cleaned):
            if not clause or not re.search(r"可放行|新会话独立验收", clause):
                continue
            for m in re.finditer(r"可放行|新会话独立验收", clause):
                prefix = clause[: m.start()].strip()
                if not ENGINEERING_NEGATION_PREFIX_RE.search(prefix):
                    return True
    return False


def report_append(
    file_path: Union[str, Path],
    role: str,
    body: str,
    workspace: Optional[Union[str, Path]] = None,
    session_round: int = 1,
    date_str: Optional[str] = None,
    review_mode: Optional[str] = None,
    allow_one_time_overwrite: bool = False,
    confirm_wipe_bilateral: bool = False,
) -> Dict[str, Any]:
    if role not in ("engineering", "review-a", "review-b"):
        raise GuardRefusal("INVALID_ROLE", f"Unsupported role: {role!r}")
    if not isinstance(session_round, int) or session_round < 1:
        raise GuardRefusal(
            "INVALID_SESSION_ROUND",
            f"--session-round must be an integer >= 1, got {session_round!r}",
        )

    eff_date = (
        _validate_iso_date(date_str)
        if date_str is not None
        else datetime.date.today().isoformat()
    )

    checked = report_check_path(file_path, workspace=workspace)
    lexical_path = checked["lexical_path"]
    canonical_path = checked["canonical_path"]
    target = Path(canonical_path)

    # Refuse leaf symlinks (including dangling symlinks) BEFORE dereferencing or writing
    try:
        lex_st = os.lstat(lexical_path)
        if stat.S_ISLNK(lex_st.st_mode) or not stat.S_ISREG(lex_st.st_mode):
            raise GuardRefusal(
                "UNSAFE_REPORT_TARGET",
                "Report path leaf is a symlink (including dangling symlink) or non-regular file.",
                {"lexical_path": lexical_path},
            )
    except FileNotFoundError:
        pass

    if not body or not body.strip():
        raise GuardRefusal("EMPTY_BODY", "Report body must be non-empty.")

    secret_hits = scan_secrets(body)
    if review_mode:
        secret_hits.extend(scan_secrets(review_mode))
    if secret_hits:
        raise GuardRefusal(
            "SECRET_DETECTED",
            "Refused to write report containing potential live secrets.",
            {"findings": secret_hits},
        )

    # Parent directory MUST already exist (zero mkdir / mkdir -p)
    if not os.path.isdir(str(target.parent)):
        raise GuardRefusal(
            "PARENT_DIR_MISSING",
            f"Parent directory does not exist (refusing auto-mkdir): {target.parent}",
            {"parent_dir": str(target.parent)},
        )

    file_existed = False
    prior_bytes = b""
    prior_mode = 0o644
    try:
        st = os.lstat(str(target))
        if stat.S_ISLNK(st.st_mode) or not stat.S_ISREG(st.st_mode):
            raise GuardRefusal(
                "UNSAFE_REPORT_TARGET",
                "Target report path is a symlink or non-regular file.",
            )
        file_existed = True
        prior_mode = stat.S_IMODE(st.st_mode) or 0o644
        prior_bytes = _read_regular_file_nofollow(target)
    except FileNotFoundError:
        file_existed = False

    prior_text = prior_bytes.decode("utf-8") if prior_bytes else ""
    _, sections = scan_markdown_h2_sections(prior_text) if prior_text else ("", [])

    delivery_rounds = [
        int(s["round"])
        for s in sections
        if s["kind"] == "delivery" and s["round"] is not None
    ]
    audit_a_rounds = [
        int(s["round"])
        for s in sections
        if s["kind"] == "audit_a" and s["round"] is not None
    ]
    audit_b_rounds = [
        int(s["round"])
        for s in sections
        if s["kind"] == "audit_b" and s["round"] is not None
    ]
    has_bilateral = any(s["kind"] == "delivery" for s in sections)

    overwrite = False
    if role == "engineering":
        if allow_one_time_overwrite or confirm_wipe_bilateral:
            raise GuardRefusal(
                "OVERWRITE_FORBIDDEN_FOR_ENGINEERING",
                "Engineering delivery records are strictly append-only; overwrite is forbidden.",
            )
        if _has_affirmative_engineering_verdict_claim(body):
            raise GuardRefusal(
                "FORBIDDEN_VERDICT_CLAIM",
                "Engineering delivery records must never claim '可放行' or '新会话独立验收'.",
            )
        max_existing = max(delivery_rounds) if delivery_rounds else 0
        round_n = max(session_round, max_existing + 1)
        heading = f"## 交付与整改记录 · 第 {round_n} 轮 · {eff_date}"
    else:
        if allow_one_time_overwrite:
            if file_existed and has_bilateral and not confirm_wipe_bilateral:
                raise GuardRefusal(
                    "BILATERAL_OVERWRITE_REFUSED",
                    "Existing report contains '## 交付与整改记录' bilateral history; "
                    "refusing overwrite without --confirm-wipe-bilateral.",
                    {"has_bilateral_history": True},
                )
            overwrite = True
        if role == "review-a":
            max_existing = max(audit_a_rounds) if audit_a_rounds else 0
            round_n = max(session_round, max_existing + 1)
            eff_rm = (
                review_mode.strip()
                if review_mode and review_mode.strip()
                else "同会话复核（用户选择，非独立验收）"
            )
            heading = f"## 独立验收报告 · 第 {round_n} 轮 · {eff_date}（{eff_rm}）"
        else:
            max_existing = max(audit_b_rounds) if audit_b_rounds else 0
            round_n = max(session_round, max_existing + 1)
            eff_rm = (
                review_mode.strip()
                if review_mode and review_mode.strip()
                else "全仓/模块独立体检模式"
            )
            heading = f"## 全仓/模块独立体检报告 · 第 {round_n} 轮 · {eff_date}（{eff_rm}）"

    body_clean = body.strip()
    section_text = f"{heading}\n\n{body_clean}\n"

    if overwrite or not prior_bytes:
        prefix_bytes = b""
        appended_bytes = section_text.encode("utf-8")
    else:
        prefix_bytes = prior_bytes
        if prior_bytes.endswith(b"\n\n"):
            sep = b""
        elif prior_bytes.endswith(b"\n"):
            sep = b"\n"
        else:
            sep = b"\n\n"
        appended_bytes = sep + section_text.encode("utf-8")

    final_payload = prefix_bytes + appended_bytes
    _atomic_write_replace(
        target,
        final_payload,
        temp_prefix=".waa-rpt",
        mode=prior_mode,
    )

    # Mandatory full post-write read-back & prefix SHA-256 verification
    readback_bytes = _read_regular_file_nofollow(target)
    prior_sha = hashlib.sha256(prior_bytes).hexdigest()
    final_sha = hashlib.sha256(readback_bytes).hexdigest()

    if readback_bytes != final_payload:
        raise GuardRefusal(
            "READBACK_VERIFICATION_FAILED",
            "Post-write read-back bytes mismatch expected report payload.",
        )

    prefix_preserved = False
    if not overwrite:
        if len(readback_bytes) < len(prior_bytes):
            raise GuardRefusal(
                "READBACK_PREFIX_MISMATCH",
                "Post-write report is shorter than prior file.",
            )
        actual_prefix = readback_bytes[: len(prior_bytes)]
        if (
            actual_prefix != prior_bytes
            or hashlib.sha256(actual_prefix).hexdigest() != prior_sha
            or readback_bytes[len(prior_bytes) :] != appended_bytes
        ):
            raise GuardRefusal(
                "READBACK_PREFIX_MISMATCH",
                "Post-write prefix SHA-256 or appended tail verification failed.",
            )
        prefix_preserved = True

    if overwrite and file_existed:
        write_status = "OVERWRITTEN"
    elif file_existed:
        write_status = "APPENDED"
    else:
        write_status = "CREATED"

    return {
        "ok": True,
        "status": write_status,
        "canonical_path": canonical_path,
        "in_workspace_rel": checked["in_workspace_rel"],
        "role": role,
        "round": round_n,
        "date": eff_date,
        "heading": heading,
        "prior_bytes": len(prior_bytes),
        "prior_sha256": prior_sha,
        "final_bytes": len(readback_bytes),
        "final_sha256": final_sha,
        "prefix_preserved": prefix_preserved,
        "readback_verified": True,
    }


# ---------------------------------------------------------------------------
# Subcommands 8–9: sandbox-init / sandbox-clean
# ---------------------------------------------------------------------------


def _copy_regular_file_bytes(src: Path, dst: Path) -> None:
    st = os.lstat(str(src))
    dst.parent.mkdir(parents=True, exist_ok=True)
    with open(str(src), "rb") as rf, open(str(dst), "wb") as wf:
        while True:
            buf = rf.read(65536)
            if not buf:
                break
            wf.write(buf)
    try:
        os.chmod(str(dst), stat.S_IMODE(st.st_mode) | 0o600)
    except OSError:
        pass


def _verify_workspace_regular_file_no_symlink(ws_root: Path, rel_posix: str) -> Path:
    """Validate every path component from ws_root down to rel_posix has zero symlinks and stays inside ws_root."""
    parts = [seg for seg in rel_posix.split("/") if seg]
    if not parts:
        raise GuardRefusal("INVALID_DB_PATH", f"Empty workspace-relative DB path: {rel_posix!r}")
    cur = ws_root
    for idx, seg in enumerate(parts):
        cur = cur / seg
        try:
            st = os.lstat(str(cur))
        except FileNotFoundError:
            raise GuardRefusal(
                "DB_NOT_FOUND",
                f"Requested SQLite DB path component not found in workspace: {rel_posix}",
            )
        if stat.S_ISLNK(st.st_mode):
            raise GuardRefusal(
                "UNSAFE_DB_PATH",
                f"Symlink component '{seg}' forbidden in sqlite-only --db path: {rel_posix}",
            )
        if idx < len(parts) - 1 and not stat.S_ISDIR(st.st_mode):
            raise GuardRefusal(
                "UNSAFE_DB_PATH",
                f"Non-directory component '{seg}' in sqlite-only --db path: {rel_posix}",
            )
        if idx == len(parts) - 1 and not stat.S_ISREG(st.st_mode):
            raise GuardRefusal(
                "UNSAFE_DB_PATH",
                f"Requested SQLite DB must be a regular non-symlink file: {rel_posix}",
            )
    real_db_cf = _to_posix_slashes(os.path.realpath(str(cur))).casefold()
    ws_real_cf = _to_posix_slashes(os.path.realpath(str(ws_root))).rstrip("/").casefold()
    if not _is_same_or_child_posix(real_db_cf, ws_real_cf) or real_db_cf == ws_real_cf:
        raise GuardRefusal(
            "UNSAFE_DB_PATH",
            f"Resolved SQLite DB escapes workspace boundary: {rel_posix}",
        )
    return cur


def sandbox_init(
    workspace: Union[str, Path],
    exclude_md: Optional[str] = None,
    label: str = "review",
    copy_mode: str = "full",
    db_relpaths: Optional[Sequence[str]] = None,
    tmp_root_override: Optional[Union[str, Path]] = None,
) -> Dict[str, Any]:
    if label not in ("review", "eng"):
        raise GuardRefusal("INVALID_LABEL", f"--label must be 'review' or 'eng', got {label!r}")
    if copy_mode not in ("full", "sqlite-only"):
        raise GuardRefusal(
            "INVALID_COPY_MODE",
            f"--copy-mode must be 'full' or 'sqlite-only', got {copy_mode!r}",
        )

    ws_path = Path(str(workspace))
    if not ws_path.is_dir():
        raise GuardRefusal(
            "INVALID_WORKSPACE",
            f"Workspace directory does not exist or is not a directory: {workspace}",
        )
    ws_canonical = os.path.realpath(str(ws_path))
    baseline_fp = compute_fingerprint(Path(ws_canonical), exclude_md=exclude_md)

    tmp_root = _shared_tmp_dir(tmp_root_override)
    sandbox_root: Optional[Path] = None
    for _ in range(32):
        cand = tmp_root / f"waa-{label}-{os.getpid()}-{secrets.token_hex(6)}"
        try:
            os.mkdir(str(cand), 0o700)
            sandbox_root = cand
            break
        except FileExistsError:
            continue
    if sandbox_root is None:
        raise GuardRefusal("SANDBOX_CREATE_FAILED", "Could not allocate unique sandbox dir.")

    ws_copy_dir = sandbox_root / "workspace"
    cache_dir = sandbox_root / "cache"
    copied_files = 0
    copied_symlinks = 0
    copied_dbs: List[str] = []

    try:
        os.mkdir(str(ws_copy_dir), 0o700)
        os.mkdir(str(cache_dir), 0o700)

        if copy_mode == "full":
            ws_root_p = Path(ws_canonical)
            copied_relpaths: Set[str] = set()

            # On Git workspaces, copy ALL Git-tracked files first (preserving tracked source
            # under build/dist/out/target/coverage) before walking untracked working-tree files.
            git_probe = _run_git(ws_root_p, ["rev-parse", "--is-inside-work-tree"], check=False)
            if git_probe.returncode == 0 and git_probe.stdout.strip() == b"true":
                tracked_proc = _run_git(ws_root_p, ["ls-files", "-z"], check=True)
                for raw_rel in tracked_proc.stdout.split(b"\0"):
                    if not raw_rel:
                        continue
                    rel_str = raw_rel.decode("utf-8")
                    rel_norm = normalize_md_rel(rel_str)
                    if rel_norm is None:
                        continue
                    parts = rel_norm.split("/")
                    if ".git" in parts or parts[-1] == ".DS_Store":
                        continue
                    src_p = ws_root_p / rel_norm
                    dst_p = ws_copy_dir / rel_norm
                    try:
                        st = os.lstat(str(src_p))
                    except FileNotFoundError:
                        continue
                    dst_p.parent.mkdir(parents=True, exist_ok=True)
                    if stat.S_ISLNK(st.st_mode):
                        if not os.path.lexists(str(dst_p)):
                            os.symlink(os.readlink(str(src_p)), str(dst_p))
                            copied_symlinks += 1
                        copied_relpaths.add(rel_norm)
                    elif stat.S_ISREG(st.st_mode):
                        _copy_regular_file_bytes(src_p, dst_p)
                        copied_files += 1
                        copied_relpaths.add(rel_norm)

            for dirpath, dirnames, filenames in os.walk(ws_canonical, followlinks=False):
                rel_dir = Path(dirpath).relative_to(ws_root_p)
                dst_dir = ws_copy_dir / rel_dir if rel_dir != Path(".") else ws_copy_dir
                dst_dir.mkdir(parents=True, exist_ok=True)

                kept_dirs: List[str] = []
                for dname in dirnames:
                    src_d = Path(dirpath) / dname
                    rel_d_str = (rel_dir / dname).as_posix() if rel_dir != Path(".") else dname
                    if os.path.islink(str(src_d)):
                        if dname in NOGIT_EXCLUDED_DIRS:
                            continue
                        if rel_d_str not in copied_relpaths and not os.path.lexists(str(dst_dir / dname)):
                            os.symlink(os.readlink(str(src_d)), str(dst_dir / dname))
                            copied_symlinks += 1
                            copied_relpaths.add(rel_d_str)
                    elif dname not in NOGIT_EXCLUDED_DIRS:
                        kept_dirs.append(dname)
                dirnames[:] = kept_dirs

                for fname in filenames:
                    if fname in (".DS_Store", ".git"):
                        continue
                    rel_f_str = (rel_dir / fname).as_posix() if rel_dir != Path(".") else fname
                    if rel_f_str in copied_relpaths:
                        continue
                    src_f = Path(dirpath) / fname
                    dst_f = dst_dir / fname
                    if os.path.islink(str(src_f)):
                        os.symlink(os.readlink(str(src_f)), str(dst_f))
                        copied_symlinks += 1
                        copied_relpaths.add(rel_f_str)
                    else:
                        try:
                            st = os.lstat(str(src_f))
                        except OSError:
                            continue
                        if stat.S_ISREG(st.st_mode):
                            _copy_regular_file_bytes(src_f, dst_f)
                            copied_files += 1
                            copied_relpaths.add(rel_f_str)
        else:
            # sqlite-only mode: copy explicit --db files (or auto-discover *.db/*.sqlite/*.sqlite3)
            # plus optional -wal/-shm/-journal sidecars, rejecting any symlink component or escape.
            targets: List[str] = []
            ws_root_p = Path(ws_canonical)
            if db_relpaths:
                for raw_db in db_relpaths:
                    norm_db = normalize_md_rel(raw_db)
                    if norm_db is None:
                        raise GuardRefusal(
                            "INVALID_DB_PATH",
                            f"DB path must be workspace-relative without '..': {raw_db!r}",
                        )
                    targets.append(norm_db)
            else:
                for dirpath, dirnames, filenames in os.walk(ws_canonical, followlinks=False):
                    dirnames[:] = [
                        d
                        for d in dirnames
                        if d not in NOGIT_EXCLUDED_DIRS
                        and not os.path.islink(str(Path(dirpath) / d))
                    ]
                    rel_dir = Path(dirpath).relative_to(ws_root_p)
                    for fname in filenames:
                        lower_f = fname.lower()
                        if lower_f.endswith((".db", ".sqlite", ".sqlite3")):
                            full_f = Path(dirpath) / fname
                            if os.path.islink(str(full_f)):
                                continue
                            rel_p = (
                                (rel_dir / fname).as_posix()
                                if rel_dir != Path(".")
                                else fname
                            )
                            targets.append(rel_p)

            for rel_db in list(dict.fromkeys(targets)):
                src_db = _verify_workspace_regular_file_no_symlink(ws_root_p, rel_db)
                _copy_regular_file_bytes(src_db, ws_copy_dir / rel_db)
                copied_files += 1
                copied_dbs.append(rel_db)
                for suffix in ("-wal", "-shm", "-journal"):
                    sib_rel = rel_db + suffix
                    sib_src = ws_root_p / sib_rel
                    try:
                        sib_st = os.lstat(str(sib_src))
                    except FileNotFoundError:
                        continue
                    if stat.S_ISLNK(sib_st.st_mode) or not stat.S_ISREG(sib_st.st_mode):
                        raise GuardRefusal(
                            "UNSAFE_DB_PATH",
                            f"SQLite sidecar '{sib_rel}' is a symlink or non-regular file.",
                        )
                    _copy_regular_file_bytes(sib_src, ws_copy_dir / sib_rel)
                    copied_files += 1

        meta: Dict[str, Any] = {
            "schema": SANDBOX_SCHEMA,
            "label": label,
            "owner_uid": os.getuid() if hasattr(os, "getuid") else None,
            "pid": os.getpid(),
            "created_at_epoch": int(time.time()),
            "workspace_canonical": ws_canonical,
            "excluded_md": exclude_md,
            "baseline_fingerprint": baseline_fp,
            "copy_mode": copy_mode,
            "copied_files": copied_files,
            "copied_symlinks": copied_symlinks,
            "copied_dbs": copied_dbs,
        }
        meta_bytes = (json.dumps(meta, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
        _create_only_write(sandbox_root / ".waa_sandbox_meta.json", meta_bytes, mode=0o600)
    except BaseException:
        try:
            _remove_tree_pure_python(sandbox_root)
        except OSError:
            pass
        raise

    env_redirects: Dict[str, str] = {
        "PYTHONDONTWRITEBYTECODE": "1",
        "TMPDIR": str(cache_dir),
        "TEMP": str(cache_dir),
        "TMP": str(cache_dir),
        "XDG_CACHE_HOME": str(cache_dir / "xdg"),
        "CARGO_TARGET_DIR": str(cache_dir / "cargo-target"),
        "NPM_CONFIG_CACHE": str(cache_dir / "npm"),
        "PIP_CACHE_DIR": str(cache_dir / "pip"),
        "RUFF_CACHE_DIR": str(cache_dir / "ruff"),
        "MYPY_CACHE_DIR": str(cache_dir / "mypy"),
        "PYTEST_ADDOPTS": "-p no:cacheprovider",
    }

    return {
        "ok": True,
        "status": "INITIALIZED",
        "sandbox_root": str(sandbox_root),
        "sandbox_workspace": str(ws_copy_dir),
        "sandbox_cache": str(cache_dir),
        "meta_path": str(sandbox_root / ".waa_sandbox_meta.json"),
        "workspace_canonical": ws_canonical,
        "excluded_md": exclude_md,
        "baseline_fingerprint": baseline_fp,
        "copy_mode": copy_mode,
        "copied_files": copied_files,
        "copied_symlinks": copied_symlinks,
        "copied_dbs": copied_dbs,
        "env": env_redirects,
    }


def sandbox_clean(
    sandbox_root: Union[str, Path],
    workspace: Optional[Union[str, Path]] = None,
    expect_fp: Optional[str] = None,
    exclude_md: Optional[str] = None,
    tmp_root_override: Optional[Union[str, Path]] = None,
) -> Dict[str, Any]:
    tmp_root_real = Path(os.path.realpath(str(_shared_tmp_dir(tmp_root_override))))
    raw_sb = str(sandbox_root)

    try:
        sb_st = os.lstat(raw_sb)
    except FileNotFoundError:
        raise GuardRefusal(
            "SANDBOX_MISSING",
            f"Sandbox directory does not exist: {raw_sb}",
        )
    if stat.S_ISLNK(sb_st.st_mode) or not stat.S_ISDIR(sb_st.st_mode):
        raise GuardRefusal(
            "UNSAFE_SANDBOX_PATH",
            "Sandbox path must be a real directory, not a symlink or file.",
        )
    if not _is_posix_owned(sb_st):
        raise GuardRefusal(
            "FOREIGN_SANDBOX_OWNER",
            "Sandbox directory is owned by another UID.",
        )

    sb_real = Path(os.path.realpath(raw_sb))
    if sb_real.parent != tmp_root_real or not sb_real.name.startswith("waa-"):
        raise GuardRefusal(
            "UNSAFE_SANDBOX_PATH",
            "Sandbox root must be a direct 'waa-*' child inside the shared tmp root.",
            {"sandbox_real": str(sb_real), "expected_tmp_root": str(tmp_root_real)},
        )

    meta_path = sb_real / ".waa_sandbox_meta.json"
    try:
        meta_raw = _read_regular_file_nofollow(meta_path)
    except FileNotFoundError:
        raise GuardRefusal(
            "SANDBOX_META_MISSING",
            "Sandbox directory missing .waa_sandbox_meta.json; refusing deletion.",
        )
    except OSError as exc:
        raise GuardRefusal(
            "SANDBOX_META_UNREADABLE",
            f"Cannot safely read .waa_sandbox_meta.json (O_NOFOLLOW): {exc}",
        )

    try:
        meta = json.loads(meta_raw.decode("utf-8"))
    except Exception as exc:
        raise GuardRefusal(
            "SANDBOX_META_MALFORMED",
            f"Corrupt .waa_sandbox_meta.json: {exc}",
        )
    if not isinstance(meta, dict) or meta.get("schema") != SANDBOX_SCHEMA:
        raise GuardRefusal(
            "SANDBOX_META_MALFORMED",
            "Invalid sandbox metadata schema; refusing deletion.",
        )
    if os.name == "posix" and hasattr(os, "getuid"):
        if meta.get("owner_uid") != os.getuid():
            raise GuardRefusal(
                "SANDBOX_OWNER_MISMATCH",
                "Sandbox metadata owner_uid does not match current UID.",
            )

    target_ws = (
        os.path.realpath(str(workspace))
        if workspace is not None
        else meta.get("workspace_canonical")
    )
    eff_exclude_md = exclude_md if exclude_md is not None else meta.get("excluded_md")
    expected_fp = (
        expect_fp if expect_fp is not None else meta.get("baseline_fingerprint")
    )

    _remove_tree_pure_python(sb_real)

    try:
        os.lstat(str(sb_real))
        raise GuardRefusal(
            "CLEANUP_INCOMPLETE",
            f"Sandbox directory still exists after removal: {sb_real}",
        )
    except FileNotFoundError:
        pass

    if not target_ws or not os.path.isdir(str(target_ws)):
        raise GuardRefusal(
            "INVALID_WORKSPACE",
            f"Target workspace unavailable for post-cleanup fingerprint check: {target_ws}",
            {"sandbox_removed": True},
        )

    live_fp = compute_fingerprint(Path(str(target_ws)), exclude_md=eff_exclude_md)
    if expected_fp is not None and live_fp != expected_fp:
        raise GuardRefusal(
            "WORKSPACE_DRIFT",
            "Workspace fingerprint drifted from baseline after sandbox cleanup.",
            {
                "sandbox_removed": True,
                "sandbox_root": str(sb_real),
                "workspace_canonical": str(target_ws),
                "expected_fingerprint": expected_fp,
                "live_fingerprint": live_fp,
                "fingerprint_matched": False,
            },
        )

    return {
        "ok": True,
        "status": "CLEANED",
        "sandbox_removed": True,
        "sandbox_root": str(sb_real),
        "workspace_canonical": str(target_ws),
        "excluded_md": eff_exclude_md,
        "expected_fingerprint": expected_fp,
        "live_fingerprint": live_fp,
        "fingerprint_matched": True,
    }


# ---------------------------------------------------------------------------
# Shared Vault Resolution, Containment & Schema Validators
# ---------------------------------------------------------------------------


def _get_vault_config_paths(
    _home_override: Optional[Union[str, Path]] = None,
) -> Tuple[str, Path, Path]:
    home_str = (
        str(_home_override) if _home_override is not None else os.path.expanduser("~")
    )
    config_dir = Path(home_str) / ".config" / "waa-engineering"
    pointer_path = config_dir / "loop_root"
    return home_str, config_dir, pointer_path


def _validate_single_line_vault_path(
    raw_line: str, home_str: str
) -> Tuple[Optional[str], Optional[str]]:
    if not raw_line or not raw_line.strip():
        return None, "Empty path line"
    if "\n" in raw_line or "\r" in raw_line or _has_control_chars(raw_line):
        return None, "Path contains newlines or control characters"
    trimmed = raw_line.strip()
    if trimmed.startswith("~/") or (os.name == "nt" and trimmed.startswith("~\\")):
        expanded = home_str.rstrip("/\\") + trimmed[1:]
    elif trimmed == "~" or trimmed.startswith("~"):
        return None, f"Invalid tilde path: {trimmed!r}"
    elif os.path.isabs(trimmed):
        expanded = trimmed
    else:
        return None, f"Relative vault path is forbidden: {trimmed!r}"
    return os.path.normpath(expanded), None


def _check_config_chain_no_symlink(
    home_str: str, config_dir: Path, pointer_path: Path
) -> Tuple[Optional[str], Optional[str]]:
    """Inspect ~/.config, ~/.config/waa-engineering, and loop_root via os.lstat.

    Returns (error_kind, message) if a symlink escape or permission error is detected,
    else (None, None). Absent path components are not errors here.
    """
    dot_config = Path(home_str) / ".config"
    for label, path_obj, must_be_dir in (
        ("~/.config", dot_config, True),
        ("~/.config/waa-engineering", config_dir, True),
        ("~/.config/waa-engineering/loop_root", pointer_path, False),
    ):
        try:
            st = os.lstat(str(path_obj))
        except FileNotFoundError:
            return None, None
        except PermissionError as exc:
            return "EPERM", f"Permission denied inspecting {label}: {exc}"
        except OSError as exc:
            if exc.errno in (errno.EACCES, errno.EPERM):
                return "EPERM", f"Permission denied inspecting {label}: {exc}"
            return "MALFORMED", f"Cannot inspect {label}: {exc}"
        if stat.S_ISLNK(st.st_mode):
            return "SYMLINK_ESCAPE", f"{label} is a symlink; refusing config traversal."
        if must_be_dir and not stat.S_ISDIR(st.st_mode):
            return "MALFORMED", f"{label} is not a directory."
        if not must_be_dir and not stat.S_ISREG(st.st_mode):
            return "MALFORMED", f"{label} must be a regular file, not a directory or special file."
    return None, None


def _read_pointer_file(
    pointer_path: Path, config_dir: Path, home_str: str
) -> Tuple[str, Optional[str], Optional[str], str]:
    """Read ~/.config/waa-engineering/loop_root separating ENOENT, EPERM, MALFORMED/SYMLINK_ESCAPE, OK.

    Returns (status_kind, expanded_path, raw_line, message).
    """
    chain_err, chain_msg = _check_config_chain_no_symlink(home_str, config_dir, pointer_path)
    if chain_err is not None:
        return chain_err, None, None, chain_msg or "Config path chain invalid"

    try:
        os.lstat(str(config_dir))
    except FileNotFoundError:
        return "ENOENT", None, None, "Config directory ~/.config/waa-engineering/ does not exist"

    try:
        os.lstat(str(pointer_path))
    except FileNotFoundError:
        return "ENOENT", None, None, "Pointer file ~/.config/waa-engineering/loop_root does not exist"

    try:
        raw_bytes = _read_regular_file_nofollow(pointer_path)
    except PermissionError as exc:
        return "EPERM", None, None, f"Permission denied reading loop_root: {exc}"
    except OSError as exc:
        if exc.errno in (errno.EACCES, errno.EPERM):
            return "EPERM", None, None, f"Permission denied reading loop_root: {exc}"
        return "MALFORMED", None, None, f"Failed to read loop_root: {exc}"

    try:
        text = raw_bytes.decode("utf-8")
    except UnicodeDecodeError:
        return "MALFORMED", None, None, "loop_root is not valid UTF-8"

    if any((ord(ch) < 32 and ch not in ("\n", "\r")) or ord(ch) == 127 for ch in text):
        return "MALFORMED", None, None, "loop_root contains control characters"

    non_empty_lines = [ln for ln in text.splitlines() if ln.strip()]
    if len(non_empty_lines) == 0:
        return "MALFORMED", None, None, "loop_root is empty"
    if len(non_empty_lines) > 1:
        return "MALFORMED", None, None, "loop_root contains multiple non-empty lines"

    raw_line = non_empty_lines[0]
    expanded, err = _validate_single_line_vault_path(raw_line, home_str)
    if err is not None or expanded is None:
        return "MALFORMED", None, raw_line, err or "Invalid vault path"

    return "OK", expanded, raw_line.strip(), "ok"


def _check_vault_non_overlap(
    canonical_dir: Path, config_dir_real: Path
) -> Optional[str]:
    """Reject canonical_dir overlapping (inside, equal, or ancestor of) .git, SKILL.md, or config_dir."""
    target_cf = _to_posix_slashes(str(canonical_dir)).rstrip("/").casefold()
    cfg_cf = _to_posix_slashes(str(config_dir_real)).rstrip("/").casefold()

    # 1. Config overlap (inside, equal, OR ancestor containing ~/.config/waa-engineering)
    if (
        _is_same_or_child_posix(target_cf, cfg_cf)
        or _is_same_or_child_posix(cfg_cf, target_cf)
        or "/.config/waa-engineering/" in (target_cf + "/")
    ):
        return "Target vault path overlaps ~/.config/waa-engineering/"

    # 2. Ancestor check for .git or SKILL.md
    cur = canonical_dir
    seen: Set[str] = set()
    while str(cur) not in seen:
        seen.add(str(cur))
        if os.path.lexists(str(cur / ".git")):
            return f"Target vault path is inside or equal to a Git repository ({cur})"
        if os.path.lexists(str(cur / "SKILL.md")):
            return f"Target vault path is inside or equal to an installed skill directory ({cur})"
        if cur.parent == cur:
            break
        cur = cur.parent

    # 3. Descendant check (when target already exists as a directory)
    if canonical_dir.is_dir():
        for dirpath, dirnames, filenames in os.walk(str(canonical_dir), followlinks=False):
            if any(d.casefold() == ".git" for d in dirnames) or any(
                f.casefold() == ".git" for f in filenames
            ):
                return f"Target vault path contains a Git repository under {dirpath}"
            if any(f.casefold() == "skill.md" for f in filenames):
                return f"Target vault path contains a skill SKILL.md under {dirpath}"
            dirnames[:] = [
                d for d in dirnames if not os.path.islink(os.path.join(dirpath, d))
            ]

    return None


def _resolve_and_verify_vault(
    required_subdirs: Sequence[str],
    _home_override: Optional[Union[str, Path]] = None,
) -> Tuple[Path, Dict[str, Path]]:
    home_str, config_dir, pointer_path = _get_vault_config_paths(_home_override)
    kind, expanded, _, msg = _read_pointer_file(pointer_path, config_dir, home_str)
    if kind != "OK" or expanded is None:
        status_map = {
            "ENOENT": "VAULT_UNBOUND_ENOENT",
            "EPERM": "VAULT_BLOCKED_EPERM",
            "SYMLINK_ESCAPE": "VAULT_SYMLINK_ESCAPE",
            "MALFORMED": "VAULT_POINTER_MALFORMED",
        }
        raise GuardRefusal(
            status_map.get(kind, "VAULT_UNREADABLE"),
            msg,
            {"error_kind": kind, "vault_state": "无法读取"},
        )

    try:
        root_st = os.lstat(expanded)
    except FileNotFoundError:
        raise GuardRefusal(
            "VAULT_DIR_MISSING",
            f"Bound loop_root directory does not exist: {expanded}",
            {"error_kind": "MISSING_DIR", "vault_state": "无法读取"},
        )
    except PermissionError as exc:
        raise GuardRefusal(
            "VAULT_BLOCKED_EPERM",
            f"Permission denied accessing loop_root: {exc}",
            {"error_kind": "EPERM", "vault_state": "无法读取"},
        )

    if stat.S_ISLNK(root_st.st_mode) or not stat.S_ISDIR(root_st.st_mode):
        raise GuardRefusal(
            "VAULT_SYMLINK_ESCAPE",
            "Bound loop_root is a symlink or non-directory.",
            {"error_kind": "SYMLINK_ESCAPE", "vault_state": "无法读取"},
        )

    loop_root_real = Path(os.path.realpath(expanded))
    cfg_real = Path(_resolve_longest_existing_prefix(str(config_dir)))
    overlap_err = _check_vault_non_overlap(loop_root_real, cfg_real)
    if overlap_err is not None:
        raise GuardRefusal(
            "VAULT_FORBIDDEN_OVERLAP",
            overlap_err,
            {"error_kind": "FORBIDDEN_OVERLAP", "vault_state": "无法读取"},
        )

    subdir_map: Dict[str, Path] = {}
    for sub_name in required_subdirs:
        sub_path = loop_root_real / sub_name
        try:
            sst = os.lstat(str(sub_path))
        except FileNotFoundError:
            raise GuardRefusal(
                "VAULT_SUBDIR_MISSING",
                f"Required vault subdirectory '{sub_name}' does not exist.",
                {"error_kind": "MISSING_SUBDIR", "subdir": sub_name, "vault_state": "无法读取"},
            )
        except PermissionError as exc:
            raise GuardRefusal(
                "VAULT_BLOCKED_EPERM",
                f"Permission denied accessing '{sub_name}': {exc}",
                {"error_kind": "EPERM", "subdir": sub_name, "vault_state": "无法读取"},
            )
        if stat.S_ISLNK(sst.st_mode) or not stat.S_ISDIR(sst.st_mode):
            raise GuardRefusal(
                "VAULT_SYMLINK_ESCAPE",
                f"Vault subdirectory '{sub_name}' is a symlink or non-directory.",
                {"error_kind": "SYMLINK_ESCAPE", "subdir": sub_name, "vault_state": "无法读取"},
            )
        sub_real = Path(os.path.realpath(str(sub_path)))
        if sub_real.parent != loop_root_real:
            raise GuardRefusal(
                "VAULT_SYMLINK_ESCAPE",
                f"Vault subdirectory '{sub_name}' escapes canonical loop_root.",
                {"error_kind": "SYMLINK_ESCAPE", "subdir": sub_name, "vault_state": "无法读取"},
            )
        subdir_map[sub_name] = sub_real

    return loop_root_real, subdir_map


def _extract_bullet_contents(body: str, labels: Sequence[str]) -> Dict[str, str]:
    """Extract top-level `- <label>...：` bullet text including indented sub-lines & Markdown tables."""
    clean_lines = strip_fenced_blocks(body).splitlines()
    raw_lines = body.splitlines()
    found: Dict[str, str] = {}
    current_label: Optional[str] = None
    buf: List[str] = []

    def flush() -> None:
        nonlocal current_label, buf
        if current_label is not None:
            found[current_label] = "\n".join(buf).strip()
        current_label = None
        buf = []

    label_re_map = [
        (lbl, re.compile(rf"^- {re.escape(lbl)}(?:（[^）]*）)?：(.*)$"))
        for lbl in labels
    ]

    for idx, cln in enumerate(clean_lines):
        rln = raw_lines[idx] if idx < len(raw_lines) else cln
        matched_lbl: Optional[str] = None
        matched_rest = ""
        for lbl, pat in label_re_map:
            m = pat.match(cln)
            if m:
                matched_lbl = lbl
                matched_rest = m.group(1).strip()
                break
        if matched_lbl is not None:
            flush()
            current_label = matched_lbl
            buf = [matched_rest] if matched_rest else []
        elif current_label is not None:
            if cln.startswith("- ") or cln.startswith("* ") or re.match(r"^ {0,3}#", cln):
                flush()
            elif (
                rln.startswith(("  ", "\t"))
                or cln.lstrip().startswith("|")
                or not rln.strip()
            ):
                if rln.strip():
                    buf.append(rln.strip())
            else:
                flush()
    flush()
    return found


def validate_experience_card(
    text: str,
    expected_date: Optional[str] = None,
    filename: Optional[str] = None,
) -> Tuple[Optional[Dict[str, Any]], List[str]]:
    """Validate `经验卡/1` 7 YAML keys + enums + `# ` heading + 7 required bullets."""
    errors: List[str] = []
    if not text or not text.strip():
        return None, ["Card content is empty"]

    try:
        fm, body = split_frontmatter(text)
    except ValueError as exc:
        return None, [f"Frontmatter parse error: {exc}"]

    if set(fm.keys()) != set(EXPERIENCE_CARD_KEYS):
        missing = [k for k in EXPERIENCE_CARD_KEYS if k not in fm]
        extra = [k for k in fm if k not in EXPERIENCE_CARD_KEYS]
        errors.append(
            f"Experience card must have exact 7 YAML keys (missing={missing}, extra={extra})"
        )

    if fm.get("格式") != "经验卡/1":
        errors.append(f"格式 must be '经验卡/1', got {fm.get('格式')!r}")

    card_id = fm.get("编号")
    id_m = F_ID_RE.fullmatch(card_id) if isinstance(card_id, str) else None
    if not id_m:
        errors.append(f"编号 must match F-YYYYMMDD-<shortid>, got {card_id!r}")

    date_val = fm.get("日期")
    date_ok = False
    if isinstance(date_val, str) and DATE_RE.fullmatch(date_val):
        try:
            datetime.date.fromisoformat(date_val)
            date_ok = True
        except ValueError:
            pass
    if not date_ok:
        errors.append(f"日期 must be valid YYYY-MM-DD, got {date_val!r}")
    elif id_m and id_m.group(1) != date_val.replace("-", ""):
        errors.append(f"编号 date {id_m.group(1)} does not match 日期 {date_val}")

    if expected_date is not None and date_val != expected_date:
        errors.append(f"日期 {date_val!r} does not match expected --date {expected_date!r}")

    proj = fm.get("项目代号")
    if not isinstance(proj, str) or not proj.strip() or proj.strip() == "匿名短名":
        errors.append(f"项目代号 must be a non-empty anonymous code, got {proj!r}")
    elif proj.strip() in SKILL_NAMES:
        errors.append(f"项目代号 must not be a skill name: {proj!r}")

    if fm.get("方向") not in EXPERIENCE_CARD_DIRECTIONS:
        errors.append(f"Invalid 方向 enum: {fm.get('方向')!r}")
    if fm.get("类别") not in EXPERIENCE_CARD_CATEGORIES:
        errors.append(f"Invalid 类别 enum: {fm.get('类别')!r}")
    if fm.get("裁决") not in EXPERIENCE_CARD_VERDICTS:
        errors.append(f"Invalid 裁决 enum: {fm.get('裁决')!r}")

    if filename is not None and isinstance(card_id, str):
        fn_m = F_FILENAME_PREFIX_RE.fullmatch(filename)
        if not fn_m or fn_m.group(1) != card_id:
            errors.append(
                f"Filename {filename!r} prefix does not match 编号 {card_id!r}"
            )

    clean_body = strip_fenced_blocks(body)
    h1_lines = [ln.strip() for ln in clean_body.splitlines() if re.match(r"^# \S+", ln)]
    if not h1_lines:
        errors.append("Missing non-empty '# ' heading")
    elif h1_lines[0] == EXPERIENCE_CARD_TEMPLATE_HEADING:
        errors.append("Heading still contains unfilled template placeholder")

    bullets = _extract_bullet_contents(body, EXPERIENCE_CARD_BULLETS)
    for lbl in EXPERIENCE_CARD_BULLETS:
        if lbl not in bullets or not bullets[lbl]:
            errors.append(f"Missing or empty required bullet '- {lbl}：'")

    if errors:
        return None, errors
    return {"frontmatter": fm, "heading": h1_lines[0], "bullets": bullets}, []


def validate_evolution_record(
    text: str, filename: str
) -> Tuple[Optional[Dict[str, Any]], List[str]]:
    """Authoritative 3-point `E-*` integrity check (YAML 7 keys + enums + prefix + `# ` + 5 bullets)."""
    errors: List[str] = []
    if not text or not text.strip():
        return None, ["Evolution record content is empty"]

    if "/" in filename or "\\" in filename or ".." in filename or _has_control_chars(filename):
        errors.append(f"Unsafe E-* filename: {filename!r}")
    fn_m = E_FILENAME_PREFIX_RE.fullmatch(filename)
    if not fn_m:
        errors.append(f"Filename does not match E-YYYYMMDD-<shortid>-<topic>.md: {filename!r}")

    try:
        fm, body = split_frontmatter(text)
    except ValueError as exc:
        return None, errors + [f"Frontmatter parse error: {exc}"]

    if set(fm.keys()) != set(EVOLUTION_RECORD_KEYS):
        missing = [k for k in EVOLUTION_RECORD_KEYS if k not in fm]
        extra = [k for k in fm if k not in EVOLUTION_RECORD_KEYS]
        errors.append(
            f"Evolution record must have exact 7 YAML keys (missing={missing}, extra={extra})"
        )

    if fm.get("格式") != "演进记录/1":
        errors.append(f"格式 must be '演进记录/1', got {fm.get('格式')!r}")

    e_id = fm.get("编号")
    id_m = E_ID_RE.fullmatch(e_id) if isinstance(e_id, str) else None
    if not id_m:
        errors.append(f"编号 must match E-YYYYMMDD-<shortid>, got {e_id!r}")
    elif fn_m and fn_m.group(1) != e_id:
        errors.append(
            f"编号 {e_id!r} does not match filename prefix {fn_m.group(1)!r}"
        )

    date_val = fm.get("日期")
    date_ok = False
    if isinstance(date_val, str) and DATE_RE.fullmatch(date_val):
        try:
            datetime.date.fromisoformat(date_val)
            date_ok = True
        except ValueError:
            pass
    if not date_ok:
        errors.append(f"日期 must be valid YYYY-MM-DD, got {date_val!r}")
    elif id_m and id_m.group(1) != date_val.replace("-", ""):
        errors.append(f"编号 date {id_m.group(1)} does not match 日期 {date_val}")

    cards = fm.get("归结卡片")
    if not isinstance(cards, list):
        errors.append(f"归结卡片 must be a list of F-YYYYMMDD-<shortid> IDs, got {type(cards).__name__}")
    else:
        for cid in cards:
            if not isinstance(cid, str) or not F_ID_RE.fullmatch(cid):
                errors.append(f"Invalid 归结卡片 entry: {cid!r}")

    if fm.get("对象") not in EVOLUTION_OBJECTS:
        errors.append(f"Invalid 对象 enum: {fm.get('对象')!r}")
    if fm.get("决定") not in EVOLUTION_DECISIONS:
        errors.append(f"Invalid 决定 enum: {fm.get('决定')!r}")
    if fm.get("状态") not in EVOLUTION_STATES:
        errors.append(f"Invalid 状态 enum: {fm.get('状态')!r}")

    clean_body = strip_fenced_blocks(body)
    h1_lines = [ln.strip() for ln in clean_body.splitlines() if re.match(r"^# \S+", ln)]
    if not h1_lines:
        errors.append("Missing non-empty '# ' heading")
    elif h1_lines[0] == EVOLUTION_TEMPLATE_HEADING:
        errors.append("Heading still contains unfilled template placeholder")

    bullets = _extract_bullet_contents(body, EVOLUTION_BULLETS)
    for lbl in EVOLUTION_BULLETS:
        if lbl not in bullets or not bullets[lbl]:
            errors.append(f"Missing or empty required bullet '- {lbl}：'")

    if errors:
        return None, errors
    return {"frontmatter": fm, "heading": h1_lines[0], "bullets": bullets}, []


def _validate_topic_slug(topic: str) -> str:
    if not topic or not isinstance(topic, str):
        raise GuardRefusal("INVALID_TOPIC", "Topic slug must be non-empty.")
    if (
        "/" in topic
        or "\\" in topic
        or ".." in topic
        or topic.startswith(".")
        or _has_control_chars(topic)
        or not SLUG_SAFE_RE.fullmatch(topic)
    ):
        raise GuardRefusal(
            "INVALID_TOPIC",
            f"Topic slug must be a safe single-segment anonymous identifier: {topic!r}",
        )
    if scan_vault_redaction(topic):
        raise GuardRefusal(
            "REDACTION_VIOLATION",
            "Topic slug failed vault redaction check.",
        )
    return topic


# ---------------------------------------------------------------------------
# Subcommand 10: vault-capture (locked to waa-engineering-capture)
# ---------------------------------------------------------------------------


def vault_capture(
    card_text: str,
    dry_run: bool = False,
    topic: Optional[str] = None,
    date_str: Optional[str] = None,
    _caller_override: Optional[str] = None,
    _home_override: Optional[Union[str, Path]] = None,
) -> Dict[str, Any]:
    enforce_caller_skill("vault-capture", _caller_override=_caller_override)

    eff_date = _validate_iso_date(date_str) if date_str is not None else None
    clean_topic = _validate_topic_slug(topic) if topic is not None else None

    parsed, schema_errors = validate_experience_card(card_text, expected_date=eff_date)
    if schema_errors or parsed is None:
        raise GuardRefusal(
            "INVALID_EXPERIENCE_CARD",
            "Experience card failed 经验卡/1 schema validation.",
            {"errors": schema_errors, "vault_io": False},
        )

    redaction_hits = scan_vault_redaction(card_text)
    if redaction_hits:
        raise GuardRefusal(
            "REDACTION_VIOLATION",
            "Experience card failed 7-class vault redaction check.",
            {"findings": redaction_hits, "vault_io": False},
        )

    fm = parsed["frontmatter"]
    card_id = str(fm["编号"])

    if dry_run:
        return {
            "ok": True,
            "status": "DRY_RUN_VALID",
            "capture_status": "草稿未落盘",
            "card_id": card_id,
            "date": fm["日期"],
            "direction": fm["方向"],
            "category": fm["类别"],
            "verdict": fm["裁决"],
            "topic": clean_topic,
            "suggested_filename": f"{card_id}-{clean_topic}.md" if clean_topic else None,
            "redaction_clean": True,
            "vault_io": False,
        }

    if clean_topic is None:
        raise GuardRefusal(
            "MISSING_TOPIC",
            "--topic SLUG is required when persisting a card (omit only with --dry-run).",
        )

    filename = f"{card_id}-{clean_topic}.md"
    loop_root, subdirs = _resolve_and_verify_vault(
        ("01-待复盘", "02-已归结"), _home_override=_home_override
    )
    inbox_dir = subdirs["01-待复盘"]
    archive_dir = subdirs["02-已归结"]

    # Dual cross-folder uniqueness pre-check (full filename AND 3-segment F-ID)
    for folder_label, folder_path in (("01-待复盘", inbox_dir), ("02-已归结", archive_dir)):
        try:
            names = os.listdir(str(folder_path))
        except PermissionError as exc:
            raise GuardRefusal(
                "VAULT_BLOCKED_EPERM",
                f"Permission denied scanning {folder_label}: {exc}",
                {"error_kind": "EPERM", "capture_status": "尚未入库"},
            )
        for existing in names:
            if existing == ".DS_Store":
                continue
            if existing == filename:
                raise GuardRefusal(
                    "DUPLICATE_CARD_FILENAME",
                    f"Exact filename collision in {folder_label}: {existing}",
                    {"folder": folder_label, "existing": existing, "capture_status": "尚未入库"},
                )
            m = F_FILENAME_PREFIX_RE.fullmatch(existing)
            if m and m.group(1) == card_id:
                raise GuardRefusal(
                    "DUPLICATE_CARD_ID",
                    f"3-segment card ID '{card_id}' collision in {folder_label}: {existing}",
                    {"folder": folder_label, "existing": existing, "capture_status": "尚未入库"},
                )

    target = inbox_dir / filename
    try:
        os.lstat(str(target))
        raise GuardRefusal(
            "TARGET_EXISTS",
            f"Target path already exists in 01-待复盘/: {filename}",
            {"capture_status": "尚未入库"},
        )
    except FileNotFoundError:
        pass

    payload_bytes = (
        card_text if card_text.endswith("\n") else card_text + "\n"
    ).encode("utf-8")

    try:
        _create_only_write(target, payload_bytes, mode=0o644)
    except FileExistsError:
        raise GuardRefusal(
            "CONCURRENT_FILE_COLLISION",
            f"Concurrent writer created {filename} first.",
            {"capture_status": "尚未确认"},
        )
    except PermissionError as exc:
        raise GuardRefusal(
            "VAULT_BLOCKED_EPERM",
            f"Permission denied creating card in 01-待复盘/: {exc}",
            {"error_kind": "EPERM", "capture_status": "尚未入库"},
        )

    # Post-write re-scan of BOTH folders for concurrent 3-segment ID collision
    matching_entries: List[str] = []
    for folder_label, folder_path in (("01-待复盘", inbox_dir), ("02-已归结", archive_dir)):
        for existing in os.listdir(str(folder_path)):
            m = F_FILENAME_PREFIX_RE.fullmatch(existing)
            if m and m.group(1) == card_id:
                matching_entries.append(f"{folder_label}/{existing}")

    if len(matching_entries) != 1 or matching_entries[0] != f"01-待复盘/{filename}":
        raise GuardRefusal(
            "UNCONFIRMED_CONCURRENT_COLLISION",
            f"Post-write re-scan detected concurrent 3-segment ID collision for {card_id}; "
            "all files preserved untouched.",
            {
                "capture_status": "尚未确认",
                "card_id": card_id,
                "matches": sorted(matching_entries),
            },
        )

    # Full post-write read-back & re-validation
    try:
        readback_bytes = _read_regular_file_nofollow(target)
        readback_text = readback_bytes.decode("utf-8")
    except Exception as exc:
        raise GuardRefusal(
            "UNCONFIRMED_READBACK_FAILED",
            f"Post-write read-back failed: {exc}",
            {"capture_status": "尚未确认", "path": str(target)},
        )

    rb_parsed, rb_errors = validate_experience_card(
        readback_text, expected_date=eff_date, filename=filename
    )
    rb_redaction = scan_vault_redaction(readback_text)
    if (
        readback_bytes != payload_bytes
        or rb_errors
        or rb_parsed is None
        or rb_redaction
    ):
        raise GuardRefusal(
            "UNCONFIRMED_READBACK_FAILED",
            "Post-write read-back verification failed schema, byte, or redaction check.",
            {
                "capture_status": "尚未确认",
                "errors": rb_errors,
                "redaction_findings": rb_redaction,
            },
        )

    return {
        "ok": True,
        "status": "CAPTURED",
        "capture_status": "已入库（01-待复盘/）",
        "card_id": card_id,
        "filename": filename,
        "path": str(target),
        "loop_root": str(loop_root),
        "sha256": hashlib.sha256(readback_bytes).hexdigest(),
        "readback_verified": True,
        "concurrent_rescan_verified": True,
    }


# ---------------------------------------------------------------------------
# Subcommand 11: vault-status (locked to waa-engineering-evolve)
# ---------------------------------------------------------------------------


def vault_status(
    _caller_override: Optional[str] = None,
    _home_override: Optional[Union[str, Path]] = None,
) -> Dict[str, Any]:
    enforce_caller_skill("vault-status", _caller_override=_caller_override)

    loop_root, subdirs = _resolve_and_verify_vault(
        ("01-待复盘", "02-已归结", "03-演进记录"), _home_override=_home_override
    )
    inbox_dir = subdirs["01-待复盘"]
    evolve_dir = subdirs["03-演进记录"]

    # 1. Scan 03-演进记录/E-*.md with full 3-point integrity check
    valid_e_records: List[Dict[str, Any]] = []
    corrupt_e_records: List[Dict[str, Any]] = []
    valid_e_citing_f: Dict[str, List[str]] = {}
    corrupt_e_mentioning_f: Dict[str, List[str]] = {}

    try:
        e_names = sorted(os.listdir(str(evolve_dir)))
    except PermissionError as exc:
        raise GuardRefusal(
            "VAULT_BLOCKED_EPERM",
            f"Permission denied listing 03-演进记录/: {exc}",
            {"error_kind": "EPERM", "vault_state": "无法读取"},
        )

    for fname in e_names:
        if fname == ".DS_Store" or not (fname.startswith("E-") and fname.endswith(".md")):
            continue
        fpath = evolve_dir / fname
        try:
            st = os.lstat(str(fpath))
        except OSError as exc:
            corrupt_e_records.append({"filename": fname, "errors": [f"lstat failed: {exc}"]})
            continue
        if stat.S_ISLNK(st.st_mode) or not stat.S_ISREG(st.st_mode):
            corrupt_e_records.append(
                {"filename": fname, "errors": ["Symlink or non-regular file in 03-演进记录/"]}
            )
            continue
        try:
            raw_b = _read_regular_file_nofollow(fpath)
            text = raw_b.decode("utf-8")
        except Exception as exc:
            corrupt_e_records.append({"filename": fname, "errors": [f"Read/UTF-8 error: {exc}"]})
            continue

        parsed, errs = validate_evolution_record(text, fname)
        if errs or parsed is None:
            mentioned_fs = sorted(set(re.findall(r"F-\d{8}-[a-z0-9]{4,6}", text)))
            for mf in mentioned_fs:
                corrupt_e_mentioning_f.setdefault(mf, []).append(fname)
            corrupt_e_records.append(
                {
                    "filename": fname,
                    "bytes": len(raw_b),
                    "errors": errs,
                    "mentioned_f_ids": mentioned_fs,
                }
            )
            continue

        fm = parsed["frontmatter"]
        e_id = str(fm["编号"])
        source_bullet = parsed["bullets"].get("来源", "")
        closed_refs: List[str] = []
        if fm["状态"] in EVOLUTION_CLOSING_STATES:
            closed_refs = CLOSURE_E_ID_RE.findall(source_bullet)

        rec_info = {
            "id": e_id,
            "filename": fname,
            "date": fm["日期"],
            "cards": list(fm["归结卡片"]),
            "target_layer": fm["对象"],
            "decision": fm["决定"],
            "state": fm["状态"],
            "heading": parsed["heading"],
            "closes_e_ids": sorted(set(closed_refs)),
        }
        valid_e_records.append(rec_info)
        for cid in fm["归结卡片"]:
            valid_e_citing_f.setdefault(str(cid), []).append(e_id)

    # Resolve open E-* supersession (`- 来源：结案 E-YYYYMMDD-<shortid>`)
    closers_by_target: Dict[str, List[Dict[str, Any]]] = {}
    for rec in valid_e_records:
        if rec["state"] in EVOLUTION_CLOSING_STATES:
            for closed_id in rec["closes_e_ids"]:
                closers_by_target.setdefault(closed_id, []).append(rec)

    active_open_e: List[Dict[str, Any]] = []
    closed_open_e: List[Dict[str, Any]] = []
    watch_deferred_e: List[Dict[str, Any]] = []

    for rec in valid_e_records:
        st_val = rec["state"]
        if st_val in EVOLUTION_OPEN_STATES:
            valid_closers = [
                c["id"]
                for c in closers_by_target.get(rec["id"], [])
                if c["id"] != rec["id"] and c["date"] >= rec["date"]
            ]
            if valid_closers:
                closed_open_e.append({**rec, "closed_by": sorted(set(valid_closers))})
            else:
                active_open_e.append(rec)
        elif st_val == "暂缓":
            watch_deferred_e.append(rec)

    # 2. Scan 01-待复盘/F-*.md
    pending_f_cards: List[Dict[str, Any]] = []
    interrupted_archiving: List[Dict[str, Any]] = []
    corrupt_f_cards: List[Dict[str, Any]] = []

    try:
        f_names = sorted(os.listdir(str(inbox_dir)))
    except PermissionError as exc:
        raise GuardRefusal(
            "VAULT_BLOCKED_EPERM",
            f"Permission denied listing 01-待复盘/: {exc}",
            {"error_kind": "EPERM", "vault_state": "无法读取"},
        )

    for fname in f_names:
        if fname == ".DS_Store" or not (fname.startswith("F-") and fname.endswith(".md")):
            continue
        fpath = inbox_dir / fname
        try:
            st = os.lstat(str(fpath))
        except OSError as exc:
            corrupt_f_cards.append({"filename": fname, "errors": [f"lstat failed: {exc}"]})
            continue
        if stat.S_ISLNK(st.st_mode) or not stat.S_ISREG(st.st_mode):
            corrupt_f_cards.append(
                {"filename": fname, "errors": ["Symlink or non-regular file in 01-待复盘/"]}
            )
            continue
        try:
            raw_b = _read_regular_file_nofollow(fpath)
            text = raw_b.decode("utf-8")
        except Exception as exc:
            corrupt_f_cards.append({"filename": fname, "errors": [f"Read/UTF-8 error: {exc}"]})
            continue

        parsed, errs = validate_experience_card(text, filename=fname)
        if errs or parsed is None:
            corrupt_f_cards.append({"filename": fname, "bytes": len(raw_b), "errors": errs})
            continue

        fm = parsed["frontmatter"]
        cid = str(fm["编号"])
        card_info = {
            "id": cid,
            "filename": fname,
            "date": fm["日期"],
            "project_code": fm["项目代号"],
            "direction": fm["方向"],
            "category": fm["类别"],
            "verdict": fm["裁决"],
            "heading": parsed["heading"],
        }

        if cid in valid_e_citing_f:
            citing = sorted(set(valid_e_citing_f[cid]))
            interrupted_archiving.append(
                {
                    **card_info,
                    "citing_e_ids": citing,
                    "status_label": (
                        f"上次归结中断待恢复（已存在演进记录 {', '.join(citing)}，仅余移卡未完成）"
                    ),
                }
            )
        else:
            if cid in corrupt_e_mentioning_f:
                card_info["blocked_by_corrupt_e"] = sorted(set(corrupt_e_mentioning_f[cid]))
            pending_f_cards.append(card_info)

    has_blockers = bool(corrupt_f_cards or corrupt_e_records)
    has_work = bool(
        pending_f_cards
        or interrupted_archiving
        or active_open_e
        or corrupt_f_cards
        or corrupt_e_records
    )

    if not has_work:
        if len(watch_deferred_e) == 0:
            vault_state = "空库"
        else:
            vault_state = f"无待办（含 {len(watch_deferred_e)} 条暂缓观察项）"
    else:
        vault_state = "有待办"

    return {
        "ok": True,
        "status": "READABLE",
        "vault_state": vault_state,
        "loop_root": str(loop_root),
        "pending_f_cards": pending_f_cards,
        "interrupted_archiving": interrupted_archiving,
        "active_open_e": active_open_e,
        "closed_open_e": closed_open_e,
        "watch_deferred_e": watch_deferred_e,
        "corrupt_f_cards": corrupt_f_cards,
        "corrupt_e_records": corrupt_e_records,
        "has_blockers": has_blockers,
        "writes_performed": 0,
    }


# ---------------------------------------------------------------------------
# Subcommand 12A: vault-archive (locked to waa-engineering-evolve)
# ---------------------------------------------------------------------------


def _vault_archive_precheck(
    inbox_dir: Path,
    archive_dir: Path,
    evolve_dir: Path,
    e_filename: Optional[str],
    e_text: Optional[str],
    recover_only: bool,
    e_id: Optional[str],
    card_filenames: Optional[Sequence[str]],
) -> Dict[str, Any]:
    """Step 1 (strictly read-only): validate flags, E-* integrity, dedup --card, and check collisions."""
    # Deduplicate repeated --card arguments in first-seen order to prevent self-conflict
    explicit_cards = list(dict.fromkeys(card_filenames)) if card_filenames else []
    for cf in explicit_cards:
        if "/" in cf or "\\" in cf or ".." in cf or _has_control_chars(cf):
            raise GuardRefusal("INVALID_CARD_FILENAME", f"Unsafe card filename: {cf!r}")

    e_bytes: Optional[bytes] = None
    if recover_only:
        if e_filename is not None or e_text is not None:
            raise GuardRefusal(
                "CONFLICTING_FLAGS",
                "--recover-only cannot be combined with --e-filename or --e-stdin.",
            )
        if not e_id or not E_ID_RE.fullmatch(e_id):
            raise GuardRefusal(
                "INVALID_E_ID",
                f"--recover-only requires valid 3-segment --e-id E-YYYYMMDD-<shortid>, got {e_id!r}",
            )
        if not explicit_cards:
            raise GuardRefusal(
                "MISSING_CARD", "--recover-only requires at least one --card F_FILENAME."
            )
        matches = [
            fn
            for fn in sorted(os.listdir(str(evolve_dir)))
            if (m := E_FILENAME_PREFIX_RE.fullmatch(fn)) and m.group(1) == e_id
        ]
        if not matches:
            raise GuardRefusal(
                "MISSING_E_RECORD", f"No existing E-* record in 03-演进记录/ matching {e_id}."
            )
        if len(matches) > 1:
            raise GuardRefusal(
                "AMBIGUOUS_E_RECORD", f"Multiple E-* records match {e_id}: {matches}"
            )
        resolved_e_filename = matches[0]
        resolved_e_id = e_id
        e_path = evolve_dir / resolved_e_filename
        try:
            est = os.lstat(str(e_path))
            if stat.S_ISLNK(est.st_mode) or not stat.S_ISREG(est.st_mode):
                raise GuardRefusal(
                    "CORRUPT_E_RECORD",
                    f"Existing E-* record is symlink/non-regular: {resolved_e_filename}",
                )
            existing_e_text = _read_regular_file_nofollow(e_path).decode("utf-8")
        except GuardRefusal:
            raise
        except Exception as exc:
            raise GuardRefusal(
                "CORRUPT_E_RECORD", f"Failed to read E-* {resolved_e_filename}: {exc}"
            )
        parsed_e, e_errs = validate_evolution_record(existing_e_text, resolved_e_filename)
        if e_errs or parsed_e is None:
            raise GuardRefusal(
                "CORRUPT_E_RECORD",
                f"Existing E-* {resolved_e_filename} failed 3-point check; 01-待复盘/ untouched.",
                {"errors": e_errs},
            )
        cited_f_ids = list(parsed_e["frontmatter"]["归结卡片"])
    else:
        if not e_filename or e_text is None:
            raise GuardRefusal(
                "MISSING_E_INPUT", "Normal archive requires --e-filename NAME and --e-stdin."
            )
        if (
            "/" in e_filename
            or "\\" in e_filename
            or ".." in e_filename
            or _has_control_chars(e_filename)
        ):
            raise GuardRefusal("INVALID_E_FILENAME", f"Unsafe E-* filename: {e_filename!r}")
        redaction_hits = scan_vault_redaction(e_text)
        if redaction_hits:
            raise GuardRefusal(
                "REDACTION_VIOLATION",
                "Evolution record failed 7-class vault redaction check; zero writes performed.",
                {"findings": redaction_hits},
            )
        parsed_e, e_errs = validate_evolution_record(e_text, e_filename)
        if e_errs or parsed_e is None:
            raise GuardRefusal(
                "INVALID_E_RECORD",
                "Evolution record failed 3-point integrity check; zero writes performed.",
                {"errors": e_errs},
            )
        resolved_e_filename = e_filename
        resolved_e_id = str(parsed_e["frontmatter"]["编号"])
        cited_f_ids = list(parsed_e["frontmatter"]["归结卡片"])
        e_bytes = (e_text if e_text.endswith("\n") else e_text + "\n").encode("utf-8")

        for existing in sorted(os.listdir(str(evolve_dir))):
            if existing == ".DS_Store":
                continue
            if existing == resolved_e_filename:
                raise GuardRefusal(
                    "E_FILENAME_COLLISION",
                    f"Collision in 03-演进记录/: {existing} already exists; zero writes performed.",
                )
            em = E_FILENAME_PREFIX_RE.fullmatch(existing)
            if em and em.group(1) == resolved_e_id:
                raise GuardRefusal(
                    "E_ID_COLLISION",
                    f"3-segment E-* ID '{resolved_e_id}' collision in 03-演进记录/: {existing}; "
                    "zero writes performed.",
                )

    inbox_names = sorted(os.listdir(str(inbox_dir)))
    archive_names = sorted(os.listdir(str(archive_dir)))
    if explicit_cards:
        chosen_cards = explicit_cards
    else:
        chosen_cards = []
        for fid in cited_f_ids:
            f_matches = [
                fn
                for fn in inbox_names
                if (fm := F_FILENAME_PREFIX_RE.fullmatch(fn)) and fm.group(1) == fid
            ]
            if not f_matches:
                raise GuardRefusal(
                    "MISSING_PENDING_CARD",
                    f"Cited card ID '{fid}' not found in 01-待复盘/; zero writes performed.",
                )
            if len(f_matches) > 1:
                raise GuardRefusal(
                    "AMBIGUOUS_PENDING_CARD",
                    f"Multiple files in 01-待复盘/ match '{fid}': {f_matches}; zero writes performed.",
                )
            chosen_cards.append(f_matches[0])

    card_plan: List[Dict[str, Any]] = []
    for cf in chosen_cards:
        fm_cf = F_FILENAME_PREFIX_RE.fullmatch(cf)
        if not fm_cf:
            raise GuardRefusal(
                "INVALID_CARD_FILENAME",
                f"Card filename does not match F-YYYYMMDD-<shortid>-<topic>.md: {cf!r}",
            )
        cf_id = fm_cf.group(1)
        if cf_id not in cited_f_ids:
            raise GuardRefusal(
                "CARD_NOT_CITED_BY_E",
                f"Card '{cf}' ({cf_id}) is not listed in {resolved_e_id}'s 归结卡片; zero writes.",
            )
        src_p = inbox_dir / cf
        try:
            src_st = os.lstat(str(src_p))
        except FileNotFoundError:
            raise GuardRefusal(
                "MISSING_PENDING_CARD",
                f"Card not found in 01-待复盘/: {cf}; zero writes performed.",
            )
        if stat.S_ISLNK(src_st.st_mode) or not stat.S_ISREG(src_st.st_mode):
            raise GuardRefusal(
                "UNSAFE_CARD_FILE",
                f"Card in 01-待复盘/ is symlink/non-regular: {cf}; zero writes performed.",
            )
        src_bytes = _read_regular_file_nofollow(src_p)
        src_sha = hashlib.sha256(src_bytes).hexdigest()

        dest_matches = [
            af
            for af in archive_names
            if af == cf or ((am := F_FILENAME_PREFIX_RE.fullmatch(af)) and am.group(1) == cf_id)
        ]
        if dest_matches:
            if len(dest_matches) > 1:
                raise GuardRefusal(
                    "ARCHIVE_COLLISION",
                    f"Multiple matching files in 02-已归结/ for {cf_id}: {dest_matches}; halted.",
                )
            existing_af = dest_matches[0]
            dst_p = archive_dir / existing_af
            try:
                dst_st = os.lstat(str(dst_p))
                if stat.S_ISLNK(dst_st.st_mode) or not stat.S_ISREG(dst_st.st_mode):
                    raise GuardRefusal(
                        "ARCHIVE_DEST_UNSAFE",
                        f"Existing 02-已归结/ target is symlink/non-regular: {existing_af}",
                    )
                dst_bytes = _read_regular_file_nofollow(dst_p)
            except GuardRefusal:
                raise
            except Exception as exc:
                raise GuardRefusal(
                    "ARCHIVE_DEST_UNREADABLE", f"Cannot read 02-已归结/{existing_af}: {exc}"
                )
            if dst_bytes != src_bytes:
                raise GuardRefusal(
                    "ARCHIVE_CONTENT_COLLISION",
                    f"异内容 collision in 02-已归结/{existing_af} vs 01-待复盘/{cf}; "
                    "halted with zero writes, moves, or deletes.",
                    {
                        "card_id": cf_id,
                        "inbox_file": cf,
                        "archive_file": existing_af,
                        "inbox_sha256": src_sha,
                        "archive_sha256": hashlib.sha256(dst_bytes).hexdigest(),
                    },
                )
            action, arch_name = "leftover_duplicate", existing_af
        else:
            action, arch_name = "move", cf

        card_plan.append(
            {
                "filename": cf,
                "archive_filename": arch_name,
                "card_id": cf_id,
                "src_bytes": src_bytes,
                "src_sha256": src_sha,
                "action": action,
            }
        )

    return {
        "e_filename": resolved_e_filename,
        "e_id": resolved_e_id,
        "e_bytes": e_bytes,
        "recover_only": recover_only,
        "card_plan": card_plan,
    }


def _vault_archive_publish_e(evolve_dir: Path, plan: Dict[str, Any]) -> Dict[str, Any]:
    """Step 2: atomically stage, publish (no-overwrite), and read back E-* BEFORE touching inbox."""
    e_filename = plan["e_filename"]
    e_dest = evolve_dir / e_filename
    if plan["recover_only"]:
        return {
            "id": plan["e_id"],
            "filename": e_filename,
            "path": str(e_dest),
            "published_now": False,
            "readback_verified": True,
        }

    e_bytes: bytes = plan["e_bytes"]
    try:
        _atomic_stage_and_publish_no_overwrite(e_dest, e_bytes, mode=0o644)
    except FileExistsError:
        raise GuardRefusal(
            "E_CONCURRENT_COLLISION",
            f"Concurrent writer created 03-演进记录/{e_filename}; 01-待复盘/ untouched.",
        )
    except PermissionError as exc:
        raise GuardRefusal(
            "VAULT_BLOCKED_EPERM",
            f"Permission denied publishing 03-演进记录/{e_filename}: {exc}",
            {"error_kind": "EPERM"},
        )
    except OSError as exc:
        raise GuardRefusal(
            "E_PUBLISH_FAILED", f"Failed to publish 03-演进记录/{e_filename}: {exc}"
        )

    try:
        e_rb_bytes = _read_regular_file_nofollow(e_dest)
        e_rb_text = e_rb_bytes.decode("utf-8")
    except Exception as exc:
        raise GuardRefusal(
            "E_READBACK_FAILED",
            f"Full read-back of 03-演进记录/{e_filename} failed: {exc}; 01-待复盘/ untouched.",
        )
    rb_parsed, rb_errs = validate_evolution_record(e_rb_text, e_filename)
    if e_rb_bytes != e_bytes or rb_errs or rb_parsed is None:
        raise GuardRefusal(
            "E_READBACK_FAILED",
            "Published E-* failed read-back or 3-point integrity check; 01-待复盘/ untouched.",
            {"errors": rb_errs},
        )
    return {
        "id": plan["e_id"],
        "filename": e_filename,
        "path": str(e_dest),
        "published_now": True,
        "readback_verified": True,
    }


def _vault_archive_move_cards(
    inbox_dir: Path, archive_dir: Path, plan: Dict[str, Any], force_cross_fs: bool
) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """Step 3: non-overwriting atomic move 01-待复盘/ -> 02-已归结/ + SHA-256 read-back."""
    archived: List[Dict[str, Any]] = []
    untouched: List[Dict[str, Any]] = []
    same_fs = (not force_cross_fs) and (
        os.stat(str(inbox_dir)).st_dev == os.stat(str(archive_dir)).st_dev
    )

    for item in plan["card_plan"]:
        cf, af, cid = item["filename"], item["archive_filename"], item["card_id"]
        src_bytes, src_sha = item["src_bytes"], item["src_sha256"]
        src_p, dst_p = inbox_dir / cf, archive_dir / af

        if item["action"] == "leftover_duplicate":
            dst_rb = _read_regular_file_nofollow(dst_p)
            reason = (
                "LEFTOVER_DUPLICATE_MANUAL_TRASH_REQUIRED"
                if hashlib.sha256(dst_rb).hexdigest() == src_sha
                else "ARCHIVE_CONTENT_CHANGED_DURING_RUN"
            )
            untouched.append({"filename": cf, "card_id": cid, "archive_file": af, "archive_sha256": src_sha, "reason": reason})
            continue

        if os.path.lexists(str(dst_p)):
            untouched.append({"filename": cf, "card_id": cid, "reason": "CONCURRENT_ARCHIVE_COLLISION"})
            continue

        if same_fs:
            linked = False
            fallback_rename = False
            try:
                os.link(str(src_p), str(dst_p))
                linked = True
            except FileExistsError:
                untouched.append({"filename": cf, "card_id": cid, "reason": "CONCURRENT_ARCHIVE_COLLISION"})
                continue
            except OSError as exc:
                if exc.errno == errno.EPERM:
                    fallback_rename = True
                elif exc.errno not in (errno.EXDEV, errno.EOPNOTSUPP, errno.ENOSYS):
                    untouched.append({"filename": cf, "card_id": cid, "reason": f"MOVE_FAILED: {exc}"})
                    continue

            if linked:
                if hashlib.sha256(_read_regular_file_nofollow(dst_p)).hexdigest() != src_sha:
                    untouched.append({"filename": cf, "card_id": cid, "reason": "DEST_SHA256_MISMATCH_SOURCE_KEPT"})
                    continue
                os.unlink(str(src_p))
                _fsync_dir_best_effort(archive_dir)
                _fsync_dir_best_effort(inbox_dir)
                if os.path.lexists(str(src_p)) or hashlib.sha256(_read_regular_file_nofollow(dst_p)).hexdigest() != src_sha:
                    untouched.append({"filename": cf, "card_id": cid, "reason": "POST_MOVE_VERIFICATION_FAILED"})
                    continue
                archived.append({"filename": cf, "card_id": cid, "dest_path": str(dst_p), "sha256": src_sha, "source_gone": True, "dest_verified": True})
                continue

            if fallback_rename:
                try:
                    if os.path.lexists(str(dst_p)):
                        untouched.append({"filename": cf, "card_id": cid, "reason": "CONCURRENT_ARCHIVE_COLLISION"})
                        continue
                    os.rename(str(src_p), str(dst_p))
                    if os.path.lexists(str(src_p)) or hashlib.sha256(_read_regular_file_nofollow(dst_p)).hexdigest() != src_sha:
                        untouched.append({"filename": cf, "card_id": cid, "reason": "POST_RENAME_VERIFICATION_FAILED"})
                        continue
                    archived.append({"filename": cf, "card_id": cid, "dest_path": str(dst_p), "sha256": src_sha, "source_gone": True, "dest_verified": True})
                    continue
                except OSError as exc:
                    untouched.append({"filename": cf, "card_id": cid, "reason": f"RENAME_FAILED: {exc}"})
                    continue

        # Cross-FS: stage copy + SHA-256 read-back; NEVER fall back to destructive unlink
        try:
            _atomic_stage_and_publish_no_overwrite(dst_p, src_bytes, mode=0o644)
            dst_sha = hashlib.sha256(_read_regular_file_nofollow(dst_p)).hexdigest()
            reason = (
                "CROSS_FS_MANUAL_TRASH_REQUIRED"
                if dst_sha == src_sha
                else "CROSS_FS_COPY_SHA256_MISMATCH"
            )
            untouched.append({"filename": cf, "card_id": cid, "dest_path": str(dst_p), "dest_sha256": dst_sha, "reason": reason})
        except Exception as exc:
            untouched.append({"filename": cf, "card_id": cid, "reason": f"CROSS_FS_COPY_FAILED: {exc}"})

    return archived, untouched


def vault_archive(
    e_filename: Optional[str] = None,
    e_text: Optional[str] = None,
    recover_only: bool = False,
    e_id: Optional[str] = None,
    card_filenames: Optional[Sequence[str]] = None,
    _caller_override: Optional[str] = None,
    _home_override: Optional[Union[str, Path]] = None,
    _force_cross_fs: bool = False,
) -> Dict[str, Any]:
    enforce_caller_skill("vault-archive", _caller_override=_caller_override)
    loop_root, subdirs = _resolve_and_verify_vault(
        ("01-待复盘", "02-已归结", "03-演进记录"), _home_override=_home_override
    )
    plan = _vault_archive_precheck(
        subdirs["01-待复盘"],
        subdirs["02-已归结"],
        subdirs["03-演进记录"],
        e_filename,
        e_text,
        recover_only,
        e_id,
        card_filenames,
    )
    e_receipt = _vault_archive_publish_e(subdirs["03-演进记录"], plan)
    archived_cards, untouched_cards = _vault_archive_move_cards(
        subdirs["01-待复盘"], subdirs["02-已归结"], plan, _force_cross_fs
    )
    if untouched_cards:
        raise GuardRefusal(
            "PARTIAL_OR_MANUAL_CLEANUP_REQUIRED",
            "One or more cards remain safely untouched in 01-待复盘/.",
            {
                "loop_root": str(loop_root),
                "e_record": e_receipt,
                "archived_cards": archived_cards,
                "untouched_cards": untouched_cards,
            },
        )
    return {
        "ok": True,
        "status": "ARCHIVED",
        "loop_root": str(loop_root),
        "e_record": e_receipt,
        "archived_cards": archived_cards,
        "untouched_cards": [],
    }


# ---------------------------------------------------------------------------
# Subcommand 12B: vault-init (locked to waa-engineering-evolve)
# ---------------------------------------------------------------------------


def _populate_vault_non_destructive(
    target_canonical: Path, tpl_root: Path
) -> Tuple[List[str], List[str], List[str], List[str]]:
    """Create missing dirs and copy missing starter files create-only (O_CREAT|O_EXCL|O_NOFOLLOW)."""
    created_dirs: List[str] = []
    preserved_dirs: List[str] = []
    created_files: List[str] = []
    preserved_files: List[str] = []

    if not target_canonical.exists():
        os.makedirs(str(target_canonical), exist_ok=True)
        created_dirs.append(".")
    else:
        preserved_dirs.append(".")

    for sub in VAULT_SUBDIRS:
        sub_p = target_canonical / sub
        try:
            st = os.lstat(str(sub_p))
            if stat.S_ISLNK(st.st_mode) or not stat.S_ISDIR(st.st_mode):
                raise GuardRefusal(
                    "VAULT_SYMLINK_ESCAPE",
                    f"Target subdir '{sub}' is a symlink or non-directory.",
                )
            preserved_dirs.append(sub)
        except FileNotFoundError:
            os.mkdir(str(sub_p), 0o755)
            created_dirs.append(sub)

    for rel_f in VAULT_STARTER_FILES:
        src_p = tpl_root / rel_f
        dst_p = target_canonical / rel_f
        src_bytes = _read_regular_file_nofollow(src_p)
        try:
            st = os.lstat(str(dst_p))
            if stat.S_ISLNK(st.st_mode) or not stat.S_ISREG(st.st_mode):
                raise GuardRefusal(
                    "VAULT_SYMLINK_ESCAPE",
                    f"Target starter path '{rel_f}' is a symlink or non-regular file.",
                )
            preserved_files.append(rel_f)
        except FileNotFoundError:
            _create_only_write(dst_p, src_bytes, mode=0o644)
            rb_bytes = _read_regular_file_nofollow(dst_p)
            if rb_bytes != src_bytes:
                raise GuardRefusal(
                    "STARTER_READBACK_FAILED",
                    f"Byte read-back mismatch after copying starter '{rel_f}'.",
                )
            created_files.append(rel_f)

    # Full verification of all 4 subdirs and 3 starter files on disk
    for sub in VAULT_SUBDIRS:
        st = os.lstat(str(target_canonical / sub))
        if stat.S_ISLNK(st.st_mode) or not stat.S_ISDIR(st.st_mode):
            raise GuardRefusal(
                "VAULT_READBACK_FAILED",
                f"Subdirectory '{sub}' failed post-bootstrap read-back.",
            )
    for rel_f in VAULT_STARTER_FILES:
        rb = _read_regular_file_nofollow(target_canonical / rel_f)
        if not rb:
            raise GuardRefusal(
                "VAULT_READBACK_FAILED",
                f"Starter file '{rel_f}' is empty on read-back.",
            )

    return created_dirs, preserved_dirs, created_files, preserved_files


def _precheck_config_writable(home_str: str, config_dir: Path) -> None:
    """Verify ~/.config/waa-engineering (or nearest existing ancestor) is writable BEFORE touching target_dir."""
    probe_dir: Optional[Path] = None
    for cand in (config_dir, Path(home_str) / ".config", Path(home_str)):
        try:
            st = os.lstat(str(cand))
        except FileNotFoundError:
            continue
        except PermissionError as exc:
            raise GuardRefusal(
                "VAULT_BLOCKED_EPERM",
                f"Permission denied inspecting config ancestor '{cand}': {exc}",
                {"error_kind": "EPERM", "target_untouched": True},
            )
        if stat.S_ISLNK(st.st_mode) or not stat.S_ISDIR(st.st_mode):
            raise GuardRefusal(
                "VAULT_SYMLINK_ESCAPE",
                f"Config ancestor '{cand}' is a symlink or non-directory.",
                {"error_kind": "SYMLINK_ESCAPE", "target_untouched": True},
            )
        probe_dir = cand
        break

    if probe_dir is None:
        raise GuardRefusal(
            "VAULT_BLOCKED_EPERM",
            "No existing home/config directory available for pointer write.",
            {"error_kind": "EPERM", "target_untouched": True},
        )

    probe_file = probe_dir / f".waa-write-probe-{os.getpid()}-{secrets.token_hex(6)}"
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0)
    try:
        fd = os.open(str(probe_file), flags, 0o600)
        os.close(fd)
        os.unlink(str(probe_file))
    except PermissionError as exc:
        raise GuardRefusal(
            "VAULT_BLOCKED_EPERM",
            f"Config directory '{probe_dir}' is not writable: {exc}. Target directory left 100% untouched.",
            {"error_kind": "EPERM", "target_untouched": True},
        )
    except OSError as exc:
        if exc.errno in (errno.EACCES, errno.EPERM, errno.EROFS):
            raise GuardRefusal(
                "VAULT_BLOCKED_EPERM",
                f"Config directory '{probe_dir}' is not writable: {exc}. Target directory left 100% untouched.",
                {"error_kind": "EPERM", "target_untouched": True},
            )
        raise GuardRefusal(
            "VAULT_CONFIG_UNWRITABLE",
            f"Cannot write probe in config directory '{probe_dir}': {exc}",
            {"target_untouched": True},
        )


def _rollback_newly_created(
    target_canonical: Path, created_files: Sequence[str], created_dirs: Sequence[str]
) -> None:
    """Best-effort rollback of ONLY newly created starter files & empty dirs on mid-flight pointer failure."""
    for rel_f in reversed(created_files):
        try:
            os.unlink(str(target_canonical / rel_f))
        except OSError:
            pass
    for rel_d in reversed(created_dirs):
        dp = target_canonical if rel_d == "." else (target_canonical / rel_d)
        try:
            os.rmdir(str(dp))
        except OSError:
            pass


def _vault_init_precheck_pointer_and_config(
    target_dir: Union[str, Path],
    allow_rebind: bool,
    home_str: str,
    config_dir: Path,
    pointer_path: Path,
    tpl_root: Path,
) -> Dict[str, Any]:
    """Strictly read-only pre-check for vault_init BEFORE any target_dir or config mutation."""
    expanded_target, path_err = _validate_single_line_vault_path(str(target_dir), home_str)
    if path_err is not None or expanded_target is None:
        raise GuardRefusal("INVALID_TARGET_DIR", path_err or "Invalid target directory")

    try:
        tst = os.lstat(expanded_target)
        if stat.S_ISLNK(tst.st_mode) or not stat.S_ISDIR(tst.st_mode):
            raise GuardRefusal(
                "VAULT_SYMLINK_ESCAPE",
                "Target vault directory exists as a symlink or non-directory.",
            )
    except FileNotFoundError:
        pass
    except PermissionError as exc:
        raise GuardRefusal(
            "VAULT_BLOCKED_EPERM",
            f"Permission denied inspecting target dir: {exc}",
            {"error_kind": "EPERM"},
        )

    probe_cur = expanded_target
    while True:
        try:
            pst = os.lstat(probe_cur)
            if stat.S_ISLNK(pst.st_mode) and not os.path.exists(probe_cur):
                raise GuardRefusal(
                    "VAULT_SYMLINK_ESCAPE",
                    f"Dangling symlink detected in target_dir path: {probe_cur}",
                )
            break
        except FileNotFoundError:
            parent_p = os.path.dirname(probe_cur)
            if parent_p == probe_cur:
                break
            probe_cur = parent_p

    # 1. Check ~/.config -> ~/.config/waa-engineering -> loop_root symlink chain FIRST
    chain_err, chain_msg = _check_config_chain_no_symlink(home_str, config_dir, pointer_path)
    if chain_err == "SYMLINK_ESCAPE":
        raise GuardRefusal(
            "VAULT_SYMLINK_ESCAPE",
            chain_msg or "Symlink escape detected in ~/.config chain.",
            {"error_kind": "SYMLINK_ESCAPE", "target_untouched": True},
        )
    if chain_err in ("EPERM", "MALFORMED"):
        raise GuardRefusal(
            "INVALID_OR_UNREADABLE",
            chain_msg or "Config chain invalid or unreadable.",
            {
                "branch": "INVALID_OR_UNREADABLE",
                "error_kind": chain_err,
                "pointer_path": str(pointer_path),
                "pointer_updated": False,
                "pointer_untouched": True,
                "target_untouched": True,
            },
        )

    target_canonical = Path(_resolve_longest_existing_prefix(expanded_target))
    config_dir_real = Path(_resolve_longest_existing_prefix(str(config_dir)))
    overlap_err = _check_vault_non_overlap(target_canonical, config_dir_real)
    if overlap_err is not None:
        raise GuardRefusal("FORBIDDEN_OVERLAP", overlap_err)

    for sub in VAULT_SUBDIRS:
        try:
            sst = os.lstat(str(target_canonical / sub))
            if stat.S_ISLNK(sst.st_mode) or not stat.S_ISDIR(sst.st_mode):
                raise GuardRefusal(
                    "VAULT_SYMLINK_ESCAPE",
                    f"Existing path '{sub}' under target_dir is a symlink or non-directory.",
                )
        except FileNotFoundError:
            pass
    for rel_f in VAULT_STARTER_FILES:
        try:
            fst = os.lstat(str(target_canonical / rel_f))
            if stat.S_ISLNK(fst.st_mode) or not stat.S_ISREG(fst.st_mode):
                raise GuardRefusal(
                    "VAULT_SYMLINK_ESCAPE",
                    f"Existing starter path '{rel_f}' under target_dir is a symlink or non-file.",
                )
        except FileNotFoundError:
            pass
        if not (tpl_root / rel_f).is_file():
            raise GuardRefusal(
                "TEMPLATE_SOURCE_MISSING",
                f"Missing bundled starter template file: {tpl_root / rel_f}",
            )

    # 2. Classify pointer across all 4 branches BEFORE any mutation
    ptr_kind, existing_expanded, _, ptr_msg = _read_pointer_file(
        pointer_path, config_dir, home_str
    )
    if ptr_kind == "SYMLINK_ESCAPE":
        raise GuardRefusal(
            "VAULT_SYMLINK_ESCAPE",
            ptr_msg,
            {"error_kind": "SYMLINK_ESCAPE", "target_untouched": True},
        )
    if ptr_kind in ("EPERM", "MALFORMED"):
        raise GuardRefusal(
            "INVALID_OR_UNREADABLE",
            f"Existing loop_root pointer is invalid or unreadable ({ptr_kind}): {ptr_msg}. "
            "Pointer and directories preserved untouched.",
            {
                "branch": "INVALID_OR_UNREADABLE",
                "error_kind": ptr_kind,
                "pointer_path": str(pointer_path),
                "pointer_updated": False,
                "pointer_untouched": True,
                "target_untouched": True,
            },
        )

    if ptr_kind == "ENOENT":
        _precheck_config_writable(home_str, config_dir)
        return {
            "branch": "POINTER_ABSENT",
            "target_canonical": target_canonical,
            "existing_canonical": None,
        }

    assert existing_expanded is not None
    existing_canonical = Path(_resolve_longest_existing_prefix(existing_expanded))
    if existing_canonical == target_canonical:
        return {
            "branch": "SAME_CANONICAL_DIR",
            "target_canonical": target_canonical,
            "existing_canonical": existing_canonical,
        }

    if not allow_rebind:
        rb_ptr = _read_regular_file_nofollow(pointer_path).decode("utf-8").strip()
        raise GuardRefusal(
            "DIFFERENT_CANONICAL_DIR",
            "Existing loop_root points to a different canonical directory; "
            "existing pointer preserved untouched (pass --allow-rebind ONLY with explicit user approval).",
            {
                "branch": "DIFFERENT_CANONICAL_DIR",
                "pointer_path": str(pointer_path),
                "existing_canonical": str(existing_canonical),
                "existing_pointer_raw": rb_ptr,
                "requested_canonical": str(target_canonical),
                "pointer_updated": False,
                "pointer_untouched": True,
                "rebind_required": True,
            },
        )

    _precheck_config_writable(home_str, config_dir)
    return {
        "branch": "DIFFERENT_CANONICAL_DIR",
        "target_canonical": target_canonical,
        "existing_canonical": existing_canonical,
    }


def _vault_init_write_pointer(
    home_str: str,
    config_dir: Path,
    pointer_path: Path,
    target_canonical: Path,
    create_only: bool,
) -> None:
    """Write loop_root pointer safely (verifying non-symlink chain) and read back byte-for-byte."""
    chain_err, chain_msg = _check_config_chain_no_symlink(home_str, config_dir, pointer_path)
    if chain_err == "SYMLINK_ESCAPE":
        raise GuardRefusal("VAULT_SYMLINK_ESCAPE", chain_msg or "Config symlink detected.")
    os.makedirs(str(config_dir), mode=0o755, exist_ok=True)
    cfg_st = os.lstat(str(config_dir))
    if stat.S_ISLNK(cfg_st.st_mode) or not stat.S_ISDIR(cfg_st.st_mode):
        raise GuardRefusal(
            "VAULT_SYMLINK_ESCAPE",
            "Config directory ~/.config/waa-engineering/ is a symlink or non-directory.",
        )
    ptr_bytes = (str(target_canonical) + "\n").encode("utf-8")
    if create_only:
        _create_only_write(pointer_path, ptr_bytes, mode=0o600)
    else:
        _atomic_write_replace(pointer_path, ptr_bytes, temp_prefix=".loop_root", mode=0o600)
    if _read_regular_file_nofollow(pointer_path) != ptr_bytes:
        raise GuardRefusal(
            "POINTER_READBACK_FAILED", "Written loop_root pointer failed byte read-back."
        )


def vault_init(
    target_dir: Union[str, Path],
    allow_rebind: bool = False,
    _caller_override: Optional[str] = None,
    _home_override: Optional[Union[str, Path]] = None,
    _template_root_override: Optional[Union[str, Path]] = None,
) -> Dict[str, Any]:
    enforce_caller_skill("vault-init", _caller_override=_caller_override)
    home_str, config_dir, pointer_path = _get_vault_config_paths(_home_override)
    tpl_root = (
        Path(str(_template_root_override))
        if _template_root_override is not None
        else Path(__file__).resolve().parent.parent / "assets" / "loop-template"
    )
    plan = _vault_init_precheck_pointer_and_config(
        target_dir, allow_rebind, home_str, config_dir, pointer_path, tpl_root
    )
    branch = plan["branch"]
    target_canonical: Path = plan["target_canonical"]

    if branch == "SAME_CANONICAL_DIR":
        before_ptr = _read_regular_file_nofollow(pointer_path)
        try:
            c_dirs, p_dirs, c_files, p_files = _populate_vault_non_destructive(
                target_canonical, tpl_root
            )
        except PermissionError as exc:
            raise GuardRefusal(
                "VAULT_BLOCKED_EPERM",
                f"Permission denied during vault backfill: {exc}",
                {"error_kind": "EPERM", "branch": branch},
            )
        if _read_regular_file_nofollow(pointer_path) != before_ptr:
            raise GuardRefusal(
                "POINTER_UNEXPECTEDLY_MODIFIED",
                "Pointer file changed unexpectedly during SAME_CANONICAL_DIR backfill.",
            )
        return {
            "ok": True,
            "status": "BACKFILLED",
            "branch": branch,
            "target_canonical": str(target_canonical),
            "pointer_path": str(pointer_path),
            "pointer_updated": False,
            "pointer_untouched": True,
            "created_dirs": c_dirs,
            "preserved_dirs": p_dirs,
            "created_files": c_files,
            "preserved_files": p_files,
            "readback_verified": True,
        }

    create_only_ptr = branch == "POINTER_ABSENT"
    try:
        c_dirs, p_dirs, c_files, p_files = _populate_vault_non_destructive(
            target_canonical, tpl_root
        )
    except PermissionError as exc:
        raise GuardRefusal(
            "VAULT_BLOCKED_EPERM",
            f"Permission denied initializing target vault directory: {exc}",
            {"error_kind": "EPERM", "branch": branch},
        )

    try:
        _vault_init_write_pointer(
            home_str, config_dir, pointer_path, target_canonical, create_only=create_only_ptr
        )
    except GuardRefusal:
        _rollback_newly_created(target_canonical, c_files, c_dirs)
        raise
    except PermissionError as exc:
        _rollback_newly_created(target_canonical, c_files, c_dirs)
        raise GuardRefusal(
            "VAULT_BLOCKED_EPERM",
            f"Permission denied writing loop_root pointer: {exc}",
            {"error_kind": "EPERM", "branch": branch},
        )
    except BaseException:
        _rollback_newly_created(target_canonical, c_files, c_dirs)
        raise

    receipt: Dict[str, Any] = {
        "ok": True,
        "status": "INITIALIZED" if create_only_ptr else "REBOUND",
        "branch": branch,
        "target_canonical": str(target_canonical),
        "pointer_path": str(pointer_path),
        "pointer_updated": True,
        "created_dirs": c_dirs,
        "preserved_dirs": p_dirs,
        "created_files": c_files,
        "preserved_files": p_files,
        "readback_verified": True,
    }
    if plan["existing_canonical"] is not None:
        receipt["previous_canonical"] = str(plan["existing_canonical"])
    return receipt


# ---------------------------------------------------------------------------
# CLI Argument Parser & Entrypoint
# ---------------------------------------------------------------------------


def build_parser() -> argparse.ArgumentParser:
    parser = _UsageErrorParser(
        prog="waa_guard.py",
        description="Deterministic stdlib contract guard for the waa-engineering 4-skill suite.",
    )
    sub = parser.add_subparsers(dest="subcommand", required=True)

    # 1. fingerprint
    p_fp = sub.add_parser("fingerprint", help="Compute or assert canonical content fingerprint.")
    p_fp.add_argument("--workspace", default=".", metavar="DIR")
    p_fp.add_argument("--exclude-md", default=None, metavar="RELPATH")
    p_fp.add_argument("--assert-match", default=None, metavar="EXPECTED_FP")
    p_fp.add_argument("--json", action="store_true", dest="as_json")

    # 2. handoff-write
    p_hw = sub.add_parser("handoff-write", help="Write atomic /tmp handoff ticket.")
    p_hw.add_argument("--workspace", required=True, metavar="DIR")
    p_hw.add_argument("--exclude-md", default=None, metavar="RELPATH")
    p_hw.add_argument("--json-stdin", action="store_true")
    p_hw.add_argument("--original-prompt", default=None, metavar="STR")
    p_hw.add_argument(
        "--mid-task-decisions",
        "--mid-task-decision",
        action="append",
        dest="mid_task_decisions",
        default=None,
        metavar="STR",
    )
    p_hw.add_argument("--load", default=None, metavar="STR")
    p_hw.add_argument("--redlines", default=None, metavar="STR")
    p_hw.add_argument("--baseline-dirty", default=None, metavar="STR")
    p_hw.add_argument(
        "--claims",
        "--claim",
        action="append",
        dest="claims",
        default=None,
        metavar="STR",
    )
    p_hw.add_argument(
        "--evidence-paths",
        "--evidence-path",
        action="append",
        dest="evidence_paths",
        default=None,
        metavar="STR",
    )
    p_hw.add_argument("--compacted-gap", action="store_true")
    p_hw.add_argument("--post-edit-verified", action="store_true")
    p_hw.add_argument("--tmp-root", default=None, metavar="DIR", help=argparse.SUPPRESS)

    # 3. handoff-read
    p_hr = sub.add_parser("handoff-read", help="Read and validate /tmp handoff ticket.")
    p_hr.add_argument("--workspace", required=True, metavar="DIR")
    p_hr.add_argument("--exclude-md", default=None, metavar="RELPATH")
    p_hr.add_argument("--tmp-root", default=None, metavar="DIR", help=argparse.SUPPRESS)

    # 4. handoff-clean
    p_hc = sub.add_parser("handoff-clean", help="Remove owned matching or expired handoff tickets.")
    hc_grp = p_hc.add_mutually_exclusive_group(required=True)
    hc_grp.add_argument("--workspace", default=None, metavar="DIR")
    hc_grp.add_argument("--expired-only", action="store_true")
    p_hc.add_argument("--tmp-root", default=None, metavar="DIR", help=argparse.SUPPRESS)

    # 5. report-check-path
    p_rcp = sub.add_parser("report-check-path", help="2-phase canonical safety check for .md path.")
    p_rcp.add_argument("--file", required=True, metavar="PATH")
    p_rcp.add_argument("--workspace", default=None, metavar="DIR")

    # 6. report-read
    p_rr = sub.add_parser("report-read", help="Two-phase anti-anchoring fence-aware report read.")
    p_rr.add_argument("--file", required=True, metavar="PATH")
    p_rr.add_argument("--phase", required=True, type=int, choices=(1, 2))
    p_rr.add_argument("--mode", default=None, choices=("A", "B"))
    p_rr.add_argument("--workspace", default=None, metavar="DIR")

    # 7. report-append
    p_ra = sub.add_parser("report-append", help="Role-enforced atomic append with read-back.")
    p_ra.add_argument("--file", required=True, metavar="PATH")
    p_ra.add_argument("--role", required=True, choices=("engineering", "review-a", "review-b"))
    p_ra.add_argument("--workspace", default=None, metavar="DIR")
    p_ra.add_argument("--session-round", type=int, default=1, metavar="INT")
    p_ra.add_argument("--date", default=None, metavar="YYYY-MM-DD")
    p_ra.add_argument("--review-mode", default=None, metavar="STR")
    p_ra.add_argument("--allow-one-time-overwrite", action="store_true")
    p_ra.add_argument("--confirm-wipe-bilateral", action="store_true")
    p_ra.add_argument("--body-stdin", action="store_true", required=True)

    # 8. sandbox-init
    p_si = sub.add_parser("sandbox-init", help="Create isolated /tmp sandbox copy of workspace.")
    p_si.add_argument("--workspace", required=True, metavar="DIR")
    p_si.add_argument("--exclude-md", default=None, metavar="RELPATH")
    p_si.add_argument("--label", default="review", choices=("review", "eng"))
    p_si.add_argument("--copy-mode", default="full", choices=("full", "sqlite-only"))
    p_si.add_argument("--db", action="append", default=None, metavar="RELPATH")
    p_si.add_argument("--tmp-root", default=None, metavar="DIR", help=argparse.SUPPRESS)

    # 9. sandbox-clean
    p_sc = sub.add_parser("sandbox-clean", help="Remove /tmp sandbox and verify zero workspace drift.")
    p_sc.add_argument("--sandbox", required=True, metavar="SANDBOX_ROOT")
    p_sc.add_argument("--workspace", default=None, metavar="DIR")
    p_sc.add_argument("--expect-fp", default=None, metavar="FP")
    p_sc.add_argument("--exclude-md", default=None, metavar="RELPATH")
    p_sc.add_argument("--tmp-root", default=None, metavar="DIR", help=argparse.SUPPRESS)

    # 10. vault-capture
    p_vc = sub.add_parser("vault-capture", help="Validate/capture 经验卡/1 (capture skill only).")
    p_vc.add_argument("--dry-run", action="store_true")
    p_vc.add_argument("--topic", default=None, metavar="SLUG")
    p_vc.add_argument("--date", default=None, metavar="YYYY-MM-DD")
    p_vc.add_argument("--card-stdin", action="store_true", required=True)

    # 11. vault-status
    sub.add_parser("vault-status", help="Read-only Route A vault triage (evolve skill only).")

    # 12A. vault-archive
    p_va = sub.add_parser("vault-archive", help="4-step recoverable archiving (evolve skill only).")
    p_va.add_argument("--e-filename", default=None, metavar="NAME")
    p_va.add_argument("--e-stdin", action="store_true")
    p_va.add_argument("--recover-only", action="store_true")
    p_va.add_argument("--e-id", default=None, metavar="E-YYYYMMDD-shortid")
    p_va.add_argument("--card", action="append", default=None, metavar="F_FILENAME")

    # 12B. vault-init
    p_vi = sub.add_parser("vault-init", help="4-branch vault bootstrap (evolve skill only).")
    p_vi.add_argument("--target-dir", required=True, metavar="DIR")
    p_vi.add_argument("--allow-rebind", action="store_true")

    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    raw_argv = list(sys.argv[1:] if argv is None else argv)
    # Enforce physical caller-skill role lock BEFORE argparse or any config/vault I/O
    if (
        raw_argv
        and raw_argv[0] in CALLER_SKILL_LOCKS
        and "-h" not in raw_argv
        and "--help" not in raw_argv
    ):
        try:
            enforce_caller_skill(raw_argv[0])
        except GuardRefusal as refusal:
            _emit_json(refusal.to_dict())
            return EXIT_REFUSED

    parser = build_parser()
    args = parser.parse_args(raw_argv)
    cmd = args.subcommand

    try:
        if cmd == "fingerprint":
            res = run_fingerprint(
                workspace=args.workspace,
                exclude_md=args.exclude_md,
                assert_match=args.assert_match,
            )
            if args.as_json:
                _emit_json(res)
            else:
                sys.stdout.write(res["fingerprint"] + "\n")
            return EXIT_OK

        if cmd == "handoff-write":
            data: Dict[str, Any] = {}
            if args.json_stdin:
                raw_in = sys.stdin.read()
                try:
                    parsed_in = json.loads(raw_in)
                except Exception as exc:
                    raise GuardRefusal("INVALID_JSON_STDIN", f"Invalid JSON on stdin: {exc}")
                if not isinstance(parsed_in, dict):
                    raise GuardRefusal("INVALID_JSON_STDIN", "stdin JSON must be an object.")
                data.update(parsed_in)

            def _strict_str(cli_val: Optional[str], field: str, default: str) -> str:
                if cli_val is not None:
                    return cli_val
                if field not in data:
                    return default
                val = data[field]
                if not isinstance(val, str):
                    raise GuardRefusal(
                        "INVALID_JSON_STDIN",
                        f"Field '{field}' must be a JSON string, got {type(val).__name__}.",
                    )
                return val

            def _strict_bool(cli_flag: bool, field: str) -> bool:
                if field in data:
                    val = data[field]
                    if not isinstance(val, bool):
                        raise GuardRefusal(
                            "INVALID_JSON_STDIN",
                            f"Field '{field}' must be a JSON boolean, got {type(val).__name__}.",
                        )
                    return bool(cli_flag or val)
                return bool(cli_flag)

            def _strict_str_list(cli_val: Optional[List[str]], field: str) -> List[str]:
                if cli_val is not None:
                    return list(cli_val)
                if field not in data:
                    return []
                val = data[field]
                if not isinstance(val, list) or not all(isinstance(x, str) for x in val):
                    raise GuardRefusal(
                        "INVALID_JSON_STDIN",
                        f"Field '{field}' must be a JSON list of strings, got {type(val).__name__}.",
                    )
                return list(val)

            def _strict_baseline_dirty(cli_val: Optional[str]) -> Union[str, List[str]]:
                if cli_val is not None:
                    return cli_val
                if "baseline_dirty" not in data:
                    return []
                val = data["baseline_dirty"]
                if isinstance(val, str):
                    return val
                if isinstance(val, list) and all(isinstance(x, str) for x in val):
                    return list(val)
                raise GuardRefusal(
                    "INVALID_JSON_STDIN",
                    f"Field 'baseline_dirty' must be a JSON list of strings (or string), got {type(val).__name__}.",
                )

            original_prompt = _strict_str(args.original_prompt, "original_prompt", "")
            mid_decisions = _strict_str_list(args.mid_task_decisions, "mid_task_decisions")
            declared_load = _strict_str(args.load, "declared_load", "single-user local")
            redlines = _strict_str(args.redlines, "redlines", "")
            baseline_dirty = _strict_baseline_dirty(args.baseline_dirty)
            claims = _strict_str_list(args.claims, "claims")
            evidence_paths = _strict_str_list(args.evidence_paths, "evidence_paths")
            compacted_gap = _strict_bool(args.compacted_gap, "compacted_gap")
            post_edit_verified = _strict_bool(args.post_edit_verified, "post_edit_verified")

            res = handoff_write(
                workspace=args.workspace,
                original_prompt=original_prompt,
                mid_task_decisions=mid_decisions,
                compacted_gap=compacted_gap,
                declared_load=declared_load,
                redlines=redlines,
                baseline_dirty=baseline_dirty,
                claims=claims,
                evidence_paths=evidence_paths,
                post_edit_verified=post_edit_verified,
                exclude_md=args.exclude_md,
                tmp_root_override=args.tmp_root,
            )
            _emit_json(res)
            return EXIT_OK

        if cmd == "handoff-read":
            res = handoff_read(
                workspace=args.workspace,
                exclude_md=args.exclude_md,
                tmp_root_override=args.tmp_root,
            )
            _emit_json(res)
            return EXIT_OK

        if cmd == "handoff-clean":
            res = handoff_clean(
                workspace=args.workspace,
                expired_only=args.expired_only,
                tmp_root_override=args.tmp_root,
            )
            _emit_json(res)
            return EXIT_OK

        if cmd == "report-check-path":
            res = report_check_path(file_path=args.file, workspace=args.workspace)
            _emit_json(res)
            return EXIT_OK

        if cmd == "report-read":
            res = report_read(
                file_path=args.file,
                phase=args.phase,
                mode=args.mode,
                workspace=args.workspace,
            )
            _emit_json(res)
            return EXIT_OK

        if cmd == "report-append":
            body = sys.stdin.read()
            res = report_append(
                file_path=args.file,
                role=args.role,
                body=body,
                workspace=args.workspace,
                session_round=args.session_round,
                date_str=args.date,
                review_mode=args.review_mode,
                allow_one_time_overwrite=args.allow_one_time_overwrite,
                confirm_wipe_bilateral=args.confirm_wipe_bilateral,
            )
            _emit_json(res)
            return EXIT_OK

        if cmd == "sandbox-init":
            res = sandbox_init(
                workspace=args.workspace,
                exclude_md=args.exclude_md,
                label=args.label,
                copy_mode=args.copy_mode,
                db_relpaths=args.db,
                tmp_root_override=args.tmp_root,
            )
            _emit_json(res)
            return EXIT_OK

        if cmd == "sandbox-clean":
            res = sandbox_clean(
                sandbox_root=args.sandbox,
                workspace=args.workspace,
                expect_fp=args.expect_fp,
                exclude_md=args.exclude_md,
                tmp_root_override=args.tmp_root,
            )
            _emit_json(res)
            return EXIT_OK

        if cmd == "vault-capture":
            enforce_caller_skill("vault-capture")
            card_text = sys.stdin.read()
            res = vault_capture(
                card_text=card_text,
                dry_run=args.dry_run,
                topic=args.topic,
                date_str=args.date,
            )
            _emit_json(res)
            return EXIT_OK

        if cmd == "vault-status":
            enforce_caller_skill("vault-status")
            res = vault_status()
            _emit_json(res)
            return EXIT_OK

        if cmd == "vault-archive":
            enforce_caller_skill("vault-archive")
            e_text = sys.stdin.read() if args.e_stdin else None
            res = vault_archive(
                e_filename=args.e_filename,
                e_text=e_text,
                recover_only=args.recover_only,
                e_id=args.e_id,
                card_filenames=args.card,
            )
            _emit_json(res)
            return EXIT_OK

        if cmd == "vault-init":
            enforce_caller_skill("vault-init")
            res = vault_init(
                target_dir=args.target_dir,
                allow_rebind=args.allow_rebind,
            )
            _emit_json(res)
            return EXIT_OK

        raise GuardRefusal("UNKNOWN_SUBCOMMAND", f"Unknown subcommand: {cmd!r}")

    except GuardRefusal as refusal:
        _emit_json(refusal.to_dict())
        return EXIT_REFUSED
    except Exception as exc:
        err = {
            "ok": False,
            "status": "UNEXPECTED_ERROR",
            "error": f"{type(exc).__name__}: {exc}",
        }
        sys.stderr.write(json.dumps(err, ensure_ascii=False) + "\n")
        return EXIT_ERROR


if __name__ == "__main__":
    raise SystemExit(main())
