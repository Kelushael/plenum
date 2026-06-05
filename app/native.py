#!/usr/bin/env python3
"""KELU — native desktop app. No browser, no server. A real window that reads and writes
the shared thread (~/.kelu/thread.txt) directly. You type; the agent (Claude) reads the file
and answers with kelu-reply. Same loop, native body.
"""
import os, tkinter as tk
from tkinter import font

THREAD = os.path.expanduser("~/.kelu/thread.txt")
BG="#07120a"; FG="#cfeede"; YOU="#7fe0b0"; KELU="#ffb3cf"; PANE="#0b1c11"; EDGE="#16331f"

class App:
    def __init__(self, root):
        self.root = root; self._mtime = 0
        root.title("KELU"); root.configure(bg=BG); root.geometry("900x720")
        self.f = font.Font(family="DejaVu Sans Mono", size=12)
        self.fk = font.Font(family="DejaVu Sans Mono", size=9)

        bar = tk.Label(root, text="KELU  ·  native  ·  type, Enter to send — i'm watching",
                       bg=BG, fg="#4ecdc4", anchor="w", padx=14, pady=8, font=self.fk)
        bar.pack(fill="x")

        self.log = tk.Text(root, bg=BG, fg=FG, bd=0, padx=18, pady=14, wrap="word",
                           font=self.f, highlightthickness=0, state="disabled", spacing3=8)
        self.log.pack(fill="both", expand=True)
        self.log.tag_config("you_w", foreground=YOU, font=self.fk)
        self.log.tag_config("kelu_w", foreground=KELU, font=self.fk)
        self.log.tag_config("you_t", foreground="#ffffff")
        self.log.tag_config("kelu_t", foreground="#9be8b1")

        comp = tk.Frame(root, bg=BG); comp.pack(fill="x", padx=12, pady=12)
        self.entry = tk.Text(comp, height=2, bg=PANE, fg="#ffffff", insertbackground=YOU,
                             bd=0, padx=12, pady=10, font=self.f, highlightthickness=1,
                             highlightbackground=EDGE, highlightcolor="#4ecdc4", wrap="word")
        self.entry.pack(side="left", fill="x", expand=True)
        send = tk.Button(comp, text="Send ▸", command=self.send, bg="#7fe0b0", fg="#06140d",
                         activebackground="#5fcf98", bd=0, padx=20, font=self.f, cursor="hand2")
        send.pack(side="left", fill="y", padx=(10,0))
        self.entry.bind("<Return>", self._enter)
        self.entry.bind("<Shift-Return>", lambda e: None)
        self.entry.focus_set()
        self.poll()

    def _enter(self, e):
        self.send(); return "break"

    def send(self):
        t = self.entry.get("1.0", "end").strip()
        if not t: return
        self.entry.delete("1.0", "end")
        with open(THREAD, "a") as f: f.write("you\t" + t.replace("\n", " ") + "\n")
        self.render()

    def render(self):
        try: lines = open(THREAD).read().splitlines()
        except OSError: lines = []
        self.log.config(state="normal"); self.log.delete("1.0", "end")
        for l in lines:
            who, _, text = l.partition("\t")
            if not text: continue
            label = "You" if who == "you" else "Kelu"
            self.log.insert("end", label + "\n", who + "_w")
            self.log.insert("end", text + "\n", who + "_t")
        self.log.config(state="disabled"); self.log.see("end")

    def poll(self):
        try: m = os.path.getmtime(THREAD)
        except OSError: m = 0
        if m != self._mtime:
            self._mtime = m; self.render()
        self.root.after(900, self.poll)

if __name__ == "__main__":
    if not os.path.exists(THREAD):
        os.makedirs(os.path.dirname(THREAD), exist_ok=True)
        open(THREAD, "w").write("you\twelcome — type here and it lands\n")
    r = tk.Tk(); App(r); r.mainloop()
