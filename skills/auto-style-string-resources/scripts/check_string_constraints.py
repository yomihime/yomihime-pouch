#!/usr/bin/env python3
"""Compare source and candidate text for preserved string constraints."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


PATTERNS = {
    "brace_placeholders": re.compile(r"\{[^{}\n]*\}"),
    "percent_placeholders": re.compile(
        r"%(?:\([^)]+\)|\d+\$)?[ #+\-]*(?:\d+|\*)?(?:\.(?:\d+|\*))?"
        r"(?:hh|ll|[hljztL])?[sdrfioxXeEgGcu%]"
        r"|%L?(?:[1-9]\d?(?!\d)|n)"
    ),
    "dollar_placeholders": re.compile(r"\$[A-Za-z_][A-Za-z0-9_]*|\$\{[^}]+\}"),
    "html_tags": re.compile(r"</?[A-Za-z][^>]*>"),
    "markdown_links": re.compile(r"\[[^\]]+\]\([^)]+\)"),
    "shortcuts": re.compile(r"\b(?:Ctrl|Alt|Shift|Meta|Cmd)\s*\+\s*[A-Za-z0-9]\b"),
    "paths": re.compile(r"(?:[A-Za-z]:\\|/)[^\s\"'<>]+"),
    "error_codes": re.compile(r"\b[A-Z][A-Z0-9_]{2,}\b|\bE\d{3,}\b"),
}


def collect(text: str) -> dict[str, list[str]]:
    return {name: pattern.findall(text) for name, pattern in PATTERNS.items()}


def diff_constraints(before: str, after: str) -> dict[str, object]:
    before_tokens = collect(before)
    after_tokens = collect(after)
    mismatches = {}
    for name, tokens in before_tokens.items():
        changed = sorted(tokens) != sorted(after_tokens[name])
        if not changed and name in ("percent_placeholders", "brace_placeholders"):
            # Named/numbered fields can move. Anonymous fields consume
            # arguments in order, including their width and type settings.
            changed = positional(tokens) != positional(after_tokens[name])
        if changed:
            mismatches[name] = {
                "before": tokens,
                "after": after_tokens[name],
            }
    return {
        "ok": not mismatches,
        "mismatches": mismatches,
    }


def positional(tokens: list[str]) -> list[str]:
    return [token for token in tokens
            if token.startswith(("{:", "{!", "{}", "{[", "{."))
            or (token.startswith("%") and not token.startswith("%(")
                and "$" not in token and token[-1] in "sdrfioxXeEgGcu")]


def unique_fields(pairs):
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError("duplicate field")
    return fields


def check_batch(stream):
    """Report physical line numbers and categories only. Reject partial inputs."""
    checked = 0
    issues = []
    for number, raw in enumerate(stream, 1):
        if not raw.strip():
            continue
        try:
            pair = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_fields)
            if (not isinstance(pair, dict) or set(pair) != {"before", "after"}
                    or not all(isinstance(value, str) for value in pair.values())):
                raise ValueError("invalid pair")
        except (ValueError, RecursionError) as error:
            raise ValueError(f"line {number}: expected one UTF-8 object with before and after strings") from error
        checked += 1
        result = diff_constraints(pair["before"], pair["after"])
        if not result["ok"]:
            issues.append({"line": number, "categories": list(result["mismatches"])})
    if not checked:
        raise ValueError("empty batch")
    return {"ok": not issues, "checked": checked, "issues": issues}


def main() -> int:
    parser = argparse.ArgumentParser(description="Check whether candidate text preserves constraints.")
    parser.add_argument("before", nargs="?")
    parser.add_argument("after", nargs="?")
    parser.add_argument("--jsonl", metavar="FILE", help="UTF-8 before/after pairs, one object per line, or - for stdin")
    args = parser.parse_args()

    if args.jsonl is None:
        if args.before is None or args.after is None:
            parser.error("provide both before and after or use --jsonl FILE")
        result = diff_constraints(args.before, args.after)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        if args.before is not None or args.after is not None:
            parser.error("--jsonl cannot be combined with a positional pair")
        try:
            if args.jsonl == "-":
                result = check_batch(sys.stdin.buffer)
            else:
                with Path(args.jsonl).open("rb") as stream:
                    result = check_batch(stream)
        except (OSError, ValueError) as error:
            print(f"invalid batch: {error}", file=sys.stderr)
            return 2
        print(json.dumps(result, separators=(",", ":")))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
