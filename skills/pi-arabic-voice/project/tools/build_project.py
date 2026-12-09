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
(identical keys, identical timestamps).  Samples left over from an earlier
build that are no longer approved are pruned, so the bundle never ships a
verdict it cannot back with a file (or a file nobody approved).
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys

# audio-relevant files are always refreshed from the source checkout
KEEP = ("voices.json", "say_ar_v2.py", "make_samples.py")
# the audition UI is part of the skill, not of the source project: a full
# checkout usually still has an older page, so these are only seeded when the
# bundle has none (or when --refresh-ui is given) — otherwise a rebuild would
# silently revert the UI that the skill ships.
UI = ("index.html", "index.js", "index.css", "index.php")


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
    ap.add_argument("--refresh-ui", action="store_true",
                    help="also overwrite index.html/js/css/php in the bundle "
                         "with the source checkout's copy")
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
    for name in UI:
        p = os.path.join(src, name)
        target = os.path.join(dst, name)
        if os.path.isfile(p) and (args.refresh_ui or not os.path.isfile(target)):
            shutil.copy2(p, target)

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

    # a bundle must describe exactly one set: samples/ == the keys of
    # data/ratings.json.  Anything a previous build left behind (a verdict
    # that has since been revoked) is removed, not shipped.
    kept = {os.path.basename(rel) for rel in copied}
    pruned = []
    for entry in sorted(os.listdir(os.path.join(dst, "samples", "personas"))):
        if entry.endswith(".mp3") and entry not in kept:
            os.remove(os.path.join(dst, "samples", "personas", entry))
            pruned.append(entry)

    with open(os.path.join(dst, "data", "ratings.json"), "w",
              encoding="utf-8") as f:
        json.dump(approved, f, ensure_ascii=False, indent=4)
        f.write("\n")

    print(f"copied {len(copied)} sample(s) into {dst}")
    print(f"ratings.json: {len(approved)} approved persona(s)")
    if pruned:
        print(f"pruned {len(pruned)} stale sample(s) no longer approved: "
              + ", ".join(pruned))
    for rel in skipped:
        print(f"  skipped {rel}")
    return 0 if copied else 1


if __name__ == "__main__":
    sys.exit(main())
