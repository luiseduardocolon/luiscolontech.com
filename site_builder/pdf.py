"""Print an HTML file to PDF with headless Chrome. Set CHROME to choose the binary."""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

CANDIDATES = (
    "google-chrome",
    "chromium",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
)


def find_chrome() -> str:
    for name in (os.environ.get("CHROME"), *CANDIDATES):
        if name and (path := shutil.which(name)):
            return path
    raise SystemExit("Chrome not found. Install it, or set CHROME to its path.")


def render(source: Path, target: Path) -> None:
    subprocess.run(
        [
            find_chrome(),
            "--headless=new",
            "--no-sandbox",
            "--disable-gpu",
            "--no-pdf-header-footer",
            f"--print-to-pdf={target}",
            source.as_uri(),
        ],
        check=True,
        capture_output=True,
        timeout=120,
    )
