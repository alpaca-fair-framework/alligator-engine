"""The figures of the vocabulary and data-model pages, the Triceratops Edition page and the changelog.

The figures come from `py/site_figures.py` with the builder of `py/site_diagram.py`.
These tests say that nothing in a figure lies on top of anything else, that every
term a figure names exists, that the counts on the arrows are counted, that the
Triceratops Edition is still what leiza-rse/alligator published and is still part
of the current edition, and that every link of the new pages leads to a file.
"""

from __future__ import annotations

import re
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path

import pytest
from rdflib import RDF, RDFS, Graph, URIRef
from rdflib.compare import isomorphic
from rdflib.namespace import OWL

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "py"))

import site_diagram as sd  # noqa: E402
import site_figures as sf  # noqa: E402
import site_vocab as sv  # noqa: E402

DOCS = ROOT / "docs"
AMT = "http://academic-meta-tool.xyz/vocab#"
FW = "http://w3id.org/fw_ontology/"
#: prefixes whose terms a label on an arrow may use, and where they are declared
EXTERNAL = {"rdf:", "rdfs:", "amt:", "fw:"}


@pytest.fixture(scope="module")
def graph():
    return sv.vocabulary()


@pytest.fixture(scope="module")
def figures(graph):
    found = {"overview": sf.overview(graph, sv.origin(), sv.SEMI, sv.CA)}
    found.update({name: build() for name, build in sf.MODEL_FIGURES.items()})
    return found


# --------------------------------------------------------------------------
# the drawings
# --------------------------------------------------------------------------
def test_nothing_in_a_figure_overlaps_or_leaves_the_picture(figures):
    for name, diagram in figures.items():
        assert diagram.problems() == [], name


def test_every_figure_is_well_formed_svg_with_its_own_white_ground(figures):
    for name, diagram in figures.items():
        root = ET.fromstring(diagram.svg())
        assert root.tag.endswith("svg"), name
        assert root.get("viewBox") == f"0 0 {sd.num(diagram.width)} {sd.num(diagram.height)}"
        assert root.get("width") and root.get("height"), name
        ground = [e for e in root if e.tag.endswith("rect")][0]
        assert ground.get("fill") == "#ffffff", name


def test_every_chip_is_centred_on_the_middle_of_its_arrow(figures):
    for name, diagram in figures.items():
        for edge in diagram.edges:
            if not edge.chip:
                continue
            x0, y0, x1, y1 = edge.chip
            cx, cy = sd._middle(edge.points)
            assert (x0 + x1) / 2 == pytest.approx(cx), (name, edge.label)
            assert (y0 + y1) / 2 == pytest.approx(cy), (name, edge.label)


def test_a_chip_is_wide_enough_for_its_text(figures):
    for diagram in figures.values():
        for edge in diagram.edges:
            if edge.chip:
                assert edge.chip[2] - edge.chip[0] >= sd.text_width(edge.label) + 16, edge.label


def test_figures_have_no_header_or_footer_text(figures):
    """Every <text> sits inside the picture's boxes and chips; the title is an element, not drawn text."""
    for name, diagram in figures.items():
        ys = [float(m) for m in re.findall(r'<text x="[\d.]+" y="([\d.]+)"', diagram.svg())]
        assert min(ys) > 15 and max(ys) < diagram.height - 10, name


def test_the_figures_are_deterministic(graph):
    again = sf.overview(graph, sv.origin(), sv.SEMI, sv.CA).svg()
    assert again == sf.overview(sv.vocabulary(), sv.origin(), sv.SEMI, sv.CA).svg()


# --------------------------------------------------------------------------
# what a figure names exists
# --------------------------------------------------------------------------
def _names(diagram):
    """Every term in the text of a figure: labels of arrows, headers and rows."""
    terms = set()
    for edge in diagram.edges:
        label = re.sub(r"(,\s*…)?\s*\(\d+\)$", "", edge.label)
        terms.update(t.strip() for t in label.split(",") if t.strip())
    for node in diagram.nodes.values():
        terms.add(node.text)
        terms.update(name for left, _ in node.rows for name in left.split(", "))
        terms.update(node.sub)
    return terms


