"""
The vocabulary page, the data-model page and the overview figure.

``vocab_page`` is generated from the vocabulary files in ``py/alligator/vocab/``
(``alligator.ttl`` and the two fragments ``semi_intervals.ttl`` and
``ca_provenance.ttl``, merged into one graph) and from the Allen block of the AMT
Turtle (``amt_allen_axioms.ttl`` and ``freksa_axioms.ttl``, the roles in the
namespace ``allen:``). Every term appears once, with its label, comment, domain
and range; nothing about a term is written twice. The text around the terms is
prose in this file.

``ontology_page`` explains the data model: how the two Turtle files of a run
are put together. Its examples live in ``SNIPPETS`` so that a test can parse
every one of them and check each term against the vocabulary.

Modelled on the pages of amt-engine (``py/site_pages.py`` there). All text is
British English. No page contains a date of generation.
"""

from __future__ import annotations

from html import escape
from pathlib import Path

from rdflib import RDF, RDFS, Graph, Literal, URIRef
from rdflib.namespace import OWL

import site_figures as figures
import site_menu as menu
from site_i18n import translator

ROOT = Path(__file__).resolve().parent.parent
VOCAB_DIR = ROOT / "py" / "alligator" / "vocab"

#: The shared term namespace (LADO, PRIMER A9) and the namespace of the Allen
#: roles of the AMT file (D-28; before that `rgzm:` = http://rgzm.de/datingmechanism#).
NS = "http://archaeology.link/ontology#"
ALLEN = "http://archaeology.link/ontology/allen#"
TIME = "http://www.w3.org/2006/time#"
ONTOLOGY_IRI = URIRef(NS)

#: The editions of the vocabulary, each named after a dinosaur (the TiGeR vocabulary is the
#: Stegosaurus Edition). The Triceratops Edition is the file of leiza-rse/alligator, kept as it
#: was published; the Allosaurus Edition is what alligator-engine publishes.
EDITION = "Allosaurus Edition"
PRIOR = "Triceratops Edition"
PAGES = "https://alpaca-fair-framework.github.io/alligator-engine/"
#: Day the Allosaurus Edition was first published (a constant, so that no page depends on a clock).
PUBLISHED = "2026-12-07"
DC = "http://purl.org/dc/elements/1.1/"

#: Where each part of the merged vocabulary comes from.
CORE = "alligator.ttl"
SEMI = "semi_intervals.ttl"
CA = "ca_provenance.ttl"

#: The prefix block of the published Turtle file.
PUBLISHED_PREFIXES = {
    "": NS,
    "alligator": NS,
    "time": TIME,
    "dc": "http://purl.org/dc/elements/1.1/",
    "vs": "http://www.w3.org/2003/06/sw-vocab-status/ns#",
    "owl": "http://www.w3.org/2002/07/owl#",
    "rdf": "http://www.w3.org/1999/02/22-rdf-syntax-ns#",
    "rdfs": "http://www.w3.org/2000/01/rdf-schema#",
    "xsd": "http://www.w3.org/2001/XMLSchema#",
}

_CURIES = {
    TIME: "time:",
    "http://www.w3.org/2000/01/rdf-schema#": "rdfs:",
    "http://www.w3.org/1999/02/22-rdf-syntax-ns#": "rdf:",
    "http://www.w3.org/2001/XMLSchema#": "xsd:",
    "http://www.w3.org/2002/07/owl#": "owl:",
    "http://www.w3.org/ns/prov#": "prov:",
}


# --------------------------------------------------------------------------- #
# the graphs
# --------------------------------------------------------------------------- #
def _parse(name: str) -> Graph:
    graph = Graph()
    graph.parse(VOCAB_DIR / name, format="turtle")
    return graph


def vocabulary() -> Graph:
    """Core vocabulary and both fragments in one graph, bound to the usual prefixes."""
    merged = Graph()
    for name in (CORE, SEMI, CA):
        merged += _parse(name)
    for predicate in (OWL.versionInfo, RDFS.isDefinedBy, URIRef(DC + "created")):
        merged.remove((ONTOLOGY_IRI, predicate, None))
    merged.add((ONTOLOGY_IRI, OWL.versionInfo, Literal(EDITION, lang="en")))
    merged.add((ONTOLOGY_IRI, URIRef(DC + "created"), Literal(PUBLISHED)))
    merged.add((ONTOLOGY_IRI, OWL.priorVersion, URIRef(PAGES + "vocab/triceratops/alligator.ttl")))
    merged.add((ONTOLOGY_IRI, RDFS.isDefinedBy, Literal(PAGES + "vocab/")))
    merged.add((
        ONTOLOGY_IRI,
        RDFS.comment,
        Literal(
            f"The {EDITION} extends the {PRIOR} of 2024 (leiza-rse/alligator) with Freksa's semi-interval "
            "neighbourhoods and the record of a correspondence analysis. Every term of the earlier edition keeps "
            "its IRI and its meaning.",
            lang="en",
        ),
    ))
    for prefix, iri in PUBLISHED_PREFIXES.items():
        merged.bind(prefix, iri, override=True, replace=True)
    return merged


def triceratops() -> Graph:
    """The Triceratops Edition exactly as the Java repository published it."""
    graph = _parse(CORE)
    for prefix, iri in PUBLISHED_PREFIXES.items():
        graph.bind(prefix, iri, override=True, replace=True)
    return graph


def triceratops_text() -> str:
    """The Turtle file of the Triceratops Edition, as published (line ends aside)."""
    return (VOCAB_DIR / CORE).read_text(encoding="utf-8")


def origin() -> dict[str, str]:
    """Local name of every term in the namespace -> the file it is defined in."""
    found: dict[str, str] = {}
    for name in (CORE, SEMI, CA):
        for subject in set(_parse(name).subjects()):
            if isinstance(subject, URIRef) and str(subject).startswith(NS) and len(subject) > len(NS):
                found.setdefault(str(subject)[len(NS):], name)
    return found


def allen_roles() -> Graph:
    """Roles and axioms of the Allen block and of Freksa's layer, namespace `allen:`."""
    graph = _parse("amt_allen_axioms.ttl")
    graph += _parse("freksa_axioms.ttl")
    return graph


# --------------------------------------------------------------------------- #
# helpers
# --------------------------------------------------------------------------- #
def _lit(graph: Graph, subject, predicate) -> str:
    """The English value of a literal property, else any value, else ''."""
    values = [o for o in graph.objects(subject, predicate) if isinstance(o, Literal)]
    for value in values:
        if value.language == "en":
            return str(value)
    return str(sorted(values, key=str)[0]) if values else ""


def _local(iri: str) -> str:
    return iri[len(NS):] if iri.startswith(NS) else iri


def _curie(iri: str) -> str:
    if iri.startswith(NS):
        return ":" + iri[len(NS):]
    if iri.startswith(ALLEN):
        return "allen:" + iri[len(ALLEN):]
    for namespace, prefix in _CURIES.items():
        if iri.startswith(namespace):
            return prefix + iri[len(namespace):]
    return iri


