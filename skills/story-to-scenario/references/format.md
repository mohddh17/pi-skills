# scenario.md — exact layout

Write ONE Markdown file with the sections below, in this order. Keep the headings and
ID patterns exactly as shown: the checker script and any later automation locate things
by them. Everything inside a section can be as rich as the story needs.

Contents: [ID conventions](#id-conventions) · [Sections 0–7](#section-0--production-settings) · [Timing rules](#timing-rules)

---

## ID conventions

| Thing | Pattern | Example |
|---|---|---|
| Character | `CHAR-nn` | `CHAR-01` |
| Location | `LOC-nn` | `LOC-02` |
| Prop / recurring object / effect | `PROP-nn` | `PROP-01` |
| Scene | `Sn` in shot IDs, "SCENE n" in the screenplay | `S02` |
| Shot | `Snn-SHnn` | `S02-SH03` |
| Spoken line | `Ann` | `A07` |

IDs are defined once (as `###` headings in Cast / Locations & props) and then only
referenced. Never reuse an ID for something different and never rename one midway.

---

## Section 0 · Production settings

```markdown
# {Story title} — Animation Scenario

## 0. Production settings
| Field | Value |
|---|---|
| Logline | one sentence |
| Tone / genre | e.g. gentle fable, children 4–8 |
| Aspect ratio | 16:9 |
| Resolution | 1920×1080 |
| Frame rate | 30 fps |
| Visual style | one line (details in section 1) |
| Narration | voice-over narrator + character dialogue |
| Language | spoken/on-screen text: English · text direction: LTR |
| Target runtime | ~0:40 |

**Assumptions & inventions**
- Every setting the user did not specify and you chose yourself.
- Every visual detail you invented that the story does not state (a fox's fur colour,
  the time of day, a minor prop). One bullet each, so the author can veto them.
```

## Section 1 · Style bible

One shared look for every image. Fill these bullets:

- **Look** – medium and mood in 1–2 sentences.
- **Palette** – 5–6 named colours with hex codes, plus what each is used for.
- **Line & texture** – outlines, shading, grain, paper/canvas feel.
- **Lighting** – default light quality, how it shifts by time of day.
- **Camera & motion language** – typical shot sizes, how fast camera moves feel (slow
  drift vs. snappy), easing (e.g. ease-in-out), transition vocabulary (cut, crossfade, dip to black).
- **Caption style** – font feel, size, colour, position, background box or not.
- **Avoid** – things that would break the look (photorealism, text inside images, etc.).
- **Global style prompt** – one paragraph, in a code span, that every image prompt starts with.

## Section 2 · Cast

One `###` heading per character, including minor ones who appear on screen:

```markdown
### CHAR-01 · Mira
- **Role**: protagonist, a young fox
- **Look (fixed)**: concrete, unchanging attributes — species/age/body, colours, costume, one or two signature features
- **Expressions / poses needed**: neutral, afraid (ears flat), determined, relieved
- **Voice**: (only if she speaks) timbre, age, pace, accent
- **Anchor phrase**: "≤ 25 words that identify her in any prompt"
- **Character-sheet prompt**: `{global style} character reference sheet of … front view, 3/4 view, side view, neutral expression, plain light background, no text`
```

## Section 3 · Locations & props

```markdown
### LOC-01 · Fox den at the forest edge
- **Description**: layout, key elements, depth layers (foreground / midground / background)
- **Variants**: times of day or states the story needs (dusk, night, …)
- **Background prompt**: `{global style} … empty of characters, wide composition leaving space for characters …`

### PROP-01 · Firefly swarm
- **Description / when it appears**
- **Prompt**: `…`
```

Background prompts describe the place without characters so they can be reused behind
different shots.

## Section 4 · Screenplay

Classic readable screenplay layout. One block per scene:

```markdown
### SCENE 1 — EXT. FOX DEN AT THE FOREST EDGE — DUSK  (LOC-01)
Action lines in present tense, only what can be seen or heard.

NARRATOR (V.O.)
Spoken line.

PIP
(small voice, hopeful)
Spoken line.
```

Use the story's own wording for narration and dialogue wherever possible. Parentheticals
only for delivery/emotion that changes how a line is performed.

## Section 5 · Shot list

One table per scene (or one big table), exact columns in this order:

```markdown
## 5. Shot list
### Scene 1
| Shot | Start (s) | Dur (s) | Size / angle | Camera move | On screen | Action | Audio | Out |
|---|---|---|---|---|---|---|---|---|
| S01-SH01 | 0.0 | 5.0 | wide, eye level | slow push-in | LOC-01 | Dusk settles over the forest edge; a lantern-like glow in the den | A01, M1 | cut |
```

- **On screen**: every ID visible in the shot (LOC / CHAR / PROP).
- **Audio**: spoken-line IDs (`Ann`) and music/SFX cue IDs (`Mn`, `Fn`) from section 7.
- **Out**: how the shot ends — cut, crossfade 0.5, dip to black, etc.

Finish the section with one line: `**Total runtime: 39.0 s (0:39)**`.

## Section 6 · Shot visuals

One `###` heading per shot, same order as the table:

```markdown
### S01-SH03 · Pip lands on Mira's nose
- **Mode**: plate | layered
- **Keyframe prompt**: `{global style} …` — complete and self-contained: style, location, every character's anchor phrase, pose/expression, composition, lighting. Never "same as before".
- **Motion**: camera start → end framing, easing, duration; any element animation with times relative to shot start (e.g. "0.0–1.2 s Pip drifts in from top-left, lands at 1.2 s").
- **Layers** (layered mode only), bottom → top: asset ID + pose, position, and animation (in/out time, movement, scale, opacity).
- **On-screen text** (only text that is not a spoken line): content, position, in/out times. Write "none" if none.
```

When to choose which mode:
- **plate** (default): one full-frame illustration per shot, brought to life with camera
  motion and light effects. Most robust; use it whenever characters don't need to
  travel inside the shot.
- **layered**: separate background and character/prop layers when something must move
  *within* the frame (a creature flying in, a character crossing the screen). Characters
  then need cut-out poses listed in their "Expressions / poses needed".

Spoken captions are generated from the audio script; do not repeat them under "On-screen text".

## Section 7 · Audio script

```markdown
## 7. Audio script
### 7.1 Spoken lines
| Line | Shot | Type | Speaker | Text | Delivery |
|---|---|---|---|---|---|
| A01 | S01-SH01 | VO | NARRATOR | Mira the fox lived at the edge of a dark forest. | warm, unhurried |

### 7.2 Music & sound
| Cue | Shots | Type | Description |
|---|---|---|---|
| M1 | S01-SH01 → S03-SH02 | music | gentle solo harp, 70 bpm, slowly adds strings; swells at S03-SH01; fades out over the last 3 s |
| F1 | S02-SH02 | sfx | distant owl hoot at +1.0 s |
```

`Type` is `VO` (narrator / inner voice) or `DIALOGUE`. The text column holds exactly what
will be spoken (and later captioned), nothing else.

---

## Timing rules

- All times are seconds from the start of the video, one decimal place.
- Shots are contiguous: `Start` of a shot = `Start + Dur` of the previous one. The first starts at 0.0.
- Crossfades and dips happen *inside* the shot durations (the last/first 0.5 s); they never shift the timeline.
- Speech needs about 2.5 words per second plus 0.4 s of padding. A shot's duration must cover the speech assigned to it. The checker enforces this.
- Total runtime in the last line of section 5 equals the sum of all `Dur` values.
