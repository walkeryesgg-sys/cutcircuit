# Caption semantic segmentation

Build captions from the final audio and canonical text. 英文原声采用英文和中文同步各一行。以下单行约束按语言分别执行。 Timing and language segmentation must share one ledger.

## Preferred unit

用户明确要求（2026-11-07）：视频字幕不允许出现多行，一句话一行。每种语言每个字幕cue只能显示一行，禁止显式换行、自动折成两行或多行。

优先以一句完整短句作为一个cue，显示至该句最后一个音节。长句超出单行安全宽度时，按下述完整语义分句与实测语音边界拆成依次显示的单行cue；不得按字数硬切、截断词语、删除内容，或缩小到难读。仅在获准改稿且尚未配音时可把长句改成自然短句。用户供稿配片或配音已锁定时保留原文及自然语速，只重分字幕与对时。

## Allowed temporal boundaries

Split only at a real audible pause after:

- sentence-ending punctuation: `。！？`;
- a semicolon or colon that completes the preceding thought;
- a comma where both sides are independently understandable clauses;
- an enumerated item whose number, unit, and noun phrase remain together.

The cue end must align to the last audible phoneme of that sentence/clause; the next cue begins with its first audible word.

## Forbidden boundaries

Do not end a cue:

- after conjunctions or transitions such as `和、与、或、但、而、所以、因为、如果、虽然、以及、并且`;
- after prepositions or coverbs such as `把、被、对、向、从、由、为、在、通过、根据`;
- between a subject and predicate, verb and object, modifier and head noun, number and unit, name and title, or fixed term;
- inside paired structures such as `不是…而是…`、`不仅…而且…`、`如果…那么…`、`之所以…是因为…`;
- merely because half the estimated duration or half the character count has elapsed.

Avoid beginning a cue with an orphaned continuation such as `的、了、着、过、吗、呢、而且、但是、所以` unless the canonical sentence genuinely starts there.

## Workflow

1. Restore punctuation in the canonical transcript for segmentation even if terminal `。` is hidden visually.
2. Bind words/characters to measured speech timestamps.
3. Segment by sentence and clause boundaries.
4. Lay out each cue as exactly one visual line per language; disable automatic wrapping. If it overflows, return to semantic segmentation and measured alignment rather than adding rows.
5. Run `scripts/validate_caption_semantics.py --strict --require-timing CAPTIONS.json` (add `--bilingual` for English original dialogue).
6. Review every warning together with the previous and next cue while listening at normal speed.
7. Inspect the longest rendered cue and at least five consecutive cue transitions. Check every cue for explicit line breaks, automatic wrapping and safe-width overflow; a wrapped line in either language is a P1 failure requiring repair.

Automatic validation is triage. A clean report does not replace listening and semantic review.

## 实际检查输入

交付检查使用同一份按时间排序的 JSON 数组。每项 start、end 为共用起止秒数，中文单语用 text 或 zh。英文原声段必填 zh 和 en。全英文原声用 --bilingual，混剪按原声区间给每条英文对白标 bilingual=true，依据原声账本另核对缺失的整条对白。不要给单语段留空 en。英文原声可使用独立子账本加 --bilingual 核验。

有实渲染测量时加 --require-layout，每项含 layout，键名对应 text 或 zh、en。每种语言的实测值形如 {"lines":1,"width_px":520,"safe_width_px":720}。不填猜测值。没有测量时必须另查实际导出画面，布局未验不得填通过。脚本只检查输入的数据，不证明翻译质量、实际播放或测量来源。