def _ref(iri: str) -> str:
    """A link to the card of the term when it is ours, plain code otherwise."""
    if iri.startswith(NS):
        return f'<a href="#{escape(_local(iri))}"><code>{escape(_curie(iri))}</code></a>'
    return f"<code>{escape(_curie(iri))}</code>"


def _href(key: str, lang: str, depth: int, frag: str = "") -> str:
    """Address of another generated page from a page ``depth`` folders below docs/, in the language of the page."""
    return menu.url(key, lang=lang, depth=depth) + frag


def _badge(local: str, where: dict[str, str], lang: str = "en") -> str:
    if where.get(local) == CORE:
        return ""
    de = lang == "de"
    return (
        f'<span class="badge" title="{"Nicht Teil der Triceratops Edition von 2024" if de else "Not part of the Triceratops Edition of 2024"}">'
        f'{"neu in alligator-engine" if de else "added in alligator-engine"}</span>'
    )


def _term_card(graph: Graph, iri: str, where: dict[str, str], extra=(), lang: str = "en") -> str:
    t = translator(lang)
    subject = URIRef(iri)
    local = _local(iri)
    label = _lit(graph, subject, RDFS.label) or local
    comment = _lit(graph, subject, RDFS.comment)
    rows = list(extra)
    for predicate, name in (
        (RDFS.subPropertyOf, t("Sub-property of", "Unterproperty von")),
        (RDFS.subClassOf, t("Subclass of", "Unterklasse von")),
        (OWL.inverseOf, t("Inverse of", "Inverse von")),
        (RDFS.domain, t("Domain", "Definitionsbereich")),
        (RDFS.range, t("Range", "Wertebereich")),
    ):
        values = sorted(str(o) for o in graph.objects(subject, predicate))
        if values:
            rows.append((name, ", ".join(_ref(v) for v in values)))
    if (subject, RDF.type, OWL.SymmetricProperty) in graph:
        rows.append((t("Characteristic", "Eigenschaft"), t("symmetric", "symmetrisch")))
    status = _lit(graph, subject, URIRef("http://www.w3.org/2003/06/sw-vocab-status/ns#term_status"))
    if status:
        rows.append(("Status", escape(status)))
    dl = "".join(f"<dt>{escape(k)}</dt><dd>{v}</dd>" for k, v in rows)
    return (
        f'<div class="term" id="{escape(local)}"><h3>{escape(label)}{_badge(local, where, lang)}</h3>'
        f'<div class="uri"><code>:{escape(local)}</code> &middot; {escape(iri)}</div>'
        + (f"<p>{escape(comment)}</p>" if comment else "")
        + (f"<dl>{dl}</dl>" if dl else "")
        + "</div>"
    )


def _terms(graph: Graph, where: dict[str, str], source: str, kinds) -> list[str]:
    """IRIs of the terms of one file and of the given types, by name."""
    return sorted(
        {
            str(s)
            for kind in kinds
            for s in graph.subjects(RDF.type, kind)
            if isinstance(s, URIRef) and where.get(_local(str(s))) == source and str(s).startswith(NS)
        }
    )


# --------------------------------------------------------------------------- #
# the figures
# --------------------------------------------------------------------------- #
def overview_svg() -> str:
    """Classes of the vocabulary and the properties that join them; deterministic text."""
    return figures.overview(vocabulary(), origin(), SEMI, CA).svg()


def model_svg(name: str) -> str:
    return figures.MODEL_FIGURES[name]().svg()


def figure_html(name: str, svg: str, caption: str, lang: str = "en") -> str:
    """A figure with its downloads: two buttons, SVG (the file next to the page) and PNG (drawn in the browser)."""
    t = translator(lang)
    inline = svg.replace('<?xml version="1.0" encoding="UTF-8"?>\n', "").rstrip()
    return (
        f'<figure class="fig" data-file="{escape(name)}">{inline}'
        f'<figcaption>{caption} <span class="dl">'
        f'<a class="btn-s" role="button" href="{escape(name)}.svg" download title="{t("Download the figure as SVG", "Abbildung als SVG herunterladen")}">SVG</a>'
        f'<button type="button" class="btn-s" data-png="{escape(name)}" title="{t("Draw the figure at print resolution", "Abbildung in Druckauflösung zeichnen")}">PNG</button></span>'
        "</figcaption></figure>"
    )


# --------------------------------------------------------------------------- #
# the vocabulary page
# --------------------------------------------------------------------------- #
def _allen_table(graph: Graph, lang: str = "en") -> str:
    """The 13 OWL-Time properties the core file declares, with their code and a link to the W3C definition."""
    t = translator(lang)
    rows = []
    for subject in sorted(
        (s for s in graph.subjects(RDF.type, OWL.ObjectProperty) if str(s).startswith(TIME)),
        key=lambda s: (_lit(graph, s, RDFS.label), str(s)),
    ):
        curie = _curie(str(subject))
        rows.append(
            f'<tr><td><code>{escape(_lit(graph, subject, RDFS.label))}</code></td>'
            f'<td><a href="https://www.w3.org/TR/owl-time/#{escape(curie)}"><code>{escape(curie)}</code></a></td>'
            f"<td>{escape(_lit(graph, subject, RDFS.comment))}</td></tr>"
        )
    head = f'<tr><th>{t("Code", "Kürzel")}</th><th>{t("Property", "Property")}</th><th>{t("Meaning", "Bedeutung")}</th></tr>'
    return f"<table><thead>{head}</thead><tbody>" + "".join(rows) + "</tbody></table>"


def _role_table(roles: Graph, lang: str = "en") -> str:
    """The 31 roles of the namespace `allen:` with label, inverse and the Allen relations they cover."""
    t = translator(lang)
    amt = "http://academic-meta-tool.xyz/vocab#"
    inverse: dict[str, str] = {}
    for axiom in roles.subjects(RDF.type, URIRef(amt + "InverseAxiom")):
        one = roles.value(axiom, URIRef(amt + "antecedent"))
        other = roles.value(axiom, URIRef(amt + "inverse"))
        if one is not None and other is not None:
            inverse[str(one)] = str(other)
    rows = []
    for role in sorted(
        (str(s) for s in roles.subjects(RDF.type, URIRef(amt + "Role"))), key=lambda s: s[len(ALLEN):]
    ):
        subject = URIRef(role)
        code = role[len(ALLEN):]
        covers = _lit(roles, subject, RDFS.comment).replace("Allen relations ", "")
        back = inverse.get(role, "")[len(ALLEN):] if role in inverse else ""
        inv_cell = f'<a href="#allen-{escape(back)}"><code>allen:{escape(back)}</code></a>' if back else ""
        same = t("the Allen relation of the same name", "die Allen-Relation gleichen Namens")
        rows.append(
            f'<tr id="allen-{escape(code)}"><td><code>allen:{escape(code)}</code></td>'
            f"<td>{escape(_lit(roles, subject, RDFS.label))}</td>"
            f"<td>{inv_cell}</td>"
            f"<td>{escape(covers) if covers else same}</td></tr>"
        )
    head = (
        f'<tr><th>{t("Role", "Rolle")}</th><th>{t("Label", "Bezeichnung")}</th>'
        f'<th>{t("Inverse", "Inverse")}</th><th>{t("Covers", "Deckt ab")}</th></tr>'
    )
    return f"<table><thead>{head}</thead><tbody>" + "".join(rows) + "</tbody></table>"


