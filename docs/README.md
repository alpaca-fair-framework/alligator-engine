# docs/

The static GitHub Pages site: a viewer for the results in `output/`, and a
place to transform an `*.agt` file of your own.

| Path | Kind | Notes |
|---|---|---|
| `index.html`, `assets/app.js`, `charts.js`, `figure.js`, `upload.js`, `app.css`, `.nojekyll` | authored | the page |
| `assets/palette.css`, `site.css`, `site.js`, `img/`, `vendor/roboto/` | copied | from `alpaca-fair-framework.github.io`, so that the viewer looks like the other pages of the family; licences in `vendor/LICENSES.md` |
| `vendor/` | authored, third-party | vis.js, CodeMirror, Roboto |
| `data/` | **generated** | `python py/main.py docs` copies what the page shows from `output/<dataset>/` under the same names, writes `data/index.json` and `data/alligator-engine.zip` (the package that runs in the browser) |

Rebuild after any change to `output/` or to `py/alligator/`:

    python py/main.py docs

View locally (opening `index.html` as a file is blocked by the browser's
`fetch` rules):

    python -m http.server -d docs

## What the page offers

* **Timeline**, two variants: *Bars* (the fixed part solid, an end that was
  dated from a neighbour hatched) and *Rows with CA* (the same bars, with the
  three CA coordinates of each event as strips beside them).
* **Allen graph** with filters per relation group and three layouts (force,
  circle, by time); **matrices** as heat maps; **CA plot** beside the timeline
  and the graph. A hover on an event marks it in every chart on the page.
* **Every figure** can be downloaded as SVG and as a PNG of at least 3200
  pixels, and be shown full screen.
* **Pages**: `index.html` starts empty (choose a dataset or make your own, with examples for both steps), `method-test.html` shows the Roman emperors with the current tools (one dataset, fixed by `data-dataset` on the body) and `format.html` describes the AGT format and checks a file (`format.js`). `data/examples/` and `data/originals/` are written by `build_docs.py` from `data/` and `reference/`.
* **Upload**: drop an `*.agt` file on the page. The same Python package as on
  the command line runs in the browser under Pyodide; nothing is sent anywhere.
  The reasoned AMT views need AMT.engine and exist only for the committed
  datasets.

Nothing is loaded from a CDN when the page opens. The upload fetches Pyodide
(about 10 MB, from `cdn.jsdelivr.net`) and rdflib (from PyPI) after a file has
been chosen; `?pyodide=<address>` names a mirror.
