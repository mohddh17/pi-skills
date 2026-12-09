# Changelog

## v1.4.1 — 2026-12-09

- **`pi-arabic-voice` now works on a fresh machine.** It was unusable anywhere
  but the author's checkout: it only looked for `~/aiphpappa/sound`, so on any
  other computer it failed with "cannot find the sound project" and produced no
  audio. The skill now ships a self-contained audition project in
  `skills/pi-arabic-voice/project/` — `voices.json` (162 personas),
  `say_ar_v2.py`, `data/ratings.json` (19 approved), the 19 exact audition
  MP3s those verdicts refer to, the audition web UI and `make_samples.py`.
- `scripts/voice.py` detection order is now `--project` → cwd upward →
  `$AR_VOICE_PROJECT` → **the bundled project** → `~/aiphpappa/sound`, so
  `voice.py say …` works from any directory with no environment variable.
- `project/say_ar_v2.py`: `mishkal` is optional; without it raw text is spoken
  as written instead of raising `ModuleNotFoundError`.
- `project/index.php` lists `samples/personas/*.mp3` (the only samples the
  bundle ships) so the web UI can approve/reject them; `index.js`/`index.html`
  label the blocks and explain that OK means approved for the skill.
- New `project/tools/build_project.py` rebuilds the bundle from a full
  checkout (`--from ~/aiphpappa/sound`), copying approved samples byte-for-byte.
- `scripts/validate-skills.mjs` now fails CI when a bundled `project/` is
  incomplete or approves a sample it does not ship.

## v1.4.0 — 2026-12-04

- Added `skills/pi-arabic-voice/` — Arabic speech generated **only** from voice
  personas marked OK in a local audition project (`data/ratings.json`):
  `list` / `persona` / `say` / `cast` / `ok` / `verify` in one script that
  reproduces each approved persona with its exact auditioned engine, accent,
  preset, rate and pitch, and exits 2 for anything unapproved.

## v1.3.0 — 2026-12-02

- Added `skills/arabic-story-to-scenario/`.
- Removed `skills/story-to-scenario/`.

## v1.1.0 — 2026-11-30

- `skills/story-to-scenario/` — story → animation scenario package: format reference, example, and a scenario checker script.
- README now lists the included skills.

## v1.0.0 — 2026-11-16

- Package scaffold: `package.json` with `pi.skills = ["./skills"]`, `pi-package` keyword.
- `skills/chunked-writes/SKILL.md` — write large files in verified chunks.
- `scripts/validate-skills.mjs` — name/description rules, duplicates, missing bundled files.
- `scripts/publish.sh` — create repo via GitHub API or `gh`, push main + tags.
- GitHub Actions workflow validating every push and PR.
