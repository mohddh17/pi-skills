#!/usr/bin/env python3
"""Validate a scenario.md produced by the story-to-scenario skill.

Usage:
    python check_scenario.py scenario.md [--wps 2.5] [--pad 0.4]

Checks (errors fail the run, warnings are advice):
  * every shot in the shot list has a matching "### Snn-SHnn" visuals heading, and vice versa
  * the timeline is contiguous, starting at 0.0, and "Total runtime" equals the sum of durations
  * every CHAR/LOC/PROP id used in shots is defined, and defined ids are used
  * every spoken line points to an existing shot and fits inside that shot
    (words / wps + pad seconds; assumes space-separated words)
  * audio ids (Ann / Mn / Fn) used in the shot list are defined in section 7
Python 3 standard library only.
"""
import argparse
import re
import sys

SHOT_RE = re.compile(r"^S\d{2}-SH\d{2}$")
ID_RE = re.compile(r"\b(?:CHAR|LOC|PROP)-\d+\b")
AUDIO_RE = re.compile(r"\b[AMF]\d{1,3}\b")


def split_row(line):
    cells = [c.strip() for c in line.strip().strip("|").split("|")]
    return cells


def parse_tables(lines):
    """Yield (header_cells_lowercased, [row_cells...]) for each markdown table."""
    i = 0
    while i < len(lines):
        if lines[i].lstrip().startswith("|") and i + 1 < len(lines) \
                and re.match(r"^\s*\|[\s:|-]+\|\s*$", lines[i + 1]):
            header = [h.lower() for h in split_row(lines[i])]
            rows = []
            j = i + 2
            while j < len(lines) and lines[j].lstrip().startswith("|"):
                rows.append(split_row(lines[j]))
                j += 1
            yield header, rows
            i = j
        else:
            i += 1


def col(header, *names):
    for n in names:
        for idx, h in enumerate(header):
            if h.startswith(n):
                return idx
    return None


