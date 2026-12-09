#!/usr/bin/env python3
"""say_ar_v2.py — three better Arabic TTS pipelines (o2 / o3 / o4).

Why the original say_ar.py sounds "cut": gTTS sends every <=100-char
token to Google as a SEPARATE request (its GOOGLE_TTS_MAX_CHARS is 100)
and then the MP3 bytes are glued with `ffmpeg -c copy`.  The tokenizer
splits at Arabic commas, so a long sentence becomes several isolated
utterances: each one gets sentence-final intonation, a ~0.45 s trailing
pause and a hard digital edge at the join.  Result: the voice stops and
restarts between words.

This script offers three independent fixes:

  way=gtts   (o2)  Keep the SAME gTTS voice, but: never split at an
                   arbitrary character count, raise gTTS's self-imposed
                   100-char cap to 198 (the endpoint really accepts 200),
                   merge punctuation units so Google voices whole clauses
                   with their commas in one take, trim each part, insert
                   calibrated pauses, fade the joins, encode ONE MP3.

  way=edge   (o3)  Microsoft Edge neural TTS (edge-tts).  One request
                   per paragraph, no 100-char limit, natural prosody and
                   real comma/question intonation.  Needs internet.

  way=piper  (o4)  Piper neural TTS, fully offline.  One WAV per
                   sentence + calibrated pauses.  No network at all.

Voice selection:
  --gender man|woman|girl|boy|child|child-girl|child-boy
           elder-man|elder-woman
  --accent eg|sa|jo|sy|lb|ae|bh|dz|iq|kw|ly|ma|om|qa|tn|ye
  --voice  <preset or full Edge id>   (e.g. ar-SA-ZariyahNeural)
  --list-voices                       (print the whole catalogue)

  Edge has 32 REAL male/female Arabic voices (16 accents).  gTTS has a
  single voice and Piper a single male one; there, another gender is a
  formant-shifting pitch approximation and the script says so.

Usage:
  python3 say_ar_v2.py -i t1.txt -o o2.mp3 --way gtts
  python3 say_ar_v2.py -i t1.txt -o o3.mp3 --way edge --gender woman
  python3 say_ar_v2.py -i t1.txt -o o4.mp3 --way piper
  python3 say_ar_v2.py -i t1.txt -o man.mp3 --way edge --gender man --accent sa
  python3 say_ar_v2.py --list-voices

Raw (undiacritised) input is vocalised with mishkal first, exactly like
say_ar.py; already vocalised lines are kept byte-for-byte.

Requires: gTTS (way gtts) / edge-tts (way edge) / piper-tts + model
(way piper), numpy, mishkal (only for raw text), system ffmpeg.
"""
import argparse
import os
import re
import subprocess
import sys
import tempfile
import unicodedata
import wave

import numpy as np

SR = 24000                      # master sample rate of every output
TASHKEEL = "\u064b-\u0652\u0670\u0640"
AR_DIACRITICS = re.compile(f"[{TASHKEEL}]")
# pause after a punctuation mark, in milliseconds (before --pause-scale)
PAUSE_MS = {
    "\u060c": 300,   # ، Arabic comma
    "\u061b": 350,   # ؛ Arabic semicolon
    ",": 300, ";": 350, ":": 350,
    ".": 520, "!": 520, "?": 520, "\u061f": 520, "\u2026": 560,
}
STRONG_END = ".!?\u061f\u2026"
DEFAULT_PIPER = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                             "models", "ar_JO-kareem-medium.onnx")
PIPER_BASE = ("https://huggingface.co/rhasspy/piper-voices/resolve/main/"
              "ar/ar_JO/kareem/medium/ar_JO-kareem-medium.onnx")

