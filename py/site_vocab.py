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

ROOT = Path(__file__).resolve().parent.parent
VOCAB_DIR = ROOT / "py" / "alligator" / "vocab"

#: The shared term namespace (LADO, PRIMER A9) and the namespace of the Allen
#: roles of the AMT file (D-28; before that `rgzm:` = http://rgzm.de/datingmechanism#).
NS = "http://archaeology.link/ontology#"
ALLEN = "http://archaeology.link/ontology/allen#"
TIME = "http://www.w3.org/2006/time#"
ONTOLOGY_IRI = URIRef(NS)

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
    for prefix, iri in PUBLISHED_PREFIXES.items():
        merged.bind(prefix, iri, override=True, replace=True)
    return merged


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
# the overview figure
# --------------------------------------------------------------------------- #
#: (id, x, y, width, label, kind) -- kind: class (dark orange) or owl (white)
_BOXES = (
    ("event", 70, 120, 230, ":Alligator_Event", "class"),
    ("interval", 70, 20, 230, "time:Interval", "owl"),
    ("prov", 520, 20, 250, "prov:Activity", "owl"),
    ("ca", 520, 120, 250, ":CorrespondenceAnalysis", "class"),
    ("discarded", 520, 250, 250, ":DiscardedItem", "class"),
)

#: (from, to, label, bend) -- arrows between the boxes; a label is a real property.
_ARROWS = (
    ("event", "interval", "rdfs:subClassOf", "up"),
    ("ca", "prov", "rdfs:subClassOf", "up"),
    ("ca", "discarded", ":discarded", "down"),
)


def overview_svg() -> str:
    """Classes of the vocabulary and the properties that join them; deterministic text."""
    width, height = 840, 360
    box = {b[0]: b for b in _BOXES}
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" '
        f'aria-label="Classes of the Alligator vocabulary and the properties between them" '
        f'font-family="Roboto, sans-serif" font-size="13">',
        '<defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" '
        'orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="#475569"/></marker></defs>',
    ]

    def centre(name: str) -> tuple[float, float]:
        _, x, y, w, _, _ = box[name]
        return x + w / 2, y + 22

    def chip(x: float, y: float, text: str) -> str:
        w = 8 * len(text) + 14
        return (
            f'<rect x="{x - w / 2:.1f}" y="{y - 11:.1f}" width="{w}" height="22" rx="5" fill="#fbbf24" '
            f'stroke="#92400e" stroke-width="1"/>'
            f'<text x="{x:.1f}" y="{y + 4:.1f}" text-anchor="middle" fill="#000">{escape(text)}</text>'
        )

    # the loops of an event to another event: the Allen relations, the neighbourhoods and the
    # neighbour links; a label sits on the lowest point of its loop, in the middle of the arrow
    ex, ey = box["event"][1], box["event"][2]
    base = ey + 44
    for depth, text in (
        (60, "time:intervalBefore  \u2026  (13 Allen relations)"),
        (110, ":olderThan  \u2026  (15 neighbourhoods)"),
        (160, ":nfenE, :nfsnE"),
    ):
        out.append(
            f'<path d="M{ex + 40} {base} C {ex - 20} {base + depth} {ex + 250} {base + depth} {ex + 190} {base}" '
            f'fill="none" stroke="#475569" stroke-width="2" marker-end="url(#arrow)"/>'
        )
        out.append(chip(ex + 115, base + 0.75 * depth, text))
    for source, target, label, direction in _ARROWS:
        (x1, _), (x2, _) = centre(source), centre(target)
        if direction == "up":  # from the top edge of the source to the bottom edge of the target
            y1, y2 = box[source][2], box[target][2] + 44
        else:
            y1, y2 = box[source][2] + 44, box[target][2]
        out.append(
            f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#475569" stroke-width="2" '
            f'marker-end="url(#arrow)"/>'
        )
        out.append(chip((x1 + x2) / 2, (y1 + y2) / 2, label))
    for name, x, y, w, label, kind in _BOXES:
        fill, ink = ("#9a3412", "#ffffff") if kind == "class" else ("#ffffff", "#000000")
        out.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="44" rx="8" fill="{fill}" stroke="#000" stroke-width="1.2"/>'
            f'<text x="{x + w / 2}" y="{y + 27}" text-anchor="middle" fill="{ink}" font-weight="500">{escape(label)}</text>'
        )
    out.append("</svg>")
    return "\n".join(out) + "\n"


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
        ("Edition", escape(version) + " &mdash; extended in alligator-engine"),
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
        '<li><a href="#allen-roles">Allen roles for AMT</a></li><li><a href="#changes">Changes</a></li></ul>'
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
        f'<figure class="fig">{overview_svg().rstrip()}'
        "<figcaption>Classes of the vocabulary and the properties between them, drawn from the vocabulary files. "
        '<a href="alligator-overview.svg">SVG</a></figcaption></figure>',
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
    parts.append(
        '<h2 id="changes">Changes</h2><ul>'
        "<li><strong>Namespace of the roles.</strong> The roles and axioms were published under "
        "<code>rgzm:</code> (<code>http://rgzm.de/datingmechanism#</code>), the namespace of the Java tool. They now "
        f"live in <code>{escape(ALLEN)}</code>. The old namespace is not kept as an alias; files written by the Java "
        "tool still carry it and are read by AMT.engine as they are, but they do not meet the axioms of this "
        "repository (PRIMER D-28).</li>"
        "<li><strong>The Triceratops Edition of 2024</strong> is the core: the class of an event, the data properties "
        "of an event and the two neighbour links. Terms added by alligator-engine are marked on their cards.</li>"
        "<li>The Alligator namespace is <code>http://archaeology.link/ontology#</code>. The two other IRIs of the Java "
        "tool (<code>rgzm.github.io/alligator/ontology#</code> and <code>rgzm.github.io/alligator/vocab#</code>) are "
        "given up (PRIMER A6).</li></ul>"
    )
    return shell(
        title=f"{title} | alligator-engine",
        body="\n".join(parts),
        current="vocab",
        description="Classes, properties, Allen relations and AMT roles of the Alligator vocabulary.",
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