def _links(names: list[str]) -> str:
    return ", ".join(f'<a href="#{escape(n)}"><code>:{escape(n)}</code></a>' for n in names)


def _changelog(graph: Graph, where: dict[str, str], version: str, lang: str = "en") -> str:
    """The editions and what the current one changes; the numbers and lists are counted from the files."""
    t = translator(lang)

    def of(source: str, kinds) -> list[str]:
        return sorted(_local(s) for s in _terms(graph, where, source, kinds))

    core_terms = sorted(n for n, f in where.items() if f == CORE)
    old_classes = of(CORE, [OWL.Class])
    new_classes = of(CA, [OWL.Class])
    semi = of(SEMI, [OWL.ObjectProperty, OWL.SymmetricProperty])
    ca_props = of(CA, [OWL.ObjectProperty, OWL.DatatypeProperty])
    ca_other = sorted(n for n, f in where.items() if f == CA and n not in new_classes and n not in ca_props)
    old_page = "triceratops/" if lang == "en" else "triceratops/index.de.html"
    files = '<a href="{p}alligator.ttl">Turtle</a>, <a href="{p}alligator.rdf">RDF/XML</a>, <a href="{p}alligator.jsonld">JSON-LD</a>'
    return (
        f'<h2 id="changelog">{t("Editions and changelog", "Editionen und Changelog")}</h2>'
        + t(
            "<p>Each edition of the vocabulary is named after a dinosaur: the Alligator vocabulary of 2024 is the "
            f"{PRIOR}, the vocabulary of TiGeR is the Stegosaurus Edition. Both share the namespace "
            "<code>http://archaeology.link/ontology#</code>, which is why a term is only added here when TiGeR does not "
            "already use its name (PRIMER A9).</p>",
            "<p>Jede Edition des Vokabulars ist nach einem Dinosaurier benannt: das Alligator-Vokabular von 2024 ist die "
            f"{PRIOR}, das Vokabular von TiGeR die Stegosaurus Edition. Beide teilen den Namensraum "
            "<code>http://archaeology.link/ontology#</code>; deshalb kommt hier nur dann ein Term hinzu, wenn TiGeR "
            "seinen Namen noch nicht verwendet (PRIMER A9).</p>",
        )
        + "<table><thead><tr>"
        + f'<th>{t("Edition", "Edition")}</th><th>{t("Published", "Veröffentlicht")}</th>'
        + f'<th>{t("Terms", "Terme")}</th><th>{t("Files", "Dateien")}</th></tr></thead><tbody>'
        f'<tr><td><a href="{old_page}">{PRIOR}</a></td>'
        f'<td>2024-03-26, <a href="https://github.com/leiza-rse/alligator">leiza-rse/alligator</a></td>'
        f"<td>{len(core_terms)}: "
        + t("the class of an event, its data properties, the two neighbour links",
            "die Klasse eines Ereignisses, seine Datenproperties, die beiden Nachbarverweise")
        + f"</td><td>{files.format(p='triceratops/')}</td></tr>"
        f"<tr><td><strong>{escape(version)}</strong></td><td>alligator-engine</td>"
        f"<td>{len(where)}: "
        + t(f"the earlier {len(core_terms)} and {len(where) - len(core_terms)} added",
            f"die früheren {len(core_terms)} und {len(where) - len(core_terms)} neue")
        + f"</td><td>{files.format(p='')}</td></tr></tbody></table>"
        + f'<h3>{t("Added in the", "Neu in der")} {escape(version)}</h3><ul>'
        + t(
            f"<li><strong>{len(semi)} semi-interval neighbourhoods</strong> of Freksa (1992), as properties between two "
            f'events, with their inverses and sub-property links: see <a href="#semi">above</a>, and for the theory '
            f'the page <a href="{_href("freksa", lang, 1)}">Allen &amp; Freksa</a>.</li>',
            f"<li><strong>{len(semi)} Semi-Intervall-Nachbarschaften</strong> nach Freksa (1992), als Properties zwischen "
            f'zwei Ereignissen, mit Inversen und Unterproperty-Verknüpfungen: siehe <a href="#semi">oben</a>, zur Theorie '
            f'die Seite <a href="{_href("freksa", lang, 1)}">Allen &amp; Freksa</a>.</li>',
        )
        + t(
            f"<li><strong>{len(new_classes)} classes and {len(ca_props)} properties for the provenance of a "
            f"correspondence analysis</strong>: {_links(new_classes)}; the properties are on the cards "
            f'<a href="#ca">above</a>.</li>',
            f"<li><strong>{len(new_classes)} Klassen und {len(ca_props)} Properties für die Provenienz einer "
            f"Korrespondenzanalyse</strong>: {_links(new_classes)}; die Properties stehen auf den Karten "
            f'<a href="#ca">oben</a>.</li>',
        )
        + t(
            f"<li><strong>{len(ca_other)} terms for the method of a statement</strong> (<code>fw:hasMethod</code> of the "
            f"AMT file): {_links(ca_other)}.</li></ul>",
            f"<li><strong>{len(ca_other)} Terme für die Methode einer Aussage</strong> (<code>fw:hasMethod</code> der "
            f"AMT-Datei): {_links(ca_other)}.</li></ul>",
        )
        + f'<h3>{t("Changed", "Geändert")}</h3>'
        + t(
            "<ul><li><strong>The ontology header.</strong> <code>owl:versionInfo</code> now names this edition, "
            "<code>owl:priorVersion</code> points to the Turtle file of the earlier one, and <code>rdfs:isDefinedBy</code> "
            "points to this page.</li>"
            "<li><strong>Namespace of the roles.</strong> The roles and axioms of the AMT file were published under "
            "<code>rgzm:</code> (<code>http://rgzm.de/datingmechanism#</code>), the namespace of the Java tool. They now "
            f"live in <code>{escape(ALLEN)}</code>. The old namespace is not kept as an alias; files written by the Java "
            "tool still carry it and are read by AMT.engine as they are, but they do not meet the axioms of this "
            "repository (PRIMER D-28).</li>"
            "<li>The two other IRIs of the Java tool (<code>rgzm.github.io/alligator/ontology#</code> and "
            "<code>rgzm.github.io/alligator/vocab#</code>) are given up (PRIMER A6).</li></ul>",
            "<ul><li><strong>Der Ontologie-Kopf.</strong> <code>owl:versionInfo</code> nennt jetzt diese Edition, "
            "<code>owl:priorVersion</code> verweist auf die Turtle-Datei der früheren, und <code>rdfs:isDefinedBy</code> "
            "verweist auf diese Seite.</li>"
            "<li><strong>Namensraum der Rollen.</strong> Die Rollen und Axiome der AMT-Datei waren unter "
            "<code>rgzm:</code> (<code>http://rgzm.de/datingmechanism#</code>) veröffentlicht, dem Namensraum des "
            f"Java-Werkzeugs. Sie liegen jetzt in <code>{escape(ALLEN)}</code>. Der alte Namensraum bleibt nicht als Alias "
            "erhalten; vom Java-Werkzeug geschriebene Dateien tragen ihn weiter und werden von AMT.engine unverändert "
            "gelesen, erfüllen aber die Axiome dieses Repositorys nicht (PRIMER D-28).</li>"
            "<li>Die zwei anderen IRIs des Java-Werkzeugs (<code>rgzm.github.io/alligator/ontology#</code> und "
            "<code>rgzm.github.io/alligator/vocab#</code>) werden aufgegeben (PRIMER A6).</li></ul>",
        )
        + f'<h3>{t("Not changed", "Unverändert")}</h3>'
        + t(
            f"<ul><li>Every term of the {PRIOR} keeps its IRI, its label, its comment, its domain and its range. "
            f"The {len(old_classes)} class and {len(core_terms) - len(old_classes)} properties of that edition "
            "carry no mark on their cards; the terms of this edition are marked <em>added in alligator-engine</em>.</li></ul>",
            f"<ul><li>Jeder Term der {PRIOR} behält seine IRI, seine Bezeichnung, seinen Kommentar, seinen Definitions- "
            f"und seinen Wertebereich. Die {len(old_classes)} Klasse und {len(core_terms) - len(old_classes)} Properties "
            "dieser Edition tragen keine Markierung; die Terme dieser Edition sind mit <em>neu in alligator-engine</em> "
            "gekennzeichnet.</li></ul>",
        )
    )


