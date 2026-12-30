"""One change, step by step: a line shifts, the old point is no equilibrium, the economy moves along the other line.

The words are strict. A line SHIFTS or TURNS when a number changes that is not on the axes. The economy MOVES ALONG a
line when a number on the axes changes, and then the line stays. When the student changed two lines, they are told one
after the other, so that each movement is really a movement along one line that stays.

A step holds recipes, as every picture does, and says which parts of the picture are still as they were before.
"""

from __future__ import annotations

from contextlib import contextmanager

from pymacro103 import _equations as eq
from pymacro103._live import THE_NAME, THE_START_NAME, calc, if_positive, same, two, words
from pymacro103._look import ALONG, PALE, QUIET, SHIFT
from pymacro103._say import about, several
from pymacro103._words import many, with_article

TINY = 1e-6
IN_ORDER = " They follow the order of the explanation, and not an order in time."
RULES = {
    "shift": "Shift of a line: something changed that is not on the axes, so the whole line has a new place.",
    "turn": "Turn of a line: the slope changed. The slope is not on the axes, so this is not a movement along the line.",
    "form": "Another form of a curve: something changed that is not on the axes, and the curve is higher in one part and lower in another part.",
    "part": "Shift of a part of a curve: something changed that is not on the axes, and it matters only in this part.",
    "along": "Movement along a line: only numbers on the axes change, so the line stays where it is.",
}


def all_steps(steps: dict) -> list[dict]:
    return [steps["first"], *(s for r in steps["rounds"] for s in r["steps"])]


