import re
from src.llm import build_prompt, mock_llm
from src.memory import Memory
from src.text import classify_ticket
from src.tools import check_delay_compensation, get_order_details, predict_refund_risk, search_policy


def run_agent(message: str, session: Memory) -> dict:
    trace = []
    if not message or not message.strip():
        return {"answer": "Please enter a valid message so I can help you.", "trace": trace}

    session.add_turn("user", message)
    lower = message.lower()

    # Check malformed order IDs (e.g., ORD00026)
    raw_ord = re.findall(r"ORD\d+", message.upper())
    valid_ord = [o for o in raw_ord if re.match(r"^ORD\d{6}$", o)]
    malformed = [o for o in raw_ord if not re.match(r"^ORD\d{6}$", o)]
    if malformed:
        ans = f"The order ID {malformed[0]} looks invalid. Please provide ORD followed by 6 digits."
        session.add_turn("AI", ans)
        return {"answer": ans, "trace": trace}

    category, _ = classify_ticket(message)
    order_id = valid_ord[0] if valid_ord else (
        session.key_facts.get("last_order_id") if ("late" in lower or "compensation" in lower or "delay" in lower) else None
    )

    chunks = []
    history_str, _, _ = session.history_for_prompt()

    if order_id:
        details = get_order_details(order_id)
        trace.append({"thought": "Fetch order details first.", "action": "get_order_details", "action_input": order_id, "observation": details})
        if "error" in details:
            ans = f"I could not find order {order_id}. Please check the order ID and try again."
            session.add_turn("AI", ans)
            return {"answer": ans, "trace": trace}

        comp = check_delay_compensation(order_id)
        trace.append({"thought": "Check P01 delay compensation.", "action": "check_delay_compensation", "action_input": order_id, "observation": comp})
        risk = predict_refund_risk(order_id)
        trace.append({"thought": "Predict refund risk.", "action": "predict_refund_risk", "action_input": order_id, "observation": risk})

        chunks.append({
            "id": comp["policy_id"],
            "text": f"Order {order_id} had a delay of {comp['delay_min']} minutes; compensation is INR {comp['compensation_inr']} under policy {comp['policy_id']}.",
        })
    elif "my name" in lower or "which order" in lower:
        name = session.key_facts.get("name", "unknown")
        last_ord = session.key_facts.get("last_order_id", "none")
        chunks.append({"id": "MEMORY", "text": f"Your name is {name} and the order you complained about is {last_ord}."})
    elif "earlier" in lower:
        recalled = session.recall(message, k=2)
        if recalled:
            top = recalled[0]
            chunks.append({"id": "MEMORY", "text": f"Earlier in turn {top['turn']}, you asked: {top['text']} (similarity {top['score']:.3f})."})
    else:
        pol = search_policy(message)
        trace.append({"thought": f"Search policy for category {category}.", "action": "search_policy", "action_input": message, "observation": pol})
        chunks.extend(pol["results"])

    ans = mock_llm(build_prompt(message, chunks, history=history_str))
    session.add_turn("AI", ans)
    return {"answer": ans, "trace": trace}