---
name: wechat-article-studio
description: "公众号单篇选题、写作、改稿、审稿、标题摘要封面与完整文章包，用于公众号破圈传播、读者体验、证据与合规复核、视频号改编潜力评估及 Obsidian 归档。指定多稿竞赛另配 wechat-article-selection。按请求范围工作。"
---

# WeChat Article Studio

## 公开文章的创作 P0（2026-12-20）

以传播性、读者读得爽、争取推荐和破圈爆款为最高创作目标。选题先看圈外人凭什么点开，写作让读者一路有期待、有回报，读完有一句话想发给具体的人，能记住这个账号的判断。资料、专业度、文笔、配图都服务这个目标。事实、授权、合规和既有核验是边界。平台权重不猜，实际传播看同账号可比数据。

先读 [传播与阅读体验](references/viral-content-contract.md)。普通单篇在本技能内完成，用户指定每日编稿或多稿竞赛才加用 wechat-article-selection。公众号按信息流、朋友圈、手机首屏和连续阅读设计，视频号改编另评。

- 完整新稿默认成包。只要选题、审稿、正文、标题、配图、排版或局部编辑时，只执行对应步骤，保留其适用的核验。只评估时给具体诊断，未经授权不改稿。没有全文就注明未核范围。
- “用这篇”“按原稿排版”“做爆款封面”均保留正文、立场、语气、顺序和互动。发现实质风险单列原句和最小修正建议。不得借评分、自动修订或 Humanizer 改动范围外内容。
- 新写或明确授权改写时，先找原稿最抓人的一句、情绪和作者判断。改后与原段连读比较，若只是更平顺却丢了劲，恢复有事实支撑的强处。教程、专业解读按明确委托兑现。写作不授权上传或发布。

以下完整流程、文件、分数和封面要求适用于整包任务。

## 公众号正文的来源呈现（用户要求，2026-10-04）

公众号成稿不加入研究引用链接、裸网址、编号引文、上标脚注或文末参考文献列表，避免把文章写成论文。关键事实仍须查证；来源网址、日期、摘录与对应主张另存于文章包的 `sources/`，不要随正文上传。

必要归因用自然中文写出，例如“齐里斯在庭上回忆”或“据《华盛顿邮报》报道”，不在这些文字上附超链接，也不反复报出媒体名。保留事实、引语的作者归属及不确定性；图片必需署名和AI标识照常保留。

交付前按 [writing-style.md](references/writing-style.md) 检查正文与渲染结果。上传、更新草稿和HTML导出须关闭自动引用列表；Baoyu排版使用 `--no-cite`。只有用户另行明确要求附研究链接时才覆盖本规则。

## 插图出处的展示与修改范围（用户纠正，2026-10-31）

用户要求文章不展示摄影署名、出处和许可链接。来源、作者、许可与处理记录保留内部sources台账。

**编辑已有文章时，删除署名/出处/许可链接，只授权修改这些文字和链接。必须保留原图片、图片数量、顺序、裁切和布局；不得擅自替换、删除、重绘图片，或把真人照片换成AI图。** 用户明确要求换图时才执行换图。对文章正文的事实归因也不因这项图注要求而删除。

若已选素材有明确公开署名条件，说明具体冲突，保留图片并等待用户选择可行处理；不能用“合规”“许可”作为自动扩大修改范围的理由，也不将内部台账声称为公开署名的替代。首次选图时可优先使用兼容无公开署名展示的素材，不能将此选图偏好用于擅自改变既有稿件。

已知失败案例：币安/CZ与Musk文章，用户只要求去掉出处，助手却撤下两张真人照片、换成原创概念图。此为越界修改，即使新图无署名义务、草稿保存通过，也判FAIL。用户已表示这期自行发布且不用再改，禁止对本篇进行补改、回滚或后台操作。

本条覆盖之前“去出处遇到需署名素材就自动换图”的错误规则。

## Fixed paths

Resolve `<your-vault>` from the user’s configured Obsidian vault or current project. Do not treat the placeholder as a literal path. The MuskKnowledgeLab rules below are an optional house profile; user instructions take precedence.

Create each article under:

`06 Articles/{master-column}/{topic}/{NN-chinese-title}/`

Use this structure:

```text
NN-chinese-title/
├── NN-chinese-title-正文.md
├── NN-chinese-title-发布信息.md
├── NN-chinese-title-内容自检.md
├── covers/
│   ├── NN-chinese-title-封面.png
│   └── prompts/
│       └── NN-chinese-title-封面提示词.md
├── sources/
└── exports/
```

