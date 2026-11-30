# MLOps Maturity

Where is your team on the road from a first notebook to ML at enterprise scale, and what should it do next?

This repo turns the four-phase roadmap from the AWS article [MLOps foundation roadmap for enterprises with Amazon SageMaker](https://aws.amazon.com/blogs/machine-learning/mlops-foundation-roadmap-for-enterprises-with-amazon-sagemaker/) into two things: my diagrams of each phase, and a **self-assessment tool**. The tool scores a team against 28 concrete practices and gives back a prioritised list of gaps, each with why it matters and how teams usually close it on AWS.

## Quick start

```bash
git clone https://github.com/mortezakiadi/MLOPs-Maturity.git
cd MLOPs-Maturity
pip install -e .

mlops-maturity interactive                       # answer in the terminal
# or
mlops-maturity questions > answers.yaml          # fill in yes / partial / no / n/a
mlops-maturity assess answers.yaml
mlops-maturity assess answers.yaml --format markdown --out report.md
```

```text
$ mlops-maturity assess examples/startup_team.yaml
Example startup team: current phase Initial

  Initial     ██████████ 100%
  Repeatable  ████░░░░░░ 39%
  Reliable    ░░░░░░░░░░ 0%
  Scalable    ░░░░░░░░░░ 0%

Next steps:
  1. Do you use feature and develop branches, deploy only through CI/CD, and keep feature-branch models in separate model groups?
  2. Is ML data in S3 laid out in a standard way, partitioned by build ID, with lifecycle rules for branch data?
  3. Are experimentation, development, tooling and the data lake in separate AWS accounts?
  ...
```

See the full Markdown reports for two example teams: [a startup](examples/startup_team_report.md) and [an enterprise platform team](examples/enterprise_team_report.md).

## How the score works

- Each practice is answered **yes** (1 point), **partial** (½), **no** (0) or **n/a** (left out).
- A phase's score is its points divided by the practices that apply.
- A team **reaches** a phase when that phase and every phase before it score at least 80%. You can change this with `--threshold`. A strong Reliable score doesn't count while Repeatable is weak, because promotion gates built on hand-run training don't hold.
- **Next steps** list the gaps up to the next phase, earliest phase first, with missing practices before partial ones.

## The four phases

| Phase | Goal | Practices checked |
|---|---|---|
| **Initial** | Prove ML can solve the business problem, safely | secure notebooks behind VPC endpoints, code in Git, managed data prep, a proven use case |
| **Repeatable** | Turn notebooks into pipelines and separate environments | SageMaker Pipelines, modular tested steps, model registry, standard CI/CD, branching, auditable S3 layout, separate accounts, governed data lake, monitoring baselines |
| **Reliable** | Test properly and promote with approvals and rollback | pre-prod account, event-driven promotion, approval gates, integration and load tests, business tests, blue/green or canary, auto-rollback, drift monitoring, results back to the data lake |
| **Scalable** | Onboard many teams quickly with secure environments created automatically | project templates, account vending, per-team accounts, durable vs ephemeral accounts, a governance account, onboarding in days |

The full list, with the reasoning and the AWS services for each practice, is in [`mlops_maturity/framework.yaml`](mlops_maturity/framework.yaml). To score against your organisation's own standards, copy that file, edit it and pass it with `--framework my_framework.yaml`.

## My diagrams of each phase

### Initial phase
![Initial phase](https://github.com/user-attachments/assets/80a6e4b0-a1c6-473e-a772-c5884c461f29)

### Repeatable phase
![Repeatable phase](https://github.com/user-attachments/assets/823a684a-f242-4c5e-9707-5a28cb7520eb)

### Reliable phase
![Reliable phase](https://github.com/user-attachments/assets/bd022e19-b4db-42c2-92a8-f4fdd29ac03b)

### Scalable phase
![Scalable phase](https://github.com/user-attachments/assets/583dce47-78c2-4e2f-a9bd-ff2c86804547)

## Use it from Python

```python
from mlops_maturity import assess, load_answers

result = assess(load_answers("answers.yaml"))
print(result.reached.name, [p.id for p, _ in result.next_steps(3)])
```

## Project layout

```
mlops_maturity/
  framework.yaml   the phases and 28 practices: question, why, how on AWS
  assess.py        scoring, phase gating and next steps
  report.py        text, Markdown and JSON reports, and the blank questionnaire
  cli.py           mlops-maturity questions | assess | interactive
examples/          two example teams with their generated reports, and a blank answers file
tests/
```

## Tests

```bash
pip install -e '.[dev]' && pytest
```
