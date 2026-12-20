import joblib
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

SEG_COLS = ["orders_last_90d", "avg_order_value_inr", "customer_tenure_days"]


def build_segments(best_k: int = 3):
    df = pd.read_csv("data/processed/orders_features.csv")
    cust = df.groupby("customer_id", as_index=False)[SEG_COLS].mean()

    scaler = StandardScaler()
    X = scaler.fit_transform(cust[SEG_COLS])

    print("K | Inertia | Silhouette")
    for k in range(2, 7):
        km = KMeans(n_clusters=k, random_state=42, n_init=10)
        labels = km.fit_predict(X)
        print(f"{k} | {km.inertia_:.2f} | {silhouette_score(X, labels):.4f}")

    final_km = KMeans(n_clusters=best_k, random_state=42, n_init=10)
    cust["segment"] = final_km.fit_predict(X)

    cust[["customer_id", "segment"]].to_csv("data/processed/customer_segments.csv", index=False)
    joblib.dump({"scaler": scaler, "kmeans": final_km}, "models/segmenter.pkl")

    merged = df.merge(cust[["customer_id", "segment"]], on="customer_id", how="left")
    merged.to_csv("data/processed/orders_model.csv", index=False)

    profile = merged.groupby("segment").agg(
        customers=("customer_id", "nunique"),
        orders_last_90d=("orders_last_90d", "mean"),
        avg_order_value_inr=("avg_order_value_inr", "mean"),
        customer_tenure_days=("customer_tenure_days", "mean"),
        refund_rate=("refund_requested", "mean"),
    )
    print("\nSegment Profile:\n", profile.round(3))


if __name__ == "__main__":
    build_segments(best_k=3)