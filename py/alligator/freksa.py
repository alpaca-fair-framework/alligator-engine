"""The safe semi-interval relation of two events (Freksa 1992).

Step S8b of the work plan. An event whose start or end the file leaves open is
dated from its nearest fixed neighbour (`core.calculate`, step 3), and the
Allen relation is then read off the estimated intervals as if they had been
measured. This module reads a second relation off the *same input*, but only
from what the file actually says: of the four comparisons start-start,
start-end, end-start and end-end, those whose two sides are both known. What
they leave open is the set of Allen relations that are still possible, and by
Freksa's Figure 7 that set is always one of his 29 relations, from `<` up to
`?` for "nothing known".

It is an independent second derivation and so a check on the first. The Allen
relation of the estimated intervals must lie in the safe set, because the
estimate only fills in what the comparisons did not touch; when it does not,
dating has contradicted the data (`core.calculate` warns).

The 29 sets come from `vocab/build_freksa.py`, the one place that types Figure 7;
nothing is copied here. Names are the AMT roles of the Allen block: `b`, `a`,
`e` for `<`, `>`, `=`, and the neighbourhoods `ol`, `oc`, ... as in the paper.
"""

from __future__ import annotations

import itertools
import re
from functools import lru_cache

from alligator.model import Event
from alligator.vocab import build_freksa as bf

#: Allen sign (as `allen.SIGNS` writes it) -> role of the Allen block.
#: `build_freksa.ALLEN_SYMBOL` is the same table the other way round.
ROLE_OF_SIGN: dict[str, str] = {
    sign: role for sign, role in bf.ALLEN_SYMBOL.items()
}
SIGN_OF_ROLE: dict[str, str] = {role: sign for sign, role in ROLE_OF_SIGN.items()}

#: The four comparisons, as (index into X's ends, index into Y's ends):
#: start-start, start-end, end-start, end-end.
COMPARISONS: tuple[tuple[int, int], ...] = ((0, 0), (0, 1), (1, 0), (1, 1))


#: The OWL property of a neighbourhood role in the Alligator namespace
#: (`vocab/semi_intervals.ttl`), and the Neo4j relationship type.
PROPERTY_OF_ROLE: dict[str, str] = dict(bf.LADO_NAMES)
CYPHER_OF_ROLE: dict[str, str] = {
    role: re.sub(r"(?<!^)(?=[A-Z])", "_", name).upper()
    for role, name in bf.LADO_NAMES.items()
}


@lru_cache(maxsize=1)
def _tables() -> tuple[dict[str, tuple[int, int, int, int]], dict[frozenset, str]]:
    """The endpoint signature of each Allen role, and the 29 sets by name.

    The signature is what the four comparisons come to for that relation, found
    by running `build_freksa.allen` over every pair of proper intervals on a
    grid fine enough to realise all of them.
    """
    signature: dict[str, tuple[int, int, int, int]] = {}
    grid = range(bf._GRID)
    for x0, x1, y0, y1 in itertools.product(grid, repeat=4):
        if x0 < x1 and y0 < y1:
            signature[bf.allen(x0, x1, y0, y1)] = (
                bf._cmp(x0, y0),
                bf._cmp(x0, y1),
                bf._cmp(x1, y0),
                bf._cmp(x1, y1),
            )
    model = bf.derive()
    named = {
        model.sets[role]: role for role in bf.ROLE_ORDER if role not in bf.INPUT_ONLY
    }
    return signature, named


def possible(known: dict[tuple[int, int], int]) -> frozenset[str]:
    """The Allen roles still possible, given the comparisons that are known.

    `known` maps a comparison, such as `(0, 1)` for X's start against Y's end,
    to its outcome: -1 for less, 0 for equal, 1 for greater.
    """
    signature, _ = _tables()
    order = {pair: index for index, pair in enumerate(COMPARISONS)}
    return frozenset(
        role
        for role, signs in signature.items()
        if all(signs[order[pair]] == outcome for pair, outcome in known.items())
    )


def name_of(allen_roles: frozenset[str]) -> str | None:
    """The Freksa role with exactly this set of Allen roles, or None."""
    return _tables()[1].get(allen_roles)


def _ends(event: Event) -> tuple[float | None, float | None]:
    """The start and the end as the file gives them, None where it does not."""
    return (
        event.a_given if event.start_fixed else None,
        event.b_given if event.end_fixed else None,
    )


def _proper(event: Event) -> bool:
    """False for an interval Allen's algebra has no relation for.

    A point (`a == b`) or an interval the file itself writes backwards. The
    algebra needs start < end (PRIMER A8, D-13 and the point events of
    `romanempire`); the safe relation is not defined for such an event, and
    none is written (D-25).
    """
    start, end = _ends(event)
    return start is None or end is None or start < end


def safe_role(one: Event, other: Event) -> str | None:
    """The safe relation of `one` to `other` as an AMT role, or None.

    None means no relation can be given: one of the two is not a proper
    interval, or the file contradicts itself. `q` means that nothing is known.
    """
    if not (_proper(one) and _proper(other)):
        return None
    one_ends, other_ends = _ends(one), _ends(other)
    known: dict[tuple[int, int], int] = {}
    for x, y in COMPARISONS:
        left, right = one_ends[x], other_ends[y]
        if left is not None and right is not None:
            known[x, y] = (left > right) - (left < right)
    candidates = possible(known)
    return name_of(candidates) if candidates else None


def written_role(one: Event, other: Event) -> str | None:
    """The role that is written as an edge, or None.

    Only a relation coarser than a single Allen relation is written. A fine one
    says what the Allen relation says already -- both ends of both events are
    known -- and `q` says nothing (PRIMER S8b, "`?` schreiben oder weglassen").
    """
    role = safe_role(one, other)
    if role is None or role == "q" or role in bf.FINE:
        return None
    return role


def contradicts(one: Event, other: Event, sign: str) -> bool:
    """True if the estimated Allen sign lies outside the safe set."""
    role = safe_role(one, other)
    if role is None:
        return False
    _, named = _tables()
    allowed = next(roles for roles, name in named.items() if name == role)
    return ROLE_OF_SIGN[sign] not in allowed
