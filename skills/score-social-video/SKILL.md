---
name: score-social-video
description: Evaluate finished self-media and paid-course videos on a 10-point release scale. Use when Codex must review an MP4/MOV, judge whether a video is publishable, diagnose black frames, missing footage, frozen shots, layout overflow, subtitle or audio sync, pacing, storytelling, taste, algorithm-facing retention potential, audience appeal, or compare a new “硬核火星人” video against the account’s successful reference videos.
---

# Score social video

**硬核火星人公开视频 P0 是让陌生观众停下、看得爽、想看完并主动传播，争取平台推荐、破圈和爆款。** 按[公开创作与原稿权限](../social-video-packaging/references/breakout.md)决策。首轮独立看实际片，不读作者自评。先判观看欲望、情绪兑现和传播理由，后评十二项制作分。用时间码写 editorial_decision、first_exit、share_scene、missing_payoff。传播依据缺失或结构失败时 passed=false，制作分不能补偿。实际流量未知不扣分。未连续视听不报整片总分。

硬核火星人公开作品执行[创作禁例](../social-video-packaging/references/negative-cases.md)。创作按相关条款避错，独立盲审在初判后对照。明确命中须修复复核，局部任务不扩项。


验收英文原声视频时，逐条检查英文原话和中文译文是否对应同一段对白，并在导出的成片中抽查两种字幕能否同时清晰阅读。缺任一语言，字幕项不通过。

Judge the delivered viewing experience, not whether the render command succeeded.
## 本账号完播率审查（2026-10-28）

审查硬核火星人公开视频的叙事/留存时，读[分类型留存、样本与证据边界](../social-video-packaging/references/completion-over-30.md)。分别记录目标、实际审查覆盖与后台实测；没有后台数据不宣布达标、不生成预测百分比，也不因未来数据缺失单独否决制作。以具体台词/时间码检查5秒后承接、中段进展与结尾延长，不能用结构齐全或自评分证明观看欲望。原有实听、完整观看和独立评分门禁不变。


Before classifying a factual defect, read [自媒体事实与修辞分级](../social-video-packaging/references/factual-expression.md). Evaluate the meaning an ordinary viewer takes from the full context. Proportionate exaggeration, metaphor, paraphrase and non-material approximation on a sound factual basis are not factual fatal gates; a factual rejection must identify the line, evidence and materially misleading meaning.


For `member_source_curated` (会员原声精选), read [the type contract](../produce-social-video/references/member-source-curated.md). Evaluate original-audio continuity, source/context fidelity, accessible subtitles, picture/slide readability and the four required publication explanations. Do not penalize absence of Chinese narration, fixed reversals or music when the brief explicitly chooses none. Preserve all relevant fatal gates, paid >=9.5 threshold and full linear watch.

## Required workflow

For an explicitly scoped review of a localized repair, read [the revision policy](../cutcircuit/references/efficient-revisions.md). Review the changed criteria and adjacent seams independently, carrying forward only valid evidence for proven unchanged dependencies. Bind the delta report to the new master hash and name its coverage. The whole-video workflow and release thresholds below still apply when issuing a new overall score or publishable verdict; a delta report cannot renew the old passing verdict.

Select scope before steps 1–10. Cover/title-only requests use the packaging quality gate and actual cover exports; do not run video probes, ASR, contact sheets or a full-film scoring cycle. For a video delta, reuse valid supplied probes/scans/contact sheets and inspect only affected windows plus their seams. Rerun mechanical checks only for changed, missing or questionable evidence. Keep independent actual listening/viewing where required; an author's review or self-score cannot supply it. Return a concise hash-bound delta report rather than the full 12-dimension contract unless a new whole-video verdict is requested.

1. Read [references/scoring-standard.md](references/scoring-standard.md).
2. For a “硬核火星人” video, also read [references/hardcore-martian-benchmark.md](references/hardcore-martian-benchmark.md).
   For `马斯克商业解读`, also audit the episode against `../produce-social-video/references/musk-business-member-template.md`, including the single explanation engine, question-escalation chain, evidence/interpretation boundary, and footage-to-graphics ratio.
3. Run `scripts/probe_video.py VIDEO --output REPORT.json` for objective signals.
4. Build a contact sheet that covers:
   - every media window at start, midpoint, and end;
   - every transition;
   - every title/card at its maximum text state;
   - first 3, 15, and 30 seconds;
   - final 10 seconds.
5. Watch the video linearly from beginning to end at least once. Do not replace this with scrubbing or sparse screenshots.
6. Audit speech boundaries and captions separately:
   - do not cut a speaker mid-sentence;
   - compare subtitle onset and exit to audible speech;
   - run `../produce-social-video/scripts/validate_caption_semantics.py --strict --require-timing CAPTIONS.json` (add `--bilingual` on English dialogue and `--require-layout` on measured exports) when a canonical caption ledger is available, then manually inspect every warning in context;
   - require exactly one visual line per language per subtitle cue (“一句话一行”); reject explicit newlines, automatic multi-row wrapping and safe-width overflow as P1. Long sentences must become sequential single-line cues at complete semantic clauses with measured speech alignment; never split a word or an incomplete clause;
   - inspect TTS↔source-audio gaps;
   - verify music never masks speech.
