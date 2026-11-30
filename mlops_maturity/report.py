"""Turn an assessment into a Markdown report, plain text or JSON."""

from __future__ import annotations

import json

from .assess import Assessment, Phase, load_framework

MARK = {"yes": "done", "partial": "partly", "no": "missing", "n/a": "not relevant"}


def bar(score: float | None, width: int = 10) -> str:
    if score is None:
        return "n/a"
    filled = round(score * width)
    return "█" * filled + "░" * (width - filled) + f" {score:.0%}"


def markdown(a: Assessment, steps: int = 8) -> str:
    reached = a.reached.name if a.reached else "not yet Initial"
    lines = [
        f"# MLOps maturity: {a.team}",
        "",
        f"**Current phase: {reached}.** A phase counts as reached when it and every phase before it "
        f"score at least {a.threshold:.0%}.",
        "",
        "| Phase | Goal | Score | Status |",
        "|---|---|---|---|",
    ]
    for r in a.results:
        status = "reached" if r.score is not None and r.score >= a.threshold else "in progress" if r.score else "not started"
        lines.append(f"| {r.phase.name} | {r.phase.goal} | `{bar(r.score)}` | {status} |")
    nxt = a.next_phase
    lines += ["", f"## What to do next{f' to reach {nxt.name}' if nxt else ''}", ""]
    todo = a.next_steps(steps)
    if not todo:
        lines.append("Every practice is in place. Keep reviewing lead time and costs per use case.")
    for i, (p, state) in enumerate(todo, 1):
        lines += [f"{i}. **{p.question}** ({MARK[state]}, {phase_name(a, p.phase)} phase)",
                  f"   - Why: {p.why}", f"   - How on AWS: {p.how}"]
    lines += ["", "## All practices", ""]
    for r in a.results:
        lines += [f"### {r.phase.name}", ""]
        lines += [f"- [{'x' if r.answers[p.id] in ('yes', 'n/a') else ' '}] {p.question} "
                  f"*({MARK[r.answers[p.id]]})*" for p in r.phase.practices]
        lines.append("")
    if a.unanswered:
        lines += [f"_{len(a.unanswered)} practices were not answered and count as missing._", ""]
    return "\n".join(lines)


def text(a: Assessment, steps: int = 5) -> str:
    reached = a.reached.name if a.reached else "not yet Initial"
    lines = [f"{a.team}: current phase {reached}", ""]
    lines += [f"  {r.phase.name:<11} {bar(r.score)}" for r in a.results]
    todo = a.next_steps(steps)
    if todo:
        lines += ["", "Next steps:"]
        lines += [f"  {i}. {p.question}" for i, (p, _) in enumerate(todo, 1)]
    return "\n".join(lines)


def as_json(a: Assessment) -> str:
    return json.dumps({
        "team": a.team,
        "threshold": a.threshold,
        "current_phase": a.reached.id if a.reached else None,
        "next_phase": a.next_phase.id if a.next_phase else None,
        "phases": {r.phase.id: r.score for r in a.results},
        "next_steps": [{"id": p.id, "phase": p.phase, "state": s} for p, s in a.next_steps()],
    }, indent=2)


def questionnaire(phases: list[Phase] | None = None) -> str:
    """An answers file to fill in, with every question as a comment."""
    phases = phases or load_framework()
    lines = ["# Answer each practice with: yes, partial, no or n/a", "team: Your team name", "answers:"]
    for ph in phases:
        lines += ["", f"  # --- {ph.name}: {ph.goal}"]
        for p in ph.practices:
            lines += [f"  # {p.question}", f"  {p.id}: no"]
    return "\n".join(lines) + "\n"


def phase_name(a: Assessment, phase_id: str) -> str:
    return next(r.phase.name for r in a.results if r.phase.id == phase_id)
