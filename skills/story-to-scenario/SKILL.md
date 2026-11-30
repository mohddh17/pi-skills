---
name: story-to-scenario
description: Convert a short text story (up to about 1,500 words) into a complete, production-ready animation scenario package — style bible, cast and location sheets, screenplay, second-by-second shot list, per-shot visual prompts, and a voice/music/SFX script — so the story can later be turned into an animated video by a person, an AI agent, or code. Use this skill whenever the user wants to turn a story, fable, fairy tale, narrative, prose or script idea into a scenario, screenplay, storyboard, shot list, or "script for an animated video", or says things like "make a video from this story", "animate this story", "prepare this story for video", or "break this into scenes and shots" — even if they never use the word "scenario".
---

# Story → Animation Scenario

Turn a short prose story into one structured document, `scenario.md`, that contains everything
needed to produce an animated video: **screenplay + timed shot list + visual prompts**, plus the
style, cast, location and audio information those depend on.

## Why the document is shaped the way it is

The scenario is a hand-off. Whoever builds the video next (an artist, an agent, a rendering
script) cannot ask the author what was meant, and often generates each image or clip on its
own with no memory of the others. So the document must be:

- **Explicit** – nothing left as "implied"; if it appears on screen, it is written down.
- **Timed** – every shot has a start and a duration in seconds, so the video can be assembled mechanically.
- **Consistent** – characters, places and style are defined once and referenced by ID.
- **Self-contained** – every image prompt can be read and used alone.
- **Buildable** – motion is limited to what layered 2D animation does reliably (below).

The target is an illustrated 2D video: still or layered artwork, camera moves, simple
character/prop motion, light and particle effects, text overlays, voice-over, dialogue, music
and sound effects. Think animated storybook or motion comic, not full character animation.

## Workflow

1. **Read the whole story first.** If no story text was given, ask for it. If it is much longer
   than ~2,500 words, say so and propose splitting by chapter rather than silently compressing.
2. **Settle production settings.** Don't interrogate the user. Use the defaults below for
   anything they didn't specify and list every choice under "Assumptions & inventions" so they can veto it.
3. **Analyse**: premise, tone, audience, emotional arc, key beats, characters, locations,
   and every place where prose does something a camera can't (inner thoughts, summary, time jumps).
4. **Adapt prose to screen** using the rules below.
5. **Build scenes and shots**, then assign durations.
6. **Write the visual prompts and audio script.**
7. **Write `/mnt/user-data/outputs/scenario.md`** following `references/format.md` exactly.
   Skim `references/example.md` first to calibrate the level of detail.
8. **Run the checker** and fix everything it reports:
   `python <this skill's folder>/scripts/check_scenario.py /mnt/user-data/outputs/scenario.md`
   If Python is unavailable, check by hand: contiguous start times, total = sum of durations,
   every ID defined, every spoken line fits its shot.
9. **Reply briefly**: link the file, give runtime / scene count / shot count, and list the
   assumptions and inventions most worth reviewing. Don't paste the whole scenario into chat.

## Defaults when the user doesn't say

| Setting | Default |
|---|---|
| Aspect / resolution / fps | 16:9, 1920×1080, 30 fps |
| Visual style | chosen from the story's tone (gentle fable → watercolor storybook; comedy or modern → flat vector; drama or mystery → moody painterly). State it. |
| Narration | voice-over narrator for connective prose + character dialogue as spoken lines |
| Runtime | follows from content: about 2.5 spoken words per second plus breathing room; 60–180 s is typical for these stories |
| Language | keep the story's own language for all spoken and on-screen text, and set text direction (LTR/RTL) accordingly; write everything else — headings, descriptions, **all image prompts** — in English, because image generators work best with English |

## Adaptation rules

**Stay faithful.** Keep the plot, order, names and the story's best lines. Add only what
is needed to make something visible, and log each such invention. Never add subplots,
a moral, or a different ending.

**Show, don't tell.** For an inner thought or feeling, pick the cheapest option that keeps the
meaning: a short voice-over line, a reaction close-up, a visual metaphor, or a brief text card.
Narration should add what the picture can't (time passing, thoughts, backstory). If the image
already shows it, cut the line.

**Be concrete.** Replace "a magical forest" with what is drawn: tall teal trunks, ferns, amber
light. Fill gaps in appearance with minimal, consistent details and record them in the cast sheet.

**Orient the viewer.** Open each scene with a shot that establishes where and when. Mark time or
place jumps with a clear transition or a short text card.

**Respect the motion budget.** Reliable: camera push/pull/pan/drift, parallax between layers,
a character or prop sliding, hopping, bobbing or turning, fades and dips, scale pops, shakes,
glow and particle overlays (rain, snow, dust, fireflies), swapping between expression poses.
Avoid or restage: full walk cycles in close view, hands handling small objects, characters in
physical contact (hugging, fighting), crowds where individuals act, lip-sync. Use staging
instead — silhouettes, cut-aways, off-screen action with a sound effect, a reaction shot.

**Pace for the eye.** Typical shot lengths: establishing 4–8 s, action 3–6 s, reaction 1.5–3 s.
Vary shot size (wide / medium / close-up) so consecutive shots don't look alike. Leave 1–2 s of
silence after an emotional beat. Don't hold a shot over ~12 s without something changing in it.

**Fit speech into time.** Speech takes about 2.5 words per second plus ~0.4 s of padding. A
shot must be at least that long for the lines assigned to it. If a line overruns, lengthen the
shot or split the line across shots; never assume it will be spoken faster.

**Keep visuals consistent.** Every character gets a fixed look and a short *anchor phrase*
(≤ 25 words). Every image prompt that shows that character repeats the anchor phrase word for
word and starts with the global style prompt. Never write "same as before" or "as in shot 3".

**Write prompts that generators can follow.**
- Describe style through attributes (medium, line, palette, light), not through the names of living artists or existing franchises.
- Never ask for text inside an image — generators spell badly. Captions and titles are overlays added later.
- Background prompts contain no characters, so they can sit behind many shots.
- Use `plate` mode (one full-frame illustration + camera motion) by default; use `layered`
  mode only when something has to move *within* the frame. Layered shots need cut-out poses
  listed under the character's "Expressions / poses needed".

## Quality bar

Before finishing, confirm: the story can be followed from the shot list alone; no shot depends
on a thing that isn't defined; no important story event was dropped or invented without being
logged; spoken lines are the story's words; the total runtime is plausible for the content;
and the checker reports OK.
