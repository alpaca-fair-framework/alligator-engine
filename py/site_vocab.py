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
    for predicate in (OWL.versionInfo, RDFS.isDefinedBy):
        merged.remove((ONTOLOGY_IRI, predicate, None))
    merged.add((ONTOLOGY_IRI, OWL.versionInfo, Literal(EDITION, lang="en")))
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


def _badge(local: str, where: dict[str, str]) -> str:
    return (
        ""
        if where.get(local) == CORE
        else '<span class="badge" title="Not part of the Triceratops Edition of 2024">added in alligator-engine</span>'
    )


def _term_card(graph: Graph, iri: str, where: dict[str, str], extra=()) -> str:
    subject = URIRef(iri)
    local = _local(iri)
    label = _lit(graph, subject, RDFS.label) or local
    comment = _lit(graph, subject, RDFS.comment)
    rows = list(extra)
    for predicate, name in (
        (RDFS.subPropertyOf, "Sub-property of"),
        (RDFS.subClassOf, "Subclass of"),
        (OWL.inverseOf, "Inverse of"),
        (RDFS.domain, "Domain"),
        (RDFS.range, "Range"),
    ):
        values = sorted(str(o) for o in graph.objects(subject, predicate))
        if values:
            rows.append((name, ", ".join(_ref(v) for v in values)))
    if (subject, RDF.type, OWL.SymmetricProperty) in graph:
        rows.append(("Characteristic", "symmetric"))
    status = _lit(graph, subject, URIRef("http://www.w3.org/2003/06/sw-vocab-status/ns#term_status"))
    if status:
        rows.append(("Status", escape(status)))
    dl = "".join(f"<dt>{escape(k)}</dt><dd>{v}</dd>" for k, v in rows)
    return (
        f'<div class="term" id="{escape(local)}"><h3>{escape(label)}{_badge(local, where)}</h3>'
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


def figure_html(name: str, svg: str, caption: str) -> str:
    """A figure with its downloads: the SVG file next to the page and a button that draws the PNG in the browser."""
    inline = svg.replace('<?xml version="1.0" encoding="UTF-8"?>\n', "").rstrip()
    return (
        f'<figure class="fig" data-file="{escape(name)}">{inline}'
        f'<figcaption>{caption} <span class="dl"><a href="{escape(name)}.svg" download>SVG</a>'
        f'<button type="button" class="btn-s" data-png="{escape(name)}" title="Draw the figure at print resolution">PNG</button></span>'
        "</figcaption></figure>"
    )


# --------------------------------------------------------------------------- #
# the vocabulary page
# --------------------------------------------------------------------------- #
def _allen_table(graph: Graph) -> str:
    """The 13 OWL-Time properties the core file declares, with their code."""
    rows = []
    for subject in sorted(
        (s for s in graph.subjects(RDF.type, OWL.ObjectProperty) if str(s).startswith(TIME)),
        key=lambda s: (_lit(graph, s, RDFS.label), str(s)),
    ):
        rows.append(
            f'<tr><td><code>{escape(_lit(graph, subject, RDFS.label))}</code></td>'
            f"<td><code>{escape(_curie(str(subject)))}</code></td>"
            f"<td>{escape(_lit(graph, subject, RDFS.comment))}</td></tr>"
        )
    return (
        "<table><thead><tr><th>Code</th><th>Property</th><th>Meaning</th></tr></thead><tbody>"
        + "".join(rows)
        + "</tbody></table>"
    )


def _role_table(roles: Graph) -> str:
    """The 31 roles of the namespace `allen:` with label, inverse and the Allen relations they cover."""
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
        rows.append(
            f'<tr id="allen-{escape(code)}"><td><code>allen:{escape(code)}</code></td>'
            f"<td>{escape(_lit(roles, subject, RDFS.label))}</td>"
            f"<td>{('<code>allen:' + escape(inverse[role][len(ALLEN):]) + '</code>') if role in inverse else ''}</td>"
            f"<td>{escape(covers) if covers else 'the Allen relation of the same name'}</td></tr>"
        )
    return (
        "<table><thead><tr><th>Role</th><th>Label</th><th>Inverse</th><th>Covers</th></tr></thead><tbody>"
        + "".join(rows)
        + "</tbody></table>"
    )


def _links(names: list[str]) -> str:
    return ", ".join(f'<a href="#{escape(n)}"><code>:{escape(n)}</code></a>' for n in names)


def _changelog(graph: Graph, where: dict[str, str], version: str) -> str:
    """The editions and what the current one changes; the numbers and lists are counted from the files."""
    def of(source: str, kinds) -> list[str]:
        return sorted(_local(s) for s in _terms(graph, where, source, kinds))

    core_terms = sorted(n for n, f in where.items() if f == CORE)
    old_classes = of(CORE, [OWL.Class])
    new_classes = of(CA, [OWL.Class])
    semi = of(SEMI, [OWL.ObjectProperty, OWL.SymmetricProperty])
    ca_props = of(CA, [OWL.ObjectProperty, OWL.DatatypeProperty])
    ca_other = sorted(n for n, f in where.items() if f == CA and n not in new_classes and n not in ca_props)
    return (
        '<h2 id="changelog">Editions and changelog</h2>'
        "<p>Each edition of the vocabulary is named after a dinosaur: the Alligator vocabulary of 2024 is the "
        f"{PRIOR}, the vocabulary of TiGeR is the Stegosaurus Edition. Both share the namespace "
        "<code>http://archaeology.link/ontology#</code>, which is why a term is only added here when TiGeR does not "
        "already use its name (PRIMER A9).</p>"
        '<table><thead><tr><th>Edition</th><th>Published</th><th>Terms</th><th>Files</th></tr></thead><tbody>'
        f'<tr><td><a href="triceratops/">{PRIOR}</a></td><td>2024-03-26, leiza-rse/alligator</td>'
        f"<td>{len(core_terms)}: the class of an event, its data properties, the two neighbour links</td>"
        '<td><a href="triceratops/alligator.ttl">Turtle</a>, <a href="triceratops/alligator.rdf">RDF/XML</a>, '
        '<a href="triceratops/alligator.jsonld">JSON-LD</a></td></tr>'
        f"<tr><td><strong>{escape(version)}</strong></td><td>alligator-engine</td>"
        f"<td>{len(where)}: the earlier {len(core_terms)} and {len(where) - len(core_terms)} added</td>"
        '<td><a href="alligator.ttl">Turtle</a>, <a href="alligator.rdf">RDF/XML</a>, '
        '<a href="alligator.jsonld">JSON-LD</a></td></tr></tbody></table>'
        f"<h3>Added in the {escape(version)}</h3><ul>"
        f"<li><strong>{len(semi)} semi-interval neighbourhoods</strong> of Freksa (1992), as properties between two "
        f'events, with their inverses and sub-property links: see <a href="#semi">above</a>.</li>'
        f"<li><strong>{len(new_classes)} classes and {len(ca_props)} properties for the provenance of a "
        f"correspondence analysis</strong>: {_links(new_classes)}; the properties are on the cards "
        f'<a href="#ca">above</a>.</li>'
        f"<li><strong>{len(ca_other)} terms for the method of a statement</strong> (<code>fw:hasMethod</code> of the "
        f"AMT file): {_links(ca_other)}.</li></ul>"
        "<h3>Changed</h3><ul>"
        "<li><strong>The ontology header.</strong> <code>owl:versionInfo</code> now names this edition, "
        "<code>owl:priorVersion</code> points to the Turtle file of the earlier one, and <code>rdfs:isDefinedBy</code> "
        "points to this page.</li>"
        "<li><strong>Namespace of the roles.</strong> The roles and axioms of the AMT file were published under "
        "<code>rgzm:</code> (<code>http://rgzm.de/datingmechanism#</code>), the namespace of the Java tool. They now "
        f"live in <code>{escape(ALLEN)}</code>. The old namespace is not kept as an alias; files written by the Java "
        "tool still carry it and are read by AMT.engine as they are, but they do not meet the axioms of this "
        "repository (PRIMER D-28).</li>"
        "<li>The two other IRIs of the Java tool (<code>rgzm.github.io/alligator/ontology#</code> and "
        "<code>rgzm.github.io/alligator/vocab#</code>) are given up (PRIMER A6).</li></ul>"
        "<h3>Not changed</h3><ul>"
        f"<li>Every term of the {PRIOR} keeps its IRI, its label, its comment, its domain and its range. "
        f"The {len(old_classes)} class and {len(core_terms) - len(old_classes)} properties of that edition "
        "carry no mark on their cards; the terms of this edition are marked <em>added in alligator-engine</em>.</li>"
        "</ul>"
    )


def vocab_page(graph: Graph, roles: Graph, where: dict[str, str], shell) -> str:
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
        and not any(t in (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty) for t in graph.objects(s, RDF.type))
    )

    meta = [
        ("Namespace", f"<code>{escape(NS)}</code> (LADO, the shared term namespace)"),
        ("Edition", f"{escape(version)} &mdash; extends the {PRIOR} of 2024, see the <a href=\"#changelog\">changelog</a>"),
        ("Earlier edition", f'<a href="triceratops/">{PRIOR}</a> (2024), as published &middot; '
                            '<a href="triceratops/alligator.ttl">Turtle</a> &middot; <a href="triceratops/alligator.rdf">RDF/XML</a> '
                            '&middot; <a href="triceratops/alligator.jsonld">JSON-LD</a>'),
        ("First published", escape(created)),
        ("Author", escape(creator)),
        ("Licence", f'<a href="{escape(licence)}">CC BY 4.0</a>' if licence else ""),
        ("Allen roles", f"<code>{escape(ALLEN)}</code>, prefix <code>allen:</code>"),
        ("Download", '<a href="alligator.ttl">Turtle</a> &middot; <a href="alligator.rdf">RDF/XML</a> '
                     '&middot; <a href="alligator.jsonld">JSON-LD</a> &middot; <a href="alligator-overview.svg">overview (SVG)</a>'),
    ]
    meta_html = "".join(f"<dt>{k}</dt><dd>{v}</dd>" for k, v in meta if v)
    toc = (
        '<ul class="toc"><li><a href="#classes">Classes</a></li><li><a href="#event">Properties of an event</a></li>'
        '<li><a href="#allen">Allen relations (OWL-Time)</a></li><li><a href="#semi">Semi-interval neighbourhoods</a></li>'
        '<li><a href="#ca">Provenance of the correspondence analysis</a></li>'
        '<li><a href="#allen-roles">Allen roles for AMT</a></li><li><a href="#changelog">Editions and changelog</a></li></ul>'
    )
    parts = [
        f"<h1>{escape(title)}</h1>",
        '<p class="lead">The terms that the Alligator writes: the class of an event, the dates and coordinates it '
        "carries, the thirteen Allen relations between two events, Freksa's fifteen neighbourhoods of semi-intervals, "
        "and the record of the correspondence analysis that placed the events. The roles of the AMT file, in their own "
        "namespace, are listed at the end.</p>",
        f'<dl class="meta">{meta_html}</dl>',
        toc,
        '<h2 id="overview">Overview</h2>',
        figure_html(
            "alligator-overview", overview_svg(),
            "Classes of the vocabulary, the data properties of an event and the properties between classes, "
            "drawn from the vocabulary files.",
        ),
        '<p>How the terms fit together in the two Turtle files of a run is explained on the '
        '<a href="../ontology/">data model page</a>.</p>',
        '<h2 id="classes">Classes</h2>',
    ]
    parts += [_term_card(graph, c, where) for c in classes]
    parts.append('<h2 id="event">Properties of an event</h2>')
    parts += [_term_card(graph, p, where) for p in data_event + neighbours]
    parts.append(
        '<h2 id="allen">Allen relations (OWL-Time)</h2>'
        "<p>The relation between two events is one of the thirteen of Allen's interval algebra. The vocabulary does "
        "not coin its own terms for them but declares the properties of OWL-Time with the class of an event as "
        "domain and range; the label of each is the code used in the matrices, the graph and the Cypher file.</p>"
        + _allen_table(graph)
    )
    parts.append(
        '<h2 id="semi">Semi-interval neighbourhoods</h2>'
        "<p>Freksa (1992) relates intervals by their ends and so needs relations that Allen's algebra does not have. "
        "Each neighbourhood below says in its comment which Allen relations it covers; the sub-property links follow "
        "the covering pairs. OWL-Time has no counterpart, so the terms are coined here "
        "(<code>vocab/semi_intervals.ttl</code>, generated by <code>build_freksa.py</code>).</p>"
    )
    parts += [_term_card(graph, p, where) for p in semi]
    parts.append(
        '<h2 id="ca">Provenance of the correspondence analysis</h2>'
        "<p>An <code>.agt</code> file written by step 1 ends in a record of what the correspondence analysis did. "
        "These terms carry that record into the Turtle file (<code>vocab/ca_provenance.ttl</code>).</p>"
    )
    parts += [_term_card(graph, p, where) for p in ca_props + ca_individuals]
    parts.append(
        '<h2 id="allen-roles">Allen roles for AMT</h2>'
        f"<p>The AMT file of a run writes the Allen relations as roles of the Academic Meta Tool. They live in their "
        f"own namespace, <code>{escape(ALLEN)}</code>, prefix <code>allen:</code>: the 13 roles of Allen, the 15 "
        "neighbourhoods of Freksa, <code>allen:pr</code> and <code>allen:sd</code>, and <code>allen:q</code> for "
        "&ldquo;no information&rdquo;. The concept of an event is <code>allen:Event</code>. Axioms (inverses, role "
        "chains, disjointness and subsumption) have the same prefix. They are part of "
        "<code>vocab/amt_allen_axioms.ttl</code> and <code>vocab/freksa_axioms.ttl</code> and are loaded by "
        "AMT.engine with the AMT vocabulary, which is published at "
        '<a href="http://academic-meta-tool.xyz/vocab">academic-meta-tool.xyz/vocab</a>.</p>'
        + _role_table(roles)
    )
    parts.append(_changelog(graph, where, version))
    return shell(
        title=f"{title} | alligator-engine",
        body="\n".join(parts),
        current="vocab",
        description="Classes, properties, Allen relations and AMT roles of the Alligator vocabulary.",
    )


