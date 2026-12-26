"""Copy the resume masters into content/resumes, ready to be public.

    uv run python -m site_builder.import_resumes PATH/TO/masters

Takes the newest dated file for each version, removes the phone number, points
the portfolio link at this site, and drops wording that only works on paper.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

from .resume import PHONE, parse

TARGET = Path(__file__).resolve().parent.parent / "content/resumes"
SOURCES = {
    "devrel": "master-devrel_*.md",
    "tpm": "master-tpm_*.md",
    "em": "master-em_*.md",
    "ai": "AI-Applied_SolutionsArchitect_*.md",
}


def clean(text: str) -> str:
    text = re.sub(r" \| " + PHONE.pattern, "", text)
    text = re.sub(r"Portfolio: \S+", "Portfolio: luiscolontech.com", text)
    return text.replace(" (links below)", "")


def main(folder: Path) -> None:
    for name, pattern in SOURCES.items():
        found = sorted(folder.glob(pattern))
        if not found:
            raise SystemExit(f"No file matches {pattern} in {folder}")
        text = clean(found[-1].read_text(encoding="utf-8"))
        parse(text)  # stops here if a phone number is left or the format is off
        (TARGET / f"{name}.md").write_text(text, encoding="utf-8")
        print(f"{found[-1].name} -> content/resumes/{name}.md")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(Path(sys.argv[1]))
