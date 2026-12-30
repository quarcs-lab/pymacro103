"""One kind of model for the whole library: numbers, equations, and the commands that every model shares.

`pm.learn.solow` makes it from the lines of a student, and `pm.solow` writes the same lines alone. So both
groups of functions have the same commands, the same numbers, and the same graphs.
"""

from __future__ import annotations

import copy
import html
import inspect
import random
import re
from collections.abc import Callable
from fractions import Fraction

import numpy as np
import pandas as pd

from pymacro103 import _equations as eq
from pymacro103._draw import Drawing, diamond
from pymacro103._live import Engine, Graph, calc, if_positive, labels, said, words
from pymacro103._look import BLUE, GUESS, axis
from pymacro103._table import Table
from pymacro103._words import capital, clean, show, suggest, typed


class Result:
    """What a command gives back. A notebook shows it as a table.

    result.table()      the table, and .table("y", every=10) shows only some columns and rows
    result.plot()       the graph
    result.data         the numbers for pandas, with all decimals: result.data["y"]
    """

    def __init__(
        self,
        title: str,
        data: pd.DataFrame,
        draw: Callable | None = None,
        text: str = "",
        meaning: dict[str, str] | None = None,
        main: str | None = None,
        note: str = "",
    ):
        self.title, self.data, self.text, self._draw = title, data, text, draw
        self._more = {"meaning": meaning, "main": main, "note": note}

    def plot(self, *args, **options) -> Graph:
        """Draw the result as an interactive graph.

        islandia.simulate(years=50).plot("k")   one column of the table over the years. Without a letter: the main one
        islandia.simulate(s=[0.2, 0.4]).plot("y*")   the same for several values of one letter
        one.compare(two).plot()                 two economies in one graph
        one.compare(two, three).plot("y")       three economies or more: bars of one letter

        `steps`, `guide`, `sliders`, and names of graphs belong to the graphs of a model, such as
        islandia.change(s=0.6).plot(steps=True).
        """
        if self._draw is None:
            raise ValueError("This result has no graph. Use .table() to see its numbers.")
        try:
            inspect.signature(self._draw).bind(*args, **options)
        except TypeError:
            takes = inspect.signature(self._draw).parameters
            told = "Here, .plot() takes one letter of the table, such as .plot(\"y\")." if takes else "Here, .plot() takes nothing in its parentheses."  # fmt: skip
            raise ValueError(told + " Steps, sliders, and names of graphs belong to a model, such as pm.solow().change(s=0.6).plot(steps=True).") from None  # fmt: skip
        return self._draw(*args, **options)

    def __getattr__(self, word: str):
        if word.startswith("_"):
            raise AttributeError(word)
        raise no_such_command("result", word, ["plot", "table"], [])

    def table(self, *columns: str, every: int | None = None) -> Table:
        """The numbers as a table. A long table shows only some of its years.

        columns: only some of the letters, for example .table("k", "y"). Without letters, you get all of them.
        every: .table(every=10) shows every tenth year, and .table(every=1) shows all of them. Without it, a table of
            more than 12 rows chooses a step by itself, and says it below. It works for years and other rows that
            count, and does nothing in a table with one row for each letter.
        """
        data = self.data
        if columns:
            wanted = [eq.greek(i) for i in columns]
            here = list(data.index) if "meaning" in data else list(data.columns)
            for i in wanted:
                if i not in here:
                    raise ValueError(f"The table has no {i!r}.{suggest(i, here)} It has: {', '.join(here)}.")
            data = data.loc[wanted] if "meaning" in data else data[wanted]
        return Table(self.title, data, self.text, every=every, **self._more)

    def __repr__(self) -> str:
        return repr(self.table())

    def _repr_html_(self) -> str:
        return self.table()._repr_html_()


def whole_number(years: object, time: str = "year") -> int:
    """The number of years of a graph or a table."""
    good = isinstance(years, (int, float, np.integer, np.floating)) and years == years and 1 <= years <= 2000
    if not good or int(years) != years:
        raise ValueError(f"{time}s= needs a whole number from 1 to 2,000, such as {time}s=10, not {years!r}.")
    return int(years)


def no_such_command(kind: str, word: str, commands: list[str], letters: list[str]) -> AttributeError:
    """The answer to a mistyped command, such as .plott(). It is short when the library can guess the right word."""
    told = f"This {kind} has no {word!r}."
    if hint := suggest(word, [*commands, *letters]):
        return AttributeError(told + hint)
    told += f" Its commands are {', '.join(f'.{c}()' for c in commands)}."
    return AttributeError(told + (f" Its letters are {', '.join(letters)}." if letters else ""))


class Maths:
    """Equations that a notebook shows as in a book. `print()` shows them as you type them."""

    def __init__(self, rows: list[tuple[str, str, str]]):
        self.rows = rows  # as text, as LaTeX, and the meaning

    def __repr__(self) -> str:
        wide = max(len(row) for row, _, _ in self.rows)
        return "\n".join(f"{row:<{wide}}   # {meaning}" if meaning else row for row, _, meaning in self.rows)

    def _repr_latex_(self) -> str:
        rows = [
            latex.replace("=", "&=", 1) + (rf" && \text{{{_safe(meaning)}}}" if meaning else "")
            for _, latex, meaning in self.rows
        ]
        return r"$\displaystyle \begin{aligned}" + r" \\[4pt] ".join(rows) + r"\end{aligned}$"


def _safe(meaning: str) -> str:
    return re.sub(r"([%$#&_{}])", r"\\\1", meaning.replace("\\", ""))


class Code:
    """A Python program as text. It looks the same with and without `print()`."""

    def __init__(self, text: str):
        self.text = text

    def __repr__(self) -> str:
        return self.text


class Check:
    """The answer of `.check()`: a few words, and a graph of both equations when they differ."""

    def __init__(self, text: str, good: bool | None, graph: Graph | None = None):
        self.text, self.good, self._graph = text, good, graph

    def plot(self) -> Graph:
        if self._graph is None and self.good is False:
            raise ValueError("The library cannot draw both equations in one graph here. Compare the numbers of the check.")
        if self._graph is None:
            raise ValueError("The library found no other curve for your equations, so there is nothing to compare.")
        return self._graph

    def __repr__(self) -> str:
        return self.text

    def _repr_html_(self) -> str:
        rows = "".join(f"<p>{html.escape(row)}</p>" for row in self.text.splitlines())
        return rows + (self._graph._repr_html_() if self._graph else "")


COMMANDS = ["plot", "table", "predict", "change", "compare", "simulate", "steps", "equations", "check", "python", "sources"]