class Steps:
    """The steps of one graph. `free` are letters on the axes: the equation of a line shows them as letters."""

    def __init__(self, d, free: tuple[str, ...] = (), panel: str | None = None, year: int | None = None, since=False, hide: tuple[str, ...] = ()):
        self.d, self.free, self.panel, self.year, self.since, self.hidden = d, free, panel, year, since, hide
        self.rounds: list[dict] = []
        self.first: dict | None = None
        self._data, self._notes, self.bare = [], [], []

    @contextmanager
    def drawn(self):
        """Lines and texts that belong to the next step only."""
        d = self.d
        data, notes = d.data, d.layout["annotations"]
        d.data, d.layout["annotations"] = [], []
        try:
            yield
        finally:
            self._data, self._notes = self._data + d.data, self._notes + d.layout["annotations"]
            d.data, d.layout["annotations"] = data, notes

    def _made(self, kind: str, name: object, text: object, old=(), hide=(), **more) -> dict:
        d, bare, hide = self.d, hide == "all", () if hide == "all" else (*hide, *self.hidden)

        def of(names, k: int) -> list[int]:
            return sorted({i for n in names if n in d.parts for i in d.parts[n][k]})

        made = {
            "kind": kind, "name": name, "text": text, "old": of(old, 0), "hide": of(hide, 0), "old_notes": of(old, 1),
            "hide_notes": of(hide, 1), "add": self._data, "notes": self._notes, "rule": RULES.get(kind, ""),
        }  # fmt: skip
        self._data, self._notes = [], []
        if bare:
            self.bare.append(made)
        return made | {k: v for k, v in more.items() if v is not None}

    def start(self, name: object, text: object, hide=()) -> None:
        """The picture before the change."""
        self.first = self._made("start", name, text, (), hide)

    def round(self, letters: list[str], whole: bool = False) -> None:
        """The next steps tell what these letters do. A `whole` round comes at the end and holds all changes together."""
        here = [i for i in letters if i in self.d.now_numbers]
        self.rounds.append({"letters": here, "steps": []} | ({"whole": True} if whole else {}))

    def step(self, kind: str, name: object, text: object, test: object = None, old=(), hide=(), **more) -> None:
        """`test` has to be positive, or the step is left out. `again`, `last`, and `more` are words that depend on the round.
        `year` is a later year of the same change. With `hide="all"` the picture holds only what the step draws."""
        made = self._made(kind, name, text, old, hide, **more)
        self.rounds[-1]["steps"].append(made | ({} if test is None else {"if": test}))

    def finish(self, able: object = 1, why: object = "", quiet: tuple[str, ...] = ()) -> None:
        """`able` is positive when the steps are true for these numbers, and `why` says why not. `quiet` letters change nothing here."""
        for made in self.bare:
            made["hide"].extend(range(len(self.d.data)))  # the same lists stand in the step
            made["hide_notes"].extend(range(len(self.d.layout["annotations"])))
        self.d.steps = {
            "first": self.first, "rounds": self.rounds, "free": list(self.free), "panel": self.panel, "year": self.year,
            "since": self.since, "able": able, "why": why, "quiet": list(quiet),
        }  # fmt: skip

    # Arrows ----------------------------------------------------------------------------------------

    def arrow(self, x: object, y: object, kind: str, n: int = 1, width: float = 3, short: bool = False) -> None:
        """Green for a line that shifts, orange for a movement along a line, and gray for a jump in which no time passes.
        A very short arrow is hidden. With `short` it is always there, with a smaller head: the way of one year."""
        color = {"shift": SHIFT, "along": ALONG, "jump": QUIET}[kind]
        self.d.arrow(x, y, color, n, self.panel or "")
        t = self.d.data[-1]
        t["line"], t["long"] = {"color": color, "width": width}, 1e-6 if short else 0.03
        t["marker"] = t["marker"] | {"size": [0] * n + [11 if short else 13], "standoff": [0] * n + [0 if short else 2]}

    def tag(self, pair, place: object, above: object, inside: tuple, text: object, old: bool = False) -> None:
        """A name at a line: above it, or to the right of a steep one, when `above` is positive, and on the other side
        when not. The name stands where its line does not cross it, and moves along the line when it would leave the picture."""
        key, color = "old" if old else "now", PALE[pair.color] if old else pair.color
        spot = {"$": "spot", "line": pair.trees[key], "x": pair.free, "ends": list(pair.ends), "place": place, "inside": list(inside)}  # fmt: skip
        spot, there = spot | {"part": 0}, spot | {"part": 1}
        ends = ("left", "right") if pair.turned else ("right", "left")
        more = {"xshift": if_positive(above, 4, -4) if pair.turned else if_positive(above, -4, 4), "yshift": if_positive(above, 1, -1)}  # fmt: skip
        self.d.note(
            *((there, spot) if pair.turned else (spot, there)), if_positive(pair.moved, text, "") if old else text, color, self.panel or "",
            xanchor=if_positive(above, *ends), yanchor=if_positive(above, "bottom", "top"), **more,
        )  # fmt: skip

    def names(self, pair, high: object, low: object, inside: tuple, side: int = 1, old_low: object = None, now: object = " now", old: object = "before") -> None:
        """The name of a line and of its dashed line. `high` is the place for the name above the line, `low` for the one
        below it, and `side` says where the name stands when the line did not move. The dashed line can have `old_low`."""
        above = if_positive(pair.moved, calc("-", pair.gap(high), pair.small), side)
        self.tag(pair, if_positive(above, high, low), above, inside, words(pair.name, if_positive(pair.moved, now, "")))
        self.tag(pair, if_positive(above, low if old_low is None else old_low, high), calc("*", above, -1), inside, old, old=True)

    def shifts(self, pair, inside: tuple, places: tuple[float, ...] = (0.14, 0.38, 0.62, 0.86)) -> None:
        """Short arrows from the old line to the new one, where both ends are `inside` the picture."""
        low, high = pair.ends
        for part in places:
            at = calc("+", low, calc("*", calc("-", high, low), part))
            ends = [pair.at("old", at), pair.at("now", at)]
            seen = both(*(calc("-", e, inside[0]) for e in ends), *(calc("-", inside[1], e) for e in ends))
            self.arrow(*((ends, [at, at]) if pair.turned else ([at, at], ends)), "shift")
            self.d.data[-1]["visible"] = if_positive(calc("+", seen, 1e-9), True, False)


def one_by_one(d, start: object, rounds: list[tuple[list[str], list[tuple]]], whole: object = "", able: object = 1, why: object = "", quiet: tuple[str, ...] = (), free: tuple[str, ...] = (), name: object = "Start") -> None:  # fmt: skip
    """Steps that use the usual picture: each changed number gets a picture of its own, and then all of them together.

    A round is (letters, steps), and a step is (kind, name, text) or (kind, name, text, test). Only the steps with a
    positive test are told. The first round starts at the start, and each next one where the last one ended.
    """
    s = Steps(d, free)
    s.start(name, start)
    rounds = [(here, steps) for here, steps in rounds if any(i in d.now_numbers for i in here)]
    for here, steps in rounds:
        s.round(here)
        for kind, title, text, *test in steps:
            s.step(kind, title, text, test[0] if test else None, again="Now the next change.")
    if len(rounds) > 1:
        several = one_or_more(d, [i for here, _ in rounds for i in here], -1, 1)
        s.round([], whole=True)
        s.step("end", "All changes together", words(whole, " The dashed lines and the open points show the start."), several)
    s.finish(able, why, quiet)


