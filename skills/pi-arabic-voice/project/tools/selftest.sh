#!/usr/bin/env bash
# Offline smoke test for the bundled audition project: no network, no TTS
# engine needed. Proves that voice.py finds the bundle from anywhere and that
# approvals are enforced. Run from any directory:  tools/selftest.sh
set -u

here="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"      # project/
skill="$(cd "$here/.." && pwd)"                              # skill dir
voice="$skill/scripts/voice.py"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT

fail=0
ok() { printf '  ok   %s\n' "$*"; }
no() { printf '  FAIL %s\n' "$*"; fail=1; }

echo "1. project detection from an unrelated cwd (no env var, no --project)"
cd "$work" || exit 1
if env -u AR_VOICE_PROJECT python3 "$voice" list 2>/dev/null | grep -q "^project: $here$"; then
  ok "found bundled project at $here"
else
  no "voice.py did not find the bundled project"
fi

echo "2. approvals are read and enforced"
n="$(env -u AR_VOICE_PROJECT python3 "$voice" list 2>/dev/null | sed -n 's/^catalogue: .* \([0-9]\+\) marked OK.*/\1/p')"
if [ "${n:-0}" -gt 0 ]; then ok "$n approved persona(s)"; else no "no approved personas"; fi
env -u AR_VOICE_PROJECT python3 "$voice" say -t "x" -o "$work/x.mp3" --person piper-man >/dev/null 2>&1
[ $? -eq 2 ] && ok "unapproved persona refused with exit 2" \
             || no "unapproved persona was not refused"

echo "3. every approval points at a bundled, playable sample"
if env -u AR_VOICE_PROJECT python3 "$voice" verify >/dev/null 2>&1; then
  ok "all approved samples decode"
else
  no "verify reported a missing/corrupt sample"
fi

echo "4. approvals and samples agree in both directions"
python3 - "$here" <<'PY' && ok "ratings <-> samples consistent" || fail=1
import json, os, sys
root = sys.argv[1]
ratings = json.load(open(os.path.join(root, "data", "ratings.json"), encoding="utf-8"))
voices = {p["sample"] for p in json.load(open(os.path.join(root, "voices.json"), encoding="utf-8"))["persons"]}
bad = []
for rel, rec in ratings.items():
    if rec.get("ok") is not True:
        continue
    if rel not in voices:
        bad.append(f"{rel}: not in voices.json")
    elif not os.path.isfile(os.path.join(root, rel)):
        bad.append(f"{rel}: sample missing")
have = set(os.listdir(os.path.join(root, "samples", "personas")))
unrated = sorted(have - {os.path.basename(r) for r in ratings})
if unrated:
    bad.append("bundled but not in ratings.json: " + ", ".join(unrated))
for b in bad:
    print("    " + b)
sys.exit(1 if bad else 0)
PY

echo
if [ "$fail" -eq 0 ]; then echo "selftest: PASS"; else echo "selftest: FAIL"; fi
exit "$fail"
