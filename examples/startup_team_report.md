# MLOps maturity: Example startup team

**Current phase: Initial.** A phase counts as reached when it and every phase before it score at least 80%.

| Phase | Goal | Score | Status |
|---|---|---|---|
| Initial | Prove that ML can solve the business problem, safely. | `██████████ 100%` | reached |
| Repeatable | Turn notebooks into automated pipelines and separate environments. | `████░░░░░░ 39%` | in progress |
| Reliable | Test properly and promote to production with approvals and rollback. | `░░░░░░░░░░ 0%` | not started |
| Scalable | Onboard many teams and use cases quickly, with secure environments created automatically. | `░░░░░░░░░░ 0%` | not started |

## What to do next to reach Repeatable

1. **Do you use feature and develop branches, deploy only through CI/CD, and keep feature-branch models in separate model groups?** (missing, Repeatable phase)
   - Why: Experiments on branches must never be mistaken for, or overwrite, the main model.
   - How on AWS: Branch-triggered pipelines; feature-branch model groups removed at merge.
2. **Is ML data in S3 laid out in a standard way, partitioned by build ID, with lifecycle rules for branch data?** (missing, Repeatable phase)
   - Why: You can trace any model back to the exact data it saw, and old branch data does not pile up.
   - How on AWS: S3 prefixes per build ID, S3 lifecycle policies.
3. **Are experimentation, development, tooling and the data lake in separate AWS accounts?** (missing, Repeatable phase)
   - Why: Account boundaries limit the blast radius of mistakes and make permissions simpler.
   - How on AWS: AWS Organizations; experimentation may reach the internet, dev may not and has restricted console access.
4. **Does the training pipeline produce data and model quality baselines for monitoring?** (missing, Repeatable phase)
   - Why: Drift can only be detected against a known starting point.
   - How on AWS: SageMaker Model Monitor baseline jobs as a pipeline step.
5. **Has notebook code been split into modular pipeline steps that each do one task and have unit tests?** (partly, Repeatable phase)
   - Why: Small steps can be tested, reused and debugged on their own.
   - How on AWS: One script per step; data scientists own step logic and tests, ML engineers own error handling and coverage.
6. **Do ML projects share a standard repository layout and CI/CD pipeline with validation, container builds and tests?** (partly, Repeatable phase)
   - Why: A shared structure makes every project familiar and every change checked the same way.
   - How on AWS: AWS CodePipeline or GitHub Actions, images in Amazon ECR.
7. **Is the data lake catalogued and governed, with ML pipelines reading production data read-only?** (partly, Repeatable phase)
   - Why: Pipelines need real data without the risk of changing it.
   - How on AWS: AWS Glue Data Catalog and AWS Lake Formation permissions.

## All practices

### Initial

- [x] Do data scientists experiment in a managed, secured notebook environment that reaches AWS services through VPC endpoints? *(done)*
- [x] Are notebooks and experiment code stored and versioned in Git? *(done)*
- [x] Is data prepared with managed tools on controlled snapshots rather than copied to laptops? *(done)*
- [x] Has at least one model shown it can solve a specific business problem with measurable results? *(done)*

### Repeatable

- [x] Are preprocessing, training, evaluation and model registration automated as a pipeline? *(done)*
- [ ] Has notebook code been split into modular pipeline steps that each do one task and have unit tests? *(partly)*
- [x] Are trained models versioned in a model registry together with their metrics and lineage? *(done)*
- [ ] Do ML projects share a standard repository layout and CI/CD pipeline with validation, container builds and tests? *(partly)*
- [ ] Do you use feature and develop branches, deploy only through CI/CD, and keep feature-branch models in separate model groups? *(missing)*
- [ ] Is ML data in S3 laid out in a standard way, partitioned by build ID, with lifecycle rules for branch data? *(missing)*
- [ ] Are experimentation, development, tooling and the data lake in separate AWS accounts? *(missing)*
- [ ] Is the data lake catalogued and governed, with ML pipelines reading production data read-only? *(partly)*
- [ ] Does the training pipeline produce data and model quality baselines for monitoring? *(missing)*

### Reliable

- [ ] Are models and their serving infrastructure validated in a pre-production account that mirrors production? *(missing)*
- [ ] Is promotion triggered automatically by a model registry status change or a push to the deployment repository? *(missing)*
- [ ] Does a lead data scientist (and optionally the product owner) approve before production? *(missing)*
- [ ] Do you run integration, load and ML tests, including the infrastructure that calls the model? *(missing)*
- [ ] Do analysts run statistical tests on model output before production approval? *(missing)*
- [ ] Do production deployments use blue/green, canary or A/B strategies? *(missing)*
- [ ] Does a failed deployment roll back automatically to the last stable state? *(missing)*
- [ ] Is the production model monitored for data and quality drift with alerts that someone acts on? *(missing)*
- [ ] Are batch or asynchronous inference results written back to the data lake? *(missing)*

### Scalable

- [ ] Can a team start a new ML project from a template that creates its repositories and CI/CD automatically? *(missing)*
- [ ] Does IT create and decommission MLOps accounts automatically, with ownership recorded in a catalog? *(missing)*
- [ ] Does each team get its own experimentation, dev, pre-prod and prod accounts where data access or billing needs isolation? *(missing)*
- [ ] Are durable accounts (data lake, tooling) kept separate from ephemeral per-project accounts? *(missing)*
- [ ] Is there a central governance account that holds the infrastructure code, the template catalog and the ownership records? *(missing)*
- [ ] Can a new use case go from approved idea to a production pipeline in days? *(missing)*

_15 practices were not answered and count as missing._

