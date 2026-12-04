"""Memory-conscious exploratory analysis for the IEEE-CIS CSV files."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DATA_DIR = PROJECT_ROOT.parent / "ieee-fraud-detection"
DEFAULT_REPORT_DIR = PROJECT_ROOT / "reports" / "eda"
CHUNK_SIZE = 30_000
CATEGORY_COLUMNS = [
    "ProductCD",
    "card4",
    "card6",
    "P_emaildomain",
    "R_emaildomain",
]
SAMPLE_COLUMNS = [
    "TransactionDT",
    "TransactionAmt",
    "isFraud",
    "ProductCD",
    "card4",
    "card6",
    "P_emaildomain",
]
REQUIRED_FILES = [
    "train_transaction.csv",
    "train_identity.csv",
    "test_transaction.csv",
    "test_identity.csv",
    "sample_submission.csv",
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=DEFAULT_DATA_DIR,
        help="Directory containing the five Kaggle CSV files.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DEFAULT_REPORT_DIR,
        help="Directory for the Markdown report, tables, and charts.",
    )
    parser.add_argument(
        "--chunksize",
        type=int,
        default=CHUNK_SIZE,
        help=f"CSV rows per chunk (default: {CHUNK_SIZE:,}).",
    )
    return parser.parse_args()


def require_files(data_dir: Path) -> None:
    missing = [name for name in REQUIRED_FILES if not (data_dir / name).is_file()]
    if missing:
        formatted = "\n".join(f"  - {name}" for name in missing)
        raise FileNotFoundError(
            f"Missing required Kaggle files in {data_dir}:\n{formatted}"
        )


def scan_transactions(
    path: Path,
    chunksize: int,
    labeled: bool,
) -> dict:
    header = pd.read_csv(path, nrows=0).columns.tolist()
    null_counts = pd.Series(0, index=header, dtype="int64")
    row_count = 0
    fraud_counts: Counter = Counter()
    day_counts: dict = defaultdict(lambda: [0, 0])
    category_counts = {column: Counter() for column in CATEGORY_COLUMNS}
    samples = []
    transaction_times = []
    input_ordered = True
    last_transaction_time = None

    read_options = {"chunksize": chunksize}
    for chunk_number, chunk in enumerate(pd.read_csv(path, **read_options)):
        count = len(chunk)
        row_count += count
        null_counts = null_counts.add(chunk.isna().sum(), fill_value=0).astype("int64")
        transaction_time = chunk["TransactionDT"].to_numpy(dtype="int64")
        if transaction_time.size:
            if last_transaction_time is not None:
                input_ordered = input_ordered and (
                    int(transaction_time[0]) >= last_transaction_time
                )
            input_ordered = input_ordered and bool(
                np.all(transaction_time[1:] >= transaction_time[:-1])
            )
            last_transaction_time = int(transaction_time[-1])
            transaction_times.append(transaction_time)

        for column, counts in category_counts.items():
            if column in chunk.columns:
                values = chunk[column].astype("string").fillna("<MISSING>")
                counts.update(values.value_counts().to_dict())

        if labeled:
            fraud_counts.update(chunk["isFraud"].value_counts(dropna=False).to_dict())
            relative_day = (chunk["TransactionDT"] // 86_400).astype("int64")
            grouped = pd.DataFrame(
                {
                    "_relative_day": relative_day.to_numpy(),
                    "isFraud": chunk["isFraud"].to_numpy(),
                }
            ).groupby("_relative_day")["isFraud"].agg(["count", "sum"])
            for day, values in grouped.iterrows():
                aggregate = day_counts[int(day)]
                aggregate[0] += int(values["count"])
                aggregate[1] += int(values["sum"])

            columns = [column for column in SAMPLE_COLUMNS if column in chunk.columns]
            samples.append(
                chunk[columns].sample(
                    n=min(1_000, count),
                    random_state=42 + chunk_number,
                )
            )

    return {
        "columns": header,
        "rows": row_count,
        "null_counts": null_counts,
        "fraud_counts": fraud_counts,
        "day_counts": day_counts,
        "category_counts": category_counts,
        "sample": pd.concat(samples, ignore_index=True) if samples else pd.DataFrame(),
        "transaction_times": np.concatenate(transaction_times),
        "input_ordered": input_ordered,
    }


def inspect_identity(path: Path, transaction_path: Path) -> dict:
    identity_header = pd.read_csv(path, nrows=0).columns.tolist()
    id_values = pd.read_csv(path, usecols=["TransactionID"])["TransactionID"]
    transaction_ids = pd.read_csv(
        transaction_path,
        usecols=["TransactionID"],
    )["TransactionID"]
    matched = int(np.isin(id_values.to_numpy(), transaction_ids.to_numpy()).sum())
    return {
        "rows": len(id_values),
        "unique_ids": int(id_values.nunique()),
        "duplicate_ids": int(id_values.duplicated().sum()),
        "matched_ids": matched,
        "header": identity_header,
    }


def save_outputs(
    output_dir: Path,
    train: dict,
    test: dict,
    train_identity: dict,
    test_identity: dict,
    sample_submission_rows: int,
) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    train_rows = train["rows"]
    test_rows = test["rows"]
    train_times = np.sort(train["transaction_times"])
    test_times = test["transaction_times"]
    train_cutoff_index = int(train_rows * 0.70)
    validation_cutoff_index = int(train_rows * 0.85)
    train_cutoff = int(train_times[train_cutoff_index])
    validation_cutoff = int(train_times[validation_cutoff_index])
    train_end = int(np.searchsorted(train_times, train_cutoff, side="right"))
    validation_end = int(
        np.searchsorted(train_times, validation_cutoff, side="right")
    )

    missingness = pd.DataFrame(
        {
            "column": train["columns"],
            "missing_count": [int(train["null_counts"].get(c, 0)) for c in train["columns"]],
        }
    )
    missingness["missing_pct"] = missingness["missing_count"] / train_rows * 100
    missingness.sort_values(
        ["missing_pct", "column"], ascending=[False, True]
    ).to_csv(output_dir / "train_missingness.csv", index=False)

    day_rows = [
        {
            "relative_day": day,
            "transactions": counts[0],
            "fraud_count": counts[1],
            "fraud_rate_pct": 100 * counts[1] / counts[0],
        }
        for day, counts in sorted(train["day_counts"].items())
    ]
    by_day = pd.DataFrame(day_rows)
    by_day.to_csv(output_dir / "fraud_by_relative_day.csv", index=False)

    fig, ax = plt.subplots(figsize=(11, 4.5))
    ax.plot(by_day["relative_day"], by_day["fraud_rate_pct"], linewidth=1)
    ax.set(
        title="Fraud rate by relative transaction day",
        xlabel="Relative day (TransactionDT // 86,400; arbitrary origin)",
        ylabel="Fraud rate (%)",
    )
    ax.grid(alpha=0.25)
    fig.tight_layout()
    fig.savefig(output_dir / "fraud_rate_by_relative_day.png", dpi=150)
    plt.close(fig)

    top_missing = missingness.head(20).sort_values("missing_pct")
    fig, ax = plt.subplots(figsize=(10, 7))
    ax.barh(top_missing["column"], top_missing["missing_pct"], color="#4472C4")
    ax.set(title="20 columns with highest training missingness", xlabel="Missing (%)")
    ax.grid(axis="x", alpha=0.25)
    fig.tight_layout()
    fig.savefig(output_dir / "top_missingness.png", dpi=150)
    plt.close(fig)

    sample = train["sample"].dropna(subset=["TransactionAmt", "isFraud"])
    fig, ax = plt.subplots(figsize=(9, 4.5))
    for label, name, color in [(0, "Legitimate", "#4472C4"), (1, "Fraud", "#C00000")]:
        amounts = sample.loc[sample["isFraud"] == label, "TransactionAmt"]
        if not amounts.empty:
            ax.hist(
                np.log1p(amounts.clip(lower=0)),
                bins=40,
                density=True,
                histtype="step",
                linewidth=1.6,
                label=f"{name} (sample n={len(amounts):,})",
                color=color,
            )
    ax.set(
        title="Transaction amount distribution by class (sampled)",
        xlabel="log(1 + TransactionAmt)",
        ylabel="Density",
    )
    ax.legend()
    ax.grid(alpha=0.25)
    fig.tight_layout()
    fig.savefig(output_dir / "transaction_amount_by_class.png", dpi=150)
    plt.close(fig)

    fraud_total = int(train["fraud_counts"].get(1, 0))
    legitimate_total = int(train["fraud_counts"].get(0, 0))
    fraud_rate = fraud_total / train_rows * 100 if train_rows else 0
    train_features = set(train["columns"]) - {"TransactionID", "isFraud"}
    test_features = set(test["columns"]) - {"TransactionID"}
    shared_features = train_features & test_features
    train_only = sorted(train_features - test_features)
    test_only = sorted(test_features - train_features)
    identity_train_coverage = (
        train_identity["matched_ids"] / train_rows * 100 if train_rows else 0
    )
    identity_test_coverage = (
        test_identity["matched_ids"] / test_rows * 100 if test_rows else 0
    )

    identity_train_feature_names = set(train_identity["header"]) - {"TransactionID"}
    identity_test_feature_names = set(test_identity["header"]) - {"TransactionID"}
    normalized_train = {name.replace("-", "_") for name in identity_train_feature_names}
    normalized_test = {name.replace("-", "_") for name in identity_test_feature_names}
    identity_schema_diff = sorted(normalized_train ^ normalized_test)
    id_column_name_differences = sorted(
        (identity_train_feature_names ^ identity_test_feature_names)
    )

    high_missing = missingness.loc[missingness["missing_pct"] >= 80]
    category_sections = []
    for column, counts in train["category_counts"].items():
        if counts:
            top = counts.most_common(8)
            lines = [f"| `{value}` | {count:,} |" for value, count in top]
            category_sections.append(
                f"### `{column}`\n\n| Value | Count |\n|---|---:|\n"
                + "\n".join(lines)
            )

    report_path = output_dir / "eda_summary.md"
    report = f"""# IEEE-CIS Fraud Detection: initial EDA

