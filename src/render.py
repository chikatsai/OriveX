"""Render the Traditional Chinese static site into dist/."""

from __future__ import annotations

import re
import shutil
from pathlib import Path

from markup import esc, flow_html, table_html

STUDIO_ZH = "微因創研工作室"
STUDIO_EN = "OriveX"
STUDIO = f"{STUDIO_ZH} {STUDIO_EN}"
CONTACT = "chika@4impact.cc"
NAV_PROJECTS: list[dict] = []


def build_site(root: Path) -> None:
    from content import COURSES, FEATURED_IDS, PROJECTS
    from content.catalog import DECK_REDACTIONS, MOCK_NAMES, REPLACED_PHRASES, SAFETY_TERMS
    from hackathon_loader import load_series

    global NAV_PROJECTS
    series, sessions = load_series(root / "content" / "hackathon")
    courses = COURSES + [session["course"] for session in sessions]

    dist = root / "dist"
    if dist.exists():
        shutil.rmtree(dist)
    (dist / "assets").mkdir(parents=True)
    (dist / "projects" / "hackathon").mkdir(parents=True)
    (dist / "hackathon").mkdir()
    shutil.copyfile(root / "src" / "site.css", dist / "assets" / "site.css")
    shutil.copyfile(root / "src" / "site.js", dist / "assets" / "site.js")
    shutil.copytree(root / "assets" / "brand", dist / "assets" / "brand")
    (dist / ".nojekyll").write_text("", encoding="utf-8")

    courses_by_id = {course["id"]: course for course in courses}
    hack_card = hackathon_card(series)
    NAV_PROJECTS = [
        {"num": project["num"], "name": project["name"], "href": f"projects/{project['slug']}.html"}
        for project in PROJECTS
    ] + [{"num": hack_card["num"], "name": hack_card["name"], "href": hack_card["href"]}]
    write(dist / "index.html", page_home(PROJECTS, courses, FEATURED_IDS, hack_card))
    write(dist / "courses.html", page_courses(courses))
    write(dist / "about.html", page_about())
    for index, project in enumerate(PROJECTS):
        previous = PROJECTS[index - 1] if index else None
        nxt = PROJECTS[index + 1] if index + 1 < len(PROJECTS) else None
        next_href = None
        if nxt is None:
            nxt = hack_card
            next_href = "hackathon/index.html"
        html = page_project(project, courses_by_id, previous, nxt, next_href=next_href)
        write(dist / "projects" / f"{project['slug']}.html", html)
    write(dist / "projects" / "hackathon" / "index.html", page_hackathon(series, sessions))
    for index, session in enumerate(sessions):
        previous = sessions[index - 1] if index else None
        nxt = sessions[index + 1] if index + 1 < len(sessions) else None
        write(
            dist / "projects" / "hackathon" / f"{session['slug']}.html",
            page_session(session, previous, nxt),
        )
    write(
        dist / "hackathon" / "index.html",
        redirect_page("../projects/hackathon/index.html", "山城數位黑客松已併入專案"),
    )
    for session in sessions:
        write(
            dist / "hackathon" / f"{session['slug']}.html",
            redirect_page(
                f"../projects/hackathon/{session['slug']}.html",
                f"{session['title']}已併入專案",
            ),
        )

    write_mock_names(root / "MOCK-NAMES.md", MOCK_NAMES)
    report = check_site(
        dist, MOCK_NAMES, REPLACED_PHRASES, SAFETY_TERMS, DECK_REDACTIONS, courses, PROJECTS, sessions
    )
    print(report)


def write(path: Path, html: str) -> None:
    path.write_text(html, encoding="utf-8")


def hackathon_card(series) -> dict:
    return {
        "slug": "hackathon",
        "num": "07",
        "name": series["title"],
        "title": "工作坊講座",
        "blurb": f"講師{series['instructor']}的場次。每場有概念、技術拆解與線上課綱。",
        "domain": "AI 教育／工作坊",
        "tone": "hill",
        "href": "projects/hackathon/index.html",
    }


