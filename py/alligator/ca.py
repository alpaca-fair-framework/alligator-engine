"""Correspondence analysis, step 1: a table of counts and a list of dates become an AGT file.

The calculation is **not** written here. It is `alligator_ca`, the Python version of
<https://github.com/alpaca-fair-framework/alligator-ca> (the "golden" `ca.py`): the same mathematics, the
same options and the same bytes as the R package and the JavaScript module there, which are held to
the same golden files. `py/alligator_ca/` is a copy of it, written by `py/sync_alligator_ca.py` and
checked against `ORIGIN.json` by the tests; this repository does not change it.

What this module adds on top, because the page of the ADP service has it and the plain calculation
does not:

* the sign convention `lapack` (the signs R's `svd` gives; needs numpy, falls back to `maxabs` without it);
* `preview()`, the table "apply the settings" shows, line by line;
* `report()`, the printed text of the ADP page, and `plot_data()`, the points of its 2D plot;
* `counts_to_agt()` returns `report` and `plot` as well, and what is written is read back by
  `alligator.agt` before it is returned;
* the errors are `AlligatorError`, as everywhere else in this package.

Pure Python on purpose, no numpy (only `lapack` uses it where it is installed): the page runs this
module under Pyodide. Implemented in step S5 of the work plan; taken over from alligator-ca in C3.
"""

from __future__ import annotations

import csv
import functools
import math

from alligator import agt as agt_module
from alligator.core import AlligatorError
from alligator_ca import core as _core
from alligator_ca.core import (  # noqa: F401 - the names this package has always had here
    NEGLIGIBLE,
    QUOTES,
    SEPARATORS,
    Analysis,
    CaError,
    Options,
    Table,
    _apply_minima,
    _csv_arguments,
    _number,
    dates_template,
    provenance_record,
    with_provenance,
)


def _engine_errors(function):
    """`alligator_ca` raises `CaError`; the rest of this package catches `AlligatorError`."""

    @functools.wraps(function)
    def wrapper(*args, **kwargs):
        try:
            return function(*args, **kwargs)
        except CaError as error:
            raise AlligatorError(str(error)) from error

    return wrapper


read_table = _engine_errors(_core.read_table)
read_dates = _engine_errors(_core.read_dates)


@_engine_errors
def build_agt(analysis, dates, options, strict=False):
    """The AGT file; what we write must be what the next phase reads."""
    text, warnings, summary = _core.build_agt(analysis, dates, options, strict)
    agt_module.parse(text)
    return text, warnings, summary


def _lapack_reference(s: list[list[float]], r: list[float], axes: int) -> list[list[float]] | None:
    """The row coordinates as R's `svd` (LAPACK) gives them, or None without numpy.

    Only the signs are taken from it: the ADP page runs R, whose singular
    vectors carry the sign LAPACK happened to produce, and numpy calls the same
    routine. Everything else is calculated by `alligator_ca`.
    """
    try:
        import numpy
    except ImportError:
        return None
    u, d, _ = numpy.linalg.svd(numpy.array(s), full_matrices=False)
    scaled = u * d / numpy.sqrt(numpy.array(r))[:, None]
    return [[float(x) for x in line[:axes]] for line in scaled]


def _standardised_residuals(table: Table) -> tuple[list[list[float]], list[float]]:
    """S = (P - r c') / sqrt(r c') and the row masses r, as in the calculation of `alligator_ca`."""
    index_r = {name: i for i, name in enumerate(table.rows)}
    index_c = {name: j for j, name in enumerate(table.cols)}
    n = [[0.0] * len(table.cols) for _ in table.rows]
    for (kind, unit), count in table.cells.items():
        n[index_r[kind]][index_c[unit]] = count
    grand = sum(map(sum, n))
    r = [sum(line) / grand for line in n]
    c = [sum(n[i][j] for i in range(len(table.rows))) / grand for j in range(len(table.cols))]
    s = [[(n[i][j] / grand - r[i] * c[j]) / math.sqrt(r[i] * c[j]) for j in range(len(table.cols))] for i in range(len(table.rows))]
    return s, r


