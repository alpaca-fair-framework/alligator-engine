# Changelog

All notable changes to alligator-engine, newest first. Each heading carries the
step id of `PRIMER.md` and the git tag that marks it, so a step can be checked
out with `git checkout <tag>`. The tags are listed with their commits in
[Tags](#tags). Dates are the commit dates.

Versions of the package are still `0.1.0` (`pyproject.toml`, `CITATION.cff`);
a release with a Zenodo DOI is open (S7).

## S4j — Patch 11 — unreleased

### Changed
- Step 3: the buttons *Run AMT.engine* and *Open the AMT Explorer in a new tab*
  look like those of step 1 (`btn-s`, main action in the accent colour). The
  Explorer link is a button now.
- Under the output of step 2 the button *Continue with step 3* uses the same
  style.
- Step 3 shows only its own result: the output card, the figure, the file list,
  the reading help and the progress line of step 2 are hidden while step 3 is
  open, and come back with step 1 or 2.
- A failed run of AMT.engine is reported inside step 3 (`#amt-error`), because
  the shared status line is hidden there.

### Added
- This changelog and the tag table.

## S4i — Patch 10 — 2026-12-07 — `51963f0`

### Added
- Under the output of step 2, a button carries the dataset to step 3, which
  starts AMT.engine by itself and shows a busy indicator while it works.
- The AMT Explorer of amt-engine (`dd076da`, MIT) is copied to
  `docs/amt-explorer/`, embedded in step 3 and openable in a new tab; the page
  leaves the Turtle for it in `localStorage` (`handoff.js`). Licences in
  `docs/vendor/LICENSES.md`.

## S4h — Patch 9 — 2026-12-07 — `7b2e0fb`

### Added
- Step 3 runs AMT.engine (`amt.runner.run_all`) in the browser under Pyodide:
  SHACL validation (pyshacl from PyPI, skipped with a note when unavailable),
  fuzzy reasoning, reasoned Turtle, Cypher, CSV tables and a report.
  `docs/data/amt-engine.zip` carries the engine.
- A correspondence-analysis view of its own; the CA is no longer drawn beside
  every view.
- Graph focus mode: click a node to see only its relations, labelled.
- Matrices ordered by start, with a cross-hair on hover.
- Timeline bars coloured by origin: dated by the file or from the nearest
  fixed neighbour (hatched).

### Changed
- 3D plots draw shaded spheres (per-plot gradient).

## S4g — Patches 7 and 8 — 2026-12-07 — `cf94ebe`, `ec5a80a`

### Added
- Patch 7: the ADP page as reference. `<ds>_ca.txt` carries the same numbers
  (checked on the ADP example: 37 types, 8 units); sign convention `lapack`
  aligned to numpy's SVD. Step 1 shows the settings table (*Apply the
  settings*) before anything is calculated, colour-coded as on the ADP page.
- Patch 8: preview table of 15 visible lines with scrolling and a large 2D
  preview of the CA before the AGT is computed; zoom in the 3D plot (mouse
  wheel, double click resets).

### Changed
- Patch 8: the preview disappears after the run; a table in which every line is
  floating stops with a clear error in step 1; the footer no longer links the
  PRIMER; smaller 3D balls.

## S4f — Patch 6 — 2026-12-07 — `8a5310d`

### Added
- After step 1 the page draws types and units in 2D and 3D and prints the
  calculations as the ADP page does (inertias, mass, quality, contribution,
  coordinates), with a text download. The `ca` phase writes the same text as
  `<ds>_ca.txt`.

## S4e — Patch 5 — 2026-12-07 — `f3b7ab6`

### Fixed
- The Allen graph and the semi-interval matrix, broken by a lost chart
  definition; a test guards the names `charts.js` uses.

### Changed
- Steps are tabs on the start and method pages; example files are written with
  LF endings.

## S4d — Patch 4 — 2026-12-07 — `9d27714`

### Added
- Method test and AGT format pages (originals of alligator-mt-data and
  alligator-format under `reference/`), with a format checker that runs in the
  browser.
- The start page opens empty and offers examples for both steps.

## S5, S4c — Patch 3 — 2026-12-07 — `810b6ad`

### Added
- S5: correspondence analysis in pure Python with the settings of the ADP page,
  in the browser and on the command line; provenance of what was chosen and
  dropped (JSON at the end of the AGT file, JSON and PROV-O Turtle beside it,
  a block in the Alligator Turtle).
- S4c: classic timeline (vis.js), two-step workflow.
- Fine/fine disjoint pairs (225 axioms); every Allen relation carries
  `fw:hasType` and `fw:hasMethod`.

### Changed
- The repository is renamed to `alligator-engine`.

## S4b — 2026-12-07 — `95ff41f`

### Added
- Browser viewer in the family look (palette, type, header of the other Alpaca
  pages): timeline, Allen graph, matrices, CA plot, export as SVG, PNG and full
  screen.
