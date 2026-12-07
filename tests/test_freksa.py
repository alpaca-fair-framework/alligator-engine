"""Step S8a: Freksa's semi-interval relations as an AMT vocabulary.

Three groups. The first checks the derivation against the paper: Figure 7's two
columns must agree, and the counts the paper and the work plan state must come
out. The second checks the generated file against the derivation and against the
Allen block it is meant to sit next to. The third runs the file through
AMT.engine, which is the acceptance criterion of the step: SHACL shapes,
consistency check, and the engine's own subsumption closure against ours.
"""

from __future__ import annotations

import importlib.util
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

import pytest
from rdflib import RDF, RDFS, Graph, Namespace

ROOT = Path(__file__).resolve().parent.parent
VOCAB = ROOT / "py" / "alligator" / "vocab"
sys.path.insert(0, str(VOCAB))

import build_freksa as bf  # noqa: E402

AMT = Namespace("http://academic-meta-tool.xyz/vocab#")
ALLEN = Namespace("http://archaeology.link/ontology/allen#")
ENGINE_INSTALLED = importlib.util.find_spec("amt") is not None
needs_engine = pytest.mark.skipif(
    not ENGINE_INSTALLED, reason='AMT.engine is optional: pip install -e ".[amt]"'
)


@pytest.fixture(scope="module")
def model():
    return bf.derive()


@pytest.fixture(scope="module")
def freksa_graph():
    graph = Graph()
    graph.parse(VOCAB / "freksa_axioms.ttl", format="turtle")
    return graph


def local(term) -> str:
    return str(term).rsplit("#", 1)[-1]


# ---------------------------------------------------------------------------
# The derivation
# ---------------------------------------------------------------------------
def test_figure_7_has_the_eighteen_rows():
    assert [row[0] for row in bf.FIGURE_7] == [
        "?", "ol", "hh", "yo", "sb", "tt", "sv", "pr", "bd", "ct",
        "db", "sd", "ob", "oc", "sc", "bc", "yc", "ys",
    ]  # fmt: skip


@pytest.mark.parametrize("row", bf.FIGURE_7, ids=lambda row: row[0])
def test_both_columns_of_figure_7_describe_the_same_set(row):
    """The check that makes typing the table safe: either column vouches for the other."""
    mnemonic, allen_column, constraints = row
    assert bf.relation_from_constraints(constraints) == bf.relation_from_allen_column(
        allen_column
    ), mnemonic


def test_a_typing_error_in_one_column_is_caught(monkeypatch):
    """What D-20 would have looked like here: a flipped symbol in the Allen column."""
    broken = tuple(
        (m, "< m o fi di si", c) if m == "ol" else (m, a, c) for m, a, c in bf.FIGURE_7
    )
    monkeypatch.setattr(bf, "FIGURE_7", broken)
    with pytest.raises(ValueError, match="Figure 7, ol"):
        bf.derive()


def test_a_constraint_reads_as_the_set_of_allen_relations_it_admits():
    assert bf.relation_from_constraints("x0 < y0") == {"b", "m", "o", "fi", "di"}
    assert bf.relation_from_constraints("x1 <= y0") == {"b", "m"}
    assert bf.relation_from_constraints("none") == set(bf.FINE)


def test_the_thirteen_allen_relations_are_all_realised():
    seen = {
        bf.allen(*x, *y)
        for x in bf._INTERVALS
        for y in bf._INTERVALS
    }
    assert seen == set(bf.FINE)


def test_allens_table_has_169_entries_and_97_are_unique():
    table = bf.allen_composition()
    assert len(table) == 169
    assert sum(1 for value in table.values() if len(value) == 1) == 97
    # the entries that are the full disjunction, which Freksa writes `?`
    full = frozenset(bf.FINE)
    assert sorted(k for k, v in table.items() if v == full) == [
        ("a", "b"), ("b", "a"), ("d", "di"),
    ]  # fmt: skip


def test_the_counts_the_paper_and_the_plan_state(model):
    assert model.counts == bf.EXPECTED
    assert len(model.chains) == 841
    assert len(model.sets) == 31


def test_the_29_are_closed_under_composition_and_pr_sd_never_result(model):
    system = {r for r in bf.ROLE_ORDER if r not in bf.INPUT_ONLY}
    assert {c for _, _, c in model.chains} <= system