class Model:
    """An economy: some numbers, and the equations that follow from them.

    Each letter of the book is a number of the model, such as `islandia.y`.
    """

    meaning: dict[str, str] = {}  # the words for each letter, when the student writes none
    graphs: dict[str, str] = {}  # the names of the key graphs, and the function that draws each one
    axes: tuple[tuple[str, str], ...] = ()  # the usual graph for each letter: ("k", "y") draws y against k
    reach: dict[str, float | tuple[float, float]] = {}  # how far a slider goes: 3 times the start, or (0, 1)
    flipped: tuple[tuple[str, str], ...] = ()  # the pairs that economists draw with x on the vertical axis: ("R", "Y_tilde")
    speak = "level"  # "output per person rises from 2 to 2.45", or "times": "1.2 times the output per person"
    rows: list[str] = []  # the equations of the short form
    only_positive = False
    positive: tuple[str, ...] = ()  # these numbers have to be larger than zero
    parts: tuple[str, ...] = ()  # the numbers that are a part of a whole, so they stay between −1 and 1
    limits: dict[str, tuple] = {}  # the lowest and the highest value of a letter, and the reason
    whole: tuple[str, ...] = ()  # numbers without decimals, such as a number of years
    dates: tuple[str, ...] = ()  # numbers that are a year, so they are written as 2007 and not as 2,007
    switches: dict[str, tuple[str, str]] = {}  # letters that are 0 or 1, and the words for both
    waits: dict[str, str] = {}  # a slider that does nothing while another letter is zero
    worlds: tuple[str, ...] = ("world",)  # the graphs that show one country among many others
    keywords: tuple[str, ...] = ()  # the numbers that the short form also has
    symbols: dict[str, str] = {}  # how a slider and a sentence show a letter, when it is not the letter itself
    arguments: dict[str, str] = {}  # their names in the short form, when they differ
    also: dict[str, str] = {}  # other names that the short form accepts
    example = ""
    shown: dict[str, tuple[str, str]] = {}  # the notation of the book for a letter, as LaTeX and as HTML: a bar marks a parameter
    starts: dict[str, tuple[str, str]] = {}  # the same for the number of year 0: k_0
    path_graph = "path"  # the graph over the years, which also compares two economies
    hidden: tuple[str, ...] = ()
    columns: tuple[str, ...] = ()  # results that a table over the years always shows, also when they stand still
    main = ""  # the result that a table over the years marks, and that its graph draws
    shape = "curve"  # what the words call the graph of one letter against another one
    unit = ""  # stands after the name of an axis
    axis_names: dict = {}  # a short name for an axis, where the meaning of the letter is too long for the picture
    time = "year"
    years = 50  # how far a graph over time goes
    first_year = 0  # the number of the first year in a table
    needs = ""  # what has to be above zero, such as "ρ − n". Without it, the model has no answer
    no_steps = "This graph has no steps. Leave out steps=True, and move the sliders."
    no_guide = "This graph has no guide. Leave out guide=True, and move the sliders."
    guides: dict[str, str] = {}  # for each graph with a guide: what to write when the numbers do not fit its story
    when: int | str | None = None  # the usual moment of a prediction: a year, "steady state", or this year
    function = ""  # the name of its function in the library, for a model that takes true data
    book_for_real: dict[str, float] = {}  # the value of the book for a real country, where it is not the usual one of the function
    called = ""  # the name of its function, when only a model with a country has the graph "data", drawn by _draw_data
    true = None  # what a model with true data knows about its numbers: _facts.Told
    of_data: dict[str, float] = {}  # the numbers that come from the data, by letter
    of_data_all: dict[str, float] = {}  # and all numbers of that moment
    real_letters: tuple[str, ...] = ()  # the letters that country= can set
    no_path = "These numbers have no path to a steady state."  # why a graph of a model with a saddle path has no steps
    still: tuple[str, ...] = ()  # results that no year changes, so a table over the years leaves them out
    quiet: tuple[str, ...] = ()  # helpers that are not numbers of the economy, so the list of sources leaves them out
    _before: Model | None = None
    _note = ""
    _two = False  # True when two different economies stand in one graph
    _fast: Callable | None = None

    def __init__(self, text: str, name: str):
        _text_name(name)
        self.name = self.place = name
        self._read(text)

    # The numbers and the equations ----------------------------------------------------------

    def _read(self, text: str) -> None:
        self._lines = eq.read(text)
        self._numbers = {i: clean(v) for i, v in eq.numbers_of(self._lines).items()}
        # the words that a student types after # come first
        self.meaning = {x.name: x.meaning or type(self).meaning.get(x.name, "") for x in self._lines if x.name}
        self._numbers = {i: self._number(i, v) for i, v in self._numbers.items()}
        self._solve()

    def _needed(self) -> object:
        """What has to be above zero, as a tree, or None. Ramsey needs ρ − n > 0, or the sum of utility has no end."""
        names = {x.name for x in self._lines if x.name}
        if not self.needs or not eq.letters_in(tree := eq.Reader(eq.split(self.needs.translate(eq.TYPED), ""), names | set(self.needs.split()), "").whole()) <= names:
            return None
        return eq.plain(tree)

    def _solve(self) -> None:
        found, _ = eq.solve(self._lines, self._numbers, self._needed())
        self._values = {i: clean(found[i]) for i in self.meaning}

    @property
    def inputs(self) -> tuple[str, ...]:
        """The letters that you can change."""
        return tuple(self._numbers)

    def __getattr__(self, letter: str) -> float:
        # Python calls this only when it finds no other attribute with this name
        values = self.__dict__.get("_values", {})
        name = eq.greek(letter)
        if name not in values:
            name = type(self).also.get(name, name)
        if name in values:
            return values[name]
        if letter.startswith("_"):
            raise AttributeError(letter)
        raise no_such_command("model", letter, COMMANDS, [i for i in values if i not in self.hidden and i != "me"])

    def __getitem__(self, letter: str) -> float:
        """islandia["y"] is the same as islandia.y. It also works for a name such as "past π"."""
        return getattr(self, letter)

    def _letters(self) -> list[str]:
        return [i for i in self.meaning if i not in self.hidden]

    def _as_taught(self) -> bool:
        """True when the model has the equations of its class, now and before, so that ready explanations are true for it."""

        def found(lines: list) -> set[tuple[str, str]]:
            return {(x.name, eq.text(x.right)) for x in lines if x.name and x.right is not None and not x.is_number}

        try:
            taught = found(eq.read("\n".join([*(f"{i} = 1" for i in self._numbers if not any(row.startswith(f"{i} =") for row in self.rows)), *self.rows])))
        except (eq.EquationError, AttributeError):  # the student has other letters
            return False
        return all(found(m._lines) == taught for m in (self, self._before) if m is not None)

    def _text(self) -> str:
        """The model as a student types it, with the numbers of now."""
        first = eq.numbers_of(self._lines)
        rows = []
        for x in self._lines:
            # a number that did not change stays as the student typed it, such as 1/3
            same = x.name not in self._numbers or clean(first[x.name]) == self._numbers[x.name]
            row = eq.text(x) if same else f"{x.name} = {typed(self._numbers[x.name])}"
            meaning = x.meaning or self.meaning.get(x.name or "", "")
            rows.append(row + (f"   # {meaning}" if meaning else ""))
        return "\n".join(rows)

    def share_limit(self, letter: str) -> float | None:
        """A typed letter such as `share` is a part of a whole, so it stays between 0 and 1. When the model has no
        answer at 1, as in 1 / (1 - share), it stops a little earlier."""
        if type(self) is not Model or letter.split(" ")[0] != "share":
            return None
        start = (self._before or self)._numbers.get(letter)
        if start is None or not 0 <= start < 1:  # 60 is a share in percent
            return None
        try:
            found = eq.solve(self._lines, self._numbers | {letter: 1.0})[0]
        except (ValueError, ZeroDivisionError):
            return 0.95
        return 1.0 if all(abs(v) < 1e9 for v in found.values()) else 0.95

    def _number(self, letter: str, value: object) -> float:
        """Accept only a number, and explain the problem in plain words."""
        what = f"{letter} ({self.meaning[letter]})" if self.meaning.get(letter) else letter
        if isinstance(value, str):
            raise ValueError(f"{what} has to be a number without quotation marks, such as {letter}=2.")
        try:
            number = float(value)  # type: ignore[arg-type]
        except (TypeError, ValueError):
            raise ValueError(f"{what} has to be a number, not {value!r}.") from None
        if not abs(number) < float("inf"):
            raise ValueError(f"{what} has to be a normal number, not {number}.")
        if (self.only_positive or letter in getattr(self, "positive", ())) and number <= 0:
            raise ValueError(f"{what} has to be larger than zero, not {show(number)}.")
        if letter in self.parts and not abs(number) < 1:
            raise ValueError(
                f"{what} is a part of a whole. For {show(number)} percent, write {letter}={show(number / 100)}."
            )
        limit = getattr(self, "share_limit", lambda _: None)(letter) if getattr(self, "_lines", None) else None
        if limit and not 0 <= number <= limit:
            why = "" if limit == 1 else " Close to 1, this model has no answer any more."
            raise ValueError(f"{what} is a part of a whole, so it goes from 0 to {show(limit)}.{why}")
        if letter in self.switches and number not in (0, 1):
            raise ValueError(f"{what} is a switch, so it is True or False.")
        if letter in getattr(self, "whole", ()) and not number.is_integer():
            raise ValueError(f"{what} has to be a whole number, not {show(number)}.")
        if letter in self.limits:
            low, high, why = self.limits[letter]
            if (low is not None and number < low) or (high is not None and number > high):
                raise ValueError(f"{what} cannot be {show(number)}. {why}")
        return clean(number)

    # See the model -----------------------------------------------------------------------------

    def solve(self) -> Result:
        """Every number of the model, with its letter and its meaning. After a change, also the start."""
        letters, before, note = self._letters(), self._before, ""
        table = pd.DataFrame({"meaning": [self.meaning.get(i, "") for i in letters]}, index=pd.Index(letters))
        text = self._note
        if before is None or set(letters) - set(before._letters()):
            (own,), note = self._shown([self])
            table["value"] = [own[i] for i in letters]
        else:
            (start, now), note = self._shown([before, self])
            table["start"], table["now"] = [start[i] for i in letters], [now[i] for i in letters]
            text = self._main_sentence() or self._sentence()
        return Result(self.name, table, self.plot, text, note="" if note and note in (text or "") else note)

    def _shown(self, models: list) -> tuple[list, str]:
        """The numbers of several economies in one table, and a note about them."""
        return models, ""

    def _same_stocks(self, *letters: str) -> str:
        """A note for numbers of one year in which the capital stock stays as it is, in a model where it changes over the years."""
        return ""

    def _main_sentence(self) -> str:
        """A model with time, or with rates in percent, says what the change means, as its main graph does."""
        if not self.graphs or (self.speak != "level" and not eq.moves(self._lines)):
            return ""
        try:
            return self.plot().text
        except ValueError:  # an equation of the student that the graph cannot draw
            return ""

    def _sentence(self) -> str:
        """The change in words: with s = 0.6 instead of 0.4, output per person in the steady state rises from 2 to 2.45."""
        d = Drawing(self)
        results = [i for i in self._values if i not in self._numbers]
        if not self.keywords:
            results.reverse()  # the own model of a student ends with the result that it is about
        main = next((y for _, y in self.axes if y in results), None) or next(iter(results), None)
        if main is None or d.other:
            return ""
        return Graph(d.engine, None, d.state, _only_story(d.story([d.outcome(main)], list(self._numbers), "", []))).text

    def table(self, *letters: str, years: int | None = None, every: int | None = None, **values) -> Table:
        """The numbers of the model as a table. The graph is `.plot()`.

        islandia.table()                    every number, with its letter and its meaning
        islandia.table(s=[0.2, 0.4, 0.6])   three experiments, one in each row
        islandia.table(years=50)            fifty years, for a model with time
        islandia.table("y", years=50, every=10)     only output, and only every tenth year
        islandia.table(years=9, s={1: 0.6})         a temporary shock: s is 0.6 in year 1 only
        islandia.change(s=0.6).table()              before and after, side by side

        letters: only some of the letters. Without them, you get all.
        years: how many periods of the model. These are months in the bathtub model, which also takes months=24, and
            quarters in the DSGE model, which also takes quarters=40.
        every: every=10 shows every tenth year, and every=1 all of them. Without it, a long table chooses a step.
        values: one letter with several values in square brackets, or, with years, the years of a shock.
        """
        result = self.solve() if years is None and not values else self.simulate(years, **values)
        return result.table(*letters, every=every)

    def equations(self) -> Maths:
        """The equations of the model, as in a book."""
        return Maths(
            [
                (self._typed_line(x), eq.write(x, "latex", None, self._notation(x)), self._line_meaning(x))
                for x in eq.read(self._text())
            ]
        )

    def _notation(self, x: eq.Line) -> dict[str, tuple[str, str]]:
        """How the book writes the letters of this line. The number of a stock is its start: k_0."""
        return self.shown | self.starts if x.is_number else self.shown

    def _line_meaning(self, x: eq.Line) -> str:
        """The words for a line. The number of a stock is only its start."""
        words_ = x.meaning or self.meaning.get(x.name or "", "")
        first = x.is_number and x.name in self.starts and words_ and f"{self.time} 0" not in words_
        return f"{words_} in {self.time} 0" if first else words_

    def _typed_line(self, x: eq.Line) -> str:
        """A line as a student types it. The start of a stock has its own name: k0 = 8."""
        text = eq.text(x)
        return text.replace(f"{x.name} =", f"{self._keyword(x.name)} =", 1) if x.is_number and x.name in self.arguments else text

    def steps(self) -> Maths:
        """Each equation, then the same equation with its numbers, then the result."""
        lines = eq.read(self._text())
        values, order = eq.solve(lines, eq.numbers_of(lines), self._needed())
        said_as = {name: show(clean(value)).replace(",", "") for name, value in values.items()}
        rows = []
        for x in (x for group in order for x in group if not x.is_open):
            answer = said_as[x.name] if x.name else ""
            both = []
            for style in ("text", "latex"):
                middle = (
                    eq.write(x.right, style, said_as, self.shown)
                    if x.name
                    else f"{eq.write(x.left, style, said_as, self.shown)} = {eq.write(x.right, style, said_as, self.shown)}"
                )
                if style == "text":
                    middle, answer = middle.replace("-", "−"), answer.replace("-", "−")
                both.append(
                    f"{eq.write(x, style, None, self.shown)} = {middle} = {answer}"
                    if x.name
                    else f"{eq.write(x, style, None, self.shown)}:  {middle}"
                )
            rows.append((both[0], both[1], x.meaning or self.meaning.get(x.name or "", "")))
        for x in lines:
            if x.is_open:
                rows.append(
                    (f"{x.name} = {said_as[x.name]}", f"{eq.write(x.left, 'latex', None, self.shown)} = {said_as[x.name]}", x.meaning)
                )
        return Maths(rows)

    def python(self, years: int | None = None, **months) -> Code:
        """The Python program that does the same calculation, without this library.

        years: the final year, as in simulate(years=5). It counts the periods of the model, so it is a month or a quarter in some models.
        The final stocks and outputs all belong to that period. Simultaneous equations need SciPy as well as NumPy;
        both are available in Google Colab. The program checks that the equations were solved successfully.
        """
        years = self._how_long(years, months)
        if months:
            raise TypeError(f"python() needs only the number of {self.time}s, such as python({self.time}s=50).")
        years = 50 if years is None else whole_number(years, self.time)
        lines = eq.read(self._text())
        numbers = eq.numbers_of(lines)
        plan = {i: p | {"rest": numbers.get(p.get("rest"), p.get("rest"))} for i, p in self._plan().items()}
        return Code(eq.python(lines, numbers, typed, years, plan, self.time, self.first_year))

    # Try something --------------------------------------------------------------------------------

    def change(self, *lines: str, name: str | None = None, **new: float):
        """A copy of the economy with other numbers or another equation. The first economy stays as it is.

        islandia.change(s=0.6)                a number
        islandia.change("s = 0.6")            the same, as you write it
        islandia.change("y = A k^(1/2)")      another equation
        """
        if not lines and not new and name is None:
            raise ValueError(f"Say what changes, for example .change({next(iter(self.inputs), 'A')}=3).")
        other = copy.copy(self)
        other._before, other._note = self, ""
        changed = []
        if lines:
            rows = self._text().splitlines()
            for line in lines:
                self._replace(rows, line)
                changed += [part.strip() for part in line.partition("#")[0].split(",")]
            other._read("\n".join(rows))
        new = self._own_names(new)
        for letter in new:
            if letter not in other._numbers:
                raise ValueError(
                    f"This model has no number {letter!r} to change.{suggest(letter, self._keyword_names())} "
                    f"You can change: {self._keywords_said()}."
                )
        if new:
            other._numbers = other._numbers | {i: other._number(i, v) for i, v in new.items()}
            other._solve()
            changed += [f"{i} = {str(v) if i in self.dates else show(v)}" for i, v in new.items()]
        if other._numbers.keys() != self._numbers.keys():  # an equation became a number, or a number an equation
            first = copy.copy(other)  # so the graph starts after this step, and shows what the other numbers do
            first._numbers = {i: self._numbers.get(i, v) for i, v in other._numbers.items()}
            if first._numbers != other._numbers:
                first._before, first.name = self, self.name
                try:
                    first._solve()
                    other._before = first
                except ValueError:  # the new line has no answer with the old numbers
                    pass
        if name is not None:
            _text_name(name)
        other.name = name or (f"{self.place}, " + ", ".join(changed))
        other.place = name or self.place
        return other

    def _own_names(self, numbers: dict[str, object]) -> dict[str, object]:
        """The short form writes inflation and years, and the model writes π and years of a."""
        short = {word: letter for letter, word in self.arguments.items() if letter in self._numbers}
        short |= {word: letter for word, letter in self.also.items() if letter in self._numbers}
        short |= {letter.replace(" ", "_"): letter for letter in (*self._values, *self._numbers) if " " in letter}
        return {short.get(i, short.get(eq.greek(i), eq.greek(i))): v for i, v in numbers.items()}

    def _symbol(self, letter: str) -> str:
        """A letter as the sliders and the sentences show it: ρ, k₀, or the words capital share. Only code has the argument discount_rate."""
        return self.symbols.get(letter, letter if letter.isascii() is False or len(letter) == 1 else self._keyword(letter))

    def _keyword(self, letter: str) -> str:
        """What a student types before the equal sign: foreign for foreign i, and years for years of a."""
        return self.arguments.get(letter, letter.replace(" ", "_"))

    def _keyword_names(self) -> list[str]:
        return [self._keyword(i) for i in self.inputs]

    def _keywords_said(self) -> str:
        """a, b, and foreign (for foreign i)"""
        return ", ".join(k if k == i else f"{k} (for {i})" for i, k in zip(self.inputs, self._keyword_names()))

    def _replace(self, rows: list[str], line: object) -> None:
        if not isinstance(line, str) or "=" not in line:
            raise ValueError('Write the change as a line, such as "k = 64", or with a letter, such as k=64.')
        for part in re.split(r"[,;](?=[^=,;]*=)", line.partition("#")[0]):
            side = " ".join(eq.greek(w) for w in part.partition("=")[0].split())
            if side in self.also and side not in self._values and self.also[side] in self._values:
                side = self.also[side]
                part = f"{side} = {part.partition('=')[2]}"
            here = [i for i, x in enumerate(self._lines) if x.name == side]
            if not here:
                raise ValueError(f"The model has no line for {side}. It has lines for: {', '.join(self.meaning)}.")
            meaning = line.partition("#")[2].strip() or self.meaning[side]
            rows[here[0]] = f"{part.strip()}   # {meaning}" if meaning else part.strip()

    def predict(self, *lines: str, after: int | str | None = None, **numbers: float | str) -> Graph:
        """Say first what you expect, and then see what the model finds.

        islandia.predict(s=0.6, y=2.4)            with s = 0.6, I expect this output per person
        islandia.predict(s=0.6, y="up")           only a direction: "up", "down", or "same"
        islandia.predict("s = 0.6", "k* = up")    a letter with a star needs quotation marks. Without the star, k is capital of one year
        islandia.predict("s = 0.6", "y = 2.4")    the same, as you write it
        islandia.predict(s=0.6, y=2.3, after=20)  in a model with time: after 20 years
        islandia.predict(s=0.6, y=2.4, after="steady state")   or in the steady state

        "up", "down", and "same" compare the economy with the change and without it, in the same year. Output can rise
        over the years and still be lower than without the change. A prediction without any change compares with this year.
        A star can be left out when the model has only the letter with a star: L="down" in labor_market means L*.
        """
        for line in lines:
            found = re.fullmatch(
                r"\s*(.+?)\s*(?:=|\bgoes\b|\bstays\b)\s*(.+?)\s*", line if isinstance(line, str) else ""
            )
            if not found:
                raise ValueError(
                    'Write a prediction as a line with =, for example .predict("k = 64", "y = 32") or .predict("k = 64", "y = up").'
                )
            numbers[found[1]] = _guess(found[2])
        for i in ("year", "when", "month", "at", "in"):
            if i in numbers and i not in self._values:
                raise ValueError(f"Write the moment of a prediction with after=, for example after={show(numbers[i])}.")
        if after is None and self.time + "s" in numbers and self.time + "s" not in self.arguments.values():
            after = numbers.pop(self.time + "s")
        numbers = self._with_stars(self._own_names(numbers))
        guess = {i: v for i, v in numbers.items() if i not in self._changeable()}
        if not guess:  # u and debt are numbers of the start and also results, so the last one is the prediction
            stocks = [i for i in numbers if i in eq.moves(self._lines)]
            guess = {stocks[-1]: numbers[stocks[-1]]} if stocks else {}
        new = {i: v for i, v in numbers.items() if i not in guess}
        wrong = [i for i in guess if i not in self._values]
        if wrong:
            raise ValueError(f"This model has no {wrong[0]!r}. It has: {', '.join(self._letters())}.")
        if len(guess) != 1:
            result = next((y for _, y in self.axes if y in self._values and y not in self._numbers), "y")
            first = self._keyword(next(iter(self.inputs), "A"))
            if result.isidentifier() and first.isidentifier():
                example = f'.predict({first}=3, {result}=10) or .predict({first}=3, {result}="up")'
            else:  # K* is not a name in Python
                example = f'.predict("{first} = 3", "{result} = 10") or .predict("{first} = 3", "{result} = up")'
            raise ValueError(f"Say what changes and one result that you expect, for example {example}.")
        y, value = next(iter(guess.items()))
        if isinstance(value, str) and value.lower() in DIRECTIONS:
            value = DIRECTIONS[value.lower()]
        elif isinstance(value, str):
            raise ValueError(f'Predict {y} with a number, or with one of the words "up", "down", and "same".')
        else:
            value = Model._number(_Free(self.meaning), y, value)
        then = self.change(**new) if new else self
        year, when_words = then._moment(y, after)
        d = Drawing(then, plan=then._plan()) if year is not None else then._drawing(then._across(y, list(new)), y)
        same_always = after is not None and after != 0 and year is None and eq.moves(self._lines)
        always = f" {y} has the same value in every {self.time}, so it needs no {self.time}." if same_always else ""
        first = words(_verdict(d, y, value, year, when_words, then._before is not None), then._doubt(d, y, year), always)
        number = None if isinstance(value, str) else value
        special = then._predicted(y, number, first)
        if special is not None:
            return special
        if year is None:
            x = then._across(y, list(new))
            return d.curve(x, y, guess=number, first=first, flip=(x, y) in self.flipped)
        last = then.years if year > 1000 else max(year, min(then.years, 2 * year if year > 1 else then.years))
        graph = d.path(y, last, self.time, first=first, still="", also=[number] if number is not None else [])
        graph._picture.story |= {"outcomes": [], "notes": []}
        if then.first_year:
            d.layout["xaxis"]["title"]["text"] = f"{then.time.capitalize()}s after {then.time} {then.first_year}"
        if number is not None:
            d.dot(min(year, last), number, "your prediction", "bottom left" if year > last / 3 else "bottom right", GUESS, f"your prediction<br>{y} = {show(number)}", symbol="diamond")  # fmt: skip
        return graph

    def _with_stars(self, numbers: dict[str, object]) -> dict[str, object]:
        """L="down" means L* when the model has no L that a student can predict."""

        def star(i: str, v: object) -> str:
            word = isinstance(v, str) and v.lower() in DIRECTIONS
            free = i not in self._values or (word and i in self.inputs and i not in eq.moves(self._lines))
            return f"{i}*" if free and f"{i}*" in self._values else i

        return {star(i, v): v for i, v in numbers.items()}

    def _stands_still(self, y: str) -> bool:
        """True for a value that is the same in every year, such as the steady state of capital. P* and A* grow over the years."""
        for m in (self, self._before or self):
            path = Engine(m._lines, m._numbers, m._plan(), m._needed()).path(m._numbers, 10)
            if max(p[y] for p in path) - min(p[y] for p in path) > 1e-9 * max(1, abs(path[0][y])):
                return False
        return True

    def _moment(self, y: str, after: int | str | None) -> tuple[int | None, str]:
        """The year of a prediction, and its words. In a model with time, y can be low this year and high in the steady state."""
        stocks = eq.moves(self._lines)
        if not stocks:
            if after is not None:
                raise ValueError("This model has no time, so a prediction needs no year.")
            return None, ""
        when_ = self.when if after is None else after
        if y.endswith("*"):
            if isinstance(after, str) and after != "steady state":
                raise ValueError(f'Write after=20 for 20 {self.time}s, or after="steady state".')
            before = self._before or self
            if self._stands_still(y) or (after is None and abs(self[y] - before[y]) > 1e-9 * max(1, abs(before[y]))):
                return None, ""  # with a change of this year, such as L* after a fall of productivity, the first answer is the one of this year
        if when_ is None or when_ == 0:
            return None, f" this {self.time}"
        if isinstance(when_, str):
            if when_ != "steady state":
                raise ValueError(f'Write after=20 for 20 {self.time}s, or after="steady state".')
            path = Engine(self._lines, self._numbers, self._plan(), self._needed()).path(self._numbers, LONG)
            a, b = path[LONG - 200][y], path[LONG][y]
            if not abs(b - a) <= 1e-4 * max(1, abs(b)):
                raise ValueError(f"{y} has no steady state in this model. Say a {self.time}, for example after=20.")
            return LONG, " in the steady state"
        if int(when_) != when_ or not 0 < when_ <= 1000:
            raise ValueError(f"after= needs a number of {self.time}s, such as after=20.")
        when_ = int(when_)
        if self.first_year:
            return when_ - self.first_year, f" in {self.time} {when_}"
        return when_, f" in {self.time} 1" if when_ == 1 else f" after {when_} {self.time}s"

    def _doubt(self, d: Drawing, y: str, year: int | None) -> object:
        """Words after a prediction when the answer of the model cannot be true."""
        return ""

    def _predicted(self, y: str, guess: float | None, first: object) -> Graph | None:
        """A model can show a prediction in its own main graph."""
        return None

    def _changeable(self) -> tuple[str, ...]:
        return self.inputs

    def _need(self, graph: str, *letters: str) -> None:
        """A student can leave out a line. Then a graph that needs it says so."""
        for i in letters:
            if i not in self._values:
                row = next((r for r in self.rows if r.startswith(i + " =")), i)
                raise ValueError(f"The graph {graph!r} needs one more line in your model, such as  {row}")

    def _own(self, graph: Graph, first: object, x: object, y: object, letter: str, guess: float | None) -> Graph:
        """A prediction inside the main graph of the model."""
        graph._picture.story |= {"first": first, "still": "", "tell": [], "notes": []}
        if guess is not None:
            graph._picture.data.append(diamond(x, y, letter, guess) | {"textposition": "middle left"})
        return graph

    def _drawing(self, x: str, y: str, **more) -> Drawing:
        return Drawing(self, **more)

    def _across(self, y: str, changed: list[str]) -> str:
        """The letter on the horizontal axis of a graph of y."""
        d = Drawing(self)
        needs = d.needs(y)
        usual = [a for a, b in self.axes if b == y and a in needs]
        for x in (*[i for i in changed if i in usual], *usual, *[i for i in changed if i in needs], *needs):
            return x
        raise ValueError(f"No number of the model moves {y}.")

    def plot(
        self,
        graph: str | None = None,
        x: str | None = None,
        y: str | list[str] | None = None,
        sliders: list[str] | None = None,
        country: str | list[str] | None = None,
        guide: bool = False,
        steps: bool = False,
    ) -> Graph:
        """An interactive graph with a slider for each number of the model. Move them and watch.

        graph: the name of a key graph of the model. Without a name, you get the main one.
        x and y: your own graph, for example plot(x="k", y="y"). x is a number that you can move. y can also be an
            expression such as "s y", or several of them in square brackets. Leave out the name of a graph then.
        sliders: only some of the sliders, for example sliders=["A"], or sliders=[] for a graph without any.
        country: the country to follow in a graph with real data, for example plot("data", country="Bolivia").
        steps: True opens the graph with the button Step by step pressed. One change is told in small steps: which line
            shifts, how the economy moves along the other one, and where the new equilibrium is. Without it, the
            graph opens as usual, and a student can press the button. Graphs without steps refuse it.
        guide: True asks a question first, and then opens four linked graphs one after the other, in a model that has them.
        """
        if country is None and self.true is not None and isinstance(graph, str):
            country = self._own_country(graph.replace("_", " "))
        if graph is not None and (x is not None or y is not None):
            raise ValueError(f'A graph with a name has its own axes. Write .plot("{graph}"), or your own graph such as .plot(x="k", y="y"), and not both.')  # fmt: skip
        if country is not None:
            graph = graph.replace("_", " ") if isinstance(graph, str) else graph
            own = [i for i in self.worlds if i in self.graphs and "country" in inspect.signature(getattr(self, self.graphs[i])).parameters]
            if graph == "data" and self.called:
                return self._elsewhere(country).plot(graph, sliders=sliders, guide=guide, steps=steps)
            if graph not in own:
                raise ValueError(
                    f"Here, only these graphs name a country: {', '.join(own)}."
                    if own
                    else 'Only a graph with real data names a country, such as pm.solow().plot("convergence", country="Bolivia").'
                )
            made = getattr(self, self.graphs[graph])(country)
        else:
            made = self._plot(graph, x, y)
        if guide:
            if made._picture.guide is None:
                raise ValueError(self.guides.get(graph, self.no_guide))
            made._picture.guided = True
        if steps:
            if not made.has_steps:
                raise ValueError(self.no_steps)
            made._picture.stepped = True
        if sliders is not None:
            wanted = list(self._own_names(dict.fromkeys([sliders] if isinstance(sliders, str) else sliders)))
            can = {s["letter"]: s.get("shown", s["letter"]) for s in made._picture.sliders}
            for i in wanted:
                if i not in can:
                    raise ValueError(f"This graph has no slider for {self._keyword(i)!r}. It can have: {', '.join(can.values())}.")
            made._picture.sliders = [s for s in made._picture.sliders if s["letter"] in wanted]
        return made

    def _own_country(self, graph: str) -> str | None:
        """An economy with true data stands in the graphs of many countries too, when they have it."""
        if graph == "data" or graph not in self.worlds or graph not in self.graphs or "country" not in inspect.signature(getattr(self, self.graphs[graph])).parameters:
            return None
        try:
            getattr(self, self.graphs[graph])(self.true.country)
        except ValueError:  # this graph has another group of countries
            return None
        return self.true.country

    def _elsewhere(self, country: str) -> Model:
        """The same function with another country, over the same years."""
        import pymacro103

        real, function = self.true.real if self.true is not None else None, getattr(pymacro103, self.called)
        takes = inspect.signature(function).parameters
        same = {} if real is None else {"start": real.start, "end": real.end, "year": getattr(real, "chosen", None), "partner": getattr(real, "chosen", None)}
        same |= {self.arguments.get(i, i): v for i, v in self._typed_numbers().items()}
        return function(country=country, **{i: v for i, v in same.items() if v is not None and i in takes})

    def _typed_numbers(self) -> dict[str, float]:
        """The numbers of the student that the data do not set: another country keeps them."""
        from pymacro103._facts import YOURS, same

        if self.true is not None:
            at, derived = self.of_data_all, self.true.derived
            return {i: v for i, v in self._numbers.items() if i not in self.true.facts and i in at and (derived.get(i) == YOURS or not same(v, at[i]))}
        import pymacro103

        usual = {i: p.default for i, p in inspect.signature(getattr(pymacro103, self.function or self.called)).parameters.items()}
        book = {i: usual.get(self.arguments.get(i, i)) for i in self._numbers if i not in self.real_letters}
        return {i: self._numbers[i] for i, v in book.items() if isinstance(v, (int, float)) and not same(self._numbers[i], float(v))}

    def sources(self) -> Table:
        """Where each number comes from: the data with their years, the value of the book, or your own number.

        pm.solow(country="Bolivia").sources()
        """
        from pymacro103._facts import table_of_sources

        return table_of_sources(self)

    def _plot(self, graph: str | None, x: str | None, y: str | list[str] | None) -> Graph:
        if graph == "data" and self.called and graph not in self.graphs:
            raise ValueError(f'This graph needs a real country, for example pm.{self.called}(country="Japan").plot("data").')
        if graph is not None and graph not in self.graphs:
            known = f" You can draw: {', '.join(self.graphs)}." if self.graphs else ' Try .plot(x="k", y="y").'
            raise ValueError(f"There is no graph {graph!r}.{suggest(graph, self.graphs)}{known}")
        if x is None and y is None and self.graphs:
            try:
                return self._key_graph(graph)
            except eq.EquationError:  # the student typed only a part of the model, so its graph shows that part
                if graph is not None or not (pair := self._typed_pair()):
                    raise
                return Drawing(self).curve(*pair)
        if (
            x is None
            and y is None
            and not any(b in self._values for _, b in self.axes)
            and (pair := self._typed_pair())
        ):
            return Drawing(self).curve(*pair)
        if y is None:
            y = next((b for a, b in self.axes if b in self._values and (x is None or a == x)), None)
        if y is None or (not isinstance(y, str) and not len(y)):
            raise ValueError('Say what stands on each axis, for example .plot(x="k", y="y").')
        single = isinstance(y, str) and eq.greek(y) in self._values
        if x is None:
            if not single:
                raise ValueError('Say what stands on the horizontal axis, for example .plot(x="k", y=["s y", "d k"]).')
            x = self._across(eq.greek(y), [])
        x = next(iter(self._own_names({x: 0})))
        if x not in self._numbers and x in getattr(self, "optional", {}):
            word = "_".join(eq.LATIN.get(i, i) for i in self._keyword(x).split("_"))
            raise ValueError(f"This economy has no number for {word}. Give it one first, in the parentheses of the function, such as {word}=0.25.")
        if x not in self._numbers:
            raise ValueError(
                f"The horizontal axis needs one of your numbers: {', '.join(self._numbers)}. {x!r} is not one of them."
            )
        d = self._drawing(x, eq.greek(y) if single else "")
        if single:
            return d.curve(x, eq.greek(y), flip=(x, eq.greek(y)) in self.flipped)
        return d.curves(x, [y] if isinstance(y, str) else list(y))

    def _typed_pair(self) -> tuple[str, str] | None:
        """A number and a result that depends on it, for a model that has only some of its usual lines."""
        for x, y in self.axes:
            if x in self._numbers and y in self._values and y not in self._numbers:
                return x, y
        results = [i for i in self._letters() if i not in self._numbers]
        needs = Drawing(self).needs(results[-1]) if results else []
        return (needs[0], results[-1]) if needs else None

    def _key_graph(self, graph: str | None) -> Graph:
        """The named graph, or the main one. After a change, it is the first one that has a slider for it."""
        made = getattr(self, self.graphs[graph or next(iter(self.graphs))])()
        changed = made._scene.moved("any") if graph is None and self._before is not None else []
        if changed and not set(changed) <= {s["letter"] for s in made._picture.sliders if not s.get("extra")}:
            for name in list(self.graphs)[1:]:
                try:
                    other = getattr(self, self.graphs[name])()
                except ValueError:  # this graph needs a line that the student did not type
                    continue
                if set(changed) <= {s["letter"] for s in other._picture.sliders if not s.get("extra")}:
                    return other
        return made

    def simulate(self, years: int | None = None, **values) -> Result:
        """Many values of one letter, or many years.

        islandia.simulate(s=[0.2, 0.4, 0.6])    three experiments
        islandia.simulate(years=50)             fifty years, for a model with time
        islandia.simulate(years=9, s={1: 0.6})  a temporary shock: s is 0.6 in year 1 only

        years: the number of periods of the model. The bathtub model counts months, so years=6 is the same as months=6,
            and the DSGE model counts quarters.
        """
        years = self._how_long(years, values)
        values = self._own_names(values)
        if years is not None:
            return self._simulate_years(whole_number(years, self.time), values)
        if len(values) != 1:
            raise ValueError(
                f"Choose one letter and its values, for example .simulate({self._keyword(self.inputs[0])}=[1, 2, 3])."
            )
        letter, chosen = next(iter(values.items()))
        if letter not in self.inputs and letter not in self._values:
            raise ValueError(f"You can give values to {self._keywords_said()}, and not to {letter!r}.{suggest(letter, [*self.inputs, 'years'])}")
        if isinstance(chosen, (int, float, str, dict)):
            raise ValueError(f"Write the values in square brackets, for example {self._keyword(letter)}=[1, 2, 3].")
        chosen = [float(v) for v in chosen]
        models = [self.change(**{letter: v}) for v in chosen]
        rows = [m._values for m in models]  # the points of the curve below
        differ = len(set(chosen)) > 1  # with one value, the table shows every result
        letters = [i for i in self._letters() if i != letter and (len({row[i] for row in rows}) > 1 if differ else i not in self._numbers)]
        if not letters:
            raise ValueError(f"{letter} changes nothing here: every result is the same for all of these values." + self._idle(letter))
        table = pd.DataFrame({i: [row[i] for row in rows] for i in letters}, index=pd.Index(chosen, name=letter))

        def draw(y: str | None = None) -> Graph:
            """Draw one letter of the table."""
            y = self._column(table, y)
            before = copy.copy(self)
            before._before = None
            made = before._drawing(letter, y).curve(letter, y, values=chosen, flip=(letter, y) in self.flipped)
            made._picture.source = f"{made._picture.source} {self._same_stocks(y)}".strip()
            return made

        return Result(
            f"{self.place}, with several values of {letter}", table, draw, "", self.meaning, self._usual(table),
            note=self._same_stocks(*letters),
        )  # fmt: skip

    def _idle(self, letter: str) -> str:
        """Which other number makes this one count: b does nothing in the IS curve while R is equal to r_bar."""
        for other in self.inputs:
            if other == letter:
                continue
            try:
                one, two = (self.change(**{other: self[other] * 1.3 + 0.1, letter: self[letter] * f + 0.01 * (f - 1)}) for f in (1, 1.2))
            except (ValueError, ZeroDivisionError, OverflowError):
                continue
            if any(abs(one._values[i] - two._values[i]) > 1e-9 * max(1, abs(one._values[i])) for i in self._letters() if i not in self._numbers):
                return f" It counts when another number is different. Change {self._keyword(other)} first."
        return " In a model with time, it can still count in later years." if eq.moves(self._lines) else ""

    def _how_long(self, years: int | None, more: dict) -> int | None:
        """The number of periods: years, months, or quarters. The word years works in every model, and it means its periods."""
        for unit in ("months", "quarters", "years"):
            if unit in more and unit not in self._values:
                if unit != self.time + "s":
                    raise ValueError(f"This model counts {self.time}s, so write {self.time}s={show(more[unit])}.")
                if years is not None:
                    raise ValueError(f"Write {self.time}s or years, and not both.")
                years = more.pop(unit)
        return years

    def _usual(self, table: pd.DataFrame) -> str | None:
        """The most important column of a table."""
        if self.main in table:
            return self.main
        return next((b for _, b in self.axes if b in table), table.columns[-1] if len(table.columns) else None)

    def _column(self, table: pd.DataFrame, y: str | None) -> str:
        y = eq.greek(y) if y else self._usual(table)
        if y not in table:
            raise ValueError(f"The table has no {y!r}. You can draw: {', '.join(table.columns)}.")
        return y

    def _plan(self) -> dict:
        """Shocks that the model puts into some years by itself."""
        return {}

    def _simulate_years(self, years: int, shocks: dict[str, dict[int, float]]) -> Result:
        """Year 0 is the economy as it is. A shock such as e={1: 2} lasts only in the years that it names."""
        if not eq.moves(self._lines):
            raise ValueError(
                "This model has no time. Add an equation such as Δk = s y − d k, or use the values of one letter, "
                f"for example .simulate({self._keyword(self.inputs[0])}=[1, 2, 3])."
            )
        plan = self._plan()
        for letter, when_and_how in shocks.items():
            if isinstance(when_and_how, (list, tuple)):
                when_and_how = dict(enumerate(when_and_how, start=1))
            if letter not in self.inputs or not isinstance(when_and_how, dict):
                raise ValueError(
                    f"Write a shock with its years, for example {self._keyword(self.inputs[0])}={{1: 2}}. You can use: {self._keywords_said()}."
                )
            for t in when_and_how:
                if isinstance(t, bool) or not isinstance(t, (int, float, np.integer, np.floating)) or int(t) != t:
                    raise ValueError(f"A shock needs a whole number for its {self.time}, such as {self._keyword(letter)}={{1: {show(self[letter])}}}, and not {t!r}.")
                if t < self.first_year:
                    raise ValueError(f"The first {self.time} of this table is {self.first_year}, so a shock in {self.time} {show(t)} is not in it.")
                if t > years:
                    raise ValueError(f"{capital(self.time)} {show(t)} is after the last {self.time} of this table, {years}. Write {self.time}s={show(t)} or more.")
            plan[letter] = {"years": {str(int(t) - self.first_year): self._number(letter, v) for t, v in when_and_how.items()}, "rest": None if letter in eq.moves(self._lines) else self[letter]}
        stocks = [i for i in eq.moves(self._lines) if not i.startswith("past ")]
        path = Engine(self._lines, self._numbers, plan, self._needed()).path(self._numbers, years - self.first_year)
        main = {y for _, y in self.axes if not y.endswith("*") and y not in self.still} | set(self.columns)
        letters = [i for i in self._letters() if i in stocks or i in main or len({clean(v[i]) for v in path}) > 1]
        table = pd.DataFrame(
            {i: [clean(v[i]) for v in path] for i in letters}, index=pd.Index(range(self.first_year, years + 1), name=self.time)
        )

        def draw(y: str | None = None) -> Graph:
            """Draw one letter of the table."""
            if self.first_year:
                made = copy.copy(self)
                made.years = max(1, years - self.first_year)
                return made._key_graph(self.path_graph)
            return Drawing(self, plan=plan).path(self._column(table, y), years, self.time)

        # a number of year 0 becomes a column for all years
        meaning = {i: m.removesuffix(f" in {self.time} 0") for i, m in self.meaning.items()}
        return Result(f"{self.place}, {years} {self.time}{'' if years == 1 else 's'}", table, draw, "", meaning, self._usual(table))

    def compare(self, *others) -> Result:
        """The numbers of several economies, side by side."""
        if not others:
            raise ValueError("Compare with at least one other economy, for example mainland.compare(islandia).")
        for o in others:
            if (
                not isinstance(o, Model)
                or not set(o._letters()) & set(self._letters())
                or type(o).graphs != type(self).graphs
            ):
                raise ValueError(
                    f"{o.name if isinstance(o, Model) else repr(o)} is a different kind of model, so there is nothing to compare."
                )
        models = _apart([self, *others])
        letters = [i for i in self._letters() if all(i in m._letters() for m in models)]
        shown, note = self._shown(models)
        table = pd.DataFrame({m.name: [one[i] for i in letters] for m, one in zip(models, shown)}, index=pd.Index(letters))
        table.insert(0, "meaning", [self.meaning.get(i, "") for i in letters])
        time = self.path_graph in self.graphs and bool(eq.moves(self._lines))
        if len(others) == 1 and time and type(others[0]) is type(self):
            draw = lambda: models[0]._draw_beside(models[1])  # noqa: E731
        else:
            draw = lambda y=None: self._draw_bars(models, y)  # noqa: E731
        return Result(" and ".join(m.name for m in models), table, draw, note=note)

    def _draw_beside(self, other) -> Graph:
        """The paths of two economies in one graph. The sliders move this one."""
        me = copy.copy(self)
        me._before, me._two = other, True
        graph = me._plot(self.path_graph, None, None)
        graph._picture.title = f"{self.place} and {other.place}"
        if self.speak == "times":  # "of Mainland after 60 years", and not "after 60 years of Mainland"
            story = graph._picture.story
            story["late"] = f" after {self.years} {self.time}s"
            story["outcomes"] = [o | {"words": o["words"].replace(story["late"], "")} for o in story["outcomes"]]
        return graph

    def _draw_bars(self, models: list[Model], y: str | None = None) -> Graph:
        """One result of several economies, as bars. A slider moves all of them in the same way."""
        same = [[eq.text(x) for x in m._lines if not x.is_number] for m in models]
        if any(rows != same[0] or m.inputs != self.inputs for rows, m in zip(same, models, strict=True)):
            raise ValueError("These economies have different equations, so no graph shows all of them. Use .table() to see their numbers.")  # fmt: skip
        me = copy.copy(self)
        me._before, me._two = None, True
        plan = me._plan() if eq.moves(self._lines) else {}
        me._two = False
        # a shock of year 1 stays in year 1, also in the bars for a later year
        d = Drawing(me, plan=None if any("years" in p for p in plan.values()) else plan)
        results = [i for i in self._letters() if i not in self._numbers]
        y = self._column(pd.DataFrame(columns=results), y)
        own = [i for i in self.inputs if len({m[i] for m in models}) > 1]
        # a star letter such as K* is one number, but P* and y* of a balanced growth path belong to a year
        dated = not y.endswith("*") or (isinstance(self.when, int) and self.when > 0 and not all(m._stands_still(y) for m in models))
        late = {"year": self.years} if eq.moves(self._lines) and dated else {}
        if late and plan:  # a short shock is over in the last year, so the bars show year 1 when only this year is different
            ends = [Engine(m._lines, m._numbers, d.engine.plan, m._needed()).path(m._numbers, self.years) for m in models]
            spread = [max(abs(path[t][y] - ends[0][t][y]) for path in ends) for t in (1, self.years)]
            late = {"year": 1} if spread[1] < 0.05 * spread[0] else late
        now, start = ([d.now(y, at={i: m[i] for i in own}, **late, **more) for m in models] for more in ({}, {"start": True}))  # fmt: skip
        letters = [i for i in d.needs(y) if i not in own]
        d.shift = letters
        names = [m.name for m in models]
        d.frame(names, start, now, width=0.67, cliponaxis=False)
        d.layout["barmode"] = "overlay"
        d.data += [
            {
                "type": "bar",
                "x": names,
                "y": now,
                "width": 0.55,
                "marker": {"color": BLUE},
                "text": labels(now),
                "textposition": "outside",
                "cliponaxis": False,
                "hovertemplate": f"%{{x}}<br>{y} = %{{y:.3~g}}<extra></extra>",
            },
        ]
        d.layout["xaxis"] = axis("", showgrid=False)
        d.layout["yaxis"] = axis(d.axis(y), range=d.range(start, now, 1.3))
        d.layout["margin"] |= {"r": 24}
        what = self.meaning.get(y) or y
        when_ = "" if not late else f" in {self.time} 1" if late["year"] == 1 else f" after {self.years} {self.time}s"
        still = "Move a slider. Which of them changes most?" if letters else "Which one is higher, and why?"
        return d.finish(
            f"{capital(what)}{when_}, side by side", d.story([], letters, still, []), d.sliders(letters)
        )

    def check(self) -> Check:
        """Compare your equations with the model of the library, line by line and with many numbers.

        ✓ a right line, also with other numbers
        ≈ another known form of the same relation, exact or approximate, such as π = g_M − g_Y for low rates
        ≠ a line that gives other numbers
        · a line that the library does not have, so it says nothing about it

        `.check().good` is True when every line is right, False when one is wrong, and None when a line could not be compared.
        """
        fast = self._compared_with()
        rows, graph, wrong, right, left_out = [], None, [], [], []
        others = [fast, *_neighbors(fast, tuple(i for i in self._values if i in fast.inputs), wide=True)]
        own = self._own_lines(fast)
        flow = eq.flow_of(self._lines, self._numbers, self._needed())
        found_by_flow, solved, follows = {flow.jump, *flow.fill} if flow else set(), [], []
        for x in self._lines:
            if not x.name or (x.is_number and x.name in fast.inputs):
                continue
            theirs = _theirs(fast, x.name)
            if theirs is None:
                if x in own:
                    left_out.append(x.name)
                    has = f"takes {x.name} as a number" if x.name in fast.inputs else f"has no letter {x.name}"
                    rows.append(f"· {eq.text(x)}: the library {has}, so it did not compare this line.")
                continue
            library, value = theirs
            here, away = self._agrees(x, others, value)
            if x.is_open and x.name in found_by_flow:  # c = ? and k* = ? follow from the two equations of motion
                (solved if here and away is None else follows).append((x.name, self._values[x.name], value(fast)))
                continue
            if here and away is None:
                right.append(x.name)
                rows.append(self._right_line(x, fast, value))
                continue
            if form := self._known_form(x, fast, others):
                right.append(x.name)
                rows += form
                continue
            wrong.append(x.name)
            mine_too = "your model" if x.is_open else f"your equation {eq.text(x)}"
            mine_now, theirs_now = self._values.get(x.name, float("nan")), value(fast)
            if not here and not abs(mine_now - theirs_now) > 1e-7 * max(1, abs(theirs_now)):  # another wrong line hides this one
                mine_now = self._line_value(x, fast)
            if away and (here or abs(mine_now - theirs_now) < 1e-3 * abs(theirs_now)):  # 35 and 35.003 look the same
                found = self._differences(x, others, value)
                other, mine, true = found[0] if here else max(found, key=lambda a: abs(a[1] - a[2]) / max(1e-9, abs(a[2])))
                line = next((y for y in fast._lines if y.name == x.name), None) if x.is_number else x
                about = set(self._numbers) if line is None or line.is_open else eq.letters_in(line.right)
                changed = [i for i in fast.inputs if other._values[i] != fast._values[i]]
                theirs_line = next((y for y in fast._lines if y.name == x.name and not y.is_open), None)
                if line is not None and not line.is_open and theirs_line is not None:  # every letter of the two lines, so that a student can calculate both numbers
                    both = about | eq.letters_in(theirs_line.right)
                    changed = [i for i in fast._values if i in both and other._values[i] != fast._values[i]] or changed[:2]
                else:
                    changed = ([i for i in changed if i in about] or changed)[:2]
                shown_ = [f"{i} = {show(other._values[i])}" for i in changed]
                with_ = (", ".join(shown_[:-1]) + (", and " if len(shown_) > 2 else " and ") if len(shown_) > 1 else "") + shown_[-1] if shown_ else "other numbers"
                a, b = _apart_numbers(mine, true)
                almost = "right here" if here else "almost right here"
                rows += [
                    f"≠ {x.name} = {show(mine_now)} is {almost}, but only for these numbers.",
                    f"   With {with_}, {'your number stays' if x.is_number else mine_too + ' gives'} {a}, and {library} gives {b}.",
                    *_rounded(x.right),
                ]
            else:
                a, b = _apart_numbers(mine_now, theirs_now)
                rows += [
                    f"≠ You typed {x.name} = {a}." if x.is_number else f"≠ {capital(mine_too)} gives {x.name} = {a}.",
                    f"   The library uses {library}, which gives {x.name} = {b}.",
                    *_rounded(x.right),
                ]
            if graph is None and x.name in fast._values:
                graph = self._both(fast, x.name)
        if solved:
            right += [i for i, *_ in solved]
            rows.append(f"✓ From your equations of motion, the computer finds {_listed([f'{i} = {show(a)}' for i, a, _ in solved])}. These are right too.")
        if follows:
            rows.append(f"{'·' if wrong else '≠'} From your equations of motion, the computer finds {_listed([f'{i} = {show(a)}' for i, a, _ in follows])}. In the library, {_listed([f'{i} = {show(b)}' for i, _, b in follows])}.")
            wrong += [] if wrong else [i for i, *_ in follows]
        if not (right or wrong):
            rows.append("So this check says nothing about your model. " + _its_letters(fast))
        elif left_out and not wrong:
            rows.append("All other lines are right. " + _its_letters(fast))
        if wrong:
            rows.append(
                "Did you want to try something new? Then compare the two curves. If not, look at your equation again."
                if graph is not None
                else "Did you want to try something new? Then compare the numbers. If not, look at your equation again."
            )
            if eq.moves(self._lines) and any(i.endswith("*") for i in right) and not all(i.endswith("*") for i in wrong):
                rows.append("A ✓ compares a line with the equations of the library. After a new equation, the lines for the steady state may need a change too.")
        said_ = re.sub(r"(?<!\w)-(?=[\d.])", "−", "\n".join(rows))
        return Check(said_, False if wrong else None if left_out or not right else True, graph)

    def _compared_with(self) -> Model:
        """The model of the library with the numbers of this one."""
        if type(self) is Model:
            raise ValueError("This is your own model, so the library has nothing to compare it with.")
        if self._fast is not None:
            return self._fast(self._values)
        rows = [i.partition("=")[0].strip() for i in self.rows]  # a model such as pm.solow(), with another equation
        rows = {eq.greek(i) for i in rows}
        numbers = [f"{i} = {typed(v)}" for i, v in self._numbers.items() if i not in rows]
        return type(self)("\n".join([*numbers, *self.rows]), self.place)

    def _own_lines(self, fast: Model) -> list[eq.Line]:
        """The equations that the library does not have, and that no compared line uses. A letter such as I = s y in Δk = I − d k
        needs no comparison of its own, because a mistake in it is also a mistake in Δk."""
        named = {x.name: x for x in self._lines if x.name and not x.is_number}
        used, todo = set(), [x for i, x in named.items() if _theirs(fast, i)]
        if any(x.is_open for x in todo):  # P* = ? comes from the lines without a name, such as M V = (P*) Y
            todo += [x for x in self._lines if not x.name]
        while todo:
            x = todo.pop()
            new = {i for i in eq.letters_in(x.left) | eq.letters_in(x.right or eq.Number("0")) if i != x.name} - used
            used |= new
            todo += [named[i] for i in new if i in named and not _theirs(fast, i)]
        return [x for i, x in named.items() if not _theirs(fast, i) and (i not in used or i in fast.inputs)]

    def _right_line(self, x: eq.Line, fast: Model, value: Callable) -> str:
        """A right line can still give another number, when a letter in it comes from a wrong line."""
        mine, theirs = self._values[x.name], value(fast)
        if x.is_number:
            return f"✓ {x.name} = {show(mine)}. This number is right."
        if x.is_open or abs(mine - theirs) <= 1e-6 * max(1, abs(theirs)) or mine != mine:
            return f"✓ {x.name} = {show(mine)}. Your equation is right, also with other numbers."
        blame = [i for i in sorted(eq.letters_in(x.right)) if i in fast._values and i in self._values and abs(self._values[i] - fast._values[i]) > 1e-6 * max(1, abs(fast._values[i]))]
        a, b = _apart_numbers(mine, theirs)
        return f"✓ Your equation {eq.text(x)} is right, also with other numbers. With your {' and '.join(blame) or 'numbers'}, it gives {x.name} = {a}, and not {b}."

    def _known_form(self, x: eq.Line, fast: Model, others: list) -> list[str] | None:
        """Two forms of one relation are both right: the exact one, and the approximation for low rates."""
        exact, *near = next((FORMS[key] for c in type(self).__mro__ if (key := (c.__name__, x.name)) in FORMS), (None,))
        if exact is None or x.is_open or x.is_number:
            return None

        def value(form: str, m: Model) -> float | None:
            try:
                tree = eq.Reader(eq.split(form.translate(eq.TYPED), ""), set(m._values), "").whole()
                return eq.calculate(tree, m._values)
            except (ValueError, ZeroDivisionError, OverflowError):  # a short model can miss a letter of this form
                return None

        def which(of: Callable) -> str | None:
            """The known form that gives the same number in every economy."""
            for form in (exact, *near):
                pairs = [(of(m), value(form, m)) for m in others if m._values[x.name] == m._values[x.name]]  # a steady state that does not exist says nothing
                if all(a is not None and b is not None and abs(a - b) <= 1e-7 * max(1, abs(b)) for a, b in pairs):
                    return form
            return None

        me, they = which(lambda m: self._line_value(x, m)), which(lambda m: m._values[x.name])
        if me is None or they is None or me == they:
            return None
        a, b = _apart_numbers(self._line_value(x, fast), fast._values[x.name])
        text = next((eq.text(y.right) for y in fast._lines if y.name == x.name), they)
        if me == exact:
            told = f"This is the exact form. The library uses the approximation {text}, which gives {b} and is close when the rates are low."
        elif they == exact:
            told = f"This is an approximation, which is close when the rates are low. The library uses the exact form {text}, which gives {b}."
        else:
            told = f"This is an approximation, and the library uses another one, {text}, which gives {b}. Both are close when the rates are low."
        return [f"≈ {eq.text(x)} gives {x.name} = {a}. {told}"]

    def _line_value(self, x: eq.Line, other: Model) -> float | None:
        """One line of this model with the numbers of another one, so a mistake in one line does not spoil the next one."""
        known = self._numbers | other._values
        try:
            if x.is_open:  # P = ? has no equation of its own, so the other lines find it
                return eq.solve(self._lines, {i: other._values.get(i, v) for i, v in self._numbers.items()})[0][x.name]
            if eq.letters_in(x.right) - set(other._values) - set(self._numbers):  # a letter that only the student uses
                own = eq.solve(self._lines, {i: known.get(i, v) for i, v in self._numbers.items()})[0]
                known = own | known
            return eq.calculate(x.right, known)
        except (ValueError, ZeroDivisionError, OverflowError):
            return None

    def _differences(self, x: eq.Line, others: list, value: Callable) -> list[tuple]:
        """The economies in which this line gives another number than the library, with both numbers."""
        found = []
        for other in others:
            mine, right = self._line_value(x, other), value(other)
            if mine is not None and right is not None and abs(mine - right) > 1e-7 * max(1, abs(right)):
                found.append((other, mine, right))
        return found

    def _agrees(self, x: eq.Line, others: list, value: Callable) -> tuple[bool, tuple | None]:
        """Is this line true in the model of the library, for its numbers of now and for many other numbers?"""
        found = self._differences(x, others, value)
        return not (found and found[0][0] is others[0]), found[0] if found else None

    def _both(self, fast: Model, y: str) -> Graph | None:
        mine, theirs = copy.copy(self), copy.copy(fast)
        numbers = fast._numbers | self._numbers  # a number that only the library needs stands in both, so both can be drawn
        try:
            for m, name in ((mine, "your equation"), (theirs, "the library")):
                equations = [x for x in m._lines if not x.is_number]
                has = {x.name for x in equations}
                m._read("\n".join([f"{i} = {typed(v)}" for i, v in numbers.items() if i not in has] + [_row(x) for x in equations]))
                m.name = m.place = name
                m._before = None
            x = mine._across(y, [])
            d = Drawing(mine, before=theirs, named=True)
            told = words(
                f"With {x} = ",
                d.now(x),
                f", your equation gives {y} = ",
                d.now(y),
                f", and the library gives {y} = ",
                d.now(y, start=["equation"]),
                ".",
            )
            made = d.curve(x, y, title=f"{capital(self.meaning.get(y) or y)}: two equations", first=told)
            made._picture.story |= {"still": "", "outcomes": [], "notes": []}
            made._picture.data, made._picture.layout = _same_numbers([made._picture.data, made._picture.layout])
            return made
        except (ValueError, KeyError):
            return None

    def __repr__(self) -> str:
        return repr(self.solve())

    def _repr_html_(self) -> str:
        return self.solve()._repr_html_()


