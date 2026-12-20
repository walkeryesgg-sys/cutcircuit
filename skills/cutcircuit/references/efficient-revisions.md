# Efficient revisions with strict acceptance

Use for continuation, localized repairs, outro additions, publication packaging, or cleanup of an existing video. New production and structural redesign retain the complete production workflow. This policy scopes work and evidence reuse; it does not waive mandatory gates, confer publication permission, or implement a technical interlock.

## Select scope before expensive work

In the existing execution log, briefly record the accepted baseline path/hash, requested change, affected time ranges and dependencies, evidence to reuse, and checks to rerun. A small edit needs a few lines, not a new paperwork bundle. User approval of a baseline is distinct from technical acceptance or completed independent listening/viewing.

| Change | Work and verification affected |
| --- | --- |
| Titles, description, cover only | Evidence/claim boundaries, language editing, cover/first-frame promise and actual cover readability. Do not render or re-ASR unchanged video. |
| Add one closing line | Generate only the new line with the approved provider/voice; verify provenance, exact words and duration. Rebuild only the outro, captions and affected mix. Check the preceding complete sentence through the ending, caption boundaries, music continuity, watermark and final hold. |
| Replace a few shots at fixed times | Source identity, semantic relevance, actual clarity/aspect ratio, reuse ledger, changed windows and both adjacent seams. Preserve unchanged speech and caption timing. |
| Change global font, grade, mix, speed or clock | Every dependent caption, image or audio span is affected. Global mix/speed changes require full audio review; timing shifts invalidate downstream alignment evidence. Do not classify a global change as local. |
| Change thesis, narration structure, voice system or most footage | Return to the relevant full-production preflight and risk reel. Repair the structure before another full render. |
| Cleanup only | Check current artifact binding and active project dependencies; remove authorized old versions and rebuildable intermediates. Preserve the latest deliverable, editable sources, reusable assets and acceptance records. Do not rerender merely to clean. |

Combined requests use the union of their affected checks. An added spoken line is an audio/timing change, not merely a text edit. A short localized risk preview is sufficient for the changed decisions; do not recreate the full opening/evidence/explanation risk reel unless those decisions changed or lack required evidence.

## 执行与复核效率（2026-10-10 用户反馈）

先确定本次交付范围，再加载参考和运行流程。本节优先于下游技能无条件列出的全量步骤；只缩小执行范围，不降低相关验收标准。

- **只改封面**：复用现有标题、描述、证据与视频；只读封面规范和局部验收要求。检查实际导出图、手机缩略图、人物、文字、水印、画幅和标题承诺。不要重新研究全片、生成标题、审口播、跑ASR、解码视频或重做全片评分。
- **新发布包装，已有视频**：按`social-video-packaging/SKILL.md`的“已有视频：只生成封面和发布信息”分支，以当前最终文案和本次要求直接生成图片与发布信息；仅补读实际出图技能和选定参考，不扩展到历史记录、无关记忆、平台研究或整片检查。集中完成实际图片及缩略图检查，几行记录后交付，不另建成套审计文件。原片未决事项不因包装而变成通过，也不自动重启视频制作。
- **局部视频返修**：明确改动窗口及相邻完整句/镜头，复用未变的音轨、字幕、来源和片段；重做受影响的检查。全局时钟、声音、字幕或视觉体系变化仍按其全部依赖验收。
- **新片、结构重制或新的整片发布结论**：完成完整制作及验收；制作方和独立评审的职责保留。全片连续视听不可用时记录未验证，不靠反复抽帧、等播放时长或自评分填补。

### 一次生成，一次集中检查

封面先明确一个视觉方向、参考人物、背景、准确文字和禁止元素。只选任务需要的图片技能；封面任务不自动触发文章技能、需求重访谈或整片制作。使用适用的图像工具，不用程序绘画替代所要求的图像生成。

三比例独立生成/重构，保持人物几何比例。方向已明确时可并行生成；需要母版来统一时，先做母版再并行处理其余比例。检查导出图而不是只看生成预览，集中查看各图及小图。仅对失败的比例或元素做针对性修复，不为版本编号重做全部图。

封面必查可见第三方频道台标、素材站水印、残余旧文字；保留本账号品牌。不要将第三方台标一概当作合格来源署名；来源留在台账，必须依法保留的署名仍须保留或改用合适的素材。AI合成必须保持身份和事实边界，不能伪装现场证据。

### 评审交接与停止条件

需要独立复核时，只提交一个简短任务：实际文件、改动范围、用户要求、须检查的标准、可复用证据及已知未通过项。不传作者自评分或赞美；不要要求评审重复采访、全量读无关参考或重新生成相同证据。未授权委派时不得自行增派代理。

独立评审实际看图/听音/看视频，复用有效的机械检查结果；只对缺失、可疑或已变的依赖重跑。封面复核只需逐图结论、具体缺陷和文件hash；普通局部修改使用现有日志和一个绑定报告，不新增多份同义评分、验收、总结文档。每个检查须明确“这个结果决定什么”；已有等价有效证据时不再执行。

