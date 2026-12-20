#!/usr/bin/env python3
"""Local source-led clipping. No network, telemetry or automatic model downloads."""
import argparse
import hashlib
import html
import importlib.util
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from urllib.parse import quote


class ClipError(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise ClipError(message)


def number(value, name):
    require(isinstance(value, (int, float)) and not isinstance(value, bool)
            and math.isfinite(value), f"{name}: expected a finite number")
    return float(value)


def digest(path):
    h = hashlib.sha256()
    with open(path, "rb") as stream:
        for chunk in iter(lambda: stream.read(4 * 1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def object_hash(obj):
    return hashlib.sha256(json.dumps(obj, ensure_ascii=False, sort_keys=True,
                                    separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def write_json(path, obj):
    write_text(path, json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False) + "\n")


def write_text(path, text):
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    # Exclusive creation: never silently replace media, a plan or review evidence.
    with p.open("x", encoding="utf-8") as stream:
        stream.write(text)


def binary(kind):
    name = os.environ.get("CLIPS_" + kind.upper())
    if not name:
        # Homebrew's full build includes libass but is commonly not on PATH.
        for prefix in ("/opt/homebrew/opt/ffmpeg-full/bin", "/usr/local/opt/ffmpeg-full/bin"):
            candidate = Path(prefix) / kind
            if candidate.is_file():
                name = str(candidate)
                break
    name = name or kind
    found = shutil.which(name)
    require(found, f"Missing {kind}; set CLIPS_{kind.upper()} to an installed binary")
    return found


def run(args, timeout=1800, cwd=None):
    result = subprocess.run([str(x) for x in args], capture_output=True, text=True,
                            timeout=timeout, cwd=cwd)
    require(result.returncode == 0, f"{args[0]} failed ({result.returncode}): {result.stderr[-5000:]}")
    return result


def probe(path):
    return json.loads(run([binary("ffprobe"), "-v", "error", "-show_streams",
                           "-show_format", "-of", "json", str(path)], timeout=60).stdout)


def stream_info(metadata):
    videos = [s for s in metadata["streams"] if s["codec_type"] == "video"
              and not s.get("disposition", {}).get("attached_pic")]
    require(videos, "No video stream")
    v = videos[0]
    audio = next((s for s in metadata["streams"] if s["codec_type"] == "audio"), None)
    rotation = float(v.get("tags", {}).get("rotate", 0))
    for entry in v.get("side_data_list", []):
        if "rotation" in entry:
            rotation = float(entry["rotation"])
    require(rotation % 360 == 0, "Normalize rotated media before ingest; crop coordinates are ambiguous")
    require(v.get("sample_aspect_ratio", "1:1") in ("1:1", "N/A"),
            "Normalize non-square source pixels before ingest")
    duration = float(metadata["format"]["duration"])
    require(math.isfinite(duration) and duration > 0, "Invalid media duration")
    return {"duration": duration, "width": v["width"], "height": v["height"],
            "video_index": v["index"], "audio_index": audio["index"] if audio else None,
            "video_duration": float(v.get("duration", duration)),
            "audio_duration": float(audio.get("duration", duration)) if audio else None,
            "video_start": float(v.get("start_time", 0)),
            "audio_start": float(audio.get("start_time", 0)) if audio else None}


def synchronized_source(source, fps=30):
    require(source.get("audio_index") is not None, "This source-led mode requires source audio")
    video_start = number(source.get("video_start", 0), "source.video_start")
    audio_start = number(source.get("audio_start", 0), "source.audio_start")
    # This simplified renderer separately resets timestamps. Do not erase meaningful
    # offsets; refuse such sources rather than silently retiming source speech.
    tolerance = min(1 / fps, .020)
    require(abs(video_start - audio_start) <= tolerance and
            abs(video_start) <= tolerance and abs(audio_start) <= tolerance,
            "Source audio/video starts differ or are nonzero; normalize to a verified common clock before clipping")


def allowed_keys(obj, allowed, name):
    require(isinstance(obj, dict), f"{name}: expected object")
    unknown = set(obj) - set(allowed)
    require(not unknown, f"{name}: unsupported fields {', '.join(sorted(unknown))}")


def validate_cues(cues, duration):
    require(isinstance(cues, list), "cues must be a list")
    previous, ids = 0., set()
    for i, cue in enumerate(cues):
        allowed_keys(cue, ("id", "start", "end", "text", "translation"), f"cue {i}")
        filled(cue.get("id"), f"cue {i}.id")
        require(cue["id"] not in ids, f"cue {i}: duplicate id")
        ids.add(cue["id"])
        start, end = number(cue.get("start"), "cue.start"), number(cue.get("end"), "cue.end")
        require(0 <= start < end <= duration + 1e-6, f"cue {i}: outside media")
        require(start >= previous - 1e-6, f"cue {i}: overlapping or unsorted cues")
        filled(cue.get("text"), f"cue {i}.text")
        if "translation" in cue:
            filled(cue["translation"], f"cue {i}.translation")
        previous = end


STAMP = r"(?:(\d+):)?(\d{2}):(\d{2})[.,](\d{3})"


def parse_stamp(value):
    match = re.fullmatch(STAMP, value.strip())
    require(match is not None, f"Invalid subtitle timestamp: {value}")
    h, m, s, ms = match.groups()
    require(int(m) < 60 and int(s) < 60, "Invalid subtitle minute/second")
    return int(h or 0) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000


def normalize_transcript(path, duration, offset=0):
    path = Path(path)
    if path.suffix.lower() == ".json":
        value = read_json(path)
        if isinstance(value, dict):
            raw = value.get("segments", value.get("cues"))
        else:
            raw = value
        require(isinstance(raw, list), "JSON needs segments/cues with start, end, text in seconds")
    else:
        require(path.suffix.lower() in (".srt", ".vtt"), "Use SRT, VTT or timestamped JSON")
        text = path.read_text(encoding="utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")
        raw = []
        for block in re.split(r"\n\s*\n", text):
            lines = block.strip().splitlines()
            timing = next((i for i, line in enumerate(lines) if "-->" in line), None)
            if timing is None:
                continue
            left, right = lines[timing].split("-->", 1)
            body = "\n".join(lines[timing + 1:]).strip()
            # Remove VTT formatting/timestamp tags, not spoken words.
            body = html.unescape(re.sub(r"<[^>]*>", "", body))
            raw.append({"start": parse_stamp(left), "end": parse_stamp(right.strip().split()[0]),
                        "text": body})
    require(raw, "Transcript has no timed cues")
    cues = []
    previous = 0.0
    for i, cue in enumerate(raw):
        require(isinstance(cue, dict), f"cue {i}: expected object")
        start = number(cue.get("start"), f"cue {i}.start") - offset
        end = number(cue.get("end"), f"cue {i}.end") - offset
        require(start >= -1e-6 and end > start and end <= duration + .05,
                f"cue {i}: range outside media or non-positive; verify source offset")
        require(start >= previous - 1e-6, f"cue {i}: overlap/rolling captions; resolve before editing")
        require(isinstance(cue.get("text"), str) and cue["text"].strip(), f"cue {i}: empty text")
        out = {"id": f"cue-{i+1:05d}", "start": max(0., start), "end": min(end, duration),
               "text": cue["text"].strip()}
        if "translation" in cue:
            require(isinstance(cue["translation"], str) and cue["translation"].strip(),
                    f"cue {i}: empty translation")
            out["translation"] = cue["translation"].strip()
        cues.append(out)
        previous = end
    return cues


def ingest(args):
    media = Path(args.media).resolve(strict=True)
    metadata = probe(media)
    info = stream_info(metadata)
    synchronized_source(info)
    source = {"path": str(media), "sha256": digest(media), **info}
    transcript = Path(args.transcript).resolve(strict=True)
    project = {"version": 1, "source": source,
               "transcript": {"path": str(transcript), "sha256": digest(transcript),
                              "source_offset_seconds": args.offset, "timing_status": "unverified"},
               "cues": normalize_transcript(transcript, info["duration"], args.offset)}
    write_json(args.out, project)
    return {"project": str(Path(args.out).resolve()), "cues": len(project["cues"]), "source": source}


def doctor(args):
    result = {"python": sys.version.split()[0], "network_calls": False}
    for kind in ("ffmpeg", "ffprobe"):
        try:
            result[kind] = run([binary(kind), "-version"], 30).stdout.splitlines()[0]
        except ClipError as error:
            result[kind] = str(error)
    try:
        filters = run([binary("ffmpeg"), "-hide_banner", "-filters"], 30).stdout
        result["filters"] = {f: bool(re.search(r"\s" + f + r"\s", filters))
                             for f in ("subtitles", "ass", "scdet", "blackdetect", "silencedetect")}
    except ClipError:
        result["filters"] = {}
    result["optional_modules"] = {m: importlib.util.find_spec(m) is not None
                                  for m in ("whisper", "cv2")}
    return result


def transcribe(args):
    require(Path(args.model_path).is_file(), "Provide an existing local Whisper .pt model; no download")
    require(not Path(args.out).exists(), "Transcript output exists")
    import whisper
    model = whisper.load_model(str(Path(args.model_path).resolve()))
    result = model.transcribe(str(Path(args.media).resolve(strict=True)), language=args.language,
                              word_timestamps=True, fp16=False, verbose=False)
    result["provenance"] = {"engine": "openai-whisper", "model_sha256": digest(args.model_path),
                            "media_sha256": digest(args.media), "timing_status": "unverified"}
    write_json(args.out, result)
    return {"transcript": str(args.out), "status": "needs_speech_verification"}


def context(args):
    project = read_json(args.project)
    duration = project["source"]["duration"]
    require(math.isfinite(args.padding) and args.padding >= 0, "Context padding must be non-negative")
    require(0 <= args.start < args.end <= duration, "Context range outside media")
    out = {"source_sha256": project["source"]["sha256"], "selected": [args.start, args.end],
           "context_range": [max(0, args.start - args.padding), min(duration, args.end + args.padding)],
           "cues": [c for c in project["cues"] if c["end"] > args.start - args.padding
                    and c["start"] < args.end + args.padding]}
    write_json(args.out, out)
    return out


def scan(args):
    """Bounded observable evidence for model inspection, never an emotion classifier."""
    media = Path(args.media).resolve(strict=True)
    info = stream_info(probe(media))
    require(math.isfinite(args.start) and math.isfinite(args.end)
            and 0 <= args.start < args.end <= info["duration"], "Scan range outside media")
    require(math.isfinite(args.step) and args.step > 0, "Scan step must be positive")
    count = math.ceil((args.end - args.start) / args.step)
    require(count <= 120, "Scan would exceed 120 frames; increase --step or narrow range")
    out = Path(args.out).resolve()
    require(not out.exists(), "Scan directory exists; choose a new path")
    out.mkdir(parents=True)
    observations = []
    for i in range(count):
        at = args.start + i * args.step
        frame = out / f"frame-{i:04d}.jpg"
        run([binary("ffmpeg"), "-hide_banner", "-nostdin", "-v", "error", "-ss", f"{at:.6f}",
             "-i", str(media), "-frames:v", "1", "-vf", "scale=960:960:force_original_aspect_ratio=decrease",
             "-q:v", "2", "-n", str(frame)], timeout=120)
        require(frame.is_file(), f"No decoded frame at {at}")
        observations.append({"source_second": at, "frame": frame.name, "sha256": digest(frame)})
    cmd = [binary("ffmpeg"), "-hide_banner", "-nostdin", "-v", "info", "-ss", str(args.start),
           "-t", str(args.end - args.start), "-i", str(media), "-vf", "scdet=threshold=10"]
    if info["audio_index"] is not None:
        cmd += ["-af", "silencedetect=n=-40dB:d=0.3,ebur128=framelog=quiet"]
    cmd += ["-f", "null", "-"]
    observed = run(cmd).stderr
    (out / "measurements.txt").write_text(observed, encoding="utf-8")
    record = {"source": str(media), "source_sha256": digest(media), "range": [args.start, args.end],
              "step_seconds": args.step, "frames": observations,
              "measurement_timebase": "local scan seconds; add range[0] for source time",
              "limitations": "Frames/cuts/loudness are observations only; sound, emotion, active speaker and continuous watch unverified"}
    write_json(out / "scan.json", record)
    return {"scan": str(out / "scan.json"), "frames": count}


def filled(value, name):
    require(isinstance(value, str) and value.strip(), f"Missing {name}")


def compile_plan(project, plan):
    allowed_keys(project, ("version", "source", "transcript", "cues"), "project")
    allowed_keys(plan, ("version", "clip_id", "title", "canvas", "editorial", "intervals", "allow_reorder"), "plan")
    require(project.get("version") == 1 and plan.get("version") == 1, "Unsupported project/plan version")
    editorial = plan.get("editorial", {})
    allowed_keys(editorial, ("viewer_reason", "promise", "payoff", "share_reason", "context_check", "opening_choice", "openings"), "editorial")
    for key in ("viewer_reason", "promise", "payoff", "share_reason", "context_check", "opening_choice"):
        filled(editorial.get(key), "editorial." + key)
    openings = editorial.get("openings", [])
    require(isinstance(openings, list) and len(openings) >= 2, "Compare at least two source-grounded openings")
    for opening in openings:
        allowed_keys(opening, ("source_start", "idea"), "opening")
        filled(opening.get("idea"), "opening.idea")
        require(0 <= number(opening.get("source_start"), "opening.source_start") < project["source"]["duration"],
                "Opening source time outside media")
    require(len({o["idea"].strip() for o in openings}) >= 2, "Openings must differ")
    canvas = plan.get("canvas", {})
    allowed_keys(canvas, ("width", "height", "fps"), "canvas")
    for key in ("width", "height", "fps"):
        require(isinstance(canvas.get(key), int) and not isinstance(canvas[key], bool), f"canvas.{key}: integer required")
    w, h, fps = (canvas[x] for x in ("width", "height", "fps"))
    require(2 <= w <= 7680 and 2 <= h <= 7680 and w % 2 == h % 2 == 0, "Canvas must be even, 2–7680 pixels")
    require(1 <= fps <= 60, "fps must be 1–60")
    source = project["source"]
    synchronized_source(source, fps)
    validate_cues(project["cues"], source["duration"])
    raw = plan.get("intervals", [])
    require(isinstance(raw, list) and 1 <= len(raw) <= 64, "Use 1–64 intervals")
    intervals, captions = [], []
    total_frames = 0
    for i, item in enumerate(raw):
        allowed_keys(item, ("start", "end", "why", "join_reason", "crop"), f"interval {i}")
        start = number(item.get("start"), f"interval {i}.start")
        end = number(item.get("end"), f"interval {i}.end")
        require(0 <= start < end <= source["duration"] + 1e-6, f"interval {i}: outside source")
        sf, ef = math.floor(start * fps + .5), math.floor(end * fps + .5)
        require(ef > sf and ef / fps <= source["duration"] + 1e-6, f"interval {i}: invalid frame-snapped range")
        start, end = sf / fps, ef / fps
        for kind in ("video", "audio"):
            available = source.get(kind + "_duration", source["duration"]) + source.get(kind + "_start", 0)
            require(end <= available + 1 / fps, f"interval {i}: exceeds {kind} stream duration")
        filled(item.get("why"), f"interval {i}.why")
        if i and sf != intervals[-1]["source_end_frame"]:
            filled(item.get("join_reason"), f"interval {i}.join_reason")
        if i and sf < intervals[-1]["source_end_frame"]:
            require(plan.get("allow_reorder") is True, "Source reorder needs allow_reorder and a join reason")
        for previous in intervals:
            require(min(ef, previous["source_end_frame"]) <= max(sf, previous["source_start_frame"]),
                    f"interval {i}: overlapping/repeated source range")
        crop = item.get("crop")
        if crop is not None:
            require(isinstance(crop, list) and len(crop) == 4 and all(type(x) is int for x in crop), "crop needs four pixel integers")
            x, y, cw, ch = crop
            require(x >= 0 and y >= 0 and cw > 0 and ch > 0 and x + cw <= source["width"]
                    and y + ch <= source["height"], "Crop exceeds source bounds")
            require(all(v % 2 == 0 for v in crop), "Use even crop coordinates and sizes")
            require(abs(cw / ch - w / h) < .002, "Crop aspect must match output canvas")
        interval = {"source_start_frame": sf, "source_end_frame": ef, "source_start": start,
                    "source_end": end, "output_start_frame": total_frames,
                    "output_end_frame": total_frames + ef - sf, "why": item["why"],
                    "join_reason": item.get("join_reason", "continuous"), "crop": crop}
        intervals.append(interval)
        for cue in project["cues"]:
            if cue["end"] <= start or cue["start"] >= end:
                continue
            require(cue["start"] >= start - 1e-6 and cue["end"] <= end + 1e-6,
                    f"interval {i} cuts through {cue['id']}; adjust boundary or resegment against actual speech")
            mapped = {"id": cue["id"], "start": total_frames / fps + cue["start"] - start,
                      "end": total_frames / fps + cue["end"] - start, "text": cue["text"]}
            if "translation" in cue:
                mapped["translation"] = cue["translation"]
            captions.append(mapped)
        total_frames += ef - sf
    filled(plan.get("title"), "title")
    filled(plan.get("clip_id"), "clip_id")
    timeline = {"version": 1, "clip_id": plan["clip_id"], "title": plan["title"], "source": source,
                "project_sha256": object_hash(project), "plan_sha256": object_hash(plan),
                "canvas": canvas, "editorial": editorial, "intervals": intervals, "captions": captions,
                "total_frames": total_frames, "duration": total_frames / fps, "status": "compiled_candidate"}
    timeline["integrity_sha256"] = object_hash(timeline)
    return timeline


def load_timeline(path):
    timeline = read_json(path)
    expected = timeline.pop("integrity_sha256", None)
    require(expected and object_hash(timeline) == expected, "Timeline changed; recompile the edit plan")
    timeline["integrity_sha256"] = expected
    source = timeline["source"]
    require(digest(source["path"]) == source["sha256"], "Source changed; re-ingest and recompile")
    return timeline


def timestamp(seconds, ass=False):
    units = 100 if ass else 1000
    n = round(seconds * units)
    h, n = divmod(n, 3600 * units)
    m, n = divmod(n, 60 * units)
    s, fraction = divmod(n, units)
    return (f"{h}:{m:02}:{s:02}.{fraction:02}" if ass
            else f"{h:02}:{m:02}:{s:02},{fraction:03}")


def subtitle_text(cue):
    return cue.get("translation", "") + ("\n" if "translation" in cue else "") + cue["text"]


def subtitles(timeline):
    srt, lines = [], []
    w, h = timeline["canvas"]["width"], timeline["canvas"]["height"]
    font_size = max(18, round(h * .043))
    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {w}
PlayResY: {h}
WrapStyle: 0
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Arial,{font_size},&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,2,{round(w*.1)},{round(w*.1)},{round(h*.12)},1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    for i, cue in enumerate(timeline["captions"], 1):
        text = subtitle_text(cue)
        require(round(cue["end"] * 1000) > round(cue["start"] * 1000), "Subtitle shorter than SRT precision")
        srt.append(f"{i}\n{timestamp(cue['start'])} --> {timestamp(cue['end'])}\n{text}\n")
        def safe_text(value):
            return value.replace("\\", "＼").replace("{", "｛").replace("}", "｝").replace("\r", "").replace("\n", r"\N")
        safe = safe_text(cue["text"])
        if "translation" in cue:
            safe = safe_text(cue["translation"]) + r"\N" + "{\\fs" + str(round(font_size * .75)) + "}" + safe
        require(timestamp(cue["start"], True) != timestamp(cue["end"], True), "Subtitle shorter than ASS precision; resegment")
        lines.append(f"Dialogue: 0,{timestamp(cue['start'], True)},{timestamp(cue['end'], True)},Default,,0,0,0,,{safe}")
    return "\n".join(srt), header + "\n".join(lines) + "\n"


def render(args):
    timeline_path = Path(args.timeline).resolve(strict=True)
    timeline = load_timeline(timeline_path)
    output = Path(args.out).resolve()
    house = (Path.home() / "Documents/ObsidianVault/MuskKnowledgeLab/07 Production/马斯克视频").resolve()
    scope = getattr(args, "scope", None)
    house_job = any(house in p.parents for p in (timeline_path, output))
    if house_job and scope is None:
        raise ClipError("House renders require --scope public, member or internal")
    audit = None
    if scope == "public":
        gate = Path(__file__).resolve().parents[2] / "produce-social-video/scripts/public_preflight.py"
        spec = importlib.util.spec_from_file_location("public_preflight", gate)
        module = importlib.util.module_from_spec(spec)
        try:
            spec.loader.exec_module(module)
            audit = module.verify(timeline_path, "timeline")
        except (OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
            raise ClipError(f"public clip preflight: {exc}") from exc
    require(output.suffix.lower() == ".mp4", "Output must be .mp4")
    receipt_path = Path(str(output) + ".receipt.json")
    srt_path, ass_path = output.with_suffix(".srt"), output.with_suffix(".ass")
    ffmpeg = binary("ffmpeg")
    renderer = run([ffmpeg, "-version"], 30).stdout.splitlines()[0]
    key = object_hash({"timeline": timeline["integrity_sha256"], "renderer": renderer,
                       "burn_captions": args.burn_captions, "implementation": digest(__file__)})
    if args.reuse and receipt_path.exists():
        receipt = read_json(receipt_path)
        require(receipt.get("scope") == scope and receipt.get("editorial_review") == audit,
                "Scope or review changed; use a new output path")
        require(receipt.get("render_key") == key, "Cache settings changed; use a new output path")
        verify_receipt(receipt_path)
        return {"reused": True, "receipt": str(receipt_path)}
    for p in (output, srt_path, ass_path, receipt_path):
        require(not p.exists(), f"Output already exists: {p}")
    output.parent.mkdir(parents=True, exist_ok=True)
    source, canvas = timeline["source"], timeline["canvas"]
    w, h, fps = (canvas[k] for k in ("width", "height", "fps"))
    synchronized_source(stream_info(probe(source["path"])), fps)
    srt, ass = subtitles(timeline)
    with tempfile.TemporaryDirectory(prefix="local-clips-", dir=output.parent) as temporary:
        temp = Path(temporary)
        (temp / "captions.ass").write_text(ass, encoding="utf-8")
        cmd = [ffmpeg, "-hide_banner", "-nostdin", "-v", "error", "-n"]
        filters = []
        for i, interval in enumerate(timeline["intervals"]):
            duration = (interval["source_end_frame"] - interval["source_start_frame"]) / fps
            cmd += ["-ss", f"{interval['source_start']:.9f}", "-t", f"{duration:.9f}", "-i", source["path"]]
            crop = interval["crop"]
            geometry = (f"crop={crop[2]}:{crop[3]}:{crop[0]}:{crop[1]},scale={w}:{h}" if crop else
                        f"scale={w}:{h}:force_original_aspect_ratio=decrease:force_divisible_by=2,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2")
            filters.append(f"[{i}:{source['video_index']}]setpts=PTS-STARTPTS,{geometry},setsar=1,fps={fps},"
                           f"trim=end_frame={interval['source_end_frame']-interval['source_start_frame']},format=yuv420p[v{i}]")
            filters.append(f"[{i}:{source['audio_index']}]asetpts=PTS-STARTPTS,aresample=48000,"
                           f"aformat=sample_fmts=fltp:channel_layouts=stereo,atrim=duration={duration:.9f}[a{i}]")
        pairs = "".join(f"[v{i}][a{i}]" for i in range(len(timeline["intervals"])))
        filters.append(f"{pairs}concat=n={len(timeline['intervals'])}:v=1:a=1[visual][audio]")
        visual = "[visual]"
        if args.burn_captions:
            filters.append("[visual]ass=filename=captions.ass[captioned]")
            visual = "[captioned]"
        (temp / "graph.txt").write_text(";\n".join(filters), encoding="utf-8")
        cmd += ["-filter_complex", ";\n".join(filters), "-map", visual, "-map", "[audio]",
                "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                "-r", str(fps), "-g", str(fps), "-c:a", "aac", "-b:a", "192k",
                "-t", str(timeline["duration"]), "-movflags", "+faststart", str(temp / "encoded.mp4")]
        run(cmd, cwd=temp)
        encoded = temp / "encoded.mp4"
        measured = stream_info(probe(encoded))
        require(abs(measured["duration"] - timeline["duration"]) <= min(2 / fps, .067),
                "Encoded duration differs from timeline; output retained only in temporary workspace")
        # Hard-link exclusive creation prevents a race from replacing another process's file.
        os.link(encoded, output)
    write_text(srt_path, srt)
    write_text(ass_path, ass)
    receipt = {"version": 1, "status": "candidate_needs_review", "render_key": key,
               "renderer": renderer, "burn_captions": args.burn_captions,
               "timeline_path": str(timeline_path), "timeline_sha256": digest(timeline_path),
               "output_path": str(output), "output_sha256": digest(output),
               "sidecars": [{"path": str(p), "sha256": digest(p)} for p in (srt_path, ass_path)],
               "measured": measured, "expected_duration": timeline["duration"], "canvas": canvas}
    receipt["scope"] = scope
    if audit:
        receipt["editorial_review"] = audit
    write_json(receipt_path, receipt)
    return {"receipt": str(receipt_path), "output": str(output), "status": receipt["status"]}


def verify_receipt(path):
    receipt = read_json(path)
    for name in ("output", "timeline"):
        require(digest(receipt[name + "_path"]) == receipt[name + "_sha256"], f"{name} changed since rendering")
    for item in receipt["sidecars"]:
        require(digest(item["path"]) == item["sha256"], "Subtitle sidecar changed since rendering")
    return receipt


def qa(args):
    receipt_path = Path(args.receipt).resolve(strict=True)
    receipt = verify_receipt(receipt_path)
    file = receipt["output_path"]
    measured = stream_info(probe(file))
    ffmpeg = binary("ffmpeg")
    # Decode all streams once, collecting diagnostics in the same pass.
    result = run([ffmpeg, "-hide_banner", "-nostdin", "-v", "info", "-xerror", "-i", file,
                  "-vf", "blackdetect=d=0.15:pix_th=0.10", "-af", "silencedetect=n=-40dB:d=0.4",
                  "-f", "null", "-"])
    tolerance = min(2 / receipt["canvas"]["fps"], .067)
    checks = {"full_decode": True,
              "dimensions": (measured["width"], measured["height"]) ==
                            (receipt["canvas"]["width"], receipt["canvas"]["height"]),
              "duration": abs(measured["duration"] - receipt["expected_duration"]) <= tolerance,
              "av_duration": abs(measured["video_duration"] - measured["audio_duration"]) <= tolerance,
              "av_start": abs(measured["video_start"] - measured["audio_start"]) <= tolerance}
    report = {"version": 1, "receipt_sha256": digest(receipt_path),
              "output_sha256": receipt["output_sha256"], "timeline_sha256": receipt["timeline_sha256"],
              "checks": checks, "passed": all(checks.values()), "measured": measured,
              "diagnostics": [line for line in result.stderr.splitlines()
                              if "black_start:" in line or "silence_" in line],
              "perceptual_review": "unverified; diagnostics do not prove listening, watch or editorial quality"}
    write_json(args.out, report)
    return report


REVIEW_CHECKS = ("full_audio_listen", "full_video_watch", "source_fidelity", "caption_accuracy",
                 "framing_readability", "editorial_payoff")


def release_check(args):
    receipt = verify_receipt(args.receipt)
    if receipt.get("scope") == "internal":
        raise ClipError("Internal tests cannot receive release clearance")
    if receipt.get("scope") == "public":
        evidence = receipt.get("editorial_review") or {}
        require(evidence.get("sha256") and digest(Path(evidence["record"])) == evidence["sha256"],
                "Missing or changed public review")
    report, review = read_json(args.qa), read_json(args.review)
    require(report.get("receipt_sha256") == digest(args.receipt), "QA is bound to a different receipt")
    require(report.get("passed") is True and isinstance(report.get("checks"), dict)
            and all(report["checks"].get(k) is True for k in
                    ("full_decode", "dimensions", "duration", "av_duration", "av_start")), "Technical QA incomplete/failed")
    for field in ("output_sha256", "timeline_sha256"):
        require(report.get(field) == receipt[field] and review.get(field) == receipt[field],
                f"Stale QA/review: {field} mismatch")
    filled(review.get("reviewer"), "reviewer")
    require(review.get("independent") is True, "Independent review not recorded")
    for key in REVIEW_CHECKS:
        item = review.get("checks", {}).get(key, {})
        require(item.get("status") == "passed", f"Review incomplete/failed: {key}")
        filled(item.get("evidence"), key + ".evidence")
    return {"status": "recorded_checks_complete", "output_sha256": receipt["output_sha256"],
            "notice": "Checks validate records and hashes, not truth of human attestations; no publication performed"}


def gallery(args):
    output = Path(args.out).resolve()
    cards = []
    for receipt_path in args.receipts:
        receipt = verify_receipt(receipt_path)
        timeline = read_json(receipt["timeline_path"])
        relative = quote(os.path.relpath(receipt["output_path"], output.parent), safe="/")
        ranges = ", ".join(f"{x['source_start']:.3f}–{x['source_end']:.3f}s" for x in timeline["intervals"])
        cards.append(f"<article><h2>{html.escape(timeline['title'])}</h2>"
                     f'<video controls preload="metadata" src="{relative}"></video>'
                     f"<p>源区间：{html.escape(ranges)}</p><p>{html.escape(timeline['editorial']['viewer_reason'])}</p>"
                     "<p>候选版：真实听审与连续观看以独立记录为准</p></article>")
    write_text(output, '<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>切片预览</title>'
               '<style>body{font:18px system-ui;max-width:960px;margin:32px auto;padding:0 20px}'
               'video{width:100%;max-height:75vh;background:#111}article{margin-bottom:40px}</style>'
               '<h1>本地切片候选</h1>' + "".join(cards) + '</html>')
    return {"gallery": str(output), "count": len(cards)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("doctor")
    p = sub.add_parser("ingest")
    p.add_argument("--media", required=True)
    p.add_argument("--transcript", required=True)
    p.add_argument("--offset", type=float, default=0)
    p.add_argument("--out", required=True)
    p = sub.add_parser("transcribe")
    p.add_argument("--media", required=True)
    p.add_argument("--model-path", required=True)
    p.add_argument("--language")
    p.add_argument("--out", required=True)
    p = sub.add_parser("context")
    p.add_argument("--project", required=True)
    p.add_argument("--start", type=float, required=True)
    p.add_argument("--end", type=float, required=True)
    p.add_argument("--padding", type=float, default=15)
    p.add_argument("--out", required=True)
    p = sub.add_parser("compile")
    p.add_argument("--project", required=True)
    p.add_argument("--plan", required=True)
    p.add_argument("--out", required=True)
    p = sub.add_parser("scan")
    p.add_argument("--media", required=True)
    p.add_argument("--start", type=float, required=True)
    p.add_argument("--end", type=float, required=True)
    p.add_argument("--step", type=float, default=3)
    p.add_argument("--out", required=True)
    for name in ("render",):
        p = sub.add_parser(name)
        p.add_argument("--timeline", required=True)
        p.add_argument("--out", required=True)
        p.add_argument("--scope", choices=["public", "member", "internal"])
        p.add_argument("--burn-captions", action="store_true")
        p.add_argument("--reuse", action="store_true")
    p = sub.add_parser("qa")
    p.add_argument("--receipt", required=True)
    p.add_argument("--out", required=True)
    p = sub.add_parser("release-check")
    p.add_argument("--receipt", required=True)
    p.add_argument("--qa", required=True)
    p.add_argument("--review", required=True)
    p = sub.add_parser("gallery")
    p.add_argument("--receipts", nargs="+", required=True)
    p.add_argument("--out", required=True)
    args = parser.parse_args()
    try:
        if args.command == "compile":
            timeline = compile_plan(read_json(args.project), read_json(args.plan))
            write_json(args.out, timeline)
            result = {"timeline": str(args.out), "duration": timeline["duration"], "captions": len(timeline["captions"])}
        else:
            result = globals()[args.command.replace("-", "_")](args)
        print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))
    except (ClipError, OSError, KeyError, TypeError, json.JSONDecodeError, subprocess.TimeoutExpired, ImportError) as error:
        print(json.dumps({"error": str(error)}, ensure_ascii=False), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