@_engine_errors
def analyse(table: Table, dims: int = 3, sign: str = "maxabs") -> tuple[Analysis, list[str]]:
    """Correspondence analysis of a table; returns the result and any warnings.

    `sign` is `maxabs`, `none` or `lapack`; the first two are `alligator_ca` as it is.
    """
    if sign != "lapack":
        return _core.analyse(table, dims, sign)
    analysis, warnings = _core.analyse(table, dims, "none")
    s, r = _standardised_residuals(table)
    axes = sum(1 for value in analysis.eigenvalues if value > 0)
    reference = _lapack_reference(s, r, axes)
    if reference is None:
        warnings.append("numpy is not available, so the signs follow the 'maxabs' convention instead of R's LAPACK")
        again, _ = _core.analyse(table, dims, "maxabs")
        return again, warnings
    rows = list(table.rows)
    for axis in range(axes):
        if sum(analysis.rows[name][axis] * reference[i][axis] for i, name in enumerate(rows)) < 0:
            analysis.flipped.append("xyz"[axis] if axis < 3 else str(axis + 1))
            for line in [*analysis.rows.values(), *analysis.cols.values()]:
                line[axis] = -line[axis]
    analysis.sign_used = "lapack"
    return analysis, warnings


# ---------------------------------------------------------------------------
# what "apply the settings" shows: the file, line by line, and what was made of it
# ---------------------------------------------------------------------------
PREVIEW_LINES = 5000  # the table of the page stops here; the counts are of the whole file


