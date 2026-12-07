"""German pages next to the English ones: language links, translated chrome, working links, one width."""

from __future__ import annotations

import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "py"))

import site_i18n  # noqa: E402
import site_menu as menu  # noqa: E402

DOCS = ROOT / "docs"
FOLDERS = {"vocab": "vocab", "triceratops": "vocab/triceratops", "ontology": "ontology", "freksa": "freksa"}


def read(key: str, lang: str) -> str:
    name = "index.html" if lang == "en" else "index.de.html"
    return (DOCS / FOLDERS[key] / name).read_text(encoding="utf-8")


def header(html: str) -> str:
    return html[html.index('<header class="site">'): html.index("</header>")]


@pytest.mark.parametrize("key", sorted(FOLDERS))
def test_every_generated_page_has_a_german_file(key):
    assert key in menu.GERMAN
    assert (DOCS / FOLDERS[key] / "index.de.html").is_file()


@pytest.mark.parametrize("key", sorted(FOLDERS))
def test_each_language_links_to_the_other_from_the_header(key):
    assert 'href="index.de.html"' in header(read(key, "en"))
    de = read(key, "de")
    assert 'href="index.html" hreflang="en"' in header(de)
    assert '<html lang="de" data-fixed-lang="de">' in de


def test_the_language_link_is_greyed_out_where_there_is_no_german_page():
    link = menu.language_link(key="nothing-yet", lang="en")
    assert 'aria-disabled="true"' in link and "<a " not in link


@pytest.mark.parametrize("key", sorted(FOLDERS))
def test_german_pages_are_german(key):
    de = read(key, "de")
    body = de[de.index("<main>"):]
    assert "Dunkler Modus" in header(de)
    for english in ("Dark mode", "What Allen offers", "Editions and changelog", "Properties of an event"):
        assert english not in body.replace("<code>", "")
    assert re.search(r"\b(und|die|der|das|ein)\b", body)


@pytest.mark.parametrize("key", sorted(FOLDERS))
def test_the_german_menu_points_to_german_pages_where_there_are_some(key):
    de = read(key, "de")
    nav = de[de.index('<nav class="menu"'): de.index("</nav>")]
    depth = FOLDERS[key].count("/") + 1
    for other in menu.GERMAN:
        assert f'href="{menu.url(other, lang="de", depth=depth)}"' in nav
    assert 'href="' + "../" * depth + 'index.html"' in nav  # the start page has no separate German file


def test_the_menu_names_the_current_edition():
    html = read("freksa", "en")
    assert ">Allosaurus Edition</a>" in html and ">Vocabulary</a>" not in html
    assert '<span class="note">Allosaurus Edition</span>' in read("vocab", "en")


@pytest.mark.parametrize("lang", ["en", "de"])
def test_a_figure_has_an_svg_and_a_png_button_side_by_side(lang):
    html = read("ontology", lang)
    for name in ("run-files", "event-pair", "amt-statement"):
        dl = re.search(r'<span class="dl">(.*?)</span>', html[html.index(f'data-file="{name}"'):], re.S).group(1)
        assert re.search(rf'<a class="btn-s" role="button" href="{name}\.svg" download', dl)
        assert f'<button type="button" class="btn-s" data-png="{name}"' in dl


def test_one_content_width_for_header_menu_content_and_footer():
    site = (DOCS / "assets" / "site.css").read_text(encoding="utf-8")
    app = (DOCS / "assets" / "app.css").read_text(encoding="utf-8")
    assert "--page-width: 76rem" in site
    assert "header.site .in, nav.menu, main, footer.site { max-width: var(--page-width); }" in site
    # the viewer's stylesheet must not give its pages another width
    assert not re.search(r"main[^{]*\{\s*max-width:\s*\d", app)
    assert "var(--page-width" in app and "max-width: 78rem" not in app


@pytest.mark.parametrize("lang", ["en", "de"])
@pytest.mark.parametrize("key", sorted(FOLDERS))
def test_internal_links_and_anchors_resolve(key, lang):
    """Every relative link of a page leads to a file that exists, and every #fragment to an id in it."""
    html = read(key, lang)
    base = (DOCS / FOLDERS[key] / ("index.html" if lang == "en" else "index.de.html")).parent
    for href in re.findall(r'<a [^>]*?href="([^"]+)"', html):
        if re.match(r"^(https?:|mailto:|#$)", href):
            continue
        path, _, fragment = href.partition("#")
        target = (base / path) if path else (base / ("index.html" if lang == "en" else "index.de.html"))
        if target.is_dir():
            target = target / ("index.html" if lang == "en" else "index.de.html")
        assert target.is_file(), f"{key}/{lang}: {href} -> {target}"
        if fragment and target.suffix == ".html":
            assert f'id="{fragment}"' in target.read_text(encoding="utf-8"), f"{key}/{lang}: {href}"


def ids(html: str) -> list[str]:
    return re.findall(r'\bid="([^"]+)"', html)


def test_the_english_and_german_pages_have_the_same_anchors():
    for key in FOLDERS:
        assert ids(read(key, "en")) == ids(read(key, "de")), key


def test_german_name_helper():
    assert site_i18n.german_name("vocab/") == "vocab/index.de.html"
    assert site_i18n.german_name("a/b.html") == "a/b.de.html"
    with pytest.raises(ValueError):
        site_i18n.german_name("a/b.txt")
    with pytest.raises(ValueError):
        site_i18n.translator("fr")


def test_the_logo_in_the_header_has_one_height_on_every_page():
    height = r"header\.site \.brand img \{[^}]*height:\s*(\d+)px"
    site = re.search(height, (DOCS / "assets" / "site.css").read_text(encoding="utf-8"))
    app = re.search(height, (DOCS / "assets" / "app.css").read_text(encoding="utf-8"))
    assert site and app and site.group(1) == app.group(1)


def test_the_start_page_points_to_the_four_generated_pages_in_both_languages():
    html = (DOCS / "index.html").read_text(encoding="utf-8")
    block = html[html.index('id="pages-links"'): html.index('<section id="controls"')]
    for key in ("vocab", "triceratops", "ontology", "freksa"):
        en, de = menu.url(key), menu.url(key, lang="de")
        assert f'href="{en}" data-en="{en}" data-de="{de}"' in block
        assert (DOCS / de).is_file()
