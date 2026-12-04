# IEEE-CIS Fraud Detection System

DDM501 MLOps final project (Topic 5): a transaction-fraud scoring service with
time-aware model evaluation, serving, monitoring, and retraining.

## Project layout

- `src/data/`: data inspection and ingestion
- `src/features/`: feature engineering
- `src/training/`: model training and evaluation
- `src/serving/`: prediction API
- `src/monitoring/`: metrics and drift monitoring
- `src/replayer/`: time-ordered transaction replay
- `tests/`: unit, integration, data-quality, and model-validation tests
- `monitoring/`: Prometheus and Grafana configuration
- `reports/eda/`: generated EDA report, tables, and charts

## Run the initial EDA

The EDA reads transaction files in chunks to avoid loading the full dataset
into memory. Keep the Kaggle CSV files outside Git. By default, the script
looks for them in `../ieee-fraud-detection/`, next to this project directory.
You can supply another location with `--data-dir`.

From the project directory in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python src/data/eda.py
```

For a custom data location:

```powershell
python src/data/eda.py --data-dir "D:\path\to\ieee-fraud-detection"
```

The report and outputs are written to `reports/eda/` by default. This EDA
describes the labeled training set; it does not use the unlabeled Kaggle test
set to calculate model metrics.

## Data access

Join the [IEEE-CIS Fraud Detection competition](https://www.kaggle.com/competitions/ieee-fraud-detection)
on Kaggle before downloading data. See [`data/README.md`](data/README.md) for
the expected local files and data-handling rules.
