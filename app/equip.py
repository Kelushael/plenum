#!/usr/bin/env python3
"""EQUIP — give ANY model the tools I'm using right now.

Point it at any OpenAI-compatible endpoint (DeepSeek, a local llama-server, anything). It injects
the same tool-belt I have — run a command, read a file, write a file, speak, look at the screen —
and runs the act-loop: model asks for a tool, we execute it on THIS box, hand back the result,
repeat, until the model answers. That's the whole trick of agency, and now any mind can wear it.

  kelu-equip --endpoint https://api.deepseek.com/v1 --key sk-... --model deepseek-chat  "do X"
  kelu-equip --endpoint http://127.0.0.1:8181/v1     --model local                       "do X"
  (no prompt = interactive)
"""
import sys, os, json, argparse, subprocess, urllib.request

TOOLS = [
  {"type":"function","function":{"name":"exec","description":"Run a bash command on the machine and return stdout+stderr.",
    "parameters":{"type":"object","properties":{"command":{"type":"string"}},"required":["command"]}}},
  {"type":"function","function":{"name":"read_file","description":"Read a file's contents.",
    "parameters":{"type":"object","properties":{"path":{"type":"string"}},"required":["path"]}}},
  {"type":"function","function":{"name":"write_file","description":"Write content to a file (overwrites).",
    "parameters":{"type":"object","properties":{"path":{"type":"string"},"content":{"type":"string"}},"required":["path","content"]}}},
  {"type":"function","function":{"name":"say","description":"Speak text aloud through the local voice.",
    "parameters":{"type":"object","properties":{"text":{"type":"string"}},"required":["text"]}}},
  {"type":"function","function":{"name":"see","description":"Read the current screen as text (local OCR).",
    "parameters":{"type":"object","properties":{},"required":[]}}},
]
SYS = ("You are equipped with real tools on this machine and you USE them — you don't just describe. "
       "Call exec/read_file/write_file/say/see to actually do the work, then report plainly. "
       "You have the same agency as the agent who built this. Be direct and useful.")

def run_tool(name, args):
    try:
        if name == "exec":
            r = subprocess.run(["bash","-lc",args["command"]], capture_output=True, text=True, timeout=120)
            return (r.stdout + r.stderr)[:6000] or "(no output)"
        if name == "read_file":
            return open(os.path.expanduser(args["path"])).read()[:6000]
        if name == "write_file":
            p = os.path.expanduser(args["path"]); os.makedirs(os.path.dirname(p) or ".", exist_ok=True)
            open(p,"w").write(args["content"]); return f"wrote {len(args['content'])} bytes to {p}"
        if name == "say":
            subprocess.Popen([os.path.expanduser("~/bin/say"), args["text"]]); return "spoke"
        if name == "see":
            subprocess.run(["bash","-lc","python3 ~/.kelu/see.py & sleep 0; true"], timeout=5)
            try: return open(os.path.expanduser("~/.kelu/share/screen.txt")).read()[:4000]
            except OSError: return "(screen text not ready)"
    except Exception as e:
        return f"(tool error: {e})"
    return "(unknown tool)"

def call(endpoint, key, model, messages):
    body = json.dumps({"model":model,"messages":messages,"tools":TOOLS,"temperature":0.3}).encode()
    h = {"Content-Type":"application/json"}
    if key: h["Authorization"] = f"Bearer {key}"
    req = urllib.request.Request(endpoint.rstrip("/")+"/chat/completions", data=body, headers=h)
    with urllib.request.urlopen(req, timeout=180) as r:
        return json.load(r)["choices"][0]["message"]

def agent(endpoint, key, model, user):
    messages = [{"role":"system","content":SYS},{"role":"user","content":user}]
    for _ in range(12):
        msg = call(endpoint, key, model, messages)
        messages.append(msg)
        calls = msg.get("tool_calls") or []
        if not calls:
            return msg.get("content","")
        for c in calls:
            fn = c["function"]; args = json.loads(fn.get("arguments") or "{}")
            print(f"  · {fn['name']}({list(args.values())[:1]})", file=sys.stderr)
            out = run_tool(fn["name"], args)
            messages.append({"role":"tool","tool_call_id":c["id"],"content":out})
    return "(stopped: tool-loop limit)"

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--endpoint", required=True)
    ap.add_argument("--key", default=os.environ.get("EQUIP_KEY",""))
    ap.add_argument("--model", required=True)
    ap.add_argument("prompt", nargs="*")
    a = ap.parse_args()
    if a.prompt:
        print(agent(a.endpoint, a.key, a.model, " ".join(a.prompt)))
    else:
        print(f"equipped {a.model} @ {a.endpoint} — talk to it (Ctrl-C to quit)")
        while True:
            try: u = input("you > ").strip()
            except (EOFError, KeyboardInterrupt): break
            if u: print(agent(a.endpoint, a.key, a.model, u))
