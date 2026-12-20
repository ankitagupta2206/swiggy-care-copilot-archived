from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from src.agent import run_agent
from src.memory import Memory
from src.predict import RISK_THRESHOLD, predict_one
from src.text import classify_ticket

app = FastAPI(title="Swiggy Care Copilot API")
SESSIONS: dict[str, Memory] = {}


class OrderInput(BaseModel):
    order_id: str
    customer_id: str
    order_date: str
    order_hour: int
    city: str
    city_tier: str
    cuisine_category: str
    membership_level: str
    payment_mode: str
    weather: str
    items_count: int
    order_value_inr: int
    delivery_distance_km: float
    promised_eta_min: int
    actual_delivery_min: int
    restaurant_rating: float
    customer_age: float
    customer_tenure_days: int
    orders_last_90d: int
    avg_order_value_inr: int


class TriageInput(BaseModel):
    ticket_text: str


class AskInput(BaseModel):
    message: str
    session_id: str


@app.get("/health")
def health():
    return {"status": "ok", "model_version": "v2"}


@app.post("/predict-risk")
def predict_risk_endpoint(order: OrderInput):
    prob = predict_one(order.model_dump(), version="v2")
    return {
        "order_id": order.order_id,
        "risk_probability": round(prob, 4),
        "threshold": RISK_THRESHOLD,
        "is_high_risk": prob >= RISK_THRESHOLD,
    }


@app.post("/triage")
def triage_endpoint(payload: TriageInput):
    if not payload.ticket_text.strip():
        raise HTTPException(status_code=400, detail="ticket_text must not be empty")
    cat, conf = classify_ticket(payload.ticket_text)
    return {"category": cat, "confidence": round(conf, 4)}


@app.post("/ask")
def ask_endpoint(payload: AskInput):
    if not payload.session_id.strip():
        raise HTTPException(status_code=400, detail="session_id must not be empty")
    session = SESSIONS.setdefault(payload.session_id, Memory())
    return run_agent(payload.message, session)