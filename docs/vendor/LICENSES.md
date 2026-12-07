# Vendored front-end files

Copied unchanged from [`leiza-rse/alligator-app`](https://github.com/leiza-rse/alligator-app)
(MIT, Copyright (c) 2018-2022 Florian Thiery / RGZM), `docs/` at commit
`39cb596`. Nothing is loaded from a CDN: the page works offline once cloned.

| Path | What | Version | Licence |
|---|---|---|---|
| `vis/vis.js` | [vis.js](https://github.com/almende/vis), Timeline and Network in one file | 4.21.0 (2017-10-12) | Apache-2.0 **or** MIT, at your option. The notice is the header of the file |
| `vis/vis-timeline-graph2d.min.css` | stylesheet of vis.js Timeline | 4.21.0 | as above |
| `codemirror/codemirror.js`, `codemirror.css` | [CodeMirror](https://codemirror.net) | 5.3.1 | MIT, Copyright (c) Marijn Haverbeke and others; the notice is the header of each file |
| `codemirror/turtle.js` | CodeMirror mode for Turtle | 5.3.1 | MIT, as above |
| `codemirror/darcula.css` | CodeMirror theme after the IntelliJ IDEA Darcula theme | — | the header of the file names JetBrains as the origin; MIT as part of CodeMirror's `theme/` directory |
| `fonts/Cairo-Regular.ttf`, `Cairo-Bold.ttf` | [Cairo](https://github.com/Gue3bara/Cairo) | — | SIL Open Font License 1.1, Copyright 2009 The Cairo Project Authors. Full text in `fonts/OFL.txt` |

Not vendored, although `alligator-app` ships them: jQuery, `jquery.csv`,
Bootstrap and Font Awesome. The page in `../index.html` is written without
them, so there is nothing to keep up to date and nothing more to license.

Updating a file means copying it again from upstream and changing the version
and commit above; no file in this directory is edited by hand.