没有固定五分钟等待或最低审核时长。记录实际阶段耗时，按生成、渲染、扫描、真实审看、修复分别识别瓶颈；耗时异常先查范围扩大、重复操作、工具阻塞和评审等待，不能以赶时间为由省略必需视听。等待时推进互不依赖的交付整理；超过一分钟仍在工作需给用户具体进展。

所有本次必需检查通过、文件及引用有效、必要绑定和发布包已更新后立即交付。不要以“再保险”为由扩展到未请求的全片检查或追加装饰性报告；新失败、实际变更、缺失证据才允许重开相关检查。只确认局部完成，不继承旧整体分数或发布认可。

## Reuse evidence precisely

- Cache by content and relevant parameters: source hash/time window, script/voice settings, fps, crop, fonts, renderer and mix. Reuse approved TTS and validated render segments; changing a file name does not create new evidence.
- Retain a criterion only when all of its dependencies are unchanged and the earlier evidence is accessible and actually verified. Prove unchanged media with packet hashes when stream-copying, or appropriate decoded content plus timing comparisons when remuxing/reencoding. Metadata, an author's assertion and an old `approved` field are insufficient.
- The new master gets a new file hash and current review binding. State which criteria were carried forward from which baseline and which were retested. Old missing/failed gates remain missing/failed. Never carry forward a whole-video score, publishable verdict or full-watch flag to a changed master.
- Local independent review may reuse unchanged criterion evidence and focus on the changed windows and seams. A fresh whole-video score/release verdict still requires all watch and scoring gates in `score-social-video`; `9.5+`/premium claims require a new full linear watch of the actual final master. Actual hearing/viewing cannot be replaced by ASR, screenshots or waiting for playback duration.

## Render and check once per valid revision

- For a known local asset folder, use its existing index or an incremental metadata inventory; inspect and normalize selected candidates, not every long raw video. Cache selected source spans by source hash, time window, fps, GOP and crop/grade parameters. Reuse valid normalized media; do not repeatedly transcode whole 4K sources to replace a few seconds. Required clarity/semantic checks still apply to every selected shot.
- Prefer local composition and verified segment assembly; stream-copy unaffected ranges when codec, keyframes and timestamps permit. Cut at verified frame/keyframe boundaries, not rounded seconds. Otherwise render the smallest safe affected segment; check frame count and audio/video continuity after assembly.
- Inspect and repair the changed preview before final assembly. Run each relevant expensive scan once against the final candidate, retain its result, then repeat only after a material change, failure or unresolved concern. Repeated equivalent ASR, contact sheets, full decode or broad scoring calls add no acceptance evidence.
- Keep required final-file integrity checks (probe, stream durations/frame counts, complete decode and final binding). Group compatible checks in one pass when their evidence remains sufficient. Do not regenerate unchanged sources, narration, captions or covers just to produce a new version number.
- Keep brief, hashes, captions and editable project consistent with the reviewed output. Derive reports from existing results instead of maintaining duplicate ledgers with different claims. Record unavailable perceptual checks honestly and use only an authorized pending-review route.

## Reading and tool execution

- Reuse fully read, unchanged skill instructions still available in context. Recover required sections after context loss or file changes; retrieve truncated content. Do not load unrelated conditional references or scan the entire asset vault for a known local change.
- Batch independent discovery/probes; keep dependent edits and approvals sequential. Continue independent packaging work while TTS/rendering runs when this does not compete for the same GUI or assets. Use available tools within authorization; multiple agents are not required for ordinary maintenance unless a mandatory independent-review gate applies.
- For native Jianying TTS, generate only changed units and preserve all approved units. Bind the visible editor, logical coordinates and current UI state; verify a state transition before the next action. Prefer reliable Accessibility controls to blind clicks. Never infer completion merely from a command returning successfully.
- If the same UI action fails twice, inspect focus/modal/process/coordinate state and choose one evidenced recovery; do not loop through stale coordinates or repeatedly compile equivalent click helpers. A new failure needs a new observation. Preserve the native-provider requirement and encrypted-draft safety; report a persistent blocker and continue independent authorized work without silently switching providers.
- Keep progress updates tied to completed outputs or a concrete blocker. Estimate remaining time from the current measured stage; do not promise an unsupported completion time. Once the scoped checks pass and required artifacts exist, deliver without optional expansion.

## Example: accepted film plus a profile CTA

If the user accepts the film and requests a closing line, publication copy and cleanup: retain the accepted body; obtain only the new native voice line; patch the existing outro and affected mix; verify words, real audio boundaries, subtitle cues and ending; assemble and bind the new master; create the requested publishing package; then clean old versions after dependency checks. Do not restart research, regenerate all narration or rerender the unchanged film. Report the checks actually completed; an accepted baseline does not fill missing perceptual gates or authorize external posting.