def _apart(models: list) -> list:
    """Two economies with the same name get a number: Islandia (1) and Islandia (2)."""
    names, places = [m.name for m in models], [m.place for m in models]
    apart = []
    for k, m in enumerate(models, 1):
        m = copy.copy(m)
        m.name += f" ({k})" if names.count(m.name) > 1 else ""
        m.place += f" ({k})" if places.count(m.place) > 1 else ""
        apart.append(m)
    return apart


def _same_numbers(recipe: object) -> object:
    """The graph of two equations: both use the numbers of now, so that only the equation is different."""
    if isinstance(recipe, list):
        return [_same_numbers(x) for x in recipe]
    if not isinstance(recipe, dict):
        return recipe
    old = recipe.get("start")
    other = {"start": ["equation"]} if recipe.get("$") != "name" and (old is True or "equation" in (old or ())) else {}
    return {k: _same_numbers(v) for k, v in recipe.items()} | other


LONG = 1500  # after so many years, a model with a steady state has reached it
_UP, _DOWN, _SAME = "goes up", "goes down", "stays the same"
_SAID = {_UP: "up", _DOWN: "down", _SAME: "same"}
DIRECTIONS = dict.fromkeys(("up", "goes up", "rises", "higher", "more", "↑", _UP), _UP)
DIRECTIONS |= dict.fromkeys(("down", "goes down", "falls", "lower", "less", "↓", _DOWN), _DOWN)
DIRECTIONS |= dict.fromkeys(("same", "the same", "stays", "stays the same", "no change", "equal", _SAME), _SAME)