def vocab_page(graph: Graph, roles: Graph, where: dict[str, str], shell, lang: str = "en") -> str:
    t = translator(lang)
    title = _lit(graph, ONTOLOGY_IRI, URIRef("http://purl.org/dc/elements/1.1/title")) or "The Alligator Vocabulary"
    version = _lit(graph, ONTOLOGY_IRI, OWL.versionInfo)
    created = _lit(graph, ONTOLOGY_IRI, URIRef("http://purl.org/dc/elements/1.1/created"))
    creator = _lit(graph, ONTOLOGY_IRI, URIRef("http://purl.org/dc/elements/1.1/creator"))
    licence = _lit(graph, ONTOLOGY_IRI, URIRef("http://purl.org/dc/elements/1.1/licence"))

    core = _parse(CORE)
    classes = _terms(graph, where, CORE, [OWL.Class]) + _terms(graph, where, CA, [OWL.Class])
    data_event = [
        iri for iri in _terms(core, where, CORE, [OWL.DatatypeProperty])
    ]
    neighbours = [iri for iri in _terms(core, where, CORE, [OWL.ObjectProperty])]
    semi = _terms(graph, where, SEMI, [OWL.ObjectProperty, OWL.SymmetricProperty])
    ca_props = _terms(graph, where, CA, [OWL.ObjectProperty, OWL.DatatypeProperty])
    ca_individuals = sorted(
        str(s) for s in graph.subjects(RDF.type, None)
        if isinstance(s, URIRef) and where.get(_local(str(s))) == CA
        and str(s).startswith(NS)
        and not any(k in (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty) for k in graph.objects(s, RDF.type))
    )
    old = "triceratops/" if lang == "en" else "triceratops/index.de.html"
    freksa_page = _href("freksa", lang, 1)
    model_page = _href("ontology", lang, 1)

    meta = [
        (t("Namespace", "Namensraum"),
         f"<code>{escape(NS)}</code> " + t("(LADO, the shared term namespace)", "(LADO, der gemeinsame Namensraum der Terme)")),
        ("Edition",
         escape(version) + t(f" &mdash; extends the {PRIOR} of 2024, see the <a href=\"#changelog\">changelog</a>",
                             f" &mdash; erweitert die {PRIOR} von 2024, siehe <a href=\"#changelog\">Changelog</a>")),
        (t("Earlier edition", "Frühere Edition"),
         f'<a href="{old}">{PRIOR}</a> (2024), ' + t("as published", "wie veröffentlicht")
         + ' &middot; <a href="triceratops/alligator.ttl">Turtle</a> &middot; <a href="triceratops/alligator.rdf">RDF/XML</a> '
           '&middot; <a href="triceratops/alligator.jsonld">JSON-LD</a>'),
        (t("First published", "Erstmals veröffentlicht"), escape(created) + t(f" (the {PRIOR}: 2024-03-26)", f" (die {PRIOR}: 2024-03-26)")),
        (t("Author", "Autor"), escape(creator)),
        (t("Licence", "Lizenz"), f'<a href="{escape(licence)}">CC BY 4.0</a>' if licence else ""),
        (t("Allen roles", "Allen-Rollen"), f"<code>{escape(ALLEN)}</code>, " + t("prefix", "Präfix") + " <code>allen:</code>"),
        (t("Background", "Hintergrund"),
         f'<a href="{freksa_page}">Allen &amp; Freksa</a> &middot; <a href="{model_page}">' + t("Data model", "Datenmodell") + "</a>"
         ' &middot; <a href="https://www.w3.org/TR/owl-time/">OWL-Time</a>'),
        ("Download",
         '<a href="alligator.ttl">Turtle</a> &middot; <a href="alligator.rdf">RDF/XML</a> '
         '&middot; <a href="alligator.jsonld">JSON-LD</a> &middot; <a href="alligator-overview.svg">'
         + t("overview (SVG)", "Übersicht (SVG)") + "</a>"),
    ]
    meta_html = "".join(f"<dt>{k}</dt><dd>{v}</dd>" for k, v in meta if v)
    toc = (
        f'<ul class="toc"><li><a href="#classes">{t("Classes", "Klassen")}</a></li>'
        f'<li><a href="#event">{t("Properties of an event", "Properties eines Ereignisses")}</a></li>'
        f'<li><a href="#allen">{t("Allen relations (OWL-Time)", "Allen-Relationen (OWL-Time)")}</a></li>'
        f'<li><a href="#semi">{t("Semi-interval neighbourhoods", "Semi-Intervall-Nachbarschaften")}</a></li>'
        f'<li><a href="#ca">{t("Provenance of the correspondence analysis", "Provenienz der Korrespondenzanalyse")}</a></li>'
        f'<li><a href="#allen-roles">{t("Allen roles for AMT", "Allen-Rollen für AMT")}</a></li>'
        f'<li><a href="#changelog">{t("Editions and changelog", "Editionen und Changelog")}</a></li></ul>'
    )
    parts = [
        f'<h1>{escape(title)} <span class="note">{escape(EDITION)}</span></h1>',
        t(
            '<p class="lead">The terms that the Alligator writes: the class of an event, the dates and coordinates it '
            "carries, the thirteen Allen relations between two events, Freksa's fifteen neighbourhoods of semi-intervals, "
            "and the record of the correspondence analysis that placed the events. The roles of the AMT file, in their own "
            "namespace, are listed at the end.</p>",
            '<p class="lead">Die Terme, die der Alligator schreibt: die Klasse eines Ereignisses, seine Daten und '
            "Koordinaten, die dreizehn Allen-Relationen zwischen zwei Ereignissen, Freksas fünfzehn Nachbarschaften von "
            "Semi-Intervallen und der Nachweis der Korrespondenzanalyse, die die Ereignisse platziert hat. Die Rollen der "
            "AMT-Datei, in einem eigenen Namensraum, stehen am Ende.</p>",
        ),
        f'<dl class="meta">{meta_html}</dl>',
        toc,
        f'<h2 id="overview">{t("Overview", "Übersicht")}</h2>',
        figure_html(
            "alligator-overview", overview_svg(),
            t("Classes of the vocabulary, the data properties of an event and the properties between classes, "
              "drawn from the vocabulary files.",
              "Klassen des Vokabulars, die Datenproperties eines Ereignisses und die Properties zwischen Klassen, "
              "gezeichnet aus den Vokabular-Dateien (Beschriftungen bleiben englisch)."),
            lang,
        ),
        t(
            f'<p>How the terms fit together in the two Turtle files of a run is explained on the '
            f'<a href="{model_page}">data model page</a>; why there are neighbourhoods at all, on '
            f'<a href="{freksa_page}">Allen &amp; Freksa</a>.</p>',
            f'<p>Wie die Terme in den beiden Turtle-Dateien eines Laufs zusammenspielen, steht auf der Seite '
            f'<a href="{model_page}">Datenmodell</a>; warum es überhaupt Nachbarschaften gibt, auf '
            f'<a href="{freksa_page}">Allen &amp; Freksa</a>.</p>',
        ),
        t(
            '<p class="note">The labels and comments of the terms are part of the vocabulary and stay in English.</p>',
            '<p class="note">Die Bezeichnungen und Kommentare der Terme gehören zum Vokabular und bleiben englisch.</p>',
        ),
        f'<h2 id="classes">{t("Classes", "Klassen")}</h2>',
    ]
    parts += [_term_card(graph, c, where, lang=lang) for c in classes]
    parts.append(f'<h2 id="event">{t("Properties of an event", "Properties eines Ereignisses")}</h2>')
    parts += [_term_card(graph, p, where, lang=lang) for p in data_event + neighbours]
    parts.append(
        f'<h2 id="allen">{t("Allen relations (OWL-Time)", "Allen-Relationen (OWL-Time)")}</h2>'
        + t(
            "<p>The relation between two events is one of the thirteen of Allen's interval algebra. The vocabulary does "
            'not coin its own terms for them but declares the properties of <a href="https://www.w3.org/TR/owl-time/">'
            "OWL-Time</a> with the class of an event as domain and range; the label of each is the code used in the "
            "matrices, the graph and the Cypher file.</p>",
            "<p>Die Relation zwischen zwei Ereignissen ist eine der dreizehn der Intervallalgebra von Allen. Das Vokabular "
            'prägt dafür keine eigenen Terme, sondern deklariert die Properties von <a href="https://www.w3.org/TR/owl-time/">'
            "OWL-Time</a> mit der Klasse eines Ereignisses als Definitions- und Wertebereich; die Bezeichnung jeder "
            "Property ist das Kürzel aus den Matrizen, dem Graphen und der Cypher-Datei.</p>",
        )
        + _allen_table(graph, lang)
    )
    parts.append(
        f'<h2 id="semi">{t("Semi-interval neighbourhoods", "Semi-Intervall-Nachbarschaften")}</h2>'
        + t(
            "<p>Freksa (1992) relates intervals by their ends and so needs relations that Allen's algebra does not have. "
            "Each neighbourhood below says in its comment which Allen relations it covers; the sub-property links follow "
            "the covering pairs. OWL-Time has no counterpart, so the terms are coined here "
            "(<code>vocab/semi_intervals.ttl</code>, generated by <code>build_freksa.py</code>). "
            f'The derivation is on the page <a href="{freksa_page}">Allen &amp; Freksa</a>.</p>',
            "<p>Freksa (1992) setzt Intervalle über ihre Enden in Beziehung und braucht dafür Relationen, die Allens Algebra "
            "nicht hat. Jede Nachbarschaft unten sagt in ihrem Kommentar, welche Allen-Relationen sie abdeckt; die "
            "Unterproperty-Verknüpfungen folgen den Überdeckungspaaren. OWL-Time hat kein Gegenstück, die Terme werden "
            "daher hier geprägt (<code>vocab/semi_intervals.ttl</code>, erzeugt von <code>build_freksa.py</code>). "
            f'Die Herleitung steht auf der Seite <a href="{freksa_page}">Allen &amp; Freksa</a>.</p>',
        )
    )
    parts += [_term_card(graph, p, where, lang=lang) for p in semi]
    parts.append(
        f'<h2 id="ca">{t("Provenance of the correspondence analysis", "Provenienz der Korrespondenzanalyse")}</h2>'
        + t(
            "<p>An <code>.agt</code> file written by step 1 ends in a record of what the correspondence analysis did. "
            "These terms carry that record into the Turtle file (<code>vocab/ca_provenance.ttl</code>).</p>",
            "<p>Eine von Schritt 1 geschriebene <code>.agt</code>-Datei endet mit einem Nachweis dessen, was die "
            "Korrespondenzanalyse getan hat. Diese Terme tragen den Nachweis in die Turtle-Datei "
            "(<code>vocab/ca_provenance.ttl</code>).</p>",
        )
    )
    parts += [_term_card(graph, p, where, lang=lang) for p in ca_props + ca_individuals]
    parts.append(
        f'<h2 id="allen-roles">{t("Allen roles for AMT", "Allen-Rollen für AMT")}</h2>'
        + t(
            f"<p>The AMT file of a run writes the Allen relations as roles of the Academic Meta Tool. They live in their "
            f"own namespace, <code>{escape(ALLEN)}</code>, prefix <code>allen:</code>: the 13 roles of Allen, the 15 "
            "neighbourhoods of Freksa, <code>allen:pr</code> and <code>allen:sd</code>, and <code>allen:q</code> for "
            "&ldquo;no information&rdquo;. The concept of an event is <code>allen:Event</code>. Axioms (inverses, role "
            "chains, disjointness and subsumption) have the same prefix. They are part of "
            "<code>vocab/amt_allen_axioms.ttl</code> and <code>vocab/freksa_axioms.ttl</code> and are loaded by "
            '<a href="https://alpaca-fair-framework.github.io/amt-engine/">AMT.engine</a> with the AMT vocabulary, which is published at '
            '<a href="http://academic-meta-tool.xyz/vocab">academic-meta-tool.xyz/vocab</a>.</p>',
            f"<p>Die AMT-Datei eines Laufs schreibt die Allen-Relationen als Rollen des Academic Meta Tool. Sie liegen in "
            f"einem eigenen Namensraum, <code>{escape(ALLEN)}</code>, Präfix <code>allen:</code>: die 13 Rollen von Allen, "
            "die 15 Nachbarschaften von Freksa, <code>allen:pr</code> und <code>allen:sd</code> sowie <code>allen:q</code> "
            "für &bdquo;keine Information&ldquo;. Das Konzept eines Ereignisses ist <code>allen:Event</code>. Axiome "
            "(Inverse, Rollenketten, Disjunktheit und Subsumtion) tragen dasselbe Präfix. Sie stehen in "
            "<code>vocab/amt_allen_axioms.ttl</code> und <code>vocab/freksa_axioms.ttl</code> und werden von "
            '<a href="https://alpaca-fair-framework.github.io/amt-engine/">AMT.engine</a> zusammen mit dem AMT-Vokabular geladen, das unter '
            '<a href="http://academic-meta-tool.xyz/vocab">academic-meta-tool.xyz/vocab</a> veröffentlicht ist.</p>',
        )
        + _role_table(roles, lang)
    )
    parts.append(_changelog(graph, where, version, lang))
    return shell(
        title=f"{title}, {version} | alligator-engine",
        body="\n".join(parts),
        current="vocab",
        description=t("Classes, properties, Allen relations and AMT roles of the Alligator vocabulary.",
                      "Klassen, Properties, Allen-Relationen und AMT-Rollen des Alligator-Vokabulars."),
        lang=lang,
    )


