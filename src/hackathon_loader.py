"""Load 山城數位黑客松 sessions from Markdown files.

Add a session by copying an existing file in content/hackathon/sessions/.
Required shape is documented in the repository README.
"""

from __future__ import annotations

from pathlib import Path

from markup import h3, join, p, todo, ul


def load_series(folder: Path) -> tuple[dict, list[dict]]:
    series = _parse_series((folder / "series.md").read_text(encoding="utf-8"))
    sessions = []
    for path in sorted((folder / "sessions").glob("*.md")):
        sessions.append(_parse_session(path.read_text(encoding="utf-8"), path.name))
    sessions.sort(key=lambda item: item["order"])
    return series, sessions


def _parse_series(text: str) -> dict:
    meta, body = _split_frontmatter(text)
    paragraphs = [block.strip() for block in body.strip().split("\n\n") if block.strip()]
    return {
        "title": meta["title"],
        "instructor": meta["instructor"],
        "paragraphs": paragraphs,
    }


def _parse_session(text: str, filename: str) -> dict:
    meta, body = _split_frontmatter(text)
    sections = _split_h2(body)
    for name in ("概念", "技術拆解", "課程"):
        if name not in sections:
            raise SystemExit(f"{filename} 缺少 ## {name}")
    concept = _parse_concept(sections["概念"])
    flow_caption, flow, table = _parse_tech(sections["技術拆解"])
    course = _parse_course(sections["課程"], meta)
    extension = _parse_extension(sections["延伸"]) if "延伸" in sections else None
    required = ("slug", "code", "order", "year", "audience_tag", "title", "summary", "instructor", "tone", "course_id")
    missing = [key for key in required if key not in meta]
    if missing:
        raise SystemExit(f"{filename} 缺少欄位：{', '.join(missing)}")
    return {
        "slug": meta["slug"],
        "code": meta["code"],
        "order": int(meta["order"]),
        "year": meta["year"],
        "audience_tag": meta["audience_tag"],
        "title": meta["title"],
        "summary": meta["summary"],
        "instructor": meta["instructor"],
        "tone": meta["tone"],
        "lead": concept["lead"],
        "notice": concept["notice"],
        "concept_html": concept["html"],
        "flow_caption": flow_caption,
        "flow": flow,
        "table": table,
        "course": course,
        "extension": extension,
    }


def _parse_concept(text: str) -> dict:
    lines = text.strip().splitlines()
    lead = notice = ""
    blocks: list[tuple[str, list[str]]] = []
    current = None
    bucket: list[str] = []

    def flush() -> None:
        nonlocal current, bucket
        if current:
            blocks.append((current, bucket))
        current = None
        bucket = []

    for raw in lines:
        line = raw.strip()
        if line.startswith("lead:"):
            lead = line.split(":", 1)[1].strip()
            continue
        if line.startswith("notice:"):
            notice = line.split(":", 1)[1].strip()
            continue
        if line.startswith("### "):
            flush()
            current = line[4:].strip()
            continue
        if current and line:
            bucket.append(line)
    flush()
    if not lead or not notice:
        raise SystemExit("概念需要 lead: 與 notice:")
    parts = []
    for title, content in blocks:
        parts.append(h3(title))
        if title == "待補":
            for item in content:
                text_item = item[2:].strip() if item.startswith("- ") else item
                parts.append(todo(text_item))
            continue
        paras, items = _paragraphs_and_items(content)
        parts.extend(paras)
        if items:
            parts.append(ul(items))
    return {"lead": lead, "notice": notice, "html": join(*parts)}


def _parse_tech(text: str) -> tuple[str, list[tuple[str, str]], list[tuple[str, str, str, str]]]:
    caption = ""
    flow: list[tuple[str, str]] = []
    table: list[tuple[str, str, str, str]] = []
    mode = None
    for raw in text.splitlines():
        line = raw.strip()
        if line.startswith("caption:"):
            caption = line.split(":", 1)[1].strip()
            continue
        if line.startswith("### "):
            title = line[4:].strip()
            mode = "flow" if title == "流程" else "table" if title == "技術表" else None
            continue
        if not line or mode is None:
            continue
        if mode == "flow" and line.startswith("- "):
            label, detail = line[2:].split("|", 1)
            flow.append((label.strip(), detail.strip()))
        elif mode == "table" and line.startswith("|"):
            cells = [cell.strip() for cell in line.strip("|").split("|")]
            if not cells or set(cells[0]) <= {"-", " "}:
                continue
            if cells[0] == "層級":
                continue
            if len(cells) != 4:
                raise SystemExit(f"技術表需要 4 欄：{line}")
            table.append((cells[0], cells[1], cells[2], cells[3]))
    if not caption or not flow or not table:
        raise SystemExit("技術拆解需要 caption、流程與技術表")
    return caption, flow, table


