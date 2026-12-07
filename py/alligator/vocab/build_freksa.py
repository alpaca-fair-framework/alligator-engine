"""Derive Freksa's semi-interval relations as an Academic Meta Tool vocabulary.

Writes `freksa_axioms.ttl` next to this file: the 29 relations of Freksa (1992),
*Temporal reasoning based on semi-intervals*, Artificial Intelligence 54,
199-227, as `amt:Role`s, with the inverse, self-disjointness, composition and
subsumption axioms that follow from them. Step S8a of the work plan; see
PRIMER.md, part C.

    python py/alligator/vocab/build_freksa.py          # rewrite the file
    python py/alligator/vocab/build_freksa.py --check  # fail if it is stale

Standard library only, no clock, no randomness: two runs give the same bytes.

What is typed and what is computed
----------------------------------
The paper has three tables as symbolic drawings -- Figures 9, 12 and 13 -- that
cannot be read reliably, and they are not needed. **Figure 7** (p. 21) gives for
each of 18 relations two columns of plain text: the disjunction of Allen
relations, and the constraints between the endpoints of the two events. Both
describe the same set, so typing both lets one check the other, and `derive`
does: a typing error in either column stops the build. This is what would have
caught D-20 in the Java block.

Everything else is computed from those 18 rows and from nothing else:

* the 13 Allen relations, from the order of four endpoints;
* Allen's 13 x 13 composition table, by enumerating all triples of intervals
  on a grid fine enough to realise every ordering of six endpoints (97 of the
  169 entries come out unique, as they should);
* each Freksa relation as a *set* of Allen relations; its inverse as the
  set of inverses; its composition with another as the union of the pairwise
  Allen compositions;
* that these sets form a closed system under composition (Freksa, p. 28: 29 x 29
  entries, all landing in the 29), and that `pr` and `sd` never occur as a
  result -- which is why they are left out of the table;
* the subsumption lattice: 137 proper-subset pairs, of which 46 are covering
  pairs. Only those are written; AMT.engine 0.3 forms the transitive closure
  itself.

Notation
--------
The paper writes alpha, omega for the beginning and ending of X and the capital
Greek letters for those of Y. Here: `x0`, `x1` for X and `y0`, `y1` for Y.
`?` -- "no information" -- is the role `allen:q` that the Allen block already
carries under the label `questionmark`.

Roles and IRIs are those of `amt_allen_axioms.ttl` (`allen:`), so that the two
files can be loaded together. The axiom identifiers differ (`FIA`, `FSDA`,
`FRCA`, `FSUB`), so they never collide.

Disjointness (step S8b)
-----------------------
Two of the 29 relations are disjoint exactly when their Allen sets are, and an
edge pair that carries two disjoint roles is a contradiction the engine's
consistency check can report. That is what makes the estimated Allen relation
and the safe Freksa relation of one pair checkable against each other. The file
declares one `amt:DisjointAxiom` per unordered pair of disjoint relations: every
pair between a fine relation and a neighbourhood, every pair of neighbourhoods
(149), and, since D-26, every pair of two fine relations that the Allen block
does not declare itself (76: of the 78 pairs of the 13 fine relations it
declares `a`/`b` and `m`/`mi`, in both directions, the Java original's choice).
A pair with `<` and `o` at once is therefore a contradiction the consistency
check finds, not only one with `<` and `>`.

Second output (step S8c)
------------------------
`semi_intervals.ttl` declares the 15 neighbourhoods as OWL properties in the
Alligator namespace, for the Alligator Turtle: `:olderThan`, `:survivedBy`, and
so on. OWL-Time has no counterpart, since it knows intervals and not
semi-intervals. Each carries its Allen set and constraints in `rdfs:comment`,
its inverse (or `owl:SymmetricProperty`), and `rdfs:subPropertyOf` along the
covering pairs of the lattice. It is a fragment for the LADO core (PRIMER A9)
and has no `owl:Ontology` header of its own.
"""

