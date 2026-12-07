# vocab/

Static ontology assets, loaded and merged at run time. These are data, not
code, and are not edited by the pipeline.

| File | Origin |
|---|---|
| `alligator.ttl` | `leiza-rse/alligator`, `ontology/alligator.ttl` — the Alligator vocabulary, Triceratops Edition, CC BY 4.0 |
| `amt_allen_axioms.ttl` | extracted in step S3 from the Turtle hard-coded twice in `AMTEvents.java`: 1 `amt:Concept`, 31 `amt:Role`, 31 `amt:InverseAxiom`, 127 `amt:RoleChainAxiom`, 24 `amt:SelfDisjointAxiom`, 6 `amt:DisjointAxiom`; 921 triples. Both copies in the Java file are identical and both agree with the block in the published reference outputs, save for the corrections and additions of PRIMER D-19 to D-24 (the header of the file lists them) |
| `freksa_axioms.ttl` | **generated** by `build_freksa.py` (step S8a), never edited: Freksa's 29 semi-interval relations plus `pr` and `sd` as 31 `amt:Role`s, 31 `amt:InverseAxiom`, 24 `amt:SelfDisjointAxiom`, 841 `amt:RoleChainAxiom` (the closed 29 × 29 composition), 225 `amt:DisjointAxiom` (pairs of disjoint relations, except the two fine pairs the Allen block declares itself: a/b and m/mi) and 52 `amt:SubsumptionAxiom` (the covering relation only). Derived from Figure 7 of Freksa (1992), not copied; shares `rgzm:` and the role names with the Allen block. The Alligator Turtle writer appends what the block lacks of it (714 chains, the disjoint and subsumption axioms) after the block |
| `semi_intervals.ttl` | **generated** by `build_freksa.py` (step S8c), never edited: the 15 semi-interval neighbourhoods as `owl:ObjectProperty` in the Alligator namespace (`:olderThan`, `:survivedBy`, …), each with its inverse or as `owl:SymmetricProperty`, its Allen set and constraints in `rdfs:comment`, and `rdfs:subPropertyOf` along the covering pairs. A fragment without an `owl:Ontology` header, meant to move into the LADO core (PRIMER A9, S9) |
| `ca_provenance.ttl` | **written by hand** (step S5b): the terms of the Alligator namespace that the provenance of a correspondence analysis uses (`:CorrespondenceAnalysis`, `:discarded`, `:setting`, the eigenvalue and hash properties) and the two methods of the hextuple (`:GivenInFile`, `:NearestFixedNeighbour`, D-27). A fragment without an `owl:Ontology` header, meant to move into the LADO core (PRIMER A9, S9) |

The general AMT vocabulary is deliberately absent: AMT.engine loads its own
`ontology/amt.ttl`, so repeating it here would only invite the two copies to
drift apart. Those thirteen triples — `amt:Concept rdfs:subClassOf rdfs:Class`
and the twelve beside it — are the whole difference between
`amt_allen_axioms.ttl` and the Java block.

`amt_allen_axioms.ttl` keeps the layout of the published file: section
comments, one triple per line, single-quoted labels. It is read and appended
verbatim, never reformatted, so that a diff against an existing AMT file stays
readable. The counts above are asserted in `tests/test_rdf.py`, which is what
notices if an edit here loses a role.

`freksa_axioms.ttl` and `semi_intervals.ttl` are rebuilt, and checked against the committed copies, with

```bash
python py/alligator/vocab/build_freksa.py
python py/alligator/vocab/build_freksa.py --check   # both generated files
```

The generator types the two text columns of Figure 7, checks them against each
other, and computes everything else; `tests/test_freksa.py` states what is
checked. The axiom file needs AMT.engine 0.3 or later for `amt:SubsumptionAxiom`.
