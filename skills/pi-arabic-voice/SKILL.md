---
name: pi-arabic-voice
description: Generates Arabic speech (MP3) using ONLY the voices the user has already listened to and marked OK in their local sound project. This is the single door for Arabic TTS — narration, scene dialogue, audiobook lines, character voices, "say this in Arabic" — because it refuses every persona that is not approved in data/ratings.json and reproduces approved ones with exactly the auditioned engine/accent/gender settings via say_ar_v2.py. Use whenever Arabic audio must be produced, a voice chosen by accent/gender, a multi-speaker script voiced, or the user asks which Arabic voices are approved / wants to approve or reject one.
---

# Arabic voice generation — approved sounds only

Arabic TTS is easy to run and hard to trust: dozens of voices, most of them
wrong for a given character, and no way to remember which ones were already
judged good. This skill makes a local **audition project** the source of
truth: every candidate voice was rendered from one identical sentence,
listened to, and marked OK or not. Only the marked ones may speak.

```
voices.json           personas: engine, voice_id, accent, preset, rate, pitch, sample
sample → audition     samples/personas/<persona>.mp3  (+ optional web UI)
verdict               data/ratings.json  { "<sample path>": {"ok": true, "at": "…"} }
generation            scripts/voice.py  ──►  say_ar_v2.py  ──►  MP3
```

## The one door (non-negotiable)

1. **Every Arabic audio file you create goes through the bundled
   `scripts/voice.py`** (relative to this skill directory; `python3
   scripts/voice.py …` if it is not on `$PATH`).
2. **Only personas with `"ok": true` in `data/ratings.json` may speak.** The
   script enforces this and exits **2** otherwise. Do not work around a
   refusal by calling `gtts`, `edge-tts`, `piper`, `pyttsx3`, `espeak-ng`,
   `say_ar_v2.py` or `make_samples.py` yourself — the correct response to a
   refusal is to report which voices *are* approved and let the user choose.
3. `--allow-unapproved` exists only for an explicit, in-conversation user
   instruction ("use edge-sy-man even though it is not approved"). Never
   use it on your own initiative, never to "make it work".
4. Do not edit `data/ratings.json` by hand and do not delete or overwrite
   `samples/personas/*.mp3`: a persona is approved because its *sample*
   sounded right. Use `voice.py ok ID [--off]`, which writes the same
   locked, PHP-compatible JSON the optional web UI writes.
5. No persona means no audio. Never substitute a different voice, language
   or engine silently; say what is missing.

## The project `voice.py` reads

Any directory containing all three of these works:

```text
<project>/
├── voices.json                 # {"persons": [ {id, engine, voice_id, accent, preset,
│                               #   rate, pitch, sample, native, synthetic, …}, … ]}
├── say_ar_v2.py                # the synthesis + trim/fade/pause/encode pipeline
├── data/ratings.json           # {"samples/personas/<id>.mp3": {"ok": true, "at": …}}
└── samples/personas/<id>.mp3   # the audition every verdict refers to
```

**This skill ships one**, so a fresh machine needs no setup at all:

```text
skills/pi-arabic-voice/project/      # ← bundled, self-contained
├── voices.json                      # 162 personas (144 Edge, 9 gTTS, 9 Piper)
├── say_ar_v2.py                     # synthesis pipeline
├── data/ratings.json                # the author's verdicts: 10 marked OK
├── samples/personas/*.mp3           # exactly those 10 audition MP3s, verbatim
├── index.html / index.js / index.css / index.php   # audition + OK web UI
├── make_samples.py                  # renders samples for every persona
└── tools/
    ├── build_project.py             # rebuild this bundle from a full checkout
    └── selftest.sh                  # offline check: detection + approvals
```

`bash project/tools/selftest.sh` proves, with no network and no TTS engine,
that `voice.py` finds the project from any directory, that approvals are
enforced, and that every approved sample is bundled and playable. Run it
first when audio refuses to come out on a new machine.

The bundled ratings are the author's own listening verdicts, copied together
with the exact sample bytes they refer to — that is what makes them
reproducible on any machine. They are a starting roster, not a rule: run
`voice.py ok ID [--off]` (or the web UI) to make this machine's verdicts your
own.

Detection order:

