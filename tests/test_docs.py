"""Step S4: the static site.

Two halves. `build_docs` is ours and is tested like the writers: what it copies,
what it leaves out, that it is byte-stable and that it clears what is no longer
there. The authored page is tested only for what can be checked without a
browser -- that it stays offline, and that the files it asks for are the files
the build produces. How it *looks* was checked by opening it, not by a test.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import build_docs
import pytest
from alligator.core import AlligatorError

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"


def tree(directory: Path) -> dict[str, bytes]:
    return {
        str(path.relative_to(directory)): path.read_bytes()
        for path in sorted(directory.rglob("*"))
        if path.is_file()
    }


@pytest.fixture
def output(tmp_path) -> Path:
    """A miniature `output/`: one full dataset, one with the AMT phase missing."""
    out = tmp_path / "output"
    for name, with_amt in (("alpha", True), ("beta", False)):
        base = out / name
        (base / "img").mkdir(parents=True)
        for pattern in (
            "{ds}_timeline.json", "{ds}_graph.json", "{ds}_matrix_allen.json",
            "{ds}_matrix_dist.json", "{ds}_matrix_allen.csv", "{ds}_matrix_dist.csv",
            "{ds}_events.json", "{ds}.ttl", "{ds}_amt.ttl", "{ds}.cypher", "img/{ds}_timeline.svg",
        ):  # fmt: skip
            (base / pattern.format(ds=name)).write_text(f"{name} {pattern}\n", encoding="utf-8")
        (base / f"{name}_amt.jpg").write_bytes(b"\xff\xd8 not copied")
        (base / "img" / f"{name}_graph.jpg").write_bytes(b"\xff\xd8 not copied")
        if with_amt:
            (base / "amt").mkdir()
            for suffix in (".reasoned.ttl", ".cypher", ".nodes.csv", ".edges.csv", ".html", ".report.md"):
                (base / "amt" / f"{name}_amt{suffix}").write_text("x\n", encoding="utf-8")
    (out / "README.md").write_text("not a dataset\n", encoding="utf-8")
    return out


# ---------------------------------------------------------------------------
# build_docs
# ---------------------------------------------------------------------------
def test_datasets_are_the_directories_that_hold_results(output):
    assert build_docs.datasets(output) == ["alpha", "beta"]


def test_a_directory_without_results_is_not_a_dataset(output):
    (output / "empty").mkdir()
    (output / "empty" / "notes.txt").write_text("x", encoding="utf-8")
    assert "empty" not in build_docs.datasets(output)


def test_the_files_are_copied_byte_for_byte(output, tmp_path):
    docs = tmp_path / "docs"
    build_docs.run(output, docs, None)
    for relative in ("alpha/alpha_timeline.json", "alpha/amt/alpha_amt.nodes.csv", "beta/beta.ttl"):
        assert (docs / "data" / relative).read_bytes() == (output / relative).read_bytes()


def test_what_the_site_does_not_show_is_left_out(output, tmp_path):
    """JPEGs (three megabytes for two datasets), the engine's HTML page and report."""
    docs = tmp_path / "docs"
    build_docs.run(output, docs, None)
    names = {path.name for path in (docs / "data").rglob("*") if path.is_file()}
    assert not [n for n in names if n.endswith((".jpg", ".html", ".report.md"))]
    assert "README.md" not in names


def test_the_index_lists_what_exists_and_no_more(output, tmp_path):
    docs = tmp_path / "docs"
    build_docs.run(output, docs, None)
    index = json.loads((docs / "data" / "index.json").read_text(encoding="utf-8"))

    assert index["format"] == build_docs.INDEX_FORMAT
    assert [d["id"] for d in index["datasets"]] == ["alpha", "beta"]
    alpha, beta = (d["files"] for d in index["datasets"])
    assert alpha["reasoned_nodes"] == "alpha/amt/alpha_amt.nodes.csv"
    assert alpha["timeline"] == "alpha/alpha_timeline.json"
    assert "reasoned_nodes" not in beta, "no AMT phase, so no reasoned view is offered"
    assert "fig_graph" not in beta, "only the SVG that exists is listed"
    for files in (alpha, beta):
        for relative in files.values():
            assert (docs / "data" / relative).is_file(), relative


