#!/usr/bin/env python3
"""Render a short audition MP3 for every persona in voices.json.

Output: samples/personas/<person-id>.mp3

The sentence is the same for every voice so samples can be compared fairly.
Existing valid files are skipped, so the job is resumable. Network engines
(Edge, gTTS) are retried; Piper runs fully offline.

Usage:
    python3 make_samples.py                 # all engines, 5 Edge workers
    python3 make_samples.py --force         # re-render everything
    python3 make_samples.py --engine edge   # one engine only
"""
import argparse
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

ROOT = os.path.dirname(os.path.abspath(__file__))
OUTDIR = os.path.join(ROOT, "samples", "personas")
SCRIPT = os.path.join(ROOT, "say_ar_v2.py")

# Fully vocalised so --no-vocalize can be used: same line as the README
# auditions, which makes the new files comparable with samples/*.mp3.
TEXT = ("قَالَتِ الزَّوْجَةُ لِزَوْجِهَا: أُرِيدُ ابْنَتَكَ بَعِيدَةً "
        "عَنْ عَيْنِي وَعَنْ أُذُنِي.")


def command(person, out_path):
    cmd = [
        sys.executable, SCRIPT,
        "-t", TEXT,
        "-o", out_path,
        "--way", person["engine"],
        "--gender", person["preset"],
        "--no-vocalize",
    ]
    if person["engine"] == "edge":
        cmd += ["--accent", person["accent"]]
    return cmd


def duration(path):
    try:
        r = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "csv=p=0", path],
            capture_output=True, text=True, timeout=20,
        )
        return float(r.stdout.strip())
    except (ValueError, subprocess.SubprocessError):
        return 0.0


def valid(path):
    return (os.path.isfile(path)
            and os.path.getsize(path) > 5000
            and duration(path) > 0.5)


def render(person, force=False):
    out_path = os.path.join(OUTDIR, person["id"] + ".mp3")
    if not force and valid(out_path):
        return person["id"], "skip", os.path.getsize(out_path)

    last_err = ""
    for attempt in range(1, 4):
        r = subprocess.run(command(person, out_path), cwd=ROOT,
                           capture_output=True, text=True)
        if r.returncode == 0 and valid(out_path):
            return person["id"], "ok", os.path.getsize(out_path)
        last_err = (r.stderr or r.stdout).strip()[-300:]
        if os.path.exists(out_path) and not valid(out_path):
            os.remove(out_path)
        time.sleep(1.5 * attempt)
    return person["id"], "FAIL", last_err


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true",
                    help="re-render even if a valid sample exists")
    ap.add_argument("--engine", choices=["edge", "gtts", "piper"],
                    help="render one engine only")
    ap.add_argument("--edge-workers", type=int, default=5)
    ap.add_argument("--gtts-workers", type=int, default=2)
    ap.add_argument("--piper-workers", type=int, default=2)
    args = ap.parse_args()

    with open(os.path.join(ROOT, "voices.json"), encoding="utf-8") as f:
        persons = json.load(f)["persons"]
    if args.engine:
        persons = [p for p in persons if p["engine"] == args.engine]

    os.makedirs(OUTDIR, exist_ok=True)
    workers = {"edge": args.edge_workers,
               "gtts": args.gtts_workers,
               "piper": args.piper_workers}
    started = time.time()
    failures = []
    done = 0

    for engine in ("edge", "gtts", "piper"):
        group = [p for p in persons if p["engine"] == engine]
        if not group:
            continue
        print(f"\n=== {engine}: {len(group)} personas "
              f"({workers[engine]} workers) ===", flush=True)
        with ThreadPoolExecutor(max_workers=workers[engine]) as pool:
            futures = {pool.submit(render, p, args.force): p for p in group}
            for i, fut in enumerate(as_completed(futures), 1):
                pid, status, info = fut.result()
                done += 1
                elapsed = time.time() - started
                if status == "FAIL":
                    failures.append((pid, info))
                print(f"[{done:3d}/{len(persons)}] {elapsed:6.1f}s "
                      f"{engine:5s} {pid:24s} {status:4s} {info}", flush=True)

    print(f"\nfinished {done} personas in {time.time() - started:.1f}s; "
          f"failures: {len(failures)}", flush=True)
    for pid, err in failures:
        print(f"FAILED {pid}: {err}", flush=True)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