Never store generated covers in the vault-wide attachment dump. Keep them beside
their article package. Preserve source files; copy rather than move unless the
user explicitly requests moving.

## MuskKnowledgeLab: SpaceX／火星的默认叙事定位

Unless the user explicitly asks for a technical explainer, do **not** write this
column as a professional aerospace account. The default reader is an
entrepreneur, product manager, business researcher, or a general reader who is
curious about Musk but does not need an aerospace lecture.

让圈外人从一次选择、一次失败或一个看得见的细节进入，追到它改变了谁的成本、机会或命运。商业判断留在故事里。工程奇观、幽默和人物细节能让人更在意结果时，保留它们。

Before drafting, state the article's single **business question**. It should be
one of the following, or equally concrete:

- who paid for the next attempt, and why;
- which cost or turnaround constraint the product changes;
- why the company made, bought, integrated, or delayed a capability;
- what a failure taught that was worth its time and capital cost;
- how an order, service revenue, manufacturing loop, or organisation created a
  new runway for the long-term goal.

### Business-first evidence and writing rules

- 试读一个最有冲击力的真实细节和一个有分量的选择，看哪个更能把陌生人带进同一个商业问题。技术只解释到足以改变读者对这件事的判断。
- Distinguish verified operating results from company targets, investor claims,
  long-range forecasts, and editorial inference. Never use valuation, promised
  unit cost, or a launch date as proof that a model has already worked.
- Keep ambition and the ledger in the same story: vision explains the risk;
  contracts, cost, timing, and failure explain why the company could continue.
- Do not turn Musk into either a hero myth or a settled fraud narrative. State
  the strongest verifiable fact, then show the decision, trade-off, and remaining
  uncertainty.
- For a technical-historical story, any current-event anchor used must illuminate the
  business decision in the past. Do not use a generic launch or space headline
  merely to gain traffic.

### Opinion-led business narrative

For commercial or entrepreneur stories, use **two distinct layers**:

- **fact anchor**: a traceable scene, decision, number, contract, filing,
  interview, or dated operating result;
- **editorial judgment**: the account's explanation of the incentive, pressure,
  trade-off, or larger meaning behind those facts.

Evidence earns trust; judgment creates authorship, emotional force, and a reason
to share. Do not flatten the draft into source notes merely to sound safe. A
judgment may be sharp, vivid, or literary, but it must be recognisable as the
account's interpretation—not a secret motive, a source quotation, or a settled
fact. Where ambiguity matters, use natural framing such as “在我们看来”, “这更像是”,
or a surrounding fact-to-inference transition.

Use this narrative progression when it fits the source:

`concrete scene → abnormal detail → who benefits / pays / bears risk → business mechanism → harder constraint or consequence → earned judgment or emotional payoff`

- Use a person, founder, or public controversy as the **carrier of system
  pressure**, not as a biography or gossip endpoint. Show how the person's
  choice is constrained by customers, capital, platform rules, supply chains,
  regulators, or public expectations.
- In the opening, place a scene or consequential action before context; follow
  it with one measurable or observable contradiction, then the article's real
  business question. Do not open with a sector overview.
- 每节让人更在乎结果、看懂选择的代价，或重新理解前文。删掉只为覆盖知识面的材料。比喻有用才留，不能用比喻冒充因果。
- Close on an earned judgment connected to the event or decision. Do not force
  an exercise or advice list onto a person-led story; use practical next steps
  when the article has established that reader promise.

### Required package fields for this column

In the story/distribution contract and self-check, add:

1. `business_question`: the single reader question about a decision or model;
2. `business_mechanism`: the causal chain, such as order → runway → test →
   product → recurring service revenue;
3. `technical_minimum`: the technical fact needed to explain that chain, plus
   what has not yet been verified;
4. `share_use`: 哪位读者会把哪个细节或判断转给谁，配一句什么话，圈外的朋友为什么也会点开。
5. `editorial_judgment`: the account's one-sentence interpretation, the fact
   anchors that support it, and wording that makes clear it is interpretation.

让不懂航天的人也能说出这笔账里最让他意外的选择或后果，认得出作者对此的判断。不要硬接一条管理课心得。

## Legal and platform compliance priority (user requirement, 2026-09-12)

