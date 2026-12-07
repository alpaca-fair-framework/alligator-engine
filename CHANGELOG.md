# Changelog

All notable changes to alligator-engine, newest first. Versions follow Semantic
Versioning before 1.0: a minor version is a milestone one can use or cite, a
patch version a correction or polish. `v1.0.0` is kept for the state after S9
(LADO consolidation, open); the first release with a Zenodo DOI is `v0.16.0`. Each heading names the step of `PRIMER.md`, the date and
the commit; the tags are listed in [Tags](#tags).

## Unreleased

### Added
- **Zenodo DOI.** `CITATION.cff` and the README carry the DOI of the software: concept DOI `10.5281/zenodo.24950492` (all versions),
  version DOI `10.5281/zenodo.24950493` (v0.16.0). Same for alligator-ca: `10.5281/zenodo.24950475` and `10.5281/zenodo.24950476` (v0.1.0).

## v0.16.0 — C2, C3: the calculation of step 1 comes from alligator-ca — 2026-12-07

### Changed
- **One calculation for step 1.** `py/alligator_ca/` is a byte copy of the Python version of
  [alligator-ca](https://github.com/alpaca-fair-framework/alligator-ca) 0.1.0 (the "golden" `ca.py`), written by
  `py/sync_alligator_ca.py` and recorded in `py/alligator_ca/ORIGIN.json` (version, commit, SHA-256 per file). `py/alligator/ca.py`
  shrinks to a thin layer on top of it: `--sign-convention lapack`, `preview()`, `report()`, `plot_data()`, the command-line
  switches, and `AlligatorError` instead of `CaError`. The page runs both, the ZIP for Pyodide carries `alligator_ca/` beside `alligator/`.
- **The provenance record names `alligator-ca`** (`software.name`, new `software.language`) and the PROV-O file says
  `prov:wasAssociatedWith <https://github.com/alpaca-fair-framework/alligator-ca>`. The six files `output/<ds>/<ds>_ca.agt`, `.json`
  and `.ttl` change by these lines only; coordinates, report and plot are unchanged.
- `tests/test_alligator_ca.py`: the copy matches `ORIGIN.json` (and a checkout of alligator-ca, with `ALLIGATOR_CA_CHECKOUT`), the layer writes
  the bytes of alligator-ca for romanempire and potterlimes, the page package carries the calculation.

### Added
- **First release with a Zenodo DOI.** Version 0.16.0 is the first archived version; the DOI is added to `CITATION.cff` and
  the README after Zenodo has minted it. `v1.0.0` stays reserved for the state after S9 (LADO consolidation), because S9
  changes names in the vocabulary.
- **alligator-ca as the spin-off for step 1.** The README (section *Spin-off for step 1*)
  and the start page (English and German) link to
  [alligator-ca](https://github.com/alpaca-fair-framework/alligator-ca), which holds the correspondence analysis in R, Python and
  JavaScript. This repository keeps its own `ca` phase for now.

## v0.15.0 — S9d, Patches 20 to 22 — 2026-12-07 — `7706a1d`

### Added
- **German versions of the generated pages.** `vocab/`, `vocab/triceratops/`, `ontology/` and `freksa/` each have
  an `index.de.html` next to the English file, written by the same function with `lang="de"`. The text is
  `t("English", "Deutsch")` where it stands (`py/site_i18n.py`), so a sentence and its translation are on
  neighbouring lines. Figures keep their English labels (terms of the vocabularies); their captions, the
  headings, tables and term-card labels are German. Labels and comments of the terms are data of the
  vocabulary and stay English; the page says so.
- **A language link in the header of every page.** A generated page links to its other language
  (`Deutsch` / `English`); where a page has no German file the link is shown greyed out and not clickable
  (`menu.language_link`, set `GERMAN` in `py/site_menu.py`). The menu of a German page points to the German
  pages; the viewer pages (start page, method test, AGT format), which carry both languages in one file,
  switch their menu links with the language button, and visiting a German page makes German the language
  of the viewer pages as well (`docs/assets/site.js`).
- **More links.** Terms in the prose of the data-model and Allen-and-Freksa pages link to their card in the
  vocabulary, the OWL-Time properties to the W3C definition, the references to their DOI, the vocabulary
  page to the Allen-and-Freksa page and the data model, AMT.engine to its pages.
- `tests/test_site_i18n.py`: every generated page has a German file, the language links in both directions, the
  greyed-out link, German chrome, the menu of a German page, SVG and PNG button side by side, one width, and
  every relative link and `#fragment` of all eight pages leads somewhere; both languages have the same anchors.

### Changed
- **The menu names the current edition**: "Allosaurus Edition" instead of "Vocabulary", and the heading of the
  vocabulary page carries the name like the Triceratops page does.
- **The SVG download is a button** like the PNG one, next to it, in the same style.
- **One content width on every page** (`--page-width: 76rem` for header, menu, content and footer, also on the
  viewer pages, which had 78rem); running text in the generated pages is held to 62rem.
- **The Allosaurus Edition is dated 2026-12-07** (`dc:created` in its ontology header, constant `PUBLISHED` in
  `py/site_vocab.py`), no longer with the date of the Triceratops Edition; the vocabulary page names the 2024
  date of the earlier edition next to it.
- **The logo in the header has the same height (44 px) on the generated and the viewer pages**; it was 48 px on
  the first and 44 px on the second.
- **The start page points to the four generated pages** (a line under the heading, in both languages; the links
  follow the language chosen), and the landing page of the Alpaka FAIR Framework links to Alligator (its own
  repository).
- Version 0.15.0.

## v0.14.0 — S9c, Patch 18 — 2026-12-07 — `19c5f0c`

### Added
- **The Triceratops Edition stays available.** `docs/vocab/triceratops/` is a page of its own
  for the vocabulary of leiza-rse/alligator as published in 2024, in the layout of the current
  page, with the Turtle file as published and its RDF/XML and JSON-LD copies. A test holds the
  Turtle file to `py/alligator/vocab/alligator.ttl` and says that every triple of the earlier
  edition except its ontology header is in the current one.
- **The current vocabulary is the Allosaurus Edition** (named after a dinosaur like the
  Triceratops Edition and TiGeR's Stegosaurus Edition). Its ontology header says so in
  `owl:versionInfo`, points to the Turtle file of the earlier edition with `owl:priorVersion`
  and to the vocabulary page with `rdfs:isDefinedBy`. Terms and IRIs are unchanged. The name is
  the constant `EDITION` in `py/site_vocab.py`.
- **Changelog on the vocabulary page** (`#changelog`): the editions with their term counts, what
  the Allosaurus Edition adds (15 neighbourhoods, the provenance terms, the methods of a
  statement), what changed (header, namespace of the roles) and what did not. All numbers and
  term lists are counted from the vocabulary files.
- **Figures with downloads.** The overview of the vocabulary is redrawn: class cards with
  their data properties, the three groups of properties between two events as chips on parallel
  arrows, the classes of the correspondence analysis. The data-model page has three figures
  of its own: the files of a run, two events with the relation between them, and a statement
  of the AMT file. Each figure has an SVG file next to the page and a PNG button that draws the
  PNG in the browser (`docs/assets/figures.js`, at least 3200 px wide); no binary is committed.
- `py/site_diagram.py`, a small builder for such figures that also checks them: nothing lies on
  top of anything else, no chip sits on a foreign arrow, nothing leaves the picture.
  `py/site_figures.py` holds the four figures; the overview reads its rows and counts from the
  vocabulary graph. `tests/test_site_figures.py` (25 tests).

### Fixed
- **The menu had outgrown the header bar**: with the seventh entry "Dark mode" went to a second row.
  The pages are now a menu of their own below the bar, in rows by category (Tool, Vocabulary,
  Background), as in the GeoScience-FAIRification-LOD documentation. The bar keeps the brand, the link
  to the Alpaka FAIR Framework and the toggles. `py/site_menu.py` is the one definition: a page is one
  line, a category one more entry and one more row. Phase `site` writes the menu into every
  generated page and between `<!-- menu -->` markers of `index.html`, `method-test.html` and
  `format.html` (bilingual there, English elsewhere). `tests/test_site_menu.py` (8 tests).
- The overview figure of the vocabulary had loops that ran through their own chips and through
  the class box; it counted nothing but wrote counts (13, 15) by hand.

## v0.13.0 — S9a, Patch 17 — 2026-12-07 — `a5863d8`

### Added
- Information page `docs/freksa/`: Allen's 13 relations and Freksa's semi-intervals,
  conceptual neighbourhoods, the 29 relations, coarse and fine reasoning, convexity,
  what it means for relative chronologies, what the Alligator does with it, and where
  OWL-Time fits and where it stops. Generated by `python py/main.py site`
  (`py/site_freksa.py`), in English like the other generated pages, linked from the
  header of every page as "Allen & Freksa".
- Every figure of the page is drawn from the data and follows the light and dark mode:
  the 13 relations and the lattice of their neighbour links (found by moving one
  endpoint at a time), the 18 neighbourhoods of Freksa's Figure 7 as pictograms, the
  compaction of the composition table, the two inference examples of the paper,
  computed from the Allen sets. The count of 808 neighbourhoods is computed, the 82
  convex relations and the sizes of the compacted tables are quoted with their page.
- `tests/test_site_freksa.py` (11 tests plus one per Python file under `py/`): the
  drawings show their relations, the lattice has the 16 links and 808 neighbourhoods,
  the examples come out as in the paper, chips sit on the middle of their arrow,
  the page is well formed and every link leads to a term. The per-file test fails
  on a backslash in an f-string expression (a `SyntaxError` before Python 3.12).

### Fixed
- Phase `site` named every file it wrote twice in the log; it now names it once
  (the functions of `build_site.py` return what they wrote, `main.py` logs it).

## v0.12.0 — S9a, Patch 15 — 2026-12-07 — `da724ae`

### Added
- Vocabulary page `docs/vocab/` and data-model page `docs/ontology/`, as for
  AMT: every term of the vocabulary with label, comment, domain and range, the
  13 Allen relations, Freksa's 15 neighbourhoods, the provenance terms, the 31
  Allen roles of the AMT file, an overview figure, and the two Turtle files of
  a run explained with examples. Linked from the header of every page.
- The vocabulary as files: `docs/vocab/alligator.ttl|rdf|jsonld` (core and both
  fragments merged) and `docs/vocab/allen.ttl|rdf|jsonld` (the roles).
- Phase `site` (`python py/main.py site`, also part of `all`), writing the
  pages and, from `deploy/redirects.json`, the redirect files in `deploy/`:
  `.htaccess` for the namespace of the roles at archaeology.link and an entry
  for `https://w3id.org/alligator/` with its README, with content negotiation
  as for AMT. They still have to be deployed (web server, pull request at
  `perma-id/w3id.org`).

### Changed
- **The Allen roles leave the namespace of the RGZM.** Roles, axioms and the
  concept of an event move from `rgzm:` (`http://rgzm.de/datingmechanism#`) to
  `allen:` (`http://archaeology.link/ontology/allen#`), without an alias. The
  AMT file of a run, `amt_allen_axioms.ttl`, `freksa_axioms.ttl` and the
  generator change; the Java reference files stay as they are and are restated
  in the tests. Files written by earlier versions or by the Java tool still use
  the old namespace and do not meet the axioms of this version (PRIMER D-28).

## v0.11.1 — S4k, Patch 14 — 2026-12-07 — `837825d`

### Fixed
- Allen chain: events with the same midpoint (Galba, Otho, Vitellius and
  Usurpator in romanempire) are neighbours too and are joined, with `=` on the
  line; before they stood without lines.

### Changed
- The button *Continue with step 3* under the output of step 2 sits at the
  right edge.

## v0.11.0 — S4k, Patch 13 — 2026-12-07 — `ade4098`

### Added
- Allen chain, a view of its own after CAA2026-alligator (`plot_allen_chain`):
  each event keeps only the relation to its nearest earlier and its nearest
  later neighbour by midpoint, drawn in that order with the relation as a chip
  on the line; thick = meets, dashed = overlaps, dotted = borders and inside,
  thin = before.
- A run of step 3 now feeds the viewer: the button *Show the result in the
  viewer* opens the reasoned graph of the dataset, and the reasoned Turtle,
  Cypher and CSV tables join its downloads.

### Changed
- The reasoned graph draws one line per ordered pair with the asserted roles
  plain and the inferred roles in brackets; it has a focus (click a node), a
  filter by weight and the three layouts of the Allen graph; loops are not
  drawn.
- The Allen graph and the reasoned graph share one layout helper.

## v0.10.2 — S4j, versions — 2026-12-07 — `d14af13`

### Changed
- Headings carry versions instead of step ids; the git tags are `v0.0.1` …
  `v0.10.2`, annotated, with the step ids in the tag message.
- The package version (`pyproject.toml`, `CITATION.cff`, `alligator.__version__`)
  is `0.10.2`; it was `0.1.0` until now.

## v0.10.1 — S4j, Patch 11 — 2026-12-07 — `c590dda`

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

## v0.10.0 — S4i, Patch 10 — 2026-12-07 — `51963f0`

### Added
- Under the output of step 2, a button carries the dataset to step 3, which
  starts AMT.engine by itself and shows a busy indicator while it works.
- The AMT Explorer of amt-engine (`dd076da`, MIT) is copied to
  `docs/amt-explorer/`, embedded in step 3 and openable in a new tab; the page
  leaves the Turtle for it in `localStorage` (`handoff.js`). Licences in
  `docs/vendor/LICENSES.md`.

## v0.9.0 — S4h, Patch 9 — 2026-12-07 — `7b2e0fb`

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

## v0.8.2 — S4g, Patch 8 — 2026-12-07 — `ec5a80a`

### Added
- Preview table of 15 visible lines with scrolling and a large 2D
  preview of the CA before the AGT is computed; zoom in the 3D plot (mouse
  wheel, double click resets).

### Changed
- The preview disappears after the run; a table in which every line is
  floating stops with a clear error in step 1; the footer no longer links the
  PRIMER; smaller 3D balls.

## v0.8.1 — S4g, Patch 7 — 2026-12-07 — `cf94ebe`

### Added
- The ADP page as reference. `<ds>_ca.txt` carries the same numbers
  (checked on the ADP example: 37 types, 8 units); sign convention `lapack`
  aligned to numpy's SVD. Step 1 shows the settings table (*Apply the
  settings*) before anything is calculated, colour-coded as on the ADP page.

## v0.8.0 — S4f, Patch 6 — 2026-12-07 — `8a5310d`

### Added
- After step 1 the page draws types and units in 2D and 3D and prints the
  calculations as the ADP page does (inertias, mass, quality, contribution,
  coordinates), with a text download. The `ca` phase writes the same text as
  `<ds>_ca.txt`.

## v0.7.1 — S4e, Patch 5 — 2026-12-07 — `f3b7ab6`

### Fixed
- The Allen graph and the semi-interval matrix, broken by a lost chart
  definition; a test guards the names `charts.js` uses.

### Changed
- Steps are tabs on the start and method pages; example files are written with
  LF endings.

## v0.7.0 — S4d, Patch 4 — 2026-12-07 — `9d27714`

### Added
- Method test and AGT format pages (originals of alligator-mt-data and
  alligator-format under `reference/`), with a format checker that runs in the
  browser.
- The start page opens empty and offers examples for both steps.

## v0.6.0 — S4c and S5, Patch 3 — 2026-12-07 — `810b6ad`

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

## v0.5.0 — S4b — 2026-12-07 — `95ff41f`

### Added
- Browser viewer in the family look (palette, type, header of the other Alpaca
  pages): timeline, Allen graph, matrices, CA plot, export as SVG, PNG and full
  screen.
- Upload of an AGT file, transformed by the same Python package under Pyodide;
  a new events output feeds the CA plot.

## v0.4.0 — S7a, S8b, S8c — 2026-12-07 — `1d9a237`

### Added
- Safe semi-interval relations after Freksa (1992), derived from the ends a
  file really gives, written next to the Allen relation in all outputs; a
  disagreement with the estimate is a warning.

### Changed
- AMT.engine 0.7.0; the AMT phase writes the minimal graph by default
  (`--entailment` for the closure); the Allen block gains `fi o o -> o` and
  three self-inverse roles; polish (licence field, lint, line endings).

## v0.3.0 — S4, S6c, S8a — 2026-12-07 — `5392d8e`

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

## v0.2.1 — S6b — 2026-08-28 — `f6c34b1`

### Fixed
- Five triples of the Allen axiom block. Two defects carried over from the Java
  tool: `q` and `e` declared self-disjoint, and every `f` turned into `fi`
  across a shared end. The reasoned graph of potterlimes drops from 144 to 122
  edges; the consistency check passes for both datasets.

## v0.2.0 — S6 — 2026-08-28 — `88891ca`

### Added
- The `amt` phase runs the AMT Turtle through AMT.engine (optional, via the
  `[amt]` extra pinned to a commit).

## v0.1.0 — S1 to S3 — 2026-08-28 — `e642dc0`

The Alligator phase is complete: core, the four non-RDF outputs and both Turtle files.


### S3 — Turtle (`e642dc0`)

- Alligator Turtle and AMT Turtle, written by a writer of our own so that the
  files are byte-stable; typed literals, `Alligator_Event`, neighbour IRIs.
  The 921 triples of Allen roles and axioms are a static Turtle file.


### S2 — outputs (`151c976`)

- The four non-RDF outputs (timeline, graph, matrices, Cypher), checked against
  the golden files of the Java tool; the two deliberate disagreements are named
  exception tables in the tests.
- Figures as SVG and 300 dpi JPEG in the relation palette of CAA2026-alligator.


### S1 — core (`092a2e3`)

- Core: AGT parser, weighted CA distances, dating of floating ends from the
  nearest fixed neighbour, Allen relation of every pair; checked against the
  reference outputs for romanempire and potterlimes.

## v0.0.1 — S0 — 2026-08-28 — `a01eb9b`

### Added
- Decisions, repository skeleton, the Java sources and golden files, dev
  requirements (pytest, ruff).

## Tags

Annotated tags, one per version, on the commit that completes it. The step ids are in the tag message. `git checkout v0.9.0` shows the state of that step.

| Tag | Commit | Step |
|---|---|---|
| `v0.0.1` | `a01eb9b` | S0: decisions, skeleton, Java sources and golden files |
| `v0.1.0` | `e642dc0` | S1-S3: core, four outputs and Turtle files, Alligator phase complete |
| `v0.2.0` | `88891ca` | S6: AMT.engine connection |
| `v0.2.1` | `f6c34b1` | S6b: correction of the Allen axiom block |
| `v0.3.0` | `5392d8e` | S4, S6c, S8a: AMT.engine 0.3, Pages viewer, Freksa vocabulary |
| `v0.4.0` | `1d9a237` | S7a, S8b, S8c: semi-intervals, AMT.engine 0.7.0 |
| `v0.5.0` | `95ff41f` | S4b: browser viewer with Pyodide upload |
| `v0.6.0` | `810b6ad` | S4c, S5: correspondence analysis, provenance, rename |
| `v0.7.0` | `9d27714` | S4d: method test and AGT format pages |
| `v0.7.1` | `f3b7ab6` | S4e: Allen graph fixed, steps as tabs |
| `v0.8.0` | `8a5310d` | S4f: plots and calculations after the CA |
| `v0.8.1` | `cf94ebe` | S4g: ADP as reference, settings table |
| `v0.8.2` | `ec5a80a` | S4g: 3D zoom, preview hidden after the run |
| `v0.9.0` | `7b2e0fb` | S4h: step 3, AMT.engine in the browser |
| `v0.10.0` | `51963f0` | S4i: step 2 to 3, AMT Explorer |
| `v0.10.1` | `c590dda` | S4j: buttons like step 1, changelog |
| `v0.10.2` | `d14af13` | S4j: versions and tags |
| `v0.11.0` | `ade4098` | S4k: Allen chain, reasoned graph fed by step 3 |
| `v0.11.1` | `837825d` | S4k: chain joins equal midpoints, button at the right |
| `v0.12.0` | `da724ae` | S9a: vocabulary and data-model pages, Allen roles leave `rgzm:` |
| `v0.13.0` | `a5863d8` | S9a: Allen and Freksa page; phase `site` logs once |
| `v0.14.0` | `19c5f0c` | S9c: Allosaurus Edition, Triceratops page, figures with PNG, menu in rows by category |
| `v0.15.0` | `7706a1d` | S9d: German pages, language link, SVG button, one content width (Patches 21 and 22 follow the tag) |
| `v0.16.0` | release commit (`git rev-parse v0.16.0`) | C2, C3: alligator-ca as the source of step 1; first release with a Zenodo DOI |
