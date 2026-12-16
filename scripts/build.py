# /// script
# requires-python = ">=3.10"
# dependencies = [
#   "markdown-it-py==4.0.0", "pygments==2.19.2",
#   "mdit-py-plugins==0.5.0", "latex2mathml==3.78.1",
# ]
# ///
"""运行 uv run scripts/build.py，生成可离线阅读的静态页面。"""

import argparse
import json
import re
from html import escape
from pathlib import Path
from urllib.parse import quote
from zipfile import ZIP_DEFLATED, ZipFile

from latex2mathml.converter import convert
from markdown_it import MarkdownIt
from mdit_py_plugins.dollarmath import dollarmath_plugin
from pygments import lex
from pygments.lexers import get_lexer_by_name
from pygments.token import Token
from pygments.util import ClassNotFound

ROOT = Path(__file__).resolve().parents[1]


def render_template(name, **data):
    text = (ROOT / "templates" / name).read_text(encoding="utf-8")
    return re.sub(r"\{\{(\w+)\}\}", lambda m: str(data[m[1]]), text)


def highlight(code, language, _attrs):
    """Use the syntax colors supplied by Docsify's Vue theme, with no runtime CDN."""
    try:
        lexer = get_lexer_by_name(language, stripnl=False, ensurenl=False)
    except ClassNotFound:
        return escape(code)
    classes = {
        Token.Comment: "comment", Token.Keyword: "keyword", Token.Name.Builtin: "function",
        Token.Name.Function: "function", Token.Literal.Number: "number",
        Token.Literal.String: "string", Token.Operator: "operator",
    }
    parts = []
    for kind, text in lex(code, lexer):
        css = next((c for parent, c in classes.items() if kind in parent), None)
        parts.append(f'<span class="token {css}">{escape(text)}</span>' if css else escape(text))
    return "".join(parts)


def formula(tex, options):
    """Embed native MathML once, so the archive works without a CDN."""
    display = "block" if options["display_mode"] else "inline"
    return convert(tex.strip(), display=display)


def figure(name):
    if name == "bm25":
        # Frequency on [0, 10], k1=1.2 and document length equal to average length.
        points = []
        for i in range(101):
            frequency = i / 10
            value = 2.2 * frequency / (frequency + 1.2)
            points.append(f"{54 + 48 * frequency:.2f},{232 - 90 * value:.2f}")
        return render_template("bm25.html", curve=" ".join(points))
    return render_template(f"{name}.html")


MD = MarkdownIt("commonmark", {"html": False, "highlight": highlight}).enable("table")
MD.use(dollarmath_plugin, renderer=formula, allow_labels=False, allow_space=False)
FIGURES = (
    "pipeline", "evolution", "boundary", "pooling", "chunking", "cosine", "contrastive",
    "multimodal", "ann_index", "window", "bm25", "graphquery", "ranking", "crag",
    "structured", "support", "triad", "metrics",
)


def markdown(source, route=""):
    """Render a section. Markdown uses h4/h5 for the section's local h2/h3."""
    for name in FIGURES:
        source = source.replace(f"<!-- {name} -->", f"WIDGET{name}")
    tokens = MD.parse(source)
    for token in tokens:
        if token.type in ("heading_open", "heading_close") and route:
            level = max(2, int(token.tag[1:]) - 2)
            token.tag = f"h{level}"
        for child in token.children or []:
            for attr in ("href", "src"):
                url = child.attrGet(attr) or ""
                if url.startswith("../"):
                    child.attrSet(attr, url.removeprefix("../index.html") if url.startswith("../index.html#") else url[3:])
                if attr == "href" and url.endswith(".md"):
                    child.attrSet("download", "")
    body = MD.renderer.render(tokens, MD.options, {})
    body = body.replace("<table>", '<div class="table-scroll" tabindex="0"><table>')
    body = body.replace("</table>", "</table></div>")
    body = re.sub(
        r'<p><img src="(assets/images/[^"]+)" alt="([^"]*)"\s*/?></p>',
        lambda m: (
            f'<figure class="wiki-figure"><img src="{m[1]}" alt="{m[2]}" loading="lazy">'
            + (f"<figcaption>{m[2]}</figcaption>" if m[2] else "")
            + "</figure>"
        ),
        body,
    )
    for name in FIGURES:
        marker = f"<p>WIDGET{name}</p>"
        if marker in body:
            body = body.replace(marker, figure(name))
    return body


def chapters(text):
    """Split at Markdown headings only, so a # inside a Python block stays code."""
    headings = [(t.map[0], t.tag) for t in MD.parse(text)
                if t.type == "heading_open" and t.tag in ("h2", "h3") and t.level == 0]
    if not headings or headings[0][1] != "h2":
        raise ValueError("正文需要以 ## 章标题、### 节标题分层")
    lines = text.splitlines()
    result = []
    intro = "\n".join(lines[1:headings[0][0]])
    for i, (start, tag) in enumerate(headings):
        end = headings[i + 1][0] if i + 1 < len(headings) else len(lines)
        title = escape(lines[start].lstrip("# ").strip())
        body = "\n".join(lines[start + 1:end]).strip()
        if tag == "h2":
            if body or (result and not result[-1]["sections"]):
                raise ValueError(f"章标题下需先写节标题，请检查 {title}")
            result.append({"title": title, "sections": []})
        else:
            if not title or not body:
                raise ValueError(f"节标题或正文为空，请检查 {title}")
            group = result[-1]["sections"]
            route = f"/chapter{len(result)}/{len(group)+1:02d}"
            group.append((route, title, markdown(body, route)))
    if not result[-1]["sections"]:
        raise ValueError("最后一章没有内容")
    return markdown(intro), result