def preview(text: str, options: Options, limit: int = PREVIEW_LINES) -> dict:
    """Read the counts as the settings say and report, for every line, what became of it.

    This is the table the ADP page shows before the calculation: the line as it
    is in the file, and beside it its cells, each marked as a heading (`head`),
    as used (`used`), as dropped by the minimum conditions (`dropped`), as not
    a number (`error`), as overwritten by a later line (`repeat`) or as nothing
    to count (`plain`). It does not raise on a bad cell; the cell is marked.
    """
    raw_lines = [line for line in text.lstrip("\ufeff").splitlines() if line.strip()]
    parsed: list[list[str]] = []
    for raw in raw_lines:
        row = next(csv.reader([raw], **_csv_arguments(options)), [])
        parsed.append([cell.strip() for cell in row])
    notes: list[str] = []
    marks: list[list[list[str]]] = []  # per line: [text, status] per cell
    entries: list[tuple[str, str, float, int, int]] = []  # type, unit, count, line, cell

    if options.layout == "matrix":
        header = options.header is not False
        names = parsed[0][1:] if (parsed and header) else [f"unit{i + 1}" for i in range(len(parsed[0]) - 1)] if parsed else []
        for index, cells in enumerate(parsed):
            if header and index == 0:
                marks.append([[cell, "head"] for cell in cells])
                continue
            line_marks = [[cells[0] if cells else "", "plain"]] + [[cell, "plain"] for cell in cells[1:]]
            for position, (name, cell) in enumerate(zip(names, cells[1:]), start=1):
                count = _number(cell) if cell else 0.0
                if count is None:
                    line_marks[position][1] = "error"
                elif count > 0:
                    entries.append((cells[0], name, count, index, position))
            marks.append(line_marks)
    elif options.layout == "list":
        header = options.header
        if header is None:
            header = bool(parsed) and len(parsed[0]) >= 3 and _number(parsed[0][2]) is None
        for index, cells in enumerate(parsed):
            if header and index == 0:
                marks.append([[cell, "head"] for cell in cells])
                continue
            if len(cells) < 3:
                marks.append([[cell, "error"] for cell in cells] or [["", "error"]])
                continue
            line_marks = [[cells[0], "plain"], [cells[1], "plain"], [cells[2], "plain"]] + [[cell, "plain"] for cell in cells[3:]]
            count = _number(cells[2])
            if count is None:
                line_marks[2][1] = "error"
            elif count > 0:
                entries.append((cells[0], cells[1], count, index, 2))
            marks.append(line_marks)
    else:
        raise AlligatorError(f"unknown layout {options.layout!r}: use 'list' or 'matrix'")

    if options.swap:
        entries = [(unit, kind, count, index, position) for kind, unit, count, index, position in entries]

    totals: dict[tuple[str, str], float] = {}
    last: dict[tuple[str, str], int] = {}
    for number, (kind, unit, count, _, _) in enumerate(entries):
        key = (kind, unit)
        totals[key] = totals[key] + count if (key in totals and options.duplicates == "sum") else count
        last[key] = number
    read = len(totals)
    kept, discarded = _apply_minima(totals, options.min_types, options.min_units)

    for number, (kind, unit, _, index, position) in enumerate(entries):
        key = (kind, unit)
        status = "repeat" if (options.duplicates == "last" and last[key] != number) else ("used" if key in kept else "dropped")
        marks[index][position][1] = status
        if options.layout == "matrix":
            # the type in the first cell is used when any of its cells is
            first = marks[index][0]
            if status == "used" or first[1] == "plain":
                first[1] = status
    if options.layout == "list":
        for number, (kind, unit, _, index, position) in enumerate(entries):
            status = marks[index][position][1]
            marks[index][0][1] = marks[index][1][1] = status
        if options.swap:
            for line in marks:
                if len(line) >= 2 and line[0][1] != "head":
                    line[0], line[1] = line[1], line[0]
    if options.layout == "list" and options.swap and marks and header:
        marks[0][0], marks[0][1] = marks[0][1], marks[0][0]

    repeated = sum(1 for number, (kind, unit, *_rest) in enumerate(entries) if last[(kind, unit)] != number)
    if repeated:
        notes.append(f"{repeated} line(s) repeat a type/unit pair; the counts are " + ("added up" if options.duplicates == "sum" else "overwritten by the last one, as the R script does"))
    lines = [
        {"n": number, "raw": raw_lines[number - 1], "cells": marks[number - 1]}
        for number in range(1, min(len(marks), limit) + 1)
    ]
    return {
        "lines": lines,
        "total_lines": len(marks),
        "entries": read,
        "kept": len(kept),
        "types": len({kind for kind, _ in kept}),
        "units": len({unit for _, unit in kept}),
        "min_types": options.min_types,
        "min_units": options.min_units,
        "errors": sum(1 for line in marks for _, status in line if status == "error"),
        "notes": notes,
    }


# ---------------------------------------------------------------------------
# the printed calculations and the data of the plots
# ---------------------------------------------------------------------------
REPORT_WIDTH = 110  # the data matrix is cut into blocks of columns that fit this


def _fixed(value: float, digits: int, signed: bool = False) -> str:
    """A number with fixed decimals, never "-0.0000"; `signed` leaves a blank where a plus would be."""
    text = f"{value:.{digits}f}"
    if float(text) == 0.0:
        text = text.lstrip("-")
    return (" " + text) if signed and not text.startswith("-") else text


def _count(value: float) -> str:
    return str(int(value)) if float(value).is_integer() else f"{value:g}"


def _clip(name: str, width: int = 40) -> str:
    return name if len(name) <= width else name[: width - 3] + "..."


def _appearance(table: Table) -> tuple[list[str], list[str]]:
    """Types and units in the order the file first names them, which is the order the ADP page prints."""
    return list(dict.fromkeys(kind for kind, _ in table.cells)), list(dict.fromkeys(unit for _, unit in table.cells))


