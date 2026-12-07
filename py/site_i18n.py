"""
Two languages for the generated pages: English is the default file, German sits next to it.

A page is written once as a function of ``lang``; the text is ``t("English", "Deutsch")`` at the
place where it stands, so that a sentence and its translation are on neighbouring lines and one
cannot be changed without seeing the other. The figures stay English (a rule of the repository:
the same picture in every language, the labels are terms of the vocabularies); their captions
are translated.

The German page of ``docs/<folder>/index.html`` is ``docs/<folder>/index.de.html``.
"""

from __future__ import annotations

LANGS = ("en", "de")
DE_SUFFIX = ".de.html"


def translator(lang: str):
    """``t(en, de)``: the text of the language of the page."""
    if lang not in LANGS:
        raise ValueError(lang)
    return lambda en, de: de if lang == "de" else en


def german_name(path: str) -> str:
    """``vocab/index.html`` -> ``vocab/index.de.html``; a folder path ``vocab/`` -> ``vocab/index.de.html``."""
    if path.endswith("/"):
        path += "index.html"
    if not path.endswith(".html"):
        raise ValueError(path)
    return path[: -len(".html")] + DE_SUFFIX
