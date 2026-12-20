# Example — 《数字化转型办》(DTO) real-world application

> A new Chinese workplace sitcom in production (2026), built from scratch using this methodology. 8 episodes × 1-3 min each, Silicon Valley satire × 破产姐妹 joke density. Follow along as the same project's spec went from "vague outline" to "shootable bible" through the 8 layers.

## 1. Series Fundamentals

| Field | Value |
|-------|-------|
| Genre | 室内职场讽刺喜剧 (workplace satire sitcom) |
| Episodes | 8 (pilot EP01, then batch EP02-08) |
| Duration | 1-3 min per episode (flexible, joke density priority) |
| Language | Chinese (with regional accents) |
| Aspect ratio | 16:9 |
| Target audience | IT workers, digitalization consultants, traditional-industry IT departments |
| Tone | 硅谷式讽刺 × 破产姐妹式包袱密度 — every line is spiked, characters roast each other constantly, industry satire is the bedrock |
| Core premise | A traditional Chinese furniture factory boss, inspired by a 30-second 抖音 video, sets up a "Digital Transformation Office" staffed with three mismatched personalities in a repurposed storage room, budget zero. |

## 2. World Bible

| Field | Value |
|-------|-------|
| Company | 建民家具 (Jianmin Furniture — named after the boss, a nod to family-business authoritarianism) |
| Location | 浙江嘉兴嘉善县西塘镇 industrial park |
| Industry | 板式家具 OEM + 自有品牌内销 (panel furniture contract manufacturing + domestic brand) |
| Size | 200 staff (150 factory / 50 office) |
| Founded | 1998 by 王建民 + his brother 王建国 |
| Year-in-universe | 2026 spring |
| Current crisis | 2025 H2: exports -18% YoY, domestic e-commerce compresses margins, inventory piling up. **This is why the show happens now.** |

## 3. Era Anchors (2026 spring China workplace)

### Tech
- DeepSeek-V4 / 豆包智能体 / Cursor / Codex CLI
- 飞书多维表格 / 钉钉 AI 搜索 / 企微 AI 助手
- "Agent 一键搞掂" rhetoric
- Veo 3 / Kling / 即梦 video gen hype

### Industry reality
- 板式家具出口 -18% YoY (2025 H2)
- 美国 2025 Q4 加征关税
- 欧盟 CBAM 碳关税申报表
- 温州老板跑路新闻 (王总 obsessively forwards to管理群)
- TikTok 小店 / 独立站 / 跨境直播 hype

### Slang / rhetoric (王总's 抖音 vocabulary)
- "反内卷" / "全域经营" / "人效比" / "一号位 AI" / "降本增效"
- "90% 的老板都不知道" (抖音 hook 模板)
- "再不转型就完蛋"

### Specific visual memes
- 王总's 抖音 feed cover: bald big-shot + "90% 的老板都不知道"
- 小何's desktop: Cursor icon next to Codex CLI
- 阿莉's WeChat Moments: "全域经营" 小红书 repost
- HR 小王's desk: pirated copy of *人效比 × AI 管理*

## 4. Character Profiles

### 王总 (王建民) — Boss

- **Origin**: 嘉善本地 / 江浙普通话 (long "阿是" "侬晓得伐")
- **Want**: use AI to cut headcount and cost immediately
- **Need**: admit the company is aging, he can't personally control everything anymore, needs succession
- **Wound**: 1998 he and brother 王建国 started the factory together; 2001 王建国's side collapsed and he disappeared. Every "catch up or die" reflex is downstream of this.
- **Lie**: "我的直觉比数据准"
- **Symbolic objects**: (1) 磨砂金属保温杯 "茶" 字贴纸, (2) 老式翻盖备用机 ("怕黑客"), (3) 墙上 1998 年开业合照 (with the vanished brother)

### 老周 (周国栋) — IT Director

