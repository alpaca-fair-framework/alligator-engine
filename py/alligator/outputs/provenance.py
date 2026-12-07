"""The provenance of a correspondence analysis, as JSON and as RDF.

A correspondence analysis makes choices that decide what the dating will say: a
minimum of units per type, which points go into the file, the sign of an axis.
The ADP service kept none of that. The `ca` step records it
(`alligator.ca.provenance_record`), carries it at the end of the AGT file under
`#provenance`, and this module turns the same record into RDF with PROV-O, so
that the Alligator Turtle file says how its coordinates came about and what the
analysis left out.

Written with full IRIs and no prefixes: the Turtle writer of the pipeline fixes
its prefix block, and a block appended to it must not add to it. The terms of
the Alligator namespace that appear here are declared in
`vocab/ca_provenance.ttl`.

Implemented in step S5b of the work plan.
"""

from __future__ import annotations

import re
from pathlib import Path

from alligator.outputs import files

PROV = "http://www.w3.org/ns/prov#"
ALLIGATOR = "http://archaeology.link/ontology#"
RDF = "http://www.w3.org/1999/02/22-rdf-syntax-ns#"
RDFS = "http://www.w3.org/2000/01/rdf-schema#"
XSD = "http://www.w3.org/2001/XMLSchema#"
EVENT = "http://data.archaeology.link/data/ae/"
ANALYSIS = "http://data.archaeology.link/data/ca/"
SOFTWARE = "https://github.com/alpaca-fair-framework/alligator-engine"


def _iri(base: str, local: str) -> str:
    return f"<{base}{local}>"


def _text(value: str) -> str:
    escaped = value.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n").replace("\r", "\\r").replace("\t", "\\t")
    return f'"{escaped}"'


def _literal(value) -> str:
    if isinstance(value, bool):
        return f'"{str(value).lower()}"^^<{XSD}boolean>'
    if isinstance(value, int):
        return f'"{value}"^^<{XSD}integer>'
    if isinstance(value, float):
        return f'"{value!r}"^^<{XSD}double>'
    return _text(str(value))


def slug(name: str) -> str:
    return re.sub(r"[^A-Za-z0-9_-]+", "_", name).strip("_") or "analysis"


def analysis_iri(record: dict) -> str:
    return _iri(ANALYSIS, slug(record.get("name") or "analysis"))


def turtle(record: dict, event_ids: list[str] | None = None) -> str:
    """The record as a block of Turtle that uses full IRIs only."""
    a = lambda term: f"<{ALLIGATOR}{term}>"  # noqa: E731
    subject = analysis_iri(record)
    result, source, settings = record["result"], record["input"], record["settings"]
    lines = [
        "# How the coordinates came about: the correspondence analysis (PROV-O)",
        f"{subject} <{RDF}type> {a('CorrespondenceAnalysis')} , <{PROV}Activity> ;",
        f"    <{RDFS}label> {_text('Correspondence analysis ' + (record.get('name') or ''))} ;",
        f"    <{RDFS}comment> {_text(record['method'])} ;",
        f"    <{PROV}wasAssociatedWith> <{SOFTWARE}> ;",
        f"    {a('softwareVersion')} {_text(record['software']['version'])} ;",
        f"    {a('countsSha256')} {_text(source['counts_sha256'])} ;",
        f"    {a('datesSha256')} {_text(source['dates_sha256'])} ;",
        f"    {a('entriesRead')} {_literal(source['entries'])} ;",
        f"    {a('entriesKept')} {_literal(source['entries_kept'])} ;",
        f"    {a('typesKept')} {_literal(source['types'])} ;",
        f"    {a('unitsKept')} {_literal(source['units'])} ;",
        f"    {a('inertia')} {_literal(float(result['inertia']))} ;",
        f"    {a('pointsWritten')} {_literal(result['points_written'])}",
    ]
    for axis, eigen, percent in zip("XYZ", result["eigenvalues"], result["explained_percent"]):
        lines[-1] += " ;"
        lines.append(f"    {a('eigenvalue' + axis)} {_literal(float(eigen))} ;")
        lines.append(f"    {a('explainedPercent' + axis)} {_literal(float(percent))}")
    for axis in result["axes_turned"]:
        lines[-1] += " ;"
        lines.append(f"    {a('axisTurned')} {_text(axis)}")
    for key in sorted(settings):
        lines[-1] += " ;"
        lines.append(f"    {a('setting')} [ {a('settingName')} {_text(key)} ; {a('settingValue')} {_text(str(settings[key]))} ]")
    dropped = record["discarded"]
    for kind, items in (("minimum", dropped["by_minimum"]),):
        for item in items:
            lines[-1] += " ;"
            lines.append(
                f"    {a('discarded')} [ {a('discardedKind')} {_text(item['kind'])} ; "
                f"<{RDFS}label> {_text(item['name'])} ; {a('discardedReason')} {_text(item['reason'])} ]"
            )
    for name in dropped["analysed_without_date"]:
        lines[-1] += " ;"
        lines.append(
            f"    {a('discarded')} [ {a('discardedKind')} \"point\" ; <{RDFS}label> {_text(name)} ; "
            f"{a('discardedReason')} \"analysed, but the dates give it no line\" ]"
        )
    for name in dropped["dated_without_point"]:
        lines[-1] += " ;"
        lines.append(
            f"    {a('discarded')} [ {a('discardedKind')} \"date\" ; <{RDFS}label> {_text(name)} ; "
            f"{a('discardedReason')} \"dated, but not a point of the analysis\" ]"
        )
    lines[-1] += " ."
    for identifier in event_ids or []:
        lines.append(f"{_iri(EVENT, identifier)} <{PROV}wasGeneratedBy> {subject} .")
    return "\n".join(lines)


def prefixed(block: str) -> str:
    """The standalone file: the block under a header, no prefixes needed."""
    return "# Provenance of an Alligator correspondence analysis\n# vocabulary: py/alligator/vocab/ca_provenance.ttl\n\n" + block + "\n"


def write(record: dict, out_dir: Path, dataset: str, event_ids: list[str] | None = None) -> list[Path]:
    """`<ds>_ca.json` and `<ds>_ca.ttl`."""
    import json

    record = json.loads(json.dumps(record, sort_keys=True))  # the order the AGT trailer has
    return [
        files.write_json(out_dir / f"{dataset}_ca.json", record),
        files.write_text(out_dir / f"{dataset}_ca.ttl", prefixed(turtle(record, event_ids))),
    ]