def num(text):
    m = re.search(r"-?\d+(?:\.\d+)?", text)
    return float(m.group()) if m else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--wps", type=float, default=2.5, help="speech words per second")
    ap.add_argument("--pad", type=float, default=0.4, help="seconds of padding around speech")
    args = ap.parse_args()

    text = open(args.path, encoding="utf-8").read()
    lines = text.splitlines()
    errors, warnings = [], []

    # ---- definitions (### headings) ---------------------------------------
    defined_ids = set(re.findall(r"^###\s+((?:CHAR|LOC|PROP)-\d+)\b", text, re.M))
    visual_shots = re.findall(r"^###\s+(S\d{2}-SH\d{2})\b", text, re.M)

    # ---- tables -------------------------------------------------------------
    shots = []          # dicts in file order
    spoken = []         # dicts
    sound_cues = set()  # M1, F1 ...
    for header, rows in parse_tables(lines):
        if col(header, "shot") == 0 and col(header, "dur") is not None:
            c = {k: col(header, *v) for k, v in {
                "shot": ("shot",), "start": ("start",), "dur": ("dur",),
                "screen": ("on screen",), "audio": ("audio",)}.items()}
            for r in rows:
                if not r or not SHOT_RE.match(r[0]):
                    continue
                get = lambda k: r[c[k]] if c[k] is not None and c[k] < len(r) else ""
                shots.append({"id": r[0], "start": num(get("start")),
                              "dur": num(get("dur")), "screen": get("screen"),
                              "audio": get("audio")})
        elif col(header, "line") == 0 and col(header, "text") is not None:
            c = {"line": 0, "shot": col(header, "shot"), "text": col(header, "text"),
                 "speaker": col(header, "speaker")}
            for r in rows:
                if len(r) <= max(v for v in c.values() if v is not None):
                    continue
                if re.match(r"^A\d+$", r[0]):
                    spoken.append({"line": r[0], "shot": r[c["shot"]],
                                   "text": r[c["text"]]})
        elif col(header, "cue") == 0:
            for r in rows:
                if r and re.match(r"^[MF]\d+$", r[0]):
                    sound_cues.add(r[0])

    if not shots:
        errors.append("no shot-list rows found (need a table whose first columns are "
                      "'Shot | Start (s) | Dur (s) ...' with ids like S01-SH01)")
    if not defined_ids:
        warnings.append("no CHAR-/LOC-/PROP- definitions found as '### ID · Name' headings")

    # ---- shot ids / visuals ---------------------------------------------------
    ids = [s["id"] for s in shots]
    for dup in sorted({i for i in ids if ids.count(i) > 1}):
        errors.append(f"duplicate shot id {dup}")
    for i in ids:
        if i not in visual_shots:
            errors.append(f"{i} is in the shot list but has no '### {i}' entry in the visuals section")
    for i in visual_shots:
        if i not in ids:
            errors.append(f"'### {i}' visuals entry has no row in the shot list")

    # ---- timeline ----------------------------------------------------------------
    cursor = 0.0
    total = 0.0
    for s in shots:
        if s["start"] is None or s["dur"] is None:
            errors.append(f"{s['id']}: start or duration is not a number")
            continue
        if abs(s["start"] - cursor) > 0.06:
            errors.append(f"{s['id']}: starts at {s['start']} but the previous shot ends at {cursor:.1f}")
        if s["dur"] < 1.0:
            warnings.append(f"{s['id']}: very short ({s['dur']} s)")
        if s["dur"] > 12.0:
            warnings.append(f"{s['id']}: long ({s['dur']} s) — consider splitting or adding motion beats")
        cursor = s["start"] + s["dur"]
        total += s["dur"]

    m = re.search(r"Total runtime[^0-9\n]*(\d+(?:\.\d+)?)\s*s", text, re.I)
    if not m:
        errors.append("missing a 'Total runtime: N s' line at the end of the shot list")
    elif abs(float(m.group(1)) - total) > 0.11:
        errors.append(f"stated total runtime {m.group(1)} s but shot durations add up to {total:.1f} s")

    # ---- id references ---------------------------------------------------------------
    visuals_text = ""
    sec = re.search(r"^##\s+6\.", text, re.M)
    if sec:
        end = re.search(r"^##\s+7\.", text[sec.end():], re.M)
        visuals_text = text[sec.start(): sec.end() + (end.start() if end else len(text))]
    used = set()
    for s in shots:
        used.update(ID_RE.findall(s["screen"]))
    used.update(ID_RE.findall(visuals_text))
    for u in sorted(used - defined_ids):
        errors.append(f"{u} is used in shots but never defined as a '### {u} · Name' heading")
    for d in sorted(defined_ids - used):
        warnings.append(f"{d} is defined but never used in any shot")

    # ---- speech ----------------------------------------------------------------------------
    by_shot = {s["id"]: s for s in shots}
    need = {}
    for sp in spoken:
        if sp["shot"] not in by_shot:
            errors.append(f"{sp['line']} points to unknown shot {sp['shot']}")
            continue
        words = len(sp["text"].split())
        need[sp["shot"]] = need.get(sp["shot"], 0.0) + words / args.wps
    for sid, secs in need.items():
        required = secs + args.pad
        dur = by_shot[sid]["dur"]
        if dur is not None and required > dur + 0.05:
            errors.append(f"{sid}: speech needs ~{required:.1f} s but the shot lasts {dur} s")

    spoken_ids = {sp["line"] for sp in spoken}
    for s in shots:
        for a in AUDIO_RE.findall(s["audio"]):
            if a.startswith("A") and a not in spoken_ids:
                errors.append(f"{s['id']}: audio {a} is not defined in the spoken-lines table")
            if a[0] in "MF" and a not in sound_cues:
                errors.append(f"{s['id']}: audio {a} is not defined in the music & sound table")
    for sp in spoken:
        sh = by_shot.get(sp["shot"])
        if sh and sp["line"] not in sh["audio"]:
            warnings.append(f"{sp['line']} is assigned to {sp['shot']} but not listed in that shot's Audio column")

    # ---- report ----------------------------------------------------------------------------
    print(f"{len(shots)} shots, {len(spoken)} spoken lines, total {total:.1f} s "
          f"({int(total // 60)}:{int(round(total % 60)):02d})")
    for w in warnings:
        print(f"WARNING: {w}")
    for e in errors:
        print(f"ERROR:   {e}")
    if errors:
        print(f"\nFAILED with {len(errors)} error(s).")
        sys.exit(1)
    print("\nOK")


if __name__ == "__main__":
    main()
