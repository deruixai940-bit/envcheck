#!/usr/bin/env python3
"""envcheck — catch missing or empty environment variables before deploy.

Every project ships a `.env.example`; every deploy eventually breaks
because someone's real `.env` is missing a key that was added last week.
envcheck compares the two and fails loudly in CI instead of at 3 a.m.

Usage:
    python3 envcheck.py                  # .env vs .env.example in cwd
    python3 envcheck.py --env .env.production --example .env.example
    python3 envcheck.py --strict         # also fail on extra/empty vars
    python3 envcheck.py --format json    # machine-readable report

Exit codes: 0 = OK, 1 = problems found, 2 = file error.
No dependencies; Python 3.10+.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

KEY_RE = re.compile(r"^(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=(.*)$")


@dataclass
class EnvFile:
    values: dict[str, str] = field(default_factory=dict)
    duplicates: list[str] = field(default_factory=list)


def parse_env(text: str) -> EnvFile:
    """Parse dotenv-style text into key/value pairs.

    Handles comments, blank lines, `export KEY=value`, single/double
    quotes, and inline comments after unquoted values.
    """
    result = EnvFile()
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        match = KEY_RE.match(line)
        if not match:
            continue
        key, value = match.group(1), match.group(2).strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        else:
            value = value.split(" #", 1)[0].strip()
        if key in result.values:
            result.duplicates.append(key)
        result.values[key] = value
    return result


@dataclass
class Report:
    missing: list[str] = field(default_factory=list)
    empty: list[str] = field(default_factory=list)
    extra: list[str] = field(default_factory=list)
    duplicates: list[str] = field(default_factory=list)

    def problems(self, strict: bool) -> list[str]:
        found = [f"missing: {k}" for k in self.missing]
        if strict:
            found += [f"empty: {k}" for k in self.empty]
            found += [f"extra (not in example): {k}" for k in self.extra]
            found += [f"duplicate: {k}" for k in self.duplicates]
        return found


def compare(env: EnvFile, example: EnvFile) -> Report:
    report = Report(duplicates=sorted(set(env.duplicates)))
    for key in sorted(example.values):
        if key not in env.values:
            report.missing.append(key)
        elif env.values[key] == "" and example.values[key] != "":
            report.empty.append(key)
    report.extra = sorted(k for k in env.values if k not in example.values)
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="envcheck",
        description="Check a .env file against its .env.example.")
    parser.add_argument("--env", default=".env", help="env file to check")
    parser.add_argument("--example", default=".env.example",
                        help="template file listing required keys")
    parser.add_argument("--strict", action="store_true",
                        help="also fail on empty, extra and duplicate keys")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    args = parser.parse_args(argv)

    try:
        env = parse_env(Path(args.env).read_text(encoding="utf-8"))
        example = parse_env(Path(args.example).read_text(encoding="utf-8"))
    except OSError as exc:
        print(f"envcheck: {exc}", file=sys.stderr)
        return 2

    report = compare(env, example)
    problems = report.problems(args.strict)

    if args.format == "json":
        print(json.dumps({
            "ok": not problems,
            "missing": report.missing,
            "empty": report.empty,
            "extra": report.extra,
            "duplicates": report.duplicates,
        }, indent=2))
    elif problems:
        print(f"envcheck: {len(problems)} problem(s) in {args.env}:")
        for problem in problems:
            print(f"  - {problem}")
    else:
        print(f"envcheck: OK — {len(example.values)} required key(s) "
              f"present in {args.env}")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
