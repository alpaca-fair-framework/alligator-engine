"""The AMT phase of step S6: the file, through AMT.engine, into `output/*/amt/`.

Two halves. The first runs without the optional dependency and checks the parts
that are ours -- the classification of consistency violations, the line-ending
fix, the message when the engine is missing. The second is skipped unless the
`[amt]` extra is installed, and runs the real engine over the real file; it is
the only test in the suite that shells out.

The engine's own behaviour is not retested here. What is worth pinning down is
the boundary: that a violation of the known shape stays a warning and anything
else becomes an error, because that decision is what makes a failing
consistency check readable rather than alarming (PRIMER D-19).
"""

from __future__ import annotations

import importlib.util
from types import SimpleNamespace

import amt_phase
import pytest
from alligator.core import AlligatorError

ENGINE_INSTALLED = importlib.util.find_spec("amt") is not None

#: The four engine outputs that are versioned (S6c); the report and the HTML page are not.
DATA_SUFFIXES = (".reasoned.ttl", ".cypher", ".nodes.csv", ".edges.csv")

#: Two lines as the engine prints them, one of each kind.
KNOWN = "  - SelfDisjointAxiom violated: eVFHT5DGC has self-loop via e"
ALSO_KNOWN = "  - SelfDisjointAxiom violated: eNICCMT3N has self-loop via fi"
UNKNOWN = "  - DisjointAxiom violated: eJ3OUJL6G has both b and a to eIR666UI7"


def options(**overrides) -> SimpleNamespace:
    defaults = {"strict": False, "verbose": False, "dataset": "romanempire"}
    return SimpleNamespace(**{**defaults, **overrides})


# ---------------------------------------------------------------------------
# Without the engine
# ---------------------------------------------------------------------------
def test_known_violations_are_a_warning_not_a_failure():
    amt_phase.review([KNOWN, ALSO_KNOWN], strict=False)


def test_an_unexplained_violation_fails():
    with pytest.raises(AlligatorError, match="not explain"):
        amt_phase.review([KNOWN, UNKNOWN], strict=False)


def test_strict_promotes_the_known_ones():
    with pytest.raises(AlligatorError, match="--strict"):
        amt_phase.review([KNOWN], strict=True)


def test_a_clean_run_says_nothing():
    amt_phase.review(["OK   Consistency check passed."], strict=True)


def test_a_disjoint_violation_is_not_a_self_loop_and_stays_unknown():
    """The line the classification exists to draw.

    A self-loop is the axiom block arguing with itself. A DisjointAxiom
    violation says two contradicting relations hold between two *different*
    events, and no axiom explains that -- it would be about the data.
    """
    assert amt_phase.KNOWN_VIOLATION.search(UNKNOWN) is None
    assert amt_phase.KNOWN_VIOLATION.search(KNOWN) is not None


def test_a_missing_input_names_the_phase_that_writes_it(tmp_path):
    with pytest.raises(AlligatorError, match="alligator --dataset romanempire"):
        amt_phase.run(tmp_path / "romanempire_amt.ttl", tmp_path / "amt", options())


def test_the_four_data_files_are_rewritten_to_lf_and_the_rest_is_left_alone(tmp_path):
    names = ("x.nodes.csv", "x.edges.csv", "x.reasoned.ttl", "x.cypher")
    for name in names:
        (tmp_path / name).write_bytes(b"a\r\nb\r\n")
    keep = tmp_path / "x.report.md"
    keep.write_bytes(b"# left alone\r\n")

    amt_phase.normalise_newlines([tmp_path / name for name in (*names, "x.report.md")])

    for name in names:
        assert (tmp_path / name).read_bytes() == b"a\nb\n", name
    assert keep.read_bytes() == b"# left alone\r\n"


# ---------------------------------------------------------------------------
# With the engine
# ---------------------------------------------------------------------------
needs_engine = pytest.mark.skipif(
    not ENGINE_INSTALLED, reason='AMT.engine is optional: pip install -e ".[amt]"'
)


@pytest.fixture(scope="module")
def engine_run(root, tmp_path_factory):
    if not ENGINE_INSTALLED:
        pytest.skip('AMT.engine is optional: pip install -e ".[amt]"')
    directory = tmp_path_factory.mktemp("amt")
    ttl = root / "output" / "romanempire" / "romanempire_amt.ttl"
    written = amt_phase.run(ttl, directory, options())
    return {path.name.removeprefix("romanempire_amt"): path for path in written}


@needs_engine
def test_the_engine_writes_all_six_formats(engine_run):
    assert set(engine_run) == set(amt_phase.OUTPUT_SUFFIXES)


