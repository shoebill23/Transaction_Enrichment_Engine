import pandas as pd
import numpy as np
from pathlib import Path

# ==========================================
# 1. CONFIGURATION
# ==========================================

# --- FILE PATHS (EDIT THESE) ---
INPUT_CSV_PATH = Path(__file__).resolve().parent.parent / 'data' / 'enriched' / 'bank_with_merchant_name.csv'
OUTPUT_CSV_PATH = Path(__file__).resolve().parent.parent / 'data' / 'samples' / 'merchant_canonical_weak.csv'  

# --- COLUMN NAMES ---
RAW_COL = 'MERCHANT_NAME'       # Column with messy data
LABEL_COL = 'CANONICAL_NAME'    # Target column for ML

# --- THE RULES ENGINE ---
# Mapping messy keywords to clean "Gold Standard" labels
keyword_to_canonical_map = {
    # --- Top Entity (Indiaforensic) ---
    'INDIAFORENSIC': 'Indiaforensic', # Covers 'INDIAFORENSIC INDIA', 'INDIAFORENSIC RUP'
    'INDFOR':        'Indiaforensic', # Covers 'INDFOR INCOME'
    
    # --- Utilities & Power ---
    'BSES':          'BSES Power',    # Covers 'BSES RAJDHANI', 'BSES YAMUNA'
    'NORTH DELHI':   'Tata Power DDL', # North Delhi Power is TPDDL
    'BILLPAY TATA':  'Tata Power',
    'MUZAFFARPUR':   'Muzaffarpur Vidyut',
    'BHAGALPUR':     'Bhagalpur Electricity',
    
    # --- Payment Gateways & Fintech ---
    'INDIAIDEAS':    'BillDesk',      # IndiaIdeas is the parent co of BillDesk
    'PAYU':          'PayU',
    'AVENUES':       'CCAvenue',      # Avenues India operates CCAvenue
    'E BILLING':     'EBS',           # E-Billing Solutions
    'ZAAK':          'Zaakpay',       # Zaak Epayment
    'OXYGEN':        'Oxygen Wallet',
    'QWIKCILVER':    'Qwikcilver',
    'SYNERGISTIC':   'Synergistic Financial',
    'NOMISMA':       'Nomisma',
    'BBPS':          'BBPS',          # Bharat Bill Payment System
    'SONATA':        'Sonata Finance',

    # --- Entertainment ---
    'BIGTREE':       'BookMyShow',    # Bigtree is the parent co
    'PVR':           'PVR Cinemas',
    'DISH INFRA':    'DishTV',
    'MEHAR':         'Mehar Entertainment',
    'ALT DIGITAL':   'Alt Balaji',
    'BIDDERBOY':     'Bidderboy',

    # --- Travel ---
    'IRCTC':         'IRCTC',

    # --- Retail & Services ---
    'FUTURE RETAIL': 'Big Bazaar',    # Or 'Future Retail'
    'JUST DIAL':     'JustDial',
    'NAAPTOL':       'Naaptol',
    'LOCALCUBE':     'LocalCube',
    'PASFAR':        'Pasfar Technologies',
    'AXEL RETAIL':   'Axel Retail',
    'METRO INFRASYS':'Metro Infrasys',
    'COMMDEL':       'Commdel Consulting',
    'TECHJINI':      'TechJini',
    'SHREEJEE':      'Shreejee Info',

    # --- Telecom ---
    'AIRTEL':        'Airtel',        # Covers 'BHARTI AIRTEL'
    'VODAFONE':      'Vodafone',
    
    # --- Other/Generic Triggers ---
    'STAMP PAPER':   'Stamp Duty',
    'LOAN RECOVERY': 'Loan Recovery',
    'KRISHI KALYAN': 'Tax Payment'
}

# ==========================================
# 2. THE LOGIC
# ==========================================

def get_canonical_name(text, mapping):
    """
    Scans the text for keywords in the map.
    Returns the Canonical Name if found, else 'Other'.
    """
    if not isinstance(text, str):
        return None
    
    text_upper = text.upper()
    
    # Sort keywords by length (Longest First) to ensure accuracy
    # Example: Checks 'INDIAFORENSIC' before 'INDFOR'
    sorted_keywords = sorted(mapping.keys(), key=len, reverse=True)
    
    for keyword in sorted_keywords:
        if keyword in text_upper:
            return mapping[keyword]
            
    return "Other"

def main():
    print(f"Reading data from: {INPUT_CSV_PATH}...")
    try:
        df = pd.read_csv(INPUT_CSV_PATH)
        # Use pd.read_excel(INPUT_CSV_PATH) if using .xlsx
    except FileNotFoundError:
        print("Error: File not found. Please update the path.")
        return

    print(f"Processing {len(df)} rows...")

    # 1. Apply Logic
    df[LABEL_COL] = df[RAW_COL].apply(lambda x: get_canonical_name(x, keyword_to_canonical_map))

    # 2. Stats
    labeled_df = df[df[LABEL_COL] != 'Other']
    success_rate = round(len(labeled_df) / len(df) * 100, 1)
    
    print(f"\nSuccess! Labeled {len(labeled_df)} rows ({success_rate}% coverage).")
    print("-" * 40)
    print("Top 10 Labeled Merchants:")
    print(labeled_df[LABEL_COL].value_counts().head(10))

    # 3. Export
    # We export the full dataset so you can see what got labeled 'Other' and fix it if needed
    print(f"\nSaving to: {OUTPUT_CSV_PATH}...")
    df.to_csv(OUTPUT_CSV_PATH, index=False)
    print("Done.")

if __name__ == "__main__":
    main()