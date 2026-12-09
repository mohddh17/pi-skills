#!/usr/bin/env python3
"""voice.py — Arabic speech built on THIS project's auditions, approved only.

An audition project answers one question with audio instead of guesswork:
162 Arabic personas (144 Edge neural, 9 gTTS, 9 Piper) rendered from one
identical sentence, listened to in the web page, and each one marked OK or
not.  The marks live in data/ratings.json.

This skill ships one such project in ../project (voices.json, say_ar_v2.py,
data/ratings.json, samples/personas/*.mp3), so the skill works on a fresh
machine with no setup; point --project / $AR_VOICE_PROJECT at your own
checkout to use your own auditions instead.

This script is the single door between that listening session and speech
generation: it refuses every persona the user did not mark OK, and it
reproduces the approved persona with exactly the parameters that were
auditioned (engine, accent, gender preset, rate, pitch) by calling the
project's own say_ar_v2.py.

Subcommands
  list    approved personas (default) or the whole catalogue (--all)
  persona one persona's record and the exact CLI that reproduces it
  say     Arabic text -> MP3 with an approved persona
  cast    a multi-speaker script (JSON) -> one MP3 + parts + manifest
  ok      mark / unmark a persona OK (writes the web UI's ratings.json)
  verify  every approved persona's sample must exist and be playable
  roster  the CURRENT approved set (text / --markdown / --json)

Exit codes: 0 ok, 1 verification failure, 2 refused (not approved/unknown).

Examples
  voice.py list --accent sy
  voice.py list --all --engine gtts
  voice.py say -t "السَّلَامُ عَلَيْكُمْ" -o hi.mp3 --accent sy --gender man
  voice.py say -i story.txt -o story.mp3 --person edge-tn-woman
  voice.py cast -i cast.json -o scene.mp3
  voice.py roster --markdown         # the current approved set, for docs
  voice.py ok edge-tn-man            # approve after listening
  voice.py ok gtts-child --off       # undo a verdict
  voice.py verify
"""
from __future__ import annotations

import argparse
import datetime as _dt
import fcntl
import json
import os
import subprocess
import sys
import tempfile

MARKERS = ("voices.json", "say_ar_v2.py")
RATINGS = os.path.join("data", "ratings.json")
LOCK = os.path.join("data", "ratings.lock")
SAMPLE_DIR = os.path.join("samples", "personas")
# the project bundled with the skill: ../project next to scripts/, so a
# fresh install on any machine can speak without any local setup
BUNDLED_PROJECT = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "project")
# last resort: the author's default audition project, kept for convenience
FALLBACK_PROJECT = os.path.expanduser("~/aiphpappa/sound")


class Refused(SystemExit):
    """A persona is unknown or not marked OK: nothing is synthesized."""

    def __init__(self, message):
        super().__init__(2)
        self.message = message


# ---------------------------------------------------------------- project ---
def look_for_project(start):
    """Walk up from `start` until the three project files are all present."""
    cur = start
    while True:
        if all(os.path.isfile(os.path.join(cur, m)) for m in MARKERS) \
                and os.path.isfile(os.path.join(cur, RATINGS)):
            return cur
        parent = os.path.dirname(cur)
        if parent == cur:
            return None
        cur = parent


def find_project(start=None):
    """Locate the sound project.

    Order: --project, then upward from cwd, then $AR_VOICE_PROJECT, then the
    project bundled with this skill, then the author's checkout.
    """
    env = os.environ.get("AR_VOICE_PROJECT")
    if start:
        probe = look_for_project(os.path.abspath(start))
        if probe is None:
            raise SystemExit(f"--project {start}: no voices.json + say_ar_v2.py "
                             "+ data/ratings.json there")
        return probe

    for seed in (os.getcwd(), env, BUNDLED_PROJECT, FALLBACK_PROJECT):
        if not seed:
            continue
        probe = look_for_project(os.path.abspath(seed))
        if probe:
            return probe

    raise SystemExit(
        "cannot find the sound project (needs voices.json, say_ar_v2.py, "
        "data/ratings.json).\nThis skill bundles one at "
        f"{BUNDLED_PROJECT} — if it is missing, the install is incomplete; "
        "otherwise run from inside your own project, set AR_VOICE_PROJECT, "
        "or pass --project /path/to/sound.")


