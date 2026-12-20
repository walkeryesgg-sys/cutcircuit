"""Verify an editorial record against immutable inputs, not the merits of its claims."""
import argparse
import hashlib
import json
import re
from pathlib import Path


def sha(path):
    if not path.is_file() or not path.stat().st_size:
        raise ValueError(f"missing or empty input: {path}")
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _file(base, name, field):
    if not isinstance(name, str) or not name.strip() or "#" in name:
        raise ValueError(f"{field}: separate plain-text file required")
    return base / name


def _words(path):
    # Ignore layout between Chinese characters while preserving word boundaries
    # (e.g. "now here" and "nowhere") and separators within numbers.
    raw = path.read_text(encoding="utf-8-sig")
    content = re.sub(r"(?<=[a-zA-Z0-9])\s+(?=[a-zA-Z0-9])", " ", raw.strip())
    content = re.sub(r"(?<![a-zA-Z0-9])\s+|\s+(?![a-zA-Z0-9])", "", content)
    if not content:
        raise ValueError(f"empty narration: {path}")
    return content


def _copy_inputs(data, base, hashes):
    pp = data["preproduction"]
    artifacts = pp["artifacts"]
    mode = pp.get("copy_mode")
    if mode == "create":
        if artifacts.get("original") or pp.get("original_sha256") or pp.get("rewrite_authorization"):
            raise ValueError("supplied copy requires locked or rewrite mode")
        return
    if mode not in ("locked", "rewrite"):
        raise ValueError("preproduction.copy_mode required: create, locked or rewrite")
    src = _file(base, artifacts.get("original"), "original")
    dst = _file(base, artifacts.get("script"), "script")
    if src.resolve() == dst.resolve():
        raise ValueError("preserve an independent original before editing")
    hashes["original"] = sha(src)
    if hashes["original"] != pp.get("original_sha256"):
        raise ValueError("original_sha256 mismatch: check the supplied original")
    original, script = _words(src), _words(dst)
    if mode == "locked" and original != script:
        raise ValueError("locked narration differs from supplied original")
    if mode == "rewrite":
        permission = pp.get("rewrite_authorization")
        if not isinstance(permission, str) or permission.strip().casefold() in {
                "", "yes", "true", "ok", "todo", "n/a", "待填", "待确认", "未授权", "制作", "..."}:
            raise ValueError("rewrite_authorization: quote the user's actual editing permission")


def inputs(path, kind):
    path = Path(path).resolve()
    hashes = {kind: sha(path)}
    if kind == "brief":
        data = json.loads(path.read_text(encoding="utf-8"))
        for key in ("plan", "script", "shot_list", "storyboard"):
            name = data["preproduction"]["artifacts"][key]
            hashes[key] = sha(path.parent / name.split("#", 1)[0])
        if data.get("creative", {}).get("program_type") == "public_story":
            _copy_inputs(data, path.parent, hashes)
    elif kind != "timeline":
        raise ValueError("unsupported binding")
    return hashes


def verify(path, kind, review_path=None, *, tts_text=None):
    path = Path(path).resolve()
    review_path = Path(review_path) if review_path else path.with_suffix(".review.json")
    expected = inputs(path, kind)
    review = json.loads(review_path.read_text(encoding="utf-8"))
    if not isinstance(review, dict) or review.get("bindings") != expected:
        raise ValueError("missing or stale editorial bindings")
    if review.get("decision") != "advance" or review.get("independent") is not True:
        raise ValueError("independent editorial clearance missing")
    if review.get("unresolved") != []:
        raise ValueError("unresolved objections or missing unresolved list")
    fields = ("author", "reviewer", "comparison", "new_evidence", "source_locator",
              "why_now", "opening", "first_exit", "payoff", "forward_to", "countercase")
    seen = set()
    for key in fields:
        value = review.get(key)
        if not isinstance(value, str) or value.strip().casefold() in {
                "", "todo", "n/a", "tbd", "待填", "未验证", "待确认", "无", "通过", "ok", "..."}:
            raise ValueError(f"missing editorial evidence: {key}")
        value = value.strip().casefold()
        if value in seen:
            raise ValueError(f"duplicate identity or evidence: {key}")
        seen.add(value)
    result = {"record": str(review_path.resolve()), "sha256": sha(review_path), "bindings": expected}
    if tts_text is not None:
        if kind != "brief":
            raise ValueError("--tts-text requires a production brief")
        pp = json.loads(path.read_text(encoding="utf-8"))["preproduction"]
        script = _file(path.parent, pp["artifacts"]["script"], "script")
        if _words(Path(tts_text)) != _words(script):
            raise ValueError("TTS queue differs from independently reviewed script")
        result["tts_sha256"] = sha(Path(tts_text))
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("kind", choices=["brief", "timeline"])
    parser.add_argument("file", type=Path)
    parser.add_argument("--bindings", action="store_true", help="Display input hashes only")
    parser.add_argument("--tts-text", type=Path, help="Compare the exported TTS queue text with the reviewed script")
    args = parser.parse_args()
    if args.tts_text and args.bindings:
        parser.error("--tts-text must run the full review check, without --bindings")
    try:
        result = inputs(args.file, args.kind) if args.bindings else verify(args.file, args.kind, tts_text=args.tts_text)
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
        raise SystemExit(f"Editorial preflight failed: {exc}") from exc
    print(json.dumps(result, ensure_ascii=False, indent=2))
