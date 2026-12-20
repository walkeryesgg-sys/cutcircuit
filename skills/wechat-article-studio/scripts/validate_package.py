#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import re
import sys
from pathlib import Path


REQUIRED_FRONTMATTER = {
    "type",
    "channel",
    "status",
    "title",
    "description",
    "cover",
    "cover_text",
}


def parse_frontmatter(text: str) -> dict[str, str]:
    if not text.startswith("---\n"):
        return {}
    end = text.find("\n---\n", 4)
    if end < 0:
        return {}
    values: dict[str, str] = {}
    for line in text[4:end].splitlines():
        match = re.match(r"^([a-zA-Z_][\w-]*):\s*(.*)$", line)
        if match:
            values[match.group(1)] = match.group(2).strip().strip("\"'")
    return values


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("package", type=Path)
    args = parser.parse_args()
    root = args.package.expanduser().resolve()
    errors: list[str] = []

    articles = sorted(root.glob("*-正文.md"))
    metadata_files = sorted(root.glob("*-发布信息.md"))
    scorecard_files = sorted(root.glob("*-内容自检.md"))
    prompts = sorted((root / "covers" / "prompts").glob("*-封面提示词.md"))
    covers = sorted((root / "covers").glob("*-封面.png"))
    article = articles[0] if len(articles) == 1 else root / "<unique>-正文.md"
    metadata = (
        metadata_files[0]
        if len(metadata_files) == 1
        else root / "<unique>-发布信息.md"
    )
    scorecard = (
        scorecard_files[0]
        if len(scorecard_files) == 1
        else root / "<unique>-内容自检.md"
    )
    prompt = (
        prompts[0]
        if len(prompts) == 1
        else root / "covers" / "prompts" / "<unique>-封面提示词.md"
    )
    cover = (
        covers[0]
        if len(covers) == 1
        else root / "covers" / "<unique>-封面.png"
    )

    for path in (article, metadata, scorecard, prompt, cover):
        if not path.is_file() or path.stat().st_size == 0:
            errors.append(f"missing or empty: {path.relative_to(root)}")

    if article.is_file():
        frontmatter = parse_frontmatter(article.read_text(encoding="utf-8"))
        missing = sorted(REQUIRED_FRONTMATTER - frontmatter.keys())
        if missing:
            errors.append(f"article frontmatter missing: {', '.join(missing)}")
        cover_text = frontmatter.get("cover_text", "")
        if not 4 <= len(cover_text) <= 10:
            errors.append("cover_text must contain 4–10 characters")
        description = frontmatter.get("description", "")
        if not 60 <= len(description) <= 100:
            errors.append("description should contain 60–100 characters")

    if scorecard.is_file():
        score_text = scorecard.read_text(encoding="utf-8")

        def field(label: str) -> str:
            pattern = rf"^[ \t]*(?:[-*][ \t]+)?{re.escape(label)}[ \t]*[：:][ \t]*(.*)$"
            matches = re.findall(pattern, score_text, re.M)
            return matches[0].strip() if len(matches) == 1 else ""

        for label in ("合规闸门", "无AI腔检查", "读者视角与连续阅读"):
            if field(label).upper() != "PASS":
                errors.append(f"{label} must be PASS")
        if article.is_file():
            digest = hashlib.sha256(article.read_bytes()).hexdigest()
            if field("正文SHA256").lower() != digest:
                errors.append("正文SHA256 missing or stale, review the current article")

        sections = re.findall(r"^##[ \t]+公众号评分[ \t]*\n(.*?)(?=^##[ \t]|\Z)",
                            score_text, re.M | re.S)
        table = sections[0] if len(sections) == 1 else ""
        rows = [
            line.strip()[1:-1].split("|", 3)
            for line in table.splitlines()
            if line.strip().startswith("|") and line.strip().endswith("|")
        ]
        subtotal = 0
        for label in ("标题与首屏兑现", "持续阅读", "阅读爽感与作者判断", "自然传播", "证据与边界"):
            found = [[c.strip() for c in row] for row in rows if row[0].strip() == label]
            if len(found) != 1 or len(found[0]) != 4:
                errors.append(f"expected one score and evidence row for {label}")
                continue
            _, points, maximum, proof = found[0]
            if maximum != "20" or not re.fullmatch(r"1[6-9]|20", points):
                errors.append(f"{label} must be 16–20 out of 20")
            else:
                subtotal += int(points)
            if proof.strip("| ") in {"", "...", "…", "待填", "待核实", "<证据>", "-"}:
                errors.append(f"missing evidence for {label}")
        total = re.fullmatch(r"(\d{1,3})\s*/\s*100", field("公众号总分"))
        if not total or int(total[1]) != subtotal or subtotal < 85:
            errors.append("公众号总分 must equal the five scores and reach 85/100")
        if not re.fullmatch(r"[0-3]", field("修订轮次")):
            errors.append("修订轮次 must be 0–3")

    if errors:
        print("INVALID")
        for error in errors:
            print(f"- {error}")
        return 1

    print(f"VALID: {root}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
