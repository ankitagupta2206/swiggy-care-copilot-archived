import urllib.request
import json

URL = "http://127.0.0.1:8000/ask"

def ask(message: str, session_id: str = "verify-001"):
    payload = json.dumps({"session_id": session_id, "message": message}).encode("utf-8")
    req = urllib.request.Request(
        URL,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))

if __name__ == "__main__":
    tests = [
        "What is the refund policy for late delivery?",
        "Check status of order ORD100001",
        "Can I book a flight to Goa?",
    ]
    print("# Agent Verification Report (Part E)\n")
    for m in tests:
        print(f"## Q: {m}")
        try:
            res = ask(m)
            print("```json")
            print(json.dumps(res, indent=2))
            print("```\n")
        except Exception as e:
            print(f"ERROR: {e}\n")
