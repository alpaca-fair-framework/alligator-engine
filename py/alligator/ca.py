"""Correspondence analysis: a table of counts and a list of dates become an AGT file.

Ported from the R script of the ADP service (`alligator-ca/R/2021-05-27_ca_script.R`
by Allard Mees, <https://www4.leiza.de/adp/>, "Korrespondenzanalyse"), which
calls FactoMineR's `CA()` and writes the coordinates of the columns beside the
dates. What the script hard-codes is a parameter here, and the settings of the
ADP page (field separator, text delimiter, header line, swap type and unit,
minimum number for types and for units) are the same switches.

Pure Python on purpose, no numpy: the page runs this module under Pyodide, and
a package that needs nothing but the standard library is a download of a few
kilobytes instead of several megabytes. The singular value decomposition is
done through the eigenvalues of the smaller of `S'S` and `SS'` with Jacobi
rotations; the tables of archaeology are a few hundred rows by a few dozen
columns, where that is exact to about twelve digits and quick enough.

What is computed (Benzécri; the same as FactoMineR):

    P = N / sum(N)                          correspondence matrix
    r, c = row sums, column sums of P       masses
    S = (P - r c') / sqrt(r c')             standardised residuals
    S = U d V'                              singular value decomposition
    eigenvalue_k = d_k ** 2                 inertia of axis k
    rows:    F = U d / sqrt(r)              principal coordinates
    columns: G = V d / sqrt(c)

Singular vectors have no sign, and R and numpy return them mirrored at will.
Only distances enter the dating, and distances do not change under a mirror, but
the bytes of the file do. `--sign-convention maxabs` (the default) therefore
turns every axis so that its coordinate of greatest absolute value is positive.

Implemented in step S5 of the work plan.
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import math
from dataclasses import dataclass, field

from alligator import agt as agt_module
from alligator.core import AlligatorError

SEPARATORS = {"tab": "\t", "comma": ",", "semicolon": ";", "space": " "}
QUOTES = {"double": '"', "single": "'", "none": ""}

#: Eigenvalues below this share of the first one are zero for our purposes:
#: the trivial axis of a correspondence analysis, or a rank-deficient table.
NEGLIGIBLE = 1e-12


@dataclass
class Options:
    """What the ADP page asks, plus what its R script hard-codes."""

    layout: str = "list"  # "list": type, unit, incidences  |  "matrix"
    separator: str = "\t"
    quote: str = '"'
    header: bool | None = None  # None: look at the first line
    swap: bool = False  # swap type and unit
    min_types: int = 1  # a type must occur in at least this many units
    min_units: int = 1  # a unit must hold at least this many types
    duplicates: str = "last"  # "last": as the R script does, or "sum"
    dims: int = 3
    coords: str = "both"  # "col", "row" or "both"
    sign: str = "maxabs"  # or "none"
    weights: str = "eigen"  # or "equal"
    floating_value: str = "9999"
    precision: int = 4
    embed: bool = True  # append the provenance record to the AGT file


@dataclass
class Table:
    """The counts after reading and filtering."""

    rows: list[str]
    cols: list[str]
    cells: dict[tuple[str, str], float]
    read: int = 0  # entries in the file
    kept: int = 0  # entries after the minimum conditions
    notes: list[str] = field(default_factory=list)
    discarded: list[dict] = field(default_factory=list)  # what the minimum conditions dropped
    repeated: int = 0  # type/unit pairs that occurred more than once


@dataclass
class Analysis:
    rows: dict[str, list[float]]
    cols: dict[str, list[float]]
    eigenvalues: list[float]  # one per axis asked for
    inertia: float  # total inertia, the sum of all eigenvalues
    flipped: list[str] = field(default_factory=list)  # axes turned by the sign convention
    sign_used: str = ""  # the convention that was applied (`lapack` falls back to `maxabs` without numpy)
    # what the printed report needs: every non-zero eigenvalue, the masses and the inertias per point
    spectrum: list[float] = field(default_factory=list)
    row_mass: dict[str, float] = field(default_factory=dict)
    col_mass: dict[str, float] = field(default_factory=dict)
    row_inertia: dict[str, float] = field(default_factory=dict)
    col_inertia: dict[str, float] = field(default_factory=dict)


# ---------------------------------------------------------------------------
# reading
# ---------------------------------------------------------------------------
def _number(text: str) -> float | None:
    try:
        value = float(text.strip().replace(",", "."))
    except ValueError:
        return None
    return value if math.isfinite(value) else None


def _csv_arguments(options: Options) -> dict:
    return {
        "delimiter": options.separator,
        "quotechar": options.quote or '"',
        "quoting": csv.QUOTE_MINIMAL if options.quote else csv.QUOTE_NONE,
        "skipinitialspace": options.separator == " ",
    }


def _lines(text: str, options: Options) -> list[list[str]]:
    reader = csv.reader(io.StringIO(text.lstrip("﻿")), **_csv_arguments(options))
    return [[cell.strip() for cell in line] for line in reader if any(c.strip() for c in line)]


def read_table(text: str, options: Options) -> Table:
    """Read a list (type, unit, incidences) or a matrix and apply the minima."""
    lines = _lines(text, options)
    if not lines:
        raise AlligatorError("the table of counts is empty")
    entries: list[tuple[str, str, float]] = []
    notes: list[str] = []

    if options.layout == "matrix":
        header = options.header is not False
        names = lines[0][1:] if header else [f"unit{i + 1}" for i in range(len(lines[0]) - 1)]
        for number, line in enumerate(lines[1:] if header else lines, start=2 if header else 1):
            for name, cell in zip(names, line[1:]):
                count = _number(cell) if cell else 0.0
                if count is None:
                    raise AlligatorError(f"line {number}: {cell!r} is not a number")
                if count > 0:
                    entries.append((line[0], name, count))
    elif options.layout == "list":
        header = options.header
        if header is None:
            header = len(lines[0]) >= 3 and _number(lines[0][2]) is None
        for number, line in enumerate(lines, start=1):
            if header and number == 1:
                continue
            if len(line) < 3:
                raise AlligatorError(
                    f"line {number}: three columns are needed (type, unit, incidences), "
                    f"found {len(line)} -- is the field separator right?"
                )
            count = _number(line[2])
            if count is None:
                raise AlligatorError(f"line {number}: {line[2]!r} is not a number")
            if count > 0:
                entries.append((line[0], line[1], count))
    else:
        raise AlligatorError(f"unknown layout {options.layout!r}: use 'list' or 'matrix'")

    if options.swap:
        entries = [(unit, kind, count) for kind, unit, count in entries]

    cells: dict[tuple[str, str], float] = {}
    repeated = 0
    for kind, unit, count in entries:
        if (kind, unit) in cells:
            repeated += 1
            cells[(kind, unit)] = cells[(kind, unit)] + count if options.duplicates == "sum" else count
        else:
            cells[(kind, unit)] = count
    if repeated:
        what = "added up" if options.duplicates == "sum" else "overwritten, as the R script does"
        notes.append(f"{repeated} type/unit pairs occur more than once; the counts are {what}")

    read = len(cells)
    cells, discarded = _apply_minima(cells, options.min_types, options.min_units)
    rows = sorted({kind for kind, _ in cells})
    cols = sorted({unit for _, unit in cells})
    return Table(rows, cols, cells, read=read, kept=len(cells), notes=notes, discarded=discarded, repeated=repeated)


def _apply_minima(cells: dict, min_types: int, min_units: int) -> tuple[dict, list[dict]]:
    """Drop what the ADP page drops: types in too few units, units with too few types.

    Repeated until nothing changes, because removing a thin type can thin a unit.
    Returns what is left and, for the record, what went and why.
    """
    discarded: list[dict] = []
    while min_types > 1 or min_units > 1:
        in_units: dict[str, int] = {}
        of_types: dict[str, int] = {}
        for kind, unit in cells:
            in_units[kind] = in_units.get(kind, 0) + 1
            of_types[unit] = of_types.get(unit, 0) + 1
        gone_types = sorted(k for k, n in in_units.items() if n < min_types)
        gone_units = sorted(u for u, n in of_types.items() if n < min_units)
        if not gone_types and not gone_units:
            break
        discarded += [
            {"kind": "type", "name": k, "reason": f"occurs in {in_units[k]} unit(s); the minimum is {min_types}"}
            for k in gone_types
        ]
        discarded += [
            {"kind": "unit", "name": u, "reason": f"holds {of_types[u]} type(s); the minimum is {min_units}"}
            for u in gone_units
        ]
        cells = {key: n for key, n in cells.items() if key[0] not in gone_types and key[1] not in gone_units}
    return cells, discarded


# ---------------------------------------------------------------------------
# the analysis
# ---------------------------------------------------------------------------
def _jacobi(matrix: list[list[float]]) -> tuple[list[float], list[list[float]]]:
    """Eigenvalues and eigenvectors (as columns) of a symmetric matrix."""
    n = len(matrix)
    a = [row[:] for row in matrix]
    v = [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]
    total = sum(a[i][i] ** 2 for i in range(n)) + 1e-300
    for _ in range(80):
        off = sum(a[i][j] ** 2 for i in range(n) for j in range(i + 1, n))
        if off < 1e-30 * total:
            break
        for p in range(n - 1):
            for q in range(p + 1, n):
                if abs(a[p][q]) < 1e-300:
                    continue
                theta = (a[q][q] - a[p][p]) / (2.0 * a[p][q])
                t = math.copysign(1.0, theta) / (abs(theta) + math.sqrt(theta * theta + 1.0))
                c = 1.0 / math.sqrt(t * t + 1.0)
                s = t * c
                for k in range(n):
                    kp, kq = a[k][p], a[k][q]
                    a[k][p], a[k][q] = c * kp - s * kq, s * kp + c * kq
                for k in range(n):
                    pk, qk = a[p][k], a[q][k]
                    a[p][k], a[q][k] = c * pk - s * qk, s * pk + c * qk
                for k in range(n):
                    kp, kq = v[k][p], v[k][q]
                    v[k][p], v[k][q] = c * kp - s * kq, s * kp + c * kq
    order = sorted(range(n), key=lambda i: (-a[i][i], i))
    values = [a[i][i] for i in order]
    vectors = [[v[k][i] for i in order] for k in range(n)]
    return values, vectors


def _lapack_reference(s: list[list[float]], r: list[float], axes: int) -> list[list[float]] | None:
    """The row coordinates as R's `svd` (LAPACK) gives them, or None without numpy.

    Only the signs are taken from it: the ADP page runs R, whose singular
    vectors carry the sign LAPACK happened to produce, and numpy calls the same
    routine. Everything else is calculated here.
    """
    try:
        import numpy
    except ImportError:
        return None
    u, d, _ = numpy.linalg.svd(numpy.array(s), full_matrices=False)
    scaled = u * d / numpy.sqrt(numpy.array(r))[:, None]
    return [[float(x) for x in line[:axes]] for line in scaled]


def analyse(table: Table, dims: int = 3, sign: str = "maxabs") -> tuple[Analysis, list[str]]:
    """Correspondence analysis of a table; returns the result and any warnings."""
    warnings: list[str] = []
    rows, cols = table.rows, table.cols
    if len(rows) < 2 or len(cols) < 2:
        raise AlligatorError(
            f"a correspondence analysis needs at least two types and two units, "
            f"found {len(rows)} and {len(cols)} after the minimum conditions"
        )
    index_r = {name: i for i, name in enumerate(rows)}
    index_c = {name: j for j, name in enumerate(cols)}
    n = [[0.0] * len(cols) for _ in rows]
    for (kind, unit), count in table.cells.items():
        n[index_r[kind]][index_c[unit]] = count
    grand = sum(map(sum, n))
    r = [sum(line) / grand for line in n]
    c = [sum(n[i][j] for i in range(len(rows))) / grand for j in range(len(cols))]
    s = [
        [(n[i][j] / grand - r[i] * c[j]) / math.sqrt(r[i] * c[j]) for j in range(len(cols))]
        for i in range(len(rows))
    ]

    if len(cols) <= len(rows):
        gram = [[sum(s[i][a] * s[i][b] for i in range(len(rows))) for b in range(len(cols))] for a in range(len(cols))]
        values, vectors = _jacobi(gram)
        values = [max(x, 0.0) for x in values]
        col_f = [[vectors[j][k] * math.sqrt(values[k]) / math.sqrt(c[j]) for k in range(len(cols))] for j in range(len(cols))]
        row_f = [
            [sum(s[i][j] * vectors[j][k] for j in range(len(cols))) / math.sqrt(r[i]) for k in range(len(cols))]
            for i in range(len(rows))
        ]
    else:
        gram = [[sum(s[a][j] * s[b][j] for j in range(len(cols))) for b in range(len(rows))] for a in range(len(rows))]
        values, vectors = _jacobi(gram)
        values = [max(x, 0.0) for x in values]
        row_f = [[vectors[i][k] * math.sqrt(values[k]) / math.sqrt(r[i]) for k in range(len(rows))] for i in range(len(rows))]
        col_f = [
            [sum(s[i][j] * vectors[i][k] for i in range(len(rows))) / math.sqrt(c[j]) for k in range(len(rows))]
            for j in range(len(cols))
        ]

    available = len(values)
    top = values[0] if values else 0.0
    keep = [k for k in range(min(dims, available)) if values[k] > NEGLIGIBLE * max(top, 1e-300)]
    if len(keep) < dims:
        warnings.append(
            f"the table has only {len(keep)} informative axes; the missing ones are written as 0"
        )

    def pad(vector: list[float]) -> list[float]:
        picked = [vector[k] for k in keep]
        return picked + [0.0] * (dims - len(picked))

    row_coords = [pad(line) for line in row_f]
    col_coords = [pad(line) for line in col_f]
    eig = [values[k] for k in keep] + [0.0] * (dims - len(keep))

    flipped: list[str] = []
    if sign == "maxabs":
        for axis in range(dims):
            biggest = max((abs(line[axis]), -idx) for idx, line in enumerate(row_coords + col_coords))
            position = -biggest[1]
            if (row_coords + col_coords)[position][axis] < 0:
                flipped.append("xyz"[axis] if axis < 3 else str(axis + 1))
                for line in row_coords + col_coords:
                    line[axis] = -line[axis]
    elif sign == "lapack":
        reference = _lapack_reference(s, r, len(keep))
        if reference is None:
            warnings.append("numpy is not available, so the signs follow the 'maxabs' convention instead of R's LAPACK")
            sign = "maxabs"
            for axis in range(dims):
                biggest = max((abs(line[axis]), -idx) for idx, line in enumerate(row_coords + col_coords))
                if (row_coords + col_coords)[-biggest[1]][axis] < 0:
                    flipped.append("xyz"[axis] if axis < 3 else str(axis + 1))
                    for line in row_coords + col_coords:
                        line[axis] = -line[axis]
        else:
            for axis in range(len(keep)):
                if sum(row_coords[i][axis] * reference[i][axis] for i in range(len(rows))) < 0:
                    flipped.append("xyz"[axis] if axis < 3 else str(axis + 1))
                    for line in row_coords + col_coords:
                        line[axis] = -line[axis]
    elif sign != "none":
        raise AlligatorError(f"unknown sign convention {sign!r}: use 'maxabs', 'lapack' or 'none'")

    return (
        Analysis(
            rows=dict(zip(rows, row_coords)),
            cols=dict(zip(cols, col_coords)),
            eigenvalues=eig,
            inertia=sum(values),
            flipped=flipped,
            sign_used=sign,
            spectrum=[v for v in values if v > NEGLIGIBLE * max(top, 1e-300)],
            row_mass=dict(zip(rows, r)),
            col_mass=dict(zip(cols, c)),
            row_inertia={name: sum(x * x for x in s[i]) for i, name in enumerate(rows)},
            col_inertia={name: sum(s[i][j] ** 2 for i in range(len(rows))) for j, name in enumerate(cols)},
        ),
        warnings,
    )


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
# the dates and the AGT file
# ---------------------------------------------------------------------------
def read_dates(text: str, separator: str | None = None) -> list[dict[str, str]]:
    """`dates.csv`: a header with `name`, `from`, `to` and optionally `fixed`."""
    text = text.lstrip("﻿")
    first = text.splitlines()[0] if text.strip() else ""
    if separator is None:
        separator = max((",", ";", "\t"), key=first.count)
    reader = csv.DictReader(io.StringIO(text), delimiter=separator)
    fields = {(name or "").strip().lower(): name for name in reader.fieldnames or []}
    for needed in ("name", "from", "to"):
        if needed not in fields:
            raise AlligatorError(
                f"the dates need a header line with the columns name, from, to (and fixed); "
                f"found: {', '.join(reader.fieldnames or []) or 'nothing'}"
            )
    out = []
    for row in reader:
        name = (row[fields["name"]] or "").strip()
        if not name:
            continue
        item = {"name": name, "from": (row[fields["from"]] or "").strip(), "to": (row[fields["to"]] or "").strip()}
        item["fixed"] = (row[fields["fixed"]] or "").strip() if "fixed" in fields else ""
        for column in ("from", "to"):
            if item[column] and _number(item[column]) is None:
                raise AlligatorError(
                    f"dates, {name!r}: '{column}' is not a number: {item[column]!r} "
                    f"(a stray tab or a decimal comma?)"
                )
        out.append(item)
    return out


def dates_template(names: list[str], floating_value: str = "9999") -> str:
    """A `dates.csv` to fill in: one line per point, everything floating."""
    lines = ["name,from,to,fixed"] + [f"{name},{floating_value},{floating_value},floating" for name in names]
    return "\n".join(lines) + "\n"


def _flag(item: dict[str, str], floating_value: str) -> str:
    if item["fixed"]:
        return item["fixed"]
    both = item["from"] not in ("", floating_value) and item["to"] not in ("", floating_value)
    return "fixed" if both else "floating"


def _coordinate(value: float, precision: int) -> str:
    text = f"{value:.{precision}f}"
    return text[1:] if text.startswith("-") and float(text) == 0 else text


def build_agt(
    analysis: Analysis,
    dates: list[dict[str, str]],
    options: Options,
    strict: bool = False,
) -> tuple[str, list[str], dict]:
    """Join the coordinates with the dates and write the file.

    Returns the text, the warnings and a summary (counts for the page).
    """
    points: dict[str, list[float]] = {}
    if options.coords in ("row", "both"):
        points.update(analysis.rows)
    if options.coords in ("col", "both"):
        points.update(analysis.cols)
    if options.coords not in ("row", "col", "both"):
        raise AlligatorError(f"unknown coords {options.coords!r}: use 'col', 'row' or 'both'")

    warnings: list[str] = []
    missing = [item["name"] for item in dates if item["name"] not in points]
    if missing:
        text = f"{len(missing)} dated names are not points of the analysis and are left out: {', '.join(missing[:5])}"
        if strict:
            raise AlligatorError(text)
        warnings.append(text + (" ..." if len(missing) > 5 else ""))
    chosen = [item for item in dates if item["name"] in points]
    if not chosen:
        raise AlligatorError(
            "no name of the dates table matches a point of the analysis; "
            "check that names are spelled alike and that type and unit are not swapped"
        )
    if not any(_flag(item, options.floating_value) == "fixed" for item in chosen):
        raise AlligatorError(
            "no point of the dates table has a date: every line is floating, so the transformation has nothing to take "
            "a date from; fill in from and to for at least some lines (the table you get without dates is only a form to fill in)"
        )
    left_out = len(points) - len(chosen)

    eig = analysis.eigenvalues
    if options.weights == "equal":
        weights = "1.0|1.0|1.0"
    elif options.weights == "eigen":
        weights = "|".join(f"{value:.6f}" for value in eig[:3])
    else:
        raise AlligatorError(f"unknown weights {options.weights!r}: use 'eigen' or 'equal'")

    lines = [f"#{options.floating_value}", "#true", f"#{weights}", "#data", "\t".join(agt_module.DEFAULT_HEADER)]
    for item in chosen:
        x, y, z = (_coordinate(v, options.precision) for v in points[item["name"]][:3])
        lines.append("\t".join([item["name"], x, y, z, item["from"], item["to"], _flag(item, options.floating_value)]))
    text = "\n".join(lines) + "\n"
    agt_module.parse(text)  # what we write must be what the next phase reads
    summary = {"points": len(chosen), "left_out": left_out, "eigenvalues": [round(v, 6) for v in eig[:3]]}
    return text, warnings, summary


def _sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def provenance_record(
    counts: str, dates: str, options: Options, table: Table, analysis: Analysis,
    summary: dict, left_out: list[str], undated: list[str], name: str | None,
) -> dict:
    """What happened between the table of counts and the AGT file.

    Deterministic on purpose -- a content hash, no clock -- so that the same input
    writes the same bytes. It travels at the end of the AGT file (`#provenance`),
    is read back by `agt.parse`, and `outputs/provenance.py` turns it into RDF.
    """
    from alligator import __version__

    quotes = {value: key for key, value in QUOTES.items()}
    separators = {value: key for key, value in SEPARATORS.items()}
    return {
        "format": 1,
        "software": {"name": "alligator-engine", "version": __version__},
        "method": "correspondence analysis, principal coordinates (Benzecri); "
                  "after the R script of the ADP service by Allard Mees (FactoMineR CA)",
        "name": name or "",
        "input": {
            "counts_sha256": _sha256(counts),
            "dates_sha256": _sha256(dates),
            "entries": summary["entries"],
            "entries_kept": summary["kept"],
            "types": summary["types"],
            "units": summary["units"],
            "pairs_repeated": table.repeated,
        },
        "settings": {
            "layout": options.layout, "field_separator": separators.get(options.separator, options.separator),
            "text_delimiter": quotes.get(options.quote, options.quote),
            "header": "detected" if options.header is None else options.header,
            "swap_type_and_unit": options.swap, "minimum_for_types": options.min_types,
            "minimum_for_units": options.min_units, "repeated_pairs": options.duplicates,
            "points_written": options.coords, "sign_convention": analysis.sign_used or options.sign,
            "weights": options.weights, "decimals": options.precision,
            "floating_value": options.floating_value, "axes": options.dims,
        },
        "result": {
            "eigenvalues": [round(v, 6) for v in analysis.eigenvalues],
            "inertia": round(analysis.inertia, 6),
            "explained_percent": [round(100 * v / analysis.inertia, 2) if analysis.inertia else 0.0 for v in analysis.eigenvalues],
            "axes_turned": analysis.flipped,
            "points_written": summary.get("points", 0),
        },
        "discarded": {
            "by_minimum": table.discarded,
            "analysed_without_date": undated,
            "dated_without_point": left_out,
        },
    }


def with_provenance(agt_text: str, record: dict) -> str:
    """The AGT text followed by the provenance trailer."""
    return agt_text + "#provenance\n" + json.dumps(record, indent=2, sort_keys=True, ensure_ascii=False) + "\n"


def counts_to_agt(counts: str, dates: str, options: Options | None = None, *, dates_separator: str | None = None, strict: bool = False, name: str | None = None) -> dict:
    """Everything in one call: the text of the counts and the dates in, an AGT file out."""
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
    if not dates.strip():
        names = sorted(analysis.cols if options.coords == "col" else analysis.rows if options.coords == "row" else {**analysis.rows, **analysis.cols})
        return {
            "agt": "", "dates_template": dates_template(names, options.floating_value),
            "warnings": warnings + table.notes, "summary": summary, "provenance": None,
            "report": report(table, analysis, options, counts, name or "mydata"),
            "plot": plot_data(analysis, options.precision),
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
        "report": report(table, analysis, options, counts, name or "mydata"),
        "plot": plot_data(analysis, options.precision),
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
