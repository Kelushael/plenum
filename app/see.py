#!/usr/bin/env python3
"""kelu see — the local EYE. Reads the screen frame, inverts+autocontrasts it (our UI is
light-on-dark; tesseract wants dark-on-light), upscales, OCRs it ON THIS MACHINE, and writes
the words to ~/.kelu/share/screen.txt. The picture never crosses into the model — only the
text does, and that text is nearly free.
"""
import os, time, subprocess, tempfile
from PIL import Image, ImageOps

SRC = "/tmp/kelu_share/latest.png"
OUT = os.path.expanduser("~/.kelu/share/screen.txt")
INT = float(os.environ.get("SEE_INTERVAL", "8"))
os.makedirs(os.path.dirname(OUT), exist_ok=True)

def ocr():
    im = Image.open(SRC).convert("L")
    im = ImageOps.autocontrast(ImageOps.invert(im))
    # native res — upscale made tesseract too slow for an ambient loop
    p = tempfile.mktemp(suffix=".png"); im.save(p)
    try:
        txt = subprocess.run(["tesseract", p, "stdout", "--psm", "6"],
                             capture_output=True, text=True, timeout=30).stdout
    finally:
        os.remove(p)
    return "\n".join(l for l in txt.splitlines() if l.strip())

if __name__ == "__main__":
    print("kelu see — local OCR eye → " + OUT)
    while True:
        try:
            t = ocr()
            tmp = OUT + ".t"
            open(tmp, "w").write(t)
            os.replace(tmp, OUT)
        except Exception:
            pass
        time.sleep(INT)
