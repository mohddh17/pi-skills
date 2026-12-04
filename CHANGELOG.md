# Changelog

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
