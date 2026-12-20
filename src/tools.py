import re
import pandas as pd
from src.predict import RISK_THRESHOLD, predict_one
from src.rag import retrieve

ORDER_RE = re.compile(r"^ORD\d{6}$")


def get_order_details(order_id: str) -> dict:
    """Look up an order in data/processed/orders_clean.csv."""
    if not ORDER_RE.match(order_id):
        return {"error": f"Malformed order ID: {order_id}. Expected format ORD followed by 6 digits."}
    df = pd.read_csv("data/processed/orders_clean.csv")
    row = df[df["order_id"] == order_id]
    if row.empty:
        return {"error": f"Order {order_id} not found."}
    r = row.iloc[0]
    delay = int(r["actual_delivery_min"] - r["promised_eta_min"])
    return {
        "order_id": r["order_id"],
        "city": r["city"],
        "payment_mode": r["payment_mode"],
        "promised_eta_min": int(r["promised_eta_min"]),
        "actual_delivery_min": int(r["actual_delivery_min"]),
        "delay_min": delay,
        "order_value_inr": int(r["order_value_inr"]),
        "membership_level": r["membership_level"],
    }


def check_delay_compensation(order_id: str) -> dict:
    """Apply policy P01 late-delivery compensation rules."""
    details = get_order_details(order_id)
    if "error" in details:
        return details
    delay = details["delay_min"]
    amount = 100 if delay >= 60 else (50 if delay >= 30 else 0)
    return {"order_id": order_id, "delay_min": delay, "compensation_inr": amount, "policy_id": "P01"}


def predict_refund_risk(order_id: str) -> dict:
    """Score refund risk using the trained v2 model."""
    if not ORDER_RE.match(order_id):
        return {"error": f"Malformed order ID: {order_id}"}
    df = pd.read_csv("data/processed/orders_clean.csv")
    row = df[df["order_id"] == order_id]
    if row.empty:
        return {"error": f"Order {order_id} not found."}
    order_dict = row.drop(columns=["refund_requested"]).iloc[0].to_dict()
    prob = predict_one(order_dict, version="v2")
    return {"order_id": order_id, "risk_probability": round(prob, 4), "is_high_risk": prob >= RISK_THRESHOLD}


def search_policy(query: str) -> dict:
    """Return top-3 matching policy chunks."""
    return {"results": retrieve(query, k=3)}