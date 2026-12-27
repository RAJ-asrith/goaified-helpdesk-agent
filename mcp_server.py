"""Minimal MCP-style stdio server exposing two read-only tools.
Swap EMPLOYEES for a Postgres query (DATABASE_URL) in docker-compose."""
import json, sys
from agent import mcp_tool
TOOLS=[{"name":"get_leave_balance","description":"Remaining leave for an employee ID"},
       {"name":"get_employee_department","description":"Department for an employee ID"}]
for line in sys.stdin:
    req=json.loads(line); method=req.get("method")
    if method=="tools/list": result={"tools":TOOLS}
    elif method=="tools/call":
        p=req.get("params",{}); result={"content":[{"type":"text","text":mcp_tool(p.get("name",""),p.get("arguments",{}).get("employee_id","E101"))}]}
    else: result={}
    print(json.dumps({"jsonrpc":"2.0","id":req.get("id"),"result":result}),flush=True)
