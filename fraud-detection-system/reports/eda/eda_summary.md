# IEEE-CIS Fraud Detection: initial EDA

Generated from chunked CSV scans. Relative days use `TransactionDT // 86,400`;
the dataset does not provide a calendar timestamp in this field.

## Dataset overview

| File | Rows | Columns |
|---|---:|---:|
| `train_transaction.csv` | 590,540 | 394 |
| `train_identity.csv` | 144,233 | 41 |
| `test_transaction.csv` | 506,691 | 393 |
| `test_identity.csv` | 141,907 | 41 |
| `sample_submission.csv` | 506,691 | 2 |

The training transaction table has 392 input feature columns
excluding `TransactionID` and `isFraud`. The test table has
392 feature columns excluding `TransactionID`;
392 feature names are shared.

## Label balance

- Legitimate: 569,877 (96.501%)
- Fraud: 20,663 (3.499%)
- Fraud-to-legitimate ratio: 1:27.6

Accuracy alone would be misleading for this class imbalance. Use PR-AUC/AUPRC
as the primary ranking metric and choose an operating threshold on validation
data using an explicit cost or precision/recall constraint.

## Missingness and identity coverage

- Training transaction columns with at least 80% missing values:
  55 of 394.
- Train identity rows matched by `TransactionID`: 144,233
  (24.42% of train transactions).
- Test identity rows matched by `TransactionID`: 141,907
  (28.01% of test transactions).
- Identity duplicate IDs: train 0;
  test 0.
- Identity column names have 76 differing literal
  names between train and test. After normalizing hyphens to underscores,
  unmatched names: `none`.

Join identity with a left join on `TransactionID` so transactions without an
identity record remain in the data. Normalize train/test identity column names
in a controlled preprocessing step and assert the resulting schemas agree.

## Temporal distribution

The full-precision fraud rate by relative day is in
[`fraud_by_relative_day.csv`](fraud_by_relative_day.csv). Use chronological
cutoffs based on `TransactionDT` for train/validation/holdout; do not randomly
shuffle transactions. The plotted change in fraud rate is descriptive and is
not, by itself, proof of concept drift.

- Train `TransactionDT` range: 86,400 to 15,811,131;
  CSV rows chronologically ordered: True.
- Test `TransactionDT` range: 18,403,224 to 34,214,345;
  CSV rows chronologically ordered: True.
- Initial 70/15/15 chronological split candidate using train only:
  train through `TransactionDT <= 10,438,003`, validation through
  `TransactionDT <= 13,151,880`, then holdout. These cutoffs yield
  approximately 70.0% /
  15.0% /
  15.0% after keeping equal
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

### `ProductCD`

| Value | Count |
|---|---:|
| `W` | 439,670 |
| `C` | 68,519 |
| `R` | 37,699 |
| `H` | 33,024 |
| `S` | 11,628 |
### `card4`

| Value | Count |
|---|---:|
| `visa` | 384,767 |
| `mastercard` | 189,217 |
| `american express` | 8,328 |
| `discover` | 6,651 |
| `<MISSING>` | 1,577 |
### `card6`

| Value | Count |
|---|---:|
| `debit` | 439,938 |
| `credit` | 148,986 |
| `<MISSING>` | 1,571 |
| `debit or credit` | 30 |
| `charge card` | 15 |
### `P_emaildomain`

| Value | Count |
|---|---:|
| `gmail.com` | 228,355 |
| `yahoo.com` | 100,934 |
| `<MISSING>` | 94,456 |
| `hotmail.com` | 45,250 |
| `anonymous.com` | 36,998 |
| `aol.com` | 28,289 |
| `comcast.net` | 7,888 |
| `icloud.com` | 6,267 |
### `R_emaildomain`

| Value | Count |
|---|---:|
| `<MISSING>` | 453,249 |
| `gmail.com` | 57,147 |
| `hotmail.com` | 27,509 |
| `anonymous.com` | 20,529 |
| `yahoo.com` | 11,842 |
| `aol.com` | 3,701 |
| `outlook.com` | 2,507 |
| `comcast.net` | 1,812 |

## Modeling and data handling implications

1. Preserve the chronological order and record the selected split cutoffs.
2. Keep `TransactionID` for joining/output only; exclude it from model features.
3. Use a left join for identity. Fit encoders/preprocessors on training data
   only, and handle unseen/missing categories at inference.
4. Treat the competition test set as unlabeled. It cannot provide AUPRC,
   threshold-selection, or final model-selection metrics.
5. Record an explicit threshold objective (e.g. expected fraud cost or recall
   at a minimum precision) in addition to AUPRC.
