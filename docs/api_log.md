# API Verification Log

## 1. `GET /health` (HTTP 200)

**Response:**
```text
{"status":"ok","model_version":"v2"}
```

## 2. `POST /predict-risk` (HTTP 200)

**Request:**
```json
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
  "avg_order_value_inr": 420
}
```

**Response:**
```text
{"order_id":"ORD100001","risk_probability":0.1109,"threshold":0.2,"is_high_risk":false}
```

## 3. `POST /predict-risk` (HTTP 200)

**Request:**
```json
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
  "avg_order_value_inr": 610
}
```

**Response:**
```text
{"order_id":"ORD100002","risk_probability":0.4062,"threshold":0.2,"is_high_risk":true}
```

## 4. `POST /predict-risk` (HTTP 200)

**Request:**
```json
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
  "avg_order_value_inr": 310
}
```

**Response:**
```text
{"order_id":"ORD100003","risk_probability":0.0167,"threshold":0.2,"is_high_risk":false}
```

## 5. `POST /triage` (HTTP 200)

**Request:**
```json
{
  "ticket_text": "My rider is 40 minutes late and food is cold"
}
```

**Response:**
```text
{"category":"late_delivery","confidence":0.6606}
```

## 6. `POST /triage` (HTTP 200)

**Request:**
```json
{
  "ticket_text": "Two paneer rolls missing from order ORD100001"
}
```

**Response:**
```text
{"category":"wrong_or_missing_item","confidence":0.6915}
```

## 7. `POST /triage` (HTTP 200)

**Request:**
```json
{
  "ticket_text": "Payment deducted twice via UPI"
}
```

**Response:**
```text
{"category":"payment_failure","confidence":0.8195}
```

## 8. `POST /triage` (HTTP 400)

**Request:**
```json
{
  "ticket_text": "   "
}
```

**Response:**
```text
{"detail":"ticket_text must not be empty"}
```

## 9. `POST /ask` (HTTP 200)

**Request:**
```json
{
  "session_id": "s1",
  "message": "Hi, I am Riya from Bengaluru. Order ORD100001 is late."
}
```

**Response:**
```text
{"answer":"I could not find order ORD100001. Please check the order ID and try again.","trace":[{"thought":"Fetch order details first.","action":"get_order_details","action_input":"ORD100001","observation":{"error":"Order ORD100001 not found."}}]}
```

## 10. `POST /ask` (HTTP 200)

**Request:**
```json
{
  "session_id": "s1",
  "message": "Which order did I complain about?"
}
```

**Response:**
```text
{"answer":"Your name is Riya and the order you complained about is ORD100001. [MEMORY]","trace":[]}
```

## 11. `POST /ask` (HTTP 200)

**Request:**
```json
{
  "session_id": "s1",
  "message": "What is my refund risk policy?"
}
```

**Response:**
```text
{"answer":"## P12 - Escalation [P12]","trace":[{"thought":"Search policy for category refund_status.","action":"search_policy","action_input":"What is my refund risk policy?","observation":{"results":[{"id":"P12","text":"## P12 - Escalation\nA ticket that stays unresolved for 48 hours is escalated to a senior care executive, who must respond within 24 hours. Orders flagged as high refund risk are reviewed by a human before any automatic rejection.","score":0.38709747791290283},{"id":"P02","text":"## P02 - Refund Timelines\nApproved refunds go back to the original payment method. Wallet refunds are instant, UPI refunds take 2 to 3 business days, and card refunds take 5 to 7 business days. Refund timelines start when the refund is approved, not when the order was placed.","score":0.3571317195892334},{"id":"P03","text":"## P03 - Missing or Wrong Items\nA missing or incorrect item must be reported within 2 hours of delivery. Care will either refund the value of the affected item or arrange a replacement delivery, whichever the customer prefers.","score":0.31927987933158875}]}}]}
```

## 12. `POST /ask` (HTTP 400)

**Request:**
```json
{
  "session_id": "   ",
  "message": "Hello"
}
```

**Response:**
```text
{"detail":"session_id must not be empty"}
```