def goes(what: object, old: object, new: object, unit: str = "") -> dict:
    """income rises from 4 to 6"""
    s = "" if isinstance(what, str) and many(what) else "s"
    moved = words(if_positive(calc("-", new, old), f" rise{s}", f" fall{s}"), " from ", old, " to ", new, unit)
    return words(what, if_positive(same(new, old), words(f" stay{s} at ", about(new, old), new, unit), moved))


def instead(what: object, old: object, new: object, unit: str = "") -> dict:
    """After 60 years, income is 4.89, and not 4. For two paths in the same year, where nothing rises or falls.

    For two economies: income is 4.89 in Islandia and 4 in Mainland."""
    alike = same(new, old)
    seen = both(neither(alike), calc("-", size(calc("-", new, old)), calc("*", size(old), 5e-3)))
    one = words(new, unit, if_positive(seen, words(", and not ", old), if_positive(both(alike, neither(differ(new, old, 1e-7))), ", as before", ", almost as before")))
    other = if_positive(alike, words(about(new, old), new, unit, " in both economies"), words(new, unit, " in ", THE_NAME, " and ", old, unit, " in ", THE_START_NAME))
    return words(what, " are " if isinstance(what, str) and many(what) else " is ", two(other, one))


def because(d, letter: str, up: str = "", down: str = "", *more: str) -> tuple[object, object]:
    """The reason of a change, and what it teaches. `more` has one text for both directions, or one for each.

    People invest a larger share of output: s goes from 0.4 to 0.6.
    """
    first = moves(d, letter, words(up, ": ", change(d, letter), ". "), words(down, ": ", change(d, letter), ". ")) if up else words("Now ", change(d, letter), ". ")  # fmt: skip
    return first, moves(d, letter, *(" " + i if isinstance(i, str) else words(" ", i) for i in (more[0], more[-1]))) if more else ""


def motion(d, x: str, y: str, low: object, high: object, height: list, straight: bool, kinked: bool = False) -> dict[str, object]:
    """What a line or curve did, seen over the whole picture. The story, the list of moves, and the steps all ask here.

    Each answer is positive when it is true: `moved` at all, `part` when it moved only in one part and stayed in another
    one, `turned` for a line with another slope, `form` for a curve that is higher in one part and lower in another part, and
    `end` for a curve that moved everywhere but not at its right end. With none of them, the whole line shifted. `lift` is
    positive when it went up. Only equations with min or max can keep a part of a curve and move the rest (`kinked`).
    """
    dust, no = tiny_move(d.start(y)), -1
    if straight:
        gaps = d.gaps_at(x, y, low, high)
        far = calc("max", [size(g) for g in gaps])
        return {"moved": calc("-", far, dust), "part": no, "turned": tilted(gaps, height), "form": no, "end": no, "lift": gaps[1]}
    n = {"n": 100, "even": True} if kinked else {"n": 100}  # a curve can end before the axis does, and then it has no number there
    every = calc("-", d.sweep(x, low, high, y, **n), d.sweep(x, low, high, y, **n, start=True))
    most, least = calc("max", every), calc("min", every)
    moved = calc("-", calc("most", most, calc("*", least, -1)), dust)
    stays = calc("-", calc("sum", calc("above", dust, size(every))), 2.5) if kinked else no  # one or two points can be the place around which it turns
    last = calc("-", d.now(y, at={x: high}), d.start(y, at={x: high}))
    return {
        "moved": moved, "part": both(moved, stays), "turned": no, "form": both(calc("-", most, dust), calc("-", calc("*", least, -1), dust)),
        "end": calc("-", dust, size(last)), "lift": calc("+", most, least),
    }  # fmt: skip