@needs_engine
def test_the_file_passes_the_shacl_shapes(engine_run):
    """The point of the whole phase: our AMT Turtle is valid AMT."""
    report = engine_run[".report.md"].read_text(encoding="utf-8")
    assert "Validation passed" in report


@needs_engine
def test_reasoning_adds_edges_without_losing_any(engine_run):
    reasoned = engine_run[".reasoned.ttl"].read_text(encoding="utf-8")
    assert reasoned.count("rdf:subject") > 68


@needs_engine
def test_the_consistency_check_passes(engine_run):
    """Since S6b it does, for both datasets. It is the point of that step."""
    report = engine_run[".report.md"].read_text(encoding="utf-8")
    assert "All integrity axioms satisfied" in report


@needs_engine
def test_a_strict_run_succeeds_and_leaves_normalised_files(root, tmp_path):
    """Nothing is left to warn about, so --strict is no longer a failure.

    The line endings are checked here rather than in the plain run because
    `review` raises last on purpose: if a violation ever comes back, a stopped
    run must still not leave CRLF behind.
    """
    ttl = root / "output" / "romanempire" / "romanempire_amt.ttl"
    written = amt_phase.run(ttl, tmp_path, options(strict=True))
    assert len(written) == len(amt_phase.OUTPUT_SUFFIXES)
    assert b"\r\n" not in (tmp_path / "romanempire_amt.nodes.csv").read_bytes()


@needs_engine
def test_a_second_run_is_byte_identical(engine_run, root, tmp_path_factory):
    directory = tmp_path_factory.mktemp("amt-again")
    ttl = root / "output" / "romanempire" / "romanempire_amt.ttl"
    again = {p.name.removeprefix("romanempire_amt"): p for p in amt_phase.run(ttl, directory, options())}
    for suffix in DATA_SUFFIXES:
        assert again[suffix].read_bytes() == engine_run[suffix].read_bytes(), suffix


@needs_engine
@pytest.mark.parametrize("seed", ["1", "2"])
def test_the_hash_seed_no_longer_matters(engine_run, root, tmp_path, monkeypatch, seed):
    """PRIMER D-18, closed by AMT.engine 0.3.0.

    Up to 0.2 the engine applied its axioms in set order, so the provenance
    lists followed string hashing and the phase had to set PYTHONHASHSEED=0.
    Two different seeds standing in for the change of the string hash between
    Python 3.10 and 3.11: the four data files must not notice.
    """
    monkeypatch.setenv("PYTHONHASHSEED", seed)
    ttl = root / "output" / "romanempire" / "romanempire_amt.ttl"
    written = {p.name.removeprefix("romanempire_amt"): p for p in amt_phase.run(ttl, tmp_path, options())}
    for suffix in DATA_SUFFIXES:
        assert written[suffix].read_bytes() == engine_run[suffix].read_bytes(), suffix


@needs_engine
@pytest.mark.parametrize("dataset", ["romanempire", "potterlimes"])
def test_the_versioned_engine_output_is_what_the_engine_writes(root, tmp_path, dataset):
    """`output/<dataset>/amt/` is in the repository (S6c), so it must be current."""
    ttl = root / "output" / dataset / f"{dataset}_amt.ttl"
    written = {p.name: p for p in amt_phase.run(ttl, tmp_path, options(dataset=dataset))}
    for suffix in DATA_SUFFIXES:
        name = f"{dataset}_amt{suffix}"
        committed = root / "output" / dataset / "amt" / name
        assert committed.is_file(), f"{name} is missing from the repository"
        assert committed.read_bytes() == written[name].read_bytes(), name


# ---------------------------------------------------------------------------
# What the phase asks of the subprocess -- no engine needed
# ---------------------------------------------------------------------------
@pytest.fixture
def captured(monkeypatch):
    """Replace `subprocess.run` and record how the engine would have been called."""
    calls = []

    def fake_run(command, **kwargs):
        calls.append((command, kwargs))
        return SimpleNamespace(returncode=0, stdout="OK   done\n", stderr="")

    monkeypatch.setattr(amt_phase.subprocess, "run", fake_run)
    return calls


def test_the_phase_no_longer_pins_a_hash_seed(captured, tmp_path):
    amt_phase.invoke(tmp_path / "x_amt.ttl", tmp_path, verbose=False)
    _, kwargs = captured[0]
    assert "env" not in kwargs, "the child inherits the environment unchanged"


def test_minimal_is_the_default_and_entailment_has_to_be_asked_for(captured, tmp_path):
    amt_phase.invoke(tmp_path / "x_amt.ttl", tmp_path, verbose=False)
    amt_phase.invoke(tmp_path / "x_amt.ttl", tmp_path, verbose=False, minimal=False)
    default, entailment = captured[0][0], captured[1][0]
    assert default[-1] == "--minimal"
    assert "--minimal" not in entailment
