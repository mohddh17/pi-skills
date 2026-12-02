---
name: arabic-story-to-scenario
description: Converts an Arabic story (fable, folk tale, children's story, short narrative) into a structured JSON scenario with characters (appearance, face, clothing, voice), a title scene, numbered scenes, and a moral scene, where a storyteller "reader" appears in every scene. Use this whenever the user gives an Arabic story or asks to turn a story into a scenario, JSON scenario, storyboard data, script data, or narration breakdown for a video, audio, or app, even if they do not say "JSON". All Arabic text decoration (tashkeel/diacritics, punctuation, delivery cues) is written by the LLM itself, never by a library.
---

# Arabic story → JSON scenario

Take an Arabic story and output ONE JSON object describing the characters and the scenes. A downstream pipeline (image, voice, video) will read it, so structure must be exact and every text must be ready to speak.

## Core rules

1. **All text decoration is done by you (the LLM), never by code.** Do not use any library, script, or regex to add tashkeel, punctuation, or cues. Write every Arabic string already fully decorated. Scripts in this skill only *check structure*; they never modify text.
2. **Every character has its own clothes.** Specific garments, colors, fabrics, accessories. No two characters may dress alike.
3. **Every character has its own face shape and face parts.** Face shape plus eyes, eyebrows, nose, mouth, ears, hair/beard/skin tone/age marks. Make characters visually distinguishable from each other.
4. **Every character has a suitable voice.** Age, gender, pitch, pace, timbre, accent feel, emotional color, matching the personality (a lion is deep and slow, a mouse thin and quick).
5. **The reader appears in every scene**, including `title` and `moral`, and always speaks first in each scene.
6. Keep the story faithful. Do not invent plot events. You may split long passages into scenes and turn narration into dialogue only when the original implies it.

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
- `titletext`: the story title, decorated Arabic. `moraltext`: the lesson, one or two decorated sentences.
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

## Workflow

1. Read the story fully. List the characters, places, and the moral (if the story states none, infer one short lesson faithful to the story).
2. Design characters: the reader first, then each character with distinct face, clothes, voice.
3. Split into scenes by change of place, time, or main action. Typically 3–8 scenes for a short story; do not exceed what the story needs.
4. Write narrations: the reader opens each scene; characters speak their lines; the reader narrates between.
5. Decorate all Arabic text yourself.
6. Self-check against the list below. If a shell is available, you may run `python scripts/validate_scenario.py out.json` to check structure only (it never edits text).
7. Output the JSON.

## Self-check

- [ ] Valid JSON, no trailing commas, no comments
- [ ] `reader` exists and is in every scene's `characters` and speaks first in every scene
- [ ] Every character: distinct clothing, distinct face shape and parts, a fitting voice
- [ ] Every speaker key is a defined character and is listed in that scene's `characters`
- [ ] `title` first, `moral` last, scenes numbered consecutively
- [ ] All Arabic fully voweled and punctuated, written by you
- [ ] Nothing added to the plot that the story did not contain