Generated from chunked CSV scans. Relative days use `TransactionDT // 86,400`;
the dataset does not provide a calendar timestamp in this field.

## Dataset overview

| File | Rows | Columns |
|---|---:|---:|
| `train_transaction.csv` | {train_rows:,} | {len(train["columns"]):,} |
| `train_identity.csv` | {train_identity["rows"]:,} | {len(train_identity["header"]):,} |
| `test_transaction.csv` | {test_rows:,} | {len(test["columns"]):,} |
| `test_identity.csv` | {test_identity["rows"]:,} | {len(test_identity["header"]):,} |
| `sample_submission.csv` | {sample_submission_rows:,} | 2 |

The training transaction table has {len(train_features):,} input feature columns
excluding `TransactionID` and `isFraud`. The test table has
{len(test_features):,} feature columns excluding `TransactionID`;
{len(shared_features):,} feature names are shared.
"""
    if train_only or test_only:
        report += (
            f"\nTrain-only feature names: `{', '.join(train_only) or 'none'}`. "
            f"Test-only feature names: `{', '.join(test_only) or 'none'}`.\n"
        )

    report += f"""
## Label balance

- Legitimate: {legitimate_total:,} ({legitimate_total / train_rows * 100:.3f}%)
- Fraud: {fraud_total:,} ({fraud_rate:.3f}%)
- Fraud-to-legitimate ratio: 1:{legitimate_total / fraud_total:.1f}