def _guess(text: str) -> float | str:
    """32, −2, 1/3, or a word such as up."""
    plain = text.replace("−", "-").strip()
    part = re.fullmatch(r"(-?[\d.]+)(?:\s*/\s*([\d.]+))?", plain)
    try:
        return float(part[1]) / float(part[2] or 1) if part else plain
    except (ValueError, ZeroDivisionError):
        return plain


def _verdict(d: Drawing, y: str, guess: float | str, year: int | None, when_: str, changed: bool = True) -> dict:
    """The answer to a prediction. It follows the sliders too.

    In a later year there are two paths, with the change and without it. Then "up" means above the other path, and nothing
    has to rise. Without any change, a prediction compares with the number of this year.
    """
    more = {} if year is None else {"year": year}
    beside = changed and year is not None
    now, start = d.now(y, **more), d.start(y, **more) if changed else d.now(y)
    late = words(f" This {d.model.time}, {y} is ", d.now(y), ".") if when_ == " in the steady state" else ""
    known, no_value = calc("-", 1e300, calc("size", now)), f"With these numbers, {y} has no value."
    if isinstance(guess, str):
        rise, small = calc("-", now, start), calc("*", calc("+", calc("size", start), 1), 0.0005)
        up, down = calc("-", rise, small), calc("-", calc("*", rise, -1), small)
        test = {_UP: up, _DOWN: down, _SAME: calc("-", small, calc("size", rise))}[guess]
        places = if_positive(calc("-", calc("size", start), 1), 100, 1000)  # as many as a reader sees
        seen = calc("-", calc("size", calc("-", *(calc("round", calc("*", x, places)) for x in (now, start)))), 0.5)
        if beside:
            tell = lambda way, little: if_positive(seen, words(f"{y} is ", now, f"{when_}, and not ", start, f". This is {way} than without the change."), words(f"{y} is about ", now, f"{when_}, with and without the change. It is {little}."))  # noqa: E731
            still = if_positive(seen, words(f"{y} hardly changes. It is ", now, f"{when_}, and not ", start, "."), words(f"{y} is ", now, f"{when_}, the same as without the change."))
            fact = if_positive(up, tell("higher", "only a little higher"), if_positive(down, tell("lower", "only a little lower"), still))
        else:
            tell = lambda way: if_positive(seen, words(f"{y} {way} from ", start, " to ", now, f"{when_}."), words(f"{y} {way} by very little. It is still about ", now, f"{when_}."))  # noqa: E731
            still = if_positive(seen, words(f"{y} hardly changes (", now, ", not ", start, f"){when_}."), words(f"{y} stays at ", now, f"{when_}."))
            fact = if_positive(up, tell("goes up"), if_positive(down, tell("goes down"), still))
        return if_positive(known, words(
            if_positive(test, "Your prediction is right: ", f'You said "{_SAID[guess]}". In the model, ' if beside else f"You said that {y} {guess}. In the model, "), fact, late
        ), no_value)
    near = calc("-", calc("+", calc("*", calc("size", now), 0.02), 0.0005), calc("size", calc("-", now, guess)))
    fact = words(f"{y} = ", now, f"{when_}.")
    return if_positive(known, words(if_positive(near, "Your prediction is right: ", f"You predicted {y} = {said(guess)}{when_}. The model finds "), fact, late), no_value)  # fmt: skip


