"""Step S4b: the events output and the browser entry point.

The page runs `alligator.web.transform_json` under Pyodide. These tests call
the same function in plain Python, so what they pin down is the contract: the
files it returns are the files the command line writes, byte for byte, and a
broken input comes back as a message, not as a traceback. Pyodide itself was
run by hand against the committed package (PRIMER, S4b).
"""

from __future__ import annotations

import json
import subprocess
import sys
import zipfile
from pathlib import Path

import build_docs
import pytest
from alligator import web
from alligator.core import parse_formats, write
from alligator.outputs import events as events_module

ROOT = Path(__file__).resolve().parent.parent
DATASETS = ("romanempire", "potterlimes")


def agt_text(name: str) -> str:
    return (ROOT / "data" / name / f"{name}.agt").read_text(encoding="utf-8")


# ---------------------------------------------------------------------------
# the events file
# ---------------------------------------------------------------------------
def test_an_event_carries_its_ca_position_and_where_its_dates_came_from(potterlimes):
    items = {item["name"]: item for item in events_module.items(potterlimes)}
    assert len(items) == len(potterlimes.events)
    fixed = items["AlbLimes"]
    assert (fixed["start"], fixed["end"]) == (97.0, 260.0)
    assert fixed["start_given"] == 97.0 and fixed["end_given"] == 260.0
    assert fixed["class"] == "blue" and fixed["nn_start"] is None

    floating = items["NoordzeeKust"]
    assert floating["class"] == "orange"
    assert floating["end_given"] is None and floating["end_fixed"] is False
    assert floating["nn_end"] and floating["nn_end_distance"] > 0
    assert floating["start_fixed"] is True


def test_the_events_come_in_file_order_with_the_ids_of_the_other_files(potterlimes):
    from alligator.outputs import timeline

    assert [e["id"] for e in events_module.items(potterlimes)] == [i["id"] for i in timeline.items(potterlimes)]


def test_the_events_file_ends_in_a_newline(potterlimes, tmp_path):
    (path,) = events_module.write(potterlimes, tmp_path, "potterlimes")
    text = path.read_text(encoding="utf-8")
    assert path.name == "potterlimes_events.json" and text.endswith("\n") and "\r" not in text
    assert json.loads(text)


# ---------------------------------------------------------------------------
# the browser entry
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("name", DATASETS)
def test_a_browser_run_returns_the_files_the_command_line_writes(name, tmp_path):
    answer = web.transform(agt_text(name), name)
    assert answer["name"] == name
    committed = ROOT / "output" / name
    assert answer["files"], "nothing was written"
    for relative, text in answer["files"].items():
        assert (committed / relative).read_text(encoding="utf-8") == text, relative


def test_a_browser_run_writes_no_figures_and_no_reasoned_graph():
    names = set(web.transform(agt_text("potterlimes"), "potterlimes")["files"])
    assert "potterlimes_events.json" in names and "potterlimes_amt.ttl" in names
    assert not [n for n in names if n.startswith(("img/", "amt/"))]


def test_the_name_is_the_one_the_page_gave():
    files = web.transform(agt_text("potterlimes"), "mine")["files"]
    assert "mine_timeline.json" in files and not any(n.startswith("potterlimes") for n in files)


def test_a_file_that_is_not_an_agt_file_comes_back_as_a_message():
    answer = json.loads(web.transform_json("this is not an AGT file", "x"))
    assert list(answer) == ["error"] and "#data" in answer["error"]


def test_warnings_travel_with_the_answer():
    answer = json.loads(web.transform_json(agt_text("potterlimes"), "potterlimes"))
    assert answer["warnings"] == [] and "error" not in answer


def test_the_formats_of_a_browser_run_are_all_known():
    assert set(parse_formats(web.FORMATS)) == set(web.FORMATS.split(","))


def test_everything_a_browser_run_writes_is_what_write_would_write(potterlimes, tmp_path):
    written = write(potterlimes, tmp_path, "potterlimes", parse_formats(web.FORMATS))
    answer = web.transform(agt_text("potterlimes"), "potterlimes")
    assert sorted(p.name for p in written) == sorted(answer["files"])


# ---------------------------------------------------------------------------
# the package, unpacked the way the page unpacks it
# ---------------------------------------------------------------------------
def test_the_package_runs_from_an_unpacked_zip_with_nothing_but_rdflib(tmp_path):
    """Pyodide extracts the ZIP into a directory on sys.path; so does this."""
    package = build_docs.package(ROOT / "py" / "alligator", tmp_path / "alligator-engine.zip")
    target = tmp_path / "pkg"
    with zipfile.ZipFile(package) as archive:
        archive.extractall(target)
    code = (
        "import json, sys\n"
        "sys.path.insert(0, sys.argv[2])\n"
        "import alligator\n"
        "assert alligator.__file__.startswith(sys.argv[2]), alligator.__file__\n"
        "from alligator.web import transform_json\n"
        "answer = json.loads(transform_json(open(sys.argv[1], encoding='utf-8').read(), 'potterlimes'))\n"
        "print(json.dumps(answer['files']['potterlimes_graph.json']))\n"
    )
    result = subprocess.run(
        [sys.executable, "-I", "-c", code, str(ROOT / "data" / "potterlimes" / "potterlimes.agt"), str(target)],
        cwd=tmp_path,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    expected = (ROOT / "output" / "potterlimes" / "potterlimes_graph.json").read_text(encoding="utf-8")
    assert json.loads(result.stdout) == expected


# ---------------------------------------------------------------------------
# the format checker of the AGT format page
# ---------------------------------------------------------------------------
def test_the_format_check_reads_a_file_the_way_the_engine_does():
    answer = json.loads(web.check_json(agt_text("potterlimes")))
    assert answer["events"] == 8 and answer["floating_value"] == "9999"
    assert answer["rows"][0]["name"] and answer["provenance"] is None and answer["notes"] == []


def test_the_format_check_reports_the_provenance_block():
    from alligator import ca

    counts = (ROOT / "data" / "romanempire" / "counts.csv").read_text(encoding="utf-8")
    dates = (ROOT / "data" / "romanempire" / "dates.csv").read_text(encoding="utf-8")
    text = ca.counts_to_agt(counts, dates, ca.Options(min_types=1), name="romanempire")["agt"]
    answer = json.loads(web.check_json(text))
    assert answer["provenance"]["name"] == "romanempire"
    assert any("Java reader" in note for note in answer["notes"])


def test_the_format_check_names_a_repeated_event_and_a_broken_file():
    text = agt_text("romanempire")
    first = text.split("\n")[5]
    repeated = text.rstrip("\n") + "\n" + first + "\n"
    assert any("more than once" in n for n in json.loads(web.check_json(repeated))["notes"])
    assert "error" in json.loads(web.check_json("this is not an AGT file"))
