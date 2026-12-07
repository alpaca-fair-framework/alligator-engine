"""Assemble the static GitHub Pages site from the generated output.

The site is a viewer for committed results: it reads `docs/data/<dataset>/`
and never calls an API. See PRIMER.md, part C, step S4.

What lives where
----------------
`docs/` holds two kinds of file, and this module touches only one of them.

* **Authored**, committed, never written here: `index.html`, `assets/`,
  `vendor/`, `.nojekyll`. The page is `alligator-app` with its origin changed --
  a `fetch` of a committed file instead of a POST of an upload -- plus a dataset
  switcher and the reasoned AMT graph.
* **Generated**, written here, and the *only* thing written here: `docs/data/`.
  It mirrors `output/<dataset>/` file for file, under the same names, limited
  to what the page shows or offers for download, plus `docs/data/index.json`,
  which tells the page which datasets and which files exist, and
  `docs/data/alligator-engine.zip`, the package the page runs under Pyodide when
  somebody uploads an `*.agt` file (step S4b).

Decisions it carries out
------------------------
* *The page shows the reasoned AMT graph itself*, from `*_amt.nodes.csv` and
  `*_amt.edges.csv`. The engine's own `*.html` (a finished pyvis page of a few
  hundred kilobytes) is therefore not needed and stays git-ignored; likewise
  its run report. PRIMER S6c left this open for S4.
* *The client-side mode is the same code*: an uploaded `*.agt` is transformed by
  `alligator.web` under Pyodide, from the package shipped as
  `alligator-engine.zip`, not by a second implementation in JavaScript. The ZIP is
  written uncompressed with fixed timestamps and sorted names, because
  deflate output depends on the zlib that wrote it and the file has to be
  byte-identical on every machine (PRIMER A3).
* *The JPEGs stay in `output/`*. They are for paper, poster and Zenodo and cost
  three megabytes; the SVG figures are offered for download.

Everything is a byte-for-byte copy, so two runs give the same bytes and the
site is exactly as reproducible as `output/` is (PRIMER A3). `index.json` is
written with sorted keys and carries no timestamp.

An optional file that is missing -- the AMT phase needs an extra -- is simply
absent from the index, and the page leaves out the views that depend on it.
"""

from __future__ import annotations

import shutil
import zipfile
from pathlib import Path

from alligator.core import AlligatorError
from alligator.outputs.files import write_json

#: key of the index -> path inside `output/<dataset>/`, with `{ds}` filled in.
#: The keys are the ones `docs/assets/app.js` looks for.
FILES: dict[str, str] = {
    "timeline": "{ds}_timeline.json",
    "graph": "{ds}_graph.json",
    "matrix_allen": "{ds}_matrix_allen.json",
    "matrix_dist": "{ds}_matrix_dist.json",
    "matrix_semi": "{ds}_matrix_semi.json",
    "matrix_allen_csv": "{ds}_matrix_allen.csv",
    "matrix_dist_csv": "{ds}_matrix_dist.csv",
    "matrix_semi_csv": "{ds}_matrix_semi.csv",
    "events": "{ds}_events.json",
    "ttl": "{ds}.ttl",
    "amt_ttl": "{ds}_amt.ttl",
    "cypher": "{ds}.cypher",
    "reasoned_ttl": "amt/{ds}_amt.reasoned.ttl",
    "reasoned_cypher": "amt/{ds}_amt.cypher",
    "reasoned_nodes": "amt/{ds}_amt.nodes.csv",
    "reasoned_edges": "amt/{ds}_amt.edges.csv",
    "fig_timeline": "img/{ds}_timeline.svg",
    "fig_graph": "img/{ds}_graph.svg",
    "fig_matrix_allen": "img/{ds}_matrix_allen.svg",
    "fig_matrix_dist": "img/{ds}_matrix_dist.svg",
}

#: Format version of `index.json`, for the day the page and the index disagree.
INDEX_FORMAT = 2