def triceratops_page(shell) -> str:
    """The Triceratops Edition of 2024 as a page of its own, drawn from the file as published."""
    graph = triceratops()
    where = {
        _local(str(s)): CORE
        for s in set(graph.subjects())
        if isinstance(s, URIRef) and str(s).startswith(NS) and len(s) > len(NS)
    }
    title = _lit(graph, ONTOLOGY_IRI, URIRef(DC + "title"))
    meta = [
        ("Namespace", f"<code>{escape(NS)}</code>"),
        ("Edition", escape(_lit(graph, ONTOLOGY_IRI, OWL.versionInfo))),
        ("Published", escape(_lit(graph, ONTOLOGY_IRI, URIRef(DC + "created")))),
        ("Author", escape(_lit(graph, ONTOLOGY_IRI, URIRef(DC + "creator")))),
        ("Licence", f'<a href="{escape(_lit(graph, ONTOLOGY_IRI, URIRef(DC + "licence")))}">CC BY 4.0</a>'),
        ("Source", '<a href="https://github.com/leiza-rse/alligator/blob/main/ontology/alligator.ttl">'
                   "leiza-rse/alligator, ontology/alligator.ttl</a>"),
        ("Download", '<a href="alligator.ttl">Turtle</a> &middot; <a href="alligator.rdf">RDF/XML</a> '
                     '&middot; <a href="alligator.jsonld">JSON-LD</a>'),
    ]
    classes = _terms(graph, where, CORE, [OWL.Class])
    data = _terms(graph, where, CORE, [OWL.DatatypeProperty])
    links = _terms(graph, where, CORE, [OWL.ObjectProperty])
    parts = [
        f'<h1>{escape(title)} <span class="note">{escape(_lit(graph, ONTOLOGY_IRI, OWL.versionInfo))}</span></h1>',
        '<p class="lead">The vocabulary of the Java tool, as it was published in 2024: the class of an event, its data '
        "properties, the two links to the nearest fixed neighbour and the properties of OWL-Time that carry the thirteen "
        "Allen relations.</p>",
        f'<p class="notice">This is the earlier edition, kept unchanged. alligator-engine publishes the '
        f'{EDITION} with the semi-interval neighbourhoods and the provenance of a correspondence analysis; every term '
        'below is part of it with the same IRI and the same meaning. See the <a href="../#changelog">changelog</a>.</p>',
        f'<dl class="meta">{"".join(f"<dt>{k}</dt><dd>{v}</dd>" for k, v in meta)}</dl>',
        '<ul class="toc"><li><a href="#classes">Classes</a></li><li><a href="#event">Properties of an event</a></li>'
        '<li><a href="#allen">Allen relations (OWL-Time)</a></li></ul>',
        '<h2 id="classes">Classes</h2>',
    ]
    parts += [_term_card(graph, c, where) for c in classes]
    parts.append('<h2 id="event">Properties of an event</h2>')
    parts += [_term_card(graph, q, where) for q in data + links]
    parts.append(
        '<h2 id="allen">Allen relations (OWL-Time)</h2>'
        "<p>The properties of OWL-Time that the file declares with the class of an event as domain and range.</p>"
        + _allen_table(graph)
    )
    return shell(
        title=f"{title}, {PRIOR} | alligator-engine",
        body="\n".join(parts),
        current="triceratops",
        description="The Alligator vocabulary as published in 2024, the Triceratops Edition.",
        depth=2,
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
    ("alligator:", NS, "the shared term namespace (LADO): events, their dates and coordinates, neighbourhoods, provenance"),
    ("allen:", ALLEN, "the Allen and Freksa roles and their axioms in the AMT file (before 0.12.0: <code>rgzm:</code>)"),
    ("ae:", "http://data.archaeology.link/data/ae/", "the events themselves, in both Turtle files of a run"),
    ("time:", TIME, "OWL-Time: the class <code>time:Interval</code> and the 13 Allen properties"),
    ("amt:", "http://academic-meta-tool.xyz/vocab#", "the Academic Meta Tool, external; loaded by AMT.engine, not written by us"),
    ("fw:", "http://w3id.org/fw_ontology/", "type and method of a statement (hextuple)"),
)


