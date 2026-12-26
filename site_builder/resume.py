"""Parse the Markdown resumes in content/resumes into plain data.

The format is the one the resume masters already use:
`## SECTION`, `### Company | Location`, an italic line about the company,
`**Role** | dates`, then bullets.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

MONTHS = {
    m: i for i, m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(), start=1)
}
ROLE = re.compile(r"^\*\*(?P<title>.+?)\*\* \| (?P<dates>.+)$")
SKILL = re.compile(r"^- \*\*(?P<name>.+?):\*\* (?P<text>.+)$")
PHONE = re.compile(r"(?<!\d)(?:\+?1[ .-]?)?\(?\d{3}\)?[ .-]\d{3}[ .-]\d{4}(?!\d)")


@dataclass
class Role:
    company: str
    location: str
    about: str
    title: str
    dates: str
    points: list[str] = field(default_factory=list)

    @property
    def start(self) -> str:
        return iso_date(self.dates.split("–")[0])

    @property
    def end(self) -> str:
        return iso_date(self.dates.split("–")[-1])

    @property
    def years(self) -> str:
        return f"{self.start[:4]} to {self.end[:4]}"


@dataclass
class Project:
    name: str
    stack: str
    text: str


@dataclass
class Resume:
    name: str
    title: str
    tagline: str
    location: str
    email: str
    summary: str
    skills: list[tuple[str, str]]
    projects: list[Project]
    roles: list[Role]
    earlier: str
    education: list[str]
    publications: list[tuple[str, list[str]]]
    markdown: str


def iso_date(text: str) -> str:
    """'Dec 2023' -> '2023-12'; '2004' -> '2004'."""
    parts = text.split()
    if len(parts) == 2:
        return f"{parts[1]}-{MONTHS[parts[0]]:02d}"
    return parts[0]


def _bullets(lines: list[str]) -> list[str]:
    return [line[2:].strip() for line in lines if line.startswith("- ")]


def parse(text: str) -> Resume:
    if PHONE.search(text):
        raise ValueError("A phone number is in this resume. The public site leaves it out.")
    head, *rest = re.split(r"^## ", text, flags=re.M)
    sections: dict[str, list[str]] = {}
    for block in rest:
        title, _, body = block.partition("\n")
        sections[title.strip()] = [ln.rstrip() for ln in body.splitlines()]

    def section(*starts: str) -> list[str]:
        for key, lines in sections.items():
            if key.upper().startswith(starts):
                return lines
        return []

    lines = [ln.strip() for ln in head.splitlines() if ln.strip()]
    location, email = (part.strip() for part in lines[3].split(" | ")[:2])

    skills = [(m["name"], m["text"]) for ln in section("CORE SKILLS") if (m := SKILL.match(ln))]

    projects = []
    project_lines = section("AI & AGENTIC", "INDEPENDENT")
    for i, line in enumerate(project_lines):
        if line.startswith("- **"):
            name, _, stack = line[4:].rstrip("*").partition(" | ")
            projects.append(Project(name, stack, project_lines[i + 1].strip().removeprefix("- ")))

    roles: list[Role] = []
    company = where = about = earlier = ""
    for line in section("PROFESSIONAL EXPERIENCE"):
        if line.startswith("### "):
            company, _, where = line[4:].partition(" | ")
            about = ""
        elif line.startswith("*Earlier positions"):
            earlier = line.replace("*", "")
        elif m := ROLE.match(line):
            roles.append(Role(company, where, about, m["title"], m["dates"]))
        elif line.startswith("*"):
            about = line.strip("* ")
        elif line.startswith("- "):
            roles[-1].points.append(line[2:])

    publications: list[tuple[str, list[str]]] = []
    for line in section("SELECTED PUBLICATIONS"):
        if line.startswith("### "):
            publications.append((line[4:], []))
        elif line.startswith("- "):
            publications[-1][1].append(line[2:])

    return Resume(
        name=lines[0].removeprefix("# "),
        title=lines[1].strip("* "),
        tagline=lines[2],
        location=location,
        email=email,
        summary=" ".join(ln for ln in section("SUMMARY") if ln),
        skills=skills,
        projects=projects,
        roles=roles,
        earlier=earlier,
        education=_bullets(section("EDUCATION")),
        publications=publications,
        markdown=text,
    )


def load(path: Path) -> Resume:
    return parse(path.read_text(encoding="utf-8"))
