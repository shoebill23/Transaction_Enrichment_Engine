# Transaction Enrichment Engine

## Overview
This project implements an end-to-end transaction enrichment engine for raw bank statement data.
Starting from unstructured transaction descriptions, the system incrementally enriches each transaction with:

- Cleaned and standardized amounts
- Transaction direction (credit/debit)
- Transaction type (merchant payment, transfer, cash, fees, etc.)
- Payment rail (UPI, IMPS, NEFT, Card, etc.)
- Merchant extraction
- Canonical merchant normalization using ML
- Confidence scoring for downstream trust and explainability

The design combines rule-based systems with machine learning, emphasizing interpretability, robustness, and extensibility.

## Key Features

- Modular, composable pipeline

- Rule-based classification where logic is deterministic

- ML-based merchant normalization using TF-IDF + cosine similarity

- Confidence scoring for explainable predictions

- Clear separation between experimentation (`notebooks`) and production code (`src`)

Reproducible model artifacts stored under `models/`

## Pipeline

```pgsql
Raw Bank CSV
    ↓
Preprocessing
    ↓
Transaction Type Classification
    ↓
Payment Rail Detection
    ↓
Merchant Extraction
    ↓
Merchant Canonical Normalization (ML)
    ↓
Confidence Scoring
    ↓
Final Enriched Dataset

```

Final Output Schema:

```objectivec
ACCOUNT_NO, DATE, AMOUNT, DIRECTION,
TRANSACTION_TYPE, PAYMENT_RAIL,
MERCHANT_NAME, CANONICAL_NAME,
CANONICAL_SIMILARITY, CONFIDENCE
```

## Project Structure

```graphql
.
├── data/
│   ├── raw/              # Original bank data
│   ├── processed/        # Cleaned base dataset
│   ├── enriched/         # Intermediate enrichment outputs
│   ├── results/          # Final pipeline output
│   └── samples/          # Weakly-labeled samples for ML
│
├── models/
│   └── merchant_normalizer/
│       ├── vectorizer.joblib
│       ├── canonical_vectors.joblib
│       └── canonical_index.csv
│
├── notebooks/            # Analysis & experimentation
├── src/                  # Production pipeline code
├── scripts/              # Entry-point scripts
```

## `src/` Production Code Breakdown

| File                             | Purpose                                                       |
| -------------------------------- | ------------------------------------------------------------- |
| `preprocessing.py`               | Cleans raw transaction data, standardizes amounts, directions |
| `transaction_type.py`            | Rule-based classification of transaction types                |
| `payment_rail.py`                | Rule-based detection of payment rails                         |
| `merchant_extraction.py`         | Extracts merchant strings from transaction descriptions       |
| `merchant_name_normalization.py` | ML-based canonical merchant mapping                           |
| `confidence.py`                  | Assigns confidence labels based on similarity scores          |
---------------------------------------------------------------

All functions are pure, composable, and stateless, making the pipeline easy to test and extend.


## `notebooks/` Analysis and Experimentation

| Notebook                                         | Focus                                    |
| ------------------------------------------------ | ---------------------------------------- |
| `01_data_profiling.ipynb`                        | Initial exploration of raw bank data     |
| `02_pattern_analysis.ipynb`                      | Transaction text patterns and heuristics |
| `03_error_analysis.ipynb`                        | Early failures and data inconsistencies  |
| `04_merchant_normalization_analysis.ipynb`       | Canonical merchant design                |
| `05_merchant_vectorization.ipynb`                | TF-IDF vectorization strategy            |
| `06_merchant_similarity.ipynb`                   | Similarity behavior and threshold tuning |
| `07_merchant_normalization_error_analysis.ipynb` | Merchant normalization error analysis    |
| `08_final_error_analysis.ipynb`                  | Final ML error analysis                  |


## Merchant Normalization

Merchant normalization is implemented using:

- TF-IDF Vectorization
- Cosine Similarity
- Predefined canonical merchant index
- Tuned similarity threshold (`0.70`)

Why TF-IDF?

- Interpretable
- Lightweight
- Effective for noisy, short-text data
- Easy to retrain and debug

Each transaction receives:

- `CANONICAL_NAME`
- `CANONICAL_SIMILARITY`
- `CONFIDENCE` (HIGH / MEDIUM / LOW / UNMAPPED)

## Retraining the Merchant Normalizer

1. Update canonical merchant labels
    ```
    data/samples/merchant_canonical_weak.csv
    ```

2. Run the vectorization notebook:
    ```
    notebooks/05_merchant_vectorization.ipynb
    ```

3. This will generate:
    ```
    models/merchant_normalizer/
    vectorizer.joblib
    canonical_vectors.joblib
    canonical_index.csv
    ```

4. The pipeline will automatically use the updated models. No code changes are required 

## Running the Pipeline

```
python scripts/run_pipeline.py
```

The output will be saved to:

```
data/results/bank_final.csv
```

## Potential Extensions

- Character n-gram vectorization
- Sentence embeddings (SBERT)
- Active learning loop for unmapped merchants
- Alias expansion via frequency mining
- Integration with external merchant databases
