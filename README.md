# HR/IT Helpdesk Agent

An AI helpdesk agent for HR and IT questions, built by Asrith Raj Reddy Poreddy.

## What it does
- **RAG with sources** — answers policy questions from documents in `policies/`, always citing the source file.
- **MCP tools** — `mcp_server.py` exposes two read-only tools (`get_leave_balance`, `get_employee_department`) for employee-specific questions. Read-only is intentional.
- **Guardrails** — prompt-injection attempts are blocked before routing, out-of-scope questions are refused, unanswerable questions are admitted instead of invented, and PII (emails, phone numbers) is redacted from outputs.
- **Voice** — `app.py` serves one page using the browser Web Speech API: speak a question, hear the answer. Spoken input goes through the same guardrails.

## Run it (Python stdlib only, no installs)
```
python3 run_tests.py     # 10 test questions with real answers
python3 app.py           # open http://localhost:8000 (text + voice)
echo '{"jsonrpc":"2.0","id":1,"method":"tools/list"}' | python3 mcp_server.py
```
`docker-compose.yml` provides Postgres + pgvector for the production-shaped version.

## Architecture
`guardrail -> router -> (RAG over policies | MCP tools | refuse) -> PII redaction -> answer`

Retrieval is deliberately small and explainable; the next step is pgvector embeddings plus an LLM behind the same guardrail/router contract.

## Background
Built on my DRDL (DRDO) internship experience: RAG pipeline over 5 open-source LLMs, Apache Lucene search over 10,000+ PDFs with 70% retrieval improvement, and JWT/RBAC/Spring Security — which is where the guardrails and access-control thinking here comes from.

## Test results
See `TEST_RESULTS.txt` — 10 questions: 4 policy answers with sources, 2 employee-data answers via MCP tools, 2 prompt injections blocked, 1 out-of-scope refused, 1 unanswerable admitted.

## Hardest part / what I'd improve
Hardest: making guardrails run before the model on both text and voice without blocking normal HR questions. Improve: real SSO identity instead of employee ID, a bigger evaluation set than 10 questions, and streaming voice.