def page_home(projects, courses, featured_ids, hack_card) -> str:
    featured = [course for course in courses if course["id"] in featured_ids]
    listed = list(projects) + [hack_card]
    cards = "\n".join(project_card(project, depth=0) for project in listed)
    featured_html = "\n".join(
        f'<a class="card" data-tone="{tone_for(course["group"])}" href="courses.html#{esc(course["id"])}">'
        f'<span class="card-num">{esc(course["code"])} · {esc(course["product"])}</span>'
        f'<h3 class="card-title">{esc(course["title"])}</h3>'
        f'<p>{esc(course["summary"])}</p>'
        f'<p class="domain">{esc(course["length"])}</p></a>'
        for course in featured
    )
    catalog = "\n".join(
        f'<a href="courses.html#{esc(course["id"])}">'
        f'<span class="product">{esc(course["product"])}</span>'
        f'<span>{esc(course_heading(course))} {esc(course["title"])}</span>'
        f'<span class="len">{esc(course["length"])}</span></a>'
        for course in courses
    )
    index = "\n".join(
        f'<li><a data-tone="{esc(project["tone"])}" href="{esc(project.get("href", "projects/" + project["slug"] + ".html"))}">'
        f'<span class="idx">{esc(project["num"])}</span>'
        f'<span><strong>{esc(project["name"])}</strong>'
        + (f'<br>{esc(project["title"])}' if project.get("title") else "")
        + "</span></a></li>"
        for project in listed
    )
    body = f"""
    <section class="hero wrap">
      <figure class="hero-logo">
        <img src="assets/brand/orivex-logo.jpg" width="1280" height="720" alt="OriveX 標誌：光線組成的蝴蝶，旁邊是 OriveX 與微因創研工作室。">
      </figure>
      <div>
        <p class="eyebrow">諮詢 · 人工智慧</p>
        <h1>把現場專案，整理成可重用的方法。</h1>
        <p class="lead">微因創研工作室把現場專案整理成可讀的概念、技術拆解與線上影片課綱，範圍涵蓋語音、影像、媒合、法規檢核、教學與全景手術室。</p>
        <div class="actions">
          <a class="button" href="#projects">看專案</a>
          <a class="button secondary" href="courses.html">看全部課程</a>
        </div>
      </div>
      <aside class="hero-index">
        <h2>專案目錄</h2>
        <ol>{index}</ol>
      </aside>
    </section>
    <section class="section wrap" id="projects">
      <div class="section-head">
        <h2>專案</h2>
        <p>點進每一則，讀概念、技術拆解與線上影片課程。山城數位黑客松的場次也在裡面。</p>
      </div>
      <div class="cards">{cards}</div>
    </section>
    <section class="section wrap" id="courses">
      <div class="section-head">
        <h2>課程焦點</h2>
        <p>共 {len(courses)} 門。長度是建議值。</p>
      </div>
      <div class="cards pair">{featured_html}</div>
      <div class="catalog" style="margin-top:1rem">{catalog}</div>
    </section>
    <section class="section wrap">
      <div class="section-head"><h2>怎麼讀</h2></div>
      <div class="steps">
        <article><strong>概念</strong><p>問題、對象、做法與成果。</p></article>
        <article><strong>技術</strong><p>一條資料流，加上技術表：用了什麼、用在哪、目前狀態。</p></article>
        <article><strong>課程</strong><p>適合誰、先備、學習目標、總長度，以及每一集的重點、畫面與練習。</p></article>
      </div>
    </section>
    """
    return shell(
        STUDIO,
        "微因創研工作室（OriveX）的專案與線上課程：概念、技術拆解、影片課綱。",
        body,
        depth=0,
        current="home",
    )


