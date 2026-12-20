import joblib
import pandas as pd
from src.features import build_features

RISK_THRESHOLD = 0.2  # Update to match the cheapest threshold from your cost table


def load_model(version: str = "v2"):
    path = f"models/model_{version}.pkl"
    return joblib.load(path)


def _prepare_row_df(df: pd.DataFrame, columns: list) -> pd.DataFrame:
    feats = build_features(df)
    seg_map = pd.read_csv("data/processed/customer_segments.csv")
    merged = feats.merge(seg_map, on="customer_id", how="left")
    merged["segment"] = merged["segment"].fillna(0).astype(int)
    merged = pd.get_dummies(merged, columns=["segment"], prefix="seg", dtype=int)
    for col in columns:
        if col not in merged.columns:
            merged[col] = 0
    return merged[columns].astype(float)


def predict_one(order_dict: dict, version: str = "v2") -> float:
    bundle = load_model(version)
    X = _prepare_row_df(pd.DataFrame([order_dict]), bundle["columns"])
    return float(bundle["model"].predict_proba(X)[0, 1])


def predict_batch(input_csv: str, output_csv: str, version: str = "v2") -> pd.DataFrame:
    bundle = load_model(version)
    raw = pd.read_csv(input_csv)
    X = _prepare_row_df(raw, bundle["columns"])
    probs = bundle["model"].predict_proba(X)[:, 1]
    out = raw.copy()
    out["risk_probability"] = probs
    out["is_high_risk"] = probs >= RISK_THRESHOLD
    out.to_csv(output_csv, index=False)
    return out[["order_id", "risk_probability", "is_high_risk"]]