1. `--project /path/to/sound` (global option, before the subcommand),
2. walk up from the current directory until the three files are found,
3. `$AR_VOICE_PROJECT`,
4. **the project bundled with this skill** (`<skill>/project`),
5. `~/aiphpappa/sound` (the author's checkout, if it happens to exist).

So `voice.py say …` works from any directory on a fresh install; nothing has
to be cloned, and no environment variable is required. The bundled project is
read-only in practice (it lives inside the installed package): if
`voice.py ok …` reports a read-only project, copy it out first
(`cp -r <skill>/project ~/sound`, then `--project ~/sound` or
`$AR_VOICE_PROJECT=~/sound`) and record verdicts there. Read-only auditioning
needs only `voices.json`; generation needs `say_ar_v2.py`, `numpy`, `ffmpeg`,
and the engine (`edge-tts`, `gtts`, or `piper-tts`) for the approved persona
being used. `mishkal` is optional (it auto-diacritises raw text); without it
raw text is spoken as written.

## Workflow

### 1. See what is allowed

```bash
voice.py list                     # approved voices only
voice.py roster                   # the same set, with approval timestamps
voice.py roster --markdown        # the table below, regenerated from ratings
voice.py list --accent tn         # approved voices for one accent
voice.py list --all --engine gtts # whole catalogue, for auditing
voice.py persona edge-tn-woman    # record + exact reproducing CLI
voice.py verify                   # approved samples still decode
voice.py list --json              # machine-readable
```

**Current approved roster — 10 voices** (listening session of 2026-12-03).
Only these samples exist in `project/samples/personas/`:

<!-- roster:start -->
| persona | engine | voice | preset | approved |
|---|---|---|---|---|
| `edge-bh-man` | edge | ar-BH-AliNeural | man | 2026-12-03 |
| `edge-tn-man` | edge | ar-TN-HediNeural | man | 2026-12-03 |
| `edge-tn-woman` | edge | ar-TN-ReemNeural | woman | 2026-12-03 |
| `gtts-boy` | gtts | ar (synthetic) | boy | 2026-12-03 |
| `gtts-child` | gtts | ar (synthetic) | child | 2026-12-03 |
| `gtts-child-boy` | gtts | ar (synthetic) | child-boy | 2026-12-03 |
| `gtts-child-girl` | gtts | ar (synthetic) | child-girl | 2026-12-03 |
| `gtts-elder-man` | gtts | ar (synthetic) | elder-man | 2026-12-03 |
| `gtts-elder-woman` | gtts | ar (synthetic) | elder-woman | 2026-12-03 |
| `gtts-woman` | gtts | ar | woman | 2026-12-03 |
<!-- roster:end -->

Regenerate that block after any verdict change (`voice.py ok ID [--off]`) with
`voice.py roster --markdown`; `project/tools/selftest.sh` fails when it and
`project/data/ratings.json` disagree. Use the roster, never memory of it.

What this roster means in practice:

* **Adult narrator, male:** `edge-tn-man` (Hedi) or `edge-bh-man` (Ali) —
  native neural voices, the best quality in the set.
* **Adult narrator, female:** `edge-tn-woman` (Reem), or `gtts-woman`
  (Google's single voice, native on gTTS but weaker prosody).
* **Children:** `gtts-child`, `gtts-child-girl`, `gtts-child-boy` — the only
  approved child voices, and all three are **synthetic** pitch/formant
  shifts of the Google voice. No Arabic catalogue ships a real child voice;
  say so rather than implying a child recorded it.
* **Elders:** `gtts-elder-man` / `gtts-elder-woman` — synthetic, slower.
* **Accents:** Tunisian (`tn`) and Bahraini (`bh`) only. A request for
  Egyptian, Syrian, Saudi, … is refused with this list — do not approximate
  it with a different accent.
* **Offline:** nothing. Piper (`ar_JO-kareem`) is not approved, and Edge +
  gTTS need the network, so with no connection there is no approved voice.
  Report that; never fall back to an unapproved engine.

### 2. Generate

```bash
# exact approved persona
voice.py say -t "السَّلَامُ عَلَيْكُمْ وَرَحْمَةُ اللهِ" -o hello.mp3 --person edge-tn-man

# let the skill pick the approved match (refuses if that accent/gender is not approved)
voice.py say -i story.txt -o story.mp3 --accent tn --gender woman
voice.py say --stdin -o line.mp3 --accent bh --gender man < line.txt

# machine-readable result (persona, bytes, seconds), useful in pipelines
voice.py say -t "…" -o out.mp3 --person gtts-woman --json
```

Rules that matter:

* Pass **pre-diacritized** Arabic when you have it (`say_ar_v2.py` keeps
  already-vocalised text byte-for-byte). Raw text is auto-vocalised with
  mishkal; add `--no-vocalize` to forbid that, `--save-text out.txt` to
  record exactly what was spoken.
* `--pause-scale 0.8` tightens inserted pauses, `1.2` calms them.
  `--bitrate` (default `64k`) and `--length-scale` (Piper only) pass through.
* The auto-picked persona is printed on stderr; keep that line in your
  report so the user can trace which approved voice was used.

### 3. Multi-speaker scene / story

`cast` renders each line with its own approved persona, keeps the parts,
joins them with the project's own trim/fade/pause DSP, and writes a timing
manifest you can align images or lip-sync to.

```bash
voice.py cast -i cast.json -o scene.mp3
```

`cast.json` (see `references/cast-example.json`):

```json
{
  "cast": { "reader": "edge-tn-woman", "laith": "edge-tn-man", "child": "gtts-child" },
  "gap_ms": 450,
  "lines": [
    {"speaker": "reader", "text": "فِي قَدِيمِ الزَّمَانِ…"},
    {"speaker": "laith",  "text": "أَنَا لَنْ أَبِيعَ أَرْضِي…", "gap_ms": 800},
    {"speaker": "reader", "text": "فَعَلِمَ النَّاسُ…", "pause_scale": 0.9}
  ]
}
```

* `speaker` is a key of `cast`, or a persona id used directly.
* Per line: `gap_ms` (silence after it, last line has none) and
  `pause_scale`.
* Outputs: `scene.mp3`, `scene.parts/0001-reader.mp3 …` (+ `_mix.wav`), and
  `scene.timing.json` with `start`/`end`/`seconds` per line.
* `mix_seconds` is the exact PCM timeline; `container_seconds` is a few ms
  longer (MP3 encoder delay/padding). Use `mix_seconds` for video sync.
* Every speaker is checked against the approvals before the first render.

### 4. Approve or reject (after listening)

The bundled project already carries the 10 approvals above so the skill
works out of the box; add or remove verdicts for this machine with the same
commands, then regenerate the roster block.

```bash
voice.py ok edge-tn-man             # mark OK  → usable from now on
voice.py ok gtts-child --off        # unmark (it stops being usable)
voice.py roster --markdown          # refresh the table in this file
voice.py verify                     # confirm approved samples are intact
```

Audition first, then approve — never the reverse. If the project ships the
optional web table:

```bash
cd <project> && php -S 127.0.0.1:8000   # then open http://127.0.0.1:8000/index.html
# or: python3 -m http.server 8000       (read-only list; marking needs index.php)
```

`make_samples.py` *creates candidates*; a fresh sample stays unusable until
it is marked OK and the user has actually heard it.

## Choosing among approved voices

* Pick by **accent then gender**: `--accent tn --gender man`; if refused,
  the error lists every approved voice — relay that, don't guess.
* Prefer `native: true` personas for adult male/female roles; the
  `gtts-*` synthetic presets are pitch-shifted and sound processed.
* One narrator for a story: same persona for every `reader` line. Different
  characters: different personas, and keep the mapping in the cast file so
  the scene can be re-rendered identically.
* Keep one persona per role across a whole deliverable; re-picking per line
  makes the same character change voice.

## Failure handling

| symptom | meaning | action |
|---|---|---|
| exit 2 "is NOT marked OK" | persona not approved | report it; offer `voice.py list`; only then `voice.py ok ID` if the user asked |
| exit 2 "no APPROVED voice matches …" | that accent/gender has no approval | use a listed approved accent, or ask the user to audition + approve one |
| exit 2 "unknown persona" | typo / id not in `voices.json` | `voice.py list --all` |
| "cannot find the sound project" | the bundle is missing/corrupt and no local project was given | reinstall the skill (the `project/` directory must be present), or use `--project` / `$AR_VOICE_PROJECT` |
| "engine not installed: … needs 'edge-tts'" | that engine is not installed | `python3 -m pip install edge-tts` (or `gTTS`); the approved roster has Edge and gTTS voices, so pick a persona whose engine you have — `voice.py list` shows the engine column |
| "ffmpeg is required … but is not on PATH" | no ffmpeg | `apt install ffmpeg` / `brew install ffmpeg` |
| "synthesis failed" | network (Edge/gTTS) or model error | retry once; if it persists report it — do **not** switch to an unapproved engine to "get audio" |
| exit 1 from `verify` | approved sample missing/corrupt | tell the user; re-render with `make_samples.py` then re-audition |

## Checklist before delivering audio

- [ ] The voice(s) came from `voice.py list` (approved), and the `--person`
      ids are recorded in your reply or in the cast file.
- [ ] The project used is printed by `list`/`say`; on a fresh install that is
      the bundled `project/`, which needs no setup.
- [ ] Text is the intended Arabic, diacritized if it was written that way.
- [ ] `ffprobe` duration > 0 and the file is an MP3 at 24 kHz mono.
- [ ] For multi-line work, `*.timing.json` exists and its `mix_seconds`
      matches the sum of lines plus gaps.
- [ ] No audio was produced by any path other than `scripts/voice.py`.