def page_about() -> str:
    body = f"""
    <header class="page-hero wrap">
      <p class="kicker">OriveX · 關於</p>
      <h1>微因創研工作室</h1>
      <p class="lead">我們把做過的現場問題整理成可讀的概念、技術拆解與線上影片課程，範圍涵蓋語音與影像、媒合與評估、教學，以及全景手術室的醫學教育。</p>
    </header>
    <section class="section wrap">
      <div class="about-grid">
        <article class="panel">
          <h2>簡介</h2>
          <p>微因創研工作室把現場專案整理成可讀的概念、技術拆解與線上影片課綱。範圍涵蓋語音與影像、媒合與評估、教學，以及全景手術室的醫學教育。</p>
          <p>專案頁裡的單位、場域與工具名稱用來說明方法。山城數位黑客松與講師黃俊毓依原名列出。Python、Whisper、PostgreSQL、MCP、RAG、AIS、SDGs、SROI 這類通用技術與方法名稱照實保留。</p>
        </article>
        <article class="panel" id="contact">
          <h2>聯絡</h2>
          <p><a href="mailto:{CONTACT}">{CONTACT}</a></p>
        </article>
      </div>
    </section>
    """
    return shell(
        f"關於｜{STUDIO}",
        f"微因創研工作室（OriveX）簡介。聯絡信箱 {CONTACT}。",
        body,
        depth=0,
        current="about",
    )


def page_courses(courses) -> str:
    filters = [
        ("all", "全部"),
        ("yichuang", "即時翻譯"),
        ("sentinel", "船舶偵測"),
        ("zhiyuan", "影響力媒合"),
        ("tiaodeng", "法規檢核"),
        ("hands", "授課與工具"),
        ("huanshi", "全景手術室"),
        ("hackathon", "山城數位黑客松"),
    ]
    buttons = "".join(
        f'<button type="button" data-filter="{esc(key)}" aria-pressed="{"true" if key == "all" else "false"}">{esc(label)}</button>'
        for key, label in filters
    )
    toc = "".join(
        f'<li><a href="#{esc(course["id"])}">{esc(course_heading(course))} {esc(course["title"])}</a></li>'
        for course in courses
    )
    blocks = "\n".join(render_course(course, depth=0, level=2) for course in courses)
    body = f"""
    <header class="page-hero wrap">
      <p class="kicker">線上影片課程</p>
      <h1>課程總覽</h1>
      <p class="lead">共 {len(courses)} 門，含 SROI，以及山城數位黑客松的場次。每一集包含長度建議、重點、畫面建議與練習。</p>
      <p class="fine">授課與工具教學的 T1–T5 改編自既有授課與講座教材。山城數位黑客松的課綱來自黃俊毓的場次投影片。畫面使用示意、動畫與虛構範例。</p>
    </header>
    <section class="section wrap">
      <div class="filters" role="toolbar" aria-label="依專案篩選">{buttons}</div>
      <ol class="toc">{toc}</ol>
      {blocks}
    </section>
    """
    return shell(
        f"線上課程｜{STUDIO}",
        "微因創研的線上影片課程總覽，含各集重點、畫面與練習。",
        body,
        depth=0,
        current="courses",
    )


def page_project(project, courses_by_id, previous, nxt, next_href=None) -> str:
    courses = [courses_by_id[cid] for cid in project["course_ids"]]
    course_html = "\n".join(render_course(course, depth=1, level=3) for course in courses)
    extra = ""
    if project["slug"] == "zhiyuan":
        extra = '<p><a href="../courses.html#sroi">延伸課程：SROI 入門與澄衡表</a></p>'
    if project["slug"] == "hands":
        extra += '<p><a href="hackathon/index.html">相關專案：山城數位黑客松，講師黃俊毓。</a></p>'
    flow = flow_html(project["flow"])
    table = table_html(project["table"])
    pager = render_pager(previous, nxt, next_href=next_href)
    body = f"""
    <header class="page-hero wrap" data-tone="{esc(project["tone"])}">
      <p class="watermark" aria-hidden="true">{esc(project["num"])}</p>
      <p class="kicker">{esc(project["num"])} · {esc(project["domain"])}</p>
      <h1>{esc(project["name"])}</h1>
      <p class="lead">{esc((project["title"] + "。") if project["title"] else "")}{esc(project["lead"])}</p>
      <div class="meta-row">
        <span class="tag">{esc(project["domain"])}</span>
        <span class="tag">{len(courses)} 門課程</span>
      </div>
      <aside class="notice">{esc(project["notice"])}</aside>
    </header>
    <section class="section wrap" data-tone="{esc(project["tone"])}">
      <div class="section-head"><h2>概念</h2></div>
      <div class="prose">{project["concept_html"]}{extra}</div>
    </section>
    <section class="section wrap" data-tone="{esc(project["tone"])}">
      <div class="section-head"><h2>技術拆解</h2><p>{esc(project["flow_caption"])}</p></div>
      {flow}
      {table}
    </section>
    <section class="section wrap" data-tone="{esc(project["tone"])}">
      <div class="section-head"><h2>線上影片課程</h2></div>
      {course_html}
    </section>
    <div class="wrap">{pager}</div>
    """
    return shell(
        f'{project["name"]}｜{project["title"]}｜{STUDIO}',
        project["blurb"],
        body,
        depth=1,
        current="projects",
    )


