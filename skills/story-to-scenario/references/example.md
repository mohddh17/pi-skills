# Worked example — read to calibrate detail level, not to copy wording

Source story (≈100 words): *Mira the fox lived at the edge of a dark forest. Every night
she was afraid to leave her den. One evening a firefly named Pip landed on her nose. "I'm
lost," he said. "Can you help me find the river?" Mira's heart pounded, but Pip's glow was
so small and so brave that she stepped outside. They walked through the whispering trees.
When an owl hooted, Mira froze — but Pip glowed brighter, and the shadows shrank. At the
river the other fireflies cheered. "You walked in the dark!" said Pip. Mira looked back at
the forest. It didn't look so dark anymore.*

Notice in the scenario below: invented details are flagged in section 0; every prompt
repeats the style and anchor phrases instead of saying "same as before"; speech fits its
shot; the single `layered` shot is the one where something must move inside the frame.

---

# Mira and the Firefly — Animation Scenario

## 0. Production settings
| Field | Value |
|---|---|
| Logline | A timid fox discovers that a tiny light can make the dark forest less scary. |
| Tone / genre | gentle fable, children 4–8 |
| Aspect ratio | 16:9 |
| Resolution | 1920×1080 |
| Frame rate | 30 fps |
| Visual style | soft watercolor storybook |
| Narration | voice-over narrator + character dialogue |
| Language | spoken/on-screen text: English · text direction: LTR |
| Target runtime | ~0:40 |

**Assumptions & inventions**
- Mira is a red fox with a cream chest and white-tipped tail (story gives no colours).
- The den is a hollow under a big oak root; the story gives no location detail.
- The owl is shown only as a silhouette with glowing eyes, to keep it non-threatening for young children.
- Final shot fades to black with no title card; add one if wanted.

## 1. Style bible
- **Look**: hand-painted watercolor storybook; calm, cosy, slightly dreamy.
- **Palette**: dusk indigo `#2B2D5B` (sky, shadows) · forest teal `#1F4E4F` (foliage) · fox ember `#D9702B` (Mira) · cream `#F3E6C8` (highlights, paper) · firefly amber `#FFC247` (all glowing things) · river blue `#4F7FA8` (water).
- **Line & texture**: thin warm-brown ink outlines, visible paper grain, soft wet edges on washes.
- **Lighting**: low and warm at dusk; at night the only strong light source is Pip, casting soft amber pools; shadows are indigo, never black.
- **Camera & motion language**: slow, gentle drifts; ease-in-out; no fast moves except a small startle shake. Transitions are mostly cuts with a few 0.5 s crossfades; final dip to black.
- **Caption style**: rounded sans-serif, cream text with a soft indigo shadow, bottom-centre, max two lines.
- **Avoid**: photorealism, harsh black, any text or letters inside images, scary faces.
- **Global style prompt**: `Soft watercolor storybook illustration, thin warm-brown ink outlines, visible paper grain, muted dusk palette of indigo, teal and cream with glowing amber accents, gentle and cosy mood, wide 16:9 composition, no text, no watermark.`

## 2. Cast
### CHAR-01 · Mira
- **Role**: protagonist, a young fox
- **Look (fixed)**: small young red fox, cream-white chest, large dark-tipped ears, bushy tail with a white tip, big round dark eyes
- **Expressions / poses needed**: neutral sitting, afraid (ears flat, eyes wide), cross-eyed looking at nose, determined step forward, frozen, relieved smile, looking back over shoulder
- **Voice**: none (narrated)
- **Anchor phrase**: "Mira, a small young red fox with a cream-white chest, big dark-tipped ears and a bushy white-tipped tail"
- **Character-sheet prompt**: `Soft watercolor storybook illustration, thin warm-brown ink outlines, visible paper grain, character reference sheet of Mira, a small young red fox with a cream-white chest, big dark-tipped ears and a bushy white-tipped tail, front view, 3/4 view and side view, neutral expression, plain light cream background, no text`

### CHAR-02 · Pip
- **Role**: deuteragonist, a firefly; speaks
- **Look (fixed)**: tiny firefly, round amber glowing abdomen, translucent veined wings, two big friendly dot eyes, two thin antennae
- **Expressions / poses needed**: flying (wings blurred), landed, glowing dim, glowing bright, cheering
- **Voice**: small, bright, earnest, child-like, quick but clear
- **Anchor phrase**: "Pip, a tiny firefly with a round amber glowing body, translucent wings and big friendly dot eyes"
- **Character-sheet prompt**: `Soft watercolor storybook illustration, thin warm-brown ink outlines, visible paper grain, character reference sheet of Pip, a tiny firefly with a round amber glowing body, translucent wings and big friendly dot eyes, front view, 3/4 view and side view, soft amber glow, plain light cream background, no text`