def _matrix_blocks(table: Table) -> list[str]:
    rows, cols = _appearance(table)
    label = max([len(_clip(name)) for name in rows] + [5])
    cells = {key: _count(value) for key, value in table.cells.items()}
    widths = {unit: max([len(_clip(unit, 18))] + [len(cells.get((kind, unit), "0")) for kind in rows]) + 2 for unit in cols}
    blocks: list[str] = []
    start = 0
    while start < len(cols):
        stop, used = start, label
        while stop < len(cols) and (stop == start or used + widths[cols[stop]] <= REPORT_WIDTH):
            used += widths[cols[stop]]
            stop += 1
        units = cols[start:stop]
        lines = [" " * label + "".join(_clip(unit, 18).rjust(widths[unit]) for unit in units)]
        for kind in rows:
            lines.append(_clip(kind).ljust(label) + "".join(cells.get((kind, unit), "0").rjust(widths[unit]) for unit in units))
        blocks.append("\n".join(lines))
        start = stop
    return blocks


def _point_table(title: str, names: list[str], coords: dict, mass: dict, inertia: dict, eigenvalues: list[float], total: float, dims: int) -> list[str]:
    """The rows or columns as the R package `ca` prints them: per mille, principal coordinates."""
    width = max([len(_clip(name)) for name in names] + [4])
    head = f"{'':>3}   {'name'.ljust(width)}   mass  qlt  inr " + "".join(f"|  k={k + 1}  cor  ctr " for k in range(dims))
    lines = [title, head.rstrip()]
    for number, name in enumerate(names, 1):
        point = coords[name]
        cells = []
        explained = 0.0  # the quality is the rounded sum, not the sum of the rounded correlations
        for k in range(dims):
            share = mass[name] * point[k] ** 2
            cor = round(1000 * share / inertia[name]) if inertia[name] > 0 else 0
            ctr = round(1000 * share / eigenvalues[k]) if eigenvalues[k] > 0 else 0
            explained += share / inertia[name] if inertia[name] > 0 else 0.0
            cells.append(f"|{round(1000 * point[k]):>6} {cor:>4} {ctr:>4} ")
        quality = round(1000 * explained)
        share_inertia = round(1000 * inertia[name] / total) if total > 0 else 0
        lines.append(f"{number:>3} | {_clip(name).ljust(width)} | {round(1000 * mass[name]):>4} {quality:>4} {share_inertia:>4} " + "".join(cells) + "|")
    return lines