def test_two_runs_give_the_same_bytes(output, tmp_path):
    docs = tmp_path / "docs"
    build_docs.run(output, docs, None)
    first = tree(docs)
    build_docs.run(output, docs, None)
    assert tree(docs) == first


def test_what_is_no_longer_in_output_leaves_the_site(output, tmp_path):
    docs = tmp_path / "docs"
    build_docs.run(output, docs, None)
    (output / "alpha" / "alpha.cypher").unlink()
    for path in (output / "beta").rglob("*"):
        if path.is_file():
            path.unlink()
    build_docs.run(output, docs, None)

    assert not (docs / "data" / "alpha" / "alpha.cypher").exists()
    assert not (docs / "data" / "beta").exists()
    index = json.loads((docs / "data" / "index.json").read_text(encoding="utf-8"))
    assert [d["id"] for d in index["datasets"]] == ["alpha"]
    assert "cypher" not in index["datasets"][0]["files"]


def test_only_docs_data_is_touched(output, tmp_path):
    """The authored page is never overwritten or removed by a rebuild."""
    docs = tmp_path / "docs"
    (docs / "assets").mkdir(parents=True)
    (docs / "index.html").write_text("<!-- hand-written -->\n", encoding="utf-8")
    (docs / "assets" / "app.js").write_text("// hand-written\n", encoding="utf-8")
    build_docs.run(output, docs, None)
    assert (docs / "index.html").read_text(encoding="utf-8") == "<!-- hand-written -->\n"
    assert (docs / "assets" / "app.js").read_text(encoding="utf-8") == "// hand-written\n"


def test_nothing_to_show_is_an_error_that_names_the_phase_to_run(tmp_path):
    (tmp_path / "output").mkdir()
    with pytest.raises(AlligatorError, match="python py/main.py alligator"):
        build_docs.run(tmp_path / "output", tmp_path / "docs", None)
    with pytest.raises(AlligatorError, match="python py/main.py alligator"):
        build_docs.run(tmp_path / "missing", tmp_path / "docs", None)


def test_the_index_has_no_clock_and_no_absolute_path(output, tmp_path):
    docs = tmp_path / "docs"
    build_docs.run(output, docs, None)
    text = (docs / "data" / "index.json").read_text(encoding="utf-8")
    assert str(tmp_path) not in text
    assert not re.search(r"\d{4}-\d{2}-\d{2}", text)
    assert text.endswith("\n") and "\r" not in text


# ---------------------------------------------------------------------------
# The committed site
# ---------------------------------------------------------------------------
def test_the_committed_data_is_what_the_build_makes_from_output(tmp_path):
    """`docs/data/` is generated and archived; this is what notices it going stale."""
    build_docs.run(ROOT / "output", tmp_path, None)
    assert tree(tmp_path / "data") == tree(DOCS / "data")


ASSETS = DOCS / "assets"


def script(name: str) -> str:
    return (ASSETS / name).read_text(encoding="utf-8")


def test_every_view_of_the_page_is_fed_by_a_file_the_build_writes():
    text = script("app.js")
    needed = {
        key
        for match in re.findall(r"needs: \[([^\]]*)\]", text)
        for key in re.findall(r'"(\w+)"', match)
    }
    assert needed and needed <= set(build_docs.FILES)
    downloads = re.search(r"var DOWNLOADS = \[(.*?)\];", text, flags=re.S).group(1)
    offered = set(re.findall(r'"(\w+)"', downloads))
    assert offered <= set(build_docs.FILES), offered - set(build_docs.FILES)
    # a label in both languages for every download and every view
    for language in ("en", "de"):
        block = re.search(language + r": \{(.*?)\n    \}", text, flags=re.S).group(1)
        for key in offered:
            assert f'"dl.{key}"' in block, (language, key)
        for view in re.findall(r'\{ id: "(\w+)", needs', text):
            assert f'"view.{view}"' in block, (language, view)


