#!/usr/bin/env python3
"""Flag high-risk Chinese caption boundaries in a JSON cue ledger."""

import argparse
import json
import math
import re
import sys
from pathlib import Path

END_PARTICLES = ("和", "与", "或", "但", "而", "所以", "因为", "如果", "虽然", "以及", "并且", "把", "被", "对", "向", "从", "由", "为", "在", "通过", "根据")
START_ORPHANS = ("的", "了", "着", "过", "吗", "呢", "而且", "但是", "所以", "然后", "而是", "那么")


def cue_list(payload):
    if isinstance(payload, list):
        return payload
    for key in ("cues", "captions", "subtitles", "items"):
        if isinstance(payload.get(key), list):
            return payload[key]
    raise ValueError("JSON must be a cue list or contain cues/captions/subtitles/items")


def text_of(cue):
    for key in ("zh", "text", "caption", "content"):
        if isinstance(cue.get(key), str):
            return cue[key].strip()
    return ""


def stripped(text):
    return re.sub(r"[\s\"'“”‘’（）()【】\[\]]+$", "", text)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("ledger", type=Path)
    parser.add_argument("--strict", action="store_true", help="exit 1 when warnings exist")
    parser.add_argument("--bilingual", action="store_true", help="Require zh and en on every English source cue")
    parser.add_argument("--require-timing", action="store_true", help="Require shared start/end seconds")
    parser.add_argument("--require-layout", action="store_true", help="Require measured per-language layout")
    args = parser.parse_args()
    payload = json.loads(args.ledger.read_text(encoding="utf-8"))
    if not isinstance(payload, (list,dict)):
        parser.error("expected a cue list or object")
    cues = cue_list(payload)
    if not all(isinstance(c,dict) for c in cues):
        parser.error("each cue must be an object")
    warnings = []
    if not cues:
        warnings.append({"cue": 0, "type": "empty-ledger"})
    require_both = args.bilingual or (isinstance(payload,dict) and payload.get("bilingual") is True)
    def number(value):
        return type(value) in (int,float) and math.isfinite(value)
    last_end = 0
    for index, cue in enumerate(cues):
        def warn(reason, field):
            warnings.append({"cue": index+1, "type": reason, "field": field})
        both = require_both or "en" in cue or cue.get("bilingual") is True
        if both:
            for key in ("zh","en"):
                value = cue.get(key)
                if not isinstance(value,str) or not value.strip():
                    warn("missing-language", key)
        for key in ("text","zh","en","content","caption"):
            value = cue.get(key)
            if isinstance(value,str) and re.search(r"[\r\n\v\f\x85\u2028\u2029]|\\[Nn]|<br\s*/?>",value,re.I):
                warn("explicit-line-break",key)
        if args.require_timing or any(k in cue for k in ("start","end","en_start","en_end","zh_start","zh_end")):
            a,b=cue.get("start"),cue.get("end")
            if not (number(a) and number(b) and 0<=a<b):
                warn("invalid-time","start/end")
            else:
                if a < last_end-1e-6: warn("overlap","start")
                last_end=max(last_end,b)
                for key in ("zh_start","zh_end","en_start","en_end"):
                    t=a if key.endswith("start") else b
                    if key in cue and (not number(cue[key]) or abs(cue[key]-t)>1e-6):
                        warn("unsynced",key)
        if args.require_layout or "layout" in cue:
            layout=cue.get("layout")
            for key in (("zh","en") if both else ("zh" if "zh" in cue else "text",)):
                box=layout.get(key) if isinstance(layout,dict) else None
                if not isinstance(box,dict):
                    warn("missing-layout",key)
                    continue
                w,safe=box.get("width_px"),box.get("safe_width_px")
                if type(box.get("lines")) is not int or box["lines"]!=1:
                    warn("wrapped",key)
                if not (number(w) and number(safe) and 0<w<=safe):
                    warn("layout-width",key)
        text = stripped(text_of(cue))
        if not text:
            warnings.append({"cue": index + 1, "type": "empty", "text": text})
            continue
        visible = text.rstrip("，,。！？；：?!;:")
        for token in END_PARTICLES:
            if visible.endswith(token):
                warnings.append({"cue": index + 1, "type": "high-risk-ending", "token": token, "text": text})
                break
        if index + 1 < len(cues):
            next_text = text_of(cues[index + 1]).lstrip("，,。！？；：?!;: ")
            for token in START_ORPHANS:
                if next_text.startswith(token):
                    warnings.append({"cue": index + 2, "type": "orphaned-opening", "token": token, "text": next_text})
                    break
        if len(visible) > 44:
            warnings.append({"cue": index + 1, "type": "layout-review", "characters": len(visible), "text": text})
    report = {"cue_count": len(cues), "warning_count": len(warnings), "warnings": warnings}
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 1 if args.strict and warnings else 0


if __name__ == "__main__":
    sys.exit(main())
