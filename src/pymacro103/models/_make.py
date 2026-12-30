"""What the models of the library share: how the short form writes a model, and which graphs a typed model gets."""

from __future__ import annotations

import re
from collections.abc import Iterator

from pymacro103 import _equations as eq
from pymacro103._draw import Drawing
from pymacro103._facts import same_story
from pymacro103._live import Graph, words
from pymacro103._model import Model, Result, _neighbors, _theirs
from pymacro103._words import typed


def write(numbers: dict[str, float], equations: list[str]) -> str:
    return "\n".join([f"{i} = {typed(float(v))}" for i, v in numbers.items()] + equations)


def fast(kind, name: str, numbers: dict[str, float], equations: list[str] | None = None):
    """A model of the simulation group. Every number is checked first, with the words of the model."""

    class Rules:
        meaning, parts, limits, switches = kind.meaning, kind.parts, kind.limits, kind.switches
        positive = kind.positive
        whole = kind.whole
        only_positive = False

    checked = {i: kind._number(Rules, i, v) for i, v in numbers.items()}
    return kind(write(checked, equations or kind.rows), name)


def plus_and_minus(model, letter: str) -> tuple[str, str]:
    """What a line such as Δk = s y − d k adds, and what it takes away."""
    line = next((x for x in model._lines if x.name == letter), None)

    def terms(tree: object, sign: int = 1) -> Iterator[tuple[int, object]]:
        """The parts of a sum with their signs, in the order of the student."""
        if isinstance(tree, eq.Two) and tree.sign in "+-":
            yield from terms(tree.left, sign)
            yield from terms(tree.right, sign if tree.sign == "+" else -sign)
        elif isinstance(tree, eq.Minus):
            yield from terms(tree.inside, -sign)
        elif isinstance(tree, eq.Two) and tree.sign == "*" and isinstance(tree.left, eq.Minus):  # −(n + d) k
            yield -sign, eq.Two("*", tree.left.inside, tree.right, tree.spoken)
        else:
            yield sign, tree

    def together(parts: list) -> str:
        tree = parts[0]
        for one in parts[1:]:
            tree = eq.Two("+", tree, one)
        return eq.text(tree)

    found = list(terms(line.right)) if line is not None and line.right is not None else []
    gains, losses = ([t for s, t in found if s == sign] for sign in (1, -1))
    if not gains or not losses:
        raise ValueError(f"This graph needs a line such as {model.example}.")
    return together(gains), together(losses)


def own_letters(kind, text: str) -> str:
    """The letters of the library in the text of a student: A0 = 2 is the start of A, and gpk is another name for g_pk."""
    for word, letter in getattr(kind, "also", {}).items():
        if not isinstance(text, str):
            return text
        if word.endswith("0"):  # in the equations, A is this number in every year
            text = re.sub(rf"(^|[,;\n])(\s*){word}(\s*=)", rf"\1\2{letter}\3", text)
        elif word.isascii():
            text = re.sub(rf"(?m)^[^#\n]*", lambda row: re.sub(rf"(?<!\w){word}(?![\w*])", letter, row[0]), text)  # noqa: B023, F541
    return text


