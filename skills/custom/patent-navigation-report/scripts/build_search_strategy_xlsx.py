#!/usr/bin/env python3
"""Validate the canonical search ledger and generate its two-sheet workbook."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from search_strategy_io import load_ledger, validate_ledger, write_workbook


def main() -> int:
    parser = argparse.ArgumentParser(
        description="从 search_log.json 生成 search_strategy.xlsx"
    )
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    try:
        ledger = load_ledger(args.input)
    except ValueError as error:
        print(f"ERROR {error}", file=sys.stderr)
        return 1
    errors = validate_ledger(ledger)
    if errors:
        for error in errors:
            print(f"ERROR {error}", file=sys.stderr)
        return 1
    write_workbook(ledger, args.output)
    print(f"已生成：{args.output}")
    print(f"检索记录：{len(ledger['searches'])} 条")
    print(f"专利记录：{len(ledger['patents'])} 条")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
