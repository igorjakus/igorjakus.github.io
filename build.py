# /// script
# requires-python = ">=3.12"
# dependencies = ["markdown>=3.7"]
# ///
"""Build the site: index.md + posts/<date>-<slug>/index.md -> _site/."""

import datetime as dt
import html
import shutil
import sys
from dataclasses import dataclass
from pathlib import Path

import markdown

ROOT = Path(__file__).parent
OUT = ROOT / "_site"
AUTHOR = "Igor Jakus"
SITE_URL = "https://igorjakus.github.io"
TOGGLE = (
    '<button class="theme-toggle" type="button" aria-label="Toggle dark mode">'
    '<svg class="moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
    'stroke-linecap="round" stroke-linejoin="round"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg>'
    '<svg class="sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
    'stroke-linecap="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4'
    'M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg></button>'
)
KATEX = "https://cdn.jsdelivr.net/npm/katex@0.16.11/dist"


@dataclass
class Post:
    slug: str
    title: str
    date: dt.date
    description: str
    math: bool
    image: str
    body: str
    src: Path

    @property
    def url(self) -> str:
        return f"/blog/{self.slug}/"


def render_md(text: str) -> str:
    return markdown.markdown(
        text, extensions=["tables", "fenced_code", "footnotes", "toc", "smarty"]
    )


def parse(path: Path) -> tuple[dict[str, str], str]:
    _, head, body = path.read_text().split("---\n", 2)
    meta = dict(line.split(": ", 1) for line in head.strip().splitlines())
    return meta, body


def load_post(directory: Path) -> Post:
    meta, body = parse(directory / "index.md")
    return Post(
        slug=directory.name[len("YYYY-MM-DD-"):],
        title=meta["title"],
        date=dt.date.fromisoformat(meta["date"]),
        description=meta.get("description", ""),
        math=meta.get("math") == "true",
        image=meta.get("image", ""),
        body=render_md(body),
        src=directory,
    )


def fmt_date(d: dt.date) -> str:
    return f"{d.day} {d:%b %Y}"


def page(
    title: str,
    content: str,
    description: str = "",
    math: bool = False,
    url: str = "/",
    image: str = "",
    og_type: str = "website",
) -> str:
    katex = (
        f'<link rel="stylesheet" href="{KATEX}/katex.min.css">\n'
        f'<script defer src="{KATEX}/katex.min.js"></script>\n'
        f'<script defer src="{KATEX}/contrib/auto-render.min.js" '
        "onload=\"renderMathInElement(document.body,{delimiters:["
        "{left:'$$',right:'$$',display:true},{left:'$',right:'$',display:false}]})\"></script>\n"
        if math
        else ""
    )
    card = (
        f'<meta property="og:image" content="{SITE_URL}{image}">\n'
        '<meta property="og:image:width" content="1200">\n'
        '<meta property="og:image:height" content="630">\n'
        '<meta name="twitter:card" content="summary_large_image">\n'
        if image
        else '<meta name="twitter:card" content="summary">\n'
    )
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description)}">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="{AUTHOR}">
<meta property="og:title" content="{html.escape(title.removesuffix(f" · {AUTHOR}"))}">
<meta property="og:description" content="{html.escape(description)}">
<meta property="og:url" content="{SITE_URL}{url}">
{card}<link rel="canonical" href="{SITE_URL}{url}">
<script>try{{const t=localStorage.getItem("theme");if(t)document.documentElement.dataset.theme=t}}catch(e){{}}</script>
<link rel="stylesheet" href="/style.css">
<link rel="alternate" type="application/atom+xml" title="{AUTHOR}" href="/feed.xml">
{katex}</head>
<body>
<header><a href="/" class="name">{AUTHOR}</a><nav><a href="/feed.xml">rss</a>{TOGGLE}</nav></header>
<main>
{content}
</main>
<script src="/site.js" defer></script>
</body>
</html>
"""


def post_page(post: Post) -> str:
    content = (
        f"<article>\n<h1>{html.escape(post.title)}</h1>\n"
        f'<p class="meta"><time datetime="{post.date}">{fmt_date(post.date)}</time></p>\n'
        f"{post.body}\n</article>"
    )
    image = f"{post.url}{post.image}" if post.image else ""
    return page(
        f"{post.title} · {AUTHOR}", content, post.description, post.math,
        url=post.url, image=image, og_type="article",
    )


def index_page(posts: list[Post]) -> str:
    _, intro = parse(ROOT / "index.md")
    items = "\n".join(
        f'<li><time datetime="{p.date}">{fmt_date(p.date)}</time>'
        f'<a href="{p.url}">{html.escape(p.title)}</a></li>'
        for p in posts
    )
    content = f'{render_md(intro)}\n<h2>Blog</h2>\n<ul class="posts">\n{items}\n</ul>'
    return page(AUTHOR, content, f"{AUTHOR}'s personal site and blog")


def feed(posts: list[Post]) -> str:
    def ts(d: dt.date) -> str:
        return f"{d}T00:00:00Z"

    entries = "\n".join(
        f"""<entry>
<title>{html.escape(p.title)}</title>
<link href="{SITE_URL}{p.url}"/>
<id>{SITE_URL}{p.url}</id>
<updated>{ts(p.date)}</updated>
<summary>{html.escape(p.description)}</summary>
</entry>"""
        for p in posts
    )
    updated = ts(posts[0].date) if posts else ts(dt.date.today())
    return f"""<?xml version="1.0" encoding="utf-8"?>
<feed xmlns="http://www.w3.org/2005/Atom">
<title>{AUTHOR}</title>
<link href="{SITE_URL}/"/>
<link rel="self" href="{SITE_URL}/feed.xml"/>
<id>{SITE_URL}/</id>
<updated>{updated}</updated>
<author><name>{AUTHOR}</name></author>
{entries}
</feed>
"""


def build() -> None:
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(ROOT / "static", OUT)
    posts = sorted(
        (load_post(d) for d in (ROOT / "posts").iterdir() if (d / "index.md").exists()),
        key=lambda p: p.date,
        reverse=True,
    )
    for post in posts:
        dest = OUT / "blog" / post.slug
        shutil.copytree(post.src, dest, ignore=shutil.ignore_patterns("index.md"))
        (dest / "index.html").write_text(post_page(post))
    (OUT / "index.html").write_text(index_page(posts))
    (OUT / "feed.xml").write_text(feed(posts))
    print(f"built {len(posts)} posts -> {OUT}")


if __name__ == "__main__":
    build()
    if sys.argv[1:] == ["serve"]:
        import functools
        import http.server

        handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=OUT)
        print("serving http://localhost:8000")
        http.server.ThreadingHTTPServer(("localhost", 8000), handler).serve_forever()