def report(table: Table, analysis: Analysis, options: Options, counts_text: str = "", name: str = "mydata") -> str:
    """What the ADP page prints after a run, as plain text.

    The settings, the table after the minimum conditions, the principal
    inertias, the rows and columns with mass, quality, inertia, coordinate,
    correlation and contribution (per mille, as the R package `ca` prints
    them), the coordinates of the 3D view and the file as it was read.
    No clock and no path: the same input gives the same text.
    """
    dims = options.dims
    digits = options.precision
    spectrum = analysis.spectrum
    total = sum(spectrum) or 1.0
    lines = [f"Correspondence analysis: {name}", ""]
    lines += [
        "Settings:",
        f"  layout of the counts   {options.layout}" + ("  (type and unit swapped)" if options.swap else ""),
        f"  field separator        {options.separator!r}   text delimiter {options.quote!r}   header line {options.header if options.header is not None else 'detected'}",
        f"  minimum for types      {options.min_types}   minimum for units {options.min_units}",
        f"  repeated pairs         {options.duplicates}   sign convention {analysis.sign_used or options.sign}",
        f"  entries in the file    {table.read}   after the minimum conditions {table.kept}",
        f"  types {len(table.rows)}   units {len(table.cols)}   total inertia {_fixed(analysis.inertia, 6)}",
    ]
    if table.discarded:
        kinds = [item.get("kind") for item in table.discarded]
        lines.append(f"  left out by the minimum conditions: {kinds.count('type')} type(s), {kinds.count('unit')} unit(s)")
    lines += ["", "Data matrix (types in rows, units in columns, after the minimum conditions):", ""]
    lines.append("\n\n".join(_matrix_blocks(table)))
    lines += ["", "Principal inertias (eigenvalues):", "", " dim    value      %   cum%   scree plot"]
    running = 0.0
    for number, value in enumerate(spectrum, 1):
        percent = 100.0 * value / total
        running += percent
        lines.append(f" {number:<5}{_fixed(value, 6):>10}{percent:>7.1f}{min(running, 100.0):>7.1f}   {'*' * round(percent / 4)}")
    lines.append(f"        -------- -----\n Total: {_fixed(analysis.inertia, 6)} 100.0")
    eig = analysis.eigenvalues
    order_rows, order_cols = _appearance(table)
    lines += [
        "",
        "Rows and columns, as the ADP page prints them: mass, qlt, inr and the coordinates are per mille. qlt is the",
        "quality over the two axes shown, inr the share of the total inertia, k=n the principal coordinate on axis n,",
        "cor its squared correlation with the axis and ctr its contribution to the axis. The third axis is in the",
        "coordinates of the 3D view below. The signs follow the sign convention above.",
    ]
    lines += [""] + _point_table("Rows (types):", order_rows, analysis.rows, analysis.row_mass, analysis.row_inertia, eig, total, min(dims, 2))
    lines += [""] + _point_table("Columns (units):", order_cols, analysis.cols, analysis.col_mass, analysis.col_inertia, eig, total, min(dims, 2))
    lines += ["", "Coordinates for the 3D view (axes 1, 2, 3):", ""]
    for title, points, order in (("Rows:", analysis.rows, order_rows), ("Columns:", analysis.cols, order_cols)):
        lines.append(title)
        lines.append(str(len(points)))
        for point_name in order:
            point = points[point_name]
            # the ADP page prints the types with four decimals and the units with three
            places = digits if title == "Rows:" else max(digits - 1, 1)
            values = "\t".join(f'"{_fixed(point[k] if k < len(point) else 0.0, places, signed=True)}"' for k in range(3))
            lines.append(f'"{point_name}"\t{values}')
    if counts_text.strip():
        lines += ["", "Your uploaded file:", "", counts_text.replace("\r\n", "\n").strip("\n")]
    return "\n".join(lines) + "\n"


def plot_data(analysis: Analysis, precision: int = 4) -> dict:
    """The points and the share of each axis, for the 2D and 3D plots of the page."""
    def points(found: dict) -> list[dict]:
        out = []
        for name, point in found.items():
            padded = list(point) + [0.0] * (3 - len(point))
            out.append({"name": name, **{axis: round(padded[k], precision) + 0.0 for k, axis in enumerate("xyz")}})
        return out

    total = sum(analysis.spectrum) or 1.0
    return {
        "types": points(analysis.rows),
        "units": points(analysis.cols),
        "percent": [round(100.0 * value / total, 1) for value in analysis.eigenvalues],
    }


# ---------------------------------------------------------------------------
# everything in one call
# ---------------------------------------------------------------------------
def counts_to_agt(counts: str, dates: str, options: Options | None = None, *, dates_separator: str | None = None, strict: bool = False, name: str | None = None) -> dict:
    """Everything in one call: the text of the counts and the dates in, an AGT file out.

    As `alligator_ca.counts_to_agt`, plus `report` and `plot` (the text and the 2D points of the ADP page).
    """
    options = options or Options()
    table = read_table(counts, options)
    analysis, warnings = analyse(table, options.dims, options.sign)
    summary = {
        "entries": table.read,
        "kept": table.kept,
        "types": len(table.rows),
        "units": len(table.cols),
        "inertia": round(analysis.inertia, 6),
    }
    extras = {"report": report(table, analysis, options, counts, name or "mydata"), "plot": plot_data(analysis, options.precision)}
    if not dates.strip():
        names = sorted(analysis.cols if options.coords == "col" else analysis.rows if options.coords == "row" else {**analysis.rows, **analysis.cols})
        return {
            "agt": "", "dates_template": dates_template(names, options.floating_value),
            "warnings": warnings + table.notes, "summary": summary, "provenance": None, **extras,
        }
    parsed = read_dates(dates, dates_separator)
    text, more, extra = build_agt(analysis, parsed, options, strict)
    summary.update(extra)
    points = {}
    if options.coords in ("row", "both"):
        points.update(analysis.rows)
    if options.coords in ("col", "both"):
        points.update(analysis.cols)
    dated = {item["name"] for item in parsed}
    record = provenance_record(
        counts, dates, options, table, analysis, summary,
        left_out=sorted(dated - set(points)), undated=sorted(set(points) - dated), name=name,
    )
    return {
        "agt": with_provenance(text, record) if options.embed else text,
        "dates_template": "",
        "warnings": warnings + table.notes + more,
        "summary": summary,
        "provenance": record,
        **extras,
    }




