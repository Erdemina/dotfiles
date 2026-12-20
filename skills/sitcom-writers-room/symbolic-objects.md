# Symbolic Objects

> "Walter White's pants" — let visual objects do character work.

## The principle

Vince Gilligan on the *Breaking Bad* pilot's pants-in-the-desert shot: *"I wanted an image that said 'this is a man who has lost everything and is willing to drop his pants for it.'"* One shot of a pair of khakis, no dialogue, does more character work than a page of monologue.

Good sitcoms apply this at a smaller scale: each character has **three visual objects** that only belong to them. When you cut to the object, the audience knows who the scene is about before the character enters frame.

## Criteria for a symbolic object

Before adding an object, check all four:

1. **Visually distinctive** — can a viewer identify the owner from just the object? If the object is "a laptop" it fails. If it's "a laptop covered in stickers with one giant 'NO' sticker in the middle" it passes.
2. **Plot-relevant across episodes** — appears in 3+ episodes, not just scenery. If it's decoration, cut it.
3. **Character-rooted** — only this person would have this thing. It reveals their Lie, Wound, or Want (see `four-layer-character.md`).
4. **Renderable** — generative image models (Kling / Midjourney / DALL·E) need to be able to draw it reliably without a 200-word prompt. Weird shapes and specific text hurt; distinctive silhouettes and color help.

## Three-object rule

**Assign each main character exactly 3 symbolic objects.** More than 3 dilutes — the audience can't track 5 things per person. Fewer than 3 makes the character visually thin.

Supporting characters: 2 objects is fine.

## Examples

### Breaking Bad (Walter White)
1. Pork pie hat (Heisenberg alter ego)
2. Khaki pants (lost-everything moment)
3. Blue crystal (his product / his ego externalized)

### The Office (Michael Scott)
1. "World's Best Boss" mug (his Lie externalized)
2. Dundie trophy (approval-seeking)
3. The wall of Jim-pranks evidence — actually no, that's Dwight's. *Michael's third: his company car he keeps getting into fender benders with — every dent is a plot-relevant callback.*

### Parks & Rec (Leslie Knope)
1. The binder (her "process fixes everything" Lie)
2. Waffles (her secret softness — the thing she loves more than work)
3. Pawnee skyline watercolor above her desk (her Want)

### 《数字化转型办》EP01-08
- **老周**: 激光笔 / 前东家工牌 / 裤腰 U 盘串
- **小何**: 手冲咖啡全套 / HHKB 键盘 / "NO" 大贴纸笔记本
- **阿莉**: 彩色便签笔记本 / 快死的绿植 / "GIRL BOSE" 错拼马克杯
- **王总**: 金属保温杯 / 老式翻盖备用机 / 1998 开业合照

Notice: each object can be named in 5 words and visualized instantly.

## How to design symbolic objects

### Method 1 — Externalize the Lie

Take the character's Lie from `four-layer-character.md`. Ask: what would they **buy or carry** that confirms this Lie to themselves?

- Lie: "I am everyone's best friend" → **"World's Best Boss" mug** (Michael)
- Lie: "I'm still in the game" → **2015 前东家工牌 in the drawer** (老周)
- Lie: "We're a full-stack company" → **two phones** (DTO 供应商老板 — one for him, one for his fictional 技术总监)

### Method 2 — Externalize the Wound

Take the Wound. Find an object that **silently testifies** to it.

- Wound: brother's factory collapsed in 2001 → **1998 开业合照 on the wall** (王总)
- Wound: cheated out of credit in a college hackathon → **mechanical keyboard is the one he built himself back then; it sits between him and anyone who approaches** (小何)

### Method 3 — Character tic objects

A visual manifestation of a recurring habit — not an emotional artifact, just a thing they hold/drink/wear every time.

- 保温杯 (王总 is always holding it)
- V60 dripper (小何 is always brewing)
- 贴满便签的笔记本 (阿莉 is always writing in it)

Usually one of the three objects should be a tic object — it gives the character a physical "business" in every scene.

## Episode use

### Introduction episode (ep 1)
- Each character visually associated with their 3 objects in their **first scene**. Establish the link.

### Middle episodes
- Reference objects casually (in the background, in someone's hand)
- Let objects physically interact with plot — e.g. 保温杯 leaves a coffee ring on a contract

### Escalation
- Change the object's state as a silent story beat:
  - EP01: 阿莉's plant is alive
  - EP04: 阿莉's plant has one leaf fallen — she sticks it back in
  - EP08: only one leaf left — still alive

### Callback
- When a character goes through a change, the audience notices when an object appears **different**:
  - 小何 switches to an aggressive blue keyboard in EP06 when the team betrays his tech judgment — without dialogue, the audience knows he's angry

## Anti-patterns

### ❌ Too many objects
If every character has 5+ objects, the visual field gets muddy and no single object accrues meaning. Three is the cap.

### ❌ Generic status signifiers
"Expensive watch" or "designer bag" is not symbolic. What's the **specific** watch and why would only **this** person own it? A Seiko 5 inherited from a father, or a Garmin for a character who claims to run marathons but doesn't — those are symbolic.

### ❌ Object requires dialogue to explain
If the audience needs a line of dialogue to understand why the object matters, it's failed. The object should communicate on its own after 1-2 episodes of establishment.

### ❌ Object can't be rendered
Don't pick an object that requires specific brand design or tiny readable text — generative image models will mangle it. Pick silhouettes and colors.

## Checklist before locking objects

For each object, answer:

- [ ] Can I describe it in ≤ 10 words?
- [ ] Does it externalize this character's Lie, Wound, or Want?
- [ ] Would nobody else on the show plausibly own it?
- [ ] Will it appear in ≥ 3 episodes with non-decorative function?
- [ ] Can a generative image model render it without a paragraph-long prompt?

If any answer is no, pick a different object.