### CHAR-03 · Owl
- **Role**: brief threat that turns out harmless; silhouette only
- **Look (fixed)**: large barn owl, heart-shaped pale face, round glowing yellow eyes; always shown in silhouette against the sky
- **Expressions / poses needed**: perched silhouette with glowing eyes
- **Voice**: none (one hoot SFX)
- **Anchor phrase**: "a large barn owl in dark silhouette with a heart-shaped face and two round glowing yellow eyes"
- **Character-sheet prompt**: `Soft watercolor storybook illustration, visible paper grain, a large barn owl in dark indigo silhouette perched on a branch, heart-shaped face, two round glowing yellow eyes, plain light cream background, no text`

## 3. Locations & props
### LOC-01 · Fox den at the forest edge
- **Description**: a hollow under the roots of a huge oak; dark forest wall behind, open meadow in front; foreground grass blades, midground den opening, background tree line and darkening sky
- **Variants**: dusk (default)
- **Background prompt**: `Soft watercolor storybook illustration, thin warm-brown ink outlines, visible paper grain, muted dusk palette of indigo, teal and cream, a cosy fox den hollow under the roots of a huge oak at the edge of a dark forest, open meadow in the foreground, deep violet dusk sky, empty of characters, space on the left for a character, wide 16:9 composition, no text, no watermark`

### LOC-02 · Whispering forest path
- **Description**: narrow winding path between tall trunks; leaves and ferns; layered tree silhouettes for parallax; night
- **Variants**: night (default)
- **Background prompt**: `Soft watercolor storybook illustration, thin warm-brown ink outlines, visible paper grain, a narrow winding path through a tall dark forest at night, layered tree trunks in teal and indigo, ferns in the foreground, faint moonlight through leaves, empty of characters, wide 16:9 composition, no text, no watermark`

### LOC-03 · Riverbank
- **Description**: gentle river curving through reeds; open sky with first stars; far bank with reeds; the forest edge visible behind the viewer's left
- **Variants**: night (default)
- **Background prompt**: `Soft watercolor storybook illustration, thin warm-brown ink outlines, visible paper grain, a calm river with reeds on a starry night, river blue water reflecting stars, soft indigo sky, empty of characters, wide 16:9 composition, no text, no watermark`

### PROP-01 · Firefly swarm
- **Description**: dozens of small amber glowing dots with tiny wings, appearing at the river
- **Prompt**: `Soft watercolor storybook illustration, a loose cloud of many tiny glowing amber fireflies with translucent wings, transparent or plain dark indigo background, no text`

## 4. Screenplay
### SCENE 1 — EXT. FOX DEN AT THE FOREST EDGE — DUSK  (LOC-01)
Dusk settles over a dark forest. Warm light spills from the mouth of a den under an old oak. MIRA, a small fox, hovers at the entrance, her ears low.

NARRATOR (V.O.)
Mira the fox lived at the edge of a dark forest.

NARRATOR (V.O.)
And every night, she was afraid to leave her den.

A tiny glow drifts in and lands on the tip of her nose. PIP, a firefly. Mira crosses her eyes to look at him.

PIP
(small, hopeful)
I'm lost. Can you help me find the river?

### SCENE 2 — EXT. WHISPERING FOREST — NIGHT  (LOC-02)
Mira steps out. Her paw trembles, but Pip hovers beside her, glowing. They walk the narrow path between towering trunks.

NARRATOR (V.O.)
Mira's heart pounded, but Pip's glow was small and brave. So she stepped outside.

A deep HOOT. High on a branch, an owl's eyes flare yellow. Mira freezes. Pip glows brighter; the shadows retreat.

NARRATOR (V.O.)
When an owl hooted, Mira froze. But Pip glowed brighter, and the shadows shrank.

### SCENE 3 — EXT. RIVERBANK — NIGHT  (LOC-03)
A swarm of fireflies rises from the reeds, cheering.

PIP
(delighted)
You walked in the dark!

Mira looks back at the forest. It glows faintly with fireflies now, soft and friendly. Slow fade to black.

NARRATOR (V.O.)
Mira looked back at the forest. It didn't look so dark anymore.

