# Changelog

## v1.6.0 — 2026-02-14

- **`arabic-story-to-scenario` now guarantees total coverage.** The skill previously
  said "keep the story faithful" and left omission to judgement; in practice that let a
  scenario read well while quietly dropping a motive, a second character, a number or
  the ending. Omission is now a mechanical, checkable defect:
  - new core rule 6 (total coverage) — every event, line, name, number, colour, object,
    place, time marker, cause, consequence and the ending must land in the output, in the
    original order; length is explicitly not a constraint (12 scenes / 60 lines is fine);
  - new `references/coverage_protocol.md` — beat taxonomy (actor, action, speech, motive,
    prop, number, colour, place, time, cause, consequence, promise/threat, meaningful
    repetition, ending), merge rules, beat→scene mapping (`B7 → scene3, narration 2`),
    the audit procedure and the anti-patterns ("tried three times" → "tried", summarizing
    a character's speech, dropping a one-off character);
  - the workflow grew from 7 to 10 steps with two mandatory gates: beat extraction before
    any JSON, and a coverage audit after it (an orphan beat is a defect to fix, never a
    beat to delete);
  - self-check split into **Structure** and **Coverage** lists, plus a listener test:
    title + narrations + moral alone must let someone retell the whole story;
  - new `scripts/check_coverage.py` — read-only, never edits text: folds Arabic
    orthography (tashkeel, alef/ya/ta-marbuta, prefix/suffix variants), drops function
    words, and flags every story sentence with no lexical trace in the scenario.
    Options `--min`, `--all`, `--beats beats.txt`; exit 1 on any gap;
  - `references/schema_and_example.md` gained the beat-list/mapping example (B1…B9).
- README entry for the skill rewritten to describe the coverage guarantee and the two
  bundled checkers.

## v1.5.0 — 2025-12-11

- **New skill: `web-app`.** Build and structure web applications in any
  backend language (PHP, Python, Node.js, Ruby, Go, Java, C#, Perl, Tcl,
  Lua/OpenResty) with a fixed contract:
  - one directory per page — `index.*` in the project root, every other page
    in its own root-level directory holding `<page>.html`, `<page>.css`,
    `<page>.js` and `<page>.<server-ext>` (no shared `pages/` wrapper);
  - zero language mixing — no inline `<style>`, `style=""`, `<script>`, `on*`
    attributes or template tags in `.html`, and no HTML/CSS/JS strings emitted
    by server handlers;
  - classic ES5 JavaScript only (`var`, `function`, string `+`,
    `XMLHttpRequest`), every function bound to a DOM event;
  - POST-only requests with an `action` field, form-encoded bodies, and
    `switch`/`if-else` routing to plain procedural handler functions returning
    JSON — no classes, type hints, frameworks, ORMs or JSON bodies.
  Includes the directory-layout rule, a six-step workflow, per-language
  handler skeletons (PHP, Python, Node.js, Lua/OpenResty) and gotchas for
  relative paths, thin runtime entries and porting between backends.
- README lists the new skill and its layout entry.

## v1.4.2 — 2026-12-09

- **The bundled project now ships the current verdicts only.** Nine personas
  had been un-approved since the v1.4.1 snapshot (`edge-eg-man`,
  `edge-iq-man`, `edge-om-man`, `edge-om-woman`, `edge-sy-man`,
  `edge-sy-woman`, `edge-ye-man`, `gtts-man`, `gtts-girl`) while their MP3s
  were still bundled; `project/data/ratings.json` and
  `project/samples/personas/` are now rebuilt from the live project and
  contain exactly the same 10 approved personas, byte-for-byte.
- `project/tools/build_project.py` prunes samples that are no longer
  approved (so a rebuild can never leave a stale verdict or orphan MP3), and
  treats the audition UI as skill-owned: `index.*` is no longer reverted to a
  full checkout's older page unless `--refresh-ui` is passed.
- New `voice.py roster [--markdown|--json]`: the CURRENT approved set with
  approval timestamps, ready to paste into documentation.
- `SKILL.md` documents the 10 approved personas inside
  `<!-- roster:start -->` / `<!-- roster:end -->` markers, explains what that
  roster can and cannot do (no offline voice; the child/elder voices are
  synthetic gTTS presets; only Tunisian and Bahraini accents), and every
  example uses an approved persona. `selftest.sh` now fails when the block
  and `project/data/ratings.json` disagree.
- `references/cast-example.json` and `selftest.sh` use approved personas
  only (`edge-tn-woman`, `edge-tn-man`, `edge-bh-man`, `gtts-child`, …).
- `package-lock.json` version now tracks `package.json`.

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