# --------------------------------------------------------------------------
# voice catalogue
# --------------------------------------------------------------------------
# Arabic Edge neural voices, locale -> (male, female).  These are REAL
# male/female voices, not pitch effects.  Source: edge-tts --list-voices.
EDGE_VOICES = {
    "ae": ("ar-AE-HamdanNeural", "ar-AE-FatimaNeural"),
    "bh": ("ar-BH-AliNeural", "ar-BH-LailaNeural"),
    "dz": ("ar-DZ-IsmaelNeural", "ar-DZ-AminaNeural"),
    "eg": ("ar-EG-ShakirNeural", "ar-EG-SalmaNeural"),
    "iq": ("ar-IQ-BasselNeural", "ar-IQ-RanaNeural"),
    "jo": ("ar-JO-TaimNeural", "ar-JO-SanaNeural"),
    "kw": ("ar-KW-FahedNeural", "ar-KW-NouraNeural"),
    "lb": ("ar-LB-RamiNeural", "ar-LB-LaylaNeural"),
    "ly": ("ar-LY-OmarNeural", "ar-LY-ImanNeural"),
    "ma": ("ar-MA-JamalNeural", "ar-MA-MounaNeural"),
    "om": ("ar-OM-AbdullahNeural", "ar-OM-AyshaNeural"),
    "qa": ("ar-QA-MoazNeural", "ar-QA-AmalNeural"),
    "sa": ("ar-SA-HamedNeural", "ar-SA-ZariyahNeural"),
    "sy": ("ar-SY-LaithNeural", "ar-SY-AmanyNeural"),
    "tn": ("ar-TN-HediNeural", "ar-TN-ReemNeural"),
    "ye": ("ar-YE-SalehNeural", "ar-YE-MaryamNeural"),
}
ACCENT_NAME = {
    "ae": "UAE", "bh": "Bahrain", "dz": "Algeria", "eg": "Egypt",
    "iq": "Iraq", "jo": "Jordan", "kw": "Kuwait", "lb": "Lebanon",
    "ly": "Libya", "ma": "Morocco", "om": "Oman", "qa": "Qatar",
    "sa": "Saudi Arabia", "sy": "Syria", "tn": "Tunisia", "ye": "Yemen",
}
GENDERS = ["man", "woman", "girl", "boy", "child", "child-girl",
           "child-boy", "elder-man", "elder-woman"]
GENDER_SEX = {"man": 0, "woman": 1, "girl": 1, "boy": 0,
              "child": 1, "child-girl": 1, "child-boy": 1,
              "elder-man": 0, "elder-woman": 1}
# extra pitch (Hz) for the age/gender presets on Edge (native prosody)
GENDER_PITCH_HZ = {"man": 0, "woman": 0, "girl": 22, "boy": 28,
                   "child": 0, "child-girl": 0, "child-boy": 0,
                   "elder-man": -12, "elder-woman": -8}
GENDER_RATE = {"man": "-5%", "woman": "-5%", "girl": "-5%", "boy": "-5%",
               "child": "-5%", "child-girl": "-5%", "child-boy": "-5%",
               "elder-man": "-15%", "elder-woman": "-15%"}
# Child voices do not exist in any Arabic catalogue: the child presets
# take a female voice and apply a formant-shifting pitch change, which
# raises BOTH pitch and vocal-tract resonances (that is what makes a
# voice sound young, not pitch alone).
EDGE_SHIFT = {"child": 1.30, "child-girl": 1.34, "child-boy": 1.18}
# gTTS has ONE voice (female-ish); Piper has ONE Arabic voice (male).
# For those engines another gender is approximated with a formant-shifting
# pitch change (rubberband), clearly reported as synthetic.
GENDER_SHIFT = {
    "gtts": {"man": 0.78, "woman": 1.0, "girl": 1.10, "boy": 0.92,
             "child": 1.30, "child-girl": 1.34, "child-boy": 1.18,
             "elder-man": 0.75, "elder-woman": 0.96},
    "piper": {"man": 1.0, "woman": 1.26, "girl": 1.34, "boy": 1.10,
              "child": 1.90, "child-girl": 2.00, "child-boy": 1.70,
              "elder-man": 0.97, "elder-woman": 1.22},
}
ENGINE_NATIVE = {"gtts": "woman", "piper": "man", "edge": None}


