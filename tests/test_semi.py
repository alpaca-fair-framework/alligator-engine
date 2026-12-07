"""Steps S8b and S8c: the safe semi-interval relation, and where it is written.

Three groups. The first checks the derivation: every outcome of the four
endpoint comparisons gives one of Freksa's 29 relations, and the two datasets
give what the work plan measured. The second checks the check -- the estimated
Allen relation must lie inside the safe one. The third checks the outputs and
the vocabulary that declares their properties.
"""

from __future__ import annotations

import itertools
import json
import re
from pathlib import Path

import pytest
from alligator import freksa
from alligator.core import calculate
from alligator.model import Event
from alligator.outputs import amt as amt_module
from alligator.outputs import cypher as cypher_module
from alligator.outputs import graph as graph_module
from alligator.outputs import matrix as matrix_module
from alligator.outputs import rdf as rdf_module
from alligator.vocab import build_freksa as bf
from rdflib import RDF, RDFS, Graph, Namespace
from rdflib.namespace import OWL

ROOT = Path(__file__).resolve().parent.parent
ALLIGATOR = Namespace("http://archaeology.link/ontology#")
AMT = Namespace("http://academic-meta-tool.xyz/vocab#")


def event(name: str, start, end, *, floating=9999.0) -> Event:
    """An event with the ends the file gives; `None` is a floating end."""
    a = floating if start is None else float(start)
    b = floating if end is None else float(end)
    return Event(
        id=name, name=name, x=0.0, y=0.0, z=0.0, a=a, b=b, flag="", start_fixed=start is not None,
        end_fixed=end is not None, row=None, a_given=a, b_given=b,
    )  # fmt: skip


# --------------------------------------------------------------------------
# the derivation
# --------------------------------------------------------------------------
def test_every_outcome_of_the_four_comparisons_is_one_of_the_29():
    """No consistent combination of known comparisons falls between two relations."""
    signature, named = freksa._tables()
    empty = bad = 0
    for mask in range(16):
        chosen = [pair for index, pair in enumerate(freksa.COMPARISONS) if mask >> index & 1]
        for outcomes in itertools.product((-1, 0, 1), repeat=len(chosen)):
            candidates = freksa.possible(dict(zip(chosen, outcomes, strict=True)))
            if not candidates:
                empty += 1
            elif candidates not in named:
                bad += 1
    assert bad == 0
    assert empty == 160  # the inconsistent ones: x0 < y0 and y0 < x1 and ... cannot all hold
    assert len(signature) == 13


def test_nothing_known_is_the_question_mark():
    assert freksa.name_of(freksa.possible({})) == "q"


def test_all_four_known_is_the_allen_relation():
    one, other = event("x", 0, 10), event("y", 5, 20)
    assert freksa.safe_role(one, other) == "o"
    assert freksa.safe_role(other, one) == "oi"
    assert freksa.written_role(one, other) is None  # a fine relation is not written


def test_a_known_start_against_a_fixed_interval_says_older_or_younger_contemporary():
    """The case `NoordzeeKust` shows: 120 to unknown against a fixed interval."""
    other = event("y", 150, 200)
    assert freksa.safe_role(event("x", 100, None), other) == "ol"
    assert freksa.safe_role(event("x", 160, None), other) == "yc"
    assert freksa.safe_role(event("x", 100, None), event("y", 90, 200)) == "yc"
    assert freksa.safe_role(event("x", None, 150), event("y", 100, 200)) == "bc"


def test_a_floating_end_that_the_start_decides_anyway():
    """x starts after y ends, so whatever x's end is, x comes after y."""
    assert freksa.safe_role(event("x", 300, None), event("y", 100, 200)) == "a"
    assert freksa.safe_role(event("x", None, 50), event("y", 100, 200)) == "b"


def test_a_point_has_no_relation_and_nothing_is_written_for_it():
    point, other = event("p", 69, 69), event("y", 50, 100)
    assert freksa.safe_role(point, other) is None
    assert freksa.safe_role(other, point) is None
    assert freksa.written_role(point, other) is None


def test_the_properties_are_the_15_neighbourhoods_and_nothing_else():
    assert set(freksa.PROPERTY_OF_ROLE) == set(bf.ROLE_ORDER) - set(bf.FINE) - {"q", "pr", "sd"}
    assert len(freksa.PROPERTY_OF_ROLE) == 15
    assert set(freksa.CYPHER_OF_ROLE.values()) >= {"OLDER_CONTEMPORARY_OF", "TAIL_TO_TAIL_WITH"}


# --------------------------------------------------------------------------
# the datasets
# --------------------------------------------------------------------------
def pairs(result):
    return [(o, t) for o in result.events for t in result.events if o is not t]