# Some relations have an exact form and an approximation for low rates. The first form is the exact one.
FORMS: dict[tuple[str, str], tuple[str, ...]] = {
    ("Growth", "t_double"): ("ln(2) / ln(1 + g)", "70 / (100 g)", "0.7 / g", "ln(2) / g"),
    ("Romer", "g_y"): ("(1 + g_A)^γ - 1", "γ g_A"),
    ("Romer", "g_y*"): ("(1 + n)^γ - 1", "γ n"),
    ("SolowRomer", "g_y"): ("(1 + g_A)^γ × ((1 + ΔK / K) / (1 + n))^(1/3) - 1", "γ g_A + 1/3 × (ΔK / K - n)"),
    ("SolowRomer", "g_y*"): ("(1 + n)^(3/2 × γ) - 1", "3/2 × γ n"),
    ("SolowRomer", "g_Y*"): ("(1 + n)^(1 + 3/2 × γ) - 1", "(1 + 3/2 × γ) n"),
    ("Fisher", "R_e"): ("100 ((1 + i / 100) / (1 + π_e / 100) - 1)", "i - π_e"),
    ("Fisher", "R_net"): ("100 ((1 + (1 - τ) i / 100) / (1 + π / 100) - 1)", "(1 - τ) i - π"),
    ("Fisher", "R"): ("100 ((1 + i / 100) / (1 + π / 100) - 1)", "i - π"),
    ("QuantityTheory", "π*"): ("100 ((1 + g_M / 100) (1 + g_V / 100) / (1 + g_Y / 100) - 1)", "g_M + g_V - g_Y"),
    ("Seigniorage", "π"): ("100 ((1 + g_M / 100) / (1 + g_Y / 100) - 1)", "g_M - g_Y"),
    ("GovernmentDebt", "Δb"): ("(i - g) / (1 + g) × b + d", "(i - g) b + d"),
    ("GovernmentDebt", "b*"): ("(1 + g) d / (g - i)", "d / (g - i)"),
    ("GovernmentDebt", "stabilizing"): ("(i - g) / (1 + g) × b", "(i - g) b"),
    ("ForeignDebt", "Δf"): ("(r - g) / (1 + g) × f + nx", "(r - g) f + nx"),
    ("ForeignDebt", "f*"): ("(1 + g) nx / (g - r)", "nx / (g - r)"),
    ("ForeignDebt", "stabilizing"): ("(g - r) / (1 + g) × f", "(g - r) f"),
    ("ExchangeRate", "E"): ("E_bar ((1 + i) / (1 + i_w))^n", "E_bar (1 + n (i - i_w))"),
    ("ExchangeRate", "g_E"): ("(1 + π_w) / (1 + π) - 1", "π_w - π"),
    ("CurrencyPeg", "i"): ("(1 + i_w) / (1 - fall) - 1", "i_w + fall"),
    ("Convergence", "half_life"): ("ln(2) / β", "70 / (100 β)", "0.7 / β", "0.69 / β"),
    ("AugmentedSolow", "half_life"): ("ln(2) / λ", "70 / (100 λ)", "0.7 / λ", "0.69 / λ"),
}


