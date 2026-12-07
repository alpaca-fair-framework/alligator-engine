"""
Phase ``site`` -- the vocabulary and data-model pages and the redirect files.

Writes, below ``docs/``:

    vocab/index.html           the vocabulary page: every term of the vocabulary files
    vocab/alligator.ttl|rdf|jsonld   the merged vocabulary (core, semi-interval and provenance fragments)
    vocab/allen.ttl|rdf|jsonld       the Allen roles of the AMT file, namespace `allen:` (the axioms stay in the repository)
    vocab/alligator-overview.svg     the overview figure, drawn from the vocabulary
    ontology/index.html        the data-model page
    freksa/index.html          the information page on Allen's relations and Freksa's semi-intervals (py/site_freksa.py)

and, outside ``docs/``, from ``deploy/redirects.json``:

    deploy/archaeology.link/ontology/.htaccess   the namespace of the Allen roles
    deploy/w3id/ids/alligator/.htaccess|README.md   the entry for perma-id/w3id.org

Sources are the files of ``py/alligator/vocab/`` and ``deploy/redirects.json``;
nothing reads the clock, so two runs leave ``git status`` clean. A file is
written only when it changed: HTML, SVG and Turtle copies compare as text with
line ends normalised, RDF/XML and JSON-LD as *graphs*, because the byte layout
of a serialiser can change between rdflib releases and the content cannot.

Standalone:  python py/main.py site

The functions return the files they wrote; `main.py` logs them, so nothing is logged twice.
"""

from __future__ import annotations

import logging
from html import escape
from pathlib import Path

from rdflib import Graph, Literal, URIRef
from rdflib.compare import isomorphic
from rdflib.namespace import OWL, RDF, RDFS

import site_freksa as freksa
import site_redirects as redirects
import site_vocab as vocab

LOG = logging.getLogger("alligator")
ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"

#: (label, path from docs/, key); the first two are the pages of the viewer.
NAV = (
    ("Method test", "method-test.html", "method"),
    ("AGT format", "format.html", "format"),
    ("Vocabulary", "vocab/", "vocab"),
    ("Data model", "ontology/", "ontology"),
    ("Allen & Freksa", "freksa/", "freksa"),
)

ALLEN_ONTOLOGY = URIRef("http://archaeology.link/ontology/allen")


def shell(*, title: str, body: str, current: str, description: str = "") -> str:
    """A page one folder below docs/, in the frame of the viewer's other pages."""
    here = ' aria-current="page"'
    nav = "".join(
        f'<a class="theme" href="../{path}"{here if key == current else ""}>{escape(label)}</a>\n'
        for label, path, key in NAV
    )
    desc = f'<meta name="description" content="{escape(description, quote=True)}">\n' if description else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title>
{desc}<meta name="author" content="LEIZA, Florian Thiery, Allard W. Mees">
<link rel="icon" type="image/png" href="../assets/img/alligator-small.png">
<link rel="stylesheet" href="../assets/palette.css">
<link rel="stylesheet" href="../assets/site.css">
<script src="../assets/site.js"></script>
</head>
<body>
<header class="site"><div class="in">
<a class="brand" href="../index.html"><img src="../assets/img/alligator-small.png" alt="" width="38" height="44">ALLIGATOR.ENGINE</a>
<a class="theme push" href="https://alpaca-fair-framework.github.io/">Alpaka FAIR Framework</a>
{nav}<button type="button" class="theme" id="theme-toggle" aria-label="Switch between light and dark mode">Dark mode</button>
</div></header>

<main>
{body}
</main>