- Upload of an AGT file, transformed by the same Python package under Pyodide;
  a new events output feeds the CA plot.

## S7a, S8b, S8c — 2026-12-07 — `1d9a237`

### Added
- Safe semi-interval relations after Freksa (1992), derived from the ends a
  file really gives, written next to the Allen relation in all outputs; a
  disagreement with the estimate is a warning.

### Changed
- AMT.engine 0.7.0; the AMT phase writes the minimal graph by default
  (`--entailment` for the closure); the Allen block gains `fi o o -> o` and
  three self-inverse roles; polish (licence field, lint, line endings).

## S6c, S4, S8a — 2026-12-07 — `5392d8e`

### Added
- S4: the `docs` phase copies `output/` to `docs/data/` for a static GitHub
  Pages viewer.
- S8a: Freksa's 29 relations plus `pr` and `sd`, generated from his Figure 7
  (841 chains, 52 subsumptions, 24 self-disjoint roles).
- `--minimal` and `--docs-dir`.

### Changed
- S6c: AMT.engine 0.3.0, whose output is byte-stable; the four data files per
  dataset are tracked and the hash-seed workaround goes.

### Fixed
- Five roles wrongly self-disjoint (`hh`, `tt`, `ct`, `bd`, `db`) and `hh`, `tt`
  wrongly inverse to each other in the Allen block.

## Planning — 2026-08-29 — `b7b1499` … `c4e78cd`

- Plan of the semi-interval extension after Freksa 1992 (S8), plan of the move
  to AMT.engine 0.3 (S6c) with its open questions, TiGeR and the shared
  namespace recorded, LADO described as the core of the two vocabularies (A9,
  S9 open).

## S6b — 2026-08-28 — `f6c34b1`

### Fixed
- Five triples of the Allen axiom block. Two defects carried over from the Java
  tool: `q` and `e` declared self-disjoint, and every `f` turned into `fi`
  across a shared end. The reasoned graph of potterlimes drops from 144 to 122
  edges; the consistency check passes for both datasets.

## S6 — 2026-08-28 — `88891ca`

### Added
- The `amt` phase runs the AMT Turtle through AMT.engine (optional, via the
  `[amt]` extra pinned to a commit).

## S3 — 2026-08-28 — `e642dc0`

### Added
- Alligator Turtle and AMT Turtle, written by a writer of our own so that the
  files are byte-stable; typed literals, `Alligator_Event`, neighbour IRIs.
  The 921 triples of Allen roles and axioms are a static Turtle file.

## S2 — 2026-08-28 — `151c976`

### Added
- The four non-RDF outputs (timeline, graph, matrices, Cypher), checked against
  the golden files of the Java tool; the two deliberate disagreements are named
  exception tables in the tests.
- Figures as SVG and 300 dpi JPEG in the relation palette of CAA2026-alligator.

## S1 — 2026-08-28 — `092a2e3`

### Added
- Core: AGT parser, weighted CA distances, dating of floating ends from the
  nearest fixed neighbour, Allen relation of every pair; checked against the
  reference outputs for romanempire and potterlimes.

## S0 — 2026-08-28 — `a01eb9b`

### Added
- Decisions, repository skeleton, the Java sources and golden files, dev
  requirements (pytest, ruff).

## Tags

One tag per step, on the commit that completes it. Steps that arrived in one
commit share it.

| Tag | Commit | Date | Step |
|---|---|---|---|
| `s0` | `a01eb9b` | 2026-08-28 | S0 |
| `s1` | `092a2e3` | 2026-08-28 | S1 |
| `s2` | `151c976` | 2026-08-28 | S2 |
| `s3` | `e642dc0` | 2026-08-28 | S3 |
| `s6` | `88891ca` | 2026-08-28 | S6 |
| `s6b` | `f6c34b1` | 2026-08-28 | S6b |
| `s4`, `s6c`, `s8a` | `5392d8e` | 2026-12-07 | S4, S6c, S8a |
| `s7a`, `s8b`, `s8c` | `1d9a237` | 2026-12-07 | S7a, S8b, S8c |
| `s4b` | `95ff41f` | 2026-12-07 | S4b |
| `s4c`, `s5` | `810b6ad` | 2026-12-07 | S4c, S5 |
| `s4d` | `9d27714` | 2026-12-07 | S4d |
| `s4e` | `f3b7ab6` | 2026-12-07 | S4e |
| `s4f` | `8a5310d` | 2026-12-07 | S4f |
| `s4g` | `ec5a80a` | 2026-12-07 | S4g (Patches 7 and 8) |
| `s4h` | `7b2e0fb` | 2026-12-07 | S4h |
| `s4i` | `51963f0` | 2026-12-07 | S4i |
| `s4j` | the commit of this patch | 2026-12-07 | S4j |

Set and publish them with `git tag s0 a01eb9b`, … (one line per row) and
`git push --tags`.