def test_the_names_of_an_uploaded_dataset_are_the_names_the_build_copies():
    """The page maps the files `alligator.web` returns onto the same keys as the index."""
    suffixes = dict(re.findall(r'(\w+): "([^"]+)"', re.search(
        r"var UPLOAD_SUFFIX = \{(.*?)\};", script("app.js"), flags=re.S).group(1)))
    assert suffixes
    for key, suffix in suffixes.items():
        assert build_docs.FILES[key].format(ds="x") == "x" + suffix, key


def test_the_page_opens_offline():
    """No CDN, no web font, no analytics: what loads with the page is a local path.

    The one outside address is Pyodide, fetched by `upload.js` after a file has
    been chosen -- and nowhere else.
    """
    html = (DOCS / "index.html").read_text(encoding="utf-8")
    for attribute in re.findall(r'<(?:script|link|img)\b[^>]*?\b(?:src|href)="([^"]+)"', html):
        assert not re.match(r"(https?:)?//", attribute), attribute
    for name in ("app.css", "site.css", "palette.css"):
        css = script(name)
        assert "url(http" not in css and "@import" not in css, name
    for name in ("app.js", "charts.js", "figure.js"):
        text = script(name)
        assert not re.search(r"""fetch\(\s*["']https?:""", text), name
        assert "cdn." not in text and "$.ajax" not in text and "API_URL" not in text, name
    upload = script("upload.js")
    assert set(re.findall(r"https?://([\w.]+)", upload)) == {"cdn.jsdelivr.net"}


def test_the_local_files_the_page_names_exist():
    html = (DOCS / "index.html").read_text(encoding="utf-8")
    for attribute in re.findall(r'(?:src|href)="([^"#:]+)"', html):
        assert (DOCS / attribute).exists(), attribute
    for name in ("app.css", "site.css"):
        for url in re.findall(r'url\("([^"]+)"\)', script(name)):
            assert (ASSETS / url).resolve().exists(), url


def test_every_vendored_file_is_accounted_for_in_the_licence_table():
    table = (DOCS / "vendor" / "LICENSES.md").read_text(encoding="utf-8")
    for path in sorted((DOCS / "vendor").rglob("*")):
        if path.is_file() and path.name not in ("LICENSES.md", "LICENSE") and path.suffix != ".woff2":
            assert path.name in table, f"{path.name} has no row in vendor/LICENSES.md"
    assert "roboto" in table.lower() and (DOCS / "vendor" / "roboto" / "LICENSE").is_file()
    assert (DOCS / ".nojekyll").is_file()


def test_every_figure_of_the_page_offers_svg_png_and_full_screen():
    """The bar is created once, in figure.js; each view that draws hands it an SVG."""
    figure = script("figure.js")
    for word in ("toSvg", "toPng", "requestFullscreen", "3200"):
        assert word in figure, word
    app = script("app.js")
    assert app.count("figure(function") >= 4, "timeline, matrix, graph and reasoned graph"
    assert "Figure.bar(" in app and "fromChart" in app and "fromNetwork" in app and "fromTable" in app
    for language in ("fig.svg", "fig.png", "fig.full"):
        assert app.count(f'"{language}"') == 2


def test_the_package_for_the_browser_is_reproducible_and_complete(tmp_path):
    import zipfile

    package = build_docs.package(ROOT / "py" / "alligator", tmp_path / "a.zip")
    again = build_docs.package(ROOT / "py" / "alligator", tmp_path / "b.zip")
    assert package.read_bytes() == again.read_bytes()
    with zipfile.ZipFile(package) as archive:
        infos = archive.infolist()
        names = [info.filename for info in infos]
    assert names == sorted(names)
    assert {info.date_time for info in infos} == {build_docs.ZIP_DATE}
    assert {info.compress_type for info in infos} == {zipfile.ZIP_STORED}
    for needed in (
        "alligator/web.py", "alligator/core.py", "alligator/vocab/alligator.ttl",
        "alligator/vocab/amt_allen_axioms.ttl", "alligator/vocab/freksa_axioms.ttl",
        "alligator/vocab/semi_intervals.ttl", "alligator/outputs/events.py",
    ):
        assert needed in names, needed
    assert not [n for n in names if "__pycache__" in n or n.endswith((".md", ".pyc"))]


