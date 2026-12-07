"""The information page on Allen and Freksa (`docs/freksa/`) and what it computes.

The page draws its figures and computes its numbers from the same functions that
write `freksa_axioms.ttl`; these tests say that the drawings show what they are
labelled with, that the lattice and the counts are the paper's, that the examples
come out as in the paper, that every link of the page leads somewhere, and that
the labels of the figures sit where the repository's rules put them.
"""

from __future__ import annotations

import ast
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "py"))

import site_freksa as sf  # noqa: E402

DOCS = ROOT / "docs"
VOID = {"meta", "link", "img", "br", "hr", "input", "line", "path", "rect", "circle", "text-anchor"}


@pytest.fixture(scope="module")
def model():
    return sf.bf.derive()


@pytest.fixture(scope="module")
def links():
    return sf.neighbours()


@pytest.fixture(scope="module")
def page():
    return (DOCS / "freksa" / "index.html").read_text(encoding="utf-8")


def test_every_drawing_shows_the_relation_it_is_labelled_with():
    assert sf.drawing_is_right()


def test_the_lattice_has_the_sixteen_links_of_the_paper(links):
    assert len(links) == 16
    assert {role for link in links for role in link} == set(sf.ORDER)
    # `=` has four neighbours, the four relations that differ from it in one endpoint
    assert {next(iter(link - {"e"})) for link in links if "e" in link} == {"s", "si", "f", "fi"}
    assert sf.NODES.keys() == set(sf.ORDER)


def test_there_are_808_neighbourhoods_among_the_8191_sets(links):
    # Freksa (1992), p. 30
    assert sf.neighbourhood_count(links) == 808


def test_the_29_and_the_two_input_only_relations_are_neighbourhoods(model, links):
    for role in sf.FIGURE_7:
        assert sf.connected(model.sets[role], links), role
    assert not sf.connected(frozenset({"b", "a"}), links)  # time:intervalDisjoint
    assert sf.connected(frozenset({"b", "m", "o"}), links)
    assert not sf.connected(frozenset({"b", "o"}), links)  # the paper's example


def test_the_examples_come_out_as_in_the_paper(model):
    # Figure 10 and Figure 17
    assert sf.name_of(model, sf.compose(model, "oc", "hh")) == "oc"
    assert sf.name_of(model, sf.compose(model, "m", "yc")) == "bc"
    assert {sf.name_of(model, sf.compose(model, a, b)) for a, b in sf.EXAMPLES} <= set(sf.FIGURE_7)


def test_the_owl_time_rows_say_what_the_specification_says(model, links):
    sets = {model.sets[r] for r in sf.FIGURE_7 if r not in sf.bf.INPUT_ONLY}
    rows = dict(sf.OWL_TIME)
    assert sf.connected(frozenset(rows["time:intervalIn"]), links)
    assert frozenset(rows["time:intervalIn"]) not in sets
    assert "e" not in rows["time:intervalIn"]  # the specification excludes `equals`
    assert not sf.connected(frozenset(rows["time:intervalDisjoint"]), links)
    assert "m" not in rows["time:intervalDisjoint"]


def test_the_chips_of_a_figure_sit_on_the_middle_of_their_arrow():
    figure = sf.figure_semi()
    arrows = [(float(a), float(b)) for a, b in re.findall(r'class="arrow" x1="([\d.]+)" y1="[\d.]+" x2="([\d.]+)"', figure)]
    chips = [float(x) + float(w) / 2 for x, w in re.findall(r'<rect x="([\d.]+)" y="[\d.]+" width="([\d.]+)" height="22"', figure)]
    assert len(arrows) == len(chips) == 2
    for (start, end), centre in zip(arrows, chips):
        assert centre == pytest.approx((start + end) / 2, abs=0.1)
    assert "#fbbf24" in figure


def test_the_figures_carry_no_header_or_footer_text():
    # figures hold only their labels: every text element is a symbol, a code or a number
    for figure in (sf.figure_semi(), sf.figure_lattice(), sf.figure_compaction()):
        for text in re.findall(r"<text[^>]*>([^<]*)</text>", figure):
            assert len(text) <= 14, text


class _Balance(HTMLParser):
    def __init__(self):
        super().__init__()
        self.stack, self.problems = [], []

    def handle_starttag(self, tag, attrs):
        if tag not in VOID:
            self.stack.append(tag)

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if not self.stack or self.stack[-1] != tag:
            self.problems.append((tag, self.stack[-3:]))
        else:
            self.stack.pop()


def test_the_page_is_well_formed(page):
    parser = _Balance()
    parser.feed(page)
    assert parser.problems == []
    assert parser.stack == []


def test_every_link_to_the_vocabulary_page_leads_to_a_term(page):
    vocab = (DOCS / "vocab" / "index.html").read_text(encoding="utf-8")
    anchors = set(re.findall(r'href="\.\./vocab/#([^"]+)"', page))
    assert {"allen-q", "olderThan"} <= anchors
    for anchor in anchors:
        assert f'id="{anchor}"' in vocab, anchor


def test_the_page_is_in_the_navigation_of_every_page():
    for name in ("index.html", "format.html", "method-test.html", "vocab/index.html", "ontology/index.html", "freksa/index.html"):
        assert 'href="' + ("../" if "/" in name else "") + 'freksa/"' in (DOCS / name).read_text(encoding="utf-8"), name


def test_the_page_names_the_numbers_it_computes(page):
    assert "<strong>808</strong>" in page
    assert "16 links" in page or "The 16 links" in page
    assert "<strong>82</strong>" in page


def _python_files():
    return sorted(p for p in (ROOT / "py").rglob("*.py") if "__pycache__" not in p.parts)


@pytest.mark.parametrize("path", _python_files(), ids=lambda p: str(p.relative_to(ROOT)))
def test_no_f_string_has_a_backslash_in_an_expression(path):
    """requires-python is 3.10, where that is a SyntaxError (it is not from 3.12 on); PRIMER S4l."""
    source = path.read_text(encoding="utf-8")
    offenders = [
        node.lineno
        for tree_node in ast.walk(ast.parse(source))
        if isinstance(tree_node, ast.JoinedStr)
        for node in ast.walk(tree_node)
        if isinstance(node, ast.FormattedValue) and "\\" in (ast.get_source_segment(source, node.value) or "")
    ]
    assert offenders == [], f"{path.name}: line {offenders}"
