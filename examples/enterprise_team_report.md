# MLOps maturity: Example enterprise platform team

**Current phase: Reliable.** A phase counts as reached when it and every phase before it score at least 80%.

| Phase | Goal | Score | Status |
|---|---|---|---|
| Initial | Prove that ML can solve the business problem, safely. | `██████████ 100%` | reached |
| Repeatable | Turn notebooks into automated pipelines and separate environments. | `█████████░ 94%` | reached |
| Reliable | Test properly and promote to production with approvals and rollback. | `█████████░ 94%` | reached |
| Scalable | Onboard many teams and use cases quickly, with secure environments created automatically. | `███░░░░░░░ 33%` | in progress |

## What to do next to reach Scalable

1. **Is ML data in S3 laid out in a standard way, partitioned by build ID, with lifecycle rules for branch data?** (partly, Repeatable phase)
   - Why: You can trace any model back to the exact data it saw, and old branch data does not pile up.
   - How on AWS: S3 prefixes per build ID, S3 lifecycle policies.
2. **Do you run integration, load and ML tests, including the infrastructure that calls the model?** (partly, Reliable phase)
   - Why: A good model behind a broken API or an overloaded endpoint is still an outage.
   - How on AWS: Tests against EventBridge, Lambda and API Gateway in pre-prod; load tests on endpoints.
3. **Does IT create and decommission MLOps accounts automatically, with ownership recorded in a catalog?** (missing, Scalable phase)
   - Why: New teams get a secure environment on demand, and nothing is left running without an owner.
   - How on AWS: CloudFormation or CDK account templates, metadata in DynamoDB, IAM roles per team.
4. **Is there a central governance account that holds the infrastructure code, the template catalog and the ownership records?** (missing, Scalable phase)
   - Why: One place to change the standards for every team at once.
   - How on AWS: An advanced analytics governance account managed by IT.
5. **Can a new use case go from approved idea to a production pipeline in days?** (missing, Scalable phase)
   - Why: This is the outcome the earlier phases exist to deliver.
   - How on AWS: Measure lead time per project and review it each quarter.
6. **Can a team start a new ML project from a template that creates its repositories and CI/CD automatically?** (partly, Scalable phase)
   - Why: Templates cut set-up from weeks to days and keep every project on the same standards.
   - How on AWS: Custom SageMaker Projects templates published through AWS Service Catalog.
7. **Does each team get its own experimentation, dev, pre-prod and prod accounts where data access or billing needs isolation?** (partly, Scalable phase)
   - Why: Teams move independently and costs land with the right owner.
   - How on AWS: Per-team account sets created from the same templates.

## All practices

### Initial

- [x] Do data scientists experiment in a managed, secured notebook environment that reaches AWS services through VPC endpoints? *(done)*
- [x] Are notebooks and experiment code stored and versioned in Git? *(done)*
- [x] Is data prepared with managed tools on controlled snapshots rather than copied to laptops? *(done)*
- [x] Has at least one model shown it can solve a specific business problem with measurable results? *(done)*

### Repeatable

- [x] Are preprocessing, training, evaluation and model registration automated as a pipeline? *(done)*
- [x] Has notebook code been split into modular pipeline steps that each do one task and have unit tests? *(done)*
- [x] Are trained models versioned in a model registry together with their metrics and lineage? *(done)*
- [x] Do ML projects share a standard repository layout and CI/CD pipeline with validation, container builds and tests? *(done)*
- [x] Do you use feature and develop branches, deploy only through CI/CD, and keep feature-branch models in separate model groups? *(done)*
- [ ] Is ML data in S3 laid out in a standard way, partitioned by build ID, with lifecycle rules for branch data? *(partly)*
- [x] Are experimentation, development, tooling and the data lake in separate AWS accounts? *(done)*
- [x] Is the data lake catalogued and governed, with ML pipelines reading production data read-only? *(done)*
- [x] Does the training pipeline produce data and model quality baselines for monitoring? *(done)*

### Reliable

- [x] Are models and their serving infrastructure validated in a pre-production account that mirrors production? *(done)*
- [x] Is promotion triggered automatically by a model registry status change or a push to the deployment repository? *(done)*
- [x] Does a lead data scientist (and optionally the product owner) approve before production? *(done)*
- [ ] Do you run integration, load and ML tests, including the infrastructure that calls the model? *(partly)*
- [x] Do analysts run statistical tests on model output before production approval? *(not relevant)*
- [x] Do production deployments use blue/green, canary or A/B strategies? *(done)*
- [x] Does a failed deployment roll back automatically to the last stable state? *(done)*
- [x] Is the production model monitored for data and quality drift with alerts that someone acts on? *(done)*
- [x] Are batch or asynchronous inference results written back to the data lake? *(done)*

### Scalable

- [ ] Can a team start a new ML project from a template that creates its repositories and CI/CD automatically? *(partly)*
- [ ] Does IT create and decommission MLOps accounts automatically, with ownership recorded in a catalog? *(missing)*
- [ ] Does each team get its own experimentation, dev, pre-prod and prod accounts where data access or billing needs isolation? *(partly)*
- [x] Are durable accounts (data lake, tooling) kept separate from ephemeral per-project accounts? *(done)*
- [ ] Is there a central governance account that holds the infrastructure code, the template catalog and the ownership records? *(missing)*
- [ ] Can a new use case go from approved idea to a production pipeline in days? *(missing)*

