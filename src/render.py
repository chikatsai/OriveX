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
    (dist / "projects" / "hands").mkdir(parents=True)
    (dist / "projects" / "hackathon").mkdir(parents=True)
    (dist / "hackathon").mkdir()
    shutil.copyfile(root / "src" / "site.css", dist / "assets" / "site.css")
    shutil.copyfile(root / "src" / "site.js", dist / "assets" / "site.js")
    shutil.copytree(root / "assets" / "brand", dist / "assets" / "brand")
    (dist / ".nojekyll").write_text("", encoding="utf-8")

    courses_by_id = {course["id"]: course for course in courses}
    NAV_PROJECTS = [
        {"num": project["num"], "name": project["name"], "href": f"projects/{project['slug']}.html"}
        for project in PROJECTS
    ]
    write(dist / "index.html", page_home(PROJECTS, courses, FEATURED_IDS))
    write(dist / "courses.html", page_courses(courses))
    write(dist / "about.html", page_about())
    for index, project in enumerate(PROJECTS):
        previous = PROJECTS[index - 1] if index else None
        nxt = PROJECTS[index + 1] if index + 1 < len(PROJECTS) else None
        if project["slug"] == "hands":
            html = page_project(
                project, courses_by_id, previous, nxt, sessions=sessions, series=series
            )
        else:
            html = page_project(project, courses_by_id, previous, nxt)
        write(dist / "projects" / f"{project['slug']}.html", html)
    for index, session in enumerate(sessions):
        previous = sessions[index - 1] if index else None
        nxt = sessions[index + 1] if index + 1 < len(sessions) else None
        write(
            dist / "projects" / "hands" / f"{session['slug']}.html",
            page_session(session, previous, nxt),
        )
    write(
        dist / "projects" / "hackathon" / "index.html",
        redirect_page("../hands.html", "山城數位黑客松已併入授課與黑客松工作坊"),
    )
    write(
        dist / "hackathon" / "index.html",
        redirect_page("../projects/hands.html", "山城數位黑客松已併入授課與黑客松工作坊"),
    )
    for session in sessions:
        write(
            dist / "projects" / "hackathon" / f"{session['slug']}.html",
            redirect_page(
                f"../hands/{session['slug']}.html",
                f"{session['title']}已併入授課與黑客松工作坊",
            ),
        )
        write(
            dist / "hackathon" / f"{session['slug']}.html",
            redirect_page(
                f"../projects/hands/{session['slug']}.html",
                f"{session['title']}已併入授課與黑客松工作坊",
            ),
        )

    write_mock_names(root / "MOCK-NAMES.md", MOCK_NAMES)
    report = check_site(
        dist, MOCK_NAMES, REPLACED_PHRASES, SAFETY_TERMS, DECK_REDACTIONS, courses, PROJECTS, sessions
    )
    print(report)


def write(path: Path, html: str) -> None:
    path.write_text(html, encoding="utf-8")


def page_home(projects, courses, featured_ids) -> str:
    featured = [course for course in courses if course["id"] in featured_ids]
    listed = list(projects)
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
        ("hands", "授課與黑客松"),
        ("huanshi", "全景手術室"),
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
      <p class="fine">國小五堂課、賽前工作坊與數位工具課改編自既有授課與講座教材。山城數位黑客松的課綱來自黃俊毓的場次投影片。畫面使用示意、動畫與虛構範例。</p>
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