# ---------------------------------------------------------------------------
# the command line: shared by `py/main.py ca` and `py/ca/ca.py`
# ---------------------------------------------------------------------------
def add_arguments(group) -> None:
    """The switches of the ADP page and of the R script, as options."""
    group.add_argument("--layout", choices=["list", "matrix"], default="list", help="a list of type, unit, incidences, or a matrix")
    group.add_argument("--sep", choices=list(SEPARATORS), default="tab", help="field separator of the counts")
    group.add_argument("--quote", choices=list(QUOTES), default="double", help="text delimiter of the counts")
    group.add_argument("--header", action=_Boolean, default=None, help="the counts start with a header line (default: look at the first line)")
    group.add_argument("--swap", action="store_true", help="swap type and unit")
    group.add_argument("--min-types", type=int, default=1, help="a type must occur in at least this many units")
    group.add_argument("--min-units", type=int, default=1, help="a unit must hold at least this many types")
    group.add_argument("--duplicates", choices=["last", "sum"], default="last", help="a type/unit pair that occurs twice: the last count (as the R script) or the sum")
    group.add_argument("--coords", choices=["col", "row", "both"], default="both", help="which points go into the AGT file; 'col' is what the R script does")
    group.add_argument("--sign-convention", choices=["maxabs", "lapack", "none"], default="maxabs", help="how the sign of an axis is fixed: largest coordinate positive, as R's LAPACK gives it (needs numpy; what the ADP page shows), or as calculated")
    group.add_argument("--weights", choices=["eigen", "equal"], default="eigen", help="metadata line 3: the eigenvalues, or 1.0|1.0|1.0")
    group.add_argument("--precision", type=int, default=4, help="decimals of the coordinates")
    group.add_argument("--no-provenance", action="store_true", help="leave the provenance record out of the AGT file (older readers stop at a line they do not know)")
    group.add_argument("--dates-sep", choices=list(SEPARATORS), default=None, help="separator of the dates (default: look at the header)")


class _Boolean:  # a tiny BooleanOptionalAction that exists on every supported Python
    def __new__(cls, option_strings, dest, **kwargs):
        import argparse

        class Action(argparse.Action):
            def __init__(self, option_strings, dest, default=None, help=None):
                names = list(option_strings) + [o.replace("--", "--no-", 1) for o in option_strings]
                super().__init__(names, dest, nargs=0, default=default, help=help)

            def __call__(self, parser, namespace, values, option_string=None):
                setattr(namespace, self.dest, not option_string.startswith("--no-"))

        return Action(option_strings, dest, **kwargs)


def options_from(args, floating_value=None) -> Options:
    return Options(
        layout=args.layout,
        separator=SEPARATORS[args.sep],
        quote=QUOTES[args.quote],
        header=args.header,
        swap=args.swap,
        min_types=args.min_types,
        min_units=args.min_units,
        duplicates=args.duplicates,
        coords=args.coords,
        sign=args.sign_convention,
        weights=args.weights,
        precision=args.precision,
        embed=not args.no_provenance,
        floating_value=(str(int(floating_value)) if floating_value is not None and float(floating_value).is_integer() else str(floating_value)) if floating_value is not None else "9999",
    )
