"""Check the built PDFs: right text, no phone number, sensible length."""

import tomllib
from pathlib import Path

from pypdf import PdfReader

from site_builder.resume import PHONE

ROOT = Path(__file__).resolve().parent.parent
site = tomllib.loads((ROOT / "content/site.toml").read_text(encoding="utf-8"))
for version in site["versions"]:
    path = ROOT / "dist" / version["slug"] / version["pdf"]
    pages = PdfReader(path).pages
    text = "\n".join(page.extract_text() for page in pages)
    assert "Luis Col" in text and "T-Mobile DevEdge" in text, f"{path}: text is missing"
    assert not PHONE.search(text), f"{path}: has a phone number"
    assert 2 <= len(pages) <= 5, f"{path}: {len(pages)} pages"
    print(f"{path.name}: {len(pages)} pages")