class Book(Model):
    """A model of the book with ready graphs and ready words.

    The graphs and the steps are true only for the equations of the book. So a typed model gets them when its equations
    give the same results as the book, also with other numbers, and any other model gets the graph of its own equation.
    """

    optional: dict[str, object] = {}  # parameters that a model can leave out, and the value at which they change nothing

    @classmethod
    def rows_of(cls, letters: set[str]) -> list[str]:
        """The equations for these parameters. With more parameters, an equation can have more terms."""
        return cls.rows

    @classmethod
    def make(cls, name: str, **numbers: float | None):
        """The short form. A parameter that is None is not in the model."""
        given = {i: v for i, v in numbers.items() if v is not None}
        return fast(cls, name, given, cls.rows_of(set(given)))

    def _read(self, text: str) -> None:
        super()._read(text)
        self.rows = type(self).rows_of(set(self._numbers))

    # More parameters -----------------------------------------------------------------------------

    def _with(self, letters: set[str]):
        """The same economy with more parameters, at the values at which they change nothing."""
        new = {i: v(self) if callable(v) else v for i, v in self.optional.items() if i in letters and i not in self._numbers}
        if not new or not self._as_taught():
            return self
        numbers = self._numbers | new
        order = [i for i in (*self.keywords, *numbers) if i in numbers]
        made = type(self).make(self.name, **{i: numbers[i] for i in dict.fromkeys(order)})
        made.place, made.years = self.place, self.years
        same_story(made, self, tuple(new))
        if self._before is not None:
            made._before = self._before._with(letters)
        return made

    def change(self, *lines: str, name: str | None = None, **new):
        lines = tuple(own_letters(type(self), row) for row in lines)
        wants = {i for i in self._own_names(new) if i in self.optional}
        wants |= {eq.greek(row.partition("=")[0].strip()) for row in lines if isinstance(row, str)} & set(self.optional)
        if (more := self._with(wants)) is not self:
            return more.change(*lines, name=name, **new)
        return super().change(*lines, name=name, **new)

    change.__doc__ = Model.change.__doc__

    def _own_names(self, numbers: dict[str, object]) -> dict[str, object]:
        found = super()._own_names(numbers)
        known = {self.arguments.get(i, i): i for i in self.optional}
        return {known.get(i, i): v for i, v in found.items()}

    def predict(self, *lines: str, after: int | str | None = None, **numbers):
        more = self._with({i for i in self._own_names(numbers) if i in self.optional})
        return Model.predict(more, *lines, after=after, **numbers)

    predict.__doc__ = Model.predict.__doc__

    def compare(self, *others) -> Result:
        models = [self, *others]
        if all(type(m) is type(self) for m in models):
            every = set().union(*(m._numbers for m in models))
            models = [m._with(every) for m in models]
        return Model.compare(*models)

    compare.__doc__ = Model.compare.__doc__

    # Typed models --------------------------------------------------------------------------------

    def _strange(self, library: Model) -> list[eq.Line]:
        """The lines that a graph of the library would not show: a law of motion or a number that the library does not share,
        an equation for a letter that the library takes as a number, and results with letters of the student."""
        own = [x for x in self._own_lines(library) if not x.is_open]
        for x in self._lines:
            if x in own or not x.name or x.name in library.inputs or not (x.is_number or x.name.startswith("next ")):
                continue
            if (theirs := _theirs(library, x.name)) and self._differences(x, [library, *_neighbors(library, self.inputs)[:4]], theirs[1]):
                own.append(x)
        return own

    def _additions(self, own: list[eq.Line], library: Model) -> bool:
        """True when own letters only add to the model, because the student typed at least one main result of the library.
        Without one, an own letter can stand for a result of the library, such as c for c_today."""
        letters = all(x.name not in library._values and not x.name.startswith("next ") for x in own)
        results = {library.main, *(y for _, y in library.axes)} & {x.name for x in self._lines if x.name and not x.is_number}
        return letters and bool(results)

    def _library(self) -> Model | None:
        """The same economy as the library writes it, when the equations of the student give the same results."""
        if self._as_taught() or self._fast is None:
            return None
        before = self._before
        found = []
        for m in (self, before):
            if m is None:
                continue
            try:
                other = self._fast(m._numbers)
                near = [(m, other), *((n, self._fast(n._numbers)) for n in _neighbors(m, m.inputs)[:4])]
            except (ValueError, TypeError):
                return None
            for mine, theirs in near:
                shared = [i for i in mine._values if i in theirs._values and i not in mine._numbers]
                if mine is m and (own := self._strange(theirs)) and not self._additions(own, theirs):
                    return None
                if not shared and not any((x.name or "").startswith("next ") for x in m._lines) or any(abs(mine._values[i] - theirs._values[i]) > 1e-6 * max(1, abs(theirs._values[i])) for i in shared):
                    return None
            other = self._as_long_as(m, other)
            other.name, other.place, other.years, other._two = m.name, m.place, m.years, m._two
            found.append(same_story(other, m))
        made = found[0]
        if before is not None:  # without a change, an economy with a shock starts from the calm one, as in the short form
            made._before = found[1]
        return made

    @staticmethod
    def _as_long_as(mine: Model, other: Model) -> Model:
        """A typed model without a number of years has no end of its change, so the change lasts through the whole graph."""
        for i in other._numbers:
            endless = i.startswith("years of ") and i not in mine._numbers and mine._plan().get(i[9:], {}).get("last") == eq.ALWAYS
            if endless:
                return type(other).make(other.name, **(other._numbers | {i: other.limits[i][1]}))
        return other

    def _plot(self, graph, x, y) -> Graph:
        graph = graph.replace("_", " ").replace("-", " ") if isinstance(graph, str) else graph
        if x is None and y is None and graph not in self.worlds and not self._as_taught():
            if (whole := self._library()) is not None:
                return self._also_typed(whole._plot(graph, None, None), whole)
            if graph is not None and graph in self.graphs:
                raise ValueError(f"The graph {graph!r} belongs to the equations of the book, and this model has other ones. "
                                 ".plot() draws your equation, and .check() compares it with the book.")  # fmt: skip
            if graph is None and self._fast is not None:
                own = [x.name for x in self._strange(self._fast(self._numbers))]
                if stock := next((i[5:] for i in own if i.startswith("next ")), None):  # an own law of motion: show where it leads
                    return Drawing(self, plan=self._plan()).path(stock, self.years, self.time)
            if graph is None and (pair := self._typed_pair()):
                return Drawing(self).curve(*pair)
        if x is None and y is None and (graph is None or graph in self.graphs):
            return self._key_graph(graph)
        return super()._plot(graph, x, y)

    def _also_typed(self, made: Graph, library: Model) -> Graph:
        """A graph of the library says which lines of the student it does not show."""
        own = [x for x in self._strange(library) if x.name not in library._values]
        if not own:
            return made
        lines = " and ".join(eq.text(x) for x in own[:2])
        more = f"This graph does not show your {'line' if len(own) == 1 else 'lines'} {lines}. " + f'.plot(y="{own[0].name}") draws {"it" if len(own) == 1 else "the first one"}.'
        story = made._picture.story
        still = words(story["still"], " ", more) if story["still"] else more
        made._picture.story = story | {"still": still, "notes": [*story["notes"], {"moved": [i["letter"] for i in story["inputs"]], "text": more}]}
        return made

    def plot(self, graph=None, *args, **options) -> Graph:
        return super().plot(graph.replace("_", " ").replace("-", " ") if isinstance(graph, str) else graph, *args, **options)

    plot.__doc__ = Model.plot.__doc__

    def _stands(self, letter: str) -> bool:
        return letter in self._numbers


def bar(letter: str, below: str = "") -> tuple[str, str]:
    """The notation of the book for a parameter: a letter with a bar, as LaTeX and as HTML."""
    tex = "\\" + eq.LATIN[letter] if letter in eq.LATIN else letter
    sub = (f"_{{{below}}}", f"<sub>{below}</sub>") if below else ("", "")
    return rf"\bar{{{tex}}}{sub[0]}", f"{letter}\u0304{sub[1]}"


def dated(letter: str, tex: str = "", when: str = "t") -> tuple[str, str]:
    """A variable of one period: y with a small t."""
    return f"{tex or letter}_{{{when}}}" if len(when) > 1 else f"{tex or letter}_{when}", f"{letter}<sub>{when}</sub>"