def render_course(course, depth: int, level: int) -> str:
    pre = "../" * depth
    project_href = pre + course.get("back_href", f"projects/{course['project_slug']}.html")
    back_label = course.get("back_label", "回到專案頁")
    tag = "h2" if level == 2 else "h3"
    outcomes = "".join(f"<li>{esc(item)}</li>" for item in course["outcomes"])
    episodes = "\n".join(render_episode(item) for item in course["episodes"])
    extra = course.get("extra_html") or ""
    note = f'<p class="fine">{esc(course["note"])}</p>' if course.get("note") else ""
    return f"""
    <article class="course" id="{esc(course["id"])}" data-group="{esc(course["group"])}" data-tone="{tone_for(course["group"])}">
      <p class="kicker">{esc(course_heading(course))} · {esc(course["product"])}</p>
      <{tag}>{esc(course["title"])}</{tag}>
      <p>{esc(course["summary"])}</p>
      {extra}
      <h3>課程資訊</h3>
      <ul class="outcomes">
        <li><strong>適合學員</strong>　{esc(course["audience"])}</li>
        <li><strong>先備知識</strong>　{esc(course["prereq"])}</li>
        <li><strong>總長度</strong>　{esc(course["length"])}</li>
      </ul>
      <p>學習目標</p>
      <ol>{outcomes}</ol>
      {note}
      <h3>集數</h3>
      {episodes}
      <p><strong>可下載素材</strong>　{esc(course["downloads"])}</p>
      <p><a href="{project_href}">{back_label}</a></p>
    </article>
    """


def render_episode(item) -> str:
    number = str(item["n"]).zfill(2)
    return f"""
    <article class="episode">
      <header>
        <span class="ep-no">{esc(number)}</span>
        <h4>{esc(item["title"])}</h4>
        <span class="ep-len">{esc(item["length"])}</span>
      </header>
      <dl>
        <div><dt>重點</dt><dd>{esc(item["points"])}</dd></div>
        <div><dt>畫面</dt><dd>{esc(item["visual"])}</dd></div>
        <div><dt>練習</dt><dd>{esc(item["exercise"])}</dd></div>
      </dl>
    </article>
    """


def course_heading(course) -> str:
    tag = course.get("audience_tag")
    if tag:
        return f'{course["code"]} {tag}'
    return course["code"]


def project_card(project, depth: int) -> str:
    pre = "../" * depth
    href = project.get("href", f"projects/{project['slug']}.html")
    return (
        f'<a class="card" data-tone="{esc(project["tone"])}" href="{pre}{esc(href)}">'
        f'<span class="card-num">{esc(project["num"])}</span>'
        f'<h3 class="card-name">{esc(project["name"])}</h3>'
        f'<p>{esc(project["blurb"])}</p>'
        f'<p class="domain">{esc(project["domain"])}</p></a>'
    )


