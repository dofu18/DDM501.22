# Contributing

## Team responsibilities

Assign member names before implementation and keep this table current. The
project is designed for 3-4 members.

| Role | Member | Responsibilities |
|---|---|---|
| Data and ML | TBD | Data validation, EDA, features, training/evaluation, MLflow, explainability and fairness |
| Serving and Backend | TBD | FastAPI, request validation, container image, API/integration tests |
| MLOps and DevOps | TBD | Docker Compose, MLflow, Prometheus/Grafana, drift/retraining, GitHub Actions |
| QA and Documentation | TBD | Data/model tests, README, architecture, user guide, presentation |

For a three-person team, combine QA/Documentation with MLOps/DevOps or
distribute those tasks. Every member should make meaningful contributions,
review changes, and participate in the final presentation/demo.

## Workflow

- Create a short-lived branch per task, e.g. `feat/temporal-split`,
  `fix/api-validation`, or `docs/setup`.
- Keep pull requests focused. Describe the change, link its issue when
  applicable, and include relevant test results. Request at least one teammate
  review before merging.
- Use concise, imperative commit messages. Recommended prefixes: `feat:`,
  `fix:`, `test:`, `docs:`, and `chore:`.
- Update documentation when setup, data handling, API behavior, architecture,
  monitoring, or evaluation changes.

## Modeling and data rules

- Keep raw Kaggle data, credentials, `.env` files, generated model binaries,
  and other large/private artifacts out of Git.
- Use chronological splits based on `TransactionDT`; do not shuffle across
  time for final evaluation.
- Fit preprocessing/encoders on training data only. Do not use future
  information in time-dependent features.
- Do not use `TransactionID` as a model feature or the unlabeled competition
  test set to calculate AUPRC or choose a threshold.
- Log parameters, data/split details, and metrics to MLflow for reproducibility.
- Add or update focused tests for behavior changes and run relevant checks
  before requesting review.