def triceratops_page(shell, lang: str = "en") -> str:
    """The Triceratops Edition of 2024 as a page of its own, drawn from the file as published."""
    t = translator(lang)
    graph = triceratops()
    where = {
        _local(str(s)): CORE
        for s in set(graph.subjects())
        if isinstance(s, URIRef) and str(s).startswith(NS) and len(s) > len(NS)
    }
    title = _lit(graph, ONTOLOGY_IRI, URIRef(DC + "title"))
    current = "../" if lang == "en" else "../index.de.html"
    meta = [
        (t("Namespace", "Namensraum"), f"<code>{escape(NS)}</code>"),
        ("Edition", escape(_lit(graph, ONTOLOGY_IRI, OWL.versionInfo))),
        (t("Published", "Veröffentlicht"), escape(_lit(graph, ONTOLOGY_IRI, URIRef(DC + "created")))),
        (t("Author", "Autor"), escape(_lit(graph, ONTOLOGY_IRI, URIRef(DC + "creator")))),
        (t("Licence", "Lizenz"), f'<a href="{escape(_lit(graph, ONTOLOGY_IRI, URIRef(DC + "licence")))}">CC BY 4.0</a>'),
        (t("Source", "Quelle"), '<a href="https://github.com/leiza-rse/alligator/blob/main/ontology/alligator.ttl">'
                                "leiza-rse/alligator, ontology/alligator.ttl</a>"),
        (t("Current edition", "Aktuelle Edition"), f'<a href="{current}">{EDITION}</a>'),
        ("Download", '<a href="alligator.ttl">Turtle</a> &middot; <a href="alligator.rdf">RDF/XML</a> '
                     '&middot; <a href="alligator.jsonld">JSON-LD</a>'),
    ]
    classes = _terms(graph, where, CORE, [OWL.Class])
    data = _terms(graph, where, CORE, [OWL.DatatypeProperty])
    links = _terms(graph, where, CORE, [OWL.ObjectProperty])
    parts = [
        f'<h1>{escape(title)} <span class="note">{escape(_lit(graph, ONTOLOGY_IRI, OWL.versionInfo))}</span></h1>',
        t(
            '<p class="lead">The vocabulary of the Java tool, as it was published in 2024: the class of an event, its data '
            "properties, the two links to the nearest fixed neighbour and the properties of OWL-Time that carry the thirteen "
            "Allen relations.</p>",
            '<p class="lead">Das Vokabular des Java-Werkzeugs, wie es 2024 veröffentlicht wurde: die Klasse eines Ereignisses, '
            "seine Datenproperties, die beiden Verweise auf den nächsten festen Nachbarn und die Properties von OWL-Time, "
            "die die dreizehn Allen-Relationen tragen.</p>",
        ),
        t(
            f'<p class="notice">This is the earlier edition, kept unchanged. alligator-engine publishes the '
            f'<a href="{current}">{EDITION}</a> with the semi-interval neighbourhoods and the provenance of a '
            "correspondence analysis; every term below is part of it with the same IRI and the same meaning. See the "
            f'<a href="{current}#changelog">changelog</a>.</p>',
            f'<p class="notice">Dies ist die frühere Edition, unverändert aufbewahrt. alligator-engine veröffentlicht die '
            f'<a href="{current}">{EDITION}</a> mit den Semi-Intervall-Nachbarschaften und der Provenienz einer '
            "Korrespondenzanalyse; jeder Term unten ist mit derselben IRI und derselben Bedeutung darin enthalten. Siehe "
            f'<a href="{current}#changelog">Changelog</a>.</p>',
        ),
        f'<dl class="meta">{"".join(f"<dt>{k}</dt><dd>{v}</dd>" for k, v in meta)}</dl>',
        f'<ul class="toc"><li><a href="#classes">{t("Classes", "Klassen")}</a></li>'
        f'<li><a href="#event">{t("Properties of an event", "Properties eines Ereignisses")}</a></li>'
        f'<li><a href="#allen">{t("Allen relations (OWL-Time)", "Allen-Relationen (OWL-Time)")}</a></li></ul>',
        f'<h2 id="classes">{t("Classes", "Klassen")}</h2>',
    ]
    parts += [_term_card(graph, c, where, lang=lang) for c in classes]
    parts.append(f'<h2 id="event">{t("Properties of an event", "Properties eines Ereignisses")}</h2>')
    parts += [_term_card(graph, q, where, lang=lang) for q in data + links]
    parts.append(
        f'<h2 id="allen">{t("Allen relations (OWL-Time)", "Allen-Relationen (OWL-Time)")}</h2>'
        + t(
            '<p>The properties of <a href="https://www.w3.org/TR/owl-time/">OWL-Time</a> that the file declares with the '
            "class of an event as domain and range.</p>",
            '<p>Die Properties von <a href="https://www.w3.org/TR/owl-time/">OWL-Time</a>, die die Datei mit der Klasse '
            "eines Ereignisses als Definitions- und Wertebereich deklariert.</p>",
        )
        + _allen_table(graph, lang)
    )
    return shell(
        title=f"{title}, {PRIOR} | alligator-engine",
        body="\n".join(parts),
        current="triceratops",
        description=t("The Alligator vocabulary as published in 2024, the Triceratops Edition.",
                      "Das Alligator-Vokabular, wie es 2024 veröffentlicht wurde: die Triceratops Edition."),
        depth=2,
        lang=lang,
    )


