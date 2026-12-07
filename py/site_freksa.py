"""
The information page on Allen and Freksa: ``docs/freksa/index.html``.

An explanation of how Freksa (1992) extends Allen's interval algebra, why that
suits relative chronologies, and what the Alligator does with it. It replaces
nothing: the vocabulary page lists the terms, this page says what they are for.

Every figure is drawn here, as inline SVG that takes its colours from the
palette of the site (so it follows the light and dark mode), and every number
that can be computed is computed, from the same functions that write
``freksa_axioms.ttl`` (``py/alligator/vocab/build_freksa.py``):

* the 13 relations and their drawings, from the order of four endpoints;
* the neighbour links of the lattice, by moving one endpoint at a time;
* the 808 neighbourhoods, by counting the connected subsets of that lattice;
* the 29 relations, their Allen sets, constraints and inverses, from Figure 7 of
  the paper; the composition examples, from the composition of Allen sets;
* the neighbourhood and the membership of the 29 for each OWL-Time property.

What is *not* computed is quoted from the paper with its page: the sizes of the
compacted tables (169, 100, 54, 25, 7) and the 82 convex relations.

All text is British English. The page contains no date of generation.
"""

from __future__ import annotations

import itertools
import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "py" / "alligator" / "vocab"))

import build_freksa as bf  # noqa: E402
import site_menu as menu  # noqa: E402
from site_i18n import translator  # noqa: E402

#: Allen's symbols as the paper writes them; the roles of the AMT file call `<`, `>`, `=` b, a, e.
SYMBOL = {role: sign for sign, role in bf.ALLEN_SYMBOL.items()}
NAMES = {
    "b": "before", "m": "meets", "o": "overlaps", "fi": "finished by", "di": "contains",
    "si": "started by", "e": "equals", "s": "starts", "d": "during", "f": "finishes",
    "oi": "overlapped by", "mi": "met by", "a": "after",
}  # fmt: skip

#: The 13 relations in the order of the lattice, top to bottom and left to right.
ORDER = ("b", "m", "o", "fi", "di", "si", "e", "s", "d", "f", "oi", "mi", "a")

#: Where each relation sits in the picture of the lattice (Freksa's Figure 3):
#: time runs from top to bottom, the duration of X from short (left) to long (right).
NODES = {
    "b": (28, 6), "m": (28, 17),
    "s": (14, 30), "o": (28, 30), "fi": (42, 30),
    "d": (14, 41), "e": (28, 41), "di": (42, 41),
    "f": (14, 52), "oi": (28, 52), "si": (42, 52),
    "mi": (28, 65), "a": (28, 76),
}  # fmt: skip

#: X is always [4, 8]; these are the start and end of Y that realise each relation.
#: `drawing_is_right` below checks every one of them against `build_freksa.allen`.
GEOMETRY = {
    "b": (10, 13), "m": (8, 12), "o": (6, 11), "fi": (6, 8), "di": (5, 7), "si": (4, 6),
    "e": (4, 8), "s": (4, 11), "d": (2, 10), "f": (1, 8), "oi": (1, 6), "mi": (0, 4), "a": (0, 2),
}  # fmt: skip
X_BAR = (4, 8)

#: The order of Figure 7 of the paper, and the 18 relations it names (`?` is the role `q`).
FIGURE_7 = tuple("q" if row[0] == "?" else row[0] for row in bf.FIGURE_7)

#: Compaction of the composition table, as the paper states it (pp. 22, 32, 34, 35).
COMPACTION = (
    ("Allen, 13 × 13", 169),
    ("10 × 10", 100),
    ("contributing", 54),
    ("by symmetry", 25),
    ("compressed", 7),
)

#: Pairs of mnemonics shown as inference examples (Figures 10, 11 and 17 of the paper).
EXAMPLES = (("oc", "hh"), ("m", "yc"))


# --------------------------------------------------------------------------- #
# what is computed
# --------------------------------------------------------------------------- #
def drawing_is_right() -> bool:
    """True if every drawing of `GEOMETRY` shows the relation it is labelled with."""
    x0, x1 = X_BAR
    return all(bf.allen(x0, x1, *GEOMETRY[role]) == role for role in ORDER)


def neighbours() -> frozenset[frozenset[str]]:
    """The A-neighbour links: relations that become one another by moving a single endpoint.

    The three other endpoints sit on even positions at least two apart, so that one
    step of the moving endpoint crosses at most one of them.
    """
    found: set[frozenset[str]] = set()
    for fixed in itertools.product(range(0, 21, 2), repeat=3):
        for which in range(4):
            before = None
            for position in range(21):
                point = list(fixed)
                point.insert(which, position)
                if not (point[0] < point[1] and point[2] < point[3]):
                    before = None
                    continue
                role = bf.allen(*point)
                if before is not None and before != role:
                    found.add(frozenset((before, role)))
                before = role
    return frozenset(found)


def connected(members: frozenset[str], links: frozenset[frozenset[str]]) -> bool:
    """Whether the relations form a neighbourhood: connected through neighbour links."""
    if not members:
        return False
    start = next(iter(members))
    seen, stack = {start}, [start]
    while stack:
        current = stack.pop()
        for other in members - seen:
            if frozenset((current, other)) in links:
                seen.add(other)
                stack.append(other)
    return seen == members


def neighbourhood_count(links: frozenset[frozenset[str]]) -> int:
    """How many of the 8191 non-empty sets of the 13 relations are neighbourhoods (the paper: 808)."""
    total = 0
    for mask in range(1, 1 << len(ORDER)):
        members = frozenset(role for index, role in enumerate(ORDER) if mask >> index & 1)
        total += connected(members, links)
    return total


def compose(model: bf.Model, one: str, other: str) -> frozenset[str]:
    """The Allen relations that remain possible for X, Z given X one Y and Y other Z."""
    table = bf.allen_composition()
    return frozenset(r for a in model.sets[one] for b in model.sets[other] for r in table[(a, b)])


def name_of(model: bf.Model, members: frozenset[str]) -> str | None:
    """The mnemonic of the relation with exactly these Allen relations, if it has one."""
    for role in bf.ROLE_ORDER:
        if model.sets.get(role) == members:
            return role
    return None


def symbols(members, *, order=ORDER) -> str:
    return " ".join(SYMBOL[r] for r in order if r in members)


# --------------------------------------------------------------------------- #
# figures
# --------------------------------------------------------------------------- #
def _chip(x: float, y: float, text: str) -> str:
    """An amber label centred on the middle of an arrow."""
    w = 8 * len(text) + 14
    return (
        f'<rect x="{x - w / 2:.1f}" y="{y - 11:.1f}" width="{w}" height="22" rx="5" fill="#fbbf24" '
        f'stroke="#92400e" stroke-width="1"/>'
        f'<text x="{x:.1f}" y="{y + 4:.1f}" text-anchor="middle" fill="#000">{escape(text)}</text>'
    )


def icon(members, *, size: int = 40, label: str = "") -> str:
    """The lattice as a pictogram: the nodes of the given relations are filled."""
    links = neighbours_cached()
    out = [
        f'<svg class="fx-icon" viewBox="-4 -2 64 84" width="{size}" role="img" '
        f'aria-label="{escape(label or symbols(members))}">'
    ]
    for pair in sorted(tuple(sorted(link)) for link in links):
        (x1, y1), (x2, y2) = NODES[pair[0]], NODES[pair[1]]
        out.append(f'<line class="edge" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"/>')
    for role in ORDER:
        x, y = NODES[role]
        on = role in members
        out.append(f'<circle class="{"on" if on else "off"}" cx="{x}" cy="{y}" r="{4.6 if on else 3}"/>')
    out.append("</svg>")
    return "".join(out)


_LINKS: frozenset[frozenset[str]] | None = None


def neighbours_cached() -> frozenset[frozenset[str]]:
    global _LINKS
    if _LINKS is None:
        _LINKS = neighbours()
    return _LINKS


def figure_allen13() -> str:
    """Figure 1: the 13 relations, X above Y."""
    unit, left = 8, 4
    cells = []
    for role in ORDER:
        y0, y1 = GEOMETRY[role]
        cells.append(
            '<div class="fx-cell">'
            f'<svg viewBox="0 0 120 34" role="img" aria-label="X {escape(NAMES[role])} Y">'
            f'<rect class="bx" x="{left + X_BAR[0] * unit}" y="5" width="{(X_BAR[1] - X_BAR[0]) * unit}" height="8" rx="2"/>'
            f'<rect class="by" x="{left + y0 * unit}" y="21" width="{(y1 - y0) * unit}" height="8" rx="2"/>'
            "</svg>"
            f'<div class="fx-name"><b class="fx-fine">{escape(SYMBOL[role])}</b> {escape(NAMES[role])}</div>'
            "</div>"
        )
    return '<div class="fx-grid">' + "".join(cells) + "</div>"


