import json
import re
import tomllib
from html.parser import HTMLParser
from pathlib import Path

import jsonschema
import pytest

from site_builder import build
from site_builder.import_resumes import clean
from site_builder.resume import PHONE, load, parse

ROOT = Path(__file__).resolve().parent.parent
RESUMES = sorted((ROOT / "content/resumes").glob("*.md"))
VERSIONS = ["", "tpm", "em", "ai"]


@pytest.fixture(scope="session")
def dist(tmp_path_factory):
    folder = tmp_path_factory.mktemp("site")
    build.DIST, build.PRINT = folder / "dist", folder / "print"
    build.build()
    return build.DIST


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.refs, self.ids = [], set()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.ids.add(attrs.get("id"))
        for key in ("href", "src", "srcset"):
            if attrs.get(key) and attrs.get("rel") != "canonical":
                self.refs.append(attrs[key])


@pytest.mark.parametrize("path", RESUMES, ids=lambda p: p.stem)
def test_every_resume_bullet_is_parsed(path):
    resume = load(path)
    text = path.read_text(encoding="utf-8")
    jobs = text.split("## PROFESSIONAL EXPERIENCE")[1].split("\n## ")[0]
    assert sum(len(r.points) for r in resume.roles) == len(re.findall(r"^- ", jobs, re.M))
    assert len(resume.skills) == 4
    assert all(r.points and r.start < r.end for r in resume.roles)


@pytest.mark.parametrize("slug", VERSIONS)
def test_cv_json_is_valid_json_resume(dist, slug):
    schema = json.loads((ROOT / "tests/jsonresume-schema.json").read_text(encoding="utf-8"))
    cv = json.loads((dist / slug / "cv.json").read_text(encoding="utf-8"))
    jsonschema.validate(cv, schema)
    assert cv["work"][0]["name"].startswith("T-Mobile")


def test_no_phone_number_is_published(dist):
    for path in [*dist.rglob("*"), *RESUMES, ROOT / "content/site.toml"]:
        if path.suffix in {".html", ".json", ".md", ".txt", ".toml"}:
            assert not PHONE.search(path.read_text(encoding="utf-8")), path


def test_a_phone_number_stops_the_build():
    text = RESUMES[0].read_text(encoding="utf-8")
    with_phone = text.replace("@me.com", "@me.com | 206-555-0100", 1)
    with pytest.raises(ValueError, match="phone"):
        parse(with_phone)
    assert clean(with_phone) == text


def test_internal_links_resolve(dist):
    pages = {p: Links() for p in dist.rglob("*.html")}
    for path, links in pages.items():
        links.feed(path.read_text(encoding="utf-8"))
    for path, links in pages.items():
        for ref in links.refs:
            if ref.startswith("#"):
                assert ref[1:] in links.ids, f"{path}: {ref}"
            elif ref.startswith("/") and not ref.endswith(".pdf"):
                file, _, anchor = ref.partition("#")
                target = dist / file.lstrip("/")
                target = target / "index.html" if target.is_dir() else target
                assert target.exists(), f"{path}: {ref}"
                assert not anchor or anchor in pages[target].ids, f"{path}: {ref}"


def test_only_the_front_page_is_indexed(dist):
    assert "noindex" not in (dist / "index.html").read_text(encoding="utf-8")
    sitemap = (dist / "sitemap.xml").read_text(encoding="utf-8")
    for slug in VERSIONS[1:]:
        assert 'content="noindex"' in (dist / slug / "index.html").read_text(encoding="utf-8")
        assert f"/{slug}" not in sitemap


def test_console_shows_the_real_command(dist):
    home = (dist / "index.html").read_text(encoding="utf-8")
    assert "curl -L luiscolontech.com/cv.json" in home


def test_every_page_has_analytics_when_a_token_is_set(dist):
    site = tomllib.loads((ROOT / "content/site.toml").read_text(encoding="utf-8"))
    for page in dist.rglob("*.html"):
        html = page.read_text(encoding="utf-8")
        assert html.count("data-cf-beacon") == (1 if site["analytics_token"] else 0), page