def page_project(project, courses_by_id, previous, nxt, sessions=None, series=None) -> str:
    courses = [courses_by_id[cid] for cid in project["course_ids"]]
    course_html = "\n".join(
        render_course(course, depth=1, level=3, with_workshop=True) for course in courses
    )
    extra = ""
    if project["slug"] == "zhiyuan":
        extra = '<p><a href="#sroi">延伸課程：SROI 入門</a></p>'
    flow = flow_html(project["flow"])
    table = table_html(project["table"])
    pager = render_pager(previous, nxt)
    sessions_html = ""
    count_label = f"{len(courses)} 門課程"
    if sessions is not None and series is not None:
        count_label = f"{len(courses)} 門課程、{len(sessions)} 場"
        sessions_html = render_session_list(series, sessions)
    body = f"""
    <header class="page-hero wrap" data-tone="{esc(project["tone"])}">
      <p class="watermark" aria-hidden="true">{esc(project["num"])}</p>
      <p class="kicker">{esc(project["num"])} · {esc(project["domain"])}</p>
      <h1>{esc(project["name"])}</h1>
      <p class="lead">{esc((project["title"] + "。") if project["title"] else "")}{esc(project["lead"])}</p>
      <div class="meta-row">
        <span class="tag">{esc(project["domain"])}</span>
        <span class="tag">{esc(count_label)}</span>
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
    {sessions_html}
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


def render_workshop(workshop: dict, course_id: str) -> str:
    prep = "".join(f"<li>{esc(item)}</li>" for item in workshop["prep"])
    rows = "".join(
        "<tr>"
        f"<td>{esc(when)}</td><td>{esc(kind)}</td><td>{esc(activity)}</td>"
        "</tr>"
        for when, kind, activity in workshop["agenda"]
    )
    outputs = "".join(f"<li>{esc(item)}</li>" for item in workshop["outputs"])
    return f"""
    <details class="workshop" id="{esc(course_id)}-workshop">
      <summary>
        <span class="kicker">實體工作坊</span>
        <strong>{esc(workshop["name"])}</strong>
        <span class="ep-len">{esc(workshop["duration"])}</span>
      </summary>
      <p>{esc(workshop["goal"])}</p>
      <ul class="outcomes">
        <li><strong>適合對象</strong>　{esc(workshop["audience"])}</li>
        <li><strong>人數建議</strong>　{esc(workshop["size"])}</li>
        <li><strong>時長</strong>　{esc(workshop["duration"])}</li>
        <li><strong>先備</strong>　{esc(workshop["prereq"])}</li>
      </ul>
      <p><strong>事前準備</strong></p>
      <ul>{prep}</ul>
      <h4>流程</h4>
      <div class="table-wrap">
        <table>
          <thead><tr><th>時間</th><th>形式</th><th>做什麼</th></tr></thead>
          <tbody>{rows}</tbody>
        </table>
      </div>
      <h4>產出</h4>
      <ul>{outputs}</ul>
      <p><strong>如何驗收</strong>　{esc(workshop["assess"])}</p>
      <p class="fine"><strong>帶領者提示</strong>　{esc(workshop["facilitator"])}</p>
    </details>
    """


def render_course(course, depth: int, level: int, with_workshop: bool = False) -> str:
    pre = "../" * depth
    project_href = pre + course.get("back_href", f"projects/{course['project_slug']}.html")
    back_label = course.get("back_label", "回到專案頁")
    tag = "h2" if level == 2 else "h3"
    outcomes = "".join(f"<li>{esc(item)}</li>" for item in course["outcomes"])
    episodes = "\n".join(render_episode(item) for item in course["episodes"])
    extra = course.get("extra_html") or ""
    note = f'<p class="fine">{esc(course["note"])}</p>' if course.get("note") else ""
    workshop = course.get("workshop")
    workshop_html = ""
    if workshop and with_workshop:
        workshop_html = render_workshop(workshop, course["id"])
    elif workshop:
        href = f'{pre}projects/{course["project_slug"]}.html#{course["id"]}-workshop'
        workshop_html = (
            f'<p><a href="{href}">實體工作坊：{esc(workshop["name"])}，{esc(workshop["duration"])}</a></p>'
        )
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
      {workshop_html}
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


def render_session_list(series, sessions) -> str:
    items = []
    for session in sessions:
        items.append(
            f'<a href="hands/{esc(session["slug"])}.html">'
            f'<span class="product">{esc(session["code"])}</span>'
            f'<span>{esc(session["title"])}</span>'
            f'<span class="len">{esc(session["audience_tag"])}</span></a>'
        )
    return f"""
    <section class="section wrap" id="sessions" data-tone="hill">
      <div class="section-head">
        <h2>{esc(series["title"])}場次</h2>
        <p>講師 {esc(series["instructor"])}。這裡是各場演講的課綱，不是報名頁。新的場次用同一份 Markdown 補上後，會出現在這裡和課程總覽。</p>
      </div>
      <div class="catalog">{''.join(items)}</div>
    </section>
    """


def render_extension(extension) -> str:
    if not extension:
        return ""
    episodes = "\n".join(render_episode(item) for item in extension["episodes"])
    return f"""
    <section class="section wrap" data-tone="hill">
      <div class="section-head">
        <h2>高中與大專補充</h2>
        <p>{esc(extension["lead"])}</p>
      </div>
      {episodes}
      <p><strong>可下載素材</strong>　MCP 分層圖、查看做三問工作單。</p>
    </section>
    """


def page_session(session, previous, nxt) -> str:
    course_html = render_course(session["course"], depth=2, level=3)
    extension_html = render_extension(session.get("extension"))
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
      <p><a href="../hands.html#sessions">回到授課與黑客松工作坊</a></p>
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
    {extension_html}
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
    left = '<a href="../hands.html#sessions"><small>專案</small>05 授課與黑客松工作坊</a>'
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
    text = f"""# 公開頁面用語