def figure_semi() -> str:
    """Figure 2: one comparison of two endpoints is already a named relation."""
    out = [
        '<svg viewBox="0 0 540 170" role="img" aria-label="Two events with their beginnings and endings compared" '
        'font-family="Roboto, sans-serif" font-size="13">',
        '<defs><marker id="fx-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" '
        'orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" class="arrowhead"/></marker></defs>',
        '<rect class="bx" x="60" y="26" width="160" height="12" rx="3"/>',
        '<rect class="by" x="190" y="112" width="300" height="12" rx="3"/>',
    ]
    for x, y, text, cls in ((60, 18, "α", "fx-fine"), (220, 18, "ω", "fx-fine"),
                            (190, 146, "Α", "fx-coarse"), (490, 146, "Ω", "fx-coarse")):
        out.append(f'<text class="{cls}" x="{x}" y="{y}" text-anchor="middle" font-weight="700" font-size="16">{text}</text>')
    for x, top, bottom in ((60, 38, 70), (220, 38, 112), (190, 70, 112), (490, 70, 112)):
        out.append(f'<line class="guide" x1="{x}" y1="{top}" x2="{x}" y2="{bottom}"/>')
    out.append('<line class="arrow" x1="60" y1="70" x2="190" y2="70" marker-end="url(#fx-arrow)"/>')
    out.append('<line class="arrow" x1="220" y1="70" x2="490" y2="70" marker-end="url(#fx-arrow)"/>')
    out.append(_chip(125, 70, ":olderThan"))
    out.append(_chip(355, 70, ":survivedBy"))
    out.append("</svg>")
    return "".join(out)


def figure_lattice() -> str:
    """Figure 3: the thirteen relations arranged by conceptual neighbourhood."""
    scale, ox, oy = 2.5, 14, 20
    pos = {r: (NODES[r][0] * scale + ox, NODES[r][1] * scale + oy) for r in ORDER}
    out = [
        '<svg viewBox="20 0 150 225" role="img" aria-label="The thirteen Allen relations arranged by conceptual neighbourhood" '
        'font-family="Roboto, sans-serif" font-size="11">'
    ]
    for pair in sorted(tuple(sorted(link)) for link in neighbours_cached()):
        (x1, y1), (x2, y2) = pos[pair[0]], pos[pair[1]]
        out.append(f'<line class="edge" x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}"/>')
    for role in ORDER:
        x, y = pos[role]
        out.append(f'<circle class="node" cx="{x:.1f}" cy="{y:.1f}" r="11"/>')
        out.append(f'<text class="fx-fine" x="{x:.1f}" y="{y + 4:.1f}" text-anchor="middle" font-weight="700">{escape(SYMBOL[role])}</text>')
    out.append("</svg>")
    return "".join(out)


def figure_coarse(model: bf.Model) -> str:
    """Figure 4: the 18 relations of Figure 7 as filled nodes of the lattice."""
    cells = []
    for role in FIGURE_7:
        member = role not in bf.INPUT_ONLY
        cls = "fx-coarse" if member else "fx-muted"
        cells.append(
            f'<div class="fx-cell{"" if member else " fx-out"}">'
            f'<span class="{cls}">{icon(model.sets[role], size=46, label=bf.LABELS[role])}</span>'
            f'<div class="fx-name"><b class="{cls}">{escape("?" if role == "q" else role)}</b></div>'
            f'<div class="fx-desc">{escape(bf.LABELS[role] if role != "q" else "no information")}</div>'
            "</div>"
        )
    return '<div class="fx-grid fx-small">' + "".join(cells) + "</div>"


def figure_compaction() -> str:
    """Figure 5: the size of the composition table after each step of the paper."""
    width, height, base, bar, gap, left = 560, 200, 150, 76, 34, 24
    top = max(value for _, value in COMPACTION)
    out = [
        f'<svg viewBox="0 0 {width} {height}" role="img" aria-label="Size of the composition table after each compaction step" '
        'font-family="Roboto, sans-serif">'
    ]
    for index, (label, value) in enumerate(COMPACTION):
        h = value / top * (base - 28)
        x, y = left + index * (bar + gap), base - h
        out.append(f'<rect class="{"bx" if index == 0 else "bc"}" x="{x}" y="{y:.1f}" width="{bar}" height="{h:.1f}" rx="3"/>')
        out.append(f'<text class="num" x="{x + bar / 2}" y="{y - 7:.1f}" text-anchor="middle" font-size="15" font-weight="700">{value}</text>')
        out.append(f'<text class="lab" x="{x + bar / 2}" y="{base + 20}" text-anchor="middle" font-size="12">{escape(label)}</text>')
    out.append(f'<line class="axis" x1="{left - 8}" y1="{base}" x2="{width - 10}" y2="{base}"/>')
    out.append("</svg>")
    return "".join(out)


def chain(model: bf.Model, one: str, other: str) -> str:
    """One composition, with the pictograms of both premises and of the result."""
    result = name_of(model, compose(model, one, other))
    parts = []
    for text, role in ((f"A {one} B", one), (f"B {other} C", other)):
        cls = "fx-fine" if role in bf.FINE else "fx-coarse"
        parts.append(f'<span class="fx-step"><span class="{cls}">{icon(model.sets[role], size=52)}</span><code>{text}</code></span>')
    out_cls = "fx-fine" if result in bf.FINE else "fx-coarse"
    parts.insert(1, '<span class="fx-op">⊗</span>')
    parts.append('<span class="fx-op">⇒</span>')
    parts.append(
        f'<span class="fx-step"><span class="{out_cls}">{icon(model.sets[result], size=52)}</span><code>A {result} C</code></span>'
    )
    return '<div class="fx-chain">' + "".join(parts) + "</div>"


# --------------------------------------------------------------------------- #
# tables
# --------------------------------------------------------------------------- #
def _constraints(role: str) -> str:
    text = {("q" if row[0] == "?" else row[0]): row[2] for row in bf.FIGURE_7}.get(role, "")
    for plain, greek in (("x0", "α"), ("x1", "ω"), ("y0", "Α"), ("y1", "Ω")):
        text = text.replace(plain, greek)
    return text.replace("<=", "≤").replace(">=", "≥")


def table_relations(model: bf.Model, lang: str = "en") -> str:
    """The 13 fine and the 18 coarse relations: pictogram, role, meaning, Allen set, constraints, property."""
    t = translator(lang)
    vocab = menu.url("vocab", lang=lang, depth=1)
    rows = []
    for role in (*ORDER, *FIGURE_7):
        fine = role in bf.FINE
        member = fine or role not in bf.INPUT_ONLY
        cls = "fx-fine" if fine else ("fx-coarse" if member else "fx-muted")
        label = bf.LABELS[role]
        prop = bf.LADO_NAMES.get(role)
        link = f'<a href="{vocab}#{prop}"><code>:{prop}</code></a>' if prop else "&mdash;"
        kind = (
            t("fine", "fein") if fine
            else (t("neighbourhood", "Nachbarschaft") if member else t("input only", "nur Eingabe"))
        )
        rows.append(
            "<tr>"
            f'<td><span class="{cls}">{icon(model.sets[role], size=26, label=label)}</span></td>'
            f'<td><a href="{vocab}#allen-{escape(role)}"><code>allen:{escape(role)}</code></a></td>'
            f"<td>{escape(label)}</td>"
            f'<td class="mono">{escape(symbols(model.sets[role]))}</td>'
            f"<td>{escape(_constraints(role)) if not fine else '&mdash;'}</td>"
            f"<td>{link}</td>"
            f"<td>{kind}</td>"
            "</tr>"
        )
    head = (
        f"<thead><tr><th></th><th>{t('Role', 'Rolle')}</th><th>{t('Label', 'Bezeichnung')}</th>"
        f"<th>{t('Allen relations', 'Allen-Relationen')}</th><th>{t('Constraints', 'Bedingungen')}</th>"
        f"<th>Property</th><th>{t('Kind', 'Art')}</th></tr></thead>"
    )
    return f'<div class="fx-scroll"><table class="fx-table">{head}<tbody>{"".join(rows)}</tbody></table></div>'


#: (property, Allen set) of the OWL-Time properties that are no single relation of the 13.
OWL_TIME = (
    ("time:intervalBefore", ("b",)),
    ("time:intervalIn", ("d", "s", "f")),
    ("time:intervalDisjoint", ("b", "a")),
)


