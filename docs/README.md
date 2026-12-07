# docs/

The static GitHub Pages site: a viewer for the results in `output/`.

| Path | Kind | Notes |
|---|---|---|
| `index.html`, `assets/`, `.nojekyll` | authored | the page |
| `vendor/` | authored, third-party | vis.js, CodeMirror, Cairo; licences in `vendor/LICENSES.md` |
| `data/` | **generated** | `python py/main.py docs` copies what the page shows from `output/<dataset>/` under the same names and writes `data/index.json` |

Rebuild after any change to `output/`:

    python py/main.py docs

View locally (opening `index.html` as a file is blocked by the browser's
`fetch` rules):

    python -m http.server -d docs

Nothing is loaded from a CDN. Built in step S4 of the work plan — see
`PRIMER.md`, part C.