Accuracy alone would be misleading for this class imbalance. Use PR-AUC/AUPRC
as the primary ranking metric and choose an operating threshold on validation
data using an explicit cost or precision/recall constraint.

## Missingness and identity coverage

- Training transaction columns with at least 80% missing values:
  {len(high_missing)} of {len(train["columns"])}.
- Train identity rows matched by `TransactionID`: {train_identity["matched_ids"]:,}
  ({identity_train_coverage:.2f}% of train transactions).
- Test identity rows matched by `TransactionID`: {test_identity["matched_ids"]:,}
  ({identity_test_coverage:.2f}% of test transactions).
- Identity duplicate IDs: train {train_identity["duplicate_ids"]:,};
  test {test_identity["duplicate_ids"]:,}.
- Identity column names have {len(id_column_name_differences)} differing literal
  names between train and test. After normalizing hyphens to underscores,
  unmatched names: `{', '.join(identity_schema_diff) or 'none'}`.

Join identity with a left join on `TransactionID` so transactions without an
identity record remain in the data. Normalize train/test identity column names
in a controlled preprocessing step and assert the resulting schemas agree.

## Temporal distribution

The full-precision fraud rate by relative day is in
[`fraud_by_relative_day.csv`](fraud_by_relative_day.csv). Use chronological
cutoffs based on `TransactionDT` for train/validation/holdout; do not randomly
shuffle transactions. The plotted change in fraud rate is descriptive and is
not, by itself, proof of concept drift.

