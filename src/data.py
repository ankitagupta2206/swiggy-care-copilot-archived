import pandas as pd
import numpy as np


def read_orders(path: str = "data/raw/orders.csv") -> pd.DataFrame:
    return pd.read_csv(path)


def read_tickets(path: str = "data/raw/tickets.csv") -> pd.DataFrame:
    return pd.read_csv(path)


def audit_orders(df: pd.DataFrame) -> dict:
    return {
        "shape": df.shape,
        "dtypes": df.dtypes.astype(str).to_dict(),
        "missing": df.isna().sum().to_dict(),
        "duplicates": int(df.duplicated().sum()),
        "describe": df.describe(include=[np.number]).round(3),
    }


def clean_orders(df: pd.DataFrame) -> pd.DataFrame:
    out = df.drop_duplicates(keep="first").copy()
    out["order_date"] = pd.to_datetime(out["order_date"], format="%d-%m-%Y")

    # Median imputation is robust to skewness/outliers
    out["restaurant_rating"] = out["restaurant_rating"].fillna(out["restaurant_rating"].median())
    out["customer_age"] = out["customer_age"].fillna(out["customer_age"].median())

    q1 = out["order_value_inr"].quantile(0.25)
    q3 = out["order_value_inr"].quantile(0.75)
    iqr = q3 - q1
    lower, upper = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    out["is_high_value_order"] = (out["order_value_inr"] < lower) | (out["order_value_inr"] > upper)

    return out.reset_index(drop=True)


if __name__ == "__main__":
    raw = read_orders()
    clean = clean_orders(raw)
    clean.to_csv("data/processed/orders_clean.csv", index=False)
    print("Audit:", audit_orders(raw)["shape"], "duplicates:", audit_orders(raw)["duplicates"])
    print("Clean shape:", clean.shape, "missing:", clean.isna().sum().sum())