def load_voices(project):
    with open(os.path.join(project, "voices.json"), encoding="utf-8") as f:
        return json.load(f)


def load_ratings(project):
    path = os.path.join(project, RATINGS)
    if not os.path.isfile(path):
        return {}
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def is_ok(ratings, persona):
    """True only when this persona's own sample file was marked OK."""
    rel = persona.get("sample") or ""
    rec = ratings.get(rel)
    return bool(isinstance(rec, dict) and rec.get("ok") is True)


def approved(data, ratings):
    return [p for p in data["persons"] if is_ok(ratings, p)]


# ------------------------------------------------------------------ tools ---
def duration(path):
    try:
        r = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "csv=p=0", path],
            capture_output=True, text=True, timeout=60)
        return round(float(r.stdout.strip()), 3)
    except (ValueError, OSError, subprocess.SubprocessError):
        return 0.0


def sample_ok(path):
    return (os.path.isfile(path) and os.path.getsize(path) > 5000
            and duration(path) > 0.5)


def talk(persona):
    """Human line for one persona."""
    kind = "native" if persona.get("native") else (
        "synthetic" if persona.get("synthetic") else "prosody")
    where = persona.get("locale") or persona.get("engine")
    return (f"{persona['id']:<18} {persona['engine']:<5} "
            f"{persona['preset']:<12} {where:<6} {kind:<9} "
            f"{persona.get('voice_id') or '-':<24} {persona['display_name']}")


def repro_cli(persona, text="TEXT", out="out.mp3"):
    """The say_ar_v2.py call that reproduces this persona exactly."""
    q = lambda s: "'" + str(s).replace("'", "'\\''") + "'"
    cmd = [sys.executable, "say_ar_v2.py", "-t", q(text), "-o", q(out),
           "--way", persona["engine"], "--gender", persona["preset"]]
    if persona["engine"] == "edge":
        cmd += ["--accent", persona["accent"]]
        if persona.get("rate"):
            cmd += ["--rate=" + str(persona["rate"])]
        if persona.get("pitch"):
            cmd += ["--pitch=" + str(persona["pitch"])]
    return " ".join(cmd)


# --------------------------------------------------------------- renderers ---
def render(project, persona, text, out, pause_scale=1.0, bitrate="64k",
           no_vocalize=False, length_scale=None, save_text=None, quiet=False):
    """Synthesize `text` with `persona` via the project's say_ar_v2.py."""
    # say_ar_v2.py runs with cwd=project, so a relative -o would land inside
    # the project; the output belongs where the caller asked for it
    out = os.path.abspath(out)
    script = os.path.join(project, "say_ar_v2.py")
    cmd = [sys.executable, script, "-t", text, "-o", out,
           "--way", persona["engine"], "--gender", persona["preset"],
           "--pause-scale", str(pause_scale), "--bitrate", bitrate]
    if persona["engine"] == "edge":
        cmd += ["--accent", persona["accent"]]
        if persona.get("rate"):
            cmd += ["--rate=" + str(persona["rate"])]
        if persona.get("pitch"):
            cmd += ["--pitch=" + str(persona["pitch"])]
    if persona["engine"] == "piper" and length_scale is not None:
        cmd += ["--length-scale", str(length_scale)]
    if no_vocalize:
        cmd += ["--no-vocalize"]
    if save_text:
        cmd += ["--save-text", save_text]

    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    # always capture: a failure must be explainable, and say_ar_v2 prints
    # its progress on stderr, which belongs on our stderr either way
    r = subprocess.run(cmd, cwd=project, capture_output=True, text=True)
    log = (r.stdout or "") + (r.stderr or "")
    # quiet=True (cast parts) stays silent on success but never hides a
    # failure; quiet="stderr" keeps stdout clean for --json
    if quiet is True:
        if r.returncode != 0:
            sys.stderr.write(log[-1500:])
    else:
        sys.stderr.write(log)
    if r.returncode != 0 or not os.path.isfile(out):
        raise SystemExit(engine_error(persona, log))
    return out