from __future__ import annotations

import argparse
import itertools
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUTPUT = HERE / "freksa_axioms.ttl"
VOCABULARY = HERE / "semi_intervals.ttl"

# ---------------------------------------------------------------------------
# Typed from the paper
# ---------------------------------------------------------------------------

#: Figure 7, p. 21. Mnemonic, the disjunction of Allen relations ("ALLEN"
#: column), the constraints on the endpoints ("CONSTRAINTS" column). The
#: mnemonic `?` is written `q` everywhere else, as in the Allen block.
FIGURE_7: tuple[tuple[str, str, str], ...] = (
    ("?", "< m o fi di si = s d f oi mi >", "none"),
    ("ol", "< m o fi di", "x0 < y0"),
    ("hh", "si = s", "x0 = y0"),
    ("yo", "d f oi mi >", "x0 > y0"),
    ("sb", "< m o s d", "x1 < y1"),
    ("tt", "fi = f", "x1 = y1"),
    ("sv", "di si oi mi >", "x1 > y1"),
    ("pr", "< m", "x1 <= y0"),
    ("bd", "< m o fi di si = s d f oi", "x0 < y1"),
    ("ct", "o fi di si = s d f oi", "x0 < y1, x1 > y0"),
    ("db", "o fi di si = s d f oi mi >", "x1 > y0"),
    ("sd", "mi >", "x0 >= y1"),
    ("ob", "< m o", "x0 < y0, x1 < y1"),
    ("oc", "o fi di", "x0 < y0, x1 > y0"),
    ("sc", "di si oi", "x0 < y1, x1 > y1"),
    ("bc", "o s d", "x1 > y0, x1 < y1"),
    ("yc", "d f oi", "x0 > y0, x0 < y1"),
    ("ys", "oi mi >", "x0 > y0, x1 > y1"),
)

#: Allen's symbols as the paper writes them (Figure 1) and as the roles of the
#: Allen block are named. `<` and `>` are `b` and `a` there.
ALLEN_SYMBOL = {
    "<": "b", "m": "m", "o": "o", "fi": "fi", "di": "di", "si": "si", "=": "e",
    "s": "s", "d": "d", "f": "f", "oi": "oi", "mi": "mi", ">": "a",
}  # fmt: skip

#: The role order of `amt_allen_axioms.ttl`, so that a diff lines up.
ROLE_ORDER = (
    "q", "e", "b", "a", "d", "di", "o", "oi", "m", "mi", "s", "si", "f", "fi",
    "ol", "yo", "hh", "tt", "sv", "sb", "pr", "sd", "bd", "db", "ob", "ys",
    "sc", "bc", "oc", "yc", "ct",
)  # fmt: skip

#: The 13 fine relations, in the order of the Allen block.
FINE = ("e", "b", "a", "d", "di", "o", "oi", "m", "mi", "s", "si", "f", "fi")

#: The two pairs of fine relations that `amt_allen_axioms.ttl` declares disjoint
#: itself (DA001-DA004, each in both directions), and that this file therefore
#: leaves out.
ALLEN_DECLARED = frozenset({frozenset(("a", "b")), frozenset(("m", "mi"))})

#: Labels exactly as in `amt_allen_axioms.ttl`; shared roles stay identical
#: triple for triple.
LABELS = {
    "q": "questionmark", "e": "equals", "b": "before", "a": "after",
    "d": "during", "di": "contains", "o": "overlaps", "oi": "overlapped-by",
    "m": "meets", "mi": "met-by", "s": "starts", "si": "started-by",
    "f": "finishes", "fi": "finished-by", "ol": "older", "yo": "younger",
    "hh": "head to head with", "tt": "tail to tail with", "sv": "survives",
    "sb": "survived by", "pr": "precedes", "sd": "succeeds",
    "bd": "born before death of", "db": "died after birth of",
    "ob": "older & survived by", "ys": "younger & survives",
    "sc": "surviving contemporary of", "bc": "survived by contemporary of",
    "oc": "older contemporary of", "yc": "younger contemporary of",
    "ct": "contemporary of",
}  # fmt: skip

