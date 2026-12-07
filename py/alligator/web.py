"""The same transformation, called from a browser.

`docs/` runs this module under Pyodide when somebody drops an `*.agt` file on
the page: the text goes in, the files the `alligator` phase would have written
come out, and the page shows them with the views it uses for the committed
results. Nothing is sent anywhere.

Only what needs no engine is offered: the timeline, the graph, the three
matrices, the events, Cypher and both Turtle files. The reasoned graph needs
AMT.engine and its SHACL and OWL stack, which Pyodide does not carry, so an
upload has no "reasoned" views (PRIMER, A4).

The function is plain Python on purpose -- no `js` import, no Pyodide API -- so
a test can call it and compare its answer with the files `python py/main.py
alligator` writes for the same input.

Implemented in step S4b of the work plan.
"""

from __future__ import annotations

import json
import tempfile
from pathlib import Path

from alligator import agt as agt_module
from alligator.core import AlligatorError, calculate, parse_formats, write

#: What a browser run writes. `img` needs matplotlib and the figures are meant
#: for paper and slides, not for the screen; `amt` is the weighted Turtle that
#: AMT.engine reads and costs nothing to write.
FORMATS = "timeline,graph,matrix,cypher,ttl,amt,events"

#: Text encodings the page offers for download are UTF-8 everywhere.
ENCODING = "utf-8"


def transform(
    text: str,
    name: str = "upload",
    *,
    floating_value: float | None = None,
    weights: tuple[float, float, float] | None = None,
    strict: bool = False,
) -> dict:
    """Transform the text of an AGT file.

    Returns `{"name", "files": {relative name: text}, "warnings": [...]}`. The
    relative names are the ones the `alligator` phase writes below
    `output/<name>/`. An unreadable file raises `AlligatorError` or `AgtError`
    with a message the page shows as it stands.
    """
    parsed = agt_module.parse(text)
    result = calculate(
        parsed, floating_value=floating_value, weights=weights, strict=strict
    )
    with tempfile.TemporaryDirectory() as scratch:
        root = Path(scratch)
        written = write(result, root, name, parse_formats(FORMATS))
        files = {
            path.relative_to(root).as_posix(): path.read_text(encoding=ENCODING)
            for path in sorted(written)
        }
    return {"name": name, "files": files, "warnings": list(result.warnings)}


def transform_json(text: str, name: str = "upload", **options) -> str:
    """`transform`, serialised: what crosses from Python to JavaScript.

    A failure comes back as `{"error": message}` and not as an exception, so the
    page does not have to unpick a Python traceback out of a JsException.
    """
    try:
        return json.dumps(transform(text, name, **options), ensure_ascii=False)
    except (AlligatorError, agt_module.AgtError) as error:
        return json.dumps({"error": str(error)}, ensure_ascii=False)