def _parse_course(text: str, meta: dict) -> dict:
    fields: dict[str, str] = {}
    outcomes: list[str] = []
    episodes: list[dict] = []
    mode = "meta"
    current: dict | None = None
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("### "):
            title = line[4:].strip()
            mode = "outcomes" if title == "學習目標" else "episodes" if title == "集數" else "meta"
            continue
        if line.startswith("#### "):
            if current:
                episodes.append(current)
            number, title, length = [part.strip() for part in line[5:].split("|")]
            current = {"n": number, "title": title, "length": length, "points": "", "visual": "", "exercise": ""}
            mode = "episode"
            continue
        if mode == "meta" and ":" in line:
            key, value = line.split(":", 1)
            fields[key.strip()] = value.strip()
            continue
        if mode == "outcomes" and line.startswith("- "):
            outcomes.append(line[2:].strip())
            continue
        if mode == "episode" and current is not None:
            for key, label in (("points", "重點："), ("visual", "畫面："), ("exercise", "練習：")):
                if line.startswith(label):
                    current[key] = line[len(label):].strip()
    if current:
        episodes.append(current)
    for episode in episodes:
        if not episode["points"] or not episode["visual"] or not episode["exercise"]:
            raise SystemExit(f"集數缺少欄位：{episode['title']}")
    return {
        "id": meta["course_id"],
        "code": meta["code"],
        "audience_tag": meta["audience_tag"],
        "product": "山城數位黑客松",
        "group": "hands",
        "project_slug": "hands",
        "title": fields["title"],
        "summary": fields["summary"],
        "audience": fields["audience"],
        "prereq": fields["prereq"],
        "outcomes": outcomes,
        "length": fields["length"],
        "note": fields["note"],
        "downloads": fields["downloads"],
        "episodes": episodes,
        "extra_html": "",
        "back_href": f"projects/hands/{meta['slug']}.html",
        "back_label": "回到這一場",
    }


def _parse_extension(text: str) -> dict:
    lead = ""
    episodes: list[dict] = []
    current: dict | None = None
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("lead:"):
            lead = line.split(":", 1)[1].strip()
            continue
        if line.startswith("#### "):
            if current:
                episodes.append(current)
            number, title, length = [part.strip() for part in line[5:].split("|")]
            current = {"n": number, "title": title, "length": length, "points": "", "visual": "", "exercise": ""}
            continue
        if current is not None:
            for key, label in (("points", "重點："), ("visual", "畫面："), ("exercise", "練習：")):
                if line.startswith(label):
                    current[key] = line[len(label):].strip()
    if current:
        episodes.append(current)
    if not lead or not episodes:
        raise SystemExit("延伸需要 lead: 與至少一集")
    for episode in episodes:
        if not episode["points"] or not episode["visual"] or not episode["exercise"]:
            raise SystemExit(f"延伸集數缺少欄位：{episode['title']}")
    return {"lead": lead, "episodes": episodes}


def _paragraphs_and_items(lines: list[str]) -> tuple[list[str], list[str]]:
    paragraphs = []
    items = []
    for line in lines:
        if line.startswith("- "):
            items.append(line[2:].strip())
        else:
            paragraphs.append(p(line))
    return paragraphs, items


def _split_frontmatter(text: str) -> tuple[dict[str, str], str]:
    if not text.startswith("---\n"):
        raise SystemExit("Markdown 需要以 --- 開頭的欄位區")
    _, front, body = text.split("---", 2)
    meta = {}
    for line in front.strip().splitlines():
        if not line.strip():
            continue
        key, value = line.split(":", 1)
        meta[key.strip()] = value.strip()
    return meta, body


def _split_h2(body: str) -> dict[str, str]:
    sections: dict[str, str] = {}
    current = None
    bucket: list[str] = []
    for line in body.splitlines():
        if line.startswith("## "):
            if current:
                sections[current] = "\n".join(bucket).strip()
            current = line[3:].strip()
            bucket = []
            continue
        if current:
            bucket.append(line)
    if current:
        sections[current] = "\n".join(bucket).strip()
    return sections