本檔給負責人審閱網站用字。每一列是公開頁面上的白話說法，用來代替自創的工具或產品名稱。這裡不寫真實公司、機關、港口或產品名稱。

「微因創研工作室」是工作室中文名，「OriveX」是英文名。

下列名稱依負責人指定，原樣保留：

- 山城數位黑客松：工作坊系列
- 黃俊毓：這個系列的講師

下列通用技術與方法名稱照實保留：Python、Angular、NestJS、GraphQL、Prisma、Whisper、PostgreSQL、Raspberry Pi、ESP32、NTP、SSH、JWT、AIS、MMSI、MCMOT、React、Vite、Django、pgvector、MCP、OAuth、SDGs、SROI、Chainlit、LangGraph、LiteLLM、OCR、Google Sheets、PoE、RAG、LLM、KPI、ESG、CSR、Harness、OpenCode、Big Pickle、NVIDIA Build、Claude、ChatGPT、OpenAI。

| 公開用語 | 種類 | 在網站上代表什麼 |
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
        "projects/hands/junior-play.html",
        "projects/hands/harness.html",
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
        dist / "projects" / "hands.html",
        dist / "projects" / "hands" / "harness.html",
        dist / "courses.html",
    ):
        if "高中大學組" not in path.read_text(encoding="utf-8"):
            problems.append(f"missing 高中大學組 in {path.relative_to(dist)}")
    hands_page = (dist / "projects" / "hands.html").read_text(encoding="utf-8")
    if "相關專案：山城數位黑客松" in hands_page:
        problems.append("hands page still links to a separate hackathon project")
    if "07" in hands_page:
        problems.append("hands page still shows project 07")
    redirect = (dist / "projects" / "hackathon" / "junior-play.html").read_text(encoding="utf-8")
    if "../hands/junior-play.html" not in redirect:
        problems.append("old junior session URL does not redirect")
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
    visible = blob.replace("山城數位黑客松", "").replace("授課與黑客松工作坊", "").replace("授課與黑客松", "")
    if "黑客松" in visible:
        hits.append("黑客松 outside the series name")
    for phrase in replaced + safety + deck_redactions:
        count = blob.count(phrase)
        if count:
            hits.append(f"{phrase} × {count}")
    if hits:
        problems.append("forbidden hits: " + "; ".join(hits))
    for session in sessions:
        page = (dist / "projects" / "hands" / f"{session['slug']}.html").read_text(encoding="utf-8")
        for marker in ("概念", "技術拆解", "線上影片課程", "黃俊毓"):
            if marker not in page:
                problems.append(f"{session['slug']} missing {marker}")

    if "&lt;span class=\"todo\"" in blob:
        problems.append("todo chip was escaped as text")
    if re.search(r"待補|規格書|TBD", blob, re.I):
        problems.append("placeholder wording remains in the built site")
    if "MOCK-NAMES" in blob:
        problems.append("MOCK-NAMES is linked or named on the public site")
    if blob.count("設備主動向外連線") != 1:
        problems.append("MCP polling explanation is missing or duplicated")
    if "誰來當導演" in blob:
        problems.append("standalone director course still present")
    overview = (dist / "courses.html").read_text(encoding="utf-8")
    for course in courses:
        anchor = f'{course["id"]}-workshop'
        is_session = bool(course.get("audience_tag"))
        if is_session:
            if course.get("workshop") or anchor in blob:
                problems.append(f"session {course['id']} should not have a workshop")
            continue
        if not course.get("workshop"):
            problems.append(f"{course['id']} missing workshop data")
            continue
        project_page = (dist / "projects" / f"{course['project_slug']}.html").read_text(encoding="utf-8")
        if f'id="{anchor}"' not in project_page:
            problems.append(f"{course['id']} workshop not on its project page")
        if f'#{anchor}' not in overview:
            problems.append(f"courses overview missing workshop link for {course['id']}")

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
