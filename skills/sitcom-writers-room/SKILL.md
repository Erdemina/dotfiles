---
name: sitcom-writers-room
description: Use before writing any sitcom, drama series, or multi-episode narrative content — BEFORE running /studio-brief for series projects. Builds a reusable series bible using American sitcom writers' room methodology (four-layer characters, symbolic objects, offscreen characters, time anchors, company lore, character pairings, runner jokes, series mystery). Outputs series-bible.md at the project root. Complements the kling-studio 8-phase ad production pipeline with a Phase 0 for series work.
---

# Sitcom Writers' Room

## When to use

Use this skill **before** `/studio-brief` when:

- You're creating a **series** (≥3 episodes) rather than a one-off video
- You have **fixed protagonists** that will recur across episodes
- You want **cross-episode callbacks / Easter eggs** baked in from day one
- You need the world (company / location / industry / era) to stay **consistent across writers** (including future sessions of yourself)

**Skip** this skill for single-ad, one-off marketing videos, or reactive content where continuity doesn't matter. For those, go straight to `/studio-brief`.

## Output

A single file written to the project root: **`series-bible.md`**

This becomes the authoritative source-of-truth for all subsequent `/studio-brief`, `/studio-concept`, `/studio-script` phases — **per-episode** briefs will reference back to this bible for character / setting / callback consistency.

## Pipeline position

```
Phase 0: sitcom-writers-room  →  series-bible.md   (once per series)
                     ↓
Phase 1: /studio-brief        →  brief.yaml        (per episode)
Phase 2: /studio-concept      →  concept.md        (per episode; often skipped if bible covers it)
Phase 3: /studio-script       →  narrative.md      (per episode)
Phase 4: /studio-treatment    →  treatment.yaml
Phase 5: /studio-storyboard   →  shotlist.yaml
Phase 6: /studio-preproduction
Phase 7: /studio-production
Phase 8: /studio-review
```

## Prerequisites

Before invoking this skill, the user should already have:

- A rough premise ("a sitcom about X set in Y")
- Number of episodes (usually 6–13)
- Target duration per episode
- Target language and audience

If any of these are missing, run `superpowers:brainstorming` first.

## Workflow

The skill walks through **8 steps**, each producing one section of `series-bible.md`. At each step, read the corresponding reference doc to get the methodology; the skill then asks the user for their decisions and writes the section.

### Step 1 — Confirm series fundamentals

Confirm with user (or read from existing brief if any):
- Genre (sitcom / workplace drama / family drama / absurdist / ...)
- Episode count, duration, language, aspect ratio
- Target audience (one sentence)
- Tone keywords (e.g. "Silicon Valley satire × Broke Girls joke density")

Write these into `series-bible.md` § 1.

### Step 2 — Build the World Bible

Reference: [company-lore.md](company-lore.md) + [time-anchors.md](time-anchors.md)

Collaborate with user on:
- **Physical setting** (company name / location / industry / size / history)
- **Era anchors** (what specific year? what tech hype / economic reality / slang should anchor the show?)
- **Company history beats** (3–5 past events that carry forward as running gags or emotional fuel)

Write § 2 `World Bible` and § 3 `Era Anchors`.

### Step 3 — Four-layer character profiles

Reference: [four-layer-character.md](four-layer-character.md)

