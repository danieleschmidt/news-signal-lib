"""
CLI: news-signal score --symbol AAPL --signals sentiment,momentum,confluence
"""
from __future__ import annotations

import argparse
import sys
import json

from .pipeline import SignalPipeline
from .output.formatter import to_markdown, to_json


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="news-signal",
        description="News Sentiment and Trading Signal Library CLI",
    )
    sub = parser.add_subparsers(dest="command")

    score_cmd = sub.add_parser("score", help="Score a symbol with selected signals")
    score_cmd.add_argument(
        "--symbol", "-s", required=True, help="Ticker symbol (e.g. AAPL)"
    )
    score_cmd.add_argument(
        "--signals",
        default="sentiment,momentum,regime,confluence",
        help="Comma-separated signal list (default: sentiment,momentum,regime,confluence)",
    )
    score_cmd.add_argument(
        "--format",
        choices=["json", "markdown", "text"],
        default="text",
        help="Output format",
    )
    score_cmd.add_argument(
        "--vix",
        type=float,
        default=None,
        help="Override VIX value (skips live fetch)",
    )
    return parser


def cmd_score(args: argparse.Namespace) -> int:
    signal_names = [s.strip() for s in args.signals.split(",") if s.strip()]

    pipeline = SignalPipeline(signals=signal_names)

    result = pipeline.run(
        symbol=args.symbol.upper(),
        vix=args.vix,
    )

    if args.format == "json":
        print(to_json(result, indent=2))
    elif args.format == "markdown":
        print(to_markdown(result))
    else:
        print(f"Symbol       : {result.symbol}")
        print(f"Direction    : {result.direction.value}")
        print(f"Confidence   : {result.confidence:.1%}")
        print(f"Regime       : {result.regime.value if result.regime else 'N/A'}")
        print(f"Pos. Mult.   : {result.position_multiplier:.2f}")
        print()
        for s in result.signals:
            err = s.metadata.get("error")
            status = f" [ERROR: {err}]" if err else ""
            print(f"  {s.signal_name:20s} {s.direction.value:12s} conf={s.confidence:.1%}{status}")

    return 0


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "score":
        return cmd_score(args)

    parser.print_help()
    return 1


def entrypoint():
    sys.exit(main())


if __name__ == "__main__":
    entrypoint()
