# Vendored front-end files

Nothing is loaded from a CDN when the page opens: it works offline once cloned.
The one exception is the upload, which fetches Pyodide and rdflib when somebody
chooses a file (`assets/upload.js`).

## Third-party files in `vendor/`

Copied unchanged from [`leiza-rse/alligator-app`](https://github.com/leiza-rse/alligator-app)
(MIT, Copyright (c) 2018-2022 Florian Thiery / RGZM), `docs/` at commit
`39cb596`.

| Path | What | Version | Licence |
|---|---|---|---|
| `vis/vis.js` | [vis.js](https://github.com/almende/vis), Timeline and Network in one file; the page uses the Network | 4.21.0 (2017-10-12) | Apache-2.0 **or** MIT, at your option. The notice is the header of the file |
| `vis/vis-timeline-graph2d.min.css` | stylesheet of vis.js Timeline | 4.21.0 | as above |
| `codemirror/codemirror.js`, `codemirror.css` | [CodeMirror](https://codemirror.net) | 5.3.1 | MIT, Copyright (c) Marijn Haverbeke and others; the notice is the header of each file |
| `codemirror/turtle.js` | CodeMirror mode for Turtle | 5.3.1 | MIT, as above |

## Copied from the Alpaca FAIR Framework

From [`alpaca-fair-framework/alpaca-fair-framework.github.io`](https://github.com/alpaca-fair-framework/alpaca-fair-framework.github.io)
(`docs/` at commit `6a22d2e`), so that the viewer looks like the other pages of
the family. They are copies, not links, and are changed there, not here.

| Path | What | Licence |
|---|---|---|
| `assets/palette.css` | the colours, generated from `design/palette.yaml` of `amt-engine` ("Do not edit") | MIT |
| `assets/site.css`, `assets/site.js` | shared style, light and dark mode, language switch | MIT |
| `assets/img/alligator.png` | the Alligator mascot, an own design of the author | MIT |
| `vendor/roboto/*.woff2`, `LICENSE` | [Roboto](https://github.com/googlefonts/roboto-classic), Latin and Latin-ext, 400, 500 and 700 | SIL Open Font License 1.1, Copyright 2011 The Roboto Project Authors. Text in `roboto/LICENSE` |

`assets/img/alligator-small.png` is that mascot scaled down to 96 pixels for the
header and the favicon.

## Fetched at run time, only for an upload

| What | From | Licence |
|---|---|---|
| [Pyodide](https://pyodide.org) 0.27.7 | `cdn.jsdelivr.net/pyodide/v0.27.7/full/` (or the address in `?pyodide=`) | MPL-2.0 |
| [rdflib](https://rdflib.readthedocs.io) | PyPI, through micropip | BSD-3-Clause |

Updating a file means copying it again from upstream and changing the version
and commit above; no file in `vendor/` is edited by hand.

## The AMT Explorer (`docs/amt-explorer/`)

A copy of the Explorer of [`alpaca-fair-framework/amt-engine`](https://github.com/alpaca-fair-framework/amt-engine)
(`docs/explorer/`, `docs/js/`, `docs/vendor/`, `docs/assets/` at commit `dd076da`, MIT), so that step 3 of the page can show
the Turtle it reasoned over in the same viewer, in the page and in a new tab. The files are copied unchanged; what is ours
is `index.html` (the paths of the copy, and two script lines) and `handoff.js`, which lets the Explorer start with the
Turtle that the page leaves in `localStorage` (`alligator.amt.handoff`) instead of its own example. The libraries come with
their licence files, as in the amt-engine; the Materialize fonts are left out (the page falls back to the system font).

| Path | What | Version | Licence |
|---|---|---|---|
| `amt-explorer/js/amt.js`, `amt-reasoner.js`, `amt-render.js`, `amt-export.js` | the Explorer | AMT.engine 0.7.0 | MIT (`js/LICENSE`) |
| `amt-explorer/vendor/n3/n3.min.js` | [N3.js](https://github.com/rdfjs/N3.js), parses Turtle | 1.17.2 | MIT |
| `amt-explorer/vendor/vis/vis.min.js`, `vis.min.css` | [vis](https://github.com/almende/vis), draws the graph | 4.20.0 | MIT or Apache-2.0 |
| `amt-explorer/vendor/jquery/jquery.min.js` | [jQuery](https://jquery.com) | 1.12.4 | MIT |
| `amt-explorer/vendor/jquery-ui/` | [jQuery UI](https://jqueryui.com) | 1.12.1 | MIT |
| `amt-explorer/vendor/materialize/` | [Materialize](https://github.com/Dogfalo/materialize), css and js | 0.100.2 | MIT |
| `amt-explorer/vendor/material-icons/` | [Material Icons](https://github.com/marella/material-icons) | 1.13.12 | Apache-2.0 |
| `amt-explorer/assets/palette.css`, `assets/img/amt-penguin*.png` | colours and the AMT penguin | | MIT |
