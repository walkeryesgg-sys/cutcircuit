# CutCircuit

**Source. Cut. Score. Repair.**

CutCircuit is a Codex plugin for evidence-led video production. Its original video workflow combines four installable skills:

- `cutcircuit` routes requests and runs the quality loop.
- `produce-social-video` plans, scripts, edits, renders, repairs, and delivers.
- `score-social-video` independently evaluates finished videos against measurable release gates.
- `youtube-research-downloader` downloads and verifies authorized YouTube research media.

## 公开创作的共同目标

优先让圈外人愿意停下、一路看得过瘾、看完还想讲给朋友听。围绕这些体验争取自然推荐、破圈和爆款。证据、个性、画面和制作服务于此。事实、原意、合规和用户授权是边界。效果按同平台、同账号、相近题材与观察窗口复盘，不把编辑分数解释为推荐概率。

| 创作入口 | 读者或观众要得到什么 | 遇到问题先检查哪里 |
|---|---|---|
| [公开视频](skills/social-video-packaging/references/breakout.md)和长篇解说 | 第一幕就有看头，中段一直在等结果，结尾值得复述 | 最先让人划走的转场、缺失的兑现和可替代的素材 |
| [原声切片](skills/local-video-clips/references/editorial.md) | 完整语境里最有感染力的一句、一个动作或一次停顿 | 换入点重听，保留否定、条件、必要提问与原声 |
| [公众号](skills/wechat-article-studio/references/viral-content-contract.md)和选题竞赛 | 标题让人点开，首屏兑现，后半篇有让人想转给朋友的细节或判断 | 连读两套标题与首屏，再比较中段退出位置和转述理由 |
| [滑动图文](skills/social-image-posts/references/editorial-visual.md) | 首图有吸引力，翻页有变化，截图后朋友也看得懂 | 试删最弱的一页，核对关键图单独分享是否误导 |

已有完整稿要求配片或排版，保留原文、语气与互动。需要改写时核对具体授权。局部任务只做指定部分。会员、原声精选和教程按各自承诺交付，不强行套用公开故事的叙事形式。

## Video workflow

Confirm scope from the request, compare approaches within that scope, and record the production plan. Respect existing authorization including delegated production. Ask only for missing decisions or changes beyond that scope. For public stories, [verify the reviewed copy and inputs](skills/produce-social-video/references/public-preflight.md) before production. Then produce, independently review the actual candidate, repair affected areas, and recheck. The source-led commentary template is one option. Choose the timing of the strongest moment to fit the story.

Ordinary videos target 9.0/10. The 硬核火星人 public profile also requires a separate audience-experience review, full viewing and at least 9.5/10. Paid or member content targets 9.5/10. Premium work requires 9.8/10 and complete linear viewing. Report unverified gates explicitly.

CutCircuit also measures sampled video luminance and a blur/softness proxy alongside black/freeze/silence signals. These metrics are diagnostic rather than automatic style verdicts: nominally-HD or dark cinematic work passes only when faces, machinery, and evidence details remain visibly crisp and legible.
The probe also reports integrated LUFS and true peak dBTP so a file cannot pass merely because its average/sample volume looks reasonable.

Programmed motion follows a deterministic, seek-safe timeline contract derived from official GSAP practices: labeled beats, explicit start/end states, transform-first animation, restrained easing, full-resolution performance checks, and frame sampling across every animated interval. CutCircuit also carries a regression checklist learned from real revisions so TTS boundary errors, linear-playback silence, late-track noise, weak first frames, mistimed spectacle, and undersized final shots are not reintroduced by later repairs.

For `硬核火星人`, CutCircuit records two routing fields in every new production brief: `program_type` separates curriculum-based `member_original` work from free `public_story` work, while `edit_model` selects source-led, narration-led montage, or hybrid evidence-lesson cutting. The member profile uses the canonical lower-right Chinese-only `硬核火星人` orbit watermark.

`马斯克商业解读` member originals use a dedicated commercial-mystery template: a visible contradiction, one repeatable explanation engine, escalating evidence and incentives, a serious limit or counterargument, and an operational conclusion. The workflow integrates six Open Design motion-UI families—data overview, timeline, cost tree, causal chain, comparison matrix, and evidence card—while keeping real footage and primary evidence visually dominant. An explicit 98-point request means an independently audited score of at least 9.8/10, zero fatal gates, and a completed final linear watch; it is not a promise of views or sales.

