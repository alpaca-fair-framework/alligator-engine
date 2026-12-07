"""
The menu of every page: rows of categories below the header bar.

One definition, ``MENU``, for the pages that phase ``site`` writes and for the three
hand-written pages of the viewer (``index.html``, ``method-test.html``,
``format.html``): the generator writes the menu of those between the markers
``<!-- menu -->`` and ``<!-- /menu -->`` and leaves the rest of the file alone. A new
page is one line here; a new category is one more entry, and the menu grows by a row.

The pages of the viewer have a language toggle, so their menu carries both languages
(``data-l``); the generated pages are English only and so is their menu.
"""

from __future__ import annotations

import re
from html import escape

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
            ("Vocabulary", "Vokabular", "vocab/", "vocab"),
            ("Triceratops Edition", "Triceratops Edition", "vocab/triceratops/", "triceratops"),
            ("Data model", "Datenmodell", "ontology/", "ontology"),
        ),
    ),
    (
        "Background", "Hintergrund",
        (("Allen & Freksa", "Allen & Freksa", "freksa/", "freksa"),),
    ),
)

START = "<!-- menu -->"
END = "<!-- /menu -->"


def _text(en: str, de: str, bilingual: bool) -> str:
    if not bilingual:
        return escape(en)
    return f'<span data-l="en">{escape(en)}</span><span data-l="de">{escape(de)}</span>'


def menu(*, depth: int, current: str, bilingual: bool = False) -> str:
    """The menu for a page ``depth`` folders below docs/; ``current`` is the key of the page."""
    up = "../" * depth
    rows = []
    for index, (en, de, links) in enumerate(MENU, start=1):
        current_mark = ' aria-current="page"'
        items = "".join(
            f'<a href="{up}{path}"{current_mark if key == current else ""}>{_text(label, label_de, bilingual)}</a>'
            for label, label_de, path, key in links
        )
        rows.append(f'<div class="row r{index}"><span class="cat">{_text(en, de, bilingual)}</span>{items}</div>')
    return '<nav class="menu" aria-label="Pages"><div class="box">' + "".join(rows) + "</div></nav>"


def with_menu(html: str, *, current: str) -> str:
    """A hand-written page of docs/ with its menu between the markers (inserted after the header on first use)."""
    block = f"{START}\n{menu(depth=0, current=current, bilingual=True)}\n{END}"
    if START in html:
        return re.sub(re.escape(START) + r".*?" + re.escape(END), lambda _: block, html, flags=re.S)
    return html.replace("</header>", "</header>\n" + block, 1)
