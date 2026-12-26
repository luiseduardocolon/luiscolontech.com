"""Turn a parsed resume and site.toml into the files the site serves."""

from __future__ import annotations

import re

from .resume import Resume


def cv_json(resume: Resume, site: dict, version: dict) -> dict:
    """JSON Resume (jsonresume.org), plus a short `proof` block."""
    base = site["url"] + (f"/{version['slug']}" if version["slug"] else "")
    city, _, region = resume.location.partition(", ")
    education = []
    for line in resume.education:
        parts = [p.strip(" *") for p in line.split(" | ")]
        if len(parts) == 3:
            study, _, area = parts[0].partition(" ")
            start, _, end = parts[2].partition("–")
            education.append(
                {
                    "institution": parts[1],
                    "studyType": study,
                    "area": area,
                    "startDate": start,
                    "endDate": end,
                }
            )
    return {
        "proof": site["proof"],
        "basics": {
            "name": resume.name,
            "label": resume.title,
            "email": resume.email,
            "url": site["url"],
            "location": {"city": city, "region": region, "countryCode": "US"},
            "profiles": [
                {"network": "LinkedIn", "username": "elecee", "url": site["linkedin"]},
                {"network": "GitHub", "username": "luiseduardocolon", "url": site["github"]},
            ],
            "summary": resume.summary,
        },
        "work": [
            {
                "name": role.company,
                "position": role.title,
                "location": role.location,
                "description": role.about,
                "startDate": role.start,
                "endDate": role.end,
                "highlights": role.points,
            }
            for role in resume.roles
        ],
        "projects": projects_json(site)["projects"],
        "skills": [{"name": name, "keywords": split_list(text)} for name, text in resume.skills],
        "education": education,
        "publications": [
            {
                "name": item["title"],
                "publisher": item["venue"],
                "releaseDate": item["date"],
                "url": item["url"],
            }
            for item in site["writing"]
        ],
        "meta": {"canonical": f"{base}/cv.json", "pdf": f"{base}/{version['pdf']}"},
        "$schema": "https://raw.githubusercontent.com/jsonresume/resume-schema/v1.0.0/schema.json",
    }


def split_list(text: str) -> list[str]:
    """Split on commas and semicolons that aren't inside brackets."""
    parts = re.split(r"[,;]\s+(?![^(]*\))", text.rstrip("."))
    return [re.sub(r"^and ", "", p).strip() for p in parts if p.strip()]


def talks_json(site: dict) -> dict:
    keep = ("title", "event", "year", "kind", "language", "note", "url")
    return {"talks": [{k: t[k] for k in keep if k in t} for t in site["talks"]]}


def projects_json(site: dict) -> dict:
    return {
        "projects": [
            {
                "name": p["name"],
                "description": p["summary"],
                "url": p["url"],
                "keywords": p["stack"],
            }
            for p in site["projects"]
        ]
    }


def llms_txt(resume: Resume, site: dict) -> str:
    """A plain summary for AI tools, in the llms.txt format (llmstxt.org)."""
    out = [f"# {resume.name}", "", f"> {resume.title}, {resume.location}. {resume.summary}", ""]
    out += [f"Contact: {resume.email} or {site['linkedin']}", ""]
    out += ["## Full record", ""]
    out += [
        f"- [Resume in Markdown]({site['url']}/resume.md): every role, date and result",
        f"- [Resume in JSON]({site['url']}/cv.json): the same facts in JSON Resume format",
        f"- [Resume in PDF]({site['url']}/{site['versions'][0]['pdf']})",
        f"- [Talks]({site['url']}/talks.json)",
        f"- [Projects]({site['url']}/projects.json)",
        "",
        "## Experience",
        "",
    ]
    for role in resume.roles:
        out.append(f"- {role.title}, {role.company}, {role.dates}: {role.points[0]}")
    out += ["", "## Skills", ""]
    out += [f"- {name}: {text}" for name, text in resume.skills]
    out += ["", "## Writing", ""]
    out += [f"- [{w['title']}]({w['url']}): {w['venue']}, {w['date'][:4]}" for w in site["writing"]]
    return "\n".join(out) + "\n"


def person_ld(resume: Resume, site: dict) -> dict:
    return {
        "@context": "https://schema.org",
        "@type": "ProfilePage",
        "url": site["url"],
        "mainEntity": {
            "@type": "Person",
            "name": resume.name,
            "alternateName": ["Luis Colon", "Luis Eduardo Colon"],
            "description": resume.summary,
            "email": f"mailto:{resume.email}",
            "url": site["url"],
            "image": f"{site['url']}/portrait.jpg",
            "address": {
                "@type": "PostalAddress",
                "addressLocality": "Seattle",
                "addressRegion": "WA",
                "addressCountry": "US",
            },
            "sameAs": [site["linkedin"], site["github"], site["substack"]],
            "alumniOf": [
                {"@type": "CollegeOrUniversity", "name": "Southern New Hampshire University"},
                {"@type": "CollegeOrUniversity", "name": "Iowa State University"},
            ],
            "knowsAbout": [
                "Developer relations",
                "API adoption",
                "Developer experience",
                "AWS CloudFormation",
                "Applied AI",
                "Model Context Protocol",
            ],
        },
    }