def table_owl_time(model: bf.Model, links: frozenset[frozenset[str]], lang: str = "en") -> str:
    """OWL-Time against the 29, with the neighbourhood and membership computed."""
    t = translator(lang)
    yes, no = t("yes", "ja"), t("no", "nein")
    closed = {role for role in bf.ROLE_ORDER if role not in bf.INPUT_ONLY and role in model.sets}
    sets = {model.sets[role] for role in closed}
    rows = []
    for prop, members in OWL_TIME:
        members = frozenset(members)
        hood = connected(members, links)
        scattered = t("<b>no</b>, scattered", "<b>nein</b>, verstreut")
        rows.append(
            "<tr>"
            f'<td><span class="{"fx-fine" if hood else "fx-bad"}">{icon(members, size=26)}</span></td>'
            f'<td><a href="https://www.w3.org/TR/owl-time/#{escape(prop)}"><code>{escape(prop)}</code></a></td>'
            f'<td class="mono">{escape(symbols(members))}</td>'
            f"<td>{yes if hood else scattered}</td>"
            f"<td>{yes if members in sets else no}</td></tr>"
        )
    for role in ("ol", "ct", "tt"):
        rows.append(
            "<tr>"
            f'<td><span class="fx-coarse">{icon(model.sets[role], size=26)}</span></td>'
            f"<td>{t('no property', 'keine Property')}: <code>allen:{role}</code> ({escape(bf.LABELS[role])})</td>"
            f'<td class="mono">{escape(symbols(model.sets[role]))}</td>'
            f"<td>{yes if connected(model.sets[role], links) else no}</td>"
            f"<td>{yes if model.sets[role] in sets else no}</td></tr>"
        )
    head = (
        f"<thead><tr><th></th><th>OWL-Time</th><th>{t('Allen relations', 'Allen-Relationen')}</th>"
        f"<th>{t('Neighbourhood', 'Nachbarschaft')}</th><th>{t('One of the 29', 'Eine der 29')}</th></tr></thead>"
    )
    return f'<div class="fx-scroll"><table class="fx-table">{head}<tbody>{"".join(rows)}</tbody></table></div>'