# --------------------------------------------------------------------------- #
# the data-model page
# --------------------------------------------------------------------------- #
PREFIXES = """@prefix :        <http://archaeology.link/ontology#> .
@prefix alligator: <http://archaeology.link/ontology#> .
@prefix allen:   <http://archaeology.link/ontology/allen#> .
@prefix ae:      <http://data.archaeology.link/data/ae/> .
@prefix time:    <http://www.w3.org/2006/time#> .
@prefix amt:     <http://academic-meta-tool.xyz/vocab#> .
@prefix fw:      <http://w3id.org/fw_ontology/> .
@prefix dc:      <http://purl.org/dc/elements/1.1/> .
@prefix rdf:     <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs:    <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:     <http://www.w3.org/2001/XMLSchema#> .
"""

#: (id, Turtle). Shown on the data-model page, parsed and checked against the
#: vocabulary by tests/test_site.py.
SNIPPETS = {
    "event": """ae:eWCE2JZ2E a alligator:Alligator_Event , time:Interval ;
    dc:identifier "eWCE2JZ2E" ;
    rdfs:label "fruehkaiserzeitlich" ;
    alligator:estimatedstart "1.0"^^xsd:double ;
    alligator:estimatedend "150.0"^^xsd:double ;
    alligator:cax "-0.266"^^xsd:double ;
    alligator:cay "0.253"^^xsd:double ;
    alligator:caz "0.0072"^^xsd:double ;
    alligator:startfixed "true"^^xsd:boolean ;
    alligator:endfixed "true"^^xsd:boolean .""",
    "relation": """ae:eWCE2JZ2E time:intervalContains ae:eQXCN5T3V .
ae:eQXCN5T3V time:intervalDuring ae:eWCE2JZ2E .""",
    "neighbour": """ae:eQXCN5T3V alligator:olderThan ae:eVFHT5DGC .
ae:eVFHT5DGC alligator:youngerThan ae:eQXCN5T3V .""",
    "concept": """ae:eWCE2JZ2E amt:instanceOf allen:Event ;
    rdfs:label "fruehkaiserzeitlich" .""",
    "statement": """[] rdf:subject   ae:eWCE2JZ2E ;
   rdf:predicate allen:di ;
   rdf:object    ae:eQXCN5T3V ;
   amt:weight    "1.0"^^xsd:decimal ;
   fw:hasType    fw:Certainty ;
   fw:hasMethod  alligator:GivenInFile .""",
    "role": """allen:di a amt:Role ;
    rdfs:label "di" ;
    rdfs:domain allen:Event ;
    rdfs:range  allen:Event .""",
    "provenance": """[] a alligator:CorrespondenceAnalysis ;
    alligator:softwareVersion "0.12.0" .""",
}