def badge(label, value, tone, href=None, download=False):
    inside = f"<span>{label}</span><b>{value}</b>"
    if href:
        opt = " download" if download else ""
        return f'<a class="badge {tone}" href="{href}"{opt}>{inside}</a>'
    return f'<span class="badge {tone}">{inside}</span>'


def render_note(note, others):
    full = (ROOT / note["md_path"]).read_text(encoding="utf-8")
    intro, groups = chapters(full)
    toc, outline, sections = [], [], []
    for group in groups:
        rows = []
        for route, title, content in group["sections"]:
            link = f'<a href="#{route}" data-section="{route}">{title}</a>'
            rows.append("<li>" + link + "</li>")
            sections.append(
                f'<section class="unit" data-route="{route}" data-chapter="{group["title"]}" '
                f'data-title="{title}"><h1><a class="anchor" href="#{route}"><span>{title}</span></a></h1>'
                f'{content}</section>'
            )
        items = "".join(rows)
        toc.append(f'<li>{group["title"]}<ul>{items}</ul></li>')
        outline.append(f'<h3>{group["title"]}</h3><ul>{items}</ul>')
    first = "#" + groups[0]["sections"][0][0]
    facts = [badge("章节", f"{len(groups)} 章", "red"),
             badge("学习笔记", f"{len(sections)} 节", "aqua")]
    figures = sum(full.count(f"<!-- {name} -->") for name in FIGURES) + len(re.findall(r"!\[[^\]]*\]\(assets/images/", full))
    if figures:
        facts.append(badge("概念图解", f"{figures} 幅", "teal"))
    actions = [badge("📖 分节阅读", "第一节", "green", first),
               badge("📄 完整笔记", "阅读全文", "blue", "#/all")]
    resources = []
    glossary = ""
    if path := note.get("glossary"):
        glossary_title, _, table = (ROOT / path).read_text(encoding="utf-8").partition("\n")
        heading = escape(glossary_title.removeprefix("# ").strip())
        glossary = f'<h2 id="terms"><a class="anchor" href="#/?id=terms"><span>{heading}</span></a></h2>' + markdown(table)
        actions.append(badge("📚 概念速查", "易混辨析", "violet", "#/?id=terms"))
        resources.append('<li><a href="#/?id=terms">易混概念速查</a></li>')
        resources.append(f'<li><a href="{quote(path)}" download>下载概念速查表</a></li>')
    links = "".join(f'<li><a href="{quote(p["path"])}">{escape(p["title"])}</a></li>' for p in others)
    return render_template(
        "article.html", title=escape(note["title"]), topic=escape(note["topic"]),
        summary=escape(note["summary"]), logo=quote(note["logo"]), md_path=quote(note["md_path"]),
        resources="".join(resources), glossary=glossary,
        toc="".join(toc), article="\n".join(sections), intro=intro, outline="\n".join(outline),
        start=first, facts="".join(facts), actions="".join(actions),
        other_notes=f"<ul><li>其他笔记<ul>{links}</ul></li></ul>" if links else "",
    )


def build(bundle=False):
    files = {"assets/site.css", "assets/reader.js"}
    files.update(p.relative_to(ROOT).as_posix() for p in (ROOT / "assets/vendor").glob("*") if p.is_file())
    files.update(p.relative_to(ROOT).as_posix() for p in (ROOT / "assets/images").glob("*") if p.is_file())
    series = json.loads((ROOT / "content/series.json").read_text(encoding="utf-8"))
    notes = [note for note in series if note.get("slug")]
    if not notes:
        raise ValueError("至少需要一份有正文的笔记")
    used = set()
    for i, note in enumerate(notes):
        slug = note["slug"]
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug) or slug in used or slug == "index":
            raise ValueError(f"文章标识无效或重复 {slug}")
        used.add(slug)
        note["path"] = f"{slug}.html" if i else "index.html"
        note["md_path"] = f"content/{slug}.md"
        note.setdefault("logo", "assets/logo.png")
        note.setdefault("topic", "RAG 学习手记")
        title = (ROOT / note["md_path"]).read_text(encoding="utf-8").splitlines()[0]
        if not title.startswith("# "):
            raise ValueError(f'{note["md_path"]} 首行应为一级标题')
        note["title"] = title[2:].strip()
        files.update((note["path"], note["logo"], note["md_path"]))
    for note in notes:
        html = render_note(note, [other for other in notes if other is not note])
        (ROOT / note["path"]).write_text(html, encoding="utf-8")
        if note.get("glossary"):
            files.add(note["glossary"])
        print(note["path"], note["title"])
    for file in files:
        if Path(file).is_absolute() or ".." in Path(file).parts or not (ROOT / file).resolve().is_relative_to(ROOT):
            raise ValueError(f"无效的资源路径 {file}")
        if not (ROOT / file).is_file():
            raise FileNotFoundError(file)
    if bundle:
        dest = ROOT / "dist/RAG-分享包.zip"
        dest.parent.mkdir(exist_ok=True)
        with ZipFile(dest, "w", compression=ZIP_DEFLATED) as archive:
            for file in sorted(files):
                archive.write(ROOT / file, file)
        print(dest.relative_to(ROOT))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bundle", action="store_true", help="打包已收录的文章和配套材料")
    build(bundle=parser.parse_args().bundle)
