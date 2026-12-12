# Schema and example

## Schema (informal)

```
{
  "characters": { "<key>": "<description string>" },        // "reader" required
  "scenes": {
    "title":  { "place": str, "characters": [keys], "titletext": str(ar), "narrations": [ {key: str(ar)} ... ] },
    "sceneN": { "place": str, "characters": [keys], "narrations": [ {key: str(ar)} ... ] },
    "moral":  { "place": str, "characters": [keys], "moraltext": str(ar), "narrations": [ {key: str(ar)} ... ] }
  }
}
```

## Coverage is part of the schema, not a nice-to-have

Before writing the JSON, produce the numbered beat list and the beat→scene mapping described in
`coverage_protocol.md`. After writing it, verify every beat points at a real narration string.
A structurally perfect JSON that dropped the middle of the story is a failed conversion.

```
B1  lion sleeps under a huge tree            → scene1, narration 1
B2  a small mouse runs over his back        → scene1, narration 1
B3  the lion wakes angry                    → scene1, narration 1
B4  the lion threatens to eat him           → scene1, narration 2 (char1)
B5  the mouse begs and promises help        → scene1, narration 3 (char2)
B6  the lion laughs and lets him go         → scene1, narration 4 (reader)
B7  three days later, caught in a net       → scene2, narration 1
B8  the mouse gnaws the ropes and frees him → scene2, narration 2
B9  the lesson                               → moraltext + moral narration
```

## Example (input: «الأسد والفأر»)

Input story (summary): A lion catches a tiny mouse, spares it. Later the lion is trapped in a hunter's net; the mouse gnaws the ropes and frees him.

Output:

```json
{
  "characters": {
    "reader": "Role & age: old storyteller grandmother, about 75, sitting cross-legged inside a decorated circle of woven rugs, brass lanterns, embroidered cushions and arabesque borders with tiny lions and mice stitched into the pattern | Face shape: soft round face | Face parts: kind almond-shaped brown eyes with deep smile lines, thin silver eyebrows, small rounded nose, gentle wide mouth, small ears with gold hoop earrings, silver hair mostly hidden, light olive skin with soft wrinkles | Clothing: deep emerald green embroidered thobe with gold thread at the cuffs, cream headscarf with a small coin border, silver necklace of amber beads | Voice: warm, slow, wise, gently musical grandmotherly Arabic, soft pauses, a little raspy with age",
    "char1": "Role & age: the lion, king of the jungle, mature | Face shape: broad square face framed by a heavy mane | Face parts: sharp amber eyes, thick heavy eyebrows, wide flat nose, strong mouth with visible fangs, small rounded ears, golden-brown mane, tawny fur | Clothing: a simple crimson royal cape with a gold clasp and a thin gold band on the forehead | Voice: deep, resonant, slow, commanding bass of a middle-aged male, softening to humble and grateful at the end",
    "char2": "Role & age: the mouse, small and young | Face shape: tiny pointed triangular face | Face parts: big round black eyes, thin fine eyebrows, tiny pink pointed nose, small mouth with two front teeth, large round pink ears, whiskers, grey fur | Clothing: a little sky-blue waistcoat with a single button and a tiny red scarf | Voice: thin, high-pitched, quick and bright voice of a young child, trembling when afraid, confident when helping"
  },
  "scenes": {
    "title": {
      "place": "Inside the storyteller's decorated circle, warm lantern light at dusk, rugs and cushions, arabesque border",
      "characters": ["reader"],
      "titletext": "الأَسَدُ وَالفَأْرُ",
      "narrations": [
        { "reader": "[بِصَوْتٍ دَافِئٍ] تَعَالَوْا يَا أَحِبَّائِي، اِجْلِسُوا حَوْلِي… فَالْيَوْمَ حِكَايَةُ: الأَسَدِ وَالفَأْرِ." }
      ]
    },
    "scene1": {
      "place": "A sunlit jungle clearing with tall grass and a large shady tree, golden afternoon light",
      "characters": ["reader", "char1", "char2"],
      "narrations": [
        { "reader": "فِي غَابَةٍ كَبِيرَةٍ، نَامَ الأَسَدُ تَحْتَ شَجَرَةٍ ضَخْمَةٍ، فَرَكَضَ فَأْرٌ صَغِيرٌ فَوْقَ ظَهْرِهِ فَاسْتَيْقَظَ غَاضِبًا." },
        { "char1": "[بِغَضَبٍ] مَنْ جَرُؤَ عَلَى إِيقَاظِي؟ سَآكُلُكَ الآنَ!" },
        { "char2": "[بِخَوْفٍ] سَامِحْنِي يَا مَلِكَ الغَابَةِ! أَعِدُكَ أَنْ أُسَاعِدَكَ يَوْمًا مَا." },
        { "reader": "ضَحِكَ الأَسَدُ مِنْ كَلَامِهِ، ثُمَّ تَرَكَهُ يَذْهَبُ." }
      ]
    },
    "moral": {
      "place": "Inside the storyteller's decorated circle, lantern light, calm ending mood",
      "characters": ["reader"],
      "moraltext": "لَا تَحْتَقِرْ أَحَدًا؛ فَقَدْ يَكُونُ الصَّغِيرُ عَوْنًا لِلْكَبِيرِ.",
      "narrations": [
        { "reader": "وَالعِبْرَةُ يَا أَحِبَّائِي: لَا تَحْتَقِرْ أَحَدًا؛ فَقَدْ يَكُونُ الصَّغِيرُ عَوْنًا لِلْكَبِيرِ." }
      ]
    }
  }
}
```
(Real output includes every scene; the example is shortened.)