def _snippet(key: str) -> str:
    return f'<pre><code>{escape(SNIPPETS[key])}</code></pre>'


def ontology_page(shell) -> str:
    rows = "".join(
        f"<tr><td><code>{escape(p)}</code></td><td><code>{escape(i)}</code></td><td>{d}</td></tr>"
        for p, i, d in NAMESPACES
    )
    parts = [
        "<h1>Data model <span class=\"note\">how a run is written down</span></h1>",
        '<p class="lead">A run of the Alligator writes two Turtle files that name the same events: the '
        "<em>Alligator file</em> says what the events are and how they lie in time, the <em>AMT file</em> says "
        "the same as statements of the Academic Meta Tool that carry a weight and a source. Both use the terms of the "
        '<a href="../vocab/">vocabulary</a>.</p>',
        figure_html(
            "run-files", model_svg("run-files"),
            "The files of a run: the AGT file gives two Turtle files that name the same events; AMT.engine reads the second.",
        ),
        '<h2 id="namespaces">Namespaces</h2>',
        f"<table><thead><tr><th>Prefix</th><th>IRI</th><th>Used for</th></tr></thead><tbody>{rows}</tbody></table>",
        '<p>The events live in <code>ae:</code> in both files. Instances and vocabulary are kept apart: nothing '
        "in <code>alligator:</code> or <code>allen:</code> is an event, and an event is recognised by its type, never "
        "by the shape of its IRI.</p>",
        '<h2 id="event">An event</h2>',
        "<p>Every event is an <code>alligator:Alligator_Event</code> and a <code>time:Interval</code>. Its dates "
        "are the estimated start and end (years, negative before the common era), its coordinates are those of the "
        "correspondence analysis, and two flags say whether start and end are fixed or were estimated.</p>",
        _snippet("event"),
        figure_html(
            "event-pair", model_svg("event-pair"),
            "Two events of the Alligator file with their dates, their class and the relation between them.",
        ),
        '<h2 id="relations">Relations between events</h2>',
        "<p>The Alligator file states the Allen relation of an ordered pair with the property of OWL-Time, and "
        "for every relation its inverse. A floating end or start is bridged by the nearest fixed neighbour "
        "(<code>alligator:nfenE</code>, <code>alligator:nfsnE</code>). Freksa's neighbourhoods are written as "
        "properties of the vocabulary and carry no weight of their own.</p>",
        _snippet("relation"),
        _snippet("neighbour"),
        '<h2 id="amt">The AMT file</h2>',
        "<p>The AMT file types each event as <code>allen:Event</code>, a concept of AMT, and states every "
        "relation as a reified statement. The role is one of <code>allen:</code>; the weight says to what degree the "
        "relation holds. <code>fw:hasType</code> and <code>fw:hasMethod</code> say how certain the statement is and how it came "
        "about; together with subject, predicate, object and weight they make the hextuple of a statement.</p>",
        _snippet("concept"),
        _snippet("statement"),
        figure_html(
            "amt-statement", model_svg("amt-statement"),
            "One relation of the AMT file as a statement: two events, a role, a weight, a type and a method.",
        ),
        "<p>The roles and their axioms (inverse, role chain, disjointness, subsumption) are declared once, in "
        "<code>allen:</code>, and are appended to the file so that AMT.engine finds everything it needs in it. "
        'They are listed with their inverses in the <a href="../vocab/#allen-roles">vocabulary</a>.</p>',
        _snippet("role"),
        '<h2 id="provenance">Provenance of the correspondence analysis</h2>',
        "<p>When the <code>.agt</code> file carries a <code>#provenance</code> record, the Alligator file describes "
        "what the analysis did with <code>alligator:CorrespondenceAnalysis</code>: the settings, the eigenvalues, "
        "the hashes of the input files and the entries that were left out.</p>",
        _snippet("provenance"),
    ]
    return shell(
        title="Data model | alligator-engine",
        body="\n".join(parts),
        current="ontology",
        description="How the two Turtle files of an Alligator run are put together.",
    )
