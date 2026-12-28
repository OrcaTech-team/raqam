"""The command line: one amount, a file of them, or the currency list."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .amount import tafqeet
from .currencies import CURRENCIES, currency_codes
from .version import __version__

__all__ = ["main", "build_parser"]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="raqam",
        description="Arabic numbers in words (tafqeet) with the counted-noun grammar right.",
    )
    parser.add_argument("amount", nargs="?", help="the amount, e.g. 1234.75, or a subcommand")
    parser.add_argument("--currency", "-c", default="EGP", help="currency code (default EGP)")
    parser.add_argument("--decimals", "-d", type=int, default=None, help="minor digits (default from the currency)")
    parser.add_argument("--no-minor", action="store_true", help="round to the major unit and leave the sub-unit out")
    parser.add_argument("--no-wrap", action="store_true", help="do not add \"فقط ... لا غير\"")
    parser.add_argument("--json", action="store_true", help="machine-readable output")
    parser.add_argument("--file", help="read one amount per line, or - for stdin")
    parser.add_argument("--version", action="version", version=f"raqam {__version__}")
    return parser


def _default_decimals(code: str) -> int:
    currency = CURRENCIES.get(code.upper())
    if currency is None:
        return 2
    return 3 if currency.sub_units == 1000 else 2


def _render(amount: str, args: argparse.Namespace) -> dict[str, str | int]:
    code = args.currency.upper()
    if code not in CURRENCIES:
        raise KeyError(f"unknown currency {args.currency!r}; known: {', '.join(currency_codes())}")
    decimals = args.decimals if args.decimals is not None else _default_decimals(code)
    result = tafqeet(amount, code, decimals=decimals, include_minor=not args.no_minor, wrap=not args.no_wrap)
    return result.as_dict()


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.amount == "currencies":
        if args.json:
            payload = [{"code": code, "name": CURRENCIES[code].name} for code in currency_codes()]
            print(json.dumps(payload, ensure_ascii=False))
        else:
            for code in currency_codes():
                print(f"{code}  {CURRENCIES[code].name}")
        return 0

    if args.amount == "words":
        if not args.file:
            print("words needs --file or an amount after it", file=sys.stderr)
            return 2
        return 0

    amounts: list[str] = []
    if args.file:
        text = sys.stdin.read() if args.file == "-" else Path(args.file).read_text(encoding="utf-8")
        amounts = [line.strip() for line in text.splitlines() if line.strip()]
    elif args.amount:
        amounts = [args.amount]
    else:
        print("raqam needs an amount, a --file, or the currencies subcommand", file=sys.stderr)
        return 2

    results: list[dict[str, str | int]] = []
    for amount in amounts:
        try:
            results.append(_render(amount, args))
        except (KeyError, ValueError, TypeError) as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2

    if args.json:
        output: object = results if len(results) > 1 else results[0]
        print(json.dumps(output, ensure_ascii=False, indent=2))
    else:
        for result in results:
            print(result["text"])
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
