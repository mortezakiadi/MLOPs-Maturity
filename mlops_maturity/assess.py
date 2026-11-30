"""Score a team's answers against the four phases and work out what to do next."""

from __future__ import annotations

from dataclasses import dataclass, field
from importlib import resources
from pathlib import Path

import yaml

ANSWER_VALUES = {"yes": 1.0, "partial": 0.5, "no": 0.0}
SKIP = "n/a"


@dataclass(frozen=True)
class Practice:
    id: str
    question: str
    why: str
    how: str
    phase: str


@dataclass(frozen=True)
class Phase:
    id: str
    name: str
    goal: str
    practices: tuple[Practice, ...]


@dataclass
class PhaseResult:
    phase: Phase
    score: float | None            # None when every practice was marked n/a
    answers: dict[str, str]

    @property
    def gaps(self) -> list[Practice]:
        return [p for p in self.phase.practices if self.answers.get(p.id) in ("no", "partial")]


@dataclass
class Assessment:
    team: str
    threshold: float
    results: list[PhaseResult]
    unanswered: list[str] = field(default_factory=list)

    @property
    def reached(self) -> Phase | None:
        """The highest phase where it and every phase before it meet the threshold."""
        reached = None
        for r in self.results:
            if r.score is not None and r.score < self.threshold:
                break
            reached = r.phase
        return reached

    @property
    def next_phase(self) -> Phase | None:
        phases = [r.phase for r in self.results]
        if self.reached is None:
            return phases[0]
        i = phases.index(self.reached)
        return phases[i + 1] if i + 1 < len(phases) else None

    def next_steps(self, limit: int | None = None) -> list[tuple[Practice, str]]:
        """Gaps to close, earliest phase first, missing before partial."""
        stop = self.next_phase.id if self.next_phase else self.results[-1].phase.id
        steps: list[tuple[Practice, str]] = []
        for r in self.results:
            ordered = sorted(r.gaps, key=lambda p: 0 if r.answers[p.id] == "no" else 1)
            steps += [(p, r.answers[p.id]) for p in ordered]
            if r.phase.id == stop:
                break
        return steps[:limit] if limit else steps


def load_framework(path: str | Path | None = None) -> list[Phase]:
    text = Path(path).read_text() if path else resources.files("mlops_maturity").joinpath("framework.yaml").read_text()
    data = yaml.safe_load(text)
    phases = []
    for ph in data["phases"]:
        practices = tuple(Practice(phase=ph["id"], **p) for p in ph["practices"])
        phases.append(Phase(id=ph["id"], name=ph["name"], goal=ph["goal"], practices=practices))
    ids = [p.id for ph in phases for p in ph.practices]
    if len(ids) != len(set(ids)):
        raise ValueError("practice ids must be unique")
    return phases


def normalise(value) -> str:
    if value is True:
        return "yes"
    if value is False or value is None:
        return "no"
    text = str(value).strip().lower()
    if text in ANSWER_VALUES or text == SKIP:
        return text
    raise ValueError(f"answer must be yes, partial, no or n/a, not {value!r}")


def assess(answers: dict, phases: list[Phase] | None = None, threshold: float = 0.8) -> Assessment:
    """``answers`` maps practice id to yes / partial / no / n/a. Missing answers count as no."""
    phases = phases or load_framework()
    team = str(answers.get("team", "Your team"))
    raw = answers.get("answers", answers)
    known = {p.id for ph in phases for p in ph.practices}
    unknown = set(raw) - known - {"team"}
    if unknown:
        raise ValueError(f"unknown practice ids: {sorted(unknown)}")
    results, unanswered = [], []
    for ph in phases:
        given = {}
        for p in ph.practices:
            if p.id not in raw:
                unanswered.append(p.id)
            given[p.id] = normalise(raw.get(p.id))
        counted = [ANSWER_VALUES[v] for v in given.values() if v != SKIP]
        score = sum(counted) / len(counted) if counted else None
        results.append(PhaseResult(ph, score, given))
    return Assessment(team=team, threshold=threshold, results=results, unanswered=unanswered)


def load_answers(path: str | Path) -> dict:
    data = yaml.safe_load(Path(path).read_text()) or {}
    if not isinstance(data, dict):
        raise ValueError("answers file must be a mapping of practice id to answer")
    return data