def test_the_index_names_the_package(output, tmp_path):
    build_docs.run(output, tmp_path / "docs", None)
    index = json.loads((tmp_path / "docs" / "data" / "index.json").read_text(encoding="utf-8"))
    assert index["package"] == build_docs.PACKAGE
    assert (tmp_path / "docs" / "data" / build_docs.PACKAGE).is_file()


def test_the_semi_interval_matrix_is_part_of_the_site_data():
    """Step S8c: the page offers it, so the phase has to copy it."""
    assert build_docs.FILES["matrix_semi"] == "{ds}_matrix_semi.json"
    assert build_docs.FILES["matrix_semi_csv"] == "{ds}_matrix_semi.csv"


def test_the_page_offers_both_steps_and_all_three_timelines():
    """Step 1 (counts and dates -> AGT) and step 2 (AGT -> Alligator), and the classic zoom view."""
    page = (DOCS / "index.html").read_text(encoding="utf-8")
    for identifier in (
        "ca-counts-file", "ca-dates-file", "ca-layout", "ca-sep", "ca-quote", "ca-header", "ca-swap",
        "ca-min-types", "ca-min-units", "ca-run", "ca-record", "ca-download-agt", "ca-download-json",
        "ca-download-ttl", "ca-use", "upload-progress",
    ):
        assert f'id="{identifier}"' in page, identifier
    script = (DOCS / "assets" / "app.js").read_text(encoding="utf-8")
    assert "mode.classic" in script and "showClassic" in script
    assert "alligator-engine.zip" in page or "alligator-engine.zip" in script or "package" in script


def test_the_old_package_name_is_gone():
    assert not (DOCS / "data" / "alligator-py.zip").exists()
    assert (DOCS / "data" / "alligator-engine.zip").is_file()


PAGES = ("index.html", "method-test.html", "format.html")


@pytest.mark.parametrize("name", PAGES)
def test_every_page_opens_offline_and_names_only_files_that_exist(name):
    html = (DOCS / name).read_text(encoding="utf-8")
    for attribute in re.findall(r'<(?:script|link|img)\b[^>]*?\b(?:src|href)="([^"]+)"', html):
        assert not re.match(r"(https?:)?//", attribute), attribute
    for attribute in re.findall(r'(?:src|href)="([^"#:]+)"', html):
        assert (DOCS / attribute).exists(), (name, attribute)


def test_the_pages_link_to_each_other():
    for name in PAGES:
        html = (DOCS / name).read_text(encoding="utf-8")
        assert 'href="method-test.html"' in html and 'href="format.html"' in html, name


def test_the_start_page_starts_empty_and_offers_examples_below_the_data():
    """No dataset is chosen at the start; the output choice comes after the data steps."""
    page = (DOCS / "index.html").read_text(encoding="utf-8")
    assert page.index('id="upload"') < page.index('id="outputs"') < page.index('id="stage"')
    assert 'id="ca-example"' in page and 'id="agt-example"' in page
    assert 'id="views"' in page and page.index('id="views"') > page.index('id="outputs"')
    app = script("app.js")
    assert "showEmpty" in app and 'choose.option' in app


def test_the_method_test_page_shows_the_emperors_with_the_java_originals():
    page = (DOCS / "method-test.html").read_text(encoding="utf-8")
    assert 'data-dataset="romanempire"' in page and 'id="views"' in page
    for original in re.findall(r'href="(data/originals/[^"]+)"', page):
        assert (DOCS / original).is_file(), original


def test_the_examples_and_originals_are_part_of_the_site_data(output, tmp_path):
    build_docs.run(output, tmp_path, None)
    index = json.loads((tmp_path / "data" / "index.json").read_text(encoding="utf-8"))
    examples = index["examples"]
    assert {item["id"] for item in examples["counts"]} >= {"romanempire", "potterlimes"}
    assert {"limes_HadriansWall_NoordzeeKust", "romanempire"} <= {item["id"] for item in examples["agt"]}
    for path in [i["counts"] for i in examples["counts"]] + [i["dates"] for i in examples["counts"]] + [
        i["file"] for i in examples["agt"]
    ] + examples["originals"]:
        assert (tmp_path / "data" / path).is_file(), path