NAMESPACES = (
    ("alligator:", NS, "the shared term namespace (LADO): events, their dates and coordinates, neighbourhoods, provenance",
     "der gemeinsame Namensraum der Terme (LADO): Ereignisse, ihre Daten und Koordinaten, Nachbarschaften, Provenienz"),
    ("allen:", ALLEN, "the Allen and Freksa roles and their axioms in the AMT file (before 0.12.0: <code>rgzm:</code>)",
     "die Rollen von Allen und Freksa und ihre Axiome in der AMT-Datei (vor 0.12.0: <code>rgzm:</code>)"),
    ("ae:", "http://data.archaeology.link/data/ae/", "the events themselves, in both Turtle files of a run",
     "die Ereignisse selbst, in beiden Turtle-Dateien eines Laufs"),
    ("time:", TIME, "OWL-Time: the class <code>time:Interval</code> and the 13 Allen properties",
     "OWL-Time: die Klasse <code>time:Interval</code> und die 13 Allen-Properties"),
    ("amt:", "http://academic-meta-tool.xyz/vocab#", "the Academic Meta Tool, external; loaded by AMT.engine, not written by us",
     "das Academic Meta Tool, extern; von AMT.engine geladen, nicht von uns geschrieben"),
    ("fw:", "http://w3id.org/fw_ontology/", "type and method of a statement (hextuple)",
     "Typ und Methode einer Aussage (Hextupel)"),
)


def _snippet(key: str) -> str:
    return f'<pre><code>{escape(SNIPPETS[key])}</code></pre>'