def of_a_curve(d, x: str, y: str, low: object, high: object, height: list, shape: str, straight: bool, reasons: dict, flip: bool = False, kinked: bool = False) -> None:  # fmt: skip
    """The steps of one line or curve, with x on an axis. `reasons` holds the words of `because` for each letter."""
    letters = d.needs(y)
    others = [i for i in letters if i != x]
    direct = [i for i in d.needs(y, this_year=True) if i != x]  # the others work only through the next years
    waits = [i for i in others if i not in direct]
    later = f"through the next {d.model.time}s"
    from pymacro103._draw import unit_of

    name = (d.meaning.get(y) or "").split(",")[0].split(" (")[0]
    shown = eq.readable(y)
    if " " in y and name:  # "growth of money" is a letter that already is a name
        name = f"the amount of {name}" if many(name) else name
    if len(y) > 2 and y.isalpha() and y.islower() and name:  # a letter that is a word comes first: search, the average number of months until ..., is 5
        what = with_article(name) if y in name.split() else f"{y}, {with_article(name)},"
    else:
        what = with_article(name) if " " in y and name else f"{with_article(name)} {shown}" if name and name != y and not name.endswith(f" {y}") else name or shown
    what = reasons.get("said", what)
    near = calc("+", low, calc("*", calc("-", high, low), 0.05))
    dust, did = tiny_move(d.start(y)), motion(d, x, y, low, high, height, straight, kinked)
    moved, lift = did["moved"], did["lift"]
    rounds = []
    unit, compare = reasons.get("unit", unit_of(d.meaning.get(y))), reasons.get("compare")
    if unit == " points":
        unit = if_positive(same(size(d.now(y)), 1), " point", unit)

    def told(first: bool = False) -> object:
        """What happened to the height of the point. A time that never ends has no number, so `never` holds the words for now, and for before the change."""
        up = capital if first else words  # the first word of a sentence
        usual = up(goes(what, d.start(y), d.now(y), unit))
        if "never" not in reasons:
            return usual
        now_, before = reasons["never"]
        there = [calc("-", 1e12, size(f(y))) for f in (d.now, d.start)]
        return if_positive(there[0], if_positive(there[1], usual, up(words(what, " is ", d.now(y), unit, ", and before the change, ", before))), up(words(now_)))

    if x in letters:
        first, last = because(d, x, *reasons.get(x, ()))
        last = words(if_positive(differ(d.now(y), d.start(y), 1e-9), last, reasons.get("flat", "")), if_positive(calc("*", d.now(y), -1), reasons.get("below", "")), reasons.get("later", ""))  # fmt: skip
        if x not in d.needs(y, this_year=True):
            last = words(last, f" A change of {x} works only {later}.")
        known = calc("-", 1e12, size(d.now(y)))  # the doubling time of an income that does not grow has no value
        result = if_positive(known, words(told(first=True), ".", last), capital(words(reasons["never"][0], ".")) if "never" in reasons else capital(words(f"{what} has no value with these numbers.")))
        if compare:  # each point of the curve needs a long time, so the way from one to the other is not on the curve
            rounds.append(([x], [("plain", f"Another place on the same {shape}", words(first, f"{x} is on the axis, so the {shape} stays. ", result, " ", compare))]))  # fmt: skip
        else:
            rounds.append(([x], [("along", f"Movement along the {shape}", words(first, f"{x} is on the axis, so the {shape} stays, and the point moves along it. ", result))]))  # fmt: skip
    for i in others:
        first, last = because(d, i, *reasons.get(i, ()))
        climb = [calc("-", f(y, at={x: high}), f(y, at={x: near})) for f in (d.now, d.start)]
        steeper = if_positive(calc("-", dust, size(climb[0])), "is upright now" if flip else "is flat now", if_positive(calc("-", size(climb[0]), size(climb[1])), *(("becomes flatter", "becomes steeper") if flip else ("becomes steeper", "becomes flatter"))))  # fmt: skip
        other = calc("-", calc("*", calc("*", *climb), -1), TINY)  # it fell, and now it rises
        steeper = if_positive(other, if_positive(climb[0], "now rises, although it fell before", "now falls, although it rose before"), steeper)
        way = if_positive(lift, *(("to the right", "to the left") if flip else ("up", "down")))
        both_ways = f"at some {x}, {what} is higher than before, and at others it is lower"
        only = f"{i} is not on the axes, and it matters only in a part of the picture. "
        higher = if_positive(lift, "higher", "lower")
        end = words(f" At {x} = ", d.now(x), ", ", told(), ".", last)
        off = f"{i} is not on the axes, so the whole {shape} "
        rounds.append(([i], [
            ("shift", f"Shift of the {shape}", words(first, off, "shifts ", way, f": at every {x}{'' if straight else ' in the picture'}", if_positive(did["end"], " except at its right end", ""), f", {what} is ", higher, " than before.", end), both(moved, neither(did["turned"]), neither(did["part"]), neither(did["form"]))),
            *([("turn", f"Turn of the {shape}", words(first, off, "turns and ", steeper, ".", end), both(moved, did["turned"]))] if straight else []),
            *([("form", f"Another form of the {shape}", words(first, f"{i} is not on the axes, and the {shape} gets another form: {both_ways}.", end), both(did["form"], neither(did["part"])))] if not straight else []),
            *([("part", f"Shift of a part of the {shape}", words(first, only, if_positive(did["form"], f"There, the {shape} gets another form: {both_ways}. ", words(f"There, the {shape} shifts ", way, f", so {what} is ", higher, " than before. ")), f"The rest of the {shape} stays.", end), did["part"])] if kinked else []),
            ("plain", f"The {shape} stays", words(first, f"But this does not move the {shape}." if i in direct else f"But this leaves the {shape} where it is. It works only {later}."), neither(moved)),
        ]))  # fmt: skip
    own = f" {x} is on the axis, so a change of {x} moves the point to another place on the same {shape}." if compare else f" {x} is on the axis, so a change of {x} moves the point along the {shape}."  # fmt: skip
    here = words(f"{what} is ", d.now(y), unit)
    if "never" in reasons:
        here = if_positive(calc("-", 1e12, size(d.now(y))), here, reasons["never"][0])
    begin = words(f"At {x} = ", d.now(x), ", ", here, ".", reasons.get("begin", ""), own if x in letters else "", f" A change of {_or(direct)} {'shifts or turns' if straight else 'shifts'} the whole {shape}{'' if straight else ', or only a part of it' if kinked else ', or gives it another form'}." if direct else "", f" A change of {_or(waits)} leaves the {shape} where it is. It works only {later}." if waits else "")  # fmt: skip
    one_by_one(d, begin, rounds, words("Together, ", told(), "."), free=(x, y))