#: Roles that are inputs only: they never occur as the result of a composition
#: (Freksa, p. 28), so they carry no chain axioms.
INPUT_ONLY = ("pr", "sd")

#: The OWL property of each neighbourhood in the Alligator namespace (LADO).
#: `?` has none -- nothing is said -- and neither have `pr` and `sd`, which are
#: never the safe relation of a pair. Checked against `lado.ttl`, `TiGeR.ttl`
#: and TiGeR's example data on 2026-12-07: none of the names occurs there.
LADO_NAMES = {
    "ol": "olderThan", "yo": "youngerThan", "hh": "headToHeadWith",
    "tt": "tailToTailWith", "sv": "survives", "sb": "survivedBy",
    "bd": "bornBeforeDeathOf", "db": "diedAfterBirthOf",
    "ob": "olderAndSurvivedBy", "ys": "youngerAndSurvives",
    "sc": "survivingContemporaryOf", "bc": "survivedByContemporaryOf",
    "oc": "olderContemporaryOf", "yc": "youngerContemporaryOf",
    "ct": "contemporaryOf",
}  # fmt: skip

#: Counts the paper and the work plan state; `derive` fails if they do not come
#: out. They are the evidence that the computation reproduces the paper.
EXPECTED = {
    "unique Allen compositions": 97,
    "subset pairs among the 29": 137,
    "covering pairs among the 29": 46,
    "roles that may be self-disjoint among the 29": 22,
    "disjoint pairs among the 29": 227,
}


# ---------------------------------------------------------------------------
# The Allen relations from four endpoints
# ---------------------------------------------------------------------------
def _cmp(x: int, y: int) -> int:
    return (x > y) - (x < y)


def allen(x0: int, x1: int, y0: int, y1: int) -> str:
    """The Allen relation between X = [x0, x1] and Y = [y0, y1], x0 < x1, y0 < y1."""
    if x1 < y0:
        return "b"
    if x1 == y0:
        return "m"
    if x0 > y1:
        return "a"
    if x0 == y1:
        return "mi"
    return {
        (-1, -1): "o", (-1, 0): "fi", (-1, 1): "di",
        (0, -1): "s", (0, 0): "e", (0, 1): "si",
        (1, -1): "d", (1, 0): "f", (1, 1): "oi",
    }[_cmp(x0, y0), _cmp(x1, y1)]  # fmt: skip


#: Six endpoints have at most six distinct values, so a grid of six integers
#: realises every ordering of the endpoints of three intervals.
_GRID = 6
_INTERVALS = tuple((a, b) for a in range(_GRID) for b in range(a + 1, _GRID))


def allen_composition() -> dict[tuple[str, str], frozenset[str]]:
    """Allen's composition table, derived by realising every configuration."""
    table: dict[tuple[str, str], set[str]] = defaultdict(set)
    for x, y, z in itertools.product(_INTERVALS, repeat=3):
        table[allen(*x, *y), allen(*y, *z)].add(allen(*x, *z))
    return {key: frozenset(value) for key, value in table.items()}


def allen_inverse() -> dict[str, str]:
    """Each Allen relation's inverse, from swapping the two intervals."""
    inverse: dict[str, set[str]] = defaultdict(set)
    for x, y in itertools.product(_INTERVALS, repeat=2):
        inverse[allen(*x, *y)].add(allen(*y, *x))
    assert all(len(v) == 1 for v in inverse.values())
    return {k: next(iter(v)) for k, v in inverse.items()}


# ---------------------------------------------------------------------------
# Reading the constraint column
# ---------------------------------------------------------------------------
_OPERATORS = {
    "<": lambda a, b: a < b,
    "=": lambda a, b: a == b,
    ">": lambda a, b: a > b,
    "<=": lambda a, b: a <= b,
    ">=": lambda a, b: a >= b,
}