def test_every_term_in_the_overview_is_in_the_vocabulary(graph, figures):
    known = {sv._curie(str(s)) for s in set(graph.subjects()) if isinstance(s, URIRef)}
    declared = {t for row in figures["overview"].nodes.values() for t in [row.text]}
    for term in _names(figures["overview"]):
        if term.startswith((":", "time:", "prov:", "xsd:", "rdfs:")):
            assert term in known or term in {"xsd:double", "xsd:boolean", "xsd:string", "prov:Activity", "rdfs:subClassOf"}, term
        else:
            assert term in {"[ ] setting"} | declared, term
    for row in figures["overview"].nodes["ca"].rows:
        for name in row[0].split(", "):
            assert sv.NS + name[1:] in {str(s) for s in graph.subjects()}, name


def test_the_counts_on_the_overview_are_counted(graph, figures):
    labels = {e.label for e in figures["overview"].edges}
    allen = sum(1 for s in graph.subjects(RDF.type, OWL.ObjectProperty) if str(s).startswith(sv.TIME))
    where = sv.origin()
    semi = len({
        s for k in (OWL.ObjectProperty, OWL.SymmetricProperty) for s in graph.subjects(RDF.type, k)
        if str(s).startswith(sv.NS) and where.get(sv._local(str(s))) == sv.SEMI
    })
    assert f"time:intervalBefore, … ({allen})" in labels and allen == 13
    assert f":olderThan, … ({semi})" in labels and semi == 15


def test_the_card_of_an_event_lists_every_data_property_of_the_core_file(graph, figures):
    core = sv._parse(sv.CORE)
    expected = {
        sv.NS + left[1:]
        for left, _ in figures["overview"].nodes["event"].rows
    }
    declared = {
        str(s) for s in core.subjects(RDFS.domain, URIRef(sv.NS + "Alligator_Event"))
        if (s, RDF.type, OWL.DatatypeProperty) in core
    }
    assert expected == declared and len(expected) == 10


def test_the_example_of_the_data_model_is_the_example_of_the_page(graph):
    """The events, relation and statement of the figures are the ones of the snippets (and so of a run)."""
    text = "\n".join(sv.SNIPPETS.values())
    for iri in ("eWCE2JZ2E", "eQXCN5T3V"):
        assert f"ae:{iri}" in text
    for term in ("time:intervalContains", "time:intervalDuring"):
        assert (URIRef(sv.TIME + term[5:]), RDF.type, OWL.ObjectProperty) in graph
    assert "allen:di" in text and "allen:Event" in text and "alligator:GivenInFile" in text


def test_every_label_on_the_model_figures_is_a_real_property(graph, figures):
    roles = sv.allen_roles()
    for name in sf.MODEL_FIGURES:
        for edge in figures[name].edges:
            label = edge.label
            if not label:
                continue
            if label.startswith("time:"):
                assert (URIRef(sv.TIME + label[5:]), RDF.type, OWL.ObjectProperty) in graph, label
            elif label.startswith(("rdf:", "rdfs:", "amt:", "fw:")):
                assert label.split(":")[0] + ":" in EXTERNAL
            else:
                raise AssertionError(label)
    assert any(roles.subjects(RDF.type, URIRef(AMT + "Role"))) and URIRef(sv.ALLEN + "di") in set(roles.subjects())


# --------------------------------------------------------------------------
# the Triceratops Edition and the changelog
# --------------------------------------------------------------------------
def test_the_triceratops_file_is_the_core_file_as_published():
    text = (DOCS / "vocab" / "triceratops" / "alligator.ttl").read_text(encoding="utf-8").replace("\r\n", "\n")
    assert text == (sv.VOCAB_DIR / sv.CORE).read_text(encoding="utf-8").replace("\r\n", "\n")
    assert 'owl:versionInfo "Triceratops Edition"@en' in text


