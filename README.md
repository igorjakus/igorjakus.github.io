# site

Personal site and blog. `build.py` turns Markdown into static HTML in `_site/`; GitHub Actions deploys it to GitHub Pages on every push to `main`.

```
index.md                         home page intro
posts/YYYY-MM-DD-slug/index.md   a post (front matter: title, date, description, math)
posts/YYYY-MM-DD-slug/*          images and videos next to the post
static/                          copied as-is (style.css, CNAME)
```

Preview locally at http://localhost:8000:

```bash
uv run build.py serve
```

Set `math: true` in a post's front matter to load KaTeX (`$inline$`, `$$display$$`).
