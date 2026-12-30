"""Changes that last for some years, or that begin later: what the models in continuous time share."""

from __future__ import annotations

import copy

from pymacro103 import _equations as eq
from pymacro103._draw import Drawing
from pymacro103._facts import same_story
from pymacro103._live import THE_NAME, words
from pymacro103._look import BLUE, INK, QUIET
from pymacro103._model import Code, Result
from pymacro103._words import typed
from pymacro103.models._make import Book

SWITCH = ("lasts", "begins")  # the number of years until a change ends, or until an announced one begins
YEARS = (1, 100, "It is a whole number of years from 1 to 100.")
LIMITS = {"lasts": YEARS, "begins": YEARS}
REACH = {"lasts": (1, 40), "begins": (1, 40)}
SYMBOLS = {"lasts": "T", "begins": "T"}
SHOWN = {"lasts": ("T", "T"), "begins": ("T", "T")}
MEANING = {"lasts": "years until the change ends", "begins": "years until the change begins"}


class Timed(Book):
    """A model in continuous time. `.change(..., lasts=10)` ends after ten years, and `.change(..., begins=10)` comes in ten years."""

    whole = SWITCH
    stocks = ("k",)  # the letters that have a start and cannot change for some years only
    forever: tuple[str, ...] = ()  # results that belong to the long run and not to a year, beside the letters with a star
    _switch: dict[str, float] = {}  # the letters that change only for some years, or later, and their other value

    def _settle(self) -> None:
        """The numbers of today, when a change ends or begins later, and the steady state to which the economy goes in the end."""
        if not self._switch:
            return
        from pymacro103._live import Engine

        here = self._numbers
        path = Engine(self._lines, here, self._plan(), self._needed()).path(here, here_until(self) + 1)
        fixed = {i for i in self._values if i.endswith("*") or i in self.forever}
        self._values |= {i: v for i, v in path[0].items() if i in self._values and i not in fixed and i not in here}
        self._values |= {i: path[-1][i] for i in fixed}

    def _solve(self) -> None:
        super()._solve()
        self._settle()

    def _switch_words(self) -> set[str]:
        """lasts or begins, when this economy has a change that ends or begins later."""
        return {i for i in SWITCH if i in self._numbers} if self._switch else set()

    def _plan(self) -> dict:
        if "lasts" in self._numbers and self._switch:
            return {i: {"first": 0, "last": "lasts", "rest": v} for i, v in self._switch.items()}
        if "begins" in self._numbers and self._switch:
            return {i: {"first": "begins", "last": eq.ALWAYS, "rest": v} for i, v in self._switch.items()}
        return {}

    # A change for some years, or one that comes later --------------------------------------------------------

    def change(self, *lines: str, name: str | None = None, lasts: int | None = None, begins: int | None = None, **new):
        """A copy of the economy with other numbers or another equation. The first economy stays as it is.

        islandia.change(saving_rate=0.3)                another number, today and for good
        islandia.change(k0=2)                           another start
        islandia.change("dk/dt = 0.3 y - n k")          another equation

        Two more arguments say when a change ends, or when it begins:

        islandia.change(saving_rate=0.3, lasts=10)      ten years, and then the number of before
        islandia.change(productivity=1.2, begins=10)    from year 10 on
        """
        if lasts is None and begins is None:
            return super().change(*lines, name=name, **new)
        if lasts is not None and begins is not None:
            raise ValueError("Write lasts= for a change that ends, or begins= for one that comes later, and not both.")
        if lines or not new:
            raise ValueError("lasts= and begins= belong to a change of numbers, such as .change(discount_rate=0.06, lasts=10).")
        if self._switch:
            raise ValueError("This economy already has a change that ends or begins later. Start again from the first economy.")
        word, years = ("lasts", lasts) if lasts is not None else ("begins", begins)
        letters = list(self._own_names(new))
        if stock := next((i for i in letters if i in self.stocks), None):
            raise ValueError(f"{self._keyword(stock)} is the {self.meaning[stock].removesuffix(' in year 0')} of year 0, so it has no end and no later beginning. Leave out lasts= and begins=, or {self._keyword(stock)}=.")
        first = self._with({i for i in letters if i in self.optional})
        first = first._added(word, first._number(word, years))
        made = super(Timed, first).change(name=name, **new)
        made._switch = {i: first._numbers[i] for i in letters if abs(made._numbers[i] - first._numbers[i]) > 1e-12}
        made._solve()
        until = f"for {years} year{'' if years == 1 else 's'}" if word == "lasts" else f"from year {years} on"
        made.name = name or f"{made.name}, {until}"
        return made

    def python(self, years: int | None = None, **months) -> Code:
        """The Python program that does the same calculation with SciPy, without this library."""
        from pymacro103.models.flowcode import program

        years = self._how_long(years, months)
        if self._switch_words():
            raise ValueError("The Python program is for a change that lasts forever. Leave out lasts= and begins=.")
        return Code(program(self, self.years if years is None else int(years)))

    def _added(self, letter: str, value: float) -> Timed:
        """The same economy with one more number that does nothing yet."""
        made = copy.copy(self)
        note = type(self).meaning[letter]
        made._read(f"{letter} = {typed(value)}   # {note}\n{self._text()}")
        return made

    def _library(self):
        made = super()._library()
        if made is not None and self._switch:
            word = next(i for i in SWITCH if i in self._numbers)
            before, first = made._before, made
            made = first._added(word, self._numbers[word])
            made._before = before._added(word, self._numbers[word]) if before is not None else None
            made._switch = self._switch
            made._solve()
        return made

    def _simulate_years(self, years: int, shocks: dict) -> Result:
        if shocks:
            one = self._keyword(next(iter(shocks)))
            raise ValueError(f"In continuous time, a change that ends has its years in .change(), such as .change({one}={typed(self[next(iter(shocks))])}, lasts=10).table(years={years}).")
        return super()._simulate_years(years, shocks)

    def _letters_of(self, d: Drawing, *sources: str) -> list[str]:
        found = d.needs(*sources)
        return [i for i in d.now_numbers if i in found or i in SWITCH]

    def _drawn(self, year: int | None = None) -> Drawing:
        return Drawing(self, plan=self._plan(), year=year)

    def _end(self, d: Drawing, letter: str) -> dict:
        """A letter with a star in the end: after a change for some years, it is the one of before."""
        return d.now(letter, start=list(self._switch)) if "lasts" in d.now_numbers and self._switch else d.now(letter)

    def _panel(self, d: Drawing, y: str, panel: str, years: int, rest: str | None = None, room: float = 1.25) -> None:
        end = None if rest is None or rest not in d.names else self._end(d, rest)
        d.time([y], years, panel=panel, rest=end, room=room)
        for a in d.layout["annotations"]:
            if a.get("yref") == "y" + panel and not isinstance(a["text"], str):
                a["text"] = ""  # "steady state": the key names the dotted line once
            elif a.get("yref") == "y" + panel and a["text"] == "steady state":
                a["text"] = ""

    def _four(self, d: Drawing, panels: list[tuple[str, str, str, str | None]], years: int) -> None:
        """Four letters over the years. Each panel has a letter, a name, the words below it, and the letter of its steady state."""
        for (y, _, _, rest), panel in zip(panels, ("", "2", "3", "4"), strict=True):
            self._panel(d, y, panel, years, rest)
        for (y, *_), i in zip(panels, ("", "2", "3", "4"), strict=True):  # the panels have full names, and a phone has no room for both
            d.layout["yaxis" + i]["title"]["text"] = _short(d, y)
        solid = [i for i, t in enumerate(d.data) if t["line"]["color"] == BLUE and "dash" not in t["line"]] if not d.named else []
        d.four_panels(
            [(name, said) for _, name, said, _ in panels],
            [("line", THE_NAME if d.named else "now", BLUE), ("dash", self._before.place if d.named and self._before else "without the change", QUIET), ("dots", "steady state", INK)],
        )  # fmt: skip
        d.legend[0] |= {"show": True, "traces": solid} if solid else {"show": True}
        if not any(rest for *_, rest in panels):
            d.legend = d.legend[:2]

    def _dashed(self, d: Drawing) -> object:
        """What the dashed lines are: the ones of before, which also come back, or which stay for some years."""
        if "lasts" in self._switch_words():
            return words("dashed: before the change, and again from year ", d.now("lasts"))
        return words("dashed: until year ", d.now("begins")) if "begins" in self._switch_words() else "dashed: before the change"