def test_composition_of_the_29_is_associative(model):
    """Not stated in the paper, but a relation algebra must be; a wrong cell would show."""
    table = {(a, b): c for a, b, c in model.chains}
    system = [r for r in bf.ROLE_ORDER if r not in bf.INPUT_ONLY]
    for a in system:
        for b in system:
            for c in system:
                assert table[table[a, b], c] == table[a, table[b, c]], (a, b, c)


def test_the_self_inverse_roles(model):
    own = {r for r in bf.ROLE_ORDER if model.inverse[r] == r}
    assert own == {"q", "e", "hh", "tt", "ct"}


def test_inversion_is_an_involution(model):
    assert all(model.inverse[model.inverse[r]] == r for r in bf.ROLE_ORDER)


def test_only_roles_without_equals_may_be_self_disjoint(model):
    assert all("e" not in model.sets[r] for r in model.self_disjoint)
    assert {r for r in bf.ROLE_ORDER if "e" in model.sets[r]} == {
        "q", "e", "hh", "tt", "bd", "db", "ct",
    }  # fmt: skip


def test_the_covering_pairs_generate_every_subset_pair(model):
    """46 axioms suffice: their transitive closure is exactly the 137 pairs."""
    direct = defaultdict(set)
    for sub, sup in model.subsumptions[:46]:
        direct[sub].add(sup)
    closure = set()
    for role in direct:
        stack, seen = list(direct[role]), set()
        while stack:
            nxt = stack.pop()
            if nxt not in seen:
                seen.add(nxt)
                stack.extend(direct.get(nxt, ()))
        closure |= {(role, sup) for sup in seen}
    system = {r for r in bf.ROLE_ORDER if r not in bf.INPUT_ONLY}
    all_pairs = {
        (a, b) for a in system for b in system if model.sets[a] < model.sets[b]
    }
    assert closure == all_pairs and len(all_pairs) == 137


def test_the_chain_of_neighbourhoods_the_memo_names(model):
    """`< ⊂ ob ⊂ ol ⊂ bd ⊂ ?` -- the example in AMT.engine's subsumption module."""
    pairs = set(model.subsumptions)
    assert {("b", "ob"), ("ob", "ol"), ("ol", "bd"), ("bd", "q")} <= pairs


def test_pr_and_sd_get_their_own_subsumptions(model):
    extra = model.subsumptions[46:]
    assert extra == [
        ("b", "pr"), ("m", "pr"), ("pr", "ob"),
        ("a", "sd"), ("mi", "sd"), ("sd", "ys"),
    ]  # fmt: skip


# ---------------------------------------------------------------------------
# The file
# ---------------------------------------------------------------------------
def test_the_file_is_what_the_generator_writes():
    """Stale file or edited-by-hand file: either way this fails."""
    assert (VOCAB / "freksa_axioms.ttl").read_bytes() == bf.render(bf.derive()).encode("utf-8")


