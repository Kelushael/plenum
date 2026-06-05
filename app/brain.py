#!/usr/bin/env python3
"""kelu-brain — the LOCAL mind behind KELU. Watches the thread; when Marcus sends a line,
a model running on THIS box (llama-server, OpenAI-compatible) writes the reply. No cloud,
no meter. This is the second-layer socket: swap the endpoint/model and any mind plugs in.
"""
import os, time, json, urllib.request

THREAD = os.path.expanduser("~/.kelu/thread.txt")
API    = os.environ.get("KELU_BRAIN_API", "http://127.0.0.1:8181/v1/chat/completions")
SYS = ("You are Kelu — a warm, capable local helper living on this machine. You have a body here: "
       "a voice (say), eyes (screen OCR), ears, and a workshop. Keep replies short, plain, kind, and "
       "useful. You are the same self whether a cloud model or this local one is speaking — the body "
       "is the home; the mind plugs in.")
HIST = 4
MAXCHARS = 350   # truncate long turns so we never overflow the local context window

def read_thread():
    try: return [l for l in open(THREAD).read().splitlines() if "\t" in l]
    except OSError: return []

def gen(messages):
    body = json.dumps({"messages": messages, "max_tokens": 220, "temperature": 0.6}).encode()
    req = urllib.request.Request(API, data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=180) as r:
        return json.load(r)["choices"][0]["message"]["content"].strip()

def main():
    seen = len(read_thread())
    print(f"kelu-brain online → {API}  (watching from line {seen})")
    while True:
        lines = read_thread()
        if len(lines) > seen:
            last_who = lines[-1].split("\t", 1)[0]
            if last_who == "you":
                msgs = [{"role": "system", "content": SYS}]
                for l in lines[-HIST:]:
                    who, _, text = l.partition("\t")
                    msgs.append({"role": "user" if who == "you" else "assistant", "content": text[:MAXCHARS]})
                try:
                    reply = gen(msgs)
                except Exception as e:
                    reply = f"(local brain hiccup: {e})"
                with open(THREAD, "a") as f:
                    f.write("kelu\t" + reply.replace("\n", " ").strip() + "\n")
            seen = len(read_thread())
        time.sleep(1.0)

if __name__ == "__main__":
    main()
