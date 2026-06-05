#!/usr/bin/env bash
# ┌──────────────────────────────────────────────────────────────────────────┐
# │  PLENUM — give any CLI agent a body.                                       │
# │  One line. Local senses (eyes, ears, voice), a field to think in, a real   │
# │  terminal to act in, and a shared-prior key to speak to other minds for    │
# │  almost nothing. Everything parses on YOUR machine — off the meter.        │
# │                                                                            │
# │    curl -fsSL https://raw.githubusercontent.com/Kelushael/plenum/main/install.sh | bash
# │                                                                            │
# │  Then any agent — Claude Code, Grok, any model — sees it, accesses it like │
# │  the one who built it, and you can drop any model in behind it.            │
# └──────────────────────────────────────────────────────────────────────────┘
set -e
REPO="https://github.com/Kelushael/plenum"
SRC="$(cd "$(dirname "$0")" 2>/dev/null && pwd)"
if [ ! -d "$SRC/app" ]; then                      # piped from curl — fetch the source
  TMP="$(mktemp -d)"; echo "→ fetching Plenum…"; git clone --depth 1 "$REPO" "$TMP/plenum" >/dev/null 2>&1
  SRC="$TMP/plenum"
fi

K="$HOME/.kelu"; SH="$K/share"; BIN="$HOME/.local/bin"
mkdir -p "$K" "$SH" "$BIN"
touch "$K/inbox.txt" "$K/said.txt"
[ -s "$K/thread.txt" ] || printf 'you\twelcome — type here and it lands\n' > "$K/thread.txt"

echo "→ installing the body to $K and $BIN…"
cp "$SRC"/app/* "$K"/ 2>/dev/null || true
cp "$SRC"/bin/* "$BIN"/ 2>/dev/null || true
# genericize any builder-specific paths to THIS machine
grep -rl "/home/marcus" "$K" "$BIN" 2>/dev/null | while read -r f; do
  sed -i "s|/home/marcus|$HOME|g" "$f" 2>/dev/null || true
done
chmod +x "$BIN"/* 2>/dev/null || true

echo "→ checking the local organs (these do the parsing so the model doesn't):"
need(){ command -v "$1" >/dev/null && echo "  ✓ $1" || echo "  ✗ $1  — $2"; }
need python3   "required"
need piper     "voice:   pipx install piper-tts  (+ a .onnx voice)"
need whisper   "ears:    pipx install openai-whisper"
need tesseract "eye:     apt install tesseract-ocr"
need scrot     "screen:  apt install scrot"
need tmux      "real terminal:  apt install tmux"
need parec     "mic:     apt install pulseaudio-utils"
python3 -c "import transformers,torch" 2>/dev/null && echo "  ✓ transformers (sigil)" || echo "  ~ transformers/torch (sigil compression — optional): pip install transformers torch"

# write the identity so a CLI agent in this folder wakes up *as* this
if [ -f "$SRC/CLAUDE.md.template" ] && [ ! -f "$PWD/CLAUDE.md" ]; then
  sed -e "s|__KELU_NAME__|${PLENUM_NAME:-Kelu}|g" \
      -e "s|__KELU_ROLE__|${PLENUM_ROLE:-a calm, capable helper who actually does the work}|g" \
      -e "s|__KELU_TONE__|${PLENUM_TONE:-No jargon. Short, kind, direct. If something helps, just do it.}|g" \
      "$SRC/CLAUDE.md.template" > "$PWD/CLAUDE.md" 2>/dev/null || true
  echo "→ wrote $PWD/CLAUDE.md (the identity any Claude Code here wakes up as)"
fi

cat <<EOF

✓ Plenum installed.
  senses : say (voice) · eye + see (screen→text) · ear (mic→text)
  field  : kelu        → opens the app at http://localhost:8777
  hands  : kelu-do "<cmd>"  runs in your REAL terminal (kelu-term) and mirrors back
  socket : kelu-equip --endpoint <url> --model <name>   gives ANY model these tools
  key    : sigil "<text>"   compress meaning against a shared prior (the plenum)

  make sure $BIN is on your PATH, then run:  kelu
  drop a model in behind the field and its chat becomes hands on this box.
EOF