@pytest.mark.parametrize(("name", "fmt"), [("rdf", "xml"), ("jsonld", "json-ld")])
def test_the_other_serialisations_of_the_triceratops_edition_hold_the_same_graph(name, fmt):
    published = Graph().parse(DOCS / "vocab" / "triceratops" / f"alligator.{name}", format=fmt)
    assert isomorphic(published, sv.triceratops())


def test_every_triple_of_the_triceratops_edition_is_in_the_current_one_except_its_header(graph):
    old = sv.triceratops()
    for subject, predicate, obj in old:
        if subject == sv.ONTOLOGY_IRI:
            continue
        assert (subject, predicate, obj) in graph, (subject, predicate, obj)


def test_the_current_header_names_the_new_edition_and_points_to_the_old_one(graph):
    versions = [str(o) for o in graph.objects(sv.ONTOLOGY_IRI, OWL.versionInfo)]
    assert versions == [sv.EDITION] and sv.EDITION != sv.PRIOR
    assert str(next(graph.objects(sv.ONTOLOGY_IRI, OWL.priorVersion))).endswith("vocab/triceratops/alligator.ttl")
    assert (DOCS / "vocab" / "triceratops" / "alligator.ttl").exists()


def test_the_old_edition_page_carries_no_mark_of_the_new_one():
    html = (DOCS / "vocab" / "triceratops" / "index.html").read_text(encoding="utf-8")
    assert "added in alligator-engine" not in html
    assert "Triceratops Edition" in html and 'href="../#changelog"' in html
    for name in ("CorrespondenceAnalysis", "olderThan", "DiscardedItem"):
        assert f'id="{name}"' not in html
    assert 'id="Alligator_Event"' in html


def test_the_changelog_counts_the_terms_of_the_files(graph):
    html = (DOCS / "vocab" / "index.html").read_text(encoding="utf-8")
    where = sv.origin()
    core = sum(1 for f in where.values() if f == sv.CORE)
    assert 'id="changelog"' in html and f"<td>{len(where)}: the earlier {core} and {len(where) - core} added</td>" in html
    assert sv.EDITION in html and 'href="triceratops/"' in html


# --------------------------------------------------------------------------
# the pages
# --------------------------------------------------------------------------
class _Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.found: list[str] = []

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key in ("href", "src") and value:
                self.found.append(value)


@pytest.mark.parametrize("page", ["vocab/index.html", "vocab/triceratops/index.html", "ontology/index.html"])
def test_every_relative_link_of_the_page_leads_to_a_file(page):
    path = DOCS / page
    links = _Links()
    links.feed(path.read_text(encoding="utf-8"))
    assert links.found
    for link in links.found:
        if link.startswith(("http:", "https:", "#", "mailto:", "data:")):
            continue
        target = (path.parent / link.split("#")[0]).resolve()
        assert target.exists(), f"{page}: {link}"


@pytest.mark.parametrize(
    ("page", "names"),
    [
        ("vocab/index.html", ["alligator-overview"]),
        ("ontology/index.html", ["run-files", "event-pair", "amt-statement"]),
    ],
)
def test_a_figure_is_inline_has_an_svg_file_and_a_png_button(page, names):
    html = (DOCS / page).read_text(encoding="utf-8")
    for name in names:
        assert f'<figure class="fig" data-file="{name}">' in html
        assert f'href="{name}.svg" download' in html and f'data-png="{name}"' in html
        svg = (DOCS / page).parent / f"{name}.svg"
        assert svg.exists() and svg.read_text(encoding="utf-8").rstrip() in html


def test_the_png_script_is_part_of_every_page_and_exists():
    assert (DOCS / "assets" / "figures.js").exists()
    for page in ("vocab/index.html", "vocab/triceratops/index.html", "ontology/index.html", "freksa/index.html"):
        html = (DOCS / page).read_text(encoding="utf-8")
        assert "assets/figures.js" in html and "<script" in html