#: The package the page unpacks under Pyodide, beside `index.json`.
PACKAGE = "alligator-engine.zip"

#: What of `py/alligator/` goes into it: the code and the vocabularies the code
#: reads at run time. Not the READMEs and not the bytecode.
PACKAGE_SUFFIXES = (".py", ".ttl")

#: The AMT.engine the third step runs under Pyodide, beside `index.json`. Written only where the
#: engine is installed (`pip install -e ".[amt]"`); a page without it leaves step 3 out.
AMT_PACKAGE = "amt-engine.zip"


def amt_package(target: Path) -> Path | None:
    """The installed `amt` package (pure Python, with its two ontology files) as a reproducible ZIP, or None."""
    try:
        import amt
        from amt._resources import ontology_dir
    except ImportError:
        return None
    root = Path(amt.__file__).resolve().parent
    names = sorted(
        path for path in root.rglob("*.py") if "__pycache__" not in path.parts
    )
    ontology = Path(ontology_dir())
    target.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(target, "w", zipfile.ZIP_STORED) as archive:
        for path in names:
            info = zipfile.ZipInfo(f"amt/{path.relative_to(root).as_posix()}", ZIP_DATE)
            info.compress_type = zipfile.ZIP_STORED
            info.external_attr = 0o644 << 16
            archive.writestr(info, path.read_bytes())
        for name in ("amt.ttl", "amt-shapes.ttl"):
            info = zipfile.ZipInfo(f"amt/ontology/{name}", ZIP_DATE)
            info.compress_type = zipfile.ZIP_STORED
            info.external_attr = 0o644 << 16
            archive.writestr(info, (ontology / name).read_bytes().replace(b"\r\n", b"\n"))
    return target


#: Every ZIP entry carries this date, so the bytes do not depend on the clock.
ZIP_DATE = (1980, 1, 1, 0, 0, 0)


def package(source: Path, target: Path) -> Path:
    """Write `py/alligator/` and `py/alligator_ca/` as an uncompressed, reproducible ZIP.

    Entries are named `alligator/...` and `alligator_ca/...`, so unpacking into a
    directory that is on `sys.path` makes `import alligator` work.
    """
    source = Path(source)
    # `alligator_ca`, the calculation of step 1 (a copy of alligator-ca), lies beside `alligator/` and goes in too
    roots = [(source, "alligator")]
    if (source.parent / "alligator_ca").is_dir():
        roots.append((source.parent / "alligator_ca", "alligator_ca"))
    names = sorted(
        (f"{prefix}/{path.relative_to(root).as_posix()}", path)
        for root, prefix in roots
        for path in root.rglob("*")
        if path.is_file()
        and path.suffix in PACKAGE_SUFFIXES
        and "__pycache__" not in path.parts
    )
    target.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(target, "w", zipfile.ZIP_STORED) as archive:
        for entry, path in names:
            info = zipfile.ZipInfo(entry, ZIP_DATE)
            info.compress_type = zipfile.ZIP_STORED
            info.external_attr = 0o644 << 16
            archive.writestr(info, path.read_bytes())
    return target


#: The repository root: where the examples and the reference copies are read from.
REPOSITORY = Path(__file__).resolve().parent.parent

#: What the page may offer as a starting point. Read from `data/` and
#: `reference/`, not from `output/`, because they are inputs, not results.
EXAMPLE_AGT_DIRS = ("data/*/*.agt", "reference/alligator-format/example/*.agt")
ORIGINALS = "reference/alligator-mt-data"


def _copy_text(source: Path, target: Path) -> None:
    """Copy a text file with LF endings, whatever the checkout has (Windows gives CRLF)."""
    target.write_bytes(source.read_bytes().replace(b"\r\n", b"\n"))


def _label(identifier: str) -> str:
    return identifier.replace("_", " ")


