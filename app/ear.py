#!/usr/bin/env python3
"""kelu-ear — Marcus's voice IN. mic -> whisper -> ~/.kelu/inbox.txt (one line per utterance).

Echo-gated: any 4s chunk captured while Claude's voice is playing (the /tmp/kelu_voice.lock
held by ~/bin/say) is dropped, so my own TTS never transcribes itself. Headphones make it
bulletproof; the gate is the fallback for open speakers.
"""
import os, subprocess, time, audioop, fcntl, tempfile, wave, datetime

INBOX = os.path.expanduser("~/.kelu/inbox.txt")
LOCK  = "/tmp/kelu_voice.lock"
RATE, CHUNK = 16000, 4
GATE  = int(os.environ.get("VOX_GATE", "350"))
MODEL = os.environ.get("VOX_MODEL", "base.en")
os.environ["PULSE_SERVER"] = "unix:/run/user/1000/pulse/native"

def speaking():
    try:
        f = open(LOCK, "a")
        fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        fcntl.flock(f, fcntl.LOCK_UN); f.close()
        return False
    except (IOError, OSError):
        return True

def record(path):
    p = subprocess.Popen(["parec", "--raw", f"--rate={RATE}", "--channels=1", "--format=s16le"],
                         stdout=open(path, "wb"), stderr=subprocess.DEVNULL)
    spoke = False
    for _ in range(CHUNK * 10):
        if speaking():
            spoke = True
        time.sleep(0.1)
    p.terminate()
    try: p.wait(timeout=1)
    except Exception: p.kill()
    return spoke

def silent(raw):
    d = open(raw, "rb").read()
    return len(d) < 1000 or audioop.rms(d, 2) < GATE

def raw_to_wav(raw, wav):
    d = open(raw, "rb").read()
    w = wave.open(wav, "wb"); w.setnchannels(1); w.setsampwidth(2)
    w.setframerate(RATE); w.writeframes(d); w.close()

print("kelu-ear listening — speak (headphones on = no echo). Ctrl-C to stop.")
while True:
    raw = tempfile.mktemp(suffix=".raw")
    spoke_during = record(raw)
    if spoke_during or speaking():          # echo guard: my mouth was open
        os.remove(raw); continue
    if silent(raw):
        os.remove(raw); continue
    wav = raw + ".wav"; raw_to_wav(raw, wav)
    outdir = "/tmp/kelu_ear"; os.makedirs(outdir, exist_ok=True)
    subprocess.run(["whisper", wav, "--model", MODEL, "--language", "en", "--fp16", "False",
                    "--output_format", "txt", "--output_dir", outdir],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    stem = os.path.basename(wav).rsplit(".", 1)[0]
    txtf = os.path.join(outdir, stem + ".txt")
    text = ""
    if os.path.exists(txtf):
        text = open(txtf).read().strip()
        os.remove(txtf)
    for p in (raw, wav):
        try: os.remove(p)
        except OSError: pass
    if text and len(text) > 1 and text.lower() not in ("you", "thank you.", "thanks for watching!"):
        with open(INBOX, "a") as f:
            f.write(text + "\n")
        print("•", text)
