"""Command line.

    mlops-maturity questions > answers.yaml     # a file to fill in
    mlops-maturity assess answers.yaml          # score it
    mlops-maturity assess answers.yaml --format markdown --out report.md
    mlops-maturity interactive                  # answer in the terminal
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import report
from .assess import assess, load_answers, load_framework, normalise


def cmd_questions(args) -> int:
    sys.stdout.write(report.questionnaire(load_framework(args.framework)))
    return 0


def render(assessment, fmt: str) -> str:
    return {"markdown": report.markdown, "text": report.text, "json": report.as_json}[fmt](assessment)


def emit(content: str, out: str | None) -> None:
    if out:
        Path(out).write_text(content + "\n")
        print(f"wrote {out}", file=sys.stderr)
    else:
        print(content)


def cmd_assess(args) -> int:
    result = assess(load_answers(args.answers), load_framework(args.framework), args.threshold)
    emit(render(result, args.format), args.out)
    return 0


def cmd_interactive(args, ask=input) -> int:
    phases = load_framework(args.framework)
    answers = {"team": ask("Team name: ").strip() or "Your team", "answers": {}}
    for ph in phases:
        print(f"\n{ph.name}: {ph.goal}")
        for p in ph.practices:
            while True:
                reply = ask(f"  {p.question}\n  [y]es / [p]artial / [n]o / n/a: ").strip().lower()
                reply = {"y": "yes", "p": "partial", "n": "no"}.get(reply, reply)
                try:
                    answers["answers"][p.id] = normalise(reply)
                    break
                except ValueError:
                    print("  Please answer y, p, n or n/a.")
    emit(render(assess(answers, phases, args.threshold), args.format), args.out)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="mlops-maturity", description="Where is your team on the MLOps maturity roadmap?")
    parser.add_argument("--framework", help="use your own framework YAML instead of the built-in one")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("questions", help="print an answers file to fill in").set_defaults(func=cmd_questions)

    def output_options(p):
        p.add_argument("--format", choices=["text", "markdown", "json"], default="text")
        p.add_argument("--out", help="write the report to a file")
        p.add_argument("--threshold", type=float, default=0.8, help="score needed to count a phase as reached")

    a = sub.add_parser("assess", help="score an answers file")
    a.add_argument("answers")
    output_options(a)
    a.set_defaults(func=cmd_assess)

    i = sub.add_parser("interactive", help="answer the questions in the terminal")
    output_options(i)
    i.set_defaults(func=cmd_interactive)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except ValueError as err:
        print(f"error: {err}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
