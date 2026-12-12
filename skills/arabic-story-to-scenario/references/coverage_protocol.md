# Coverage protocol — do not miss any part of the story

The most common failure of this skill is a scenario that reads well but quietly drops half the
story: a motive, a second character, a number, the ending. This protocol makes omission a
mechanical, checkable defect instead of a judgement call.

## 1. Beat list (do this first, in the working notes, not in the JSON)

Read the story sentence by sentence. For each sentence, write down every atomic beat.
A beat is one unit of information that a listener must hear to know the story.

| Beat type | What must be captured | Example |
|---|---|---|
| Actor | who does it, and their relation to others (mother, king, neighbour) | «أُمُّ النَّبِيِّ» |
| Action | each separate verb/event | gnawed the ropes |
| Speech | every line a character says, kept as that character's line | «سَآكُلُكَ الآنَ» |
| Motive / feeling | anything the text states or clearly implies | was afraid, was jealous |
| Object / prop | things that matter to the action | net, jar, ring, axe |
| Number / quantity | counts, sizes, ages, durations | three sons, seven days |
| Colour / appearance | anything described | red cloak, golden fur |
| Place | the setting, and every move to a new one | jungle → riverbank |
| Time | day/night, seasons, "in the morning", "years later" |
| Cause | why something happened | because he had helped him |
| Consequence | what followed | so the village was saved |
| Warning / promise / threat | these are plot hinges; never paraphrase away | "I will repay you" |
| Repetition that matters | three attempts, twice refused | knocked three times |
| Ending / outcome | the final state of the story, exactly as told | the lion was freed |

Rules for the list:

- One story sentence ⇒ at least one beat. A long sentence with several clauses ⇒ several beats.
- Never merge two beats that carry different information. Merging is allowed only for a
  repeated identical statement.
- Keep the beats numbered in story order: `B1 … Bn`.
- If the story is long, group beats into blocks per scene while keeping the numbers.

## 2. Mapping

For every beat write `B<number> → <scene key>, narration <index>` (or `titletext` / `moraltext`).

- Every beat needs at least one pointer. A beat with no pointer is a **defect**, not a
  stylistic choice.
- Two beats may share a single narration line only if both are fully present in the words of
  that line. A line that mentions the action but drops the motive is covering one beat, not two.
- A beat may be split over two lines (e.g. the reader sets the scene, then the character speaks).
- Dialogue beats must be carried by that character's key. Do not move a character's words into
  the reader's narration.
- Descriptions used only for images (clothes, faces) belong in `characters`, but if the story
  itself states a colour, garment, or feature as part of an event, that event still needs a
  narration beat.

## 3. Audit (after writing the JSON, before answering)

Walk `B1 … Bn` in order and, for each, quote the exact JSON string that carries it.

- Quote not found ⇒ fix the JSON. Never delete a beat, never decide it was "not important".
- Order wrong (a beat appears earlier or later than in the story) ⇒ move it back.
- Added material that the story never had (new events, new lines, new ending) ⇒ remove it.
- Story has no explicit moral ⇒ infer one short lesson that follows from the actual events; do
  not attach an unrelated proverb.

Only after the whole list is quoted successfully is the scenario finished.

## 4. Mechanical check

```
python scripts/check_coverage.py story.txt out.json
```

It normalizes Arabic (diacritics, alef/ya/ta-marbuta variants, common prefixes), splits the
story into sentences, and reports every sentence whose content words left no trace in
`titletext`, `moraltext` or the narrations.

- A reported sentence is a **flag to re-read**, not automatic proof of failure: a faithful
  paraphrase that uses different words will also be flagged.
- For each flag decide honestly: either the information is present under other wording (fine,
  note it), or it is missing (add a line).
- `--min 0.35` lowers the sensitivity, `--all` prints the coverage of every sentence.

Exit code 0 means no sentence fell below the threshold; 1 means at least one did.

## 5. Anti-patterns

- Skipping the middle of the story because the ending is more interesting.
- Compressing "he tried three times" into "he tried".
- Turning a character's speech into indirect narration.
- Dropping a second character who only appears once.
- Dropping the moral or the final outcome because the scene budget was "full".
- Inventing a scene to fill a gap instead of reading the text again.
- Writing a beautiful but shorter story than the one you were given. Length is not the goal;
  completeness is.
