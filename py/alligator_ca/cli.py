"""Command line: ``alligator-ca counts.csv dates.csv [-o out.agt]``."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from alligator_ca import SEPARATORS, Options, __version__, counts_to_agt
from alligator_ca.core import CaError


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="alligator-ca", description="Correspondence analysis: counts and dates in, AGT file out.")
    parser.add_argument("counts", type=Path, help="table of counts (list: type, unit, count; or matrix)")
    parser.add_argument("dates", type=Path, help="dates.csv with the columns name, from, to (and fixed)")
    parser.add_argument("-o", "--output", type=Path, help="AGT file to write (default: standard output)")
    parser.add_argument("--name", help="name of the data set, kept in the provenance record")
    parser.add_argument("--layout", choices=["list", "matrix"], default="list")
    parser.add_argument("--sep", choices=sorted(SEPARATORS), default="tab", help="field separator of the counts")
    parser.add_argument("--swap", action="store_true", help="swap type and unit")
    parser.add_argument("--min-types", type=int, default=1)
    parser.add_argument("--min-units", type=int, default=1)
    parser.add_argument("--coords", choices=["both", "col", "row"], default="both")
    parser.add_argument("--weights", choices=["eigen", "equal"], default="eigen")
    parser.add_argument("--no-provenance", action="store_true", help="do not append the provenance record")
    parser.add_argument("--version", action="version", version=f"alligator-ca {__version__}")
    args = parser.parse_args(argv)
    options = Options(
        layout=args.layout, separator=SEPARATORS[args.sep], swap=args.swap, min_types=args.min_types,
        min_units=args.min_units, coords=args.coords, weights=args.weights, embed=not args.no_provenance,
    )
    try:
        result = counts_to_agt(
            args.counts.read_text(encoding="utf-8-sig"), args.dates.read_text(encoding="utf-8-sig"), options, name=args.name
        )
    except CaError as error:
        print(f"alligator-ca: {error}", file=sys.stderr)
        return 1
    for warning in result["warnings"]:
        print(f"warning: {warning}", file=sys.stderr)
    if args.output:
        args.output.write_text(result["agt"], encoding="utf-8", newline="\n")
    else:
        sys.stdout.write(result["agt"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