For each main character (usually 3–6), fill in:
- **Want** (what they pursue on the surface)
- **Need** (what they actually need but don't know)
- **Wound** (an earlier event that explains why they are this way)
- **Lie** (what they believe that is false)

Use `templates/character-sheet.md` for each protagonist. Supporting characters can have a lighter version (Lie + Wound at minimum).

Write § 4 `Character Profiles`.

### Step 4 — Symbolic objects

Reference: [symbolic-objects.md](symbolic-objects.md)

For each main character, assign **3 symbolic objects** that visually externalize who they are (the "Walter White's pants" principle). Supporting characters get at least 2.

These objects must be:
- **Visually distinctive** (Kling / any image model can render them reliably)
- **Plot-relevant** (appear across multiple episodes, not just decoration)
- **Character-rooted** (only this person would have this thing)

Write § 5 `Symbolic Objects`.

### Step 5 — Character pairings (chemistry map)

Reference: [character-pairings.md](character-pairings.md)

Not every character should talk to every other character equally. Define 4–8 **chemistry pairs** and their dynamic (e.g. "antagonism + dependency", "silent understanding", "generational gap"). Each episode should activate 2–3 pairs to keep the cast-energy balanced.

Write § 6 `Chemistry Pairs`.

### Step 6 — Offscreen characters

Reference: [offscreen-characters.md](offscreen-characters.md)

Define 2–5 **never-seen characters** who are referenced repeatedly but never appear on screen. These give cheap world expansion and recurring comedic echoes (the Seinfeld "Newman!" principle).

Write § 7 `Offscreen Characters`.

### Step 7 — Runner jokes per episode

Reference: [runner-jokes.md](runner-jokes.md)

For **each episode** (if you have titles already) or as a reusable catalog (if you don't), design one **runner joke**: a small recurring beat that appears 3 times within a single episode, escalating each time. This is distinct from series-long callbacks.

Use `templates/episode-runner-card.md` per episode.

Write § 8 `Per-Episode Runner Jokes`.

### Step 8 — Series mystery (optional)

Reference: [series-mystery.md](series-mystery.md)

Decide if the series carries one slow-burn mystery that resolves in the finale (a "Seinfeld's Newman" scaled up, or a single-thread version of *Lost*). Design:
- The seed (planted in episode 1)
- The weekly presence (subtle, ambient)
- The reveal (finale or penultimate episode)
- The downgrade path (if pilot test fails, can the mystery be silently dropped?)

Write § 9 `Series Mystery`.

### Final — Assemble and save

Use `templates/series-bible.md` as skeleton. Concatenate § 1–9. Save to **`<project_root>/series-bible.md`**.

Show the user the final file. Confirm completion.

If `projects/<name>/brief.yaml` does not yet exist → suggest `/studio-brief` as next step.

## Quality bar

A good series bible is:

- **Specific**, not generic. "Set in a Chinese factory" is bad. "Set in 建民家具, a 200-person panel-furniture OEM in 嘉善县 西塘镇 industrial park, 2026 spring, export orders down 18% YoY" is good.
- **Actionable**. Each section must be something a future script writer can directly translate into dialogue or camera blocking. If it's pure vibe, rewrite it.
- **Cross-referenced**. § 4 characters should mention § 5 objects. § 7 runner jokes should hook into § 8 mystery if applicable. The bible is a graph, not a list.
- **Opinionated**. Sitcoms live or die by authorial voice. A neutral bible produces a bland show. The user's strong opinions must show through.

## Red flags (rewrite if you see these)

- Characters without a Wound → they will read as archetypes, not people
- Symbolic objects without plot use → cut them, they're decoration
- Era anchors that could apply to any year (e.g. "uses WeChat") → need to be 2026-specific or they add no value
- Runner jokes without escalation (same joke 3 times unchanged) → needs to **raise** each repetition
- Mystery with no downgrade path → risks locking the finale into a bad promise

## References

- `four-layer-character.md` — Pixar/Sorkin/Harmon four-layer structure
- `symbolic-objects.md` — Vince Gilligan "Walter White's pants" principle
- `offscreen-characters.md` — Seinfeld "Newman!" principle
- `time-anchors.md` — Silicon Valley era-specificity
- `company-lore.md` — Workplace sitcom historical beats
- `character-pairings.md` — The Office / Parks & Rec chemistry maps
- `runner-jokes.md` — Single-episode recurring gags
- `series-mystery.md` — Lost / Seinfeld-scale slow burns

## Templates

- `templates/series-bible.md` — final output skeleton
- `templates/character-sheet.md` — per-character fill-in
- `templates/episode-runner-card.md` — per-episode runner joke card

## Examples

- `examples/parks-rec-breakdown.md` — Parks & Recreation reverse-engineered through this methodology
- `examples/dto-breakdown.md` — 《数字化转型办》 Chinese workplace sitcom, real-world application

## Credits

Methodology drawn from:

- Dan Harmon's Story Circle (derived from Joseph Campbell)
- Pixar's 22 Story Rules (Emma Coats)
- The Office (US) writers' room interviews (Greg Daniels, Mike Schur)
- Parks and Recreation writers' room (Mike Schur, Michael Schur's DVD commentaries)
- Silicon Valley (HBO) era-anchor work (Mike Judge / Alec Berg)
- Seinfeld's "Newman!" technique (Jerry Seinfeld / Larry David)
- Vince Gilligan on *Breaking Bad* visual externalization ("pants in the desert")
