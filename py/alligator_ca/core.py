"""Correspondence analysis, step 1 of the Alligator: a table of counts and a list of dates become an AGT file.

This is the Python version of ``alligator-ca``; the R package (``r-package/``) and the JavaScript
module (``js/``) do the same and are held to the same golden files (``golden/``). The mathematics and
every option are written down once, in ``spec/SPEC.md``.

Pure Python on purpose, no numpy: a package that needs nothing but the standard library runs in the
browser under Pyodide and installs in a second. The singular value decomposition is done through the
eigenvalues of the smaller of ``S'S`` and ``SS'`` with Jacobi rotations; the tables of archaeology are
a few hundred rows by a few dozen columns, where that is exact to about twelve digits.

What is computed (Benzecri; the same as FactoMineR's ``CA()``)::

    P = N / sum(N)                          correspondence matrix
    r, c = row sums, column sums of P       masses
    S = (P - r c') / sqrt(r c')             standardised residuals
    S = U d V'                              singular value decomposition
    eigenvalue_k = d_k ** 2                 inertia of axis k
    rows:    F = U d / sqrt(r)              principal coordinates
    columns: G = V d / sqrt(c)

Singular vectors have no sign. Only distances enter the dating, and a mirror does not change them,
but the bytes of the file would. The default ``sign="maxabs"`` turns every axis so that its
coordinate of greatest absolute value is positive.
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import math
from dataclasses import dataclass, field

from alligator_ca._version import __version__

SEPARATORS = {"tab": "\t", "comma": ",", "semicolon": ";", "space": " "}
QUOTES = {"double": '"', "single": "'", "none": ""}

#: The header line of the data block of an AGT file; only its order is ever read.
AGT_HEADER = ("name", "x", "y", "z", "von", "bis", "fixed")

#: Eigenvalues below this share of the first one are zero for our purposes:
#: the trivial axis of a correspondence analysis, or a rank-deficient table.
NEGLIGIBLE = 1e-12


class CaError(ValueError):
    """The input cannot be analysed (empty table, wrong separator, no dates, ...)."""


def _check_agt(text: str) -> None:
    """The data block has seven tab-separated columns in every line."""
    lines = text.split("\n")
    start = lines.index("#data") + 1
    for number, line in enumerate(lines[start:], start=start + 1):
        if line and len(line.split("\t")) != len(AGT_HEADER):
            raise CaError(f"line {number} of the AGT file has {len(line.split(chr(9)))} columns, not {len(AGT_HEADER)}")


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
    sign: str = "maxabs"  # or "none": whatever the eigen solver returns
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
    sign_used: str = ""  # the convention that was applied
    # what the printed report needs: every non-zero eigenvalue, the masses and the inertias per point
    spectrum: list[float] = field(default_factory=list)
    row_mass: dict[str, float] = field(default_factory=dict)
    col_mass: dict[str, float] = field(default_factory=dict)
    row_inertia: dict[str, float] = field(default_factory=dict)
    col_inertia: dict[str, float] = field(default_factory=dict)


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
        raise CaError("the table of counts is empty")
    entries: list[tuple[str, str, float]] = []
    notes: list[str] = []

    if options.layout == "matrix":
        header = options.header is not False
        names = lines[0][1:] if header else [f"unit{i + 1}" for i in range(len(lines[0]) - 1)]
        for number, line in enumerate(lines[1:] if header else lines, start=2 if header else 1):
            for name, cell in zip(names, line[1:]):
                count = _number(cell) if cell else 0.0
                if count is None:
                    raise CaError(f"line {number}: {cell!r} is not a number")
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
                raise CaError(
                    f"line {number}: three columns are needed (type, unit, incidences), "
                    f"found {len(line)} -- is the field separator right?"
                )
            count = _number(line[2])
            if count is None:
                raise CaError(f"line {number}: {line[2]!r} is not a number")
            if count > 0:
                entries.append((line[0], line[1], count))
    else:
        raise CaError(f"unknown layout {options.layout!r}: use 'list' or 'matrix'")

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


def analyse(table: Table, dims: int = 3, sign: str = "maxabs") -> tuple[Analysis, list[str]]:
    """Correspondence analysis of a table; returns the result and any warnings."""
    warnings: list[str] = []
    rows, cols = table.rows, table.cols
    if len(rows) < 2 or len(cols) < 2:
        raise CaError(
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
    elif sign != "none":
        raise CaError(f"unknown sign convention {sign!r}: use 'maxabs' or 'none'")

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
            raise CaError(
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
                raise CaError(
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
        raise CaError(f"unknown coords {options.coords!r}: use 'col', 'row' or 'both'")

    warnings: list[str] = []
    missing = [item["name"] for item in dates if item["name"] not in points]
    if missing:
        text = f"{len(missing)} dated names are not points of the analysis and are left out: {', '.join(missing[:5])}"
        if strict:
            raise CaError(text)
        warnings.append(text + (" ..." if len(missing) > 5 else ""))
    chosen = [item for item in dates if item["name"] in points]
    if not chosen:
        raise CaError(
            "no name of the dates table matches a point of the analysis; "
            "check that names are spelled alike and that type and unit are not swapped"
        )
    if not any(_flag(item, options.floating_value) == "fixed" for item in chosen):
        raise CaError(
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
        raise CaError(f"unknown weights {options.weights!r}: use 'eigen' or 'equal'")

    lines = [f"#{options.floating_value}", "#true", f"#{weights}", "#data", "\t".join(AGT_HEADER)]
    for item in chosen:
        x, y, z = (_coordinate(v, options.precision) for v in points[item["name"]][:3])
        lines.append("\t".join([item["name"], x, y, z, item["from"], item["to"], _flag(item, options.floating_value)]))
    text = "\n".join(lines) + "\n"
    _check_agt(text)  # what we write must be what the next phase reads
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
    quotes = {value: key for key, value in QUOTES.items()}
    separators = {value: key for key, value in SEPARATORS.items()}
    return {
        "format": 1,
        "software": {"name": "alligator-ca", "version": __version__, "language": "python"},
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
    }