def _holds(constraints: str, point: dict[str, int]) -> bool:
    if constraints == "none":
        return True
    for clause in constraints.split(","):
        left, operator, right = clause.split()
        if not _OPERATORS[operator](point[left], point[right]):
            return False
    return True


def relation_from_constraints(constraints: str) -> frozenset[str]:
    """The set of Allen relations whose endpoint configuration meets `constraints`.

    A constraint over endpoints must hold for *all* configurations of an Allen
    relation or for none of them; otherwise it would not describe a set of
    Allen relations at all. That is asserted, not assumed.
    """
    verdicts: dict[str, set[bool]] = defaultdict(set)
    for x, y in itertools.product(_INTERVALS, repeat=2):
        point = {"x0": x[0], "x1": x[1], "y0": y[0], "y1": y[1]}
        verdicts[allen(*x, *y)].add(_holds(constraints, point))
    mixed = sorted(r for r, v in verdicts.items() if len(v) > 1)
    if mixed:
        raise ValueError(f"constraint {constraints!r} splits Allen relation(s) {mixed}")
    return frozenset(r for r, v in verdicts.items() if v == {True})


def relation_from_allen_column(column: str) -> frozenset[str]:
    return frozenset(ALLEN_SYMBOL[symbol] for symbol in column.split())


# ---------------------------------------------------------------------------
# The vocabulary
# ---------------------------------------------------------------------------
class Model:
    """Everything derived, as plain data. No file is touched here."""

    def __init__(self) -> None:
        self.sets: dict[str, frozenset[str]] = {}
        self.counts: dict[str, int] = {}
        self.inverse: dict[str, str] = {}
        self.self_disjoint: list[str] = []
        self.chains: list[tuple[str, str, str]] = []
        self.subsumptions: list[tuple[str, str]] = []
        #: Unordered pairs of disjoint relations, except the two fine-fine pairs
        #: that the Allen block declares itself (ALLEN_DECLARED).
        self.disjoint: list[tuple[str, str]] = []
        self.subset_pairs: list[tuple[str, str]] = []

    @property
    def coarse_roles(self) -> list[str]:
        return [r for r in ROLE_ORDER if r in self.sets and r not in INPUT_ONLY]


