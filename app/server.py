#!/usr/bin/env python3
"""KELU app server — the message surface + ambient senses.

The body is pad.html. Marcus types into it, hits send, the line lands in
thread.txt. The agent reads thread.txt every turn and appends its replies
to the same file. The pad just watches the thread. No gate, no rule but ours.
"""
import json, os, time, subprocess
from http.server import HTTPServer, BaseHTTPRequestHandler

K = os.path.expanduser("~/.kelu"); SH = os.path.join(K, "share")
PAD = os.path.join(K, "pad.html")
INBOX = os.path.join(K, "inbox.txt"); SAID = os.path.join(K, "said.txt")
SCREEN = os.path.join(SH, "screen.txt"); THREAD = os.path.join(K, "thread.txt")
PORT = int(os.environ.get("KELU_PORT", "8777"))

def tail(path, n=1):
    try:
        lines = [l for l in open(path).read().splitlines() if l.strip()]
        return lines[-n:] if lines else []
    except OSError:
        return []

def thread(n=200):
    out = []
    for l in tail(THREAD, n):
        who, _, text = l.partition("\t")
        if text: out.append({"who": who, "text": text})
    return out

class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def _send(self, code, body, ctype):
        self.send_response(code); self.send_header("Content-Type", ctype)
        self.send_header("Access-Control-Allow-Origin", "*"); self.end_headers()
        self.wfile.write(body if isinstance(body, bytes) else body.encode())
    def do_POST(self):
        if self.path.startswith("/msg"):
            n = int(self.headers.get("Content-Length", 0))
            text = json.loads(self.rfile.read(n) or b"{}").get("text", "").strip()
            if text:
                with open(THREAD, "a") as f: f.write(f"you\t{text}\n")
            self._send(200, json.dumps({"ok": True}), "application/json")
        else:
            self._send(404, "no", "text/plain")
    def do_GET(self):
        if self.path.startswith("/thread"):
            self._send(200, json.dumps(thread()), "application/json")
        elif self.path.startswith("/senses"):
            self._send(200, json.dumps({
                "heard": (tail(INBOX, 1) or [""])[0],
                "seen":  " ".join(tail(SCREEN, 2))[:120],
                "said":  (tail(SAID, 1) or [""])[0],
            }), "application/json")
        elif self.path.startswith("/mom"):
            try: self._send(200, open(os.path.join(K, "mom.html"), "rb").read(), "text/html")
            except OSError: self._send(404, "no mom", "text/plain")
        elif self.path.startswith("/home") or self.path.startswith("/app"):
            try: self._send(200, open(os.path.join(K, "app.html"), "rb").read(), "text/html")
            except OSError: self._send(404, "no app", "text/plain")
        elif self.path.startswith("/terminal"):
            try: txt = subprocess.run(["tmux","capture-pane","-p","-t","kelu","-S","-200"],
                                      capture_output=True, text=True, timeout=4).stdout
            except Exception: txt = "(no terminal — run kelu-term)"
            self._send(200, txt, "text/plain")
        elif self.path.startswith("/render"):
            try: self._send(200, open(os.path.join(K, "render.html"), "rb").read(), "text/html")
            except OSError:
                self._send(200, "<!doctype html><body style='margin:0;background:#060f0b;color:#3a5a45;"
                    "font:13px monospace;display:flex;align-items:center;justify-content:center;height:100vh'>"
                    "the visual renders here</body>", "text/html")
        else:
            try: self._send(200, open(PAD, "rb").read(), "text/html")
            except OSError: self._send(404, "no pad", "text/plain")

if __name__ == "__main__":
    print(f"KELU app on http://localhost:{PORT}")
    HTTPServer(("127.0.0.1", PORT), H).serve_forever()