## 自研技能目录 / Original skill collection

本仓库汇总日常研究、写作、图文和视频制作中沉淀的十二个自研 skill。相互引用的技能须安装在同一父目录下；CutCircuit 视频总控不会自动执行公众号发布。现有视频规则和本次汇总的最新修订一起保留。

| Skill | 用途 |
|---|---|
| [cutcircuit](skills/cutcircuit/SKILL.md) | 视频总控、质量闭环 |
| [produce-social-video](skills/produce-social-video/SKILL.md) | 视频前期、制作、修复与交付 |
| [score-social-video](skills/score-social-video/SKILL.md) | 独立审片与发布门禁 |
| [youtube-research-downloader](skills/youtube-research-downloader/SKILL.md) | 授权媒体下载与文件核验 |
| [youtube-research-pipeline](skills/youtube-research-pipeline/SKILL.md) | 研究视频发现、评分、去重和队列 |
| [wechat-article-studio](skills/wechat-article-studio/SKILL.md) | 公众号选题、写作、Humanizer终审、图文包和自检 |
| [wechat-publish-article](skills/wechat-publish-article/SKILL.md) | 公众号发布包预检、草稿交付与回执 |
| [social-video-packaging](skills/social-video-packaging/SKILL.md) | 多平台口播、标题、描述与封面设计 |
| [social-image-posts](skills/social-image-posts/SKILL.md) | 多平台图文、剖面科普与配图包 |
| [local-video-clips](skills/local-video-clips/SKILL.md) | 原声选段、语境核查、本地粗剪及审核记录 |
| [longform-evidence-edit](skills/longform-evidence-edit/SKILL.md) | 中长篇中文解说、声音与画面编排 |
| [wechat-article-selection](skills/wechat-article-selection/SKILL.md) | 指定的选题竞赛、多稿比选和复盘 |

### 配置与外部依赖

- 将文档中的 `<your-vault>` 配置为自己的 Obsidian 或项目目录；案例中的品牌、栏目和质量目标可按用户指令替换。
- Humanizer、baoyu 系列、HyperFrames、GSAP、Open Design 等是可选或工作流所需的第三方依赖，并非本仓库原创或附带安装。按具体 skill 的说明从原项目安装；使用其代码时遵守各自许可。公众号润色流程需要可用的 Humanizer。
- 图片生成需要相应运行环境提供原生图像工具；发布需要用户授权及自己的登录环境。不要提交密钥、Cookie、浏览器资料、账号后台数据或生成的内容资产。
- `wechat-publish-article/scripts/update_draft.ts` 是实验性旧稿更新器：目前不支持本地正文插图，且DOM赋值与草稿ID不足以证明编辑器状态和保存成功。使用前需适配当前后台，检查保存响应并重新打开逐项验证；不可作为无人值守生产入口。正文含图片或需更新封面时按技能的其他交付路径处理。
- 自评分是编辑诊断；脚本结构检查不能替代真实音画审片，也不保证推荐量、收益或平台审核。

## Install

Install the repository as a Codex plugin or copy the required sibling folders under `skills/` into your Codex skills directory. Keep the video workflow skills together including `social-video-packaging`. Install `wechat-article-selection` alongside `wechat-article-studio`. Public examples use illustrative material in place of private scripts and analytics. Restart or open a new Codex session after installation so the skills are discovered.

Start with:

```text
Use $cutcircuit to produce this video and run the quality loop.
```

The downloader only handles material you are authorized to obtain. Download success does not grant reuse rights.

### Upload staging

`social-video-packaging` includes a local manifest validator and opt-in upload staging for WeChat Channels, Douyin, Bilibili, and Xiaohongshu. It requires observed page selectors and an existing authorized browser session, preserves existing fields by default, and stops before publishing or submitting for review. Its offline tests verify guards, not current platform compatibility or successful live uploads. See [the upload-staging guide](skills/social-video-packaging/references/upload-staging.md).

## Requirements

The core scripts use Python 3 and probe media with FFmpeg/FFprobe. YouTube transfers additionally require yt-dlp. Production may use an installed rendering or editing toolchain selected for the project.

## License

MIT