def test_the_generator_has_a_check_mode_that_agrees():
    result = subprocess.run(
        [sys.executable, str(VOCAB / "build_freksa.py"), "--check"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr


def test_the_file_is_lf_utf8_without_bom():
    raw = (VOCAB / "freksa_axioms.ttl").read_bytes()
    assert b"\r" not in raw and not raw.startswith(b"\xef\xbb\xbf")


def test_the_file_counts(freksa_graph):
    counted: dict[str, int] = defaultdict(int)
    for _, _, obj in freksa_graph.triples((None, RDF.type, None)):
        counted[local(obj)] += 1
    assert dict(counted) == {
        "Concept": 1,
        "Role": 31,
        "InverseAxiom": 31,
        "SelfDisjointAxiom": 24,
        "DisjointAxiom": 225,
        "SubsumptionAxiom": 52,
        "RoleChainAxiom": 841,
    }


def test_every_role_says_which_allen_relations_it_is(freksa_graph, model):
    for role in bf.ROLE_ORDER:
        comment = str(freksa_graph.value(ALLEN[role], RDFS.comment))
        assert comment == "Allen relations " + bf._set_text(role, model)


def test_shared_roles_are_identical_triples_to_the_allen_block(freksa_graph):
    """Both files loaded together must not give a role two labels or two ranges."""
    allen = Graph()
    allen.parse(VOCAB / "amt_allen_axioms.ttl", format="turtle")
    for predicate in (RDF.type, RDFS.label, RDFS.domain, RDFS.range):
        mine = {(s, o) for s, _, o in freksa_graph.triples((None, predicate, None))
                if str(s).startswith(str(ALLEN)) and local(s) in bf.ROLE_ORDER}
        theirs = {(s, o) for s, _, o in allen.triples((None, predicate, None))
                  if str(s).startswith(str(ALLEN)) and local(s) in bf.ROLE_ORDER}
        assert mine == theirs, predicate


def test_axiom_identifiers_never_collide_with_the_allen_block(freksa_graph):
    allen = Graph()
    allen.parse(VOCAB / "amt_allen_axioms.ttl", format="turtle")
    mine = {s for s, _, _ in freksa_graph.triples((None, RDF.type, None))
            if re.search(r"#F(IA|SDA|SUB|RCA)\d+$", str(s))}
    theirs = set(allen.subjects(RDF.type, None))
    assert mine and not mine & theirs


# ---------------------------------------------------------------------------
# The Allen block against the derivation
# ---------------------------------------------------------------------------
@pytest.fixture(scope="module")
def allen_graph():
    graph = Graph()
    graph.parse(VOCAB / "amt_allen_axioms.ttl", format="turtle")
    return graph


def test_every_chain_of_the_allen_block_is_what_freksa_derives(allen_graph, model):
    """127 of 127, since S8b. The computation vouches for the corrected table."""
    derived = {(a, b): c for a, b, c in model.chains}
    chains = [
        (local(g.value(s, AMT.antecedent1)), local(g.value(s, AMT.antecedent2)),
         local(g.value(s, AMT.consequent)))
        for g in (allen_graph,)
        for s in g.subjects(RDF.type, AMT.RoleChainAxiom)
    ]
    assert len(chains) == 127
    assert [c for c in chains if derived[c[0], c[1]] != c[2]] == []


def test_the_allen_block_carries_100_of_the_169_fine_compositions(allen_graph, model):
    """What it leaves out, stated so that a change to it is a decision.

    Of Allen's 169 entries 97 are unique and 3 are the full disjunction, which
    the block writes as `q`. It carries all 97 unique ones (the last, `fi o`,
    since D-23) and all 3 of the full ones; the 69 ambiguous entries are absent,
    which a formalism without disjunction cannot do otherwise.
    """
    table = bf.allen_composition()
    have = {
        (local(allen_graph.value(s, AMT.antecedent1)), local(allen_graph.value(s, AMT.antecedent2))):
        local(allen_graph.value(s, AMT.consequent))
        for s in allen_graph.subjects(RDF.type, AMT.RoleChainAxiom)
    }
    fine = {k: v for k, v in have.items() if k[0] in bf.FINE and k[1] in bf.FINE}
    assert len(fine) == 100
    assert sorted(k for k, v in fine.items() if v == "q") == [("a", "b"), ("b", "a"), ("d", "di")]
    assert [k for k, v in table.items() if len(v) == 1 and k not in fine] == []
    assert fine["fi", "o"] == "o"


def test_the_allen_block_declares_no_inverse_that_freksa_contradicts(allen_graph, model):
    """D-22: `hh` and `tt` were each other's inverse. They are their own."""
    for axiom in allen_graph.subjects(RDF.type, AMT.InverseAxiom):
        role = local(allen_graph.value(axiom, AMT.antecedent))
        inverse = local(allen_graph.value(axiom, AMT.inverse))
        assert model.inverse[role] == inverse, (role, inverse)


def test_the_allen_block_forbids_no_role_that_contains_equals(allen_graph, model):
    """D-19 and D-21: a role that contains `=` is reflexive and must not be self-disjoint."""
    for axiom in allen_graph.subjects(RDF.type, AMT.SelfDisjointAxiom):
        role = local(allen_graph.value(axiom, AMT.role))
        assert role in model.self_disjoint, role


# ---------------------------------------------------------------------------
# Through AMT.engine
# ---------------------------------------------------------------------------
def with_freksa_axioms(dataset: str) -> Graph:
    """The dataset's AMT graph with the Allen block swapped for the Freksa file."""
    graph = Graph()
    graph.parse(ROOT / "output" / dataset / f"{dataset}_amt.ttl", format="turtle")
    for axiom_type in (
        AMT.InverseAxiom, AMT.SelfDisjointAxiom, AMT.DisjointAxiom, AMT.RoleChainAxiom,
    ):
        for axiom in list(graph.subjects(RDF.type, axiom_type)):
            graph.remove((axiom, None, None))
    graph.parse(VOCAB / "freksa_axioms.ttl", format="turtle")
    return graph


@pytest.fixture(scope="module")
def engine_runs(tmp_path_factory):
    """Run the engine over both datasets with the Freksa vocabulary, both semantics."""
    if not ENGINE_INSTALLED:
        pytest.skip('AMT.engine is optional: pip install -e ".[amt]"')
    runs = {}
    for dataset in ("romanempire", "potterlimes"):
        directory = tmp_path_factory.mktemp(f"freksa-{dataset}")
        source = directory / f"{dataset}_freksa.ttl"
        with_freksa_axioms(dataset).serialize(destination=source, format="turtle")
        for label, extra in (("entailment", []), ("minimal", ["--minimal"])):
            out = directory / label
            completed = subprocess.run(
                [sys.executable, "-m", "amt.runner", str(source), "-o", str(out), *extra],
                capture_output=True,
                text=True,
                encoding="utf-8",
                check=False,
            )
            runs[dataset, label] = (completed, out, source.stem)
    return runs


@needs_engine
@pytest.mark.parametrize("dataset", ["romanempire", "potterlimes"])
def test_the_freksa_file_passes_the_shapes_and_the_consistency_check(engine_runs, dataset):
    """The acceptance criterion of S8a."""
    completed, _, _ = engine_runs[dataset, "entailment"]
    output = completed.stdout + completed.stderr
    assert completed.returncode == 0, output
    assert "Validation passed" in output
    assert "Consistency check passed" in output
    assert "violated" not in output


@needs_engine
@pytest.mark.parametrize("dataset", ["romanempire", "potterlimes"])
def test_minimal_suppresses_inferred_edges_and_never_an_asserted_one(engine_runs, dataset):
    """The two semantics on the same data (S6c: `--minimal` is passed through)."""
    import csv

    plain = engine_runs[dataset, "entailment"]
    minimal = engine_runs[dataset, "minimal"]
    assert minimal[0].returncode == 0, minimal[0].stdout + minimal[0].stderr

    def edges(run):
        _, out, stem = run
        with (out / f"{stem}.edges.csv").open(encoding="utf-8", newline="") as handle:
            return {
                (row["source_iri"], row["target_iri"], row["role_iri"]): row["inferred"]
                for row in csv.DictReader(handle)
            }

    full, reduced = edges(plain), edges(minimal)
    assert set(reduced) < set(full), "suppression had nothing to do"
    asserted = {key for key, inferred in full.items() if inferred == "false"}
    assert asserted <= set(reduced), "an asserted edge was suppressed"


@needs_engine
def test_the_engine_rebuilds_our_137_pairs_from_the_46(model):
    """The cross-test the plan names: their closure against our computation."""
    from amt.subsumption import transitive_superroles

    axioms = [
        {"type": "SubsumptionAxiom", "subRole": sub, "superRole": sup}
        for sub, sup in model.subsumptions
    ]
    closure = {
        (sub, sup) for sub, sups in transitive_superroles(axioms).items() for sup in sups
    }
    system = {r for r in bf.ROLE_ORDER if r not in bf.INPUT_ONLY}
    assert {p for p in closure if set(p) <= system} == {
        (a, b) for a in system for b in system if model.sets[a] < model.sets[b]
    }
    assert closure == set(model.subset_pairs)


def test_fine_pairs_are_declared_except_the_two_the_allen_block_owns(model, freksa_graph):
    """D-26: 13 fine relations make 78 pairs; a/b and m/mi stay with the Allen block."""
    from itertools import combinations

    fine = sorted(r for r in model.sets if len(model.sets[r]) == 1)
    assert len(fine) == 13
    declared = set()
    for axiom in freksa_graph.subjects(RDF.type, AMT.DisjointAxiom):
        roles = {local(o) for o in freksa_graph.objects(axiom, None) if local(o) in model.sets}
        declared.add(frozenset(roles))
    pairs = {frozenset(pair) for pair in combinations(fine, 2)}
    assert len(pairs) == 78
    assert pairs - declared == {frozenset(("a", "b")), frozenset(("m", "mi"))}
