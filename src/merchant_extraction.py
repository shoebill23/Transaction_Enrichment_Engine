import pandas as pd
import numpy as np
from pathlib import Path
import re
from typing import Optional

TRASH_TOKENS = {
    "PVT", "PRIVATE", "LTD", "LIMITED", "LIM",
    "POS", "RUPAY", "VISA", "MAESTRO",
    "SETT", "SETTLEMENT", "ACQ", "REV",
    "NFS", "ACH", "DR", "CR",
    "GST", "CESS", "CHARGES", "FEE", "FEES",
    "SERVICE", "SERVICES",
    "COM", "STL"
}

BLOCK_PATTERNS = [
    "NETWORK CHARGES",
    "SERVICE CHARGES",
    "FD BOOKING",
    "CASH PICKUP",
    "SETTLEMENT"
]

def clean_merchant_string(text: str) -> Optional[str]:
    if not isinstance(text, str):
        return None

    if any(p in text for p in BLOCK_PATTERNS):
        return None

    tokens = text.split()

    tokens = [
        t for t in tokens
        if t not in TRASH_TOKENS
        and not re.search(r"\d", t)
    ]

    if not tokens:
        return None

    merchant = " ".join(tokens)

    if len(merchant) < 4:
        return None

    return merchant


def merchant_extraction(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["MERCHANT_NAME"] = "NONE"

    is_merchant = df["TRANSACTION_TYPE"] == "MERCHANT_PAYMENT"

    df.loc[is_merchant, 'MERCHANT_NAME'] = df.loc[is_merchant, "TRANSACTION_DETAILS_CLEANED"].apply(clean_merchant_string)

    return df

