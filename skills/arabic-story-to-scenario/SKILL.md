---
name: arabic-story-to-scenario
description: Converts an Arabic story (fable, folk tale, children's story, short narrative) into a structured JSON scenario with characters (appearance, face, clothing, voice), a title scene, numbered scenes, and a moral scene, where a storyteller "reader" appears in every scene. Guarantees total coverage: a numbered beat list maps every sentence, clause, line of dialogue, detail, number, cause and the ending of the original to a narration, so no part of the story is dropped. Use this whenever the user gives an Arabic story or asks to turn a story into a scenario, JSON scenario, storyboard data, script data, or narration breakdown for a video, audio, or app, even if they do not say "JSON". All Arabic text decoration (tashkeel/diacritics, punctuation, delivery cues) is written by the LLM itself, never by a library.
---

# Arabic story → JSON scenario

Take an Arabic story and output ONE JSON object describing the characters and the scenes. A downstream pipeline (image, voice, video) will read it, so structure must be exact and every text must be ready to speak.

## Core rules

1. **All text decoration is done by you (the LLM), never by code.** Do not use any library, script, or regex to add tashkeel, punctuation, or cues. Write every Arabic string already fully decorated. Scripts in this skill only *check structure*; they never modify text.
2. **Every character has its own clothes.** Specific garments, colors, fabrics, accessories. No two characters may dress alike.
3. **Every character has its own face shape and face parts.** Face shape plus eyes, eyebrows, nose, mouth, ears, hair/beard/skin tone/age marks. Make characters visually distinguishable from each other.
4. **Every character has a suitable voice.** Age, gender, pitch, pace, timbre, accent feel, emotional color, matching the personality (a lion is deep and slow, a mouse thin and quick).
5. **The reader appears in every scene**, including `title` and `moral`, and always speaks first in each scene.
6. **Total coverage: no part of the story may be missed.** Every event, action, line of dialogue, detail, name, number, colour, object, place, time marker, cause, consequence and ending of the original must land somewhere in the output. Do not skip, merge away, or summarize a passage that carries information. Do not invent plot events. You may split long passages into scenes, and turn narration into dialogue only when the original implies it — but the *content* must survive intact and in the original order. Full procedure: `references/coverage_protocol.md`.

## Output format

Return only valid JSON (inside a ```json block if replying in chat; as a `.json` file if the user asks for a file). Full schema and a complete example: `references/schema_and_example.md`. Read it before the first conversion.

```json
{
  "characters": {
    "reader": "...",
    "char1": "...",
    "char2": "..."
  },
  "scenes": {
    "title":  { "place": "", "characters": ["reader"], "titletext": "", "narrations": [ {"reader": ""} ] },
    "scene1": { "place": "", "characters": ["reader","char1"], "narrations": [ {"reader": ""}, {"char1": ""} ] },
    "scene2": { "...": "..." },
    "moral":  { "place": "", "characters": ["reader"], "moraltext": "", "narrations": [ {"reader": ""} ] }
  }
}
```

Details:
- `characters` keys: `reader` first, then `char1`, `char2`, … in order of appearance. If the story names a character, you may use a short English slug instead (`lion`, `fox`, `nour`), but be consistent everywhere.
- `scenes` order: `title`, `scene1…sceneN`, `moral`. Never repeat a key.
- `characters` inside a scene: array of character keys present in that scene; always includes `"reader"`.
- `narrations`: ordered array of single-key objects `{ "<character key>": "<Arabic text>" }`. Order = speaking order. Every key must exist in `characters` and in that scene's `characters` list. The reader opens each scene, and narrates anything that is not dialogue (actions, feelings, transitions).
- `titletext`: the story title, decorated Arabic. If the input states a title use it verbatim; if it has none, derive one from the story's own subject. `moraltext`: the lesson, one or two decorated sentences — if the story states a moral, keep its meaning.
- **Completeness test for the narrations:** someone who only hears `titletext` + all narrations + `moraltext` must be able to retell the whole story, in order, without asking what happened next. If a listener would ask "and then?" or "why?", a beat is missing.
- `place`: concise English visual description of the setting (location, time of day, mood, key props) suitable for an image prompt. Keep it identical in wording when the same place recurs.

## Character description strings

Write each character as one string in English (for image/voice prompts) with these labeled parts, in this order, separated by ` | `:

`Role & age: … | Face shape: … | Face parts: eyes …, eyebrows …, nose …, mouth …, ears …, hair/beard …, skin … | Clothing: … | Voice: …`

**The reader** is always an old woman sitting inside a decorated circle (an ornamented storyteller's frame: arabesque motifs, lanterns, rugs, cushions, patterns that echo the story's world). Give her full face, clothing, and a warm, slow, wise, gently musical Arabic voice, like a grandmother telling a story. Decorate the circle to suit the story's theme. Her look stays the same in every scene.

Animals, objects or fantasy beings follow the same rules: a face shape, face parts, clothing/adornments, and a voice.

## Arabic text decoration (you write it)

Every string in `titletext`, `moraltext`, and every `narrations` value:
- **Full tashkeel**: fatha, damma, kasra, sukun, shadda, tanwin on every word, including case endings where they aid correct reading. Double-check common slips: shadda placement, hamzat wasl, lam shamsiya, tanwin on alif.
- **Punctuation for pace**: Arabic comma `،`, semicolon `؛`, question mark `؟`, `!`, ellipsis `…` for suspense, `:` before quoted speech. Short sentences read better aloud.
- **Optional delivery cues** in square brackets at the start of a line when the emotion matters, e.g. `[بِهَمْسٍ]`, `[بِغَضَبٍ]`, `[ضَاحِكًا]`. Use sparingly, one cue per line at most, written in Arabic with tashkeel.
- Never put speaker names inside the text (the key already says who speaks). Do not wrap dialogue in quotation marks.
- Keep each narration line to a length that can be spoken in one breath or two (roughly 5–25 words).

If the input is not Arabic, or is Arabic without tashkeel, still output decorated Arabic; if the input is in another language, ask whether to translate first.

Length is not a constraint. If covering every beat needs 12 scenes and 60 narration lines, write 12 scenes and 60 lines. Never shorten the story to fit a "nice" size — that is the exact failure this skill guards against.

## Workflow

1. Read the story fully, sentence by sentence. List the characters, places, and the moral (if the story states none, infer one short lesson faithful to the story).
2. **Extract the beat list (mandatory, before any JSON).** Break the story into atomic beats: every sentence yields at least one beat, and every clause inside a sentence yields its own beat when it carries information. Number them `B1, B2, B3…` in story order. Details that must never be dropped: named characters and their relationship, every action, every spoken line, motives and feelings the text states, objects and props, numbers and quantities, colours, times of day, weather, places and moves between places, causes and consequences, promises, threats, warnings, repetitions that matter, and the final outcome. See `references/coverage_protocol.md` for the beat taxonomy and the merge rules.
3. Design characters: the reader first, then each character with distinct face, clothes, voice. Every being that acts or speaks in the story gets a key.
4. Split into scenes by change of place, time, or main action. Typically 3–8 scenes for a short story; add scenes rather than dropping beats. No scene may be a pure filler.
5. **Map every beat to a scene and a narration line.** Each beat must be traceable to at least one narration (or to `titletext`/`moraltext` when it is the title or the lesson). Build the mapping as a private table: `B7 → scene3, narration 2`. A beat may be split across two lines; two beats may share one line only if both survive in full (a short reader line can carry two facts — that is allowed; losing one of them is not).
6. Write narrations: the reader opens each scene; characters speak their lines; the reader narrates between and covers the non-dialogue beats. Dialogue in the story stays dialogue; do not convert a character's words into reader summary.
7. Decorate all Arabic text yourself.
8. **Coverage audit (mandatory).** Walk the beat list again in order and point at the exact JSON string that carries each beat. Any beat without a pointer is a defect: fix the JSON, never delete the beat. Then check order: the output must follow the story's sequence, with no beat moved earlier or later.
9. Self-check against the list below. If a shell is available run both scripts: `python scripts/validate_scenario.py out.json` (structure only) and `python scripts/check_coverage.py story.txt out.json` (reports story sentences that left no trace in the narrations). Both never edit text. Fix and re-run until both pass.
10. Output the JSON.

## Self-check

**Structure**
- [ ] Valid JSON, no trailing commas, no comments
- [ ] `reader` exists and is in every scene's `characters` and speaks first in every scene
- [ ] Every character: distinct clothing, distinct face shape and parts, a fitting voice
- [ ] Every speaker key is a defined character and is listed in that scene's `characters`
- [ ] `title` first, `moral` last, scenes numbered consecutively
- [ ] All Arabic fully voweled and punctuated, written by you

**Coverage (the part that is easy to fail)**
- [ ] A numbered beat list exists and covers every sentence and every clause of the story
- [ ] Every beat points to a concrete narration string in the output — no orphan beats
- [ ] No character, object, number, colour, place, time marker, cause or consequence from the story is absent
- [ ] Every line of dialogue in the story appears as a character line (not silently summarized)
- [ ] The story's ending / outcome is present and unaltered
- [ ] Beat order in the output matches story order; nothing was moved, added, or resolved early
- [ ] Nothing added to the plot that the story did not contain
- [ ] `check_coverage.py` reports no missing sentence
