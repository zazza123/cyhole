"""The documentation site: every page is in the navigation, and no published address is lost."""

import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CONFIG = tomllib.loads((ROOT / "zensical.toml").read_text(encoding = "utf-8"))["project"]
DOCS = ROOT / CONFIG["docs_dir"]


def nav_pages(entries):
    # An entry is a page alone (the overview of its section) or {title: page or entries}.
    for entry in entries:
        for target in [entry] if isinstance(entry, str) else entry.values():
            if isinstance(target, list):
                yield from nav_pages(target)
            elif not target.startswith(("http://", "https://")):
                yield target


def test_every_nav_entry_exists():
    assert [page for page in nav_pages(CONFIG["nav"]) if not (DOCS / page).is_file()] == []


def test_every_page_is_in_the_nav():
    pages = {path.relative_to(DOCS).as_posix() for path in DOCS.rglob("*.md")}
    assert pages - set(nav_pages(CONFIG["nav"])) == set()


def test_every_published_address_has_a_page():
    # The pages that were online with MkDocs: links to them are all over the web
    # and on the PyPI page of the released versions.
    published = (Path(__file__).parent / "published_pages.txt").read_text(encoding = "utf-8").split()
    assert len(published) == 62
    assert [page for page in published if not (DOCS / page).with_suffix(".md").is_file()] == []


def test_page_addresses_keep_their_html_ending():
    assert CONFIG["use_directory_urls"] is False


def test_the_logo_of_the_released_pypi_page_stays():
    # The README is the page of each release on PyPI, and reads the logo from main.
    assert (ROOT / "docs" / "public" / "config" / "images" / "logo.png").is_file()