def engine_error(persona, log):
    """Turn a failed render into an actionable message."""
    missing = None
    for mod in ("edge_tts", "gtts", "piper", "numpy"):
        if f"No module named '{mod}'" in log:
            missing = mod
            break
    if missing:
        pip = {"edge_tts": "edge-tts", "gtts": "gTTS",
               "piper": "piper-tts", "numpy": "numpy"}[missing]
        return (f"engine not installed: {persona['id']} needs '{pip}' "
                f"(python3 -m pip install {pip}).\n"
                f"Approved personas that need no install: run voice.py list "
                f"and pick a gtts-* one (needs 'gTTS') or another engine you "
                f"have. Nothing was synthesized.")
    if "ffmpeg" in log and ("not found" in log or "No such file" in log):
        return (f"ffmpeg is required for {persona['id']} but is not on PATH; "
                "install it (apt install ffmpeg / brew install ffmpeg).")
    tail = log.strip()[-600:]
    return f"synthesis failed for {persona['id']}:\n{tail}"


def pick(people, accent=None, gender=None, engine=None):
    """Deterministic choice among approved personas, or a Refused listing."""
    pool = people
    if engine:
        pool = [p for p in pool if p["engine"] == engine]
    if accent:
        pool = [p for p in pool if p.get("accent") == accent]
    if gender:
        pool = [p for p in pool if p["preset"] == gender]

    if not pool:
        approved_lines = "\n  ".join(talk(p) for p in people) or "(none)"
        raise Refused(
            f"no APPROVED voice matches accent={accent} gender={gender} "
            f"engine={engine}.\nApproved voices are:\n  {approved_lines}\n"
            "Listen to a candidate's sample (voice.py persona ID prints its "
            "path) and approve it with: voice.py ok ID\n"
            "or open the project's index.html with `php -S 127.0.0.1:8000`.")

    # prefer a real (non-synthetic) voice, then a stable id order
    def rank(p):
        return (bool(p.get("synthetic")), bool(p.get("base_voice_gender")
                                              not in ("female", "male")),
                p["id"])

    return sorted(pool, key=rank)[0]


# -------------------------------------------------------------- subcommands ---
def cmd_list(args, project, data, ratings):
    people = data["persons"] if args.all else approved(data, ratings)
    if args.engine:
        people = [p for p in people if p["engine"] == args.engine]
    if args.accent:
        people = [p for p in people if p.get("accent") == args.accent]
    if args.gender:
        people = [p for p in people if p["preset"] == args.gender]

    if args.json:
        json.dump(people, sys.stdout, ensure_ascii=False, indent=2)
        print()
        return 0

    total = len(data["persons"])
    n_ok = len(approved(data, ratings))
    print(f"project: {project}")
    print(f"catalogue: {total} personas, {n_ok} marked OK"
          f"{'' if args.all else '  (showing approved only; --all = everything)'}")
    print(f"  {'id':<18} {'engine':<5} {'preset':<12} {'place':<6} "
          f"{'kind':<9} {'voice':<24} display name")
    for p in people:
        print("  " + talk(p))
    print(f"\n{len(people)} row(s)")
    return 0


def cmd_persona(args, project, data, ratings):
    by_id = {p["id"]: p for p in data["persons"]}
    persona = by_id.get(args.id)
    if not persona:
        raise Refused(f"unknown persona {args.id!r}; try: voice.py list --all")
    rec = {k: persona[k] for k in persona if k != "cli"}
    rec["approved"] = is_ok(ratings, persona)
    rec["sample_exists"] = sample_ok(os.path.join(project, persona["sample"]))
    if args.json:
        print(json.dumps(rec, ensure_ascii=False, indent=2))
    else:
        print("  " + talk(persona))
        print(f"  approved : {rec['approved']}")
        print(f"  sample   : {persona['sample']}"
              f" ({rec['sample_exists'] and 'present' or 'MISSING'})")
        print(f"  reproduce: cd {project} && {repro_cli(persona)}")
    return 0