def examples(data_dir: Path) -> tuple[dict, list[Path]]:
    """Copy the examples next to the results and describe them for the index.

    Counts with their dates (step 1), AGT files (step 2) and the Java originals of
    the method test, which the *Method test* page offers for download.
    """
    written: list[Path] = []
    counts = []
    for folder in sorted((REPOSITORY / "data").glob("*/")):
        table, dates = folder / "counts.csv", folder / "dates.csv"
        if not (table.is_file() and dates.is_file()):
            continue
        for source, suffix in ((table, "counts"), (dates, "dates")):
            target = data_dir / "examples" / f"{folder.name}_{suffix}.csv"
            target.parent.mkdir(parents=True, exist_ok=True)
            _copy_text(source, target)
            written.append(target)
        counts.append(
            {
                "id": folder.name,
                "label": _label(folder.name),
                "counts": f"examples/{folder.name}_counts.csv",
                "dates": f"examples/{folder.name}_dates.csv",
            }
        )
    agt = []
    seen: set[str] = set()
    for pattern in EXAMPLE_AGT_DIRS:
        for source in sorted(REPOSITORY.glob(pattern)):
            if source.stem in seen:
                continue
            seen.add(source.stem)
            target = data_dir / "examples" / source.name
            target.parent.mkdir(parents=True, exist_ok=True)
            _copy_text(source, target)
            written.append(target)
            agt.append({"id": source.stem, "label": _label(source.stem), "file": f"examples/{source.name}"})
    originals = []
    base = REPOSITORY / ORIGINALS
    if base.is_dir():
        for source in sorted(p for p in base.rglob("*") if p.is_file() and p.name != "README.md"):
            relative = source.relative_to(base).as_posix()
            target = data_dir / "originals" / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            _copy_text(source, target)
            written.append(target)
            originals.append(f"originals/{relative}")
    return {"counts": counts, "agt": agt, "originals": originals}, written


def datasets(output_dir: Path) -> list[str]:
    """The datasets with results under `output/`, sorted by name."""
    found = []
    for directory in sorted(p for p in Path(output_dir).iterdir() if p.is_dir()):
        name = directory.name
        if any((directory / pattern.format(ds=name)).is_file() for pattern in FILES.values()):
            found.append(name)
    return found


def run(output_dir: Path, docs_dir: Path, args) -> list[Path]:
    """Copy the views into docs/data/ and write the index. Returns what was written."""
    output_dir = Path(output_dir)
    data_dir = Path(docs_dir) / "data"

    names = datasets(output_dir) if output_dir.is_dir() else []
    if not names:
        raise AlligatorError(
            f"no results under {output_dir}. Run the alligator phase first: "
            f"python py/main.py alligator --dataset romanempire"
        )

    # What the site shows is exactly what `output/` holds now: a dataset that
    # was removed or a file the pipeline no longer writes must not linger.
    if data_dir.is_dir():
        shutil.rmtree(data_dir)

    written: list[Path] = []
    index = []
    for name in names:
        files: dict[str, str] = {}
        for key, pattern in FILES.items():
            relative = pattern.format(ds=name)
            source = output_dir / name / relative
            if not source.is_file():
                continue
            target = data_dir / name / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
            written.append(target)
            files[key] = f"{name}/{relative}"
        index.append({"id": name, "files": files})

    from alligator import __version__

    offered, copied = examples(data_dir)
    written += copied
    source = Path(__file__).resolve().parent / "alligator"
    written.append(package(source, data_dir / PACKAGE))
    amt_zip = amt_package(data_dir / AMT_PACKAGE)
    if amt_zip is not None:
        written.append(amt_zip)
    written.append(
        write_json(
            data_dir / "index.json",
            {
                "format": INDEX_FORMAT,
                "package": PACKAGE,
                **({"amt_package": AMT_PACKAGE} if amt_zip is not None else {}),
                "version": __version__,
                "datasets": index,
                "examples": offered,
            },
        )
    )
    return written