def derive() -> Model:
    """Compute the whole vocabulary from Figure 7, checking it against itself."""
    model = Model()

    # 1. Both columns of Figure 7 must say the same thing.
    for mnemonic, allen_column, constraints in FIGURE_7:
        role = "q" if mnemonic == "?" else mnemonic
        from_constraints = relation_from_constraints(constraints)
        from_column = relation_from_allen_column(allen_column)
        if from_constraints != from_column:
            raise ValueError(
                f"Figure 7, {mnemonic}: the constraints {constraints!r} give "
                f"{sorted(from_constraints)} but the Allen column gives "
                f"{sorted(from_column)}"
            )
        model.sets[role] = from_column
    for fine in FINE:
        model.sets[fine] = frozenset({fine})

    if set(model.sets) != set(ROLE_ORDER):
        raise ValueError("the roles of Figure 7 and the role order disagree")
    system = [r for r in ROLE_ORDER if r not in INPUT_ONLY]
    assert len(system) == 29

    # 2. Composition: union of the pairwise Allen compositions.
    table = allen_composition()
    model.counts["unique Allen compositions"] = sum(
        1 for value in table.values() if len(value) == 1
    )
    by_set = {model.sets[r]: r for r in system}
    if len(by_set) != len(system):
        raise ValueError("two of the 29 roles denote the same set of Allen relations")

    for first, second in itertools.product(system, repeat=2):
        result = frozenset().union(
            *(table[x, y] for x in model.sets[first] for y in model.sets[second])
        )
        if result not in by_set:
            raise ValueError(
                f"{first} o {second} = {sorted(result)} is not one of the 29 "
                f"relations: the system would not be closed under composition"
            )
        model.chains.append((first, second, by_set[result]))
    results = {c for _, _, c in model.chains}
    assert not results & set(INPUT_ONLY), "pr or sd occurs as a composition result"

    # 3. Inverses: the set of inverses, which must again be a named role.
    swap = allen_inverse()
    by_set_all = {model.sets[r]: r for r in ROLE_ORDER}
    for role in ROLE_ORDER:
        inverted = frozenset(swap[x] for x in model.sets[role])
        model.inverse[role] = by_set_all[inverted]

    # 4. A role may be self-disjoint only if `=` is not among its relations.
    model.self_disjoint = [r for r in ROLE_ORDER if "e" not in model.sets[r]]
    model.counts["roles that may be self-disjoint among the 29"] = sum(
        1 for r in system if "e" not in model.sets[r]
    )

    # 4b. Disjointness: no Allen relation in common. Of the 227 + 78 pairs the
    # Allen block declares two between fine relations itself (D-26, see the docstring).
    disjoint = [
        (one, two)
        for one, two in itertools.combinations(system, 2)
        if not model.sets[one] & model.sets[two]
    ]
    model.counts["disjoint pairs among the 29"] = len(disjoint)
    model.disjoint = [
        (one, two) for one, two in disjoint if frozenset((one, two)) not in ALLEN_DECLARED
    ]

    # 5. Subsumption: proper subsets, and of those the covering pairs.
    lattice = [r for r in ROLE_ORDER if r in system]
    proper = [
        (sub, sup)
        for sub in lattice
        for sup in lattice
        if model.sets[sub] < model.sets[sup]
    ]
    model.counts["subset pairs among the 29"] = len(proper)
    covers = [
        (sub, sup)
        for sub, sup in proper
        if not any(model.sets[sub] < model.sets[m] < model.sets[sup] for m in lattice)
    ]
    model.counts["covering pairs among the 29"] = len(covers)

    # `pr` and `sd` are not in the 29, but a `pr` edge someone asserts should
    # entail what `{<, m}` entails. Their covering pairs, taken within all 31
    # roles' *own* neighbourhood: the 29 roles below them, and the least of
    # the 29 above them.
    extra: list[tuple[str, str]] = []
    for role in INPUT_ONLY:
        below = [r for r in lattice if model.sets[r] < model.sets[role]]
        minimal_below = [
            r for r in below if not any(model.sets[r] < model.sets[o] for o in below)
        ]
        above = [r for r in lattice if model.sets[role] < model.sets[r]]
        minimal_above = [
            r for r in above if not any(model.sets[o] < model.sets[r] for o in above)
        ]
        extra += [(sub, role) for sub in minimal_below]
        extra += [(role, sup) for sup in minimal_above]

    model.subsumptions = covers + extra
    everything = [r for r in ROLE_ORDER]
    model.subset_pairs = [
        (sub, sup)
        for sub in everything
        for sup in everything
        if model.sets[sub] < model.sets[sup]
    ]

    for name, expected in EXPECTED.items():
        if model.counts[name] != expected:
            raise ValueError(f"{name}: {model.counts[name]}, the paper gives {expected}")
    return model


# ---------------------------------------------------------------------------
# The Turtle file
# ---------------------------------------------------------------------------
def _set_text(role: str, model: Model) -> str:
    inverse_symbol = {v: k for k, v in ALLEN_SYMBOL.items()}
    members = sorted(model.sets[role], key=lambda x: FINE_ORDER[x])
    return "{" + ", ".join(inverse_symbol[m] for m in members) + "}"


#: Order of the 13 relations as the paper lists them in Figure 1.
FINE_ORDER = {
    r: i for i, r in enumerate(("b", "m", "o", "fi", "di", "si", "e", "s", "d", "f", "oi", "mi", "a"))
}


def _quote(text: str) -> str:
    return "'" + text.replace("\\", "\\\\").replace("'", "\\'") + "'"


