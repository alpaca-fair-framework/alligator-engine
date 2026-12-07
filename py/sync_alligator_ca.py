"""Copy the calculation of step 1 from alligator-ca into py/alligator_ca/ (the "golden ca.py").

    python py/sync_alligator_ca.py ../alligator-ca

The argument is a checkout of https://github.com/alpaca-fair-framework/alligator-ca. The files of
`python/src/alligator_ca/` are copied byte for byte, and `ORIGIN.json` beside them records where they
came from (repository, version, commit) and the SHA-256 of every file. `tests/test_alligator_ca.py`
checks the copy against that record, so an edit by hand does not go unnoticed; nothing in this
repository changes the copy, and a difference to the calculation belongs in alligator-ca first.

`--check` only compares (exit status 1 if the copy differs from the checkout).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TARGET = HERE / "alligator_ca"
REPOSITORY = "https://github.com/alpaca-fair-framework/alligator-ca"
SOURCE = ("python", "src", "alligator_ca")


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def commit_of(checkout: Path) -> str:
    try:
        done = subprocess.run(["git", "-C", str(checkout), "rev-parse", "HEAD"], capture_output=True, text=True, check=True)
    except (OSError, subprocess.CalledProcessError):
        return "unknown"
    return done.stdout.strip()


def version_of(source: Path) -> str:
    namespace: dict = {}
    exec((source / "_version.py").read_text(encoding="utf-8"), namespace)  # noqa: S102 - one assignment, our own file
    return namespace["__version__"]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("checkout", type=Path, help="a checkout of alligator-ca")
    parser.add_argument("--check", action="store_true", help="only compare the copy with the checkout")
    args = parser.parse_args(argv)
    source = args.checkout.joinpath(*SOURCE)
    if not source.is_dir():
        print(f"{source}: not found; is that a checkout of alligator-ca?", file=sys.stderr)
        return 2
    files = sorted(path for path in source.glob("*.py"))
    if args.check:
        differing = [p.name for p in files if not (TARGET / p.name).exists() or digest(TARGET / p.name) != digest(p)]
        print("the copy equals the checkout" if not differing else "differs: " + ", ".join(differing))
        return 1 if differing else 0
    TARGET.mkdir(exist_ok=True)
    for stale in TARGET.glob("*.py"):
        if stale.name not in {p.name for p in files}:
            stale.unlink()
    for path in files:
        (TARGET / path.name).write_bytes(path.read_bytes())
    record = {
        "repository": REPOSITORY,
        "version": version_of(source),
        "commit": commit_of(args.checkout),
        "files": {path.name: digest(path) for path in files},
    }
    (TARGET / "ORIGIN.json").write_text(json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    print(f"copied {len(files)} files of alligator-ca {record['version']} ({record['commit'][:7]}) to {TARGET}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