7. Audit visual ownership and seams:
   - measure whether footage is a meaningful viewing surface rather than a small decorative window;
   - inspect every outgoing/incoming media boundary for an uncovered black or empty interval;
   - verify a reusable intro communicates both authority and viewer benefit;
   - review the [story ending](../social-video-packaging/references/end-cta.md). Check moving footage and hold for a requested cinematic brand outro only. Preserve earned silence and original reactions.
   - reject non-uniformly stretched footage and B-roll that is only brand-adjacent rather than sentence-relevant.
8. For public stories, compare the original request and supplied script with what actually plays. Identify the strongest felt moment, first exit and next payoff. Diagnose a broken promise at the script or edit level. Apply the P0 verdict and fatal gates before the appropriate 12-item weighting.
9. Compare genre and rhythm with the relevant account benchmark; do not force one benchmark’s cut rate onto every format.
10. Report evidence with timecodes and distinguish observed facts from inferred retention potential.

## Report contract

Bind the report to the candidate's SHA-256, the canonical script hash, timeline hash, reviewer identity, and review evidence paths. Report normal-speed watch coverage truthfully; starting playback, waiting for its duration, reading a transcript, or looking at contact sheets is not a completed audiovisual watch. If the available review surface cannot expose both moving picture and audible sound, mark that requirement incomplete and withhold a passing premium score. Any changed candidate hash invalidates the prior verdict; individual unchanged criterion evidence may be carried forward only under the revision policy. For rebuilds, run `../cutcircuit/scripts/validate_timeline.py` and separately audit the narration stem; silence detection on a music-backed mix cannot prove speech continuity.

Return the human-readable verdict and save the same findings as `score-report.json` beside the reviewed candidate. The JSON must contain `verdict`, `score`, `target`, `passed`, `active_cap`, `full_watch_completed`, `fatal_issues`, `issues`, `repair_priority`, and `rescore_required`. Each issue must contain `timecode`, `category`, `severity`, `evidence`, and `fix`.

Return:

- `发布结论`: 不可发布 / 修改后发布 / 可以发布 / 付费级精品
- `总分`: one decimal on a 10-point scale
- `评分上限`: active fatal or quality cap and its reason
- `12项分数`: raw 0–10 plus weighted contribution
- `致命问题`: every release blocker with timecode
- `完整问题表`: timecode, category, severity, evidence, fix
- `算法与人的吸引力`: first-frame stop, 3s, 15s, 30s, mid-retention, completion, save, share, comment, follow-next as evidence-based hypotheses (高/中/低 or 未知), never a traffic-based veto
- `三问` 公开片看谁会停下、哪一刻看得爽并想追下去、看完会想转给谁。付费片另看购买价值。
- `修复优先级`: P0/P1/P2
- 修复后复核哪些具体窗口和结果，未经复核不预填分数
- `是否必须重新完整观看`

Never award `9.0+` from metadata and screenshots alone. Never award `9.5+` without a full linear watch and zero active fatal gates.
For `9.8+`, require an independent rescore of the actual final candidate after all repairs, complete normal-speed audiovisual review and zero unresolved fatal issues. Cite timecodes for the opening promise, changes in attention, substantive payoff and any weak stretches. Use 15 s and 30 s as diagnostic sampling points only. For source interviews, check intact meaning, setup, question and response. For documentaries or silent scenes, assess visual discovery, pacing, intentional holds and sound design. For arguments, test the central claim against a real limit or counterexample. Check dense design states only when present. Name the actual reason for each inapplicable item. Missing required observations remain unverified. Audience response requires real post-release evidence.

Record audio and picture coverage independently with time ranges, sampling rate or continuous playback, gaps, reviewer and version. Only simultaneous, uninterrupted normal-speed viewing and listening of the complete candidate qualifies as full_watch_completed. A sampled tool session, transcript or self-rating cannot establish that.

For 硬核火星人 public releases, require editorial_decision=advance, full viewing and at least 9.5 even when the ordinary threshold is lower. Set `passed` to true only when the score reaches the requested target, no fatal gate remains, and all watch requirements for that target are satisfied. Set `rescore_required` to true whenever a proposed repair changes timing, speech, captions, music, media windows, or scene seams.

## Interpretation

- A technically valid file can still be unpublishable.
- “符合算法” means observable retention proxies, never a guaranteed recommendation rate.
- Modern self-media pacing does not mean meaningless cuts, exaggerated claims, or constant sensory overload.
- Taste is judged by coherence, restraint, evidence, emotional accuracy, and brand distinctiveness.
- Reward a shot only when it adds information, emotion, proof, or narrative movement.

## 硬核火星人纯文字场景门禁

对本系列逐场检查代码生成的解释段：若画面仅有标题、段落或要点列表，即使有淡入、打字、卡片平移或装饰性光效，仍判P1。要求对象动作、数据变化、流程或结构关系实际承载解释；短标签与同步字幕可保留。报告纯文字解释总秒数（目标0）、问题时间码及有效图解的对象→动作→变化→结果。正常速度检查可理解性，不能仅凭静帧、动画数量或技术检查通过此门禁。普通标题钩子、字幕与已批准品牌片尾不计。
