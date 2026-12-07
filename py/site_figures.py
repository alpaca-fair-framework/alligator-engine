"""
The figures of the vocabulary page and the data-model page.

Each function returns a ``Diagram`` (``py/site_diagram.py``). The overview of the
vocabulary is read from the vocabulary graph: the rows of a card are the
properties the graph declares for the class, and the counts on the arrows are
counted. The three figures of the data-model page show one example, the one the
snippets of the page use, and name only terms that exist; a test checks both.

All text is English, a figure carries no header or footer text, and every label
on an arrow is a property of OWL, RDF(S), OWL-Time, PROV, AMT or of the
vocabulary itself.
"""

from __future__ import annotations

from rdflib import RDF, RDFS, Graph, URIRef
from rdflib.namespace import OWL

from site_diagram import Diagram

NS = "http://archaeology.link/ontology#"
TIME = "http://www.w3.org/2006/time#"
XSD = "http://www.w3.org/2001/XMLSchema#"

#: What the analysis writes about what it left out and about its settings; the
#: vocabulary does not give these properties a domain, the comments say whose they are.
DISCARDED_PROPS = ("discardedKind", "discardedReason")
SETTING_PROPS = ("settingName", "settingValue")
#: Order of the datatypes in the card of an event.
RANGE_ORDER = ("xsd:double", "xsd:boolean", "xsd:string")


def _local(iri) -> str:
    return str(iri)[len(NS):]


def _range_name(iri) -> str:
    return "xsd:" + str(iri)[len(XSD):] if str(iri).startswith(XSD) else ":" + _local(iri)


def event_rows(graph: Graph) -> tuple[tuple[str, str], ...]:
    """(property, datatype) of every data property of an event, by datatype and name."""
    event = URIRef(NS + "Alligator_Event")
    rows = []
    for prop in graph.subjects(RDFS.domain, event):
        if (prop, RDF.type, OWL.DatatypeProperty) in graph:
            for rng in graph.objects(prop, RDFS.range):
                rows.append((_range_name(rng), ":" + _local(prop)))
    rows.sort(key=lambda r: (RANGE_ORDER.index(r[0]) if r[0] in RANGE_ORDER else 99, r[1]))
    return tuple((name, rng) for rng, name in rows)


def pack(names: list[str], limit: int = 38) -> tuple[tuple[str, str], ...]:
    """Names joined into rows of at most ``limit`` characters."""
    rows: list[str] = []
    for name in names:
        if rows and len(rows[-1]) + 2 + len(name) <= limit:
            rows[-1] += ", " + name
        else:
            rows.append(name)
    return tuple((row, "") for row in rows)


def _level(node, y: float) -> tuple[str, float]:
    """The anchor at height ``y`` on the right side of a node, so that an arrow runs level."""
    return ("r", (y - node.y) / node.h)


def _level_left(node, y: float) -> tuple[str, float]:
    return ("l", (y - node.y) / node.h)


def overview(graph: Graph, where: dict[str, str], semi_file: str, ca_file: str) -> Diagram:
    """Classes of the vocabulary and the properties between them."""
    allen = sum(
        1 for s in graph.subjects(RDF.type, OWL.ObjectProperty) if str(s).startswith(TIME)
    )
    semi = len({
        s
        for kind in (OWL.ObjectProperty, OWL.SymmetricProperty)
        for s in graph.subjects(RDF.type, kind)
        if str(s).startswith(NS) and where.get(_local(s)) == semi_file
    })
    ca_names = sorted(
        _local(s)
        for s in graph.subjects(RDF.type, OWL.DatatypeProperty)
        if str(s).startswith(NS) and where.get(_local(s)) == ca_file
    )
    for name in DISCARDED_PROPS + SETTING_PROPS:
        ca_names.remove(name)  # a KeyError-like failure here means the vocabulary drifted from the figure

    d = Diagram(
        900, 760, "Classes of the Alligator vocabulary",
        "The class of an event with its data properties and the properties between two events, "
        "and the classes that record a correspondence analysis.",
    )
    d.node("interval", 40, 24, "time:Interval", "owl", w=340)
    event = d.node("event", 40, 128, ":Alligator_Event", "class", w=340, rows=event_rows(graph))
    d.node("other", 660, 190, ":Alligator_Event", "class", w=200, h=120)
    d.edge("event", "interval", "rdfs:subClassOf", a_at=("t", 0.5), b_at=("b", 0.5))
    other = d.nodes["other"]
    for y, label in (
        (222, f"time:intervalBefore, … ({allen})"),
        (250, f":olderThan, … ({semi})"),
        (278, ":nfenE, :nfsnE"),
    ):
        d.edge("event", "other", label, a_at=_level(event, y), b_at=_level_left(other, y))

    d.node("prov", 40, 440, "prov:Activity", "owl", w=340)
    ca = d.node("ca", 40, 544, ":CorrespondenceAnalysis", "class", w=340, rows=pack([f":{n}" for n in ca_names]))
    d.edge("ca", "prov", "rdfs:subClassOf", a_at=("t", 0.5), b_at=("b", 0.5))
    d.node("discarded", 660, 544, ":DiscardedItem", "class", w=200, rows=tuple((f":{n}", "") for n in DISCARDED_PROPS))
    d.node(
        "setting", 660, 660, "[ ] setting", "thing", w=200, h=64, sub=tuple(f":{n}" for n in SETTING_PROPS), shape="oval"
    )
    d.edge("ca", "discarded", ":discarded", a_at=_level(ca, 585), b_at=_level_left(d.nodes["discarded"], 585))
    d.edge("ca", "setting", ":setting", a_at=_level(ca, 692), b_at=_level_left(d.nodes["setting"], 692))
    return d


