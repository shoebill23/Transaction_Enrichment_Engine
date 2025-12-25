import pandas as pd
import numpy as np
import re
from pathlib import Path

PAYMENT_RAIL_KEYWORDS = [
    "IMPS",
    "NEFT",
    "RTGS",
    "AEPS",
    "CHQ"
]

INTERNAL_TRANSFER_KEYWORDS = [
    "FDRL/INTERNAL",
    "FDRL/NATIONAL",
    "FDRL/REAL",
    "INTERNAL",
    "SWEEP"
]

TRANSFER_KEYWORDS = [
    "TRF",
    "DSB",
    "MICRO"
]

def regex_or(keywords: list[str]) -> str:
    return "|".join(re.escape(k) for k in keywords)

def detect_transaction_type(df: pd.DataFrame) -> pd.DataFrame:

    df = df.copy()
    
    conditions = [
        df["TRANSACTION_DETAILS_CLEANED"].str.startswith("CASHDEP", na=False),
        df["TRANSACTION_DETAILS_CLEANED"].str.contains(regex_or(INTERNAL_TRANSFER_KEYWORDS), na=False),
        df["TRANSACTION_DETAILS_CLEANED"].str.contains(regex_or(PAYMENT_RAIL_KEYWORDS), na=False),
        df["TRANSACTION_DETAILS_CLEANED"].str.contains(regex_or(TRANSFER_KEYWORDS), na=False)
    ]

    choices = [
        "CASH_DEPOSIT", 
        "INTERNAL_TRANSFER", 
        "EXTERNAL_TRANSFER", 
        "TRANSFER"
    ]

    df["TRANSACTION_TYPE"] = np.select(conditions, choices, default = "UNKNOWN")

    merchant_mask = (df["TRANSACTION_TYPE"] == "UNKNOWN") & (df["DIRECTION"] == "DEBIT")
    df.loc[merchant_mask, "TRANSACTION_TYPE"] = "MERCHANT_PAYMENT"
    return df