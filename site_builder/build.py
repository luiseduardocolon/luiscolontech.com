"""Build the site into dist/. Run: uv run python -m site_builder.build [--pdf]"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import tomllib
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined
from markupsafe import Markup, escape

from . import data, pdf
from .resume import load

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
PRINT = ROOT / "dist-print"


def inline_md(text: str) -> Markup:
    """Bold only; everything else is escaped."""
    return Markup(re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", str(escape(text))))


def dump(value: dict) -> str:
    return json.dumps(value, indent=2, ensure_ascii=False) + "\n"


def highlight(text: str) -> Markup:
    """Mark JSON keys, strings and numbers for the first paint; console.js does the same."""
    out, pos = [], 0
    for m in re.finditer(r'("(?:[^"\\]|\\.)*")(\s*:)?|\b\d+\b', text):
        out.append(escape(text[pos : m.start()]))
        if m[2]:
            out.append(Markup('<span class="k">{}</span>{}').format(m[1], m[2]))
        else:
            out.append(Markup('<span class="{}">{}</span>').format("s" if m[1] else "n", m[0]))
        pos = m.end()
    out.append(escape(text[pos:]))
    return Markup("").join(out)


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def build(make_pdf: bool = False) -> None:
    site = tomllib.loads((ROOT / "content/site.toml").read_text(encoding="utf-8"))
    env = Environment(
        loader=FileSystemLoader(ROOT / "templates"),
        autoescape=True,
        undefined=StrictUndefined,
        trim_blocks=True,
        lstrip_blocks=True,
    )
    env.filters["md"] = inline_md

    for folder in (DIST, PRINT):
        shutil.rmtree(folder, ignore_errors=True)
    shutil.copytree(ROOT / "static", DIST)

    featured = [
        *({"kind": "Project", "title": p["name"], "note": p["summary"], "url": p["url"]}
          for p in site["projects"] if p.get("featured")),
        *({"kind": "Talk", "title": t["title"], "note": t["note"], "url": t["url"]}
          for t in site["talks"] if t.get("featured")),
        *({"kind": "Writing", "title": w["title"], "note": w["note"], "url": w["url"]}
          for w in site["writing"] if w.get("featured")),
    ]  # fmt: skip

    for version in site["versions"]:
        resume = load(ROOT / f"content/resumes/{version['resume']}.md")
        prefix = f"/{version['slug']}" if version["slug"] else ""
        out = DIST / version["slug"]
        cv = data.cv_json(resume, site, version)
        preview = {
            "proof": cv["proof"],
            "basics": {k: cv["basics"][k] for k in ("name", "label", "email", "location")},
        }
        write(out / "cv.json", dump(cv))
        write(out / "resume.md", resume.markdown)
        context = {
            "site": site,
            "version": version,
            "resume": resume,
            "prefix": prefix,
            "home": not prefix,
            "featured": featured,
            "preview": highlight(dump(preview)),
            "person": Markup(json.dumps(data.person_ld(resume, site), ensure_ascii=False)
                             .replace("<", "\\u003c")),
        }  # fmt: skip
        write(out / "index.html", env.get_template("home.html").render(context))
        write(PRINT / f"{version['resume']}.html", env.get_template("print.html").render(context))
        if make_pdf:
            pdf.render(PRINT / f"{version['resume']}.html", out / version["pdf"])

    front = load(ROOT / f"content/resumes/{site['versions'][0]['resume']}.md")
    shared = {"site": site, "version": site["versions"][0], "resume": front, "prefix": ""}
    write(DIST / "talks" / "index.html", env.get_template("talks.html").render(shared))
    write(DIST / "404.html", env.get_template("404.html").render(shared))
    write(DIST / "talks.json", dump(data.talks_json(site)))
    write(DIST / "projects.json", dump(data.projects_json(site)))
    write(DIST / "llms.txt", data.llms_txt(front, site))
    write(DIST / "robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {site['url']}/sitemap.xml\n")
    urls = "".join(f"<url><loc>{site['url']}{p}</loc></url>" for p in ("/", "/talks/"))
    write(
        DIST / "sitemap.xml",
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n',
    )


if __name__ == "__main__":
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--pdf", action="store_true", help="also make the PDFs (needs Chrome)")
    build(make_pdf=args.parse_args().pdf)
    print(f"Built {DIST}")
