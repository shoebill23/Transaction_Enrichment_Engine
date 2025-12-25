import pandas as pd
import re
from pathlib import Path

def clean_description(text: str) -> str:
    if pd.isna(text):
        return ""
    text = str(text).upper()
    text = re.sub(r'[^A-Z0-9/ ]', ' ', text)
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

def clean_amount(series: pd.Series) -> pd.Series:
    clean_col = series.astype(str).str.replace(r'[^0-9.]', '', regex = True)
    return pd.to_numeric(clean_col, errors = 'coerce').fillna(0)

def infer_direction(row):
    if row["WITHDRAWAL_AMT_CLEANED"] > 0:
        return "DEBIT"
    if row["DEPOSIT_AMT_CLEANED"] > 0:
        return "CREDIT"
    return "UNKNOWN"


def clean_df(df: pd.DataFrame) -> pd.DataFrame:

    df = df.copy()
    df.columns = df.columns.str.strip().str.upper().str.replace(' ', '_')
    
    df["TRANSACTION_DETAILS_CLEANED"] = df["TRANSACTION_DETAILS"].apply(clean_description)
    df["WITHDRAWAL_AMT_CLEANED"] = clean_amount(df["WITHDRAWAL_AMT"])
    df["DEPOSIT_AMT_CLEANED"] = clean_amount(df["DEPOSIT_AMT"])
    df["AMOUNT"] = df[["WITHDRAWAL_AMT_CLEANED", "DEPOSIT_AMT_CLEANED"]].max(axis=1)
    df["DIRECTION"] = df.apply(infer_direction, axis=1)

    df["DATE"] = pd.to_datetime(df["DATE"], errors="coerce")
    return df