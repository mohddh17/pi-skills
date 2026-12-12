#!/usr/bin/env python3
"""Coverage checker: reports story sentences whose content left no trace in the scenario.

Read-only. It never edits or decorates text. It only compares normalized words.

Usage:
    python check_coverage.py story.txt out.json
    python check_coverage.py story.txt out.json --min 0.35
    python check_coverage.py story.txt out.json --all
    python check_coverage.py story.txt out.json --beats beats.txt

story.txt may be plain Arabic text or a JSON file with a string / list of strings.
beats.txt is optional: one beat per line, in story order (see references/coverage_protocol.md).
Exit code 0 = every sentence reached the threshold, 1 = at least one did not.
"""
import json
import re
import sys

TASHKEEL = re.compile(r"[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED\u0640]")
ARABIC_WORD = re.compile(r"[\u0621-\u064A\u0660-\u0669]+")

# Arabic function words: they carry no story information, so they are ignored.
STOPWORDS = set("""
في من على إلى الى عن مع هذا هذه ذلك تلك التي الذي الذين اللاتي ما لا لم لن قد كان كانت كانوا
يكون تكون هو هي هم هن أنا أنت انا انت نحن أن ان إن ال ثم أو او بل لكن حتى إذا اذا كما كذلك
كل بعض غير بين عند لقد هناك هنا الآن الان يا أي اي أيها ايتها به بها له لها لهم بهم منه منها
منهم فيه فيها فيهم عليه عليها إليهم اليه اليها وكان وقد فلم ولم فلما ولما أنه أنها انه انها
قال قالت قالوا قالتا يقول تقول ذو ذات سوف ليس ليست أما اما إما اما بعد قبل فوق تحت أمام خلف
حول ضد نحو منذ خلال عبر لولا ليت لعن لكي كي إذ اذ حين عندما بينما ماذا لماذا كيف أين اين متى هل
نعم بلى أيضا ايضا فقط جدا جميع سائر بقية سوى مثل شبه نفسه نفسها أنفسهم و يا ألا الا ألا
""".split())

PREFIXES = ("وال", "بال", "كال", "فال", "لل", "ال", "و", "ف", "ب", "ك", "ل", "س")
SUFFIXES = ("ها", "هم", "هن", "هما", "كم", "كن", "نا", "ني", "ه", "ك", "ي", "ات", "ون", "ين", "ان", "ة", "ت")


def normalize(word: str) -> str:
    """Fold orthographic variants so that spelling differences do not count as missing text."""
    w = TASHKEEL.sub("", word)
    w = (w.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا").replace("ٱ", "ا")
          .replace("ى", "ي").replace("ئ", "ي").replace("ؤ", "و")
          .replace("ة", "ه").replace("ـ", ""))
    return w


def variants(word: str) -> set:
    """The word plus prefix/suffix-stripped forms, used as a forgiving match key."""
    w = normalize(word)
    out = {w}
    for p in PREFIXES:
        if w.startswith(p) and len(w) - len(p) >= 3:
            out.add(w[len(p):])
    for s in SUFFIXES:
        if w.endswith(s) and len(w) - len(s) >= 3:
            out.add(w[:-len(s)])
    return {v for v in out if len(v) >= 3}


def content_words(text: str) -> list:
    words = []
    for raw in ARABIC_WORD.findall(TASHKEEL.sub("", text)):
        w = normalize(raw)
        if len(w) < 3 or w in STOPWORDS:
            continue
        words.append(w)
    return words


def split_sentences(text: str) -> list:
    parts = re.split(r"[.؟!…\n]+|؛", text)
    return [p.strip() for p in parts if len(content_words(p)) >= 2]


def load_story(path: str) -> str:
    raw = open(path, encoding="utf-8").read()
    if path.endswith(".json"):
        data = json.loads(raw)
        if isinstance(data, str):
            return data
        if isinstance(data, list):
            return "\n".join(str(x) for x in data)
        raise SystemExit("story JSON must be a string or a list of strings")
    return raw


def scenario_texts(obj: dict) -> list:
    out = [obj.get("titletext") or "", obj.get("moraltext") or ""]
    for scene in (obj.get("scenes") or {}).values():
        out.append(scene.get("place") or "")
        for key in ("titletext", "moraltext"):
            out.append(scene.get(key) or "")
        for item in scene.get("narrations") or []:
            if isinstance(item, dict):
                out.extend(str(v) for v in item.values())
            else:
                out.append(str(item))
    out.extend(str(v) for v in (obj.get("characters") or {}).values())
    return [t for t in out if t]


def coverage(sentence: str, corpus: set) -> tuple:
    words = content_words(sentence)
    if not words:
        return 1.0, []
    missing = [w for w in words if not (variants(w) & corpus)]
    return 1.0 - len(missing) / len(words), missing


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    story_path, json_path = argv[1], argv[2]
    threshold = 0.5
    show_all = False
    beats_path = None
    rest = argv[3:]
    i = 0
    while i < len(rest):
        if rest[i] == "--min" and i + 1 < len(rest):
            threshold = float(rest[i + 1]); i += 2
        elif rest[i] == "--all":
            show_all = True; i += 1
        elif rest[i] == "--beats" and i + 1 < len(rest):
            beats_path = rest[i + 1]; i += 2
        else:
            print(f"unknown option: {rest[i]}")
            return 2

    story = load_story(story_path)
    obj = json.load(open(json_path, encoding="utf-8"))
    corpus = set()
    for text in scenario_texts(obj):
        for w in content_words(text):
            corpus |= variants(w)

    sentences = split_sentences(story)
    if not sentences:
        print("ERROR: story has no analysable sentences")
        return 1

    gaps = 0
    print(f"story sentences: {len(sentences)}   threshold: {threshold:.2f}\n")
    for n, sent in enumerate(sentences, 1):
        score, missing = coverage(sent, corpus)
        if score < threshold:
            gaps += 1
            print(f"MISS {score:5.0%}  S{n}: {sent[:110]}")
            if missing:
                print(f"            no trace of: {'، '.join(missing[:12])}")
        elif show_all:
            print(f"ok   {score:5.0%}  S{n}: {sent[:90]}")

    bad_beats = 0
    if beats_path:
        beats = [b.strip() for b in open(beats_path, encoding="utf-8") if b.strip()]
        print(f"\nbeats: {len(beats)}")
        for n, beat in enumerate(beats, 1):
            score, missing = coverage(beat, corpus)
            if score < threshold:
                bad_beats += 1
                print(f"MISS BEAT {score:5.0%}  B{n}: {beat[:100]}")
                if missing:
                    print(f"            no trace of: {'، '.join(missing[:10])}")
        print(f"beats below threshold: {bad_beats}/{len(beats)}")

    print()
    if gaps or bad_beats:
        print(f"{gaps} sentence(s) and {bad_beats} beat(s) below threshold — re-read each one and "
              f"either add a narration line or confirm the information is present under different wording.")
        print("FAIL")
        return 1
    print("OK — every story sentence left a trace in the scenario.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
