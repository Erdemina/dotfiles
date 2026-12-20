# Company Lore

> A workplace sitcom needs a past. Invent five events from the company's history before you write any scripts.

## The principle

*The Office* implies decades of Dunder Mifflin history — mergers, old branch managers, company picnics gone wrong — even though most of it never appears on screen. *Parks & Rec* has the founding of Pawnee, the great raccoon infestation of 1979, the time the mayor's kid got fused to a vending machine. *Abbott Elementary* has "the year the boiler exploded."

This history is **not backstory to reveal** — it's ambient fuel. It lets characters reference things casually, gives the set visual anchors, justifies "we've always done it this way" jokes, and lets the audience feel a world that precedes the show.

## The rule

**Before writing episode 1, invent 5 past events in the company/setting's history.** Each must:

1. Have a specific year
2. Have specific aftermath (a rule, a grudge, a visual remnant)
3. Be mentioned at least once in the series without being a whole plot
4. Be provably the reason for some present-day behavior

## Structure of a good company event

```
Year:
Event (1 sentence, specific):
Key figures involved:
Aftermath rules (why it matters today):
Visual remnant (what you can put on set):
Which character carries the trauma/nostalgia:
First mention (which episode, what context):
```

## Examples

### Dunder Mifflin (*The Office*, implied)
- 1949: Company founded by Robert Dunder and Robert Mifflin
- Aftermath: "Dunder Mifflin" is an absurd name because it's two cofounders' surnames, which is the root of the company's small-town-midwest vibe
- Visual remnant: the old sign in the office
- Why it matters: Michael references the history with earnest pride

### Pawnee Parks & Rec (*Parks & Rec*)
- 1817: Pawnee founded as "first in friendship, fourth in obesity"
- 1977: The raccoon population exceeded the human population
- 1993: The parks budget was cut by 90% (set up permanent resource scarcity for the show)
- Visual remnant: every wall has a mural of some horrifying founder quote
- Why it matters: Leslie's "I love this town" stance is constantly undercut by what Pawnee actually is

### Vandelay Industries (*Seinfeld*, never-real fictional company)
- 1993: George invents it as a fake employer for unemployment
- 1994: Kramer accidentally takes a call for it
- Aftermath: recurring reference for ~4 seasons, every new lie routes through Vandelay
- Counter-example of company lore: *the company never existed*, but the LORE around it did, and was more useful than any real company would have been.

### 《数字化转型办》建民家具 (see `examples/dto-breakdown.md` for full version)

| Year | Event | Aftermath |
|---|---|---|
| 1998 | 王建民 + 哥哥 王建国 在西塘起步 | 1998 开业合照挂在王总办公室墙上 |
| 2001 | 王建国的厂破产, 人从此消失 | 王总每次焦虑都念叨"我哥当年就是没跟上" |
| 2003 | 老厂房失火 | 会议室北墙留一条裂缝, 王总不让修 — "这是咱厂的精神"; 办公区禁止 Wi-Fi 热水壶 |
| 2015 | 前东家一次 ERP 上线失败 (老周主导) | 老周从此再不敢真的推动事情, 抽屉里还留着 2015 工牌 |
| 2019 | 央视"数字化标杆"专访 20 分钟 → 剪成 47 分钟 | 王总每次开会都放这段录像, 47 数字系列埋点由此开始 |
| 2022 | 疫情封厂 47 天 | "47" 数字巩固为 series 彩蛋 (47 页需求文档 / 47 个变更点 / 1998 工位 47 号) |

5-6 events is the sweet spot. 10+ overloads.

## How events feed stories

Each event should be usable in **≥ 2 ways**:

### As a rule
"We don't use Wi-Fi kettles in the office" — nobody ever asks why, until one episode has a visiting character plugging one in and 王总 has a visceral reaction.

### As a grudge or fear
"Never trust an IT vendor named Chen after the Chen incident" — 张姐 carries this one; any future vendor discussion routes through her Chen-based suspicion.

### As a visual
The wall crack. The 1998 photo. The 47-minute video. Put it on screen in episode 1 without explanation; reveal meaning by episode 6.

### As a running number
The number 47 in DTO. The "seven-layer dip" count in various sitcoms. One numeric talisman planted in the lore is a cheap, reliable callback engine.

### As a person (usually offscreen)
Events create offscreen characters (see `offscreen-characters.md`). "小陈" exists only because the 2015 ERP event needed a scapegoat.

## Writing events specifically

**Bad**: "The company had a bad year in 2015."
**Good**: "In 2015 前东家 tried to launch SAP. 老周 was chosen to lead it because he was 'reliable.' Three months in, the sales team revolted because the new system required them to log every call. Project cancelled, 老周 demoted. His 2015 badge is still in his drawer."

The specificity compounds: the year, the vendor (SAP — time anchor), the failure mode (sales revolt, which mirrors current 老李 behavior), the physical artifact (the badge).

## When company lore is wrong

You shouldn't randomly generate events. Each event should:

- Explain one present-day character behavior (老周's caution, 张姐's审批 mania, 王总's fear)
- Connect to a symbolic object (the photo, the badge, the wall crack)
- Match the world bible's time anchors (if set in 2026, events should match 2026 implications)
- Be mentionable in a throwaway line — no event should require expository flashbacks to establish

## Anti-patterns

### ❌ Events with no aftermath
"In 2010 we moved offices." OK — so what? If the event doesn't shape current behavior, cut it.

### ❌ Too many events
If you invent 15 events, the audience can't track them and no single one accrues weight. 5 is good, 8 is max.

### ❌ Events that require flashback episodes
If the only way to tell the story of the event is via a flashback episode, cut it. Good company lore is referenced obliquely, never fully staged.

### ❌ Events that contradict the time anchors
If your show is set in 2026 spring and an event happened "last year" — that's 2025. Don't let the math fail. Keep a dated timeline.

## Checklist

- [ ] 5-8 events, each with a specific year
- [ ] Each event has a concrete aftermath (rule / grudge / visual remnant)
- [ ] At least 2 events tie to symbolic objects
- [ ] At least 1 event creates an offscreen character
- [ ] One numeric talisman planted for series callbacks
- [ ] No event requires a flashback episode to land
