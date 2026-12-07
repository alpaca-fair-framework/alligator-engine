"""Correspondence analysis, ported from the ADP R script (step S5).

Origin: alligator-ca/R/2021-05-27_ca_script.R by Allard Mees, the version
running at https://www4.leiza.de/adp/ under "Korrespondenzanalyse". The
calculation lives in `alligator.ca`, the module the browser runs too; this file
is the command line around it.

Runnable on its own:

    python py/ca/ca.py data/potterlimes/counts.csv --dates data/potterlimes/dates.csv --coords col

Reads a table of counts and a list of dates, writes an AGT file that the
`alligator` phase reads. See PRIMER.md, step S5, for what the switches mean.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from alligator import ca  # noqa: E402
from alligator.core import AlligatorError  # noqa: E402

import logging  # noqa: E402

LOG = logging.getLogger("alligator")


def run(counts: Path, dates: Path, out: Path, args) -> list[Path]:
    """Compute the correspondence analysis and write an AGT file."""
    for path in (counts, dates):
        if not Path(path).is_file():
            raise AlligatorError(f"{path}: not found; the ca phase needs counts.csv and dates.csv")
    options = ca.options_from(args, getattr(args, "floating_value", None))
    name = getattr(args, "dataset", None) or Path(counts).resolve().parent.name
    result = ca.counts_to_agt(
        Path(counts).read_text(encoding="utf-8"),
        Path(dates).read_text(encoding="utf-8"),
        options,
        dates_separator=ca.SEPARATORS[args.dates_sep] if args.dates_sep else None,
        strict=getattr(args, "strict", False),
        name=name,
    )
    for message in result["warnings"]:
        LOG.warning("%s", message)
    summary = result["summary"]
    LOG.info(
        "      %d entries, %d after the minimum conditions; %d types, %d units; %d points written",
        summary["entries"], summary["kept"], summary["types"], summary["units"], summary.get("points", 0),
    )
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(result["agt"])
    written = [out]
    # What the analysis chose and left out, as JSON and as RDF, beside the AGT file.
    from alligator import agt as agt_module
    from alligator import ids
    from alligator.outputs import provenance

    event_ids = [ids.event_id(row) for row in agt_module.parse(result["agt"]).rows]
    stem = out.name[: -len(".agt")]
    if stem.endswith("_ca"):
        stem = stem[: -len("_ca")]
    written += provenance.write(result["provenance"], out.parent, stem, event_ids)
    # the calculations as the ADP page prints them
    from alligator.outputs import files

    written.append(files.write_text(out.parent / f"{stem}_ca.txt", result["report"]))
    return written


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="counts + dates -> *.agt (correspondence analysis)")
    parser.add_argument("counts", type=Path)
    parser.add_argument("--dates", type=Path, default=None, help="default: dates.csv beside the counts")
    parser.add_argument("--out", type=Path, default=None, help="default: <counts stem>.agt beside the counts")
    parser.add_argument("--floating-value", type=float, default=None)
    parser.add_argument("--strict", action="store_true")
    ca.add_arguments(parser)
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(levelname)-7s %(message)s")
    dates = args.dates or args.counts.with_name("dates.csv")
    out = args.out or args.counts.with_suffix(".agt")
    try:
        for path in run(args.counts, dates, out, args):
            print(f"wrote {path}")
    except AlligatorError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
