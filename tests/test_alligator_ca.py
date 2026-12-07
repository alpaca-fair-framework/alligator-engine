"""C3: the calculation of step 1 is the one of alligator-ca ("golden ca.py"), not a second one."""

from __future__ import annotations

import hashlib
import json
import os
import zipfile
from pathlib import Path

import pytest
from alligator import ca
from alligator_ca import Options as CoreOptions
from alligator_ca import counts_to_agt as core_counts_to_agt

ROOT = Path(__file__).resolve().parent.parent
COPY = ROOT / "py" / "alligator_ca"


def data(name: str, kind: str) -> str:
    return (ROOT / "data" / name / f"{kind}.csv").read_text(encoding="utf-8")


def test_the_copy_is_what_origin_json_says():
    """Nobody edited the copy: every file has the SHA-256 written when it was copied from alligator-ca."""
    origin = json.loads((COPY / "ORIGIN.json").read_text(encoding="utf-8"))
    assert origin["repository"] == "https://github.com/alpaca-fair-framework/alligator-ca"
    assert origin["version"] and origin["commit"]
    assert sorted(path.name for path in COPY.glob("*.py")) == sorted(origin["files"])
    for name, digest in origin["files"].items():
        assert hashlib.sha256((COPY / name).read_bytes()).hexdigest() == digest, f"{name} differs from alligator-ca"


@pytest.mark.skipif("ALLIGATOR_CA_CHECKOUT" not in os.environ, reason="set ALLIGATOR_CA_CHECKOUT to a checkout of alligator-ca")
def test_the_copy_equals_a_checkout_of_alligator_ca():
    source = Path(os.environ["ALLIGATOR_CA_CHECKOUT"]) / "python" / "src" / "alligator_ca"
    for path in source.glob("*.py"):
        assert (COPY / path.name).read_bytes() == path.read_bytes(), f"{path.name}: run py/sync_alligator_ca.py"


@pytest.mark.parametrize(
    ("dataset", "settings"),
    [("romanempire", {}), ("potterlimes", {"min_types": 2, "min_units": 2, "coords": "col"})],
)
def test_the_layer_writes_the_bytes_of_alligator_ca(dataset, settings):
    """With the signs of alligator-ca the engine's AGT file, provenance included, is the golden one."""
    layer = ca.counts_to_agt(data(dataset, "counts"), data(dataset, "dates"), ca.Options(**settings), name=dataset)
    golden = core_counts_to_agt(data(dataset, "counts"), data(dataset, "dates"), CoreOptions(**settings), name=dataset)
    assert layer["agt"] == golden["agt"]
    assert layer["provenance"]["software"]["name"] == "alligator-ca"
    assert layer["report"] and layer["plot"], "the page needs the printed text and the plot as before"


def test_the_errors_are_the_ones_of_this_package():
    from alligator.core import AlligatorError

    with pytest.raises(AlligatorError, match="empty"):
        ca.read_table("", ca.Options())
    with pytest.raises(AlligatorError, match="sign convention"):
        ca.counts_to_agt(data("romanempire", "counts"), "", ca.Options(sign="sideways"))


def test_lapack_changes_only_the_signs():
    plain = ca.counts_to_agt(data("romanempire", "counts"), "", ca.Options(sign="maxabs"))
    lapack = ca.counts_to_agt(data("romanempire", "counts"), "", ca.Options(sign="lapack"))
    assert plain["summary"] == lapack["summary"]
    assert [m for m in lapack["warnings"] if "numpy" in m] in ([], lapack["warnings"][:1])


def test_the_page_package_carries_the_calculation(tmp_path):
    """Under Pyodide the page unpacks this ZIP: `alligator_ca` must be in it, beside `alligator`."""
    import build_docs

    target = build_docs.package(ROOT / "py" / "alligator", tmp_path / "alligator-engine.zip")
    names = set(zipfile.ZipFile(target).namelist())
    assert {"alligator/ca.py", "alligator_ca/core.py", "alligator_ca/_version.py", "alligator_ca/__init__.py"} <= names
    assert "alligator_ca/ORIGIN.json" not in names