# --------------------------------------------------------------------------
# optional vocalisation (same behaviour as say_ar.py)
# --------------------------------------------------------------------------
DENSITY_MIN = 0.15


def tashkeel_density(text):
    h = len(re.findall(r"[\u064b-\u0652]", text))
    letters = len(re.findall(r"[\u0621-\u063a\u0641-\u064a]", text))
    return h / max(letters, 1)


def vocalize_mishkal(text, verbose=True):
    """Vocalise only the raw lines, two mishkal passes (2nd fills gaps).

    mishkal is optional: without it, raw (undiacritised) text is spoken
    as-is instead of failing, so a fresh install still produces audio.
    Pre-diacritised text never needs it and is unaffected.
    """
    try:
        import mishkal.tashkeel as T
    except ImportError:
        if verbose:
            print("[say_ar_v2] mishkal is not installed; speaking raw text "
                  "without auto-vocalisation (pip install mishkal for "
                  "diacritics)", file=sys.stderr)
        return text
    lines = text.split("\n")
    need = [ln for ln in lines
            if ln.strip() and tashkeel_density(ln.strip()) < DENSITY_MIN]
    if not need:
        return text
    if verbose:
        print(f"[say_ar_v2] vocalising {len(need)} raw line(s) with "
              f"mishkal", file=sys.stderr)
    v = T.TashkeelClass()
    out = []
    for ln in lines:
        s = ln.strip()
        if s and tashkeel_density(s) < DENSITY_MIN:
            s = v.tashkeel(v.tashkeel(s))
        out.append(s)
    return "\n".join(out)


# --------------------------------------------------------------------------
# text handling
# --------------------------------------------------------------------------
def normalize_text(raw, keep_tashkeel=True):
    """Clean Arabic text without destroying its prosody hints.

    - NFC, no control/format chars, no tatweel
    - drop invalid sukun (e.g. the one on the alef in ``هُنَاكَْ``):
      sukun is only legal after a consonant, never after a vowel letter
      or another short vowel.  Such marks make TTS engines stutter.
    - normalise spacing around punctuation, keep paragraph breaks
    """
    s = unicodedata.normalize("NFC", raw).replace("\u0640", "")
    # keep \n and \t (category Cc); drop every other control/format char
    s = "".join(ch for ch in s
                if ch in "\n\t"
                or (unicodedata.category(ch)[0] != "C"
                    and ch not in "\u200b\u200e\u200f\u202a-\u202e"))
    # sukun after a short vowel (or on alef/ta-marbuta/alef-maqsura) is
    # invalid -> remove it.  NB: sukun after waw/ya is LEGAL (diphthongs
    # like لَدَيْهَا, زَوْج), so those letters must never be touched.
    s = re.sub(r"([\u064b-\u0650\u0627\u0649\u0629])\u0652", r"\1", s)
    s = re.sub(r"[ \t]+", " ", s)
    s = re.sub(r" *\n *", "\n", s)
    s = re.sub(r"\n{3,}", "\n\n", s)
    # no space before punctuation, exactly one after (unless digit follows)
    s = re.sub(r"\s+([\u060c\u061b:!?\u061f\u2026])", r"\1", s)
    s = re.sub(r"([\u060c\u061b:!?\u061f\u2026])(?=[^\s\d])", r"\1 ", s)
    if not keep_tashkeel:
        s = AR_DIACRITICS.sub("", s)
    s = re.sub(r"([\u060c\u061b])\s*([\u060c\u061b])", r"\2", s)
    return s.strip()


