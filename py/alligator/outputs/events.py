"""The events output: what the browser needs besides the Allen relations.

The timeline file carries the dated interval and the colour class, the Java
shape the first port had to keep. It does not carry where an event sits in
correspondence-analysis space, which dates came from the file and which from a
neighbour, or how far away that neighbour was. The viewer's second timeline and
its CA plot need exactly that, so it is written here, once, instead of being
guessed from the other files.

One object per event, in file order, with `null` for a date the file did not
give. No key is read from the Java side, so the names are ours.

Implemented in step S4b of the work plan.
"""

from __future__ import annotations

from pathlib import Path

from alligator.model import Event, Result
from alligator.outputs import files
from alligator.outputs import timeline as timeline_module


def _given(value: float, fixed: bool) -> float | None:
    """The date as the file stated it, or None where it was the floating marker."""
    return value if fixed else None


def item(event: Event) -> dict:
    """One event: CA position, the dates before and after dating, the neighbours."""
    return {
        "id": event.id,
        "name": event.name,
        "x": event.x,
        "y": event.y,
        "z": event.z,
        "start": event.start,
        "end": event.end,
        "start_given": _given(event.a_given, event.start_fixed),
        "end_given": _given(event.b_given, event.end_fixed),
        "start_fixed": event.start_fixed,
        "end_fixed": event.end_fixed,
        "reversed": event.reversed,
        "point": event.is_point,
        "class": timeline_module.class_name(event),
        "nn_start": event.nn_start_name,
        "nn_start_distance": event.nn_start_distance,
        "nn_end": event.nn_end_name,
        "nn_end_distance": event.nn_end_distance,
    }


def items(result: Result) -> list[dict]:
    """Every event, in file order."""
    return [item(event) for event in result.events]


def write(result: Result, out_dir: Path, dataset: str) -> list[Path]:
    return [files.write_json(out_dir / f"{dataset}_events.json", items(result))]
