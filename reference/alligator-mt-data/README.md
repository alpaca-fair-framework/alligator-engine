# alligator-mt-data (method test, Roman emperors) — reference copy

The data of the **Alligator method test**: twelve Roman emperors and periods, with
the Java Alligator's own results. They are kept here as the yardstick of the
engine and as the data of the *Method test* page of the web site
(`docs/method-test.html`).

## Origin

| | |
|---|---|
| Source | <https://github.com/leiza-rse/alligator-mt-data> |
| Upstream commit | `6b15ea8ce9cd45637c63dc95309f78d06e3c6919` |
| Licence | Open Data Commons Attribution License (ODC-BY), see `LICENSE` |
| Authors | Florian Thiery, Allard Mees, LEIZA |

## What is in it

| Path | What | Used by |
|---|---|---|
| `v1/alligator_re_ca.csv` | the table of counts (type, unit, number) the correspondence analysis started from | the same table as `data/romanempire/counts.csv`; an example of step 1 |
| `v1/alligator_re_results_*` | what the **Java** Alligator wrote from it: timeline, interval graph, Allen matrix, distance matrix, Cypher, RDF, AMT Turtle | the golden files of `tests/reference/romanempire/` |
| `v2/romanempire.agt` | the AGT file of the latest version of the test | identical to `data/romanempire/romanempire.agt` (a test checks it) |

## What changed in the engine

The engine reproduces the relations of v1 exactly. It differs in three places,
all deliberate (PRIMER, D-27 and S8b): a relation between two dated events is
`fw:Certainty` with weight 1.0 where Java wrote 0.99; every relation carries
`fw:hasType` and `fw:hasMethod`; and the safe semi-interval relations of Freksa
are written beside the Allen relations. The *Method test* page shows the
result with the current tools: timeline, graph, matrices and the CA plot in 2D
and 3D, and offers the Java originals for download beside it.