## 5. Shot list
### Scene 1
| Shot | Start (s) | Dur (s) | Size / angle | Camera move | On screen | Action | Audio | Out |
|---|---|---|---|---|---|---|---|---|
| S01-SH01 | 0.0 | 5.0 | wide, eye level | slow push-in | LOC-01 | Dusk over the forest edge; warm glow from the den | A01, M1 | cut |
| S01-SH02 | 5.0 | 5.0 | medium, slightly low | static, tiny breathing drift | LOC-01, CHAR-01 | Mira at the den entrance, ears low, looking at the dark trees | A02 | cut |
| S01-SH03 | 10.0 | 6.0 | close-up | slow push-in | LOC-01, CHAR-01, CHAR-02 | Pip flies in and lands on Mira's nose; Mira crosses her eyes; Pip speaks | A03 | crossfade 0.5 |

### Scene 2
| Shot | Start (s) | Dur (s) | Size / angle | Camera move | On screen | Action | Audio | Out |
|---|---|---|---|---|---|---|---|---|
| S02-SH01 | 16.0 | 6.5 | wide, eye level | slow lateral drift right with parallax | LOC-02, CHAR-01, CHAR-02 | Mira walks hesitantly beside glowing Pip along the path | A04 | cut |
| S02-SH02 | 22.5 | 6.5 | medium | static, small startle shake at 1.0 s | LOC-02, CHAR-01, CHAR-02, CHAR-03 | Owl hoots from a branch; Mira freezes; Pip's glow brightens and the shadows pull back | A05, F1 | crossfade 0.5 |

### Scene 3
| Shot | Start (s) | Dur (s) | Size / angle | Camera move | On screen | Action | Audio | Out |
|---|---|---|---|---|---|---|---|---|
| S03-SH01 | 29.0 | 4.0 | wide | slow pull-out | LOC-03, CHAR-01, CHAR-02, PROP-01 | Fireflies rise from the reeds, cheering; Pip beside Mira | A06, F2 | cut |
| S03-SH02 | 33.0 | 6.0 | medium over-the-shoulder | slow push-in | LOC-02, CHAR-01, PROP-01 | Mira looks back at the forest, now dotted with soft amber lights; she smiles | A07 | dip to black 1.0 |

**Total runtime: 39.0 s (0:39)**

## 6. Shot visuals
### S01-SH01 · Dusk at the forest edge
- **Mode**: plate
- **Keyframe prompt**: `Soft watercolor storybook illustration, thin warm-brown ink outlines, visible paper grain, muted dusk palette of indigo, teal and cream with glowing amber accents, wide establishing view of a huge oak at the edge of a dark forest, warm amber light glowing from a den hollow under its roots, open meadow in the foreground, deep violet dusk sky, cosy and quiet, no text, no watermark`
- **Motion**: push-in from 100% to 108% scale over 5.0 s, ease-in-out; den glow pulses softly (opacity 85%→100%, 2.5 s cycle).
- **On-screen text**: none

### S01-SH02 · Mira at the den entrance
- **Mode**: plate
- **Keyframe prompt**: `Soft watercolor storybook illustration, thin warm-brown ink outlines, visible paper grain, muted dusk palette with amber accents, medium shot of Mira, a small young red fox with a cream-white chest, big dark-tipped ears and a bushy white-tipped tail, crouched at the mouth of her den with ears flat and eyes wide, looking out at a dark forest, warm light behind her, dusk, no text, no watermark`
- **Motion**: static framing; 1.5% scale "breathing" drift over 5.0 s; at 3.0 s the dark tree line in the background darkens slightly (overlay opacity 0→20%).
- **On-screen text**: none

### S01-SH03 · Pip lands on Mira's nose
- **Mode**: layered
- **Keyframe prompt**: `Soft watercolor storybook illustration, thin warm-brown ink outlines, visible paper grain, close-up of Mira, a small young red fox with a cream-white chest, big dark-tipped ears and a bushy white-tipped tail, crossing her eyes to look at Pip, a tiny firefly with a round amber glowing body, translucent wings and big friendly dot eyes, landed on the tip of her nose, soft amber glow lighting her face, dusk background, no text, no watermark`
- **Motion**: camera push-in 100%→112% over 6.0 s, ease-in-out.
- **Layers** (bottom → top):
  1. LOC-01 background, blurred 6 px (shallow depth of field), static.
  2. CHAR-01 pose "cross-eyed looking at nose", centred-left, static; gentle 1% breathing scale.
  3. CHAR-02 pose "flying" 0.0–1.5 s: enters from top-right, curving path to Mira's nose, wings flutter, ease-out; swaps to pose "landed" at 1.5 s and stays.
  4. Amber glow overlay behind CHAR-02, opacity 40%→70% from 1.5 s to 2.5 s.
- **On-screen text**: none

