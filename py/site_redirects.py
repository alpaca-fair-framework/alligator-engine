"""
Persistent addresses of the Alligator vocabulary, from ``deploy/redirects.json``.

One JSON file describes two redirect layers: the web server of archaeology.link
(the namespace of the Allen roles, ``http://archaeology.link/ontology/allen``)
and the entry at w3id.org/alligator/. From it come

* the two ``.htaccess`` files and the README of the w3id entry (``render_*``), and
* ``resolve()``: what a request must answer, as (status, Location). The tests use
  it to check that every target exists in ``docs/``.

Modelled on ``py/site_redirects.py`` of amt-engine, which reads YAML; this
repository reads JSON so that it needs no further dependency. Nothing here reads
the clock; the output depends on the JSON alone.
"""

from __future__ import annotations

import json
import re
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REDIRECTS_FILE = ROOT / "deploy" / "redirects.json"

#: Accept header -> key under `vocab`, first match wins; the same regular
#: expressions in Apache and in `resolve()`.
NEGOTIATION = [
    ("turtle", r"text/turtle|application/x-turtle"),
    ("rdfxml", r"application/rdf\+xml"),
    ("jsonld", r"application/(ld\+)?json"),
]


def load(path: Path = REDIRECTS_FILE) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _target(cfg: dict, to: str) -> str:
    return to if to.startswith("http") else cfg["pages"] + to


def resolve(cfg: dict, site: str, path: str, accept: str = "") -> tuple[int, str] | None:
    """(status, absolute Location) for ``path`` below the site's base, or None."""
    entry = cfg["sites"][site]
    path = path.strip("/")
    for route in entry["routes"]:
        if route["path"] != path:
            continue
        if route.get("vocab"):
            vocab = cfg["vocabs"][route["vocab"]]
            for key, pattern in NEGOTIATION:
                if re.search(pattern, accept or ""):
                    return entry["vocab_status"], _target(cfg, vocab[key])
            return entry["vocab_status"], _target(cfg, vocab["html"])
        return route.get("status", entry["status"]), _target(cfg, route["to"])
    return None


def local_targets(cfg: dict) -> list[str]:
    """Every target on our own pages (relative to ``pages``), without duplicates, sorted."""
    found = {to for vocab in cfg["vocabs"].values() for to in vocab.values()}
    for entry in cfg["sites"].values():
        for route in entry["routes"]:
            if "to" in route and not route["to"].startswith("http"):
                found.add(route["to"])
    return sorted(found)


def _pattern(path: str) -> str:
    return "^$" if path == "" else "^" + re.escape(path).replace("\\/", "/") + "/?$"


def render_header(cfg: dict, site: str) -> list[str]:
    """The comment block at the top of the w3id.org entry."""
    entry = cfg["sites"][site]
    contact = cfg["contact"]
    base = entry["rewrite_base"]
    shown = [base + r["path"] for r in entry["routes"]]
    col = max(len(x) for x in shown) + 2
    lines = [
        f"# https://w3id.org{base} — permanent identifiers for the",
        "# Alligator vocabulary and its Allen roles.",
        "#",
        "# Addresses in use:",
        "#",
    ]
    for address, route in zip(shown, entry["routes"]):
        wrapped = textwrap.wrap(route["about"], width=78 - 2 - col, break_on_hyphens=False) or [""]
        lines.append("#   " + address.ljust(col) + wrapped[0])
        lines += ["#   " + " " * col + "  " + extra for extra in wrapped[1:]]
    lines += ["#"]
    lines += ["# " + ln for ln in textwrap.wrap(cfg["w3id_header"], width=78, break_on_hyphens=False)]
    lines += [
        "#",
        "# ## Contact",
        "# This space is administered by:",
        "#",
        f"# {contact['name']}",
        f"# GitHub username: @{contact['github']}",
        f"# email: {contact['email']}",
        "",
    ]
    return lines


def render_htaccess(cfg: dict, site: str) -> str:
    entry = cfg["sites"][site]
    if entry.get("header"):
        lines = render_header(cfg, site) + ["RewriteEngine On"]
    else:
        lines = ["# Generated from deploy/redirects.json by py/site_redirects.py. Do not edit.", "RewriteEngine On"]
    if "rewrite_base" in entry:
        lines.append(f"RewriteBase {entry['rewrite_base']}")
    lines.append("")
    for route in entry["routes"]:
        pattern = _pattern(route["path"])
        if route.get("vocab"):
            status = entry["vocab_status"]
            vocab = cfg["vocabs"][route["vocab"]]
            lines.append(f"# The {route['vocab']} vocabulary: content negotiation on the Accept header")
            for key, regex in NEGOTIATION:
                lines.append(f"RewriteCond %{{HTTP_ACCEPT}} {regex}")
                lines.append(f"RewriteRule {pattern} {_target(cfg, vocab[key])} [R={status},L]")
            lines.append(f"RewriteRule {pattern} {_target(cfg, vocab['html'])} [R={status},L]")
        else:
            status = route.get("status", entry["status"])
            lines.append(f"RewriteRule {pattern} {_target(cfg, route['to'])} [R={status},L]")
        lines.append("")
    return "\n".join(lines).rstrip("\n") + "\n"


def render_w3id_readme(cfg: dict) -> str:
    entry = cfg["sites"]["w3id"]
    text = cfg["w3id_readme"]
    rows = ["| Address | Leads to |", "|---|---|"]
    for route in entry["routes"]:
        address = entry["base_url"] + route["path"]
        if route.get("vocab"):
            rows.append(
                f"| {address} | {_target(cfg, cfg['vocabs'][route['vocab']]['html'])} (HTML); Turtle, RDF/XML and JSON-LD "
                "by content negotiation |"
            )
        else:
            rows.append(f"| {address} | {_target(cfg, route['to'])} |")
    contact = cfg["contact"]
    return (
        f"## {text['title']}\n\n{text['text']}\n\n## Redirections\n\n" + "\n".join(rows)
        + f"\n\n## Contacts\n\n* {contact['name']}, {contact['email']}, @{contact['github']}\n"
    )


def outputs(cfg: dict | None = None) -> dict[Path, str]:
    """All generated files: path -> text."""
    cfg = cfg or load()
    found = {}
    for name, entry in cfg["sites"].items():
        found[ROOT / entry["file"]] = render_htaccess(cfg, name)
        if "readme" in entry:
            found[ROOT / entry["readme"]] = render_w3id_readme(cfg)
    return found
