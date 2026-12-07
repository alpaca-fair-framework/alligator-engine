"""
The menu of every page: rows of categories below the header bar, and the language link of the header.

One definition, ``MENU``, for the pages that phase ``site`` writes and for the three hand-written
pages of the viewer (``index.html``, ``method-test.html``, ``format.html``): the generator writes
the menu of those between the markers ``<!-- menu -->`` and ``<!-- /menu -->`` and leaves the rest
of the file alone. A new page is one line here; a new category is one more entry, and the menu grows
by a row.

Languages: the pages of the viewer carry both languages in one file (``data-l``, switched by the
button in the header); the generated pages have a German file next to the English one, and
``GERMAN`` says for which keys it exists. The header of a generated page links to the other
language, or shows "Deutsch" greyed out while there is no German page.
"""

from __future__ import annotations

import re
from html import escape

from site_i18n import german_name

#: (category in English, in German, ((label en, label de, path from docs/, key), ...))
MENU = (
    (
        "Tool", "Werkzeug",
        (
            ("Start page", "Startseite", "index.html", "start"),
            ("Method test", "Methodentest", "method-test.html", "method"),
            ("AGT format", "AGT-Format", "format.html", "format"),
        ),
    ),
    (
        "Vocabulary", "Vokabular",
        (
            ("Allosaurus Edition", "Allosaurus Edition", "vocab/", "vocab"),
            ("Triceratops Edition", "Triceratops Edition", "vocab/triceratops/", "triceratops"),
            ("Data model", "Datenmodell", "ontology/", "ontology"),
        ),
    ),
    (
        "Background", "Hintergrund",
        (("Allen & Freksa", "Allen & Freksa", "freksa/", "freksa"),),
    ),
)

#: Keys of the generated pages that have a German file next to the English one.
GERMAN = frozenset({"vocab", "triceratops", "ontology", "freksa"})
#: Keys of the generated pages (the others are the hand-written, bilingual pages of the viewer).
GENERATED = frozenset({"vocab", "triceratops", "ontology", "freksa"})

START = "<!-- menu -->"
END = "<!-- /menu -->"

PATHS = {key: path for _, _, links in MENU for _, _, path, key in links}


def url(key: str, *, lang: str = "en", depth: int = 0) -> str:
    """Path of a page from a page ``depth`` folders below docs/, in the given language where there is one."""
    path = PATHS[key]
    if lang == "de" and key in GERMAN:
        path = german_name(path)
    return "../" * depth + path


def _text(en: str, de: str, bilingual: bool, lang: str) -> str:
    if bilingual:
        return f'<span data-l="en">{escape(en)}</span><span data-l="de">{escape(de)}</span>'
    return escape(de if lang == "de" else en)


def menu(*, depth: int, current: str, bilingual: bool = False, lang: str = "en") -> str:
    """The menu for a page ``depth`` folders below docs/; ``current`` is the key of the page."""
    rows = []
    for index, (en, de, links) in enumerate(MENU, start=1):
        items = []
        for label, label_de, _path, key in links:
            mark = ' aria-current="page"' if key == current else ""
            href = url(key, lang=lang, depth=depth)
            # a bilingual page keeps both addresses; site.js picks the one of the language in use
            both = f' data-en="{escape(url(key, depth=depth))}" data-de="{escape(url(key, lang="de", depth=depth))}"' if bilingual and key in GERMAN else ""
            items.append(f'<a href="{href}"{mark}{both}>{_text(label, label_de, bilingual, lang)}</a>')
        rows.append(f'<div class="row r{index}"><span class="cat">{_text(en, de, bilingual, lang)}</span>{"".join(items)}</div>')
    label = "Seiten" if lang == "de" else "Pages"
    return f'<nav class="menu" aria-label="{label}"><div class="box">' + "".join(rows) + "</div></nav>"


def language_link(*, key: str, lang: str) -> str:
    """The link of the header to the other language of a generated page, greyed out if there is none."""
    if lang == "de":
        return '<a class="theme lang" href="index.html" hreflang="en" lang="en" title="This page in English">English</a>'
    if key in GERMAN:
        return '<a class="theme lang" href="index.de.html" hreflang="de" lang="de" title="Diese Seite auf Deutsch">Deutsch</a>'
    return '<span class="theme lang" aria-disabled="true" lang="de" title="Not translated yet / noch nicht übersetzt">Deutsch</span>'


def with_menu(html: str, *, current: str) -> str:
    """A hand-written page of docs/ with its menu between the markers (inserted after the header on first use)."""
    block = f"{START}\n{menu(depth=0, current=current, bilingual=True)}\n{END}"
    if START in html:
        return re.sub(re.escape(START) + r".*?" + re.escape(END), lambda _: block, html, flags=re.S)
    return html.replace("</header>", "</header>\n" + block, 1)