def test_the_reference_copies_are_what_the_data_says():
    """The method test data are the committed data: v2 is the AGT file, v1 the counts."""
    mt = ROOT / "reference" / "alligator-mt-data"
    assert (mt / "v2" / "romanempire.agt").read_bytes() == (ROOT / "data" / "romanempire" / "romanempire.agt").read_bytes()
    assert (mt / "v1" / "alligator_re_ca.csv").read_bytes() == (ROOT / "data" / "romanempire" / "counts.csv").read_bytes()
    for name in ("alligator-mt-data", "alligator-format"):
        assert (ROOT / "reference" / name / "README.md").is_file()


def test_every_name_the_charts_use_is_defined():
    """A name that went missing in an edit only shows in the browser: `ALLEN_GROUP` did."""
    charts = script("charts.js")
    for name in ("ALLEN_GROUP", "SPOTS"):
        assert re.search(rf"\bvar {name}\b", charts), name
    for name in re.findall(r"\b(ALLEN_GROUP|SPOTS)\b\[", charts):
        assert re.search(rf"\bvar {name}\b", charts)


def test_the_header_is_a_row_of_buttons_and_the_steps_are_tabs():
    for name in PAGES:
        page = (DOCS / name).read_text(encoding="utf-8")
        assert "ALLIGATOR.ENGINE" in page, name
        header = page[page.index("<header"):page.index("</header>")]
        menu = page[page.index("<nav class=\"menu\""):page.index("</nav>")]
        assert 'href="method-test.html"' in menu and 'href="format.html"' in menu, name
        assert "PRIMER" not in header and "AMT.runner" not in header, name
    for name in ("index.html", "method-test.html"):
        page = (DOCS / name).read_text(encoding="utf-8")
        assert 'id="tab-step1"' in page and 'id="tab-step2"' in page, name
        assert 'id="ca-run"' in page and 'id="step2" hidden' in page, name
    method = (DOCS / "method-test.html").read_text(encoding="utf-8")
    assert method.index('id="upload"') < method.index('id="outputs"')


def test_step_one_shows_the_plots_and_the_calculations():
    app = script("app.js")
    for name in ("index.html", "method-test.html"):
        page = (DOCS / name).read_text(encoding="utf-8")
        for needle in ('id="ca-2d"', 'id="ca-3d"', 'id="ca-report"', 'id="ca-download-txt"', 'id="ca-agt-part"'):
            assert needle in page, (name, needle)
    for needle in ("showCaFigures", "Charts.caPlot", "Charts.ca3d", 'save("report", "txt"'):
        assert needle in app, needle
    charts = script("charts.js")
    assert "event.group" in charts and "labels" in charts


def test_step_one_can_apply_the_settings_before_it_calculates():
    app = script("app.js")
    for name in ("index.html", "method-test.html"):
        page = (DOCS / name).read_text(encoding="utf-8")
        for needle in ('id="ca-preview-run"', 'id="ca-preview"', 'id="ca-preview-table"', 'id="ca-preview-counts"', 'id="ca-preview-2d"'):
            assert needle in page, (name, needle)
    for needle in ("runPreview", "renderPreview", "Upload.caPreview", '"ca-sign": ["lapack"'):
        assert needle in app, needle
    assert "caPreview" in script("upload.js") and 'settings.sign !== "lapack"' in script("upload.js")
    assert "dotRadius" in script("charts.js") and "drawPreviewPlot" in app
    assert "max-height: 24.5rem" in script("app.css")


def test_the_3d_plot_zooms_and_the_footer_has_no_primer_link():
    charts = script("charts.js")
    assert '"wheel"' in charts and "view.zoom" in charts and '"dblclick"' in charts
    for name in ("index.html", "method-test.html", "format.html"):
        assert "PRIMER.md" not in (DOCS / name).read_text(encoding="utf-8"), name
    assert 'document.getElementById("ca-preview").hidden = true' in script("app.js")


def test_the_correspondence_analysis_is_a_view_of_its_own_and_not_a_side_panel():
    app = script("app.js")
    assert '{ id: "ca", needs: ["events"] }' in app and "function showCa" in app
    assert "sidePanel(" not in app and "ca-big" in script("app.css")


