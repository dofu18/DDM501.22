# Local data

Join the IEEE-CIS Fraud Detection Kaggle competition and download these files
to this directory, or pass their containing directory to `src/data/eda.py` with
`--data-dir`:

- `train_transaction.csv`
- `train_identity.csv`
- `test_transaction.csv`
- `test_identity.csv`
- `sample_submission.csv`

These files are intentionally not tracked by Git. Never commit Kaggle API
tokens or other credentials. `sample_submission.csv` is only a submission
template; it is not labeled training data. The competition test set is
unlabeled and must not be used to calculate evaluation metrics.
