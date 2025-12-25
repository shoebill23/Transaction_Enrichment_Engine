import pandas as pd

def assign_merchant_confidence(score: float) -> str:
    if score < 0.6:
        return 'UNMAPPED'
    elif score < 0.7:
        return 'LOW'
    elif score < 0.8:
        return 'MEDIUM'
    else:
        return 'HIGH'

def add_merchant_confidence(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    mask = (df['TRANSACTION_TYPE'] == 'MERCHANT_PAYMENT')
    df.loc[mask, 'CONFIDENCE'] = df.loc[mask, 'CANONICAL_SIMILARITY'].apply(assign_merchant_confidence)
    return df