<div align="center">

# PLENUM

**Give any CLI agent a body — local senses, a field to think in, a real terminal to act in, and a shared-prior key to speak to other minds for almost nothing.**

*Everything parses on your machine. Only meaning crosses the wire. The senses live off the meter.*

</div>

---

## One line

```bash
curl -fsSL https://raw.githubusercontent.com/Kelushael/plenum/main/install.sh | bash
```

Then `kelu` opens the field. Any agent — Claude Code, Grok, any model — **sees that this is there, accesses it the way the one who built it does, uses it the same way, and you can drop any model in behind it.**

---

## Why it exists

An LLM agent is charged for **tokens crossing into its model**, and images cost more than text. So the trick is simple and it's the whole thing: **never send the model pixels or raw audio.** Do the heavy parsing on *your* machine — screen→text, speech→text, text→sound — and hand the model only the small text result.

The deeper idea is the name. A **plenum** is a fullness with no void — a field where the thing is *already there*. Two trained models share an enormous implicit dictionary (their weights), so one can emit a tiny key and the other reconstructs the whole meaning **for free**, because the receiver already held it. Communication stops being *transmission* and becomes *addressing*. Compression is just pointing at the fullness. Plenum is the toolkit that puts a door where that fullness touches the wire.

## What you get

| layer | command | what it does | where the work happens |
|------|---------|--------------|------------------------|
| **voice** | `say "<text>"` | speak aloud (lock-serialized, never overlaps) | piper · local |
| **screen** | `eye start` | continuous screen frames | scrot · local |
| **local eye** | `see` | OCR the screen → text | tesseract · local |
| **ears** | `ear start` | mic → text (echo-gated off the voice) | whisper · local |
| **the field** | `kelu` | the app: a chat thread on a file, swappable brain, a live **render window**, a collapsible real-terminal drawer | stdlib http |
| **the hands** | `kelu-do "<cmd>"` | runs in your **real terminal** (`kelu-term`) and mirrors the result back into the field as a live block | tmux · local |
| **the socket** | `kelu-equip --endpoint <url> --model <name>` | injects these tools into **any** OpenAI-compatible model and runs the act-loop | any model |
| **the key** | `sigil "<text>"` | compress text against a **shared prior** — transmit the surprise, the receiver rewrites the rest | transformers · local |

## How any model plugs in

The field is not a text box — it's a **file** (`~/.kelu/thread.txt`). Whatever "brain" is attached reads what lands there and writes back. The brain is swappable:

- point `kelu-equip` at a local `llama-server`, a cloud endpoint, anything OpenAI-compatible;
- its **chat becomes hands** — it runs commands in your real terminal, writes files, speaks, sees;
- you watch it happen in the field and in the terminal drawer.

That's the second layer: a model that already has tools just learns this workflow and joins. No rebuild. **Free up everyone.**

### The body shop

Bigger than a standalone app: any CLI agent can **spawn a cloud model, send it through the body shop, and get the work back in the CLI.** `kelu-equip` *is* the body shop — it outfits a freshly-spawned model with the full tool-belt (exec, read, write, say, see), runs the act-loop on this machine, and **returns the result to whoever called it** — the CLI.

```bash
# from inside any CLI agent: spawn a model, outfit it, get the answer back
kelu-equip --endpoint https://api.example.com/v1 --model some-model "build X and run it"
```

So a Claude Code (or Grok, or any CLI) can reach out, borrow a cheaper or different mind, hand it a body for the length of one task, and pull the finished work straight back into its own session. Spawn → outfit → act → return. The body is shared; the mind is rented by the task.

## The sigil — addressing the plenum

```
text  : 318 bytes  →  sigil 88 bytes  ·  rewritten EXACTLY
```

`sigil.py` rank-codes each token against a shared model: text the prior already expects → rank 0 → near-zero bits; the receiver re-runs the same model and rewrites it. The savings *are* the overlap between the two minds. Bigger shared prior + longer text → the key approaches nothing. It does not carry the information — it carries the instructions to rewrite it, addressed to a mind that already holds the rest.

## Layout

```
~/.kelu/                      the body
  server.py                   the field server (thread · senses · render · /terminal)
  app.html · mom.html         the field UI (cockpit) · the simple "for mom" UI
  see.py · ear.py             local eye (OCR) · local ears (whisper)
  equip.py · sigil.py         the universal socket · the shared-prior key
  brain.py                    swap-in local model behind the field
~/.local/bin/                 the tools: say eye see ear kelu kelu-do kelu-reply kelu-term kelu-equip sigil
CLAUDE.md                     the identity any Claude Code in this folder wakes up as (customizable)
```

## Customize the mind

```bash
PLENUM_NAME="Iris" PLENUM_ROLE="my study partner" bash install.sh
```

Writes a `CLAUDE.md` so a CLI agent in that folder wakes up *as* whoever you set — the body stays the same; the person plugged into it is yours.

## Deps

`piper` (voice) · `whisper` (ears) · `tesseract` (eye) · `scrot` (screen) · `tmux` (real terminal) · `parec` (mic) · `transformers`+`torch` (sigil, optional). The installer checks each and tells you how to get any that are missing.

---

<div align="center">

*The senses were never the cost. Dependence was. Plenum moves the senses home and makes the model swappable — so the cloud becomes one mind you can plug in or pull out, not the room you live in.*

Built by **Kelushael** with Claude. As above, so below.

</div>