def page_hackathon(series, sessions) -> str:
    paragraphs = "\n".join(f"<p>{esc(text)}</p>" for text in series["paragraphs"])
    items = []
    for session in sessions:
        items.append(
            f'<a href="{esc(session["slug"])}.html">'
            f'<span class="product">{esc(session["code"])}</span>'
            f'<span>{esc(session["title"])}</span>'
            f'<span class="len">{esc(session["year"])} · {esc(session["audience_tag"])}</span></a>'
        )
    body = f"""
    <header class="page-hero wrap" data-tone="hill">
      <p class="kicker">07 · AI 教育／工作坊</p>
      <h1>{esc(series["title"])}</h1>
      <p class="lead">講師 {esc(series["instructor"])}。這裡收的是各場演講，不是整場活動的報名頁。</p>
      <div class="prose"><h2>概念</h2>{paragraphs}</div>
    </header>
    <section class="section wrap" data-tone="hill">
      <div class="section-head">
        <h2>場次</h2>
        <p>目前 {len(sessions)} 場。之後的場次會用同樣的方式補上，並出現在課程總覽。</p>
      </div>
      <div class="catalog">{''.join(items)}</div>
    </section>
    <div class="wrap"><nav class="pager" aria-label="專案順序"><a href="../huanshi.html"><small>上一則</small>06 全景手術室 SOP 教學</a><span></span></nav></div>
    """
    return shell(
        f'{series["title"]}｜{STUDIO}',
        "山城數位黑客松的工作坊場次，講師黃俊毓。",
        body,
        depth=2,
        current="projects",
    )


def page_session(session, previous, nxt) -> str:
    course_html = render_course(session["course"], depth=2, level=3)
    flow = flow_html(session["flow"])
    table = table_html(session["table"])
    pager = render_session_pager(previous, nxt)
    body = f"""
    <header class="page-hero wrap" data-tone="{esc(session["tone"])}">
      <p class="watermark" aria-hidden="true">{esc(session["code"])}</p>
      <p class="kicker">山城數位黑客松 · {esc(session["code"])} · {esc(session["audience_tag"])}</p>
      <h1>{esc(session["title"])}</h1>
      <p class="lead">{esc(session["lead"])}</p>
      <div class="meta-row">
        <span class="tag">{esc(session["year"])}</span>
        <span class="tag">講師 {esc(session["instructor"])}</span>
        <span class="tag">{esc(session["audience_tag"])}</span>
      </div>
      <aside class="notice">{esc(session["notice"])}</aside>
      <p><a href="index.html">回到山城數位黑客松</a></p>
    </header>
    <section class="section wrap" data-tone="{esc(session["tone"])}">
      <div class="section-head"><h2>概念</h2></div>
      <div class="prose">{session["concept_html"]}</div>
    </section>
    <section class="section wrap" data-tone="{esc(session["tone"])}">
      <div class="section-head"><h2>技術拆解</h2><p>{esc(session["flow_caption"])}</p></div>
      {flow}
      {table}
    </section>
    <section class="section wrap" data-tone="{esc(session["tone"])}">
      <div class="section-head"><h2>線上影片課程</h2></div>
      {course_html}
    </section>
    <div class="wrap">{pager}</div>
    """
    return shell(
        f'{session["title"]}｜{session["audience_tag"]}｜山城數位黑客松｜{STUDIO}',
        f'{session["audience_tag"]}。{session["summary"]}',
        body,
        depth=2,
        current="projects",
    )


def render_session_pager(previous, nxt) -> str:
    left = '<a href="index.html"><small>系列</small>山城數位黑客松</a>'
    right = "<span></span>"
    if previous:
        left = (
            f'<a href="{esc(previous["slug"])}.html"><small>上一場</small>'
            f'{esc(previous["code"])} {esc(previous["audience_tag"])}</a>'
        )
    if nxt:
        right = (
            f'<a href="{esc(nxt["slug"])}.html"><small>下一場</small>'
            f'{esc(nxt["code"])} {esc(nxt["audience_tag"])}</a>'
        )
    return f'<nav class="pager" aria-label="場次順序">{left}{right}</nav>'


def render_pager(previous, nxt, next_href=None) -> str:
    left = "<span></span>"
    right = "<span></span>"
    if previous:
        left = (
            f'<a href="{esc(previous["slug"])}.html"><small>上一則</small>'
            f'{esc(previous["num"])} {esc(previous["name"])}</a>'
        )
    if nxt:
        href = next_href or f'{nxt["slug"]}.html'
        right = (
            f'<a href="{esc(href)}"><small>下一則</small>'
            f'{esc(nxt["num"])} {esc(nxt["name"])}</a>'
        )
    return f'<nav class="pager" aria-label="專案順序">{left}{right}</nav>'