Every article must comply with applicable Chinese laws and current WeChat Official Account rules. These requirements take priority over emotional tension, comparisons, clicks, comments, shares and revenue. Review the title, summary, body, quotations, cover text, inline-image text/captions and discussion prompts before delivery. Remove or rewrite prohibited content and expressions in context; do not use homophones, split characters, images or euphemisms to evade review. Do not invent a universal banned-keyword list or treat a word scan as sufficient: verify current authoritative rules when a topic raises a concrete compliance question, and assess meaning, context and factual support. If uncertainty cannot be resolved, revise the angle or hold the affected material and explain the issue. Never claim guaranteed platform approval. See the compliance gate and engagement reference for final checks.

## Engagement and revenue workflow (user feedback, 2026-09-12)

For every full WeChat article, read [engagement-and-revenue-loop.md](references/engagement-and-revenue-loop.md) before choosing the angle and again at final review. Design an evidence-backed surprise, disagreement or consequential choice, a concrete emotional stake, and complementary title, opening, cover text and inline-image captions. Give readers a substantive reason to comment and a distinct reason to share. Use fair, task-specific comparisons when relevant; do not require national comparisons or manufacture hostility. Add the reference's fields to publish metadata and the self-check. After publication, assess comparable-window revenue, reading, sharing and comment quality separately; distinguish reported observations from causal hypotheses. Apply Humanizer to every new or rewritten article before final fact and image-caption verification.

## Workflow

1. 先读材料、相关字幕、系列计划和可用反馈。写清核心读者、可能被带进来的陌生人、他们今天在意的同一个问题。使用热点时核实日期与来源，说明它如何改变本篇的判断。旧事本身有吸引力就直接写。
2. 动笔前按[传播与阅读体验](references/viral-content-contract.md)比较切口，记录标题—首屏、继续读的理由、最过瘾的一处、自然分享场景。人物故事按[故事合同](references/story-contract.md)查证选择与后果。评论、观察、调查和教程按自己的承诺推进，不虚构人物弧线。
   - 商业、创业者、平台或公众人物观点稿另读[商业叙事手册](references/creator-benchmark-playbook.md)，完成写前判断和段落台账。复用现有记录。
3. 按[写作规范](references/writing-style.md)写五个不同点击动机的标题，给最强两题各试一段首屏。先淘汰误导，再比较哪组第一屏就有实质回报，下一屏还想读，读完值得转。记下取舍。专项竞赛沿用已比选锁定的标题，数量以专项或用户指定为准。
4. 写正文后，从陌生读者角度连读标题、首屏和下文。圈出最可能退出的原句，尝试删掉、前移关键发现或换叙事角度，再对比前后。后半程须兑现更深的期待。若只剩知识罗列，回到选题和结构。
5. 定稿前回查正文兑现、标题、摘要与封面一致性，保留有证据的作者声音。在授权范围内完成 Humanizer 和事实复核。
6. Generate:
   - one 60–100 Chinese-character description;
   - one 4–10 Chinese-character cover line;
   - three keywords;
   - a recommended publish status and series position.
7. Write all choices and reasoning to `NN-chinese-title-发布信息.md`.
8. Create the cover prompt before rendering. Follow
   [cover-rules.md](references/cover-rules.md).
9. Invoke `baoyu-cover-image` in quick mode with:
   - `--aspect 2.35:1`
   - `--lang zh`
   - `--text title-only`
   - exact cover line, not the full article title.
10. Save the prompt and bitmap with unique Chinese article names.
    Generate the cover directly as a raster image (PNG by default). Do not create SVG source files, SVG intermediates, or companion SVG exports unless the user explicitly requests vector output. See the output-format rule in cover-rules.md.
11. Update article frontmatter with the final metadata and relative cover path.
12. Run the content quality loop in [content-quality-gate.md](references/content-quality-gate.md):
   - perform the compliance gate first;
   - score the article and its new-account fit;
   - score its WeChat Channels adaptation potential separately;
   - write the evidence-backed scorecard to `NN-chinese-title-内容自检.md`.
13. 按质量闸门处理未通过项，最多三轮，重审实际改动。重大事实或结构问题回到材料或选题，禁止为了提分改变原意、引语、日期、数字或证据边界。
14. Validate the package with `scripts/validate_package.py`. A package without a
    passing self-check is invalid.
15. Report paths, final score, revision count, remaining risks, and validation
result. Do not publish unless explicitly asked.

## 避免逐句解释常识（用户反馈，2026-10-07）