def test_potterlimes_gets_the_relations_the_work_plan_measured(potterlimes):
    roles = [freksa.safe_role(o, t) for o, t in pairs(potterlimes)]
    assert roles.count("q") == 14  # HadriansWall, floating at both ends
    assert roles.count("oc") + roles.count("yc") == 8  # NoordzeeKust, 120 to unknown
    assert sum(len(row) for row in potterlimes.semi.values()) == 8
    noordzee = potterlimes.by_name("NoordzeeKust").id
    assert len(potterlimes.semi[noordzee]) == 4


def test_romanempire_has_nothing_to_add(romanempire):
    """Four points among twelve, and no half-dated event: the safe relation never says more."""
    assert not any(romanempire.semi.values())
    roles = [freksa.safe_role(o, t) for o, t in pairs(romanempire)]
    assert roles.count(None) == 76  # every ordered pair with a point in it
    assert roles.count("q") == 14  # DomitianConsulate2, floating at both ends


def test_no_estimate_contradicts_the_safe_relation_in_either_dataset(romanempire, potterlimes):
    """The first test the neighbourhood heuristic ever had, and it passes twice."""
    for result in (romanempire, potterlimes):
        assert not [w for w in result.warnings if "safe relation" in w]
        for one, other in pairs(result):
            sign = result.relation(one.id, other.id)
            if sign is not None:
                assert not freksa.contradicts(one, other, sign)


def test_an_estimate_outside_the_safe_relation_is_reported():
    """`x` is known to start after `y` has ended; claiming `before` is a contradiction."""
    one, other = event("x", 300, None), event("y", 100, 200)
    assert freksa.contradicts(one, other, "<")
    assert not freksa.contradicts(one, other, ">")


def test_the_calculation_warns_about_such_a_contradiction(potterlimes, monkeypatch):
    """Force one: if the dating ever disagreed with the data, the run says so."""
    from alligator import core

    monkeypatch.setattr(core.freksa, "contradicts", lambda *args: True)
    from alligator.agt import read

    result = calculate(read(ROOT / "data" / "potterlimes" / "potterlimes.agt"))
    assert any("safe relation" in message for message in result.warnings)
    with pytest.raises(core.AlligatorError, match="safe relation"):
        calculate(read(ROOT / "data" / "potterlimes" / "potterlimes.agt"), strict=True)


# --------------------------------------------------------------------------
# the vocabulary
# --------------------------------------------------------------------------
@pytest.fixture(scope="module")
def vocabulary():
    graph = Graph()
    graph.parse(ROOT / "py" / "alligator" / "vocab" / "semi_intervals.ttl", format="turtle")
    return graph


def test_the_vocabulary_declares_the_15_properties(vocabulary):
    declared = {str(s) for s in vocabulary.subjects(RDF.type, OWL.ObjectProperty)}
    assert declared == {str(ALLIGATOR[name]) for name in freksa.PROPERTY_OF_ROLE.values()}
    assert not list(vocabulary.subjects(RDF.type, OWL.Ontology)), "a fragment, not a fourth ontology"


def test_every_property_has_an_inverse_or_is_symmetric(vocabulary):
    for name in freksa.PROPERTY_OF_ROLE.values():
        term = ALLIGATOR[name]
        symmetric = (term, RDF.type, OWL.SymmetricProperty) in vocabulary
        inverse = vocabulary.value(term, OWL.inverseOf)
        assert symmetric != (inverse is not None), name
        if inverse is not None:
            assert vocabulary.value(inverse, OWL.inverseOf) == term


def test_the_subproperty_chain_follows_the_lattice(vocabulary):
    for role, name in freksa.PROPERTY_OF_ROLE.items():
        supers = {
            str(o).rsplit("#", 1)[-1] for o in vocabulary.objects(ALLIGATOR[name], RDFS.subPropertyOf)
        }
        expected = {
            freksa.PROPERTY_OF_ROLE[sup]
            for sub, sup in bf.derive().subsumptions
            if sub == role and sup in freksa.PROPERTY_OF_ROLE
        }
        assert supers == expected, name


def test_the_names_are_new_to_lado_and_tiger():
    """Checked against `lado.ttl`, `TiGeR.ttl` and TiGeR's data on 2026-12-07."""
    existing = Graph().parse(ROOT / "py" / "alligator" / "vocab" / "alligator.ttl", format="turtle")
    for name in freksa.PROPERTY_OF_ROLE.values():
        assert (ALLIGATOR[name], None, None) not in existing, name


# --------------------------------------------------------------------------
# the outputs
# --------------------------------------------------------------------------
def test_the_alligator_turtle_writes_the_properties(potterlimes):
    graph = Graph().parse(data=rdf_module.rdf(potterlimes), format="turtle")
    written = {
        (str(s), str(p).rsplit("#", 1)[-1], str(o))
        for s, p, o in graph
        if str(p).rsplit("#", 1)[-1] in freksa.PROPERTY_OF_ROLE.values()
    }
    assert len(written) == 8
    assert {p for _, p, _ in written} == {"olderContemporaryOf", "youngerContemporaryOf"}


