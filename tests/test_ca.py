"""Step S5: correspondence analysis, the AGT it writes and the record it keeps.

The analysis is pure Python (no numpy, so the browser loads nothing extra); it is
checked against numpy where numpy is installed, and against the ADP service's own
filter numbers on the potterlimes counts.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest
from alligator import agt, ca, web
from alligator.core import calculate
from alligator.outputs import provenance, rdf

ROOT = Path(__file__).resolve().parent.parent
MAIN = ROOT / "py" / "main.py"


def data(name: str, kind: str) -> str:
    return (ROOT / "data" / name / f"{kind}.csv").read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def roman():
    return ca.counts_to_agt(data("romanempire", "counts"), data("romanempire", "dates"), ca.Options(min_types=1), name="romanempire")


# -- the table ------------------------------------------------------------
def test_the_adp_minimum_conditions_give_the_adp_numbers():
    """Min 2 types / 2 units on potterlimes: 533 -> 396 entries, 128 types, 10 units."""
    table = ca.read_table(data("potterlimes", "counts"), ca.Options(min_types=2, min_units=2))
    assert (table.read, table.kept, len(table.rows), len(table.cols)) == (533, 396, 128, 10)
    assert table.discarded, "what the minimum dropped must be recorded"
    assert {item["kind"] for item in table.discarded} <= {"type", "unit"}


def test_a_matrix_layout_and_a_swap_read_the_same_table():
    lst = "a\tx\t3\na\ty\t1\nb\tx\t2\nb\ty\t5\nc\tx\t1\nc\ty\t1\n"
    matrix = "\tx\ty\na\t3\t1\nb\t2\t5\nc\t1\t1\n"
    one = ca.read_table(lst, ca.Options(layout="list"))
    two = ca.read_table(matrix, ca.Options(layout="matrix"))
    assert one.cells == two.cells
    swapped = ca.read_table(lst, ca.Options(layout="list", swap=True))
    assert {(unit, kind) for kind, unit in one.cells} == set(swapped.cells)


# -- the analysis ---------------------------------------------------------
def test_the_analysis_agrees_with_numpy():
    np = pytest.importorskip("numpy")
    table = ca.read_table(data("potterlimes", "counts"), ca.Options(min_types=2, min_units=2))
    analysis, _ = ca.analyse(table, 3, "maxabs")
    rows, cols = table.rows, table.cols
    n = np.zeros((len(rows), len(cols)))
    for (kind, unit), count in table.cells.items():
        n[rows.index(kind), cols.index(unit)] = count
    p = n / n.sum()
    r, c = p.sum(1), p.sum(0)
    s = (p - np.outer(r, c)) / np.sqrt(np.outer(r, c))
    u, d, vt = np.linalg.svd(s, full_matrices=False)
    assert np.allclose(analysis.eigenvalues, (d**2)[:3], atol=1e-10)
    g = (vt.T * d) / np.sqrt(c)[:, None]
    for position, unit in enumerate(cols):
        for axis in range(3):
            assert abs(abs(analysis.cols[unit][axis]) - abs(g[position, axis])) < 1e-9


def test_the_sign_convention_makes_the_run_repeatable(roman):
    again = ca.counts_to_agt(data("romanempire", "counts"), data("romanempire", "dates"), ca.Options(min_types=1), name="romanempire")
    assert again["agt"] == roman["agt"]


# -- the dates ------------------------------------------------------------
def test_a_date_that_is_not_a_number_is_named():
    bad = "Otho\tx\t69\n"
    with pytest.raises(Exception, match="Otho"):
        ca.read_dates(bad, None)


def test_without_dates_the_answer_is_a_template():
    out = ca.counts_to_agt(data("romanempire", "counts"), "", ca.Options(min_types=1))
    assert out["agt"] == "" and out["dates_template"] and out["provenance"] is None


# -- the AGT file and what it records --------------------------------------
def test_the_agt_file_round_trips_with_its_record(roman):
    parsed = agt.parse(roman["agt"])
    assert parsed.provenance == json.loads(json.dumps(roman["provenance"]))
    assert agt.dumps(parsed) == roman["agt"]
    assert "#provenance" in roman["agt"]


def test_the_record_says_what_was_chosen_and_what_was_left_out():
    out = ca.counts_to_agt(data("potterlimes", "counts"), data("potterlimes", "dates"), ca.Options(min_types=2, min_units=2), name="potterlimes")
    record = out["provenance"]
    assert record["settings"]["minimum_for_types"] == 2 and record["settings"]["minimum_for_units"] == 2
    assert record["input"]["entries"] == 533 and record["input"]["entries_kept"] == 396
    assert record["input"]["counts_sha256"] and len(record["input"]["counts_sha256"]) == 64
    assert record["discarded"]["by_minimum"]
    assert round(sum(record["result"]["explained_percent"]), 0) <= 100


def test_a_file_without_a_record_has_none():
    text = (ROOT / "data" / "romanempire" / "romanempire.agt").read_text(encoding="utf-8")
    assert agt.parse(text).provenance is None


def test_no_provenance_leaves_the_file_readable_for_the_java_reader():
    out = ca.counts_to_agt(data("romanempire", "counts"), data("romanempire", "dates"), ca.Options(min_types=1, embed=False))
    assert "#provenance" not in out["agt"] and agt.parse(out["agt"]).provenance is None


def test_a_broken_trailer_is_a_clear_error(roman):
    with pytest.raises(agt.AgtError, match="provenance"):
        agt.parse(roman["agt"].split("#provenance")[0] + "#provenance\n{not json")


# -- RDF ------------------------------------------------------------------
def test_the_alligator_turtle_carries_the_record_when_there_is_one(roman):
    result = calculate(agt.parse(roman["agt"]))
    text = rdf.rdf(result)
    assert "CorrespondenceAnalysis" in text and "prov#wasGeneratedBy" in text
    from rdflib import Graph

    graph = Graph().parse(data=text, format="turtle")
    assert len(graph) > 0


def test_the_committed_datasets_have_no_provenance_block(romanempire):
    assert "CorrespondenceAnalysis" not in rdf.rdf(romanempire)


def test_the_provenance_file_is_valid_turtle_and_names_what_was_dropped():
    from rdflib import Graph, URIRef

    out = ca.counts_to_agt(data("potterlimes", "counts"), data("potterlimes", "dates"), ca.Options(min_types=2, min_units=2), name="potterlimes")
    graph = Graph().parse(data=provenance.prefixed(provenance.turtle(out["provenance"])), format="turtle")
    discarded = URIRef("http://archaeology.link/ontology#discarded")
    assert len(list(graph.objects(None, discarded))) >= len(out["provenance"]["discarded"]["by_minimum"])


# -- the browser entry and the command line --------------------------------
def test_the_browser_entry_returns_the_record_as_json_and_turtle():
    answer = web.ca(data("romanempire", "counts"), data("romanempire", "dates"), {"min_types": 1, "name": "romanempire"})
    assert json.loads(answer["provenance_json"])["name"] == "romanempire"
    assert "CorrespondenceAnalysis" in answer["provenance_ttl"]


def test_the_browser_entry_reports_a_broken_table_as_a_message():
    answer = json.loads(web.ca_json("only one column\n", "", {}))
    assert "error" in answer


def test_the_ca_phase_writes_agt_json_turtle_and_the_calculations(tmp_path):
    done = subprocess.run(
        [sys.executable, str(MAIN), "ca", "--dataset", "romanempire", "--out", str(tmp_path), "--min-types", "1"],
        capture_output=True, text=True, cwd=ROOT,
    )
    assert done.returncode == 0, done.stderr + done.stdout
    folder = tmp_path / "romanempire"
    for suffix in ("agt", "json", "ttl", "txt"):
        assert (folder / f"romanempire_ca.{suffix}").is_file(), suffix
    assert agt.parse((folder / "romanempire_ca.agt").read_text(encoding="utf-8")).provenance


# -- the printed calculations and the plots ---------------------------------
def adp_example() -> dict:
    """The run shown on the ADP page: potterlimes, at least 4 per type and 2 per unit."""
    return ca.counts_to_agt(data("potterlimes", "counts"), "", ca.Options(min_types=4, min_units=2), name="potterlimes")


def test_the_report_has_the_numbers_the_adp_page_prints():
    text = adp_example()["report"]
    assert "0.259616   36.5   36.5   *********" in text
    assert "Total: 0.711290 100.0" in text
    germanus = next(line for line in text.splitlines() if "| Germanus i " in line)
    # mass, quality, inertia and the first axis: as printed by the ADP (the sign is the convention's)
    assert germanus.split("|")[2].split() == ["53", "887", "128"]
    assert germanus.split("|")[3].split()[1:] == ["799", "281"]
    assert abs(int(germanus.split("|")[3].split()[0])) == 1170


def test_the_report_has_every_section_and_echoes_the_file():
    text = adp_example()["report"]
    for heading in ("Settings:", "Data matrix", "Principal inertias", "Rows (types):", "Columns (units):", "Coordinates for the 3D view", "Your uploaded file:"):
        assert heading in text, heading
    assert text.rstrip().endswith(data("potterlimes", "counts").replace("\r\n", "\n").strip("\n").splitlines()[-1])
    assert "\r" not in text and "-0.0000" not in text and "\t\"" in text


def test_the_report_is_the_same_every_time_and_comes_with_or_without_dates(roman):
    again = ca.counts_to_agt(data("romanempire", "counts"), data("romanempire", "dates"), ca.Options(min_types=1), name="romanempire")
    assert roman["report"] == again["report"]
    bare = ca.counts_to_agt(data("romanempire", "counts"), "", ca.Options(min_types=1), name="romanempire")
    assert bare["agt"] == "" and bare["report"] == roman["report"]
    assert bare["plot"] == roman["plot"]


def test_the_plot_data_holds_every_type_and_unit_and_the_share_of_the_axes():
    answer = adp_example()
    plot = answer["plot"]
    assert (len(plot["types"]), len(plot["units"])) == (37, 8)
    assert plot["percent"] == [36.5, 14.9, 14.5]
    assert set(plot["types"][0]) == {"name", "x", "y", "z"}


def test_the_browser_entry_carries_the_report_and_the_plot():
    answer = json.loads(web.ca_json(data("romanempire", "counts"), data("romanempire", "dates"), {"name": "romanempire"}))
    assert answer["report"].startswith("Correspondence analysis: romanempire")
    assert answer["plot"]["types"] and answer["plot"]["units"]
