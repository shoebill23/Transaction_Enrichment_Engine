import pandas as pd
from pathlib import Path
from joblib import load
from sklearn.metrics.pairwise import cosine_similarity

SIMILARITY_THRESHOLD = 0.70

def load_models():
    project_root = Path(__file__).resolve().parent.parent
    models_dir = project_root / "models" / "merchant_normalizer"
    
    vectorizer = load(models_dir / "vectorizer.joblib")
    canonical_index = pd.read_csv(models_dir / "canonical_index.csv")
    canonical_vectors = load(models_dir / "canonical_vectors.joblib")
    return vectorizer, canonical_index, canonical_vectors

def single_row_merchant_normalization(row: pd.Series, vectorizer, canonical_index, canonical_vectors):
    
    merchant_name = vectorizer.transform([row['MERCHANT_NAME']])
    similarities = cosine_similarity(merchant_name, canonical_vectors)

    best_index = similarities.argmax()
    best_score = similarities[0, best_index]

    if best_score < SIMILARITY_THRESHOLD:
        return 'UNMAPPED', round(best_score, 3)
    else:
        best_merchant = canonical_index.iloc[best_index]['CANONICAL_NAME']
        return best_merchant, round(best_score, 3)

def merchant_normalization(df: pd.DataFrame) -> pd.DataFrame:
    vectorizer, canonical_index, canonical_vectors = load_models()
    df = df.copy()
    
    mask = (df["TRANSACTION_TYPE"] == "MERCHANT_PAYMENT") & (df["MERCHANT_NAME"].notna())
    results = df.loc[mask].apply(single_row_merchant_normalization, args=(vectorizer, canonical_index, canonical_vectors), axis=1)
    results_df = pd.DataFrame(results.tolist(), columns=["CANONICAL_NAME", "CANONICAL_SIMILARITY"], index=results.index)
    df.loc[mask, ["CANONICAL_NAME", "CANONICAL_SIMILARITY"]] = results_df
    return df