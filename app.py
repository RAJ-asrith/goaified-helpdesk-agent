"""Tiny stdlib web server: text + voice (Web Speech API) over the same agent."""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from agent import answer

PAGE = """<!doctype html><title>HR/IT Helpdesk Agent</title>
<h1>HR/IT Helpdesk Agent</h1>
<input id=q size=60 placeholder="Ask about leave, WFH, laptop, VPN...">
<button onclick=ask()>Ask</button><button onclick=voice()>🎤 Speak</button>
<pre id=out></pre>
<script>
async function ask(){const r=await fetch('/ask',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({question:q.value})});const d=await r.json();out.textContent=d.answer;speechSynthesis.speak(new SpeechSynthesisUtterance(d.answer));}
function voice(){const rec=new (window.SpeechRecognition||window.webkitSpeechRecognition)();rec.onresult=e=>{q.value=e.results[0][0].transcript;ask();};rec.start();}
</script>"""

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200); self.send_header("Content-Type","text/html"); self.end_headers()
        self.wfile.write(PAGE.encode())
    def do_POST(self):
        n=int(self.headers.get("Content-Length",0))
        data=json.loads(self.rfile.read(n) or b"{}")
        body=json.dumps({"answer": answer(data.get("question",""))}).encode()
        self.send_response(200); self.send_header("Content-Type","application/json"); self.end_headers()
        self.wfile.write(body)

if __name__ == "__main__":
    print("Open http://localhost:8000"); HTTPServer(("localhost",8000),H).serve_forever()
