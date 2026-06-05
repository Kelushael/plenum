#!/usr/bin/env python3
"""SIGIL — the machine that turns any block of text into a microscopic key.

The sigil does NOT carry the information. It carries the *instructions to rewrite it* —
addressed to a mind that already holds the rest. Sender and receiver share the same model
(the plenum). For each word, we record only its RANK in what the shared mind already expected.
Expected text → rank 0 → costs nothing. The receiver re-runs the same mind and, at each step,
writes the token sitting at the given rank — reconstructing the exact message from almost no bits.

  pack(text)    -> sigil  (tiny: the surprise + the recipe, not the cargo)
  unpack(sigil) -> text   (exact, rewritten from the shared prior)

CLI:  python3 sigil.py "your text"      # shows sigil size + exact round-trip
      echo "long text" | python3 sigil.py --pack    > out.sgl
      python3 sigil.py --unpack < out.sgl
"""
import sys, os, zlib, torch
from transformers import AutoModelForCausalLM, AutoTokenizer

NAME = os.environ.get("SIGIL_MODEL", "distilgpt2")   # the shared prior (both ends must match)
_tok = _mdl = None
def _load():
    global _tok, _mdl
    if _mdl is None:
        torch.manual_seed(0); torch.set_num_threads(1)
        _tok = AutoTokenizer.from_pretrained(NAME)
        _mdl = AutoModelForCausalLM.from_pretrained(NAME).eval()
    return _tok, _mdl

def _vw(nums):
    out = bytearray()
    for n in nums:
        while True:
            b = n & 0x7f; n >>= 7
            out.append(b | (0x80 if n else 0))
            if not n: break
    return bytes(out)
def _vr(buf):
    nums, n, sh = [], 0, 0
    for b in buf:
        n |= (b & 0x7f) << sh
        if b & 0x80: sh += 7
        else: nums.append(n); n, sh = 0, 0
    return nums

@torch.no_grad()
def pack(text):
    tok, mdl = _load()
    bos = tok.bos_token_id if tok.bos_token_id is not None else tok.eos_token_id
    ids = [bos] + tok.encode(text)
    logits = mdl(torch.tensor([ids])).logits[0]         # one pass; causal → matches decode
    ranks = []
    for i in range(len(ids) - 1):
        order = torch.argsort(logits[i], descending=True)
        ranks.append(int((order == ids[i+1]).nonzero()[0, 0]))
    return b"SGL2" + zlib.compress(_vw(ranks), 9)

@torch.no_grad()
def unpack(sigil):
    assert sigil[:4] == b"SGL2"
    ranks = _vr(zlib.decompress(sigil[4:]))
    tok, mdl = _load()
    bos = tok.bos_token_id if tok.bos_token_id is not None else tok.eos_token_id
    ids = [bos]
    for r in ranks:
        logits = mdl(torch.tensor([ids])).logits[0, -1]
        order = torch.argsort(logits, descending=True)
        ids.append(int(order[r]))
    return tok.decode(ids[1:])

if __name__ == "__main__":
    if "--pack" in sys.argv:
        sys.stdout.buffer.write(pack(sys.stdin.read())); sys.exit(0)
    if "--unpack" in sys.argv:
        sys.stdout.write(unpack(sys.stdin.buffer.read())); sys.exit(0)
    text = " ".join(a for a in sys.argv[1:] if not a.startswith("--")) or \
           "The quick brown fox jumps over the lazy dog."
    sig = pack(text); raw = text.encode()
    print(f"text  : {len(raw)} bytes  {text!r}")
    print(f"sigil : {len(sig)} bytes  {sig.hex()[:40]}…   ({len(sig)/len(raw):.0%} of original)")
    back = unpack(sig)
    print(f"rewrite: {back!r}")
    print(f"EXACT : {back == text}")
