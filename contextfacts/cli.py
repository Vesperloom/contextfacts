"""ContextFacts CLI.

    contextfacts label <path> [--format text|markdown|json|svg] [-o FILE]
    contextfacts compare <a> <b>
    contextfacts <path>            (shorthand for label)
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from .core import load_labels
from .render import render_compare, render_json, render_markdown, render_svg, render_text


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="contextfacts",
        description=(
            "Nutrition-Facts-style labels for MCP servers, agent skills and "
            "prompts: how many tokens they eat before you type a word, what "
            "the ingredients are, and what they can do to your machine."
        ),
    )
    parser.add_argument("--version", action="version", version=f"contextfacts {__version__}")
    sub = parser.add_subparsers(dest="command")

    label_p = sub.add_parser("label", help="make a Context Facts label")
    label_p.add_argument("path", help="tools/list JSON, MCP config JSON, skill folder, or any text file")
    label_p.add_argument("--format", choices=["text", "markdown", "json", "svg"], default="text")
    label_p.add_argument("--context", type=int, default=200_000,
                         help="context window size for %% daily value (default 200000)")
    label_p.add_argument("-o", "--output", help="write to this file instead of stdout")

    compare_p = sub.add_parser("compare", help="compare two labels side by side")
    compare_p.add_argument("a")
    compare_p.add_argument("b")
    compare_p.add_argument("--context", type=int, default=200_000)
    return parser


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] not in {"label", "compare", "-h", "--help", "--version"}:
        argv.insert(0, "label")
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command not in {"label", "compare"}:
        parser.print_help()
        return 2

    paths = [args.path] if args.command == "label" else [args.a, args.b]
    for raw in paths:
        if not Path(raw).exists():
            print(f"contextfacts: path does not exist: {raw}", file=sys.stderr)
            return 2

    if args.command == "compare":
        a = load_labels(Path(args.a), args.context)[0]
        b = load_labels(Path(args.b), args.context)[0]
        sys.stdout.write(render_compare(a, b))
        return 0

    labels = load_labels(Path(args.path), args.context)
    if args.format == "json":
        output = render_json(labels)
    elif args.format == "svg":
        output = render_svg(labels[0])
    elif args.format == "markdown":
        output = "\n".join(render_markdown(label) for label in labels)
    else:
        output = "\n".join(render_text(label) for label in labels)

    if args.output:
        Path(args.output).write_text(output, encoding="utf-8")
        print(f"contextfacts: label written to {args.output}")
    else:
        sys.stdout.write(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
