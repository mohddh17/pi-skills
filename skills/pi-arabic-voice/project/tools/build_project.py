#!/usr/bin/env python3
"""Rebuild this bundled audition project from an existing one.

The skill ships a self-contained project (voices.json, say_ar_v2.py,
data/ratings.json, samples/personas/*.mp3) so a fresh machine can speak
without any local setup.  This script copies that subset out of a full
project, e.g. the author's ~/aiphpappa/sound checkout:

    python3 tools/build_project.py --from ~/aiphpappa/sound --into .

Only personas that are marked OK are copied, and only their own sample file:
a persona is approved because that specific sample sounded right, so the
bytes are reproduced verbatim and ratings.json is rebuilt to match them
(identical keys, identical timestamps).
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys

KEEP = ("voices.json", "say_ar_v2.py", "make_samples.py",
        "index.html", "index.js", "index.css", "index.php")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--from", dest="src", required=True,
                    help="a complete audition project to copy from")
    ap.add_argument("--into", dest="dst", default=os.path.dirname(
        os.path.dirname(os.path.abspath(__file__))),
        help="bundled project directory (default: the parent of tools/)")
    ap.add_argument("--all-samples", action="store_true",
                    help="copy every persona sample, not only approved ones")
    args = ap.parse_args(argv)

    src = os.path.abspath(args.src)
    dst = os.path.abspath(args.dst)
    need = ("voices.json", "say_ar_v2.py", os.path.join("data", "ratings.json"))
    missing = [n for n in need if not os.path.isfile(os.path.join(src, n))]
    if missing:
        raise SystemExit(f"{src} is not a complete project; missing: "
                         + ", ".join(missing))

    for name in KEEP:
        p = os.path.join(src, name)
        if os.path.isfile(p):
            shutil.copy2(p, os.path.join(dst, name))

    with open(os.path.join(src, "voices.json"), encoding="utf-8") as f:
        voices = json.load(f)
    by_sample = {p["sample"]: p for p in voices["persons"]}
    with open(os.path.join(src, "data", "ratings.json"), encoding="utf-8") as f:
        ratings = json.load(f)

    wanted = {k: v for k, v in ratings.items() if v.get("ok") is True}
    if args.all_samples:
        wanted = {p["sample"]: {"ok": False} for p in voices["persons"]}

    os.makedirs(os.path.join(dst, "samples", "personas"), exist_ok=True)
    os.makedirs(os.path.join(dst, "data"), exist_ok=True)
    copied, skipped = [], []
    for rel in sorted(wanted):
        if rel not in by_sample:
            skipped.append(f"{rel} (not in voices.json)")
            continue
        source = os.path.join(src, rel)
        if not os.path.isfile(source):
            skipped.append(f"{rel} (sample missing)")
            continue
        target = os.path.join(dst, rel)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        shutil.copy2(source, target)
        copied.append(rel)

    approved = {rel: rec for rel, rec in wanted.items() if rel in copied}
    if args.all_samples:
        approved = {}
    with open(os.path.join(dst, "data", "ratings.json"), "w",
              encoding="utf-8") as f:
        json.dump(approved, f, ensure_ascii=False, indent=4)
        f.write("\n")

    print(f"copied {len(copied)} sample(s) into {dst}")
    print(f"ratings.json: {len(approved)} approved persona(s)")
    for rel in skipped:
        print(f"  skipped {rel}")
    return 0 if copied else 1


if __name__ == "__main__":
    sys.exit(main())