- **Origin**: 湖北武汉 / 武汉腔普通话 ("搞么斯" "蛮好")
- **Want**: finish the PPT, stay安稳 to retirement
- **Need**: do one thing that actually works
- **Wound**: 2015 at 前东家 he led a failed ERP rollout; was demoted and transferred. Hasn't truly tried since.
- **Lie**: "排期 = 做事"
- **Symbolic objects**: (1) 激光笔 (projector always broken), (2) drawer stash of 2015 前东家 badge, (3) 裤腰 U 盘串 (5 USBs, doesn't remember which has what)

### 小何 (何明远) — Full-stack Engineer

- **Origin**: 辽宁沈阳 / 东北腔普通话 (deadpan delivery of "这需求整的不明白")
- **Want**: to be left alone to write code
- **Need**: to be truly understood, once
- **Wound**: college hackathon, teammates stole credit for his solo overnight build. Since then: "代码就是文档, 看不懂是读的人的问题."
- **Lie**: "懂技术的只有我"
- **Symbolic objects**: (1) 手冲咖啡 full setup (V60 + 分享壶 + 磨豆机), (2) HHKB 机械键盘 (two — home + office), (3) 贴满"NO"大贴纸的笔记本

### 阿莉 (陈丽萍) — Implementation Consultant

- **Origin**: 四川成都 / 川普 ("要得嘛" "巴适得很")
- **Want**: deliver real results, prove her career pivot worked
- **Need**: allow herself to fail
- **Wound**: 前东家 sold 保健品, got sued, collapsed. She was the one salesperson who didn't get severance. Now she uses hyperproductivity to outrun the panic.
- **Lie**: "只要沟通到位一切都能成"
- **Symbolic objects**: (1) 贴满彩色便签的笔记本, (2) 快死的绿植 (runner joke EP04), (3) "GIRL BOSE" misspelled mug

### Supporting cast (lighter format)

| Name | Role | Origin | Lie | Key symbolic object |
|------|------|--------|-----|--------------------|
| 张姐 (张丽华) | 财务经理, 48 | 上海 | "公司所有的钱都要经过我" | 纸质凭证 + 计算器 |
| 老李 (李大勇) | 销售总监, 42 | 山东青岛 | "关系才是生产力" | 碎屏手机 |
| 刘师傅 (刘德胜) | 仓库主管, 52 | 河南开封 | "我这本子比任何系统都准" | 牛皮纸账本 |
| HR 小王 (王梦琪) | 人事, 26 | (none, 学院派) | "流程和表格能解决一切" | 空文件架 |
| 王总侄子 (王小宝) | 实习生→正式入职, 22 | 嘉善 (抖音腔) | "我大学学的就是这个" | AirPods (runner EP03) |
| 供应商 赵总 (赵明亮) | 小 IT 公司 CEO, 38 | 福建晋江 | "我们是全栈公司" | 两部手机 (runner EP07) |

## 5. Symbolic Objects Matrix

| Character | Object 1 | Object 2 | Object 3 |
|-----------|----------|----------|----------|
| 王总 | 保温杯 | 老式翻盖备用机 | 1998 开业合照 |
| 老周 | 激光笔 | 2015 前东家工牌 | 裤腰 U 盘串 |
| 小何 | 手冲咖啡套 | HHKB 键盘 | "NO" 贴纸笔记本 |
| 阿莉 | 彩色便签笔记本 | 快死的绿植 | GIRL BOSE 错拼马克杯 |
| 张姐 | 纸质凭证堆 | 老花镜链子 | 计算器 |
| 老李 | 碎屏手机 | 不系扣子的衬衫 | 保温杯 (撞款但便宜) |
| 刘师傅 | 牛皮纸账本 | 手指蓝色印记 | "先进工作者 2008" 别针 |
| HR 小王 | 空文件架 | 全新笔记本 | 一排完美便签 |
| 王总侄子 | 潮牌 T 恤 | AirPods | 空白简历 |
| 供应商 赵总 | 旧袖口西装 | 两部手机 | 6 张本人不同角度照片的团队介绍 |

## 6. Chemistry Pairs

| Pair | Dynamic | Signature beat |
|------|---------|----------------|
| 小何 × 阿莉 | Tech × business antagonism + dependency | 她接技术锅, 他吐槽她的承诺 |
| 老周 × 王总 | 上下级默契装傻 | 互相看穿但维持"在做事"的表演 |
| 小何 × 王总侄子 | 真技术 × 假技术 | 唯一敢怼侄子的人 |
| 张姐 × 阿莉 | "两个女主角"冷战 | 张姐用流程压, 阿莉用沟通绕 |
| 刘师傅 × 小何 | 本子 × 代码, 不对付但互相尊重 | 两个真懂系统的人 |
| 老李 × HR 小王 | 老油条 × 职场新人 | 老李是唯一不填问卷的人, 小王越挫越勇 |

### Per-episode activation

| EP | Pairs activated | Pairs rested |
|----|-----------------|--------------|
| 01 | 老周×王总, 小何×阿莉 | (setup episode, most pairs just introduced) |
| 02 | 小何×阿莉, 刘师傅×小何 | 老李×小王 (referenced not staged) |
| 03 | 小何×侄子, 老周×王总 | 张姐×阿莉 |
| 04 | 小何×阿莉, 张姐×阿莉, 刘师傅×小何 | 老周×王总 |
| 05 | 小何×阿莉, 老周×王总 | 其他 |
| 06 | 老周×王总, 小何×阿莉 | 其他 |
| 07 | 小何×阿莉 (+ 赵总 供应商) | 其他 |
| 08 | all pairs gently touched for finale | — |

## 7. Offscreen Characters

| Name | Relation | Trait | Mention cadence | Never-show policy |
|------|----------|-------|-----------------|-------------------|
| 王建国 | 王总's brother, 1998 cofounder, 2001 disappeared | "我哥当年就是没跟上" | ~every episode | Tied to series mystery — may reveal in EP08 |
| 浙江陈总 | 王总's 抖音 idol | Referenced as "人家陈总都…" | Every episode | Strict (EP05: 小何 reveals the guy's company actually went bankrupt 2024) |
| 前任小陈 | previous IT before 小何 | "Crashed the server three times and fled" (actually: was squeezed out by 张姐) | ~3 episodes | Strict |
| 小何前女友 | Ex who came from 沈阳 and left | Never named, only in blurred-edge photos | ~2 episodes | Strict (face never shown) |

