# API Verification Log

## 1. `GET /health` — HTTP 200

**Response**
```text
{"status":"ok","model_version":"v2"}
```

## 2. `POST /triage` — HTTP 200

**Request**
```json
{
  "ticket_text": "My rider is 40 minutes late and food is cold"
}
```

**Response**
```text
{"category":"late_delivery","confidence":0.6606}
```

## 3. `POST /triage` — HTTP 200

**Request**
```json
{
  "ticket_text": "Two paneer rolls missing from order ORD100001"
}
```

**Response**
```text
{"category":"wrong_or_missing_item","confidence":0.6915}
```

## 4. `POST /triage` — HTTP 200

**Request**
```json
{
  "ticket_text": "Payment deducted twice via UPI"
}
```

**Response**
```text
{"category":"payment_failure","confidence":0.8195}
```

## 5. `POST /ask` — HTTP 200

**Request**
```json
{
  "session_id": "s1",
  "message": "Hi, I am Riya from Bengaluru. Order ORD100001 is late."
}
```

**Response**
```text
{"answer":"I could not find order ORD100001. Please check the order ID and try again.","trace":[{"thought":"Fetch order details first.","action":"get_order_details","action_input":"ORD100001","observation":{"error":"Order ORD100001 not found."}}]}
```

## 6. `POST /ask` — HTTP 200

**Request**
```json
{
  "session_id": "s1",
  "message": "Which order did I complain about?"
}
```

**Response**
```text
{"answer":"Your name is Riya and the order you complained about is ORD100001. [MEMORY]","trace":[]}
```

## 7. `POST /ask` — HTTP 200

**Request**
```json
{
  "session_id": "s1",
  "message": "What is my refund risk policy?"
}
```

**Response**
```text
{"answer":"## P12 - Escalation [P12]","trace":[{"thought":"Search policy for category refund_status.","action":"search_policy","action_input":"What is my refund risk policy?","observation":{"results":[{"id":"P12","text":"## P12 - Escalation\nA ticket that stays unresolved for 48 hours is escalated to a senior care executive, who must respond within 24 hours. Orders flagged as high refund risk are reviewed by a human before any automatic rejection.","score":0.38709747791290283},{"id":"P02","text":"## P02 - Refund Timelines\nApproved refunds go back to the original payment method. Wallet refunds are instant, UPI refunds take 2 to 3 business days, and card refunds take 5 to 7 business days. Refund timelines start when the refund is approved, not when the order was placed.","score":0.3571317195892334},{"id":"P03","text":"## P03 - Missing or Wrong Items\nA missing or incorrect item must be reported within 2 hours of delivery. Care will either refund the value of the affected item or arrange a replacement delivery, whichever the customer prefers.","score":0.31927987933158875}]}}]}
```