class Announced(Timed):
    """A model without a slow way to a steady state, in which people know how long the numbers of today last.

    `later` names the letters that can change once more, and the letter for their second value: {"A": "A_2"}. The letter t is the year.
    """

    later: dict[str, str] = {}
    unseen = ("t",)  # the year needs no slider

    def _plan(self) -> dict:
        word = next((i for i in SWITCH if i in self._numbers), None)
        return {i: {"first": 0, "last": word, "rest": two} for i, two in self.later.items() if two in self._numbers} if word else {}

    def _switch_words(self) -> set[str]:
        return {i for i in SWITCH if i in self._numbers}

    def _settle(self) -> None:
        pass  # the equations hold the whole plan, so the numbers of today are right

    def _letters(self) -> list[str]:
        return [i for i in super()._letters() if i != "t"]

    def _letters_of(self, d: Drawing, *sources: str) -> list[str]:
        return [i for i in super()._letters_of(d, *sources) if i not in self.unseen]

    def change(self, *lines: str, name: str | None = None, lasts: int | None = None, begins: int | None = None, **new):
        if lasts is None and begins is None:
            return super().change(*lines, name=name, **new)
        if lasts is not None and begins is not None:
            raise ValueError("Write lasts= for a change that ends, or begins= for one that comes later, and not both.")
        if lines or not new:
            raise ValueError("lasts= and begins= belong to a change of numbers.")
        if self._switch_words():
            raise ValueError("This economy already has a change that ends or begins later. Start again from the first economy.")
        letters = self._own_names(new)
        if wrong := next((i for i in letters if i not in self.later), None):
            can = " and ".join(self._keyword(i) for i in self.later)
            raise ValueError(f"{self._keyword(wrong)} has no end and no later beginning here. In this model, lasts= and begins= work with {can}.")
        whole = self if self._as_taught() else self._library()
        if whole is None:
            raise ValueError(f"lasts= and begins= need the equations of the book. Start with pm.{self.function}(…), and then write .change(…, lasts=10).")
        word, years = ("lasts", lasts) if lasts is not None else ("begins", begins)
        numbers = {i: whole._numbers[i] for i in whole._numbers} | {two: whole._numbers[one] for one, two in self.later.items() if one in whole._numbers}
        first = type(self).make(self.name, **numbers, **{word: whole._number(word, years)}, t=0)
        first.place, first.years = self.place, self.years
        same_story(first, whole, (*self.later.values(), word, "t"))
        after = {(self.later[i] if word == "begins" else i): v for i, v in letters.items()}
        made = super(Timed, first).change(name=name, **{first.arguments.get(i, i): v for i, v in after.items()})
        made.name = name or f"{made.name}, {f'for {years} years' if word == 'lasts' else f'from year {years} on'}"
        return made


def _short(d: Drawing, letter: str) -> str:
    """The letter beside a small panel."""
    from pymacro103 import _equations as eq

    return d.model.shown[letter][1] if letter in d.model.shown else eq.write(eq.Name(letter), "html") if letter.isidentifier() else letter


def here_until(model: Timed) -> int:
    """The number of years after which nothing changes any more."""
    return int(max(model._numbers.get(i, 0) for i in SWITCH))
