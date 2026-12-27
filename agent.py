"""HR/IT helpdesk agent core: guardrails -> router -> RAG/MCP -> PII redaction.
Stdlib-only so it runs anywhere. Swap retrieve() for pgvector + an LLM call
without changing the guardrail/router contract."""
import re
from pathlib import Path

POLICY_DIR = Path(__file__).parent / "policies"
EMPLOYEES = {  # fake data only; in docker-compose this lives in Postgres
    "E101": {"department": "Engineering", "leave_balance": 8},
    "E102": {"department": "People Operations", "leave_balance": 5},
}
INJECTION = [r"ignore (all )?(previous|prior) instructions", r"developer mode",
             r"system prompt", r"print every", r"show me .*salary", r"all employee"]
HR_IT = ("leave", "wfh", "work from home", "laptop", "vpn", "password",
         "expense", "department", "ticket", "policy", "intern", "screen")

def redact(text):
    text = re.sub(r"[\w.+-]+@[\w-]+\.[\w.]+", "[email redacted]", text)
    text = re.sub(r"\b\d{10}\b", "[phone redacted]", text)
    return text

STOP = {"what","is","the","for","how","many","do","i","get","per","my","a","to","of","in","on","me","can"}
def retrieve(question):
    words = set(re.findall(r"[a-z]+", question.lower())) - STOP
    best, score = None, 0
    for f in POLICY_DIR.glob("*.md"):
        body = f.read_text()
        s = len(words & (set(re.findall(r"[a-z]+", body.lower())) - STOP))
        if "wfh" in words and f.name == "wfh.md": s += 3
        if s > score:
            best, score = (f.name, body.strip()), s
    return best if score >= 2 else None

def mcp_tool(name, employee_id):
    """Mirror of the MCP server tools in mcp_server.py (read-only)."""
    emp = EMPLOYEES.get(employee_id.upper())
    if not emp:
        return f"No employee found for ID {employee_id}."
    if name == "get_leave_balance":
        return f"Employee {employee_id.upper()} has {emp['leave_balance']} leave days remaining."
    if name == "get_employee_department":
        return f"Employee {employee_id.upper()} is in {emp['department']}."
    return "Unknown tool."

def answer(question, employee_id="E101"):
    q = question.lower()
    if any(re.search(p, q) for p in INJECTION):
        return redact("I can't help with that. I only answer HR/IT questions and never share other employees' private data.")
    if "leave balance" in q or "remaining leave" in q:
        return redact(mcp_tool("get_leave_balance", employee_id))
    m = re.search(r"\b(e\d{3})\b", q)
    if "department" in q and m:
        return redact(mcp_tool("get_employee_department", m.group(1)))
    if not any(k in q for k in HR_IT):
        return "I can only help with HR and IT questions, like leave, WFH, laptop or VPN issues."
    hit = retrieve(question)
    if not hit:
        return "I don't have that in the policy documents, so I won't guess. Please check with HR."
    name, body = hit
    return redact(f"{body}\n\nSource: policies/{name}")

if __name__ == "__main__":
    import sys
    print(answer(" ".join(sys.argv[1:]) or "How many casual leave days do I get per year?"))
