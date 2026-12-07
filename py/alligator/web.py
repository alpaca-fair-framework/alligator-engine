"""The same transformation, called from a browser.

`docs/` runs this module under Pyodide when somebody drops an `*.agt` file on
the page: the text goes in, the files the `alligator` phase would have written
come out, and the page shows them with the views it uses for the committed
results. Nothing is sent anywhere.

Step 1, `ca`, turns a table of counts and a list of dates into the AGT file
that step 2 reads (step S5). Step 2 offers only what needs no engine: the timeline, the graph, the three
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


#: The settings of step 1 as the page names them (the ADP's own wording where it
#: has one) and the names `alligator.ca.Options` uses.
CA_KEYS = {
    "layout": "layout", "header": "header", "swap": "swap", "min_types": "min_types",
    "min_units": "min_units", "duplicates": "duplicates", "coords": "coords",
    "sign": "sign", "weights": "weights", "precision": "precision",
}


def _ca_options(settings: dict):
    """The settings of the page (`sep`, `quote`, `sign`, ...) as `ca.Options`."""
    from alligator import ca as ca_module

    options = ca_module.Options()
    for key, name in CA_KEYS.items():
        if key in settings and settings[key] is not None:
            setattr(options, name, settings[key])
    if settings.get("sep"):
        options.separator = ca_module.SEPARATORS[settings["sep"]]
    if settings.get("quote"):
        options.quote = ca_module.QUOTES[settings["quote"]]
    if settings.get("floating_value"):
        options.floating_value = str(settings["floating_value"])
    return options


def ca_preview(counts: str, settings: dict | None = None) -> dict:
    """What "apply the settings" shows on the ADP page: every line of the counts and what became of it."""
    from alligator import ca as ca_module

    options = _ca_options(settings or {})
    answer = ca_module.preview(counts, options)
    # the large 2D plot shown with the table, before anything else is calculated
    try:
        table = ca_module.read_table(counts, options)
        analysis, warnings = ca_module.analyse(table, options.dims, options.sign)
        answer["plot"] = ca_module.plot_data(analysis, options.precision)
        answer["notes"] = list(answer["notes"]) + warnings
    except AlligatorError as error:
        answer["plot"] = None
        answer["notes"] = list(answer["notes"]) + [str(error)]
    return answer


def ca_preview_json(counts: str, settings: dict | None = None) -> str:
    """`ca_preview`, serialised, with a failure as `{"error": message}`."""
    try:
        return json.dumps(ca_preview(counts, settings), ensure_ascii=False)
    except (AlligatorError, agt_module.AgtError) as error:
        return json.dumps({"error": str(error)}, ensure_ascii=False)


def ca(counts: str, dates: str = "", settings: dict | None = None) -> dict:
    """Step 1: a table of counts and the dates become an AGT file.

    Returns `{"agt", "dates_template", "warnings", "summary", "report", "plot"}`.
    Without dates the AGT text is empty and `dates_template` is a `dates.csv` to
    fill in; the report and the plot are there in both cases.
    """
    from alligator import ca as ca_module

    settings = settings or {}
    options = _ca_options(settings)
    separator = ca_module.SEPARATORS[settings["dates_sep"]] if settings.get("dates_sep") else None
    name = settings.get("name") or "mydata"
    answer = ca_module.counts_to_agt(counts, dates, options, dates_separator=separator, name=name)
    if answer["provenance"] is not None:
        from alligator import ids
        from alligator.outputs import provenance

        event_ids = [ids.event_id(row) for row in agt_module.parse(answer["agt"]).rows]
        record = json.loads(json.dumps(answer["provenance"], sort_keys=True))
        answer["provenance_json"] = json.dumps(record, indent=2, ensure_ascii=False) + "\n"
        answer["provenance_ttl"] = provenance.prefixed(provenance.turtle(record, event_ids))
    return answer


def ca_json(counts: str, dates: str = "", settings: dict | None = None) -> str:
    """`ca`, serialised, with a failure as `{"error": message}`."""
    try:
        return json.dumps(ca(counts, dates, settings), ensure_ascii=False)
    except (AlligatorError, agt_module.AgtError) as error:
        return json.dumps({"error": str(error)}, ensure_ascii=False)


def check(text: str) -> dict:
    """What an AGT file says about itself, for the format page.

    Reads it the way the engine does and reports the header, every line, the
    provenance record if there is one, and what looks odd. A file that cannot
    be read is an error with the message the engine gives.
    """
    parsed = agt_module.parse(text)
    notes: list[str] = []
    if "\r\n" in text:
        notes.append("the lines end in CR+LF, as the Java format description has it; the engine reads LF as well")
    names = [row.name for row in parsed.rows]
    for name in sorted({n for n in names if names.count(n) > 1}):
        notes.append(f"the name {name!r} occurs more than once")
    rows = [
        {
            "name": row.name, "x": row.x, "y": row.y, "z": row.z,
            "from": row.start, "to": row.end, "fixed": row.flag,
        }
        for row in parsed.rows
    ]
    if parsed.provenance is not None:
        notes.append("has a #provenance block: the Java reader stops at that line")
    return {
        "floating_value": parsed.floating_raw,
        "use_ca_values": parsed.use_weights,
        "weights": parsed.weights_raw,
        "header": list(parsed.header),
        "events": len(rows),
        "rows": rows,
        "provenance": parsed.provenance,
        "notes": notes,
    }


def check_json(text: str) -> str:
    """`check`, serialised, with a failure as `{"error": message}`."""
    try:
        return json.dumps(check(text), ensure_ascii=False)
    except (AlligatorError, agt_module.AgtError) as error:
        return json.dumps({"error": str(error)}, ensure_ascii=False)


# ---------------------------------------------------------------------------
# step 3: AMT.engine over the weighted Turtle of step 2
# ---------------------------------------------------------------------------
def _stub_optional_modules() -> list[str]:
    """Stand in for `pyshacl` and `pyvis` where they cannot be installed (Pyodide).

    The engine imports both at module level, but needs `pyshacl` only to validate and
    `pyvis` only for the HTML export. Returns what had to be stubbed.
    """
    import importlib
    import sys
    import types

    stubbed = []
    try:
        importlib.import_module("pyshacl")
    except ImportError:
        module = types.ModuleType("pyshacl")
        module.validate = None  # type: ignore[attr-defined]
        sys.modules["pyshacl"] = module
        stubbed.append("pyshacl")
    try:
        importlib.import_module("pyvis.network")
    except ImportError:
        package = types.ModuleType("pyvis")
        network = types.ModuleType("pyvis.network")
        network.Network = object  # type: ignore[attr-defined]
        package.network = network  # type: ignore[attr-defined]
        sys.modules["pyvis"] = package
        sys.modules["pyvis.network"] = network
        stubbed.append("pyvis")
    return stubbed


def amt(ttl: str, name: str = "mydata", settings: dict | None = None) -> dict:
    """Run AMT.engine over the AMT Turtle: `{"name", "files", "log", "validated", "notes"}`.

    `files` maps a file name to its text (reasoned Turtle, Cypher, nodes and edges as CSV,
    and the run report). Settings: `minimal` (default true: an inferred edge is dropped when a
    finer role already relates the pair) and `validate` (default true; skipped, with a note, when
    pyshacl is not there).
    """
    import contextlib
    import io

    settings = settings or {}
    stubbed = _stub_optional_modules()
    try:
        from amt.runner import run_all
    except ImportError as error:
        raise AlligatorError(f"AMT.engine is not available here: {error}") from error
    want_validation = settings.get("validate", True)
    can_validate = "pyshacl" not in stubbed
    notes = []
    if want_validation and not can_validate:
        notes.append("pyshacl is not available here, so the SHACL validation was skipped")
    safe = "".join(c if c.isalnum() or c in "_-" else "_" for c in name) or "mydata"
    log = io.StringIO()
    with tempfile.TemporaryDirectory() as scratch:
        root = Path(scratch)
        source = root / f"{safe}.ttl"
        source.write_text(ttl, encoding=ENCODING)
        out = root / "amt"
        with contextlib.redirect_stdout(log):
            try:
                run_all(
                    source, out,
                    validate=bool(want_validation and can_validate),
                    minimal=bool(settings.get("minimal", True)),
                    export_html_=False,
                )
            except Exception as error:  # the engine's own errors carry the useful message
                raise AlligatorError(f"AMT.engine stopped: {error}\n{log.getvalue()[-1500:]}") from error
        files = {
            path.name: path.read_text(encoding=ENCODING)
            for path in sorted(out.iterdir())
            if path.is_file() and path.suffix in (".ttl", ".cypher", ".csv", ".md")
        }
    edges = files.get(f"{safe}.edges.csv", "").strip().splitlines()
    if len(edges) <= 1:
        notes.append("the file holds no AMT relations, so there is nothing to reason over")
    return {
        "name": safe, "files": files, "log": log.getvalue()[:4000],
        "validated": bool(want_validation and can_validate), "notes": notes,
    }


def amt_json(ttl: str, name: str = "mydata", settings: dict | None = None) -> str:
    """`amt`, serialised, with a failure as `{"error": message}`."""
    try:
        return json.dumps(amt(ttl, name, settings), ensure_ascii=False)
    except (AlligatorError, agt_module.AgtError) as error:
        return json.dumps({"error": str(error)}, ensure_ascii=False)