### S02-SH01 · Walking through the trees
- **Mode**: plate
- **Keyframe prompt**: `Soft watercolor storybook illustration, thin warm-brown ink outlines, visible paper grain, wide view of a narrow winding path through a tall dark forest at night, Mira, a small young red fox with a cream-white chest, big dark-tipped ears and a bushy white-tipped tail, walking cautiously on the path, Pip, a tiny firefly with a round amber glowing body, translucent wings and big friendly dot eyes, hovering beside her and lighting the ferns with a soft amber pool, indigo and teal palette, no text, no watermark`
- **Motion**: lateral drift right (3% of frame width) over 6.5 s; foreground ferns move 1.5× faster than the background for parallax; Pip's glow flickers gently.
- **On-screen text**: none

### S02-SH02 · The owl
- **Mode**: plate
- **Keyframe prompt**: `Soft watercolor storybook illustration, thin warm-brown ink outlines, visible paper grain, medium shot in a night forest, a large barn owl in dark silhouette with a heart-shaped face and two round glowing yellow eyes on a high branch, below it Mira, a small young red fox with a cream-white chest, big dark-tipped ears and a bushy white-tipped tail, frozen with ears flat, and Pip, a tiny firefly with a round amber glowing body, translucent wings and big friendly dot eyes, glowing brightly beside her so the surrounding shadows pull back, indigo and teal palette with amber glow, no text, no watermark`
- **Motion**: static framing; startle shake (4 px, 0.4 s) at 1.0 s on the HOOT; from 3.0 s to 5.0 s amber glow overlay grows from 30% to 80% opacity and the dark vignette shrinks.
- **On-screen text**: none

### S03-SH01 · Fireflies at the river
- **Mode**: plate
- **Keyframe prompt**: `Soft watercolor storybook illustration, thin warm-brown ink outlines, visible paper grain, wide view of a calm riverbank at night with reeds and a starry indigo sky, Mira, a small young red fox with a cream-white chest, big dark-tipped ears and a bushy white-tipped tail, standing at the water's edge with Pip, a tiny firefly with a round amber glowing body, translucent wings and big friendly dot eyes, hovering beside her, a cloud of many glowing amber fireflies rising from the reeds, joyful mood, no text, no watermark`
- **Motion**: pull-out 108%→100% over 4.0 s; amber particle layer drifts upward (slow, random sway); stars twinkle subtly.
- **On-screen text**: none

### S03-SH02 · Looking back
- **Mode**: plate
- **Keyframe prompt**: `Soft watercolor storybook illustration, thin warm-brown ink outlines, visible paper grain, over-the-shoulder view of Mira, a small young red fox with a cream-white chest, big dark-tipped ears and a bushy white-tipped tail, seen from behind-left, looking back with a soft smile at a night forest now dotted with many tiny warm amber firefly lights, calm teal and indigo palette, gentle and hopeful, no text, no watermark`
- **Motion**: push-in 100%→106% over 6.0 s; fireflies in the forest twinkle (random opacity 60–100%); dip to black from 5.0 s to 6.0 s.
- **On-screen text**: none

## 7. Audio script
### 7.1 Spoken lines
| Line | Shot | Type | Speaker | Text | Delivery |
|---|---|---|---|---|---|
| A01 | S01-SH01 | VO | NARRATOR | Mira the fox lived at the edge of a dark forest. | warm, unhurried, storyteller |
| A02 | S01-SH02 | VO | NARRATOR | And every night, she was afraid to leave her den. | slightly hushed |
| A03 | S01-SH03 | DIALOGUE | PIP | I'm lost. Can you help me find the river? | small, hopeful, quick |
| A04 | S02-SH01 | VO | NARRATOR | Mira's heart pounded, but Pip's glow was small and brave. So she stepped outside. | tender, with a lift on "brave" |
| A05 | S02-SH02 | VO | NARRATOR | When an owl hooted, Mira froze. But Pip glowed brighter, and the shadows shrank. | tense, then reassuring |
| A06 | S03-SH01 | DIALOGUE | PIP | You walked in the dark! | delighted, proud |
| A07 | S03-SH02 | VO | NARRATOR | Mira looked back at the forest. It didn't look so dark anymore. | calm, soft, final |

### 7.2 Music & sound
| Cue | Shots | Type | Description |
|---|---|---|---|
| M1 | S01-SH01 → S03-SH02 | music | gentle solo harp at 70 bpm, adds soft strings from S02-SH01, a warm swell at S03-SH01, fades out over the last 3 s |
| F1 | S02-SH02 | sfx | deep owl hoot at +1.0 s, then quiet night ambience |
| F2 | S03-SH01 | sfx | tiny cheering chimes from the firefly swarm at +0.3 s |