def tiny_move(start: object) -> dict:
    """A smaller gap between two curves is only dust. The height of the picture is no measure: near a limit, a curve has no end."""
    return calc("*", calc("+", size(start), 1), TINY)


def tilted(gaps: list, height: list) -> dict:
    """Positive when a straight line turned: a reader can see it, or one end moved much less than the other. `gaps` go from left to right."""
    seen = calc("least", calc("*", calc("-", height[1], height[0]), 0.008), calc("*", calc("most", size(gaps[0]), size(gaps[-1])), 0.5))
    return calc("-", size(calc("-", gaps[-1], gaps[0])), seen)


def together(s: Steps, d, letters: list[str], *results: object) -> None:
    """The last step when several numbers changed: from the start to the end, with all changes."""
    s.round([], whole=True)
    s.step("end", "All changes together", words("Together, ", *results, "."), one_or_more(d, letters, -1, 1))


def points(x: object) -> dict:
    """1 point, 2 points"""
    return several(size(x), "point")


def grows(d, letter: str, who: str) -> object:
    """The words for a rate of growth that rose or fell, also when it is below zero."""
    still = calc("-", 1e-9, size(d.now(letter)))
    fell = if_positive(still, "does not grow any more", if_positive(calc("*", d.now(letter), -1), if_positive(calc("*", d.start(letter), -1), "shrinks faster", "shrinks"), "grows more slowly"))
    rose = if_positive(still, "does not shrink any more", if_positive(calc("*", d.now(letter), -1), "shrinks less", "grows faster"))
    return moves(d, letter, words(f"{who} ", rose, ": ", change(d, letter), ". "), words(f"{who} ", fell, ": ", change(d, letter), ". "))


def _or(names: list[str]) -> str:
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " or " + names[-1]


def capital(x: dict) -> dict:
    """The first word of a sentence. A letter of the model such as y stays as it is."""
    first, *rest = x["parts"]
    return x | {"parts": [first[0].upper() + first[1:] if len(first.split(" ")[0].rstrip("*")) > 1 else first, *rest]}


def size(x: object) -> dict:
    return calc("size", x)


def differ(a: object, b: object, tiny: float = TINY) -> dict:
    """Positive when two numbers are not the same."""
    return calc("-", size(calc("-", a, b)), tiny)


def both(*tests: object) -> object:
    """Positive when all of them are."""
    found = tests[0]
    for t in tests[1:]:
        found = calc("least", found, t)
    return found


def neither(test: object) -> dict:
    """Positive when the test is not."""
    return if_positive(test, -1, 1)


def change(d, letter: str) -> dict:
    """e goes from 0 to 3"""
    if letter not in d.now_numbers:
        return words("")
    return words(f"{d.model._symbol(letter)} goes from ", d.start(letter), " to ", d.now(letter))


def moves(d, letter: str, up: object, down: object) -> object:
    """The words for a letter that rose or fell, and nothing when it stayed, or when the model has no such letter."""
    if letter not in d.now_numbers:
        return ""
    far = calc("-", d.now(letter), d.start(letter))
    return if_positive(differ(d.now(letter), d.start(letter), 1e-9), if_positive(far, up, down), "")


def one_or_more(d, letters: list[str], one: object, more: object) -> object:
    """Two forms of a sentence: for one changed number, and for several."""
    here = [i for i in letters if i in d.now_numbers]
    count: object = 0
    for i in here:
        count = calc("+", count, if_positive(differ(d.now(i), d.start(i), 1e-9), 1, 0))
    return if_positive(calc("-", count, 1.5), more, one)
