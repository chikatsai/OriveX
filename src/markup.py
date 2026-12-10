"""Small HTML helpers. Text arguments are escaped; builders return fragments."""

import html


def esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def p(text: str) -> str:
    return f"<p>{esc(text)}</p>"


def p_html(fragment: str) -> str:
    """Paragraph that already contains trusted markup, such as a 待補 chip."""
    return f"<p>{fragment}</p>"


def h3(text: str) -> str:
    return f"<h3>{esc(text)}</h3>"


def ul(items: list[str]) -> str:
    return "<ul>" + "".join(f"<li>{esc(item)}</li>" for item in items) + "</ul>"


def ol(items: list[str]) -> str:
    return "<ol>" + "".join(f"<li>{esc(item)}</li>" for item in items) + "</ol>"


def todo(text: str) -> str:
    return f'<p class="placeholder"><span class="todo">待補</span> {esc(text)}</p>'


def note(text: str) -> str:
    return f'<aside class="notice">{esc(text)}</aside>'


def em_note(text: str) -> str:
    return f'<p class="fine">{esc(text)}</p>'


def span_todo() -> str:
    return '<span class="todo">待補</span>'


def join(*parts: str) -> str:
    return "\n".join(part for part in parts if part)


def flow_html(steps: list[tuple[str, str]]) -> str:
    items = []
    for index, (label, detail) in enumerate(steps, start=1):
        items.append(
            "<li>"
            f'<span class="flow-index">{index}</span>'
            f"<div><strong>{esc(label)}</strong><p>{esc(detail)}</p></div>"
            "</li>"
        )
    return '<ol class="flow">' + "".join(items) + "</ol>"


def table_html(rows: list[tuple[str, str, str, str]]) -> str:
    body = []
    for layer, method, where, remark in rows:
        body.append(
            "<tr>"
            f"<td>{esc(layer)}</td>"
            f"<td>{esc(method)}</td>"
            f"<td>{esc(where)}</td>"
            f"<td>{esc(remark)}</td>"
            "</tr>"
        )
    return (
        '<div class="table-wrap"><table>'
        "<thead><tr><th>層級</th><th>技術或方法</th><th>用在哪裡</th><th>備註</th></tr></thead>"
        f"<tbody>{''.join(body)}</tbody></table></div>"
    )