def _theirs(fast: Model, letter: str) -> tuple[str, Callable] | None:
    """The line of the library for this letter: its text, and its value in one economy. None when the library has no such line."""
    if letter.startswith("next ") and (move := eq.moves(fast._lines).get(letter[5:])) and move[0] == "add":
        base, change = letter[5:], move[1]
        return f"{letter} = {base} + {change}", lambda m: m._values[base] + m._values[change]
    if letter not in fast._values or letter in fast.inputs:
        return None
    line = next((x for x in fast._lines if x.name == letter), None)
    return eq.text(line) if line else letter, lambda m: m._values[letter]


def _its_letters(fast: Model) -> str:
    results = [i for i in fast._letters() if i not in fast._numbers]
    if len(results) == 1:
        return f"The result of the library is {results[0]}."
    return f"The results of the library are {', '.join(results[:-1])}{' and ' if len(results) == 2 else ', and '}{results[-1]}."


def _rounded(tree: object) -> list[str]:
    """A hint for a rounded number in an equation: 0.333 stands for 1/3."""
    for text in re.findall(r"\d*\.\d+", eq.text(tree) if tree is not None else ""):
        part = Fraction(text).limit_denominator(9)
        if part.denominator in (3, 6, 7, 9) and 0 < abs(part - Fraction(text)) < Fraction(1, 100) and len(text.partition(".")[2]) > 1:
            return [f"   {text} is a rounded number. Write {part}."]
    return []