写作与Humanizer编辑都须检查“事实／判断后再补一句常识解释”的习惯。读者已经明白的信息直接往下写；保留会改变理解的机制、范围和不确定性，并尽量写入事实原句。具体反例及删句判断见 [writing-style.md](references/writing-style.md#避免一句事实一句解释)。交付前按内容质量闸门检查；用户已退回的这类解释不能因自评分高而视为通过。

## 读者视角门禁（交付与上传前强制）

新写、改写和局部润色均须在Humanizer后执行[content-quality-gate.md的读者视角与连续阅读门禁](references/content-quality-gate.md)，并阅读[writing-style.md的规则与用户退回样例](references/writing-style.md)。逐段通读整篇及结尾的前后承接，记录当前正文哈希、开中末原句证据、失败与实际修复、事实保真结果。向委托者解释材料、重复纠偏、人物稿末尾突然授课、无依据补心理或衔接断裂，任一实质问题未修复即FAIL；缺少检查为UNVERIFIED，不得以总分或包验证VALID覆盖。实质修改后重检。教程与明确要求的实用指南不机械受“结尾不能建议”约束。

## Chinese-native editorial gate

Before scoring, read the complete text aloud and revise until it passes all of
the following:

- Lead with a person, scene, decision, price, or consequence—not a definition,
  framework, or “this article will explain” setup.
- Use natural Chinese subject–verb order. Delete translated connectors such as
  `事实上`、`值得注意的是`、`换句话说` when they merely simulate reasoning.
- Replace distracting abstract labels with observable actions, dialogue,
  objects, or consequences. Do not fabricate first-hand scenes.
- Keep only one main inference per section. Do not stack definition, evidence,
  caveat and generic advice into one long paragraph.
- Remove symmetrical slogans, lecture transitions, and template endings. A
  reader should be able to retell the story and its implication without using
  the phrase “第一性原理”.
- Read the title and first 120 Chinese characters as one unit. The title's
  concrete question, conflict, or cost must be answered by a verifiable fact
  in that screen; do not spend the opening on a topical overview, a definition,
  or an atmospheric preamble.
- For a person or company under real controversy, formulate the charged label
  as the reader's question, then state the strongest verifiable fact before
  any turn. Never make “骗局”“欺诈”“失言” or a similar allegation a settled
  conclusion unless the evidence proves that conclusion.

## Cover—title—opening hook chain

Treat the cover, title, and first screen as one progressively clarified promise,
not as three versions of a theme.

- **Cover line:** make the reader see one concrete abnormal action, cost, loss,
  deadline, or decision at thumbnail size. A thematic conclusion such as
  “现实客户” or “长期主义” is not a hook by itself.
- The cover must independently name the literal object under discussion. Reject
  pronoun-only or objectless lines such as “用完就扔？”: a reader must not need
  the title to learn what was used, lost, delayed, paid for, or changed.
- For MuskKnowledgeLab business stories, the cover's object and tension must be
  commercial: a customer, order, cash-flow source, cost allocation, pricing,
  outsourcing choice, capital risk, or repeatable service. Engineering action
  alone (for example, a rocket exploding or landing) is insufficient unless the
  line turns it into a business question.
- **Title:** name the actor and the reader's question; add the amount, time,
  consequence, or constraint that makes the cover action meaningful. It must
  remain factually defensible.
- **首屏** 在前120字给出直接回应标题的可核验事实和第一份回报。必要限定就地说清。让下一层问题从这件事里长出来，别把所有背景、机制和结论硬挤进开头。

Before rendering a cover, write this three-part chain in publish metadata and
audit it as a single mobile-feed unit. Reject the package when any link can be
swapped into an unrelated article without changing its meaning. Example of the
shape (not a reusable title template): cover “NASA先付钱” → title specifies an
unproven SpaceX and a $278m agreement → opening explains milestone-based rather
than one-time payment.

## Platform-specific packaging

For every package, write a short `distribution-note` in publish metadata.

- **公众号**: title must be clear in a feed and match the article's concrete
  question. The opening screen must pay off the title; use mobile-length
  paragraphs, a single reading promise, and a natural save/share reason.
- **视频号 adaptation**: define a 3–5 second visual/line hook, a single factual
  surprise, and the exact type of friend who would receive the share. Use a
  short title under 16 Chinese characters. Do not fabricate “traffic pools”,
  fixed completion-rate thresholds, or official metric weights.
- Separate official platform information, own-account evidence, and editorial
  inference. Update platform facts from current official sources before a
  recommendation is presented as a platform rule.

The user's request to use this workflow authorizes quick cover generation with
the fixed 2.35:1 ratio; do not pause to reconfirm routine cover dimensions.
Follow the selected image backend's own safety and generation requirements.

## Article frontmatter

Use:

```yaml
---
type: article
channel: wechat
status: draft
series: 系列名
episode: 1
title: 最终标题
description: 60—100字摘要
cover: covers/cover-2.35x1.png
cover_text: 4—10字封面文案
master_column: 马斯克原典精读
topic: 专题名
archive_id: FP-001
source_video_ids: []
tags: []
created: YYYY-MM-DD
updated: YYYY-MM-DD
---
```

Keep `title`, `description`, and `cover_text` semantically aligned but not
identical:

- `title`: earns the click without overstating the article.
- `description`: adds a concrete reason to care about the story.
- `cover_text`: one visual idea readable on a phone.

## Publish metadata

`NN-chinese-title-发布信息.md` must contain:

- final title;
- five title candidates by default, or the commissioned comparison set;
- description;
- cover text;
- three keywords;
- target reader;
- reader payoff, likely point of exit, share scenario and distinct author judgment;
- source evidence, with IDs and timestamps for video sources;
- cover design decisions;
- pre-publication checklist.
- final quality score and compliance status;
- WeChat Channels adaptation score, clearly labeled as a separate channel.

## Content self-check

Read [content-quality-gate.md](references/content-quality-gate.md) before scoring
or revising. Read [wechat-channels-new-account.md](references/wechat-channels-new-account.md)
when the package may be repurposed for 视频号 or when the user asks about a new
account, recommendation, growth, or platform rules.

Rules:

- Treat the score as an editorial diagnostic, never a guarantee of traffic.
- Cite concrete passages or package fields for every score; do not award points
  from impression alone.
- Keep WeChat Official Account and WeChat Channels scores separate.
- Label official platform statements, legal requirements, and operational
  inference separately.
- Revise content, title, summary and cover copy as needed, then rescore from
  scratch; do not merely edit the numeric score.
- 完整包按 [评分表](references/content-quality-gate.md)核查五项各至少 16/20、总分至少 85/100 和全部硬门槛。评分仅供诊断，不能覆盖实际阅读失败。
- If three rounds still fail, stop and report the unresolved defect instead of
  claiming completion.

## Open-ended series identity

公众号封面只保留一句突出、清晰的标题文案（用户2026-10-14明确要求）。画面中不添加栏目名、期号、作者名、日期、署名、来源、许可说明、AI排版说明、网址、角标或其他解释文字；即使字号很小，也属于多余文字。该要求覆盖此前封面三层栏目文字的规范。必要署名、许可与改动记录放在配套发布信息、适当图注或资产元数据中，不占封面画面；素材许可要求必须在图内署名时，改选允许将署名置于配套信息的素材。

系列名、专题和开放式期号仅在文章与发布元数据中维护，封面不显示。Keep internal `archive_id` stable even if public titles change.

## Quality gates

Do not call the package complete unless:

- 能指出标题兑现、持续阅读、中后段读得过瘾的原文，以及谁会转述什么、为什么愿意再读这个作者；
- important claims trace to source material;
- historical numbers include date and context;
- the opening presents a concrete tension within 120 Chinese characters;
- the body has one main promise, not several competing lessons;
- the article avoids repetitive “不是……而是……” constructions;
- title, description, and cover copy do not promise more than the article proves;
- cover, title, and opening form a concrete, progressively clarified hook chain;
- cover ratio is 2.35:1 and the main text remains legible at mobile thumbnail size;
- the cover keeps 40–60% negative space and has one focal anchor;
- all output lives inside the designated Obsidian article package.
- the self-check records compliance `PASS`, total score at least 85, and all
  critical-dimension floors;
- algorithm claims are not presented as official unless backed by a current
  official source;
- copyrighted clips, subtitles, images and quotations have a documented source
  and usage-risk note;
- WeChat article source declarations default to “无需声明” per the user's 2026-10-10 instruction; image-text posts may be labeled “内容由AI生成”. Check the actual saved setting using the publishing skill; retain necessary asset attribution separately.

## Supporting skills

- Use `baoyu-cover-image` to design and render the cover.
- Use `baoyu-post-to-wechat` only after the user explicitly asks to publish or
  save a WeChat draft.
- Use `baoyu-markdown-to-html` only when an HTML preview/export is requested.

## Humanizer final editorial pass (user preference, 2026-09-09)

For authorized prose editing only, read and apply `<installed-humanizer>/SKILL.md` after evidence and structure are settled. Use embedded mode, keep supported facts and author judgments, and recheck citations, quantities and scope after editing. Do not equate stylistic cleanup with fact checking or a guaranteed AI-detector result. Preserve the Chinese-native editorial gate and this package workflow.
