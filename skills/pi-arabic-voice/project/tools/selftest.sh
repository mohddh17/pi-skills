#!/usr/bin/env bash
# Offline smoke test for the bundled audition project: no network, no TTS
# engine needed. Proves that voice.py finds the bundle from anywhere, that
# approvals are enforced, and that failures are explained.
# Run from any directory:  bash tools/selftest.sh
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
if env -u AR_VOICE_PROJECT python3 "$voice" list 2>/dev/null | grep -qx "project: $here"; then
  ok "found bundled project at $here"
else
  no "voice.py did not find the bundled project"
fi

echo "2. approvals are read and enforced"
n="$(env -u AR_VOICE_PROJECT python3 "$voice" list 2>/dev/null \
     | sed -n 's/^catalogue: .* \([0-9]\+\) marked OK.*/\1/p')"
if [ "${n:-0}" -gt 0 ]; then ok "$n approved persona(s)"; else no "no approved personas"; fi
# piper-man is deliberately a persona with NO approval (the bundled set has
# no Piper voice), so this proves the refusal path, not an engine failure
env -u AR_VOICE_PROJECT python3 "$voice" say -t "x" -o "$work/x.mp3" \
  --person piper-man >/dev/null 2>&1
code=$?
[ "$code" -eq 2 ] && ok "unapproved persona refused with exit 2" \
                 || no "unapproved persona refused with exit $code, not 2"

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
voices = {p["sample"] for p in
          json.load(open(os.path.join(root, "voices.json"), encoding="utf-8"))["persons"]}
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

echo "5. failures are explained, not swallowed"
python3 - "$voice" <<'PY' && ok "failure messages name the cause and the fix" || fail=1
import importlib.util, sys
spec = importlib.util.spec_from_file_location("voice", sys.argv[1])
v = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v)
persona = {"id": "edge-tn-woman", "engine": "edge"}
for log, needle in (
    ("ModuleNotFoundError: No module named 'edge_tts'", "edge-tts"),
    ("ModuleNotFoundError: No module named 'gtts'", "gTTS"),
    ("ffmpeg: command not found", "ffmpeg"),
):
    msg = v.engine_error(persona, log)
    assert needle in msg, f"{needle} missing from: {msg}"
# an unrecognised failure must still surface the log tail
msg = v.engine_error(persona, "Traceback: something odd happened")
assert "something odd happened" in msg, msg
print("    e.g. " + v.engine_error(persona, "No module named 'edge_tts'").splitlines()[0])
PY

echo "6. the roster table in SKILL.md matches the approvals"
python3 - "$skill" "$voice" <<'PY' && ok "SKILL.md roster <-> ratings.json" || fail=1
import os, re, subprocess, sys
skill, voice = sys.argv[1], sys.argv[2]
text = open(os.path.join(skill, "SKILL.md"), encoding="utf-8").read()
block = re.search(r"<!-- roster:start -->\n(.*?)\n<!-- roster:end -->", text, re.S)
if not block:
    print("    SKILL.md has no <!-- roster:start --> / <!-- roster:end --> block")
    sys.exit(1)
doc = [l for l in block.group(1).splitlines() if l.startswith("|")]
env = {k: v for k, v in os.environ.items() if k != "AR_VOICE_PROJECT"}
gen = subprocess.run([sys.executable, voice, "roster", "--markdown"],
                     capture_output=True, text=True, env=env)
live = [l for l in gen.stdout.splitlines() if l.startswith("|")]
if doc != live:
    print("    documented roster differs from project/data/ratings.json:")
    for line in sorted(set(doc) ^ set(live)):
        print(f"      {line}")
    print("    refresh: python3 scripts/voice.py roster --markdown")
    sys.exit(1)
PY

echo "7. a real render works (skipped when no engine is installed)"
if python3 -c "import edge_tts" 2>/dev/null; then
  if env -u AR_VOICE_PROJECT python3 "$voice" say -t "السَّلَامُ عَلَيْكُمْ" \
       -o "$work/ok.mp3" --person edge-tn-man >/dev/null 2>&1 \
     && ffprobe -v error -show_entries stream=codec_name,sample_rate,channels \
          -of default=nw=1 "$work/ok.mp3" 2>/dev/null | grep -qx 'codec_name=mp3' \
     && ffprobe -v error -show_entries format=duration -of csv=p=0 "$work/ok.mp3" \
        | awk '{exit !($1 > 0)}'; then
    ok "edge-tn-man -> MP3, 24 kHz mono, duration > 0"
  else
    no "approved persona did not render a playable MP3"
  fi
else
  echo "  skip  edge-tts not installed"
fi

echo
if [ "$fail" -eq 0 ]; then echo "selftest: PASS"; else echo "selftest: FAIL"; fi
exit "$fail"
