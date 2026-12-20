# Package workflow by deliverable

Read the steps for the requested outputs. Steps 1–16 together describe a full package. Only the requested subset applies to partial work.

## Required workflow

### Select scope first

For an existing package, cover-only change, or packaging an existing video, read [the scoped execution policy](../../cutcircuit/references/efficient-revisions.md) first. It governs which steps below apply. A cover-only revision uses the current promise/copy/evidence, `covers.md`, affected quality gates and `delivery-layout.md`; skip hook generation, platform rewriting, narration audits and whole-video scoring unless those dependencies change. A full new package still follows the relevant workflow. Read references only for outputs actually requested; the default deliverable is not an instruction to expand a local change.

1. **Inspect the source.** Read the script or brief. If a video exists, inspect its metadata, representative frames, opening, and key claims. Do not infer the story from a filename alone.
2. **Identify the release context.** Determine platform(s), audience, format, duration, account voice, publication goal, and whether the package is for discovery, search, subscribers, social forwarding, or conversion. Make safe assumptions when unspecified and label them. When WeChat Channels is among the requested platforms, treat it as the primary platform unless the user says otherwise.
3. **Refresh platform rules.** If publishing is imminent or exact limits/features matter, check current official platform documentation. Platform interfaces and limits change; do not rely on remembered numeric limits. Use [platforms.md](platforms.md) for stable tendencies and research routing.
4. **Create an evidence ledger.** Separate:
   - confirmed facts;
   - attributed claims or plans;
   - estimates/comparisons;
   - interpretations;
   - unresolved or unsafe claims.
   Reject any title or cover that upgrades a plan into an accomplished fact, a campus into one building, an estimate into a measurement, or a person's claim into consensus.
5. **Find the audience question.** Express the story as one concrete question a non-expert would care about. Prefer a real contradiction, consequence, scale comparison, decision, or hidden cause. See [method.md](method.md).
6. **Choose one lead promise.** Rank candidate hooks by audience relevance, surprise, visual proof, evidence strength, distinctiveness, and ability to pay off early. Keep secondary facts for the description or video.
7. **Assign the three surfaces.** Write a one-line packaging contract. The cover makes the object, emotion, or scale visible; the title supplies the contradiction, question, or consequence; the opening acknowledges the promise and soon supplies a concrete clue, action, or conflict that advances it. The final answer or author judgment may be revealed later, after the evidence earns it. If all three repeat the same sentence, redesign the package.
8. **Generate title prototypes.** Produce candidates across at least four distinct structures, including:
   - direct question;
   - statement that creates a question in the viewer's mind;
   - scale plus consequence;
   - apparent contradiction;
   - mechanism or hidden cause.
   Do not create superficial synonym variants.
9. **Score and reject.** Apply the rubric in [method.md]. An evidence failure is disqualifying regardless of click potential. Recommend one primary title and two genuinely different alternates, explaining the tradeoff briefly.
10. **Write narration through the creative loop.** Read [scriptwriting.md](scriptwriting.md), [narrative-loop.md](narrative-loop.md) and [narrative-calibration.md](narrative-calibration.md). For substantial new narration or structural rewrites, use the sample-led writing, independent cold-read, targeted rewrite and voice-preservation cycle. Keep the user's subject and required topics. Choose a story form appropriate to the material; do not mandate four stages, reversal counts, a commercial equation, chapter-level analysis or a manufactured disagreement. Establish a concrete reason to watch in the opening encounter, and judge words with the intended image rather than a three-second keyword checklist. The account's author contribution may be interpretation, material selection, character understanding or earned emotional expression. Apply factual-expression and spoken-copy discipline without flattening enthusiasm. Use end-cta for ending design. Include an invitation only if it fits. Text-only requests do not authorize TTS, video rendering or publishing.
11. **Adapt by platform.** Do not paste one title and description everywhere. Apply [platforms.md](platforms.md) and produce native copy for each requested platform. For WeChat Channels, always read [wechat-channels.md](wechat-channels.md) and audit both the autoplay encounter and the forwarded-card encounter.
    - **MuskKnowledgeLab hard gate:** a WeChat Channels short title must contain **fewer than 16 Chinese characters**. Count the exact publishable title, excluding no platform UI text. Put mechanism, attribution, and forwarding context in the cover, opening line, and publishing copy instead of overflowing the short title. Reject the package until the count is shown and passes.
12. **Deliver the cover system.** Create coordinated, upload-ready 16:9, 4:3, and 3:4 **image files** as well as their briefs, using [covers.md](covers.md). A brief, screenshot sheet, or prompt alone is not a cover deliverable. Preserve the same visual thesis while recomposing—not stretching—the image. Inspect every exported design at feed-card size, not only full canvas, and save the files beside the publication package.
13. **Run the promise audit.** Verify:
    - title and cover complement rather than repeat each other;
    - opening acknowledges the promised question immediately;
    - the main promise is substantially answered in the video;
    - key entities appear early enough for search and comprehension;
    - description adds context instead of restating the title;
    - sources, attribution, uncertainty, and copyright status are handled.
14. **Run the unified quality gate.** Apply [quality-gate.md](quality-gate.md) to the requested outputs. Apply the deeper audit in [scriptwriting.md](scriptwriting.md) only when narration/body copy is written, changed or explicitly reviewed. Revise relevant failures; a local cover check does not require a new whole-package score. Do not award points without citing the exact artifact that earns them.
15. **Prepare iteration.** Test materially different theses, not punctuation or synonyms. When analytics are available, diagnose the whole funnel and segment by traffic source where possible. Do not treat CTR alone as the winner. Prefer watch time, retention, satisfaction, or qualified viewing when the platform supports native tests.
16. **Save to the knowledge project.** Unless the user names another destination, save research notes, scripts, publishing copy, audits, and generated covers under the active Obsidian project's production area, using one folder per content item. Keep the original media directory source-only. Never place skill outputs beside downloaded/raw video files merely because the source video lives there.

## Default deliverable

Use [output-template.md](output-template.md). Include:

- packaging thesis and intended audience;
- evidence ledger and wording boundaries;
- primary user question;
- hook ranking;
- a clean, TTS-ready narration when requested, plus a separate evidence-based editorial review (no default self-score);
- an end-of-video CTA only when requested or naturally supported by the ending; omit it when it weakens the narrative landing;
- the actual opening, author contribution and main story/emotional progression for requested narration; disagreement only when the story contains one;
- platform-specific title, cover text, description/caption, hashtags/tags, and an optional CTA;
- 16:9, 4:3, and 3:4 cover briefs with safe crop notes;
- actual, upload-ready 16:9, 4:3, and 3:4 cover image files;
- title-cover-opening promise check;
- A/B alternatives and what each test is designed to learn.

Do not overwhelm the user with dozens of unranked titles. Show the reasoning that changes the choice, then make a clear recommendation.

For the MuskKnowledgeLab workspace, reuse the registered content folder under `07 Production/<栏目>/YYYY-MM-DD-<主题>/`; never create another topic folder merely for a cover revision. Read [delivery-layout.md](delivery-layout.md) when saving or revising a publishing package. Keep the latest audience-facing outputs in that content folder's `发布包/`, separate from source media and internal dated production versions.