def ontology_page(shell, lang: str = "en") -> str:
    t = translator(lang)
    vocab_page_ = _href("vocab", lang, 1)
    freksa_page = _href("freksa", lang, 1)

    def term(name: str) -> str:
        """A term of the Alligator vocabulary as code, linked to its card."""
        return f'<a href="{vocab_page_}#{escape(name)}"><code>alligator:{escape(name)}</code></a>'

    def role(name: str) -> str:
        return f'<a href="{vocab_page_}#allen-{escape(name)}"><code>allen:{escape(name)}</code></a>'

    rows = "".join(
        f"<tr><td><code>{escape(p)}</code></td><td><code>{escape(i)}</code></td><td>{d_de if lang == 'de' else d}</td></tr>"
        for p, i, d, d_de in NAMESPACES
    )
    parts = [
        f'<h1>{t("Data model", "Datenmodell")} <span class="note">{t("how a run is written down", "wie ein Lauf aufgeschrieben wird")}</span></h1>',
        t(
            '<p class="lead">A run of the Alligator writes two Turtle files that name the same events: the '
            "<em>Alligator file</em> says what the events are and how they lie in time, the <em>AMT file</em> says "
            "the same as statements of the Academic Meta Tool that carry a weight and a source. Both use the terms of the "
            f'<a href="{vocab_page_}">vocabulary</a>.</p>',
            '<p class="lead">Ein Lauf des Alligators schreibt zwei Turtle-Dateien, die dieselben Ereignisse benennen: die '
            "<em>Alligator-Datei</em> sagt, was die Ereignisse sind und wie sie in der Zeit liegen, die <em>AMT-Datei</em> "
            "sagt dasselbe als Aussagen des Academic Meta Tool, die ein Gewicht und eine Quelle tragen. Beide verwenden die "
            f'Terme des <a href="{vocab_page_}">Vokabulars</a>.</p>',
        ),
        figure_html(
            "run-files", model_svg("run-files"),
            t("The files of a run: the AGT file gives two Turtle files that name the same events; AMT.engine reads the second.",
              "Die Dateien eines Laufs: Die AGT-Datei ergibt zwei Turtle-Dateien, die dieselben Ereignisse benennen; "
              "AMT.engine liest die zweite (Beschriftungen bleiben englisch)."),
            lang,
        ),
        f'<h2 id="namespaces">{t("Namespaces", "Namensräume")}</h2>',
        f"<table><thead><tr><th>{t('Prefix', 'Präfix')}</th><th>IRI</th><th>{t('Used for', 'Verwendet für')}</th></tr></thead><tbody>{rows}</tbody></table>",
        t(
            "<p>The events live in <code>ae:</code> in both files. Instances and vocabulary are kept apart: nothing "
            "in <code>alligator:</code> or <code>allen:</code> is an event, and an event is recognised by its type, never "
            "by the shape of its IRI.</p>",
            "<p>Die Ereignisse liegen in beiden Dateien in <code>ae:</code>. Instanzen und Vokabular sind getrennt: nichts "
            "in <code>alligator:</code> oder <code>allen:</code> ist ein Ereignis, und ein Ereignis erkennt man an seinem "
            "Typ, nie an der Form seiner IRI.</p>",
        ),
        f'<h2 id="event">{t("An event", "Ein Ereignis")}</h2>',
        t(
            f"<p>Every event is an {term('Alligator_Event')} and a <a href=\"https://www.w3.org/TR/owl-time/#time:Interval\">"
            f"<code>time:Interval</code></a>. Its dates are the estimated start and end ({term('estimatedstart')}, "
            f"{term('estimatedend')}; years, negative before the common era), its coordinates are those of the "
            f"correspondence analysis ({term('cax')}, {term('cay')}, {term('caz')}), and two flags "
            f"({term('startfixed')}, {term('endfixed')}) say whether start and end are fixed or were estimated.</p>",
            f"<p>Jedes Ereignis ist ein {term('Alligator_Event')} und ein <a href=\"https://www.w3.org/TR/owl-time/#time:Interval\">"
            f"<code>time:Interval</code></a>. Seine Daten sind der geschätzte Beginn und das geschätzte Ende "
            f"({term('estimatedstart')}, {term('estimatedend')}; Jahre, negativ vor unserer Zeitrechnung), seine "
            f"Koordinaten stammen aus der Korrespondenzanalyse ({term('cax')}, {term('cay')}, {term('caz')}), und zwei "
            f"Marker ({term('startfixed')}, {term('endfixed')}) sagen, ob Beginn und Ende feststehen oder geschätzt wurden.</p>",
        ),
        _snippet("event"),
        figure_html(
            "event-pair", model_svg("event-pair"),
            t("Two events of the Alligator file with their dates, their class and the relation between them.",
              "Zwei Ereignisse der Alligator-Datei mit ihren Daten, ihrer Klasse und der Relation zwischen ihnen "
              "(Beschriftungen bleiben englisch)."),
            lang,
        ),
        f'<h2 id="relations">{t("Relations between events", "Relationen zwischen Ereignissen")}</h2>',
        t(
            "<p>The Alligator file states the Allen relation of an ordered pair with the property of OWL-Time, and "
            f"for every relation its inverse. A floating end or start is bridged by the nearest fixed neighbour "
            f"({term('nfenE')}, {term('nfsnE')}). Freksa's neighbourhoods are written as properties of the vocabulary "
            f'(see <a href="{freksa_page}">Allen &amp; Freksa</a>) and carry no weight of their own.</p>',
            "<p>Die Alligator-Datei hält die Allen-Relation eines geordneten Paares mit der Property von OWL-Time fest, "
            f"und zu jeder Relation ihre Inverse. Ein offenes Ende oder ein offener Beginn wird durch den nächsten festen "
            f"Nachbarn überbrückt ({term('nfenE')}, {term('nfsnE')}). Freksas Nachbarschaften werden als Properties des "
            f'Vokabulars geschrieben (siehe <a href="{freksa_page}">Allen &amp; Freksa</a>) und haben kein eigenes Gewicht.</p>',
        ),
        _snippet("relation"),
        _snippet("neighbour"),
        f'<h2 id="amt">{t("The AMT file", "Die AMT-Datei")}</h2>',
        t(
            f"<p>The AMT file types each event as <code>allen:Event</code>, a concept of AMT, and states every "
            f"relation as a reified statement. The role is one of <code>allen:</code> (here {role('di')}); the weight says "
            "to what degree the relation holds. <code>fw:hasType</code> and <code>fw:hasMethod</code> say how certain the "
            "statement is and how it came about; together with subject, predicate, object and weight they make the "
            f"hextuple of a statement. The method here is {term('GivenInFile')}.</p>",
            f"<p>Die AMT-Datei typisiert jedes Ereignis als <code>allen:Event</code>, ein Konzept von AMT, und hält jede "
            f"Relation als reifizierte Aussage fest. Die Rolle ist eine aus <code>allen:</code> (hier {role('di')}); das "
            "Gewicht sagt, in welchem Grad die Relation gilt. <code>fw:hasType</code> und <code>fw:hasMethod</code> sagen, "
            "wie sicher die Aussage ist und wie sie zustande kam; zusammen mit Subjekt, Prädikat, Objekt und Gewicht ergeben "
            f"sie das Hextupel einer Aussage. Die Methode ist hier {term('GivenInFile')}.</p>",
        ),
        _snippet("concept"),
        _snippet("statement"),
        figure_html(
            "amt-statement", model_svg("amt-statement"),
            t("One relation of the AMT file as a statement: two events, a role, a weight, a type and a method.",
              "Eine Relation der AMT-Datei als Aussage: zwei Ereignisse, eine Rolle, ein Gewicht, ein Typ und eine Methode "
              "(Beschriftungen bleiben englisch)."),
            lang,
        ),
        t(
            "<p>The roles and their axioms (inverse, role chain, disjointness, subsumption) are declared once, in "
            "<code>allen:</code>, and are appended to the file so that AMT.engine finds everything it needs in it. "
            f'They are listed with their inverses in the <a href="{vocab_page_}#allen-roles">vocabulary</a>.</p>',
            "<p>Die Rollen und ihre Axiome (Inverse, Rollenkette, Disjunktheit, Subsumtion) werden einmal deklariert, in "
            "<code>allen:</code>, und an die Datei angehängt, damit AMT.engine alles Nötige darin findet. "
            f'Sie sind mit ihren Inversen im <a href="{vocab_page_}#allen-roles">Vokabular</a> aufgeführt.</p>',
        ),
        _snippet("role"),
        f'<h2 id="provenance">{t("Provenance of the correspondence analysis", "Provenienz der Korrespondenzanalyse")}</h2>',
        t(
            "<p>When the <code>.agt</code> file carries a <code>#provenance</code> record, the Alligator file describes "
            f"what the analysis did with {term('CorrespondenceAnalysis')}: the settings, the eigenvalues, "
            "the hashes of the input files and the entries that were left out.</p>",
            "<p>Trägt die <code>.agt</code>-Datei einen <code>#provenance</code>-Nachweis, beschreibt die Alligator-Datei "
            f"mit {term('CorrespondenceAnalysis')}, was die Analyse getan hat: die Einstellungen, die Eigenwerte, "
            "die Hashes der Eingabedateien und die ausgelassenen Einträge.</p>",
        ),
        _snippet("provenance"),
    ]
    return shell(
        title=t("Data model", "Datenmodell") + " | alligator-engine",
        body="\n".join(parts),
        current="ontology",
        description=t("How the two Turtle files of an Alligator run are put together.",
                      "Wie die beiden Turtle-Dateien eines Alligator-Laufs aufgebaut sind."),
        lang=lang,
    )
