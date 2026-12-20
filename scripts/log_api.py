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
    ("POST", "/triage", {"ticket_text": "My rider is 40 minutes late and food is cold"}),
    ("POST", "/triage", {"ticket_text": "Two paneer rolls missing from order ORD100001"}),
    ("POST", "/triage", {"ticket_text": "Payment deducted twice via UPI"}),
    ("POST", "/ask", {"session_id": "s1", "message": "Hi, I am Riya from Bengaluru. Order ORD100001 is late."}),
    ("POST", "/ask", {"session_id": "s1", "message": "Which order did I complain about?"}),
    ("POST", "/ask", {"session_id": "s1", "message": "What is my refund risk policy?"}),
]

md = ["# API Verification Log\n"]
for i, (m, p, body) in enumerate(calls, 1):
    status, text = req(m, p, body)
    print(f"{i}. {m} {p} -> HTTP {status}")
    md.append(f"## {i}. `{m} {p}` — HTTP {status}\n")
    if body is not None:
        md.append("**Request**\n```json\n" + json.dumps(body, indent=2) + "\n```\n")
    md.append("**Response**\n```text\n" + text + "\n```\n")

with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(md))
print(f"Wrote {OUT}")