## 8. Per-Episode Runner Jokes

| EP | Runner | Owned by | Three beats |
|----|--------|----------|-------------|
| 01 | 老周的激光笔 | 老周 | S02 projector off → S07 empty whiteboard → S10 flickering wall |
| 02 | 刘师傅的账本 | 刘师傅 | 阿莉 tests → 老李 tests → 小何 tests → "那天放假" |
| 03 | 侄子的 AirPods | 王总侄子 | 王总 thinks he's listening → 阿莉 thinks he agreed → 小何 pulls one out: 稻香 is playing |
| 04 | 阿莉的绿植 | 阿莉 | waters normal → sticks fallen leaf back in → waters anyway, near-dead |
| 05 | AI 的正反馈 | (AI prop) | 小何 asks bug → 阿莉 asks client → 刘师傅 asks inventory → 老李 asks lunch — AI flatters each |
| 06 | 小何换键盘 | 小何 | HHKB → Keychron → blue switch (aggressive clicking as his only protest) |
| 07 | 赵总的第二部手机 | 赵总 | one call → three calls → turns off phone |
| 08 | 门牌升级 | (building) | 转型办 → 转型中心 → post-finale Wi-Fi password sticker |

## 9. Series Mystery

| Field | Value |
|-------|-------|
| Question | Who is 保安老陈? |
| Seed episode | EP01 — the only returned questionnaire (of 3%) is his: "食堂能不能加个菜" |
| Seed method | Comedy beat (food complaint) that incidentally plants a name |
| Weekly presence | Background silhouette — corridor / monitor feed / doorway; never face-on, never speaks |
| Escalation episodes | EP06-07 — 王总 notices him twice, looks away unsettled |
| Reveal episode | EP08 |
| Reveal mechanism | 王总 reviews 1998 photo after year-end report; the silhouette matches 老陈's gait; cut to 老陈 looking up; he is 王建国 (the brother) |
| Emotional payoff | 王总's Wound ("catch up or die") now has a face; the brother has been in the building all along |
| Downgrade path | If pilot test rejects mystery, drop EP08 reveal silently — 老陈 remains background guard, show still reads as pure workplace satire |

## 10. Series Callbacks

| Element | First seen | Callback pattern |
|---------|-----------|------------------|
| Number **47** | EP02 (47 页需求文档) | EP07 (47 个变更点) — also: 1998 工位 47 号, 央视录像 47 分钟, 疫情封厂 47 天 |
| 白板笔没墨 | EP01 | EP04 稳步推进 字迹若隐若现 — the same pen throughout |
| 回收率下降 | EP01 问卷 3% | EP04 培训邮件 2% → EP08 满意度调查 0% |
| 王总侄子 | EP03 (recommends system remotely) | EP08 (formally joins — closes the loop) |
| 老周 PPT 错字 | EP01 "数子化" | EP08 年终 60 页 PPT — may still contain it |
| 刘师傅的本子 | EP02 (recites 5-year-old records) | EP04 (corrects system by drawing X on screen with a pen — tells who stole an item by smell) |
| 张姐的自我审批 | EP02 ("包括我自己的") | EP04 "我在心里同意了" |
| 小何的 near-smile | EP04 (watches chaos while holding coffee) | Recurring — his rare happy moments are always others' failures |
| 阿莉的绿植 | EP01 (healthy) | Every EP slightly more dead; EP08 only one leaf left, still alive |
| 保安老陈 | EP01 (only returned questionnaire) | EP02-07 background → EP08 reveal |

## 11. Constraints

- Kling Omni multi_shot ≤ 15s per batch; per-episode is 4-12 batches
- Fixed scenes (3 core): 转型办 (storage room) / 王总办公室 / 公司开放办公区
- Fixed characters (4 mains + 7 recurring) all must register as Kling elements
- `sound: on` native output, no post
- 16:9 landscape
- **STRICT no-brand-placement**: no real products, no real UIs, no real logos in dialogue, props, or screens

## Takeaways applied

- **王总 vs 老周** isn't just boss/employee — it's two mutually-reinforcing Lies (intuition vs process) that produce comedy of mutual enablement
- **Four different regional accents** in four leads does more for character distinction than 100 lines of dialogue
- **47** as numeric talisman gives the series a cheap callback engine with zero narrative cost
- **The dying plant** is both a symbolic object AND an in-episode runner AND a cross-episode visual degradation — three layers of use from one cheap prop
- **Mystery (保安老陈)** is **optional with downgrade path** — exactly the `series-mystery.md` principle of not locking the finale into a promise

---

*This breakdown is the DTO project's own spec, abbreviated. Full source: the production repo at `projects/dto/spec.md` + `projects/dto/brief.yaml`.*