def split_units(text, pause_scale=1.0, weak=True):
    """Split into (text, pause_after_ms, paragraph) units at punctuation.

    weak=True  -> also break at commas (needed by gTTS, 100-char cap)
    weak=False -> break only at sentence ends (edge/piper handle commas)
    A unit always ends on punctuation, never mid-phrase; a paragraph
    break gets its own longer pause.
    """
    marks = PAUSE_MS if weak else {k: v for k, v in PAUSE_MS.items()
                                   if k in STRONG_END}
    units = []          # (text, pause_after_ms, paragraph_index)
    for pi, para in enumerate(text.split("\n\n")):
        para = " ".join(para.split())
        if not para:
            continue
        start = len(units)
        cur = ""
        for ch in para:
            cur += ch
            if ch in marks:
                units.append((cur.strip(), PAUSE_MS[ch] * pause_scale, pi))
                cur = ""
        if cur.strip():
            units.append((cur.strip(), PAUSE_MS["."] * pause_scale, pi))
        if len(units) > start:
            last, _, _ = units[-1]
            units[-1] = (last, 850 * pause_scale, pi)
    return units


def merge_units(units, max_chars=95):
    """Glue adjacent units while the request stays under gTTS's 100-char
    limit.  Google then voices the internal commas itself (natural
    intra-sentence prosody) instead of chopping a new utterance at every
    comma."""
    out = []
    for text, pause, pi in units:
        text = text.strip()
        if not text:
            continue
        if (out and out[-1][2] == pi
                and len(out[-1][0]) + 1 + len(text) <= max_chars):
            prev, _, _ = out[-1]
            out[-1] = (prev + " " + text, pause, pi)
        else:
            out.append((text, pause, pi))
    return out


def _split_point(text, limit):
    """Best place to break a too-long request: before an Arabic
    conjunction, else at the last space. Keeps the break word-aligned."""
    head = text[:limit]
    for conj in (" \u0648\u064e", " \u0641\u064e", " \u062b\u064f\u0645\u0651\u064e",
                 " \u0644\u0650\u0623\u064e\u0646\u0651\u064e",
                 " \u0643\u064e\u0645\u064e\u0627", " \u062d\u064a\u0646"):
        pos = head.rfind(conj)
        if pos >= 40:
            return pos + 1          # keep the conjunction with the next part
    pos = head.rfind(" ")
    return pos if pos >= 40 else limit


