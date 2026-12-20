import pandas as pd

MEMBERSHIP_MAP = {"Basic": 0, "Silver": 1, "Gold": 2}
DISTANCE_BINS = [0, 2, 4, 7, 15]
DISTANCE_LABELS = ["0-2km", "2-4km", "4-7km", "7+km"]


def build_features(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out["order_date"] = pd.to_datetime(out["order_date"])
    out["order_month"] = out["order_date"].dt.month
    out["order_dayofweek"] = out["order_date"].dt.dayofweek
    out["is_weekend"] = (out["order_dayofweek"] >= 5).astype(int)

    out["delay_min"] = out["actual_delivery_min"] - out["promised_eta_min"]
    out["delay_ratio"] = out["delay_min"] / out["promised_eta_min"].replace(0, 1)
    out["value_per_item"] = out["order_value_inr"] / out["items_count"].replace(0, 1)

    out["distance_band"] = pd.cut(
        out["delivery_distance_km"],
        bins=DISTANCE_BINS,
        labels=DISTANCE_LABELS,
        include_lowest=True,
    ).astype(str)

    out["membership_level_code"] = out["membership_level"].map(MEMBERSHIP_MAP)

    nominal_cols = ["city_tier", "cuisine_category", "payment_mode", "weather"]
    out = pd.get_dummies(out, columns=nominal_cols, dtype=int)
    return out


if __name__ == "__main__":
    clean = pd.read_csv("data/processed/orders_clean.csv")
    feats = build_features(clean)
    feats.to_csv("data/processed/orders_features.csv", index=False)
    print("Features shape:", feats.shape)