def cmd_say(args, project, data, ratings):
    people = approved(data, ratings)
    if not people:
        raise Refused("no persona is marked OK yet. Listen to the samples in "
                      f"{os.path.join(project, SAMPLE_DIR)} (or the project's "
                      "index.html via `php -S 127.0.0.1:8000`) and approve "
                      "each voice you accept with: voice.py ok ID")

    if args.person:
        by_id = {p["id"]: p for p in data["persons"]}
        persona = by_id.get(args.person)
        if not persona:
            raise Refused(f"unknown persona {args.person!r}; "
                          "try: voice.py list --all")
        if not is_ok(ratings, persona) and not args.allow_unapproved:
            raise Refused(
                f"{persona['id']} is NOT marked OK — refusing to synthesize.\n"
                f"Approve it first: voice.py ok {persona['id']}\n"
                "or pick an approved voice: voice.py list")
    else:
        persona = pick(people, args.accent, args.gender, args.engine)
        if args.gender or args.accent or args.engine:
            print(f"[voice] approved match -> {persona['id']} "
                  f"({persona['display_name']})", file=sys.stderr)

    if args.text is not None:
        text = args.text
    elif args.input:
        with open(args.input, encoding="utf-8") as f:
            text = f.read()
    elif sys.stdin.isatty():
        raise SystemExit("give -t TEXT, -i FILE, or pipe text on stdin")
    else:
        text = sys.stdin.read()
    if not text.strip():
        raise SystemExit("empty input")

    out = args.output
    render(project, persona, text, out, args.pause_scale, args.bitrate,
           args.no_vocalize, args.length_scale, args.save_text,
           quiet="stderr" if args.json else False)
    info = {"persona": persona["id"], "engine": persona["engine"],
            "accent": persona.get("accent"), "preset": persona["preset"],
            "voice_id": persona.get("voice_id"),
            "rate": persona.get("rate"), "pitch": persona.get("pitch"),
            "output": out, "bytes": os.path.getsize(out),
            "seconds": duration(out), "text_chars": len(text)}
    if args.json:
        print(json.dumps(info, ensure_ascii=False, indent=2))
    else:
        print(f"[voice] {persona['id']} -> {out} "
              f"({info['bytes']}B, {info['seconds']}s)")
    return 0


def _import_project_dsp(project):
    # import only: never leave a __pycache__ inside the user's project
    sys.dont_write_bytecode = True
    if project not in sys.path:
        sys.path.insert(0, project)
    import say_ar_v2  # noqa: E402  (the project's own DSP helpers)
    return say_ar_v2


def cmd_cast(args, project, data, ratings):
    """Multi-speaker script -> parts + one joined MP3 + timing manifest."""
    with open(args.input, encoding="utf-8") as f:
        script = json.load(f)
    cast = script.get("cast") or {}
    lines = script.get("lines") or []
    if not lines:
        raise SystemExit("cast file has no 'lines'")

    by_id = {p["id"]: p for p in data["persons"]}
    ok_ids = {p["id"] for p in approved(data, ratings)}

    def resolve(speaker):
        pid = cast.get(speaker, speaker)
        persona = by_id.get(pid)
        if not persona:
            raise Refused(f"line speaker {speaker!r} -> unknown persona "
                          f"{pid!r}; try: voice.py list --all")
        if pid not in ok_ids and not args.allow_unapproved:
            raise Refused(f"speaker {speaker!r} uses {pid}, which is NOT "
                          f"marked OK; approve it: voice.py ok {pid}")
        return persona

    parts_dir = os.path.splitext(args.output)[0] + ".parts"
    os.makedirs(parts_dir, exist_ok=True)
    dsp = _import_project_dsp(project)
    gap_default = args.gap_ms * (script.get("gap_scale") or 1.0)

    valid = []
    for line in lines:
        text = (line.get("text") or "").strip()
        if text:
            valid.append((line, text))

    manifest, pieces, offset = [], [], 0.0
    for i, (line, text) in enumerate(valid, 1):
        speaker = line.get("speaker") or line.get("who") or "reader"
        persona = resolve(speaker)
        part = os.path.join(parts_dir, f"{i:04d}-{speaker}.mp3")
        render(project, persona, text, part,
               float(line.get("pause_scale", args.pause_scale)),
               args.bitrate, args.no_vocalize, args.length_scale, quiet=True)
        # the mixed piece is trimmed/faded, so its true length is measured
        # on the same samples build_track() will use
        audio = dsp.fade_edges(dsp.trim_silence(dsp.decode_to_float(part)))
        secs = len(audio) / float(dsp.SR)
        gap = 0.0 if i == len(valid) else float(line.get("gap_ms", gap_default))
        manifest.append({
            "index": i, "speaker": speaker, "persona": persona["id"],
            "text": text, "part": part,
            "raw_seconds": duration(part), "seconds": round(secs, 3),
            "start": round(offset, 3), "end": round(offset + secs, 3),
        })
        offset += secs + gap / 1000.0
        print(f"[cast] {i:03d} {speaker:<10} {persona['id']:<18} "
              f"{secs:6.2f}s  {text[:44]}", file=sys.stderr)
        pieces.append((audio, gap))

    track = dsp.build_track(pieces)
    wav = os.path.join(parts_dir, "_mix.wav")
    dsp.write_wav(wav, track)
    dsp.encode_mp3(wav, args.output, args.bitrate)
    total = duration(args.output)
    mix_seconds = round(len(track) / float(dsp.SR), 3)

    # Offsets are exact on the mixed PCM timeline; an MP3 container reports
    # a few ms more from encoder delay/padding, so both are recorded.
    man_path = os.path.splitext(args.output)[0] + ".timing.json"
    with open(man_path, "w", encoding="utf-8") as f:
        json.dump({"output": args.output, "mix_seconds": mix_seconds,
                   "container_seconds": total, "lines": manifest}, f,
                  ensure_ascii=False, indent=2)
    print(f"[cast] {len(manifest)} line(s) -> {args.output} ({total}s), "
          f"parts in {parts_dir}, timing {man_path}")
    return 0