def expand_long(units, max_chars=198, break_pause=130):
    """Keep every request within Google's real 200-char limit. Over-long
    clauses break at a conjunction (ours), never at an arbitrary google
    character count; tiny orphan tails are rebalanced."""
    out = []
    for text, pause, pi in units:
        while len(text) > max_chars:
            cut = _split_point(text, max_chars)
            if len(text) - cut < 30:          # avoid a 5-word orphan tail
                cut = _split_point(text, max(40, len(text) // 2))
            out.append((text[:cut].strip(), break_pause, pi))
            text = text[cut:].strip()
        out.append((text, pause, pi))
    return out

# --------------------------------------------------------------------------
# audio helpers
# --------------------------------------------------------------------------
def decode_to_float(path, sr=SR):
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(sr),
         "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()


def trim_silence(x, sr=SR, rel_db=-45.0, pre_ms=25, post_ms=40):
    """Drop digital silence, keep a short natural release so no word is
    clipped at its onset/offset."""
    if x.size == 0:
        return x
    x = x - float(np.mean(x))          # kill DC offset
    peak = float(np.max(np.abs(x)))
    if peak < 1e-6:
        return x[:0]
    idx = np.where(np.abs(x) > peak * 10 ** (rel_db / 20))[0]
    a = max(0, int(idx[0]) - int(sr * pre_ms / 1000))
    b = min(len(x), int(idx[-1]) + int(sr * post_ms / 1000))
    return x[a:b]


def fade_edges(x, sr=SR, ms=8.0):
    """Tiny fade so a trimmed part cannot click at the join."""
    n = min(int(sr * ms / 1000), len(x) // 2)
    if n > 0:
        x[:n] *= np.linspace(0.0, 1.0, n, dtype=np.float32)
        x[-n:] *= np.linspace(1.0, 0.0, n, dtype=np.float32)
    return x


def build_track(pieces, peak_db=-1.0, sr=SR):
    """pieces = [(float_audio, pause_after_ms), ...] -> one float track."""
    if not pieces:
        raise ValueError("nothing to synthesize")
    total = sum(len(p) for p, _ in pieces)
    total += sum(int(sr * ms / 1000) for _, ms in pieces[:-1])
    buf = np.zeros(total, dtype=np.float32)
    pos = 0
    for i, (audio, pause_ms) in enumerate(pieces):
        buf[pos:pos + len(audio)] = audio
        pos += len(audio)
        if i < len(pieces) - 1:
            pos += int(sr * pause_ms / 1000)
    peak = float(np.max(np.abs(buf))) if buf.size else 0.0
    if peak > 1e-9:
        buf *= (10 ** (peak_db / 20) / peak)
    return np.clip(buf, -1.0, 1.0)


def write_wav(path, x, sr=SR):
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


def encode_mp3(wav_path, out_path, bitrate="64k", pitch_shift=1.0):
    """Encode one MP3.  pitch_shift != 1 applies a formant-shifting
    rubberband pitch change (used only to fake another gender on engines
    that have a single voice)."""
    out_path = os.path.abspath(out_path)
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    cmd = ["ffmpeg", "-y", "-v", "error", "-i", wav_path]
    if abs(pitch_shift - 1.0) > 1e-3:
        chain = f"rubberband=pitch={pitch_shift:.4f}:formant=shifted"
        if pitch_shift > 1.05:      # up-shifts lose ~1.5 dB; match levels
            chain += ",volume=1.5dB"
        chain += ",alimiter=limit=0.95:level=0"
        cmd += ["-af", chain]
    cmd += ["-codec:a", "libmp3lame", "-b:a", bitrate,
            "-ar", str(SR), "-ac", "1", out_path]
    subprocess.run(cmd, check=True)
    return out_path


# --------------------------------------------------------------------------
# way 1 — gTTS, punctuation-aware units + DSP stitching
# --------------------------------------------------------------------------
def synth_gtts(text, out, pause_scale=1.0, max_chars=198, bitrate="64k",
               pitch_shift=1.0, verbose=True):
    from gtts import gTTS
    # gTTS ships with a self-imposed 100-char cap; the real endpoint
    # accepts up to 200 chars. Raising it is what removes most joins:
    # Google then voices whole clauses (with their commas) in one take.
    gTTS.GOOGLE_TTS_MAX_CHARS = max_chars
    units = expand_long(merge_units(split_units(text, pause_scale),
                                    max_chars), max_chars)
    if verbose:
        print(f"[gtts] {len(units)} request(s) "
              f"(<= {max_chars} chars, punctuation-aligned)",
              file=sys.stderr)
    tmp = tempfile.mkdtemp(prefix="sayv2_")
    pieces = []
    for i, (unit, pause, _pi) in enumerate(units):
        p = os.path.join(tmp, f"g{i:03d}.mp3")
        gTTS(text=unit, lang="ar", slow=False, tld="com").save(p)
        audio = fade_edges(trim_silence(decode_to_float(p)))
        if verbose:
            print(f"[gtts] {i + 1}/{len(units)} {len(unit):3d}ch "
                  f"{len(audio) / SR:5.2f}s  {unit[:48]!r}", file=sys.stderr)
        pieces.append((audio, pause))
    track = build_track(pieces)
    wav = os.path.join(tmp, "mix.wav")
    write_wav(wav, track)
    return encode_mp3(wav, out, bitrate, pitch_shift)


# --------------------------------------------------------------------------
# way 2 — Edge neural TTS (one request per paragraph)
# --------------------------------------------------------------------------
def synth_edge(text, out, voice="ar-EG-SalmaNeural", rate="-5%",
               pitch="+0Hz", pause_scale=1.0, bitrate="64k",
               pitch_shift=1.0, verbose=True):
    import asyncio
    import edge_tts

    paras = [" ".join(p.split()) for p in text.split("\n\n") if p.strip()]
    if not paras:
        raise ValueError("empty input")

    async def speak(txt, path):
        await edge_tts.Communicate(txt, voice, rate=rate, pitch=pitch).save(path)

    tmp = tempfile.mkdtemp(prefix="sayv2_")
    pieces = []
    for i, para in enumerate(paras):
        p = os.path.join(tmp, f"e{i:03d}.mp3")
        if verbose:
            print(f"[edge] {voice} para {i + 1}/{len(paras)} "
                  f"{len(para)}ch", file=sys.stderr)
        asyncio.run(speak(para, p))
        audio = fade_edges(trim_silence(decode_to_float(p)))
        pieces.append((audio, 700 * pause_scale if i < len(paras) - 1 else 0))
    track = build_track(pieces)
    wav = os.path.join(tmp, "mix.wav")
    write_wav(wav, track)
    return encode_mp3(wav, out, bitrate, pitch_shift)


# --------------------------------------------------------------------------
# way 3 — Piper, offline neural TTS
# --------------------------------------------------------------------------
def ensure_piper_model(path, verbose=True):
    if os.path.exists(path) and os.path.getsize(path) > 1_000_000:
        return path
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    import urllib.request
    for url, dst in ((PIPER_BASE, path), (PIPER_BASE + ".json", path + ".json")):
        if os.path.exists(dst) and os.path.getsize(dst) > 1000:
            continue
        if verbose:
            print(f"[piper] downloading {os.path.basename(dst)} …", file=sys.stderr)
        urllib.request.urlretrieve(url, dst)
    return path


def synth_piper(text, out, model=DEFAULT_PIPER, pause_scale=1.0,
                bitrate="64k", length_scale=1.0, pitch_shift=1.0,
                verbose=True):
    from piper import PiperVoice
    from piper.config import SynthesisConfig

    model = ensure_piper_model(model, verbose)
    if not os.path.exists(model + ".json"):
        raise SystemExit(f"missing config: {model}.json")
    voice = PiperVoice.load(model)
    cfg = SynthesisConfig(length_scale=length_scale, normalize_audio=True)
    if verbose:
        print(f"[piper] model={os.path.basename(model)} "
              f"sr={voice.config.sample_rate}", file=sys.stderr)

    units = split_units(text, pause_scale, weak=False)
    tmp = tempfile.mkdtemp(prefix="sayv2_")
    pieces = []
    for i, (unit, pause, _pi) in enumerate(units):
        parts = []
        for chunk in voice.synthesize(unit, syn_config=cfg):
            parts.append(np.asarray(chunk.audio_float_array, dtype=np.float32))
        if not parts:
            continue
        audio = np.concatenate(parts)
        raw_wav = os.path.join(tmp, f"p{i:03d}.wav")
        write_wav(raw_wav, audio, voice.config.sample_rate)
        # ffmpeg's resampler (not naive linear interpolation) to 24 kHz
        audio = fade_edges(trim_silence(decode_to_float(raw_wav)))
        if verbose:
            print(f"[piper] {i + 1}/{len(units)} {len(unit):3d}ch "
                  f"{len(audio) / SR:5.2f}s", file=sys.stderr)
        pieces.append((audio, pause))
    track = build_track(pieces)
    wav = os.path.join(tmp, "mix.wav")
    write_wav(wav, track)
    return encode_mp3(wav, out, bitrate, pitch_shift)


# --------------------------------------------------------------------------
def _edge_voice_info(voice_id):
    for loc, pair in EDGE_VOICES.items():
        if voice_id == pair[0]:
            return loc, 0
        if voice_id == pair[1]:
            return loc, 1
    return None, None


def print_voices():
    print("Arabic Edge neural voices (--way edge) — real male/female voices\n")
    print(f"  {'--accent':<10} {'locale':<14} {'female (woman/girl)':<26} "
          f"male (man/boy)")
    for loc in sorted(EDGE_VOICES):
        f, m = EDGE_VOICES[loc][1], EDGE_VOICES[loc][0]
        print(f"  {loc:<10} {ACCENT_NAME[loc]:<14} {f:<26} {m}")
    print("\n  Presets (--gender NAME):")
    print("    man          male    +0 Hz      normal pace")
    print("    woman        female  +0 Hz      normal pace (default)")
    print("    girl         female  +22 Hz     younger-sounding (approx.)")
    print("    boy          male    +28 Hz     younger-sounding (approx.)")
    print("    child        female  formant+pitch ×1.30   (synthetic)")
    print("    child-girl   female  formant+pitch ×1.34   (synthetic)")
    print("    child-boy    female  formant+pitch ×1.18   (synthetic)")
    print("    elder-man    male    -12 Hz     -15% slower")
    print("    elder-woman  female  -8 Hz      -15% slower")
    print("\n  No Arabic catalogue has a native child voice: the child presets")
    print("  raise pitch AND formants (formant=shifted), which is what makes a")
    print("  voice sound young; girl/boy are the milder adult approximation.")
    print("\nOther engines")
    print("  --way gtts   ONE voice (female-ish). Other genders = synthetic")
    print("               rubberband pitch/formant shift.")
    print("  --way piper  ONE Arabic voice: ar_JO-kareem (male). Other genders")
    print("               = synthetic pitch/formant shift.")
    print("\nExamples")
    print("  --way edge  --gender man   --accent sa")
    print("  --way edge  --gender girl  --accent jo --rate=-8%")
    print("  --way edge  --voice ar-SY-AmanyNeural")
    print("  --way gtts  --gender man      # synthetic, not a real voice")


def resolve_voice(way, voice, gender, accent, rate, pitch, verbose=True):
    """Return (label, edge_voice_id, rate, pitch, pitch_shift_ratio)."""
    native = ENGINE_NATIVE[way]
    g = gender or native or "woman"

    if voice:
        v = voice.strip()
        if v in GENDERS:
            g = v
        else:
            loc, sex = _edge_voice_info(v)
            if loc is None:
                raise SystemExit(f"unknown voice {v!r} — run --list-voices")
            if way != "edge":
                raise SystemExit(
                    f"{v} is an Edge voice; use --way edge, or --gender "
                    f"for gtts/piper")
            sexname = "male" if sex == 0 else "female"
            return (f"{v} ({ACCENT_NAME[loc]}, {sexname})", v,
                    rate or "-5%", pitch or "+0Hz", 1.0)

    if way == "edge":
        v = EDGE_VOICES[accent][GENDER_SEX[g]]
        p = pitch or f"{GENDER_PITCH_HZ[g]:+d}Hz"
        r = rate or GENDER_RATE[g]
        return (f"{g} / {v} ({ACCENT_NAME[accent]})", v, r, p,
                EDGE_SHIFT.get(g, 1.0))

    shift = GENDER_SHIFT[way].get(g, 1.0)
    if g != native and verbose:
        print(f"[{way}] warning: {way} has a single native Arabic voice; "
              f"'{g}' is a synthetic pitch/formant approximation "
              f"(×{shift:.2f}). Use --way edge for real male/female voices.",
              file=sys.stderr)
    return (f"{g} ({way} voice, pitch ×{shift:.2f})", None,
            rate, pitch, shift)


def main(argv=None):
    ap = argparse.ArgumentParser(
        prog="say_ar_v2",
        description="Better Arabic TTS: gtts | edge | piper, with "
                    "male/female/age presets.")
    src = ap.add_mutually_exclusive_group(required=False)
    src.add_argument("-i", "--input", help="input .txt file")
    src.add_argument("-t", "--text", help="Arabic text")
    src.add_argument("--stdin", action="store_true")
    ap.add_argument("-o", "--output")
    ap.add_argument("--way", choices=["gtts", "edge", "piper"])
    ap.add_argument("--gender", choices=GENDERS, default=None,
                    help="man | woman | girl | boy | child | child-girl | "
                         "child-boy | elder-man | elder-woman "
                         "(default: woman for edge/gtts, man for piper)")
    ap.add_argument("--accent", choices=sorted(EDGE_VOICES), default="eg",
                    help="Arabic accent/locale for Edge (default eg)")
    ap.add_argument("--voice", default=None,
                    help="preset name or full Edge voice id "
                         "(e.g. ar-SA-ZariyahNeural); overrides "
                         "--gender/--accent")
    ap.add_argument("--list-voices", action="store_true",
                    help="print all voices/presets and exit")
    ap.add_argument("--rate", default=None,
                    help="Edge speaking rate, e.g. -10%% (default -5%%, "
                         "elders -15%%)")
    ap.add_argument("--pitch", default=None,
                    help="Edge pitch offset, e.g. +15Hz (default by gender)")
    ap.add_argument("--pause-scale", type=float, default=1.0,
                    help="multiply every inserted pause (0.5 = tighter)")
    ap.add_argument("--bitrate", default="64k")
    ap.add_argument("--max-chars", type=int, default=198,
                    help="max chars per gTTS request (server limit 200; "
                         "default 198)")
    ap.add_argument("--piper-model", default=DEFAULT_PIPER)
    ap.add_argument("--length-scale", type=float, default=1.0,
                    help="piper speed: >1 slower, <1 faster")
    ap.add_argument("--strip-tashkeel", action="store_true",
                    help="remove harakat before synthesis")
    ap.add_argument("--no-vocalize", action="store_true",
                    help="do not auto-vocalise raw text with mishkal")
    ap.add_argument("--save-text", default=None,
                    help="write the normalized text that was spoken")
    a = ap.parse_args(argv)

    if a.list_voices:
        print_voices()
        return

    if not a.way:
        ap.error("--way is required")
    if not a.output:
        ap.error("-o/--output is required")
    if not (a.input or a.text or a.stdin):
        ap.error("one of -i, -t, --stdin is required")

    label, edge_voice, rate, pitch, shift = resolve_voice(
        a.way, a.voice, a.gender, a.accent, a.rate, a.pitch)

    if a.input:
        raw = open(a.input, encoding="utf-8").read()
    elif a.text:
        raw = a.text
    else:
        raw = sys.stdin.read()
    if not raw.strip():
        raise SystemExit("empty input")

    if not a.strip_tashkeel and not a.no_vocalize:
        raw = vocalize_mishkal(raw)

    # Every engine gets the vocalised text by default: the harakat are
    # the pronunciation guide the user built with mishkal.  --strip-tashkeel
    # is there for voices that prefer undiacritised input.
    text = normalize_text(raw, keep_tashkeel=not a.strip_tashkeel)

    if a.save_text:
        open(a.save_text, "w", encoding="utf-8").write(text + "\n")

    print(f"[say_ar_v2] voice: {label}")

    if a.way == "gtts":
        out = synth_gtts(text, a.output, a.pause_scale, a.max_chars,
                         a.bitrate, pitch_shift=shift)
    elif a.way == "edge":
        out = synth_edge(text, a.output, edge_voice, rate, pitch,
                         a.pause_scale, a.bitrate, pitch_shift=shift)
    else:
        out = synth_piper(text, a.output, a.piper_model, a.pause_scale,
                          a.bitrate, a.length_scale, pitch_shift=shift)
    print(f"[say_ar_v2] way={a.way} DONE -> {out} ({os.path.getsize(out)}B)")


if __name__ == "__main__":
    main()
