import pandas as pd
import sys
import os
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))
from src.merchant_name_normalization import merchant_normalization
from src.confidence import add_merchant_confidence
from src.transaction_type import detect_transaction_type
from src.merchant_extraction import merchant_extraction
from src.payment_rail import detect_payment_rail
from src.preprocessing import clean_df

project_root = Path(__file__).resolve().parent.parent
raw_data_path = project_root / 'data' / 'raw' / 'bank.csv'
processed_data_path = project_root / 'data' / 'results' / 'bank_final.csv'

df = pd.read_csv(raw_data_path)

df = clean_df(df)
print("Preprocessing Completed")

df = detect_transaction_type(df)
print("Transaction Type Detection Completed")
df = detect_payment_rail(df)
print("Payment Rail Detection Completed")
df = merchant_extraction(df)
print("Merchant Extraction Completed")
df = merchant_normalization(df)
print("Merchant Normalization Completed")
df = add_merchant_confidence(df)
print("Merchant Confidence Added")

df.to_csv(processed_data_path, index=False)
print(f"Result saved as CSV at {processed_data_path}")