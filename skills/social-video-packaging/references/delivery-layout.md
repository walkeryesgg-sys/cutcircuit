# 硬核火星人发布包：统一位置与命名

This is the MuskKnowledgeLab workspace convention, not a universal requirement for other users. A user-specified destination takes priority.

Reuse the existing registered content directory. For a new item, use `07 Production/<栏目>/YYYY-MM-DD-<主题>/`. Keep the original topic/date path stable during revisions. Latest deliverables always have this entry point:

```text
<单条内容目录>/发布包/
  成片.mp4                 # finished video or relative link to the existing master, when available
  发布信息.txt             # platform titles, descriptions, topics, and CTA
  视频号发布文案.txt        # copy-ready primary platform text, when requested
  封面/
    封面-16x9.png
    封面-4x3.png
    封面-3x4.png
```

Use stable filenames for the latest accepted/requested replacement; do not add timestamps, v2/final/latest suffixes, or alternative release folders to this public entry point. Keep generation prompts, source evidence, hashes, and necessary revision history in the existing internal production record. Archive superseded covers there rather than mixing them with the current upload files. Preserve source media and rebuild dependencies.

At delivery, link the current `发布包/` and the requested files, not an internal render/version directory. If retaining an earlier publishing document, clearly point it to the new canonical package so two documents do not both appear current. Validate that package links resolve. Update only changed deliverables: a cover revision does not require rerendering or reviewing unchanged video/audio.
