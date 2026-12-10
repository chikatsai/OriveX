"""Constructors for projects, courses, and the mock-name catalog."""


def episode(n: str, title: str, length: str, points: str, visual: str, exercise: str) -> dict:
    return {
        "n": n,
        "title": title,
        "length": length,
        "points": points,
        "visual": visual,
        "exercise": exercise,
    }


def workshop(
    *,
    name: str,
    goal: str,
    audience: str,
    size: str,
    duration: str,
    prereq: str,
    prep: list[str],
    agenda: list[tuple[str, str, str]],
    outputs: list[str],
    assess: str,
    facilitator: str,
) -> dict:
    return {
        "name": name,
        "goal": goal,
        "audience": audience,
        "size": size,
        "duration": duration,
        "prereq": prereq,
        "prep": prep,
        "agenda": agenda,
        "outputs": outputs,
        "assess": assess,
        "facilitator": facilitator,
    }


def course(
    *,
    id: str,
    code: str,
    product: str,
    group: str,
    title: str,
    summary: str,
    audience: str,
    prereq: str,
    outcomes: list[str],
    length: str,
    episodes: list[dict],
    downloads: str,
    project_slug: str,
    note: str = "",
    extra_html: str = "",
    workshop: dict | None = None,
) -> dict:
    return {
        "id": id,
        "code": code,
        "product": product,
        "group": group,
        "title": title,
        "summary": summary,
        "audience": audience,
        "prereq": prereq,
        "outcomes": outcomes,
        "length": length,
        "episodes": episodes,
        "downloads": downloads,
        "project_slug": project_slug,
        "note": note,
        "extra_html": extra_html,
        "workshop": workshop,
    }


def project(
    *,
    slug: str,
    num: str,
    name: str,
    title: str,
    blurb: str,
    domain: str,
    tone: str,
    lead: str,
    notice: str,
    concept_html: str,
    flow_caption: str,
    flow: list[tuple[str, str]],
    table: list[tuple[str, str, str, str]],
    course_ids: list[str],
) -> dict:
    return {
        "slug": slug,
        "num": num,
        "name": name,
        "title": title,
        "blurb": blurb,
        "domain": domain,
        "tone": tone,
        "lead": lead,
        "notice": notice,
        "concept_html": concept_html,
        "flow_caption": flow_caption,
        "flow": flow,
        "table": table,
        "course_ids": course_ids,
    }