def _apart_numbers(a: float, b: float) -> tuple[str, str]:
    """Two different numbers with so many decimals that a reader sees the difference: 35 and 35.003."""
    if a != a or b != b or show(a) != show(b):
        return show(a), show(b)
    for places in range(3, 13):
        if (one := show(a, places)) != (two := show(b, places)):
            return tuple(t.rstrip("0").rstrip(".") for t in (one, two))  # type: ignore[return-value]
    return show(a), show(b)


def _neighbors(m: Model, letters: tuple[str, ...], wide: bool = False) -> list[Model]:
    """The same model with many other numbers, to see whether an equation is right in general.

    `wide` adds economies that are very different, such as a country that is much more productive than now.
    """
    found = []
    chance = random.Random(102)  # always the same ones
    for n in range(16 if wide else 8):
        new = {}
        for i, letter in enumerate(x for x in m.inputs if x in letters):
            v, factor = m[letter], (0.6, 1.3, 1.7, 0.8, 2.1, 1.45, 0.7)[(3 * n + 2 * i + n * i) % 7]
            factor = factor if n < 8 else chance.choice((0.2, 0.25, 0.4, 2.6, 4, 5))
            reach = m.reach.get(getattr(m, "also", {}).get(letter, letter))
            small = min(1, max(abs(x) for x in reach)) if isinstance(reach, tuple) else 1  # a rate moves by some points
            new[letter] = clean(v * factor) if v else (0.5, -0.4, 0.9)[(n + i) % 3] * small
            if letter in m.parts and not abs(new[letter]) < 1:
                new[letter] = v / 2
            if letter in m.whole:
                new[letter] = float(round(new[letter]))
                if new[letter] == v:
                    new[letter] = v + 1 + n % 2
            if letter in m.limits:
                low, high, _ = m.limits[letter]
                new[letter] = min(
                    high if high is not None else new[letter], max(low if low is not None else new[letter], new[letter])
                )
        try:
            found.append(m.change(**new))
        except ValueError:
            continue
    return found


def _text_name(name: object) -> None:
    if not isinstance(name, str):
        raise ValueError(f'The name of an economy is a text in quotation marks, such as name="Mainland", and not {name!r}.')


def _row(x: eq.Line) -> str:
    return eq.text(x) + (f"   # {x.meaning}" if x.meaning else "")


class _Free:
    """A prediction may be any number."""

    only_positive = False
    switches: dict[str, tuple] = {}
    parts = ()
    limits: dict[str, tuple] = {}

    def __init__(self, meaning: dict[str, str]):
        self.meaning = meaning


def _only_story(story: dict):
    from pymacro103._live import Picture

    return Picture("", [], {}, story)


def _listed(parts: list[str]) -> str:
    """one, two, and three"""
    return " and ".join(parts) if len(parts) < 3 else f"{', '.join(parts[:-1])}, and {parts[-1]}"