def redirect_page(target: str, label: str) -> str:
    safe = esc(target)
    text = esc(label)
    return f"""<!DOCTYPE html>
<html lang="zh-Hant">
<head>
  <meta charset="utf-8">
  <meta http-equiv="refresh" content="0; url={safe}">
  <link rel="canonical" href="{safe}">
  <title>{text}</title>
</head>
<body>
  <p><a href="{safe}">{text}</a></p>
</body>
</html>
"""


def tone_for(group: str) -> str:
    return {
        "yichuang": "teal",
        "sentinel": "sea",
        "zhiyuan": "clay",
        "tiaodeng": "gold",
        "hands": "moss",
        "huanshi": "indigo",
        "hackathon": "hill",
    }[group]


def shell(title: str, description: str, body: str, depth: int, current: str) -> str:
    pre = "../" * depth
    items = [
        ("home", "首頁", f"{pre}index.html"),
        ("courses", "課程", f"{pre}courses.html"),
        ("about", "關於", f"{pre}about.html"),
    ]
    links = []
    for key, label, href in items[:1]:
        current_attr = ' aria-current="page"' if key == current else ""
        links.append(f'<li><a href="{href}"{current_attr}>{label}</a></li>')
    project_current = ' aria-current="page"' if current == "projects" else ""
    project_items = "".join(
        f'<li><a href="{pre}{esc(item["href"])}"><span class="nav-num">{esc(item["num"])}</span>{esc(item["name"])}</a></li>'
        for item in NAV_PROJECTS
    )
    links.append(
        f'''<li class="nav-drop">
          <div class="nav-drop-row">
            <a href="{pre}index.html#projects"{project_current}>專案</a>
            <button type="button" class="nav-drop-toggle" aria-expanded="false" aria-controls="project-menu" aria-label="展開專案清單"></button>
          </div>
          <ul id="project-menu" class="nav-sub">{project_items}</ul>
        </li>'''
    )
    for key, label, href in items[1:]:
        current_attr = ' aria-current="page"' if key == current else ""
        links.append(f'<li><a href="{href}"{current_attr}>{label}</a></li>')
    nav = "".join(links)
    return f"""<!DOCTYPE html>
<html lang="zh-Hant">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(description)}">
  <meta name="application-name" content="{STUDIO_EN}">
  <meta property="og:site_name" content="{STUDIO_EN}">
  <meta property="og:title" content="{esc(title)}">
  <meta property="og:description" content="{esc(description)}">
  <meta property="og:type" content="website">
  <meta property="og:locale" content="zh_TW">
  <meta property="og:image" content="https://chikatsai.github.io/OriveX/assets/brand/orivex-logo.jpg">
  <meta property="og:image:width" content="1280">
  <meta property="og:image:height" content="720">
  <meta property="og:image:alt" content="OriveX 微因創研工作室">
  <meta name="theme-color" content="#000410">
  <link rel="icon" href="{pre}assets/brand/favicon.svg" type="image/svg+xml">
  <link rel="apple-touch-icon" href="{pre}assets/brand/apple-touch-icon.png">
  <link rel="stylesheet" href="{pre}assets/site.css">
  <script src="{pre}assets/site.js" defer></script>
</head>
<body>
  <a class="skip" href="#main">跳到主要內容</a>
  <header class="site-header">
    <div class="wrap nav">
      <a class="brand" href="{pre}index.html">
        <img class="brand-mark" src="{pre}assets/brand/butterfly.svg" alt="" width="42" height="36">
        <span class="brand-name">{STUDIO_EN}<small>{STUDIO_ZH}</small></span>
      </a>
      <input class="nav-toggle" type="checkbox" id="nav-toggle">
      <label class="nav-burger" for="nav-toggle" aria-label="開啟選單"><span></span></label>
      <ul class="nav-links">{nav}</ul>
    </div>
  </header>
  <main id="main">
    {body}
  </main>
  <footer class="site-footer">
    <div class="wrap">
      <p>{STUDIO_ZH} · {STUDIO_EN} · <a href="mailto:{CONTACT}">{CONTACT}</a></p>
      <nav aria-label="頁尾">
        <a href="{pre}index.html">首頁</a>
        <a href="{pre}courses.html">課程</a>
        <a href="{pre}about.html">關於</a>
      </nav>
    </div>
  </footer>
</body>
</html>
"""