def render(model: Model) -> str:
    out: list[str] = []
    add = out.append

    add(HEADER)
    add("")
    add("# Concepts")
    add("allen:Event rdf:type amt:Concept .")
    add("allen:Event rdfs:label 'Event' .")
    add("allen:Event amt:placeholder 'name of event' .")
    add("")
    add("# Roles")
    for role in ROLE_ORDER:
        add(f"allen:{role} rdf:type amt:Role .")
        add(f"allen:{role} rdfs:label {_quote(LABELS[role])} .")
        add(f"allen:{role} rdfs:domain allen:Event .")
        add(f"allen:{role} rdfs:range allen:Event .")
        add(f"allen:{role} rdfs:comment {_quote('Allen relations ' + _set_text(role, model))} .")
    add("")
    add("# InverseAxioms")
    for number, role in enumerate(ROLE_ORDER, start=1):
        add(f"allen:FIA{number:03d} rdf:type amt:InverseAxiom .")
        add(f"allen:FIA{number:03d} amt:antecedent allen:{role} .")
        add(f"allen:FIA{number:03d} amt:inverse allen:{model.inverse[role]} .")
    add("")
    add("# SelfDisjointAxioms")
    for number, role in enumerate(model.self_disjoint, start=1):
        add(f"allen:FSDA{number:03d} rdf:type amt:SelfDisjointAxiom .")
        add(f"allen:FSDA{number:03d} amt:role allen:{role} .")
    add("")
    add("# DisjointAxioms")
    for number, (one, two) in enumerate(model.disjoint, start=1):
        add(f"allen:FDA{number:03d} rdf:type amt:DisjointAxiom .")
        add(f"allen:FDA{number:03d} amt:role1 allen:{one} .")
        add(f"allen:FDA{number:03d} amt:role2 allen:{two} .")
    add("")
    add("# SubsumptionAxioms")
    for number, (sub, sup) in enumerate(model.subsumptions, start=1):
        add(f"allen:FSUB{number:03d} rdf:type amt:SubsumptionAxiom .")
        add(f"allen:FSUB{number:03d} amt:subRole allen:{sub} .")
        add(f"allen:FSUB{number:03d} amt:superRole allen:{sup} .")
    add("")
    add("# RoleChainAxioms")
    add("")
    for number, (first, second, result) in enumerate(model.chains, start=1):
        add(f"allen:FRCA{number:04d} rdf:type amt:RoleChainAxiom .")
        add(f"allen:FRCA{number:04d} amt:antecedent1 allen:{first} .")
        add(f"allen:FRCA{number:04d} amt:antecedent2 allen:{second} .")
        add(f"allen:FRCA{number:04d} amt:consequent allen:{result} .")
        add(f"allen:FRCA{number:04d} amt:logic amt:ProductLogic .")
    return "\n".join(out) + "\n"


HEADER = """\
# Freksa's semi-interval relations as Academic Meta Tool roles and axioms.
#
# GENERATED by py/alligator/vocab/build_freksa.py -- do not edit. Derived from
# Figure 7 of Freksa, C. (1992), Temporal reasoning based on semi-intervals,
# Artificial Intelligence 54, 199-227 (PRIMER step S8a). Every role is a set of
# Allen relations (see its rdfs:comment); inverses, compositions, self-
# disjointness and subsumptions are computed from those sets, not copied.
#
# 31 roles: the 13 Allen relations, Freksa's 15 further neighbourhoods, `q`
# (Freksa's `?`, no information), and `pr` and `sd`, which are inputs only and
# never the result of a composition. 31 inverse axioms, one per role. 24 self-
# disjoint axioms: exactly the roles whose Allen set does not contain `=`.
# 841 role chains: the full 29 x 29 composition, closed in the 29. Subsumption
# axioms: only the covering pairs; AMT.engine >= 0.3 forms the closure. 149
# disjoint axioms: the pairs of disjoint relations except those between two
# fine relations (step S8b).
#
# Roles and IRIs are those of amt_allen_axioms.ttl, so the two can be loaded
# together; axiom identifiers carry an F and never collide with its.
#
# Layout as in amt_allen_axioms.ttl: section comments, one triple per line,
# single-quoted labels.

@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix amt: <http://academic-meta-tool.xyz/vocab#> .
@prefix allen: <http://archaeology.link/ontology/allen#> ."""


