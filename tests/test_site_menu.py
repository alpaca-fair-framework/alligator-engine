"""The menu: one definition, the same links on every page, rows of categories.

`py/site_menu.py` holds the menu; phase `site` writes it into every generated page
and between the markers of the three hand-written pages of the viewer.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "py"))

import site_menu as sm  # noqa: E402

DOCS = ROOT / "docs"
PAGES = {
    "index.html": "start",
    "method-test.html": "method",
    "format.html": "format",
    "vocab/index.html": "vocab",
    "vocab/triceratops/index.html": "triceratops",
    "ontology/index.html": "ontology",
    "freksa/index.html": "freksa",
}


def _menu(html: str) -> str:
    return html[html.index('<nav class="menu"'):html.index("</nav>") + len("</nav>")]


def test_every_page_has_the_menu_the_definition_gives():
    for page, key in PAGES.items():
        html = (DOCS / page).read_text(encoding="utf-8")
        depth = page.count("/")
        bilingual = depth == 0
        assert _menu(html) == sm.menu(depth=depth, current=key, bilingual=bilingual), page


def test_every_link_of_the_definition_is_in_the_menu_and_leads_to_a_page():
    paths = [path for _, _, links in sm.MENU for _, _, path, _ in links]
    assert len(paths) == len(set(paths))
    for path in paths:
        target = DOCS / path
        assert (target / "index.html" if path.endswith("/") else target).exists(), path


def test_the_keys_are_the_pages_that_exist_and_each_page_marks_itself_once():
    keys = [key for _, _, links in sm.MENU for _, _, _, key in links]
    assert sorted(keys) == sorted(PAGES.values())
    for page, key in PAGES.items():
        menu = _menu((DOCS / page).read_text(encoding="utf-8"))
        assert menu.count('aria-current="page"') == 1, page
        marked = re.search(r'<a href="([^"]+)" aria-current="page">', menu).group(1)
        assert marked.rstrip("/").split("/")[-1].removesuffix(".html") in (
            {"start": "index", "method": "method-test", "format": "format"}.get(key, ""),
            {"vocab": "vocab", "triceratops": "triceratops", "ontology": "ontology", "freksa": "freksa"}.get(key, ""),
        ), page


def test_the_header_bar_no_longer_holds_the_pages():
    for page in PAGES:
        html = (DOCS / page).read_text(encoding="utf-8")
        header = html[html.index("<header"):html.index("</header>")]
        # the brand and the Alpaka FAIR Framework; a generated page adds the link to its other language
        assert header.count("<a ") == (2 if page in ("index.html", "method-test.html", "format.html") else 3), page
        assert "theme-toggle" in header


def test_the_generated_pages_are_english_only_and_the_viewer_pages_have_both_languages():
    assert 'data-l="de"' not in _menu((DOCS / "vocab/index.html").read_text(encoding="utf-8"))
    for page in ("index.html", "method-test.html", "format.html"):
        menu = _menu((DOCS / page).read_text(encoding="utf-8"))
        assert 'data-l="de">Methodentest' in menu and 'data-l="de">Hintergrund' in menu


def test_the_hand_written_pages_keep_everything_but_the_menu():
    markers = (sm.START, sm.END)
    for page in ("index.html", "method-test.html", "format.html"):
        html = (DOCS / page).read_text(encoding="utf-8")
        assert all(html.count(m) == 1 for m in markers), page
        assert sm.with_menu(html, current=PAGES[page]) == html, page


def test_with_menu_inserts_after_the_header_the_first_time():
    html = sm.with_menu("<header>x</header><main></main>", current="start")
    assert html.startswith("<header>x</header>\n" + sm.START) and html.count(sm.START) == 1
    assert sm.with_menu(html, current="format").count('aria-current="page"') == 1


@pytest.mark.parametrize("key", ["start", "freksa"])
def test_the_menu_marks_only_the_current_page(key):
    assert sm.menu(depth=0, current=key).count('aria-current="page"') == 1