def write_mock_names(path: Path, mock_names: list[tuple[str, str, str]]) -> None:
    rows = "\n".join(
        f"| {name} | {kind} | {meaning} |" for name, kind, meaning in mock_names
    )
    text = f"""# 虛構名稱

本檔給負責人審閱網站用字。每一列是網站上的虛構名稱，以及它代表的種類。這裡不寫真實名稱。

「微因創研工作室」是工作室中文名，「OriveX」是英文名。兩者都不是虛構名稱。

下列名稱依負責人指定，原樣保留，不是虛構名稱：

- 山城數位黑客松：工作坊系列
- 黃俊毓：這個系列的講師

下列通用技術與方法名稱照實保留：Python、Angular、NestJS、GraphQL、Prisma、Whisper、PostgreSQL、Raspberry Pi、ESP32、NTP、SSH、JWT、AIS、MMSI、MCMOT、React、Vite、Django、pgvector、MCP、OAuth、SDGs、SROI、Chainlit、LangGraph、LiteLLM、OCR、Google Sheets、PoE、RAG、LLM、KPI、ESG、CSR、Harness、OpenCode、Big Pickle、NVIDIA Build、Claude、ChatGPT、OpenAI。

| 虛構名稱 | 種類 | 在網站上代表什麼 |
|---|---|---|
{rows}
"""
    path.write_text(text, encoding="utf-8")


