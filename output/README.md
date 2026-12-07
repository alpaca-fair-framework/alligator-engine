# output/

Generated results, one directory per dataset. These files **are** version
controlled: that is the point of the repository, and it only works because
identical inputs give byte-identical outputs (`PRIMER.md`, part A3).

```
output/<dataset>/
├── <dataset>_ca.agt               step 1: the AGT file the correspondence analysis wrote, with its #provenance block
├── <dataset>_ca.json              what was chosen and left out, as JSON
├── <dataset>_ca.ttl               the same as PROV-O Turtle
├── <dataset>_timeline.json        vis.js timeline items
├── <dataset>_graph.json           vis.js network, nodes and edges
├── <dataset>_matrix_allen.json    the Allen matrix, for the web page
├── <dataset>_matrix_allen.csv     the same cells, for anything else
├── <dataset>_matrix_semi.json     the safe semi-interval relation per pair
├── <dataset>_matrix_semi.csv
├── <dataset>_matrix_dist.json     the weighted CA distances
├── <dataset>_matrix_dist.csv
├── <dataset>.cypher               CREATE / MERGE / RETURN, for Neo4j
├── <dataset>.ttl                  the Allen graph, OWL-Time and RDF/Turtle
├── <dataset>_amt.ttl              the same graph reified and weighted, for AMT
├── amt/                           AMT.engine: reasoned Turtle, Cypher, nodes and edges
└── img/                           the same four views as figures
    ├── <dataset>_timeline.svg     archival copy
    ├── <dataset>_timeline.jpg     300 dpi, for slides and papers
    └── ...                        graph, matrix_allen, matrix_dist
```

Written by `python py/main.py alligator --dataset <name>`, all seven formats at
once unless `--formats` narrows it down; `amt/` by `python py/main.py amt
--dataset <name>`. The graph, the two Turtle files, the Cypher file and the
semi-interval matrix carry Freksa's safe semi-interval relations after the Allen
ones (`README.md`, "Two relations for one pair").