def freksa_page(shell, lang: str = "en") -> str:
    t = translator(lang)
    model = bf.derive()
    links = neighbours_cached()
    convex = 82  # Freksa (1992), p. 30
    count = neighbourhood_count(links)
    fine_unique = model.counts.get("unique Allen compositions", 97)
    figures = iter(range(1, 99))
    vocab = menu.url("vocab", lang=lang, depth=1)
    model_page = menu.url("ontology", lang=lang, depth=1)
    fig_word = t("Figure", "Abbildung")

    def term(name: str) -> str:
        """A neighbourhood property of the vocabulary as code, linked to its card."""
        return f'<a href="{vocab}#{escape(name)}"><code>alligator:{escape(name)}</code></a>'

    def figure(body: str, caption: str, extra: str = "") -> str:
        number = next(figures)
        return (
            f'<figure class="fig fx{extra}" id="fig-{number}">{body}'
            f"<figcaption><b>{fig_word} {number}.</b> {caption}</figcaption></figure>"
        )

    example = "".join(
        f'<div class="term"><h3>{escape(bf.LABELS[a])} ⊗ {escape(bf.LABELS[b])}</h3>{chain(model, a, b)}</div>'
        for a, b in EXAMPLES
    )
    ol_text = " ∨ ".join(escape(SYMBOL[r]) for r in ORDER if r in model.sets["ol"])
    first_result = name_of(model, compose(model, *EXAMPLES[0]))
    second_result = name_of(model, compose(model, *EXAMPLES[1]))
    parts = [
        f'<h1>{t("Allen and Freksa", "Allen und Freksa")} <span class="note">'
        f'{t("why the Alligator speaks of neighbourhoods", "warum der Alligator von Nachbarschaften spricht")}</span></h1>',
        t(
            '<p class="lead">Allen\'s interval algebra is the standard for qualitative time, and it is awkward exactly where '
            "archaeological dating usually sits: at <em>half knowledge</em>. Freksa (1992) keeps the expressive power and makes "
            "the building blocks smaller, beginnings and endings instead of whole intervals, and the results coarser, "
            "neighbourhoods instead of disjunctions. This page explains the difference, where it helps with relative "
            "chronologies, and what the Alligator and AMT.engine take from it. For the terms themselves see the "
            f'<a href="{vocab}">vocabulary</a>; for how a run is written down, the <a href="{model_page}">data model</a>.</p>',
            '<p class="lead">Allens Intervallalgebra ist der Standard für qualitative Zeit, und sie ist genau dort sperrig, '
            "wo archäologische Datierung meist liegt: beim <em>Halbwissen</em>. Freksa (1992) behält die Ausdrucksstärke "
            "und macht die Bausteine kleiner, Anfänge und Enden statt ganzer Intervalle, und die Ergebnisse gröber, "
            "Nachbarschaften statt Disjunktionen. Diese Seite erklärt den Unterschied, wo er bei relativen Chronologien "
            "hilft und was Alligator und AMT.engine daraus übernehmen. Zu den Termen selbst siehe das "
            f'<a href="{vocab}">Vokabular</a>; wie ein Lauf aufgeschrieben wird, steht im <a href="{model_page}">Datenmodell</a>.</p>',
        ),
        # ---------------------------------------------------------------- 1
        f'<h2 id="allen">1 &nbsp;{t("What Allen offers, and what it costs", "Was Allen bietet und was es kostet")}</h2>',
        t(
            '<p>Allen (1983, <a href="https://doi.org/10.1145/182.358434">doi:10.1145/182.358434</a>) takes <em>intervals</em> '
            "as the primitives and names 13 mutually exclusive relations between "
            "two of them. Each is the result of four comparisons of endpoints, beginning with beginning, ending with ending "
            "and the two crossed. Because a beginning lies before its ending and <code>&lt;</code>, <code>=</code>, "
            "<code>&gt;</code> are transitive, only 13 of the 3<sup>4</sup> = 81 combinations remain (Freksa, p. 6).</p>",
            '<p>Allen (1983, <a href="https://doi.org/10.1145/182.358434">doi:10.1145/182.358434</a>) nimmt <em>Intervalle</em> '
            "als Grundbausteine und benennt 13 einander ausschließende Relationen zwischen je zwei von ihnen. Jede ist das "
            "Ergebnis von vier Vergleichen der Endpunkte: Anfang mit Anfang, Ende mit Ende und die beiden über Kreuz. Weil ein "
            "Anfang vor seinem Ende liegt und <code>&lt;</code>, <code>=</code>, <code>&gt;</code> transitiv sind, bleiben "
            "von den 3<sup>4</sup> = 81 Kombinationen nur 13 übrig (Freksa, S. 6).</p>",
        ),
        figure(
            figure_allen13(),
            t(
                "The 13 relations. X is the upper bar, Y the lower; read &ldquo;X <em>r</em> Y&rdquo;. "
                "The role of the AMT file is written <code>allen:b</code> for <code>&lt;</code>, "
                "<code>allen:a</code> for <code>&gt;</code> and <code>allen:e</code> for <code>=</code>.",
                "Die 13 Relationen. X ist der obere Balken, Y der untere; gelesen &bdquo;X <em>r</em> Y&ldquo;. "
                "Die Rolle der AMT-Datei heißt <code>allen:b</code> für <code>&lt;</code>, "
                "<code>allen:a</code> für <code>&gt;</code> und <code>allen:e</code> für <code>=</code>.",
            ),
        ),
        t(
            "<p>Reasoning runs through a <strong>composition table</strong> of 13 &times; 13 = 169 cells: from X <em>r</em><sub>1</sub> Y "
            "and Y <em>r</em><sub>2</sub> Z the cell gives the relations still possible between X and Z. Three costs hide in it.</p>",
            "<p>Das Schließen läuft über eine <strong>Kompositionstabelle</strong> mit 13 &times; 13 = 169 Zellen: aus X <em>r</em><sub>1</sub> Y "
            "und Y <em>r</em><sub>2</sub> Z liefert die Zelle die zwischen X und Z noch möglichen Relationen. Darin stecken drei Kosten.</p>",
        ),
        t(
            "<ol>"
            "<li><strong>Incomplete knowledge gets expensive.</strong> What one does not know has to be written as the "
            "disjunction of everything still possible: the less one knows, the longer the formula.</li>"
            f"<li><strong>Most results are disjunctions.</strong> Only {fine_unique} of the 169 cells name a single relation "
            f"(computed here from the endpoints); the other {169 - fine_unique} are sets without a name.</li>"
            "<li><strong>The full algebra is intractable.</strong> Computing the closure is NP-complete "
            "(Vilain and Kautz); path consistency is sound but incomplete.</li></ol>",
            "<ol>"
            "<li><strong>Unvollständiges Wissen wird teuer.</strong> Was man nicht weiß, muss als Disjunktion all dessen "
            "geschrieben werden, was noch möglich ist: je weniger man weiß, desto länger die Formel.</li>"
            f"<li><strong>Die meisten Ergebnisse sind Disjunktionen.</strong> Nur {fine_unique} der 169 Zellen nennen eine "
            f"einzelne Relation (hier aus den Endpunkten berechnet); die übrigen {169 - fine_unique} sind Mengen ohne Namen.</li>"
            "<li><strong>Die volle Algebra ist nicht handhabbar.</strong> Die Berechnung des Abschlusses ist NP-vollständig "
            "(Vilain und Kautz); Pfadkonsistenz ist korrekt, aber unvollständig.</li></ol>",
        ),
        t(
            "<p>Freksa's criticism sits one level higher. Allen represents the <em>state of affairs</em> (&ldquo;this relation "
            "holds&rdquo;) well and the <em>knowledge about it</em> badly. With complete knowledge the difference does not "
            "matter; with incomplete knowledge, and after one inference step one usually has that, it decides everything.</p>",
            "<p>Freksas Kritik setzt eine Ebene höher an. Allen bildet den <em>Sachverhalt</em> (&bdquo;diese Relation "
            "gilt&ldquo;) gut ab und das <em>Wissen darüber</em> schlecht. Bei vollständigem Wissen spielt der Unterschied keine "
            "Rolle; bei unvollständigem Wissen, und das hat man nach einem Schlussschritt meist, entscheidet er alles.</p>",
        ),
        # ---------------------------------------------------------------- 2
        f'<h2 id="semi">2 &nbsp;{t("Semi-intervals as primitives", "Semi-Intervalle als Grundbausteine")}</h2>',
        t(
            "<p>Freksa takes the <strong>beginnings and endings</strong> of events as the building blocks and calls them "
            "<em>semi-intervals</em>. For two events X and Y he writes the four boundaries as &alpha;, &omega; (X) and "
            "&Alpha;, &Omega; (Y); the code of the Alligator calls them <code>x0</code>, <code>x1</code>, <code>y0</code>, "
            "<code>y1</code>. Every one of the 13 relations is fixed by <strong>at most two</strong> of the four comparisons; "
            "<code>s</code> (starts), for instance, by &alpha; = &Alpha; and &omega; &lt; &Omega;.</p>",
            "<p>Freksa nimmt die <strong>Anfänge und Enden</strong> von Ereignissen als Bausteine und nennt sie "
            "<em>Semi-Intervalle</em>. Für zwei Ereignisse X und Y schreibt er die vier Grenzen als &alpha;, &omega; (X) und "
            "&Alpha;, &Omega; (Y); der Code des Alligators nennt sie <code>x0</code>, <code>x1</code>, <code>y0</code>, "
            "<code>y1</code>. Jede der 13 Relationen ist durch <strong>höchstens zwei</strong> der vier Vergleiche festgelegt; "
            "<code>s</code> (starts) zum Beispiel durch &alpha; = &Alpha; und &omega; &lt; &Omega;.</p>",
        ),
        figure(
            figure_semi(),
            t(
                "A single comparison of two endpoints is already a named relation. &alpha; &lt; &Alpha; says that X is older "
                "than Y and leaves both endings open; in Allen's words that is a disjunction of five relations. "
                "&omega; &lt; &Omega; says that X is survived by Y. The chips are properties of the "
                f'<a href="{vocab}">vocabulary</a>.',
                "Schon ein einzelner Vergleich zweier Endpunkte ist eine benannte Relation. &alpha; &lt; &Alpha; sagt, dass X älter "
                "ist als Y, und lässt beide Enden offen; in Allens Worten ist das eine Disjunktion von fünf Relationen. "
                "&omega; &lt; &Omega; sagt, dass X von Y überlebt wird. Die Marken sind Properties des "
                f'<a href="{vocab}">Vokabulars</a>.',
            ),
        ),
        t(
            "<p>That is the gain in representation: <strong>partial knowledge gets a short name of its own.</strong> Whoever "
            "knows only that an event began earlier writes <code>ol</code> (older), not "
            f"<code>{ol_text}</code>. "
            "Figure 7 of the paper names eleven relations between semi-intervals: "
            "<code>ol</code>, <code>hh</code>, <code>yo</code> compare the beginnings; "
            "<code>sb</code>, <code>tt</code>, <code>sv</code> the endings; "
            "<code>pr</code>, <code>ct</code>, <code>sd</code> an ending with a beginning; "
            "<code>bd</code> and <code>db</code> are the negations of <code>pr</code> and <code>sd</code>. "
            "Six conjunctions of a beginning and an ending condition complete the set: <code>ob</code>, <code>ys</code>, "
            "<code>oc</code>, <code>sc</code>, <code>bc</code>, <code>yc</code>.</p>",
            "<p>Das ist der Gewinn in der Darstellung: <strong>Teilwissen bekommt einen eigenen kurzen Namen.</strong> Wer "
            "nur weiß, dass ein Ereignis früher begann, schreibt <code>ol</code> (older), nicht "
            f"<code>{ol_text}</code>. "
            "Abbildung 7 des Aufsatzes nennt elf Relationen zwischen Semi-Intervallen: "
            "<code>ol</code>, <code>hh</code>, <code>yo</code> vergleichen die Anfänge; "
            "<code>sb</code>, <code>tt</code>, <code>sv</code> die Enden; "
            "<code>pr</code>, <code>ct</code>, <code>sd</code> ein Ende mit einem Anfang; "
            "<code>bd</code> und <code>db</code> sind die Negationen von <code>pr</code> und <code>sd</code>. "
            "Sechs Konjunktionen aus einer Anfangs- und einer Endbedingung vervollständigen die Menge: <code>ob</code>, <code>ys</code>, "
            "<code>oc</code>, <code>sc</code>, <code>bc</code>, <code>yc</code>.</p>",
        ),
        # ---------------------------------------------------------------- 3
        f'<h2 id="neighbourhood">3 &nbsp;{t("Conceptual neighbourhood", "Konzeptuelle Nachbarschaft")}</h2>',
        t(
            "<p>The second notion is the theoretical core. Two relations are <strong>conceptual neighbours</strong> if "
            "continuously deforming the events, lengthening, shortening or moving them, turns one directly into the other. "
            "<code>&lt;</code> and <code>m</code> are neighbours; <code>&lt;</code> and <code>o</code> are not, "
            "because one has to pass through <code>m</code>. A <strong>neighbourhood</strong> is a set of relations connected "
            "through neighbour links, and <strong>coarse knowledge</strong> is a disjunction that forms one. "
            "<code>&lt; m o</code> is coarse knowledge; <code>&lt; o</code> is not, it is a scattered disjunction, the kind "
            "that comes from confusing identities and not from blurred perception.</p>",
            "<p>Der zweite Begriff ist der theoretische Kern. Zwei Relationen sind <strong>konzeptuelle Nachbarn</strong>, wenn "
            "das stetige Verformen der Ereignisse, Verlängern, Verkürzen oder Verschieben, die eine unmittelbar in die andere "
            "überführt. <code>&lt;</code> und <code>m</code> sind Nachbarn; <code>&lt;</code> und <code>o</code> nicht, "
            "weil man über <code>m</code> gehen muss. Eine <strong>Nachbarschaft</strong> ist eine Menge von Relationen, die "
            "durch Nachbarschaftsverbindungen zusammenhängt, und <strong>grobes Wissen</strong> ist eine Disjunktion, die eine "
            "solche bildet. <code>&lt; m o</code> ist grobes Wissen; <code>&lt; o</code> nicht, es ist eine verstreute "
            "Disjunktion, wie sie aus verwechselten Identitäten entsteht und nicht aus verschwommener Wahrnehmung.</p>",
        ),
        figure(
            figure_lattice(),
            t(
                "The 13 relations arranged by neighbourhood. Top to bottom, X lies earlier to later; left to right, X is shorter "
                f"to longer than Y. The {len(links)} links are found by moving one endpoint at a time (the A-neighbours "
                "of the paper), not drawn by hand.",
                "Die 13 Relationen nach Nachbarschaft angeordnet. Von oben nach unten liegt X früher bis später; von links nach "
                f"rechts ist X kürzer bis länger als Y. Die {len(links)} Verbindungen entstehen, indem jeweils ein Endpunkt "
                "bewegt wird (die A-Nachbarn des Aufsatzes); sie sind nicht von Hand gezeichnet.",
            ),
            " fx-narrow",
        ),
        t(
            f"<p>Counting the connected subsets of this lattice gives <strong>{count}</strong> neighbourhoods out of the "
            "8191 non-empty sets of relations, the number Freksa states on p. 30. Other kinds of deformation give other "
            "structures: the B-neighbours (a whole event moves, its duration fixed) and the C-neighbours (the duration "
            "changes, the location fixed). For the algebra the A-neighbours are decisive.</p>",
            f"<p>Zählt man die zusammenhängenden Teilmengen dieses Gitters, ergeben sich <strong>{count}</strong> Nachbarschaften "
            "unter den 8191 nichtleeren Mengen von Relationen, die Zahl, die Freksa auf S. 30 nennt. Andere Arten der "
            "Verformung ergeben andere Strukturen: die B-Nachbarn (ein ganzes Ereignis wird verschoben, seine Dauer bleibt) und "
            "die C-Nachbarn (die Dauer ändert sich, der Ort bleibt). Für die Algebra sind die A-Nachbarn entscheidend.</p>",
        ),
        t(
            '<div class="term"><h3>The central observation</h3><p>Written in this arrangement, <strong>every cell of Allen\'s '
            "composition table is a neighbourhood.</strong> There is no scattered cell, and neighbouring cells turn into "
            "sub- or super-neighbourhoods and never into something unrelated (p. 19). What Allen's reasoning yields is "
            "therefore coarse knowledge in Freksa's sense; it had only not been named as such.</p></div>",
            '<div class="term"><h3>Die zentrale Beobachtung</h3><p>In dieser Anordnung geschrieben, ist <strong>jede Zelle von Allens '
            "Kompositionstabelle eine Nachbarschaft.</strong> Es gibt keine verstreute Zelle, und benachbarte Zellen gehen in "
            "Unter- oder Obernachbarschaften über, nie in etwas Unzusammenhängendes (S. 19). Was Allens Schließen liefert, ist "
            "also grobes Wissen im Sinne Freksas; es war nur nicht als solches benannt.</p></div>",
        ),
        # ---------------------------------------------------------------- 4
        f'<h2 id="29">4 &nbsp;{t("The 29 relations", "Die 29 Relationen")}</h2>',
        t(
            "<p>Take the 13 fine relations and close them under composition: the result is <strong>29 relations</strong>, the 13 "
            "fine ones and 16 neighbourhoods, among them <code>?</code>, &ldquo;no information&rdquo;. Every result of an "
            "inference carries one of the 29 names again. Figure 7 of the paper names 18 neighbourhoods; <code>pr</code> and "
            "<code>sd</code> never occur as a result, which is why Freksa leaves them out of the table. They remain useful as "
            "<em>inputs</em>, since &ldquo;ends no later than the other begins&rdquo; is exactly a statement about semi-intervals, "
            "and the AMT file therefore carries 31 roles.</p>",
            "<p>Man nehme die 13 feinen Relationen und schließe sie unter Komposition ab: Das Ergebnis sind <strong>29 Relationen</strong>, die 13 "
            "feinen und 16 Nachbarschaften, darunter <code>?</code>, &bdquo;keine Information&ldquo;. Jedes Ergebnis eines "
            "Schlusses trägt wieder einen der 29 Namen. Abbildung 7 des Aufsatzes nennt 18 Nachbarschaften; <code>pr</code> und "
            "<code>sd</code> kommen nie als Ergebnis vor, weshalb Freksa sie in der Tabelle weglässt. Als "
            "<em>Eingaben</em> bleiben sie nützlich, denn &bdquo;endet nicht später, als das andere beginnt&ldquo; ist genau eine "
            "Aussage über Semi-Intervalle, und die AMT-Datei trägt deshalb 31 Rollen.</p>",
        ),
        figure(
            figure_coarse(model),
            t(
                "The 18 neighbourhoods of Figure 7 as filled nodes of the lattice of Figure 3 (dashed: <code>pr</code> "
                "and <code>sd</code>, which are not among the 29). Together with the 13 single relations the other 16 form the "
                "set that is closed under composition.",
                "Die 18 Nachbarschaften der Abbildung 7 als gefüllte Knoten des Gitters aus Abbildung 3 (gestrichelt: <code>pr</code> "
                "und <code>sd</code>, die nicht zu den 29 gehören). Zusammen mit den 13 einzelnen Relationen bilden die übrigen 16 die "
                "unter Komposition abgeschlossene Menge.",
            ),
        ),
        t(
            '<p>In the table below the <em>constraints</em> are the definition; the Allen relations are only their translation '
            "into the fine vocabulary. The two columns check each other, and the generator of the vocabulary stops if they "
            "disagree. Fifteen of the neighbourhoods have a property of their own in the Alligator vocabulary; "
            "<code>?</code> says nothing and <code>pr</code> and <code>sd</code> are never the safe relation of a pair.</p>",
            '<p>In der Tabelle unten sind die <em>Bedingungen</em> die Definition; die Allen-Relationen sind nur ihre Übersetzung '
            "ins feine Vokabular. Die beiden Spalten prüfen einander, und der Generator des Vokabulars bricht ab, wenn sie "
            "nicht übereinstimmen. Fünfzehn der Nachbarschaften haben im Alligator-Vokabular eine eigene Property; "
            "<code>?</code> sagt nichts, und <code>pr</code> und <code>sd</code> sind nie die sichere Relation eines Paares.</p>",
        ),
        table_relations(model, lang),
        # ---------------------------------------------------------------- 5
        f'<h2 id="reasoning">5 &nbsp;{t("Reasoning and compaction", "Schließen und Verdichten")}</h2>',
        t(
            "<p>From ten chosen coarse starting conditions (<code>&lt;</code>, <code>m</code>, <code>oc</code>, "
            "<code>hh</code>, <code>yc</code>, <code>bc</code>, <code>tt</code>, <code>sc</code>, <code>mi</code>, "
            "<code>&gt;</code>) Freksa builds a 10 &times; 10 table. It does two things: <strong>coarse reasoning</strong> by "
            "a plain look-up, and <strong>fine reasoning</strong>, by writing a fine relation as the conjunction of several "
            "coarse ones and intersecting the results. Both examples below are computed from the Allen sets, and give "
            "what the paper gives.</p>",
            "<p>Aus zehn gewählten groben Ausgangsbedingungen (<code>&lt;</code>, <code>m</code>, <code>oc</code>, "
            "<code>hh</code>, <code>yc</code>, <code>bc</code>, <code>tt</code>, <code>sc</code>, <code>mi</code>, "
            "<code>&gt;</code>) baut Freksa eine 10 &times; 10-Tabelle. Sie leistet zweierlei: <strong>grobes Schließen</strong> durch "
            "einfaches Nachschlagen und <strong>feines Schließen</strong>, indem eine feine Relation als Konjunktion mehrerer "
            "grober geschrieben und die Ergebnisse geschnitten werden. Beide Beispiele unten sind aus den Allen-Mengen berechnet "
            "und geben wieder, was der Aufsatz angibt.</p>",
        ),
        example,
        t(
            f"<p>The first is a coarse look-up: an older contemporary of B, and B head to head with C, make A an "
            f"<code>{escape(first_result or '?')}</code> of C. The second mixes fine and coarse knowledge: A meets B "
            "(stratigraphy), B is a younger contemporary of C (typology), so A is "
            f"<code>{escape(second_result or '?')}</code> of C, a survived-by contemporary, without refining the coarse "
            "premise first.</p>",
            f"<p>Das erste ist ein grobes Nachschlagen: ein älterer Zeitgenosse von B, und B Kopf an Kopf mit C, machen A zu einem "
            f"<code>{escape(first_result or '?')}</code> von C. Das zweite mischt feines und grobes Wissen: A trifft B "
            "(Stratigraphie), B ist ein jüngerer Zeitgenosse von C (Typologie), also ist A "
            f"<code>{escape(second_result or '?')}</code> von C, ein überlebter Zeitgenosse, ohne die grobe "
            "Prämisse vorher zu verfeinern.</p>",
        ),
        t(
            "<p>The table shrinks further. Of the 100 entries only 54 contribute a constraint; symmetry between earlier "
            "and later, and between longer and shorter, brings it to 25 and finally to <strong>seven</strong> entries "
            "reached through 2 &times; 7 layers of starting conditions. Flipping an entry is only a renaming of labels "
            "(<code>&lt;</code> &harr; <code>&gt;</code>, <code>m</code> &harr; <code>mi</code>, <code>o</code> &harr; "
            "<code>oi</code>, &hellip;).</p>",
            "<p>Die Tabelle schrumpft weiter. Von den 100 Einträgen liefern nur 54 eine Bedingung; die Symmetrie zwischen früher "
            "und später sowie zwischen länger und kürzer bringt sie auf 25 und schließlich auf <strong>sieben</strong> Einträge, "
            "erreicht über 2 &times; 7 Schichten von Ausgangsbedingungen. Einen Eintrag zu spiegeln ist nur eine Umbenennung der "
            "Bezeichnungen (<code>&lt;</code> &harr; <code>&gt;</code>, <code>m</code> &harr; <code>mi</code>, <code>o</code> &harr; "
            "<code>oi</code>, &hellip;).</p>",
        ),
        figure(
            figure_compaction(),
            t(
                "The size of the composition table after each step (Freksa 1992, pp. 22 and 32&ndash;35).",
                "Die Größe der Kompositionstabelle nach jedem Schritt (Freksa 1992, S. 22 und 32&ndash;35).",
            ),
        ),
        t(
            '<div class="term"><h3>An honest balance</h3><p>There is no free lunch. In 81 of the 169 fine inferences the '
            "condensed table replaces one look-up by four look-ups and an intersection (p. 27). The gain is not raw speed but "
            "fit: with coarse input one look-up does the work of up to nine, with fine input Allen's table is cheaper. "
            "Along a chain of inferences knowledge becomes coarser by a factor of about 2.4 per step; combining several "
            "sources makes it finer by the same order. One can choose the order so that the grain fits the table.</p></div>",
            '<div class="term"><h3>Eine ehrliche Bilanz</h3><p>Es gibt nichts umsonst. Bei 81 der 169 feinen Schlüsse ersetzt die '
            "verdichtete Tabelle ein Nachschlagen durch vier Nachschläge und einen Schnitt (S. 27). Der Gewinn ist nicht rohe "
            "Geschwindigkeit, sondern Passung: bei grober Eingabe leistet ein Nachschlagen die Arbeit von bis zu neun, bei feiner "
            "Eingabe ist Allens Tabelle billiger. Entlang einer Schlusskette wird das Wissen pro Schritt um etwa den Faktor 2,4 "
            "gröber; das Kombinieren mehrerer Quellen macht es in derselben Größenordnung feiner. Man kann die Reihenfolge so "
            "wählen, dass die Körnung zur Tabelle passt.</p></div>",
        ),
        # ---------------------------------------------------------------- 6
        f'<h2 id="tractable">6 &nbsp;{t("Convexity and tractability", "Konvexität und Handhabbarkeit")}</h2>',
        t(
            "<p>The strongest theoretical point. Vilain, Kautz and van Beek, and Nökel, identify a subset of the interval "
            "algebra with <em>continuous endpoint uncertainty</em>, a convexity property: if two endpoint configurations lie "
            f"in a relation, so do all those between them. For that subset the closure is computable in polynomial time. "
            f"Of the 8191 sets, <strong>{count}</strong> are neighbourhoods; <strong>{convex}</strong> of them are convex "
            "(p. 30, quoted, not computed here); and the closed set of <strong>29</strong> is a <em>subalgebra</em> of the convex "
            "relations, hence tractable as well.</p>",
            "<p>Der stärkste theoretische Punkt. Vilain, Kautz und van Beek sowie Nökel bestimmen eine Teilmenge der "
            "Intervallalgebra mit <em>stetiger Endpunkt-Unsicherheit</em>, eine Konvexitätseigenschaft: Liegen zwei "
            f"Endpunktkonfigurationen in einer Relation, dann auch alle dazwischen. Für diese Teilmenge ist der Abschluss in "
            f"polynomieller Zeit berechenbar. Von den 8191 Mengen sind <strong>{count}</strong> Nachbarschaften; <strong>{convex}</strong> "
            "davon sind konvex (S. 30, zitiert, hier nicht berechnet); und die abgeschlossene Menge der <strong>29</strong> ist eine "
            "<em>Unteralgebra</em> der konvexen Relationen, also ebenfalls handhabbar.</p>",
        ),
        t(
            "<p>For a pipeline that means: as long as all inputs and all intermediate results come from the 29, one stays in "
            "the tractable zone and path consistency decides consistency completely. One leaves it when scattered "
            "disjunctions enter the model, such as &ldquo;before <em>or</em> after, but not at the same time&rdquo;.</p>",
            "<p>Für eine Pipeline heißt das: Solange alle Eingaben und alle Zwischenergebnisse aus den 29 stammen, bleibt man in "
            "der handhabbaren Zone, und die Pfadkonsistenz entscheidet die Konsistenz vollständig. Man verlässt sie, wenn "
            "verstreute Disjunktionen ins Modell kommen, etwa &bdquo;vor <em>oder</em> nach, aber nicht gleichzeitig&ldquo;.</p>",
        ),
        # ---------------------------------------------------------------- 7
        f'<h2 id="chronologies">7 &nbsp;{t("Relative chronologies", "Relative Chronologien")}</h2>',
        t(
            "<p>Archaeological knowledge of time is rarely a complete interval. It is typically <em>half</em> of one:</p>"
            "<ul>"
            "<li><strong>Terminus post quem.</strong> A coin in a fill dates the <em>beginning</em> from below and says "
            "nothing of the end: a statement about a semi-interval.</li>"
            "<li><strong>Stratigraphy.</strong> The Harris matrix gives &ldquo;lies above / below&rdquo;, in Allen's terms "
            "<code>&lt;</code> or <code>m</code>, which is the neighbourhood <code>pr</code>.</li>"
            "<li><strong>Currency of types.</strong> One ware &ldquo;begins earlier&rdquo; than another but may run longer: "
            "exactly <code>ol</code>, with nothing about the endings.</li>"
            "<li><strong>Half-dated intervals.</strong> In the data of the Alligator an open end is the normal case.</li></ul>",
            "<p>Archäologisches Wissen über Zeit ist selten ein vollständiges Intervall. Typischerweise ist es die <em>Hälfte</em> eines solchen:</p>"
            "<ul>"
            "<li><strong>Terminus post quem.</strong> Eine Münze in einer Verfüllung datiert den <em>Anfang</em> nach unten und sagt "
            "nichts über das Ende: eine Aussage über ein Semi-Intervall.</li>"
            "<li><strong>Stratigraphie.</strong> Die Harris-Matrix liefert &bdquo;liegt über / unter&ldquo;, in Allens Begriffen "
            "<code>&lt;</code> oder <code>m</code>, das ist die Nachbarschaft <code>pr</code>.</li>"
            "<li><strong>Laufzeit von Typen.</strong> Eine Ware &bdquo;beginnt früher&ldquo; als eine andere, kann aber länger laufen: "
            "genau <code>ol</code>, ohne etwas über die Enden.</li>"
            "<li><strong>Halb datierte Intervalle.</strong> In den Daten des Alligators ist ein offenes Ende der Normalfall.</li></ul>",
        ),
        t(
            "<p>In Allen's notation each of these has to be coded as a disjunction of five, nine or eleven basic relations; "
            "with Freksa's vocabulary it is <strong>one</strong> statement with a name an archaeologist recognises.</p>",
            "<p>In Allens Notation muss jedes davon als Disjunktion von fünf, neun oder elf Basisrelationen kodiert werden; "
            "mit Freksas Vokabular ist es <strong>eine</strong> Aussage mit einem Namen, den eine Archäologin wiedererkennt.</p>",
        ),
        '<div class="cols">'
        f'<div class="term"><h3>{t("In Allen", "Bei Allen")}</h3><pre><code>ae:A time:intervalBefore     ae:B   OR\n'
        "ae:A time:intervalMeets      ae:B   OR\n"
        "ae:A time:intervalOverlaps   ae:B   OR\n"
        "ae:A time:intervalFinishedBy ae:B   OR\n"
        "ae:A time:intervalContains   ae:B</code></pre>"
        + t(
            '<p class="note">A disjunction of five relations; the result of every composition is again a set without a name.</p></div>',
            '<p class="note">Eine Disjunktion von fünf Relationen; das Ergebnis jeder Komposition ist wieder eine Menge ohne Namen.</p></div>',
        )
        + f'<div class="term"><h3>{t("With Freksa", "Mit Freksa")}</h3><pre><code>ae:A alligator:olderThan ae:B</code></pre>'
        + t(
            '<p class="note">One statement, one name, one constraint on semi-intervals (&alpha;<sub>A</sub> &lt; '
            "&alpha;<sub>B</sub>). In the AMT file every fine role is a sub-role of the neighbourhoods that contain it "
            "(<code>allen:o</code> under <code>allen:ol</code>), so that AMT.engine derives the coarse statement from the fine one.</p></div>",
            '<p class="note">Eine Aussage, ein Name, eine Bedingung an Semi-Intervalle (&alpha;<sub>A</sub> &lt; '
            "&alpha;<sub>B</sub>). In der AMT-Datei ist jede feine Rolle eine Unterrolle der Nachbarschaften, die sie enthalten "
            "(<code>allen:o</code> unter <code>allen:ol</code>), sodass AMT.engine aus der feinen Aussage die grobe ableitet.</p></div>",
        )
        + "</div>",
        # ---------------------------------------------------------------- 8
        f'<h2 id="alligator">8 &nbsp;{t("What the Alligator does with it", "Was der Alligator damit macht")}</h2>',
        t(
            "<p>The Alligator estimates a missing start or end from the nearest fixed neighbour in the space of the "
            "correspondence analysis and then reads the Allen relation off the completed intervals, as if the estimate were a "
            "measurement. Freksa's relations give a second, independent reading of the <em>same input</em>: of the four "
            "endpoint comparisons only those whose two sides the file really states are evaluated, and what they leave open is "
            "one of the 29. It is a weaker statement than the estimated Allen relation, and it carries no assumption.</p>"
            "<ul>"
            "<li>The safe relation is written next to the estimated one: as a property of the vocabulary "
            f"({term('olderThan')} &hellip;) in the Alligator file, as a statement with a role of <code>allen:</code> in the "
            "AMT file (weight 0.99, since it rests on dates the file gives), and in the graph, matrix and Cypher outputs.</li>"
            "<li>The estimated relation must lie inside the safe set. When it does not, the nearest neighbour contradicts what the "
            "file says, and the run warns. That is the first test the neighbourhood heuristic ever had.</li>"
            "<li>A point event (<code>a = b</code>) has no Allen relation, since the algebra needs start &lt; end; none is written.</li></ul>",
            "<p>Der Alligator schätzt einen fehlenden Beginn oder ein fehlendes Ende vom nächsten festen Nachbarn im Raum der "
            "Korrespondenzanalyse und liest dann die Allen-Relation an den vervollständigten Intervallen ab, als wäre die Schätzung eine "
            "Messung. Freksas Relationen geben eine zweite, unabhängige Lesart der <em>gleichen Eingabe</em>: Von den vier "
            "Endpunktvergleichen werden nur die ausgewertet, deren beide Seiten die Datei wirklich angibt, und was sie offenlassen, "
            "ist eine der 29. Das ist eine schwächere Aussage als die geschätzte Allen-Relation, und sie trägt keine Annahme.</p>"
            "<ul>"
            "<li>Die sichere Relation wird neben der geschätzten geschrieben: als Property des Vokabulars "
            f"({term('olderThan')} &hellip;) in der Alligator-Datei, als Aussage mit einer Rolle aus <code>allen:</code> in der "
            "AMT-Datei (Gewicht 0,99, da sie auf Daten beruht, die die Datei angibt) sowie in den Ausgaben für Graph, Matrix und Cypher.</li>"
            "<li>Die geschätzte Relation muss in der sicheren Menge liegen. Tut sie das nicht, widerspricht der nächste Nachbar dem, was die "
            "Datei sagt, und der Lauf warnt. Das ist der erste Test, den die Nachbarschafts-Heuristik je hatte.</li>"
            "<li>Ein Punktereignis (<code>a = b</code>) hat keine Allen-Relation, da die Algebra Beginn &lt; Ende braucht; es wird keine geschrieben.</li></ul>",
        ),
        t(
            "<p>The Freksa layer of the AMT file is generated from Figure 7 of the paper and nothing else: the two columns of "
            "the figure, Allen relations and constraints, are typed once and check each other; the 841 compositions of the 29, "
            "the inverses, the subsumptions and the disjointness follow by computation.</p>",
            "<p>Die Freksa-Schicht der AMT-Datei wird aus Abbildung 7 des Aufsatzes erzeugt und aus nichts sonst: die beiden Spalten "
            "der Abbildung, Allen-Relationen und Bedingungen, werden einmal getippt und prüfen einander; die 841 Kompositionen der 29, "
            "die Inversen, die Subsumtionen und die Disjunktheit ergeben sich durch Berechnung.</p>",
        ),
        # ---------------------------------------------------------------- 9
        f'<h2 id="owl-time">9 &nbsp;{t("OWL-Time: where it fits and where it stops", "OWL-Time: wo es passt und wo es aufhört")}</h2>',
        t(
            "<p>OWL-Time brings two things that are useful here, and leaves a third open.</p>",
            "<p>OWL-Time bringt zwei Dinge, die hier nützlich sind, und lässt ein drittes offen.</p>",
        ),
        f'<h3>{t("The semi-interval hook is already there", "Der Haken für Semi-Intervalle ist schon da")}</h3>',
        t(
            "<p><code>time:hasBeginning</code> and <code>time:hasEnd</code> attach an <code>time:Instant</code> to an interval, "
            "and <code>time:before</code> is defined on instants. Those are Freksa's &alpha;, &omega;, &Alpha;, &Omega;, so his "
            "constraints can be written in OWL-Time without new constructs:</p>",
            "<p><code>time:hasBeginning</code> und <code>time:hasEnd</code> hängen einem Intervall einen <code>time:Instant</code> an, "
            "und <code>time:before</code> ist auf Zeitpunkten definiert. Das sind Freksas &alpha;, &omega;, &Alpha;, &Omega;, "
            "seine Bedingungen lassen sich also ohne neue Konstrukte in OWL-Time schreiben:</p>",
        )
        + "<pre><code>:X alligator:olderThan :Y   =   :X time:hasBeginning ?a . :Y time:hasBeginning ?A . ?a time:before ?A .\n"
        ":X alligator:tailToTailWith :Y   =   :X time:hasEnd ?w . :Y time:hasEnd ?W . ?w owl:sameAs ?W .</code></pre>",
        f'<h3>{t("The neighbourhoods are missing", "Die Nachbarschaften fehlen")}</h3>',
        t(
            "<p>Besides the 13 <code>time:interval*</code> properties OWL-Time has two generalisations, "
            "<code>time:intervalIn</code> and <code>time:intervalDisjoint</code>. Freksa's analysis has something concrete to say "
            "about both:</p>",
            "<p>Neben den 13 Properties <code>time:interval*</code> hat OWL-Time zwei Verallgemeinerungen, "
            "<code>time:intervalIn</code> und <code>time:intervalDisjoint</code>. Freksas Analyse hat zu beiden etwas "
            "Konkretes zu sagen:</p>",
        ),
        table_owl_time(model, links, lang),
        t(
            "<p><code>time:intervalDisjoint</code> is <strong>not</strong> a neighbourhood: it is the scattered disjunction "
            "{<code>&lt;</code>, <code>&gt;</code>} (the definition uses strict before and after, so it does not cover "
            "<code>m</code>), the case Freksa describes as not arising from perception, and the property that takes one out of the "
            "tractable algebra. <code>time:intervalIn</code> is a clean neighbourhood, {<code>d</code>, <code>s</code>, "
            "<code>f</code>} without <code>=</code>, but it is not one of the 29, since it does not arise as a composition of the "
            "13. The three relations in the lower rows are the ones OWL-Time lacks.</p>",
            "<p><code>time:intervalDisjoint</code> ist <strong>keine</strong> Nachbarschaft: Es ist die verstreute Disjunktion "
            "{<code>&lt;</code>, <code>&gt;</code>} (die Definition verwendet striktes davor und danach, deckt also "
            "<code>m</code> nicht ab), der Fall, den Freksa als nicht aus der Wahrnehmung entstehend beschreibt, und die Property, die "
            "aus der handhabbaren Algebra hinausführt. <code>time:intervalIn</code> ist eine saubere Nachbarschaft, {<code>d</code>, <code>s</code>, "
            "<code>f</code>} ohne <code>=</code>, aber keine der 29, da sie nicht als Komposition der 13 entsteht. "
            "Die drei Relationen in den unteren Zeilen sind die, die OWL-Time fehlen.</p>",
        ),
        f'<h3>{t("Where OWL reaches its limit", "Wo OWL an seine Grenze kommt")}</h3>'
        + t(
            "<ul>"
            "<li><strong>Subsumption: yes.</strong> <code>rdfs:subPropertyOf</code> expresses the partial order of the 29, and "
            "a DL reasoner propagates it cheaply. That is the natural home of the hierarchy of neighbourhoods; the "
            "vocabulary files declare it for the 15 properties.</li>"
            "<li><strong>Inverses and disjointness: yes.</strong> <code>owl:inverseOf</code> and "
            "<code>owl:propertyDisjointWith</code> cover mirroring and self-disjointness.</li>"
            "<li><strong>Composition: no.</strong> A composition table needs role chains with a <em>disjunctive</em> "
            "consequent (&ldquo;r<sub>1</sub> &#8728; r<sub>2</sub> gives r<sub>3</sub> or r<sub>4</sub> or r<sub>5</sub>&rdquo;). "
            "<code>owl:propertyChainAxiom</code> allows one consequent only. That is why a rule or table engine such as "
            '<a href="https://alpaca-fair-framework.github.io/amt-engine/">AMT.engine</a> is needed and a plain DL reasoner is not enough.</li></ul>',
            "<ul>"
            "<li><strong>Subsumtion: ja.</strong> <code>rdfs:subPropertyOf</code> drückt die Teilordnung der 29 aus, und "
            "ein DL-Reasoner propagiert sie billig. Das ist die natürliche Heimat der Hierarchie der Nachbarschaften; die "
            "Vokabular-Dateien deklarieren sie für die 15 Properties.</li>"
            "<li><strong>Inverse und Disjunktheit: ja.</strong> <code>owl:inverseOf</code> und "
            "<code>owl:propertyDisjointWith</code> decken Spiegelung und Selbst-Disjunktheit ab.</li>"
            "<li><strong>Komposition: nein.</strong> Eine Kompositionstabelle braucht Rollenketten mit <em>disjunktivem</em> "
            "Folgeglied (&bdquo;r<sub>1</sub> &#8728; r<sub>2</sub> ergibt r<sub>3</sub> oder r<sub>4</sub> oder r<sub>5</sub>&ldquo;). "
            "<code>owl:propertyChainAxiom</code> erlaubt nur ein Folgeglied. Deshalb braucht man eine Regel- oder Tabellenmaschine wie "
            '<a href="https://alpaca-fair-framework.github.io/amt-engine/">AMT.engine</a>, und ein einfacher DL-Reasoner genügt nicht.</li></ul>',
        ),
        t(
            "<p>Freksa's vocabulary makes the gap smaller: the coarser the result relation, the more often the consequent has a "
            "single element and can be written as a role chain. What in Allen's table is a disjunction of five relations "
            "carries one name here, so the share that needs a real engine shrinks.</p>",
            "<p>Freksas Vokabular verkleinert die Lücke: Je gröber die Ergebnisrelation, desto öfter hat das Folgeglied ein "
            "einziges Element und lässt sich als Rollenkette schreiben. Was in Allens Tabelle eine Disjunktion von fünf Relationen "
            "ist, trägt hier einen Namen, sodass der Anteil schrumpft, der eine echte Maschine braucht.</p>",
        ),
        t(
            '<div class="term"><h3>CIDOC-CRM</h3><p>The CRM properties for time-spans, <code>P114</code> to <code>P120</code> with '
            "their inverses, follow Allen's interval relations. Whoever expresses relative chronologies in CRM therefore works with "
            "the 13; the 29 can be put over them as super-properties, with the guarantee that the set is closed under composition "
            "and can be checked for consistency.</p></div>",
            '<div class="term"><h3>CIDOC-CRM</h3><p>Die CRM-Properties für Zeitspannen, <code>P114</code> bis <code>P120</code> mit '
            "ihren Inversen, folgen Allens Intervallrelationen. Wer relative Chronologien in CRM ausdrückt, arbeitet daher mit "
            "den 13; die 29 lassen sich als Oberproperties darüberlegen, mit der Garantie, dass die Menge unter Komposition "
            "abgeschlossen und auf Konsistenz prüfbar ist.</p></div>",
        ),
        # ---------------------------------------------------------------- 10
        f'<h2 id="summary">10 &nbsp;{t("The extension in five sentences", "Die Erweiterung in fünf Sätzen")}</h2>',
        t(
            "<ol>"
            "<li><strong>Smaller building blocks.</strong> Semi-intervals instead of whole intervals: partial knowledge gets a "
            "short name instead of a long disjunction.</li>"
            f"<li><strong>Structure on the set of relations.</strong> Conceptual neighbourhood turns 8191 shapeless subsets into a "
            f"lattice with {count} connected regions.</li>"
            "<li><strong>A closed vocabulary.</strong> 29 relations, closed under composition: every result can be named.</li>"
            "<li><strong>Tractability.</strong> The 29 are a subalgebra of the convex relations and computable in polynomial "
            "time.</li>"
            "<li><strong>No loss.</strong> Fine reasoning remains exact: write a fine relation as the conjunction of coarse ones and "
            "intersect the results.</li></ol>",
            "<ol>"
            "<li><strong>Kleinere Bausteine.</strong> Semi-Intervalle statt ganzer Intervalle: Teilwissen bekommt einen "
            "kurzen Namen statt einer langen Disjunktion.</li>"
            f"<li><strong>Struktur auf der Menge der Relationen.</strong> Konzeptuelle Nachbarschaft macht aus 8191 formlosen "
            f"Teilmengen ein Gitter mit {count} zusammenhängenden Bereichen.</li>"
            "<li><strong>Ein abgeschlossenes Vokabular.</strong> 29 Relationen, abgeschlossen unter Komposition: jedes Ergebnis lässt sich benennen.</li>"
            "<li><strong>Handhabbarkeit.</strong> Die 29 sind eine Unteralgebra der konvexen Relationen und in polynomieller "
            "Zeit berechenbar.</li>"
            "<li><strong>Kein Verlust.</strong> Feines Schließen bleibt exakt: eine feine Relation als Konjunktion grober schreiben und "
            "die Ergebnisse schneiden.</li></ol>",
        ),
        t(
            "<p>For relative chronologies this is not a detail but the fitting ontology: archaeological observations <em>are</em> "
            "statements about semi-intervals. Freksa supplies a vocabulary as coarse as the data that can still be traced back "
            "completely to Allen.</p>",
            "<p>Für relative Chronologien ist das kein Detail, sondern die passende Ontologie: Archäologische Beobachtungen <em>sind</em> "
            "Aussagen über Semi-Intervalle. Freksa liefert ein Vokabular, so grob wie die Daten, und dennoch "
            "vollständig auf Allen zurückführbar.</p>",
        ),
        # ---------------------------------------------------------------- references
        f'<h2 id="references">{t("References", "Literatur")}</h2>',
        '<ol class="refs">'
        '<li>Freksa, C. (1992): <em>Temporal reasoning based on semi-intervals.</em> Artificial Intelligence 54, 199&ndash;227, '
        '<a href="https://doi.org/10.1016/0004-3702(92)90090-K">doi:10.1016/0004-3702(92)90090-K</a>. '
        + t("The source of every definition, number and example quoted here.",
            "Die Quelle jeder hier zitierten Definition, Zahl und jedes Beispiels.")
        + "</li>"
        '<li>Allen, J. F. (1983): <em>Maintaining knowledge about temporal intervals.</em> Communications of the ACM 26 (11), 832&ndash;843, '
        '<a href="https://doi.org/10.1145/182.358434">doi:10.1145/182.358434</a>.</li>'
        "<li>Vilain, M., Kautz, H., van Beek, P. G. (1989): <em>Constraint propagation algorithms for temporal reasoning: a revised "
        "report.</em> In: Weld, D. S., de Kleer, J. (eds.), Readings in Qualitative Reasoning about Physical Systems, 373&ndash;381.</li>"
        "<li>N&ouml;kel, K. (1989): <em>Convex relations between time intervals.</em> Proceedings 5. &Ouml;sterr. "
        "Artificial-Intelligence-Tagung, 298&ndash;302.</li>"
        '<li>W3C: <a href="https://www.w3.org/TR/owl-time/"><em>Time Ontology in OWL</em></a>. '
        "<code>time:hasBeginning</code>, <code>time:hasEnd</code>, <code>time:interval*</code>, "
        "<code>time:intervalIn</code>, <code>time:intervalDisjoint</code>.</li></ol>",
        t(
            '<p class="note">All figures are redrawn from the structures described in the text; none reproduces a figure of the paper. '
            "The labels in the figures are terms of the vocabularies and stay in English.</p>",
            '<p class="note">Alle Abbildungen sind aus den im Text beschriebenen Strukturen neu gezeichnet; keine gibt eine Abbildung des Aufsatzes wieder. '
            "Die Beschriftungen in den Abbildungen sind Terme der Vokabulare und bleiben englisch.</p>",
        ),
    ]
    return shell(
        title=t("Allen and Freksa", "Allen und Freksa") + " | alligator-engine",
        body="\n".join(parts),
        current="freksa",
        description=t(
            "Allen's interval relations, Freksa's semi-intervals and neighbourhoods, and what they mean for relative chronologies.",
            "Allens Intervallrelationen, Freksas Semi-Intervalle und Nachbarschaften und was sie für relative Chronologien bedeuten.",
        ),
        lang=lang,
    )