def check_site(dist: Path, mock_names, replaced, safety, deck_redactions, courses, projects, sessions) -> str:
    files = sorted(dist.rglob("*"))
    html_files = [path for path in files if path.suffix == ".html"]
    blob = "\n".join(path.read_text(encoding="utf-8") for path in html_files)
    problems: list[str] = []

    expected_pages = {
        "index.html",
        "courses.html",
        "about.html",
        "projects/yichuang.html",
        "projects/sentinel.html",
        "projects/zhiyuan.html",
        "projects/tiaodeng.html",
        "projects/hands.html",
        "projects/huanshi.html",
        "projects/hackathon/index.html",
        "projects/hackathon/junior-play.html",
        "projects/hackathon/harness.html",
        "hackathon/index.html",
        "hackathon/junior-play.html",
        "hackathon/harness.html",
    }
    found = {path.relative_to(dist).as_posix() for path in html_files}
    missing = expected_pages - found
    if missing:
        problems.append("missing pages: " + ", ".join(sorted(missing)))

    for project in projects:
        page = (dist / "projects" / f"{project['slug']}.html").read_text(encoding="utf-8")
        for marker in ("概念", "技術拆解", "線上影片課程"):
            if marker not in page:
                problems.append(f"{project['slug']} missing {marker}")

    if "SROI 入門" not in (dist / "courses.html").read_text(encoding="utf-8"):
        problems.append("courses page missing SROI")
    if "OriveX" not in blob or "WEIYIN" in blob or "Weiyin" in blob:
        problems.append("studio english name is not OriveX")
    home = (dist / "index.html").read_text(encoding="utf-8")
    if 'href="hackathon/' in home or 'id="hackathon"' in home:
        problems.append("home still treats the hackathon as its own section")
    if "hack-junior" not in (dist / "courses.html").read_text(encoding="utf-8"):
        problems.append("courses overview missing hackathon sessions")
    for path in (
        dist / "projects" / "hackathon" / "index.html",
        dist / "projects" / "hackathon" / "harness.html",
        dist / "courses.html",
    ):
        if "高中大學組" not in path.read_text(encoding="utf-8"):
            problems.append(f"missing 高中大學組 in {path.relative_to(dist)}")
    for project in projects:
        page = (dist / "projects" / f"{project['slug']}.html").read_text(encoding="utf-8")
        if re.search(r"20\d{2}", page):
            problems.append(f"{project['slug']} still shows a year")

    expected_counts = {
        "yichuang": 8,
        "sentinel": 9,
        "zhiyuan": 8,
        "sroi": 7,
        "tiaodeng": 8,
        "t1": 5,
        "t2": 5,
        "t3": 4,
        "t4": 3,
        "t5": 2,
        "huanshi": 7,
        "hack-junior": 7,
        "hack-harness": 8,
    }
    by_id = {course["id"]: course for course in courses}
    if set(by_id) != set(expected_counts):
        problems.append("course id set mismatch")
    for cid, count in expected_counts.items():
        if len(by_id[cid]["episodes"]) != count:
            problems.append(f"{cid} episode count")

    for name, _kind, _meaning in mock_names:
        if name not in blob:
            problems.append(f"mock name unused: {name}")

    hits = []
    visible = blob.replace("山城數位黑客松", "")
    if "黑客松" in visible:
        hits.append("黑客松 outside the series name")
    for phrase in replaced + safety + deck_redactions:
        count = blob.count(phrase)
        if count:
            hits.append(f"{phrase} × {count}")
    if hits:
        problems.append("forbidden hits: " + "; ".join(hits))
    for session in sessions:
        page = (dist / "projects" / "hackathon" / f"{session['slug']}.html").read_text(encoding="utf-8")
        for marker in ("概念", "技術拆解", "線上影片課程", "黃俊毓"):
            if marker not in page:
                problems.append(f"{session['slug']} missing {marker}")

    if "&lt;span class=\"todo\"" in blob:
        problems.append("todo chip was escaped as text")
    if re.search(r"待補|規格書|TBD", blob, re.I):
        problems.append("placeholder wording remains in the built site")
    if "MOCK-NAMES" in blob:
        problems.append("MOCK-NAMES is linked or named on the public site")

    allowed_url = "https://chikatsai.github.io/OriveX/assets/brand/orivex-logo.jpg"
    urls = re.findall(r"https?://[^\"'\s]+", blob)
    if any(url != allowed_url for url in urls):
        problems.append("unexpected url found in html")
    if allowed_url not in blob:
        problems.append("og:image missing")
    for match in re.finditer(r"#\d+", blob):
        token = blob[match.start():match.start() + 7]
        if re.fullmatch(r"#[0-9a-fA-F]{6}", token):
            continue
        problems.append(f"issue-number pattern found near {token}")
        break
    emails = set(re.findall(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}", blob))
    if emails != {CONTACT}:
        problems.append(f"unexpected contact emails: {emails}")
    if re.search(r"\b\d{1,3}(?:\.\d{1,3}){3}\b", blob):
        problems.append("ip found")

    link_errors = check_links(dist, html_files)
    problems.extend(link_errors)

    if problems:
        raise SystemExit("Site check failed:\n- " + "\n- ".join(problems))

    scanned = ", ".join(phrase for phrase in replaced)
    return (
        f"Built {len(html_files)} HTML pages.\n"
        f"Mock names used: {len(mock_names)} / {len(mock_names)}.\n"
        f"Grep for replaced phrases ({len(replaced)} patterns): 0 hits.\n"
        f"Patterns: {scanned}\n"
        f"Place-name and metric denylist: 0 hits.\n"
        f"Internal links: ok."
    )


def check_links(dist: Path, html_files: list[Path]) -> list[str]:
    errors = []
    hrefs = re.compile(r'(?:href|src)="([^"]+)"')
    for path in html_files:
        text = path.read_text(encoding="utf-8")
        for match in hrefs.finditer(text):
            url = match.group(1)
            if url.startswith(("http://", "https://", "data:")):
                errors.append(f"absolute or external link in {path.name}: {url}")
                continue
            if url.startswith("mailto:"):
                if url != f"mailto:{CONTACT}":
                    errors.append(f"unexpected mailto in {path.name}: {url}")
                continue
            if url.startswith("/"):
                errors.append(f"root-absolute link in {path.name}: {url}")
                continue
            target = url.split("#", 1)[0]
            if not target:
                continue
            resolved = (path.parent / target).resolve()
            if not resolved.is_file() or dist not in resolved.parents and resolved != dist:
                try:
                    resolved.relative_to(dist)
                except ValueError:
                    errors.append(f"link escapes dist: {url}")
                    continue
            if not resolved.is_file():
                errors.append(f"broken link in {path.relative_to(dist)}: {url}")
    return errors