<footer class="site">
<p>MIT License (code), CC BY 4.0 (vocabulary) &middot; Leibniz-Zentrum f&uuml;r Arch&auml;ologie (LEIZA) &middot; Florian Thiery, Allard W. Mees &middot; part of the <a href="https://alpaca-fair-framework.github.io/">Alpaca FAIR Framework</a> &middot; <a href="https://github.com/alpaca-fair-framework/alligator-engine">GitHub</a> &middot; <a href="https://alpaca-fair-framework.github.io/amt-engine/">AMT.engine</a>. The pages of this folder are in English.</p>
</footer>
</body>
</html>
"""


# --------------------------------------------------------------------------- #
# writing
# --------------------------------------------------------------------------- #
def _normal(text: str) -> str:
    return text.replace("\r\n", "\n")


def write_text(path: Path, text: str) -> list[Path]:
    """Write ``text`` with LF unless the file already says the same."""
    if path.exists() and _normal(path.read_text(encoding="utf-8")) == _normal(text):
        return []
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(_normal(text), encoding="utf-8", newline="\n")
    return [path]


def write_graph(path: Path, graph: Graph, fmt: str) -> list[Path]:
    """Serialise ``graph``; an existing file that parses to the same graph stays as it is."""
    if path.exists():
        existing = Graph()
        try:
            existing.parse(path, format=fmt)
            if isomorphic(existing, graph):
                return []
        except Exception:  # noqa: BLE001 -- a damaged file is simply rewritten
            LOG.warning("      %s did not parse as %s; rewriting it", path.name, fmt)
    path.parent.mkdir(parents=True, exist_ok=True)
    data = graph.serialize(format=fmt)
    path.write_text(_normal(data), encoding="utf-8", newline="\n")
    return [path]


def allen_graph(roles: Graph) -> Graph:
    """The Allen roles and the concept of an event, with a header so that the namespace has a document.

    The axioms over the roles (about 6,000 triples) stay in `py/alligator/vocab/`; they are
    machinery of the AMT file, not what a reader of the namespace looks for.
    """
    graph = Graph()
    amt = "http://academic-meta-tool.xyz/vocab#"
    kept = {
        subject
        for kind in ("Role", "Concept")
        for subject in roles.subjects(RDF.type, URIRef(amt + kind))
    }
    for subject, predicate, obj in roles:
        if subject in kept:
            graph.add((subject, predicate, obj))
    for prefix, iri in (
        ("allen", vocab.ALLEN),
        ("amt", "http://academic-meta-tool.xyz/vocab#"),
        ("rdf", str(RDF)),
        ("rdfs", str(RDFS)),
        ("owl", str(OWL)),
        ("dc", "http://purl.org/dc/elements/1.1/"),
    ):
        graph.bind(prefix, iri, override=True, replace=True)
    dc = "http://purl.org/dc/elements/1.1/"
    graph.add((ALLEN_ONTOLOGY, RDF.type, OWL.Ontology))
    graph.add((ALLEN_ONTOLOGY, URIRef(dc + "title"), Literal("The Allen roles of the Alligator AMT file", lang="en")))
    graph.add((
        ALLEN_ONTOLOGY,
        URIRef(dc + "description"),
        Literal(
            "Roles of Allen's interval algebra and Freksa's semi-interval relations as Academic Meta Tool "
            "terms, and the concept of an event. Before 0.12.0 of alligator-engine they were published as http://rgzm.de/datingmechanism#.",
            lang="en",
        ),
    ))
    graph.add((ALLEN_ONTOLOGY, URIRef(dc + "creator"), Literal("Florian Thiery (Leibniz-Zentrum für Archäologie)")))
    graph.add((ALLEN_ONTOLOGY, URIRef(dc + "licence"), Literal("http://creativecommons.org/licenses/by/4.0/")))
    graph.add((ALLEN_ONTOLOGY, RDFS.seeAlso, URIRef("https://alpaca-fair-framework.github.io/alligator-engine/vocab/#allen-roles")))
    return graph


def pages() -> dict[Path, str]:
    """Every generated text file below docs/ and below deploy/: path -> text."""
    graph = vocab.vocabulary()
    where = vocab.origin()
    roles = vocab.allen_roles()
    found = {
        DOCS / "vocab" / "index.html": vocab.vocab_page(graph, roles, where, shell),
        DOCS / "vocab" / "alligator-overview.svg": vocab.overview_svg(),
        DOCS / "ontology" / "index.html": vocab.ontology_page(shell),
        DOCS / "freksa" / "index.html": freksa.freksa_page(shell),
    }
    found.update(redirects.outputs())
    return found


def run(*, args=None) -> list[Path]:
    """Write whatever is out of date and return the files written."""
    written: list[Path] = []
    for path, text in sorted(pages().items()):
        written += write_text(path, text)
    graph = vocab.vocabulary()
    allen = allen_graph(vocab.allen_roles())
    for name, source in (("alligator", graph), ("allen", allen)):
        written += write_text_ttl(DOCS / "vocab" / f"{name}.ttl", source)
        written += write_graph(DOCS / "vocab" / f"{name}.rdf", source, "xml")
        written += write_graph(DOCS / "vocab" / f"{name}.jsonld", source, "json-ld")
    return written


def write_text_ttl(path: Path, graph: Graph) -> list[Path]:
    """The Turtle copy: compared as a graph, written by rdflib."""
    return write_graph(path, graph, "turtle")