- Train `TransactionDT` range: {int(train_times[0]):,} to {int(train_times[-1]):,};
  CSV rows chronologically ordered: {train["input_ordered"]}.
- Test `TransactionDT` range: {int(test_times.min()):,} to {int(test_times.max()):,};
  CSV rows chronologically ordered: {test["input_ordered"]}.
- Initial 70/15/15 chronological split candidate using train only:
  train through `TransactionDT <= {train_cutoff:,}`, validation through
  `TransactionDT <= {validation_cutoff:,}`, then holdout. These cutoffs yield
  approximately {train_end / train_rows * 100:.1f}% /
  {(validation_end - train_end) / train_rows * 100:.1f}% /
  {(train_rows - validation_end) / train_rows * 100:.1f}% after keeping equal
  timestamps together. Review the boundaries and record them before training.

![Fraud rate by relative day](fraud_rate_by_relative_day.png)

## Missing values

Full training missingness is in [`train_missingness.csv`](train_missingness.csv).
These values may be informative; do not automatically drop high-missingness
features. Compare a simple missing-value treatment with model-native handling
on the same temporal validation split.

![Top missingness](top_missingness.png)

## Sampled transaction amount

The following chart uses a deterministic sample of up to 1,000 transactions
per input chunk. Amount is plotted as `log(1 + TransactionAmt)` because the
raw distribution is strongly skewed.

![Transaction amount by class](transaction_amount_by_class.png)

## Selected categorical values

Counts below are computed across the complete training transaction file.
Missing values are shown as `<MISSING>`.

{chr(10).join(category_sections)}

## Modeling and data handling implications

1. Preserve the chronological order and record the selected split cutoffs.
2. Keep `TransactionID` for joining/output only; exclude it from model features.
3. Use a left join for identity. Fit encoders/preprocessors on training data
   only, and handle unseen/missing categories at inference.
4. Treat the competition test set as unlabeled. It cannot provide AUPRC,
   threshold-selection, or final model-selection metrics.
5. Record an explicit threshold objective (e.g. expected fraud cost or recall
   at a minimum precision) in addition to AUPRC.
"""
    report_path.write_text(report, encoding="utf-8")
    return report_path


def count_csv_rows(path: Path) -> int:
    with path.open("r", encoding="utf-8", newline="") as stream:
        return max(sum(1 for _ in stream) - 1, 0)


def main() -> None:
    args = parse_args()
    data_dir = args.data_dir.resolve()
    output_dir = args.output_dir.resolve()
    if args.chunksize <= 0:
        raise ValueError("--chunksize must be a positive integer")
    require_files(data_dir)

    print(f"Scanning labeled transactions in chunks of {args.chunksize:,}...")
    train = scan_transactions(data_dir / "train_transaction.csv", args.chunksize, True)
    print(f"Scanning unlabeled transactions in chunks of {args.chunksize:,}...")
    test = scan_transactions(data_dir / "test_transaction.csv", args.chunksize, False)
    print("Checking identity joins...")
    train_identity = inspect_identity(
        data_dir / "train_identity.csv",
        data_dir / "train_transaction.csv",
    )
    test_identity = inspect_identity(
        data_dir / "test_identity.csv",
        data_dir / "test_transaction.csv",
    )
    report_path = save_outputs(
        output_dir,
        train,
        test,
        train_identity,
        test_identity,
        count_csv_rows(data_dir / "sample_submission.csv"),
    )
    print(f"EDA complete. Report: {report_path}")
    print(f"Outputs: {output_dir}")


if __name__ == "__main__":
    main()