def cmd_ok(args, project, data, ratings):
    by_id = {p["id"]: p for p in data["persons"]}
    persona = by_id.get(args.id)
    if not persona:
        raise Refused(f"unknown persona {args.id!r}; try: voice.py list --all")
    rel = persona["sample"]
    if not sample_ok(os.path.join(project, rel)):
        raise Refused(f"cannot rate {rel}: sample missing or unplayable "
                      "(render it with make_samples.py first)")

    os.makedirs(os.path.join(project, "data"), mode=0o700, exist_ok=True)
    lock_path = os.path.join(project, LOCK)
    try:
        lock = open(lock_path, "a")
    except PermissionError:
        raise SystemExit(
            f"cannot write {lock_path}: this project is read-only.\n"
            "Copy it somewhere writable and pass --project, or set "
            "AR_VOICE_PROJECT (e.g. cp -r "
            f"{project} ~/sound && voice.py --project ~/sound ok {args.id}).")
    with lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        try:
            current = load_ratings(project)
            if args.off:
                current.pop(rel, None)
                stamp = None
            else:
                stamp = _dt.datetime.now(_dt.timezone.utc).strftime(
                    "%Y-%m-%dT%H:%M:%SZ")
                current[rel] = {"ok": True, "at": stamp}
            target = os.path.join(project, RATINGS)
            tmp = target + f".{os.getpid()}.tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                # insertion order, 4-space indent: byte-compatible with the
                # PHP writer in index.php, so the web UI and this CLI can
                # share data/ratings.json without churn
                json.dump(current, f, ensure_ascii=False, indent=4)
                f.write("\n")
            os.replace(tmp, target)
        finally:
            fcntl.flock(lock, fcntl.LOCK_UN)

    print(f"[voice] {persona['id']} ({rel}) -> "
          f"{'UNMARKED' if args.off else 'OK ' + str(stamp)}")
    return 0


def cmd_roster(args, project, data, ratings):
    """The CURRENT approved set, ready to paste into documentation."""
    people = approved(data, ratings)
    people.sort(key=lambda p: (p["engine"], p["preset"], p["id"]))
    recs = {p["id"]: ratings[p["sample"]] for p in people}

    if args.json:
        print(json.dumps([dict(p, approved_at=recs[p["id"]].get("at"))
                          for p in people], ensure_ascii=False, indent=2))
        return 0

    if args.markdown:
        print("| persona | engine | voice | preset | approved |")
        print("|---|---|---|---|---|")
        for p in people:
            voice = p.get("voice_id") or p["engine"]
            kind = " (synthetic)" if p.get("synthetic") else ""
            print(f"| `{p['id']}` | {p['engine']} | {voice}{kind} "
                  f"| {p['preset']} | {recs[p['id']].get('at', '')[:10]} |")
        print(f"\n<!-- {len(people)} approved personas, "
              f"generated from data/ratings.json -->")
        return 0

    for p in people:
        print(f"  {p['id']:<18} {p['engine']:<5} {p['preset']:<12} "
              f"{p.get('voice_id') or '-':<24} {recs[p['id']].get('at', '')}  "
              f"{p['display_name']}")
    print(f"\n{len(people)} approved persona(s)")
    return 0


