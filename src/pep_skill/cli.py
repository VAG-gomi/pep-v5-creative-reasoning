"""Command-line entry point for Muse and automation hosts."""
from __future__ import annotations

import argparse
import json
import sys
from .compiler import compile_concept


def main() -> int:
    parser = argparse.ArgumentParser(description="Compile a creative concept with PEP-v5")
    parser.add_argument("concept", nargs="?", help="creative concept; stdin is used when omitted")
    parser.add_argument("--no-runtime-state", action="store_true", help="omit detailed internal runtime state")
    args = parser.parse_args()
    concept = args.concept if args.concept is not None else sys.stdin.read()
    try:
        output = compile_concept(concept, include_runtime_state=not args.no_runtime_state)
    except (ValueError, RuntimeError) as exc:
        print(json.dumps({"error": str(exc), "contract_version": "1.0.0"}), file=sys.stderr)
        return 2
    print(json.dumps(output, indent=2, ensure_ascii=False))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
