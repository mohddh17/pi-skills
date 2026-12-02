#!/usr/bin/env python3
"""Structure-only checker. Never edits or decorates text (decoration is the LLM's job)."""
import json, re, sys

TASHKEEL = re.compile(r"[\u064B-\u0652]")
ARABIC = re.compile(r"[\u0621-\u064A]")

def main(path):
    errs, warns = [], []
    d = json.load(open(path, encoding="utf-8"))
    chars = d.get("characters", {})
    scenes = d.get("scenes", {})
    if "reader" not in chars: errs.append("characters.reader missing")
    for k, v in chars.items():
        for part in ("Face shape", "Face parts", "Clothing", "Voice"):
            if part not in v: errs.append(f"character {k}: missing '{part}'")
    keys = list(scenes)
    if not keys or keys[0] != "title": errs.append("first scene must be 'title'")
    if not keys or keys[-1] != "moral": errs.append("last scene must be 'moral'")
    for sk, s in scenes.items():
        for f in ("place", "characters", "narrations"):
            if f not in s: errs.append(f"{sk}: missing {f}")
        if sk == "title" and "titletext" not in s: errs.append("title: missing titletext")
        if sk == "moral" and "moraltext" not in s: errs.append("moral: missing moraltext")
        sc = s.get("characters", [])
        if "reader" not in sc: errs.append(f"{sk}: reader not in characters")
        for c in sc:
            if c not in chars: errs.append(f"{sk}: unknown character {c}")
        nar = s.get("narrations", [])
        if nar and list(nar[0])[0] != "reader": errs.append(f"{sk}: reader must speak first")
        texts = [s.get("titletext"), s.get("moraltext")]
        for n in nar:
            if len(n) != 1: errs.append(f"{sk}: each narration must have one key"); continue
            (who, txt), = n.items()
            if who not in sc: errs.append(f"{sk}: speaker {who} not in scene characters")
            texts.append(txt)
        for t in filter(None, texts):
            letters = len(ARABIC.findall(t)); marks = len(TASHKEEL.findall(t))
            if letters and marks / letters < 0.5:
                warns.append(f"{sk}: text looks under-voweled: {t[:30]}…")
    for e in errs: print("ERROR:", e)
    for w in warns: print("WARN:", w)
    print("OK" if not errs else f"{len(errs)} error(s)")
    sys.exit(1 if errs else 0)

if __name__ == "__main__":
    main(sys.argv[1])