def cmd_verify(args, project, data, ratings):
    people = approved(data, ratings)
    if not people:
        print("[voice] nothing approved yet")
        return 0
    bad = 0
    for p in people:
        path = os.path.join(project, p["sample"])
        good = sample_ok(path)
        bad += 0 if good else 1
        print(f"  {'ok ' if good else 'BAD'} {p['id']:<18} "
              f"{p['sample']:<42} {duration(path) if good else 0:.2f}s")
    print(f"\n{len(people) - bad}/{len(people)} approved samples playable")
    return 0 if bad == 0 else 1


# -------------------------------------------------------------------- main ---
def main(argv=None):
    ap = argparse.ArgumentParser(
        prog="voice.py",
        description="Arabic TTS with ONLY the personas marked OK in this "
                    "project (data/ratings.json), reproduced exactly as "
                    "auditioned via say_ar_v2.py.")
    ap.add_argument("--project", default=None,
                    help="sound project root (default: search upward from cwd,"
                         " then $AR_VOICE_PROJECT, then the project bundled"
                         " with this skill)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    ls = sub.add_parser("list", help="approved personas (or --all)")
    ls.add_argument("--all", action="store_true", help="whole catalogue")
    ls.add_argument("--engine", choices=["edge", "gtts", "piper"])
    ls.add_argument("--accent")
    ls.add_argument("--gender")
    ls.add_argument("--json", action="store_true")

    pe = sub.add_parser("persona", help="one persona record + reproduce CLI")
    pe.add_argument("id")
    pe.add_argument("--json", action="store_true")

    sa = sub.add_parser("say", help="text -> MP3 with an approved persona")
    src = sa.add_mutually_exclusive_group(required=False)
    src.add_argument("-t", "--text")
    src.add_argument("-i", "--input")
    sa.add_argument("-o", "--output", required=True)
    sa.add_argument("--person", help="exact persona id (e.g. edge-tn-man)")
    sa.add_argument("--accent", help="pick the approved voice of this accent")
    sa.add_argument("--gender", help="preset: man|woman|girl|boy|child|...")
    sa.add_argument("--engine", choices=["edge", "gtts", "piper"])
    sa.add_argument("--pause-scale", type=float, default=1.0)
    sa.add_argument("--bitrate", default="64k")
    sa.add_argument("--length-scale", type=float, default=None,
                    help="piper only: >1 slower, <1 faster")
    sa.add_argument("--no-vocalize", action="store_true",
                    help="do not auto-diacritize raw text with mishkal")
    sa.add_argument("--save-text", default=None)
    sa.add_argument("--allow-unapproved", action="store_true",
                    help="escape hatch: use a persona that is NOT marked OK")
    sa.add_argument("--json", action="store_true")

    ca = sub.add_parser("cast", help="multi-speaker script -> MP3 + manifest")
    ca.add_argument("-i", "--input", required=True, help="cast JSON")
    ca.add_argument("-o", "--output", required=True)
    ca.add_argument("--gap-ms", type=float, default=450)
    ca.add_argument("--pause-scale", type=float, default=1.0)
    ca.add_argument("--bitrate", default="64k")
    ca.add_argument("--length-scale", type=float, default=None)
    ca.add_argument("--no-vocalize", action="store_true")
    ca.add_argument("--allow-unapproved", action="store_true")

    okp = sub.add_parser("ok", help="mark / unmark a persona OK")
    okp.add_argument("id")
    okp.add_argument("--off", action="store_true")

    ro = sub.add_parser("roster",
                        help="CURRENT approved set as text / --markdown / --json")
    ro.add_argument("--markdown", action="store_true",
                    help="markdown table ready to paste into docs")
    ro.add_argument("--json", action="store_true")

    sub.add_parser("verify", help="check approved samples are playable")

    args = ap.parse_args(argv)
    project = find_project(args.project)
    data = load_voices(project)
    ratings = load_ratings(project)

    handlers = {"list": cmd_list, "persona": cmd_persona, "say": cmd_say,
                "cast": cmd_cast, "ok": cmd_ok, "verify": cmd_verify,
                "roster": cmd_roster}
    try:
        return handlers[args.cmd](args, project, data, ratings)
    except Refused as e:
        sys.stderr.write(str(e.message) + "\n")
        return e.code


if __name__ == "__main__":
    sys.exit(main())