def run_flow() -> Diagram:
    """The files of a run: one AGT file in, two Turtle files out, the second read by AMT.engine."""
    d = Diagram(
        900, 440, "The files of a run",
        "An AGT file gives the Alligator file and the AMT file; both name the same events; AMT.engine reads the AMT file.",
    )
    d.node("agt", 30, 150, "AGT file", "real", w=190, h=64, sub=("events, dates, coordinates",))
    d.node("alligator", 300, 24, "Alligator file", "real", w=250, h=64, sub=("<name>.ttl", "what the events are"))
    d.node("events", 330, 160, "the same events: ae:…", "thing", w=190, h=48, shape="oval")
    d.node("amt", 300, 270, "AMT file", "real", w=250, h=64, sub=("<name>_amt.ttl", "statements with weight and source"))
    d.node("engine", 640, 270, "AMT.engine", "owl", w=210, h=64, sub=("reasoner and checks",))
    d.node("reasoned", 640, 366, "reasoned graph", "real", w=210, h=56, sub=("Turtle, Cypher, CSV",))
    d.edge("agt", "alligator", a_at=("r", 0.3), b_at=("l", 0.5), route="hvh", bend=260)
    d.edge("agt", "amt", a_at=("r", 0.7), b_at=("l", 0.5), route="hvh", bend=260)
    d.edge("alligator", "events", a_at=("b", 0.5), b_at=("t", 0.5), dashed=True)
    d.edge("amt", "events", a_at=("t", 0.5), b_at=("b", 0.5), dashed=True)
    d.edge("amt", "engine", a_at=("r", 0.5), b_at=("l", 0.5))
    d.edge("engine", "reasoned", a_at=("b", 0.5), b_at=("t", 0.5))
    return d


def event_pair() -> Diagram:
    """Two events of the Alligator file, their class and the relation between them."""
    d = Diagram(
        920, 420, "Two events in the Alligator file",
        "Each event is an Alligator_Event, which is a time:Interval; the file states the Allen relation between two of them.",
    )
    d.node("interval", 290, 20, "time:Interval", "owl", w=340)
    d.node("event", 290, 104, ":Alligator_Event", "class", w=340)
    d.edge("event", "interval", "rdfs:subClassOf", a_at=("t", 0.5), b_at=("b", 0.5))
    first = d.node(
        "first", 30, 230, "ae:eWCE2JZ2E", "thing", w=330,
        rows=(
            (":estimatedstart", "1.0"), (":estimatedend", "150.0"), (":cax", "-0.266"),
            (":startfixed", "true"), ("rdfs:label", "fruehkaiserzeitlich"),
        ),
    )
    second = d.node(
        "second", 560, 230, "ae:eQXCN5T3V", "thing", w=330,
        rows=(
            (":estimatedstart", "50.0"), (":estimatedend", "100.0"), (":cax", "…"),
            (":startfixed", "true"), ("rdfs:label", "2ndHalfFirstCentury"),
        ),
    )
    d.edge("first", "event", "rdf:type", a_at=("t", 0.5), b_at=("b", 0.2), route="vhv", bend=175)
    d.edge("second", "event", "rdf:type", a_at=("t", 0.5), b_at=("b", 0.8), route="vhv", bend=175)
    d.edge("first", "second", "time:intervalContains", a_at=_level(first, 282), b_at=_level_left(second, 282))
    d.edge("second", "first", "time:intervalDuring", a_at=_level_left(second, 336), b_at=("r", (336 - first.y) / first.h))
    return d


def statement() -> Diagram:
    """One relation of the AMT file: a statement with a subject, a role, an object, a weight, a type and a method."""
    d = Diagram(
        900, 520, "A statement in the AMT file",
        "A reified statement names two events and a role, and carries a weight, a type and a method.",
    )
    d.node("concept", 350, 24, "allen:Event", "term", w=200)
    d.node("subject", 90, 150, "ae:eWCE2JZ2E", "thing", w=200, h=48, shape="oval")
    d.node("role", 350, 150, "allen:di", "term", w=200)
    d.node("object", 610, 150, "ae:eQXCN5T3V", "thing", w=200, h=48, shape="oval")
    d.node("statement", 300, 285, "[ ] statement", "thing", w=300, h=56, sub=("a blank node",))
    d.node("weight", 90, 430, '"1.0"^^xsd:decimal', "literal", w=200)
    d.node("type", 350, 430, "fw:Certainty", "term", w=200)
    d.node("method", 610, 430, "alligator:GivenInFile", "term", w=200)
    d.edge("subject", "concept", "amt:instanceOf", a_at=("t", 0.5), b_at=("b", 0.12))
    d.edge("object", "concept", "amt:instanceOf", a_at=("t", 0.5), b_at=("b", 0.88))
    d.edge("statement", "subject", "rdf:subject", a_at=("t", 0.2), b_at=("b", 0.5))
    d.edge("statement", "role", "rdf:predicate", a_at=("t", 0.5), b_at=("b", 0.5))
    d.edge("statement", "object", "rdf:object", a_at=("t", 0.8), b_at=("b", 0.5))
    d.edge("statement", "weight", "amt:weight", a_at=("b", 0.2), b_at=("t", 0.5))
    d.edge("statement", "type", "fw:hasType", a_at=("b", 0.5), b_at=("t", 0.5))
    d.edge("statement", "method", "fw:hasMethod", a_at=("b", 0.8), b_at=("t", 0.5))
    return d


#: name of the file -> function; the data-model page builds them in this order.
MODEL_FIGURES = {
    "run-files": run_flow,
    "event-pair": event_pair,
    "amt-statement": statement,
}
