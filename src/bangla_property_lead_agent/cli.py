# SPDX-License-Identifier: MIT
"""Command-line interface: interactive demo and transcript simulation."""

from __future__ import annotations

import argparse
import json
import sys
from typing import Sequence

from . import __version__
from .agent import LeadSession, qualify


def _read_transcript(path: str) -> list[str]:
    messages: list[str] = []
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            for prefix in ("Lead:", "lead:", "User:", "user:", "Customer:"):
                if line.startswith(prefix):
                    line = line[len(prefix):].strip()
                    break
            if line:
                messages.append(line)
    return messages


def main(argv: Sequence[str] | None = None) -> int:
    """Run the CLI. Returns a process exit code."""
    parser = argparse.ArgumentParser(
        prog="bangla-property-lead-agent",
        description="Qualify Bangla/Banglish/English property leads, "
                    "one question at a time.",
    )
    parser.add_argument("--simulate", metavar="FILE",
                        help="simulate a transcript file (one lead message per line)")
    parser.add_argument("--json", action="store_true",
                        help="print the final qualification result as JSON")
    parser.add_argument("--version", action="version",
                        version=f"bangla-property-lead-agent {__version__}")
    args = parser.parse_args(argv)

    if args.simulate:
        try:
            messages = _read_transcript(args.simulate)
        except OSError as exc:
            print(f"error: cannot read {args.simulate}: {exc}", file=sys.stderr)
            return 2
        result = qualify(messages)
        if args.json:
            print(json.dumps(result, ensure_ascii=False, indent=2))
        else:
            for message, reply in zip(messages, result["replies"]):
                print(f"Lead : {message}")
                print(f"Agent: {reply}")
            print()
            print(result["handoff_summary"])
        return 0

    session = LeadSession()
    result = session.handle("")
    interactive = sys.stdin.isatty()
    if interactive:
        print("Bangla Property Lead Agent — type as the lead, Ctrl-D to finish.")
        print(f"Agent: {result['reply']}")
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        result = session.handle(line)
        print(f"Agent: {result['reply']}")
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print()
        print(result["handoff_summary"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