def test_the_graph_can_be_focused_and_the_matrix_ordered_by_start():
    app = script("app.js")
    assert "graph.hint" in app and 'network.on("click"' in app
    assert "msort" in app and "cross" in script("app.css")


def test_step_three_runs_amt_engine_in_the_browser():
    page = (DOCS / "index.html").read_text(encoding="utf-8")
    for needle in ('id="tab-step3"', 'id="step3"', 'id="amt-run"', 'id="amt-source"', 'id="amt-minimal"', 'id="amt-validate"'):
        assert needle in page, needle
    app = script("app.js")
    assert "runAmt" in app and "Upload.amt" in app and "index.amt_package" in app
    upload = script("upload.js")
    assert "amt_json" in upload and "pyshacl" in upload


def test_the_amt_explorer_is_vendored_with_its_licences_and_takes_the_handed_over_turtle():
    explorer = DOCS / "amt-explorer"
    for needed in ("index.html", "handoff.js", "js/amt.js", "js/LICENSE", "vendor/n3/LICENSE", "vendor/vis/LICENSE-MIT",
                   "vendor/jquery/LICENSE.txt", "vendor/materialize/LICENSE", "vendor/material-icons/LICENSE"):
        assert (explorer / needed).is_file(), needed
    page = (explorer / "index.html").read_text(encoding="utf-8")
    assert page.index("handoff.js") < page.index("js/amt.js") < page.index("alligatorHandoffInstall")
    assert "alligator.amt.handoff" in (explorer / "handoff.js").read_text(encoding="utf-8")
    for line in page.splitlines():
        assert "src=\"http" not in line and "href=\"http" not in line.replace("https://alpaca-fair-framework.github.io/amt-engine/", "")
    table = (DOCS / "vendor" / "LICENSES.md").read_text(encoding="utf-8")
    assert "amt-explorer/vendor/n3" in table and "handoff.js" in table


def test_step_two_offers_step_three_and_step_three_starts_by_itself():
    page = (DOCS / "index.html").read_text(encoding="utf-8")
    for needle in ('id="to-amt"', 'id="to-amt-button"', 'id="amt-busy"', 'id="amt-explorer"', 'id="amt-explorer-link"'):
        assert needle in page, needle
    app = script("app.js")
    assert "function goToStep3" in app and "runAmt();" in app and "offerStep3()" in app and "alligator.amt.handoff" in app
    assert ".busy[hidden]" in script("app.css")


def test_step_three_buttons_look_like_those_of_step_one_and_hide_the_output_of_step_two():
    page = (DOCS / "index.html").read_text(encoding="utf-8")
    for button in ("amt-run", "amt-explorer-link", "to-amt-button"):
        assert re.search(r'<button type="button" id="%s" class="btn-s' % button, page), button
    assert "primary" not in page
    app = script("app.js")
    css = script("app.css")
    assert 'classList.toggle("on-step3"' in app and "body.on-step3 #outputs" in css and "body.on-step3 #stage" in css


def test_the_allen_chain_and_the_reasoned_graph_are_views_that_a_run_of_step_three_feeds():
    page = (DOCS / "index.html").read_text(encoding="utf-8")
    app = script("app.js")
    charts = script("charts.js")
    assert '{ id: "chain", needs: ["events", "matrix_allen"] }' in app and "function showChain" in app
    assert "chain: chain" in charts and "plot_allen_chain" in charts
    # one layout helper for both networks, a focus and a weight filter for the reasoned graph
    assert "function arrange" in app and "state.minWeight" in app and "reasoned.hint" in app
    # a run of step 3 registers its files as views of the dataset and offers to show them
    assert "function registerAmt" in app and "function showAmtResult" in app
    assert 'id="amt-show" class="btn-s on"' in page
    assert "chain-chip" in script("app.css")
    # events with the same midpoint are neighbours of the chain too; the way on to step 3 is at the right edge
    assert "j < i && (before === null || j > before)" in charts
    assert "#to-amt { text-align: right; }" in script("app.css")
