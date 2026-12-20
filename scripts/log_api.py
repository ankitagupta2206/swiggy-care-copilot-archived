import json
import urllib.error
import urllib.request

BASE = "http://127.0.0.1:8000"
OUT = "docs/api_log.md"

def req(method, path, payload=None):
    data = json.dumps(payload).encode() if payload is not None else None
    headers = {"Content-Type": "application/json"} if payload is not None else {}
    r = urllib.request.Request(f"{BASE}{path}", data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(r, timeout=15) as resp:
            return resp.status, resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", errors="replace")
    except Exception as e:
        return 0, str(e)

calls = [
    ("GET", "/health", None),
   (
        "POST",
        "/predict-risk",
        {
            "order_id": "ORD100001",
            "customer_id": "CUST1001",
            "order_date": "2026-12-15",
            "order_hour": 20,
            "city": "Bengaluru",
            "city_tier": "Tier-1",
            "cuisine_category": "Biryani",
            "membership_level": "Gold",
            "payment_mode": "UPI",
            "weather": "Clear",
            "items_count": 2,
            "order_value_inr": 450,
            "delivery_distance_km": 4.2,
            "promised_eta_min": 30,
            "actual_delivery_min": 52,
            "restaurant_rating": 4.3,
            "customer_age": 27.0,
            "customer_tenure_days": 340,
            "orders_last_90d": 14,
            "avg_order_value_inr": 420,
        },
    ),
    (
        "POST",
        "/predict-risk",
        {
            "order_id": "ORD100002",
            "customer_id": "CUST1002",
            "order_date": "2026-12-16",
            "order_hour": 21,
            "city": "Hyderabad",
            "city_tier": "Tier-1",
            "cuisine_category": "North Indian",
            "membership_level": "Silver",
            "payment_mode": "Card",
            "weather": "Rain",
            "items_count": 4,
            "order_value_inr": 920,
            "delivery_distance_km": 6.8,
            "promised_eta_min": 40,
            "actual_delivery_min": 74,
            "restaurant_rating": 3.9,
            "customer_age": 34.0,
            "customer_tenure_days": 120,
            "orders_last_90d": 5,
            "avg_order_value_inr": 610,
        },
    ),
    (
        "POST",
        "/predict-risk",
        {
            "order_id": "ORD100003",
            "customer_id": "CUST1003",
            "order_date": "2026-12-17",
            "order_hour": 13,
            "city": "Ranchi",
            "city_tier": "Tier-2",
            "cuisine_category": "South Indian",
            "membership_level": "None",
            "payment_mode": "UPI",
            "weather": "Clear",
            "items_count": 1,
            "order_value_inr": 260,
            "delivery_distance_km": 2.1,
            "promised_eta_min": 25,
            "actual_delivery_min": 24,
            "restaurant_rating": 4.6,
            "customer_age": 23.0,
            "customer_tenure_days": 540,
            "orders_last_90d": 22,
            "avg_order_value_inr": 310,
        },
    ),
    ("POST", "/triage", {"ticket_text": "My rider is 40 minutes late and food is cold"}),
    ("POST", "/triage", {"ticket_text": "Two paneer rolls missing from order ORD100001"}),
    ("POST", "/triage", {"ticket_text": "Payment deducted twice via UPI"}),
    ("POST", "/triage", {"ticket_text": "   "}),
    ("POST", "/ask", {"session_id": "s1", "message": "Hi, I am Riya from Bengaluru. Order ORD100001 is late."}),
    ("POST", "/ask", {"session_id": "s1", "message": "Which order did I complain about?"}),
    ("POST", "/ask", {"session_id": "s1", "message": "What is my refund risk policy?"}),
    ("POST", "/ask", {"session_id": "   ", "message": "Hello"}),
]

md = ["# API Verification Log\n"]
for i, (m, p, body) in enumerate(calls, 1):
    status, text = req(m, p, body)
    print(f"{i}. {m} {p} -> HTTP {status}")
    md.append(f"## {i}. `{m} {p}` (HTTP {status})\n")
    if body is not None:
        md.append("**Request:**\n```json\n" + json.dumps(body, indent=2) + "\n```\n")
    md.append("**Response:**\n```text\n" + text + "\n```\n")

with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(md))

print(f"Wrote {OUT}")
