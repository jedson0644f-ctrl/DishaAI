"""Assemble the explicit, non-sensitive GitHub Pages deployment artifact."""
import shutil
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"


def prepare():
    if DIST.exists():
        shutil.rmtree(DIST)
    (DIST / "static" / "css").mkdir(parents=True)
    (DIST / "static" / "js").mkdir(parents=True)
    (DIST / "static" / "images").mkdir(parents=True)
    (DIST / "static" / "data").mkdir(parents=True)

    shutil.copy2(ROOT / "index.html", DIST / "index.html")
    for relative in (
        "static/css/style.css",
        "static/js/pages.js",
        "static/images/logo.svg",
        "static/data/app-data.json",
    ):
        source = ROOT / relative
        if not source.is_file():
            raise FileNotFoundError(f"Required Pages asset is missing: {relative}")
        shutil.copy2(source, DIST / relative)
    (DIST / ".nojekyll").write_text("", encoding="utf-8")
    print("Prepared GitHub Pages site in dist/")


if __name__ == "__main__":
    prepare()