def test_the_amt_turtle_writes_statements_and_the_layer(potterlimes):
    text = amt_module.amt(potterlimes)
    graph = Graph().parse(data=text, format="turtle")
    semi = [
        n
        for n in graph.subjects(RDF.subject, None)
        if str(graph.value(n, RDF.predicate)).rsplit("#", 1)[-1] in freksa.PROPERTY_OF_ROLE
    ]
    assert len(semi) == 8
    assert {str(graph.value(n, AMT.weight)) for n in semi} == {"0.99"}
    kinds = {}
    for _, _, o in graph.triples((None, RDF.type, None)):
        kinds[str(o).rsplit("#", 1)[-1]] = kinds.get(str(o).rsplit("#", 1)[-1], 0) + 1
    assert kinds["RoleChainAxiom"] == 127 + 714
    assert kinds["DisjointAxiom"] == 6 + 225
    assert kinds["SubsumptionAxiom"] == 52
    assert kinds["InverseAxiom"] == 31
    assert kinds["SelfDisjointAxiom"] == 24


def test_the_layer_adds_no_chain_the_block_has_already():
    layer = amt_module.semi_layer()
    block = {m.groups()[1:] for m in amt_module._CHAIN.finditer(amt_module.axioms())}
    fresh = {m.groups()[1:] for m in amt_module._CHAIN.finditer(layer)}
    assert not block & fresh
    assert len(block) == 127 and len(fresh) == 714
    assert block | fresh == {(a, b, c) for a, b, c in bf.derive().chains}


def test_block_and_layer_together_are_what_freksa_derives():
    """The Allen block plus the layer carry every axiom of `freksa_axioms.ttl`."""
    model = bf.derive()
    text = amt_module.axioms() + amt_module.semi_layer()
    graph = Graph().parse(data="@prefix allen: <http://archaeology.link/ontology/allen#> .\n"
                          "@prefix amt: <http://academic-meta-tool.xyz/vocab#> .\n"
                          "@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .\n"
                          "@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .\n" + text,
                          format="turtle")  # fmt: skip
    inverse = {
        (str(graph.value(a, AMT.antecedent)).rsplit("#", 1)[-1], str(graph.value(a, AMT.inverse)).rsplit("#", 1)[-1])
        for a in graph.subjects(RDF.type, AMT.InverseAxiom)
    }
    assert inverse == set(model.inverse.items())
    disjoint = {
        frozenset((str(graph.value(a, AMT.role1)).rsplit("#", 1)[-1], str(graph.value(a, AMT.role2)).rsplit("#", 1)[-1]))
        for a in graph.subjects(RDF.type, AMT.DisjointAxiom)
    }
    assert {frozenset(p) for p in model.disjoint} <= disjoint


def test_the_graph_marks_the_semi_edges_and_leaves_the_allen_ones_alone(potterlimes):
    edges = graph_module.edges(potterlimes)
    allen_edges = [e for e in edges if "kind" not in e]
    semi_edges = [e for e in edges if e.get("kind") == "semi"]
    assert len(allen_edges) == 56 and len(semi_edges) == 8
    assert all(set(e) == {"from", "to", "label"} for e in allen_edges)
    assert {e["label"] for e in semi_edges} == {"oc", "yc"}


def test_the_cypher_gets_one_relationship_per_semi_edge(potterlimes):
    lines = cypher_module.statements(potterlimes)
    names = set(freksa.CYPHER_OF_ROLE.values())
    semi = [line for line in lines if re.search(r"\[:(\w+)\]", line) and re.search(r"\[:(\w+)\]", line).group(1) in names]
    assert len(semi) == 8
    assert lines[-1].startswith("RETURN "), "the RETURN stays last"
    assert lines.index(semi[0]) > max(i for i, line in enumerate(lines) if "[:BEFORE]" in line or "[:AFTER]" in line)


def test_the_semi_matrix_has_the_shape_of_the_allen_matrix(potterlimes):
    semi, allen = matrix_module.semi(potterlimes), matrix_module.allen(potterlimes)
    assert [len(r) for r in semi] == [len(r) for r in allen]
    assert semi[0] == allen[0]
    assert sum(1 for r in semi[1:] for c in r[1:] if c) == 8
    assert all(semi[i][i] == "" for i in range(1, len(semi)))


def test_the_written_files_are_lf_and_the_json_parses(potterlimes, tmp_path):
    for path in matrix_module.write(potterlimes, tmp_path, "p"):
        raw = path.read_bytes()
        assert b"\r" not in raw
        if path.suffix == ".json":
            json.loads(raw)
