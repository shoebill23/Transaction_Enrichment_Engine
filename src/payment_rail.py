import pandas as pd
from pathlib import Path
import re 

PAYMENT_RAILS = {
    "IMPS": ["IMPS"],
    "NEFT": ["NEFT"],
    "RTGS": ["RTGS"],
    "AEPS": ["AEPS"],
    "CARD": ["VISA", "RUPAY", "MAESTRO"],
    "CASH": ["CASHDEP", "CASHPMT"]
}


def regex_or(keywords: list[str]) -> str:
    return "|".join(re.escape(k) for k in keywords)

def detect_payment_rail(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    df["PAYMENT_RAIL"] = "UNKNOWN"

    for rail, keywords in PAYMENT_RAILS.items():
        mask = (
            df["PAYMENT_RAIL"] == "UNKNOWN"
        ) & df["TRANSACTION_DETAILS_CLEANED"].str.contains(
            regex_or(keywords),
            case=False,
            na=False
        )
        df.loc[mask, "PAYMENT_RAIL"] = rail

    return df