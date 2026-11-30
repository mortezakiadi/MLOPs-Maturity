import json
from pathlib import Path

import pytest
import yaml

from mlops_maturity import assess, load_framework
from mlops_maturity.cli import cmd_interactive, build_parser, main
from mlops_maturity.report import as_json, markdown, questionnaire

EXAMPLES = Path(__file__).resolve().parent.parent / "examples"


def all_ids(phase=None):
    return [p.id for ph in load_framework() for p in ph.practices if phase in (None, ph.id)]


def test_framework_has_four_phases_in_order():
    assert [p.id for p in load_framework()] == ["initial", "repeatable", "reliable", "scalable"]
    assert len(all_ids()) == len(set(all_ids()))


def test_everything_yes_reaches_scalable():
    a = assess({i: "yes" for i in all_ids()})
    assert a.reached.id == "scalable" and a.next_phase is None and a.next_steps() == []


def test_nothing_answered_is_before_initial():
    a = assess({})
    assert a.reached is None and a.next_phase.id == "initial"
    assert len(a.unanswered) == len(all_ids())


def test_phases_must_be_reached_in_order():
    # Perfect on Reliable but weak on Repeatable: still only Initial.
    answers = {i: "yes" for i in all_ids("initial") + all_ids("reliable")}
    answers.update({i: "no" for i in all_ids("repeatable")})
    assert assess(answers).reached.id == "initial"


def test_partial_counts_half_and_na_is_skipped():
    ids = all_ids("initial")
    a = assess({ids[0]: "yes", ids[1]: "partial", ids[2]: "n/a", ids[3]: "no"})
    assert a.results[0].score == pytest.approx(0.5)


def test_yaml_booleans_are_understood():
    data = yaml.safe_load("secure-notebooks: yes\nnotebooks-in-git: no\n")
    a = assess(data)
    assert a.results[0].answers["secure-notebooks"] == "yes"
    assert a.results[0].answers["notebooks-in-git"] == "no"


def test_next_steps_put_earlier_phases_and_missing_items_first():
    a = assess(yaml.safe_load((EXAMPLES / "startup_team.yaml").read_text()))
    steps = a.next_steps()
    assert a.reached.id == "initial" and a.next_phase.id == "repeatable"
    assert all(p.phase == "repeatable" for p, _ in steps)
    states = [s for _, s in steps]
    assert states == sorted(states, key=lambda s: 0 if s == "no" else 1)


def test_unknown_ids_and_bad_answers_are_errors():
    with pytest.raises(ValueError):
        assess({"made-up-practice": "yes"})
    with pytest.raises(ValueError):
        assess({"secure-notebooks": "maybe"})


def test_threshold_changes_the_result():
    data = yaml.safe_load((EXAMPLES / "enterprise_team.yaml").read_text())
    assert assess(data, threshold=0.8).reached.id == "reliable"
    assert assess(data, threshold=0.95).reached.id == "initial"


def test_reports_render():
    a = assess(yaml.safe_load((EXAMPLES / "enterprise_team.yaml").read_text()))
    md = markdown(a)
    assert md.startswith("# MLOps maturity: Example enterprise platform team")
    assert "Current phase: Reliable" in md and "to reach Scalable" in md
    assert json.loads(as_json(a))["current_phase"] == "reliable"


def test_questionnaire_round_trips():
    data = yaml.safe_load(questionnaire())
    assert set(data["answers"]) == set(all_ids())
    assert assess(data).reached is None


def test_cli_assess_and_bad_file(tmp_path, capsys):
    assert main(["assess", str(EXAMPLES / "startup_team.yaml")]) == 0
    assert "current phase Initial" in capsys.readouterr().out
    bad = tmp_path / "bad.yaml"
    bad.write_text("secure-notebooks: sometimes\n")
    assert main(["assess", str(bad)]) == 2


def test_interactive_mode(capsys):
    replies = iter(["Team X"] + ["y"] * len(all_ids("initial")) + ["n"] * 100)
    args = build_parser().parse_args(["interactive"])
    cmd_interactive(args, ask=lambda prompt: next(replies))
    assert "Team X: current phase Initial" in capsys.readouterr().out