# ---------------------------------------------------------------------------
# The OWL vocabulary of the neighbourhoods
# ---------------------------------------------------------------------------
VOCABULARY_HEADER = """\
# The 15 semi-interval neighbourhoods of Freksa (1992) as OWL properties.
#
# GENERATED by py/alligator/vocab/build_freksa.py -- do not edit (PRIMER S8c).
# A fragment for the LADO core, in the namespace the Alligator vocabulary
# already uses; it has no owl:Ontology header, so it can be loaded next to
# alligator.ttl without adding a fourth ontology under one IRI (PRIMER A9).
# Each property is one of Freksa's relations, written between two events whose
# endpoints are known well enough to say it and no better: the relation holds
# whatever the unknown endpoints turn out to be. `rdfs:comment` gives the set of
# Allen relations and the constraints on the endpoints; `rdfs:subPropertyOf`
# follows the covering pairs of the lattice among the 15.

@prefix : <http://archaeology.link/ontology#> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix time: <http://www.w3.org/2006/time#> ."""


def _sentence_case(text: str) -> str:
    return text[0].upper() + text[1:]


def render_vocabulary(model: Model) -> str:
    """The 15 properties, in the order of `ROLE_ORDER`."""
    named = [r for r in ROLE_ORDER if r in LADO_NAMES]
    constraints = {
        ("q" if mnemonic == "?" else mnemonic): text for mnemonic, _, text in FIGURE_7
    }
    covers_among_named = [
        (sub, sup)
        for sub, sup in model.subsumptions
        if sub in LADO_NAMES and sup in LADO_NAMES
    ]
    out = [VOCABULARY_HEADER, ""]
    for role in named:
        name = LADO_NAMES[role]
        inverse = model.inverse[role]
        out.append(f"###  http://archaeology.link/ontology#{name}")
        out.append(f":{name} rdf:type owl:ObjectProperty ;".replace("rdf:type", "a"))
        if inverse == role:
            out[-1] = f":{name} a owl:ObjectProperty , owl:SymmetricProperty ;"
        else:
            out.append(f"    owl:inverseOf :{LADO_NAMES[inverse]} ;")
        for sub, sup in covers_among_named:
            if sub == role:
                out.append(f"    rdfs:subPropertyOf :{LADO_NAMES[sup]} ;")
        out.append("    rdfs:domain time:TemporalEntity ;")
        out.append("    rdfs:range time:TemporalEntity ;")
        out.append(f"    rdfs:label {_quote(_sentence_case(LABELS[role]))}@en ;")
        comment = (
            f"Freksa (1992) semi-interval relation {role}: "
            f"{constraints[role]}. Allen relations {_set_text(role, model)}."
        )
        out.append(f"    rdfs:comment {_quote(comment)}@en .")
        out.append("")
    return "\n".join(out)


# ---------------------------------------------------------------------------
# Command line
# ---------------------------------------------------------------------------
def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument(
        "--check",
        action="store_true",
        help="write nothing; exit 1 if a generated file differs from what is derived",
    )
    args = parser.parse_args(argv)

    model = derive()
    outputs = {OUTPUT: render(model), VOCABULARY: render_vocabulary(model)}
    if args.check:
        stale = [
            path
            for path, text in outputs.items()
            if (path.read_bytes() if path.is_file() else b"") != text.encode("utf-8")
        ]
        for path in stale:
            print(f"{path.name} is stale; run python {Path(__file__).name}", file=sys.stderr)
        return 1 if stale else 0

    for path, text in outputs.items():
        path.write_bytes(text.encode("utf-8"))  # LF, UTF-8 without BOM (PRIMER A3)
        print(f"wrote {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
