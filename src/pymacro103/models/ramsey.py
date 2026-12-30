"""The Ramsey model of Chapter 3, the neoclassical growth model: households choose how much to save.

Time is continuous. Capital is a stock and moves slowly. Consumption can jump, and it jumps to the only path that leads to
the steady state: the saddle path. `_flow.py` finds this path for any model with one stock and one jump.

In the equations of the book, α is the share of LABOR in income, so capital has the exponent 1 − α. In most other
chapters, α is the share of capital. The arguments have full names for this reason: capital_share, discount_rate.
"""

from __future__ import annotations

import copy
import re

from pymacro103 import _equations as eq
from pymacro103._draw import Drawing
from pymacro103._facts import Real, Usual, refuse, same_story
from pymacro103._live import CLOCK, THE_NAME, Graph, calc, if_positive, level, when, words
from pymacro103._look import ALONG, BLUE, GAP, GRAY, GUESS, INK, QUIET, axis
from pymacro103._model import Code, Model, Result
from pymacro103._say import goes
from pymacro103._steps import both, differ, instead, size
from pymacro103._words import typed
from pymacro103.models._make import Book, own_letters
from pymacro103.models.ramseydata import data_path_graph, facts_of
from pymacro103.models.ramseysteps import REASONS, half_way, paths_steps, phase_steps

SHARE = "α = 1 − capital_share"
RULE = (
    "The discount rate has to be higher than population growth, ρ > n. If not, the utility of all future people together has no end, "
    "and no plan is the best one."
)


def rows_for(letters: set[str]) -> list[str]:
    """The equations. Without a depreciation rate they are the ones of the book, which leaves depreciation out."""
    wear = "δ" in letters
    n = "(n + δ)" if wear else "n"
    return [
        *([SHARE] if "capital_share" in letters else []),
        "y = A k^(1 − α)",
        "r = (1 − α) A k^(−α) − δ   # interest rate, the marginal product of capital minus depreciation" if wear else "r = (1 − α) A k^(−α)",
        f"w = y − {'(r + δ)' if wear else 'r'} k",
        "c = ?",
        "s = 1 − c / y",
        "g_c = σ (r − ρ)",
        f"dk/dt = y − {n} k − c",
        "dc/dt = σ c (r − ρ)",
        f"k* = ((1 − α) A / {'(ρ + δ)' if wear else 'ρ'})^(1/α)",
        "y* = A (k*)^(1 − α)",
        f"c* = (y*) − {n} (k*)",
        "s* = 1 − (c*) / (y*)",
        f"k_G = ((1 − α) A / {n})^(1/α)",
        f"c_G = A k_G^(1 − α) − {n} k_G",
        "det = −σ (c*) (1 − α) α A (k*)^(−α − 1)",
        "λ_1 = (ρ − n − √((ρ − n)^2 − 4 det)) / 2",
        "λ_2 = (ρ − n + √((ρ − n)^2 − 4 det)) / 2",
        "half_life = −ln(2) / λ_1",
    ]


SWITCH = ("lasts", "begins")  # the number of years until a change ends, or until an announced one begins


class Ramsey(Book):
    """Capital that households build with their saving, and consumption that jumps to the saddle path."""

    function = called = "ramsey"
    keywords = ("capital_share", "α", "ρ", "n", "σ", "A", "δ", "k")
    arguments = {"α": "labor_share", "ρ": "discount_rate", "n": "population_growth", "σ": "intertemporal_elasticity", "A": "productivity", "δ": "depreciation_rate", "k": "k0"}
    symbols = {"capital_share": "capital share", "k": "k₀", "lasts": "T", "begins": "T", "guess": "c(0)"}
    also = {"k0": "k", "k_0": "k", "initial_capital": "k"}
    example = "dc/dt = σ c (r − ρ)"
    positive = ("ρ", "σ", "A", "k", "α", "capital_share")
    parts = ("ρ", "n", "δ")
    needs = "ρ − n"
    no_path = RULE
    limits = {
        "capital_share": (0.05, 0.95, "It is the part of income that goes to capital, so about a third is capital_share=1/3."),
        "α": (0.05, 0.95, "In this chapter, α is the part of income that goes to labor, so about two thirds is α = 2/3."),
        "n": (-0.03, 0.5, "It is a fraction, so 1 percent is population_growth=0.01."),
        "δ": (0, 1, "It is a fraction, so 5 percent is depreciation_rate=0.05."),
        "σ": (0.05, 20, "It is about 1 in many textbooks, and often below 1 in the data."),
        "lasts": (1, 100, "It is a whole number of years from 1 to 100."), "begins": (1, 100, "It is a whole number of years from 1 to 100."),
    }
    whole = SWITCH
    optional = {"δ": 0.0}
    meaning = {
        "capital_share": "capital share, 1 − α, the part of income that goes to capital",
        "α": "labor share",
        "ρ": "discount rate",
        "n": "population growth",
        "σ": "intertemporal elasticity",
        "A": "productivity",
        "δ": "depreciation rate",
        "k": "capital per person",
        "lasts": "years until the change ends",
        "begins": "years until the change begins",
        "y": "output per person",
        "r": "interest rate, the marginal product of capital",
        "w": "wage",
        "c": "consumption per person, on the saddle path",
        "s": "saving rate, the part of output that is not consumed",
        "g_c": "growth rate of consumption",
        "k_dot": "change of capital per person",
        "c_dot": "change of consumption per person",
        "k*": "capital per person in the steady state",
        "y*": "output per person in the steady state",
        "c*": "consumption per person in the steady state",
        "s*": "saving rate in the steady state",
        "k_G": "capital per person of the golden rule",
        "c_G": "consumption per person of the golden rule",
        "det": "determinant of the matrix Ω",
        "λ_1": "stable eigenvalue",
        "λ_2": "unstable eigenvalue",
        "half_life": "years until half of the way to the steady state is done",
    }
    shown = {
        "capital_share": (r"\text{capital share}", "capital share"), "g_c": (r"\frac{\dot{c}}{c}", "ċ/c"), "det": (r"\operatorname{Det}(\Omega)", "Det(Ω)"),
        "λ_1": (r"\lambda_1", "λ<sub>1</sub>"), "λ_2": (r"\lambda_2", "λ<sub>2</sub>"), "k_G": ("k_G", "k<sub>G</sub>"), "c_G": ("c_G", "c<sub>G</sub>"),
        "half_life": (r"\text{half-life}", "half-life"), "lasts": (r"T", "T"), "begins": (r"T", "T"),
    }  # fmt: skip
    starts = {"k": ("k_0", "k<sub>0</sub>")}
    axis_names = {"r": "Interest rate, r", "c": "Consumption per person, c", "s": "Saving rate, s", "half_life": "Half-life (years)", "λ_1": "Stable eigenvalue, λ₁"}
    axes = (("k", "c"), ("ρ", "k*"), ("ρ", "c*"), ("ρ", "s*"), ("k", "y"), ("k", "r"), ("k", "w"), ("k", "s"), ("k", "g_c"), ("σ", "half_life"), ("σ", "λ_1"), ("n", "k_G"), ("n", "c_G"), ("A", "y*"))
    reach = {
        "capital_share": (0.15, 0.6), "α": (0.4, 0.85), "ρ": (0.015, 0.1), "n": (0.0, 0.035), "σ": (0.1, 3.0), "A": (0.5, 2.0), "δ": (0.0, 0.12), "k": 3.0,
        "lasts": (1, 40), "begins": (1, 40), "guess": 2.0,
    }  # fmt: skip
    graphs = {
        "phase diagram": "_draw_phase", "other paths": "_draw_others", "over time": "_draw_over_time", "prices": "_draw_prices",
        "euler equation": "_draw_euler", "golden rule": "_draw_golden_rule",
    }  # fmt: skip
    lines_of = {"over time": ("y", "s"), "prices": ("r", "w"), "euler equation": ("g_c",), "golden rule": ("k_G", "c_G")}
    still = ("k_G", "c_G", "det", "λ_1", "λ_2", "half_life")
    path_graph = "over time"
    columns = ("c",)
    main = "c"
    years = 100
    when = "steady state"
    real_letters = ("capital_share", "n", "δ", "A", "k")
    _switch: dict[str, float] = {}  # the letters that change only for some years, or later, and their other value

    @classmethod
    def rows_of(cls, letters: set[str]) -> list[str]:
        return rows_for(letters)

    # Reading and solving ------------------------------------------------------------------------------------

    def _read(self, text: str) -> None:
        if isinstance(text, str) and "?" not in text and re.search(r"(?m)^[^#]*(dc\s*/\s*dt|c\u0307|\u010b)", text):
            text += "\nc = ?"  # a student who writes how consumption changes also asks for consumption
        super()._read(text)
        names = {x.name for x in self._lines}
        lost = [i for i in ("k*", "c*") if i not in names]
        if lost and {"k_dot", "c_dot"} <= names:  # the computer finds the steady state when the student leaves it out
            super()._read("\n".join([text, *(f"{i} = ?" for i in lost)]))

    def _solve(self) -> None:
        here = self._numbers
        if "ρ" in here and "n" in here and not here["ρ"] > here["n"]:
            raise ValueError(f"{RULE} Here, ρ is {typed(here['ρ'])} and n is {typed(here['n'])}.")
        if here.get("n", 0) + here.get("δ", 0) < 0:
            raise ValueError("n + δ cannot be below zero. Without it, capital per person has no steady state.")
        names = {x.name for x in self._lines}
        if "k_dot" in names and "c_dot" not in names:
            raise ValueError("dk/dt is there, but nothing says how the choice of the households changes. Add a line such as dc/dt = σ c (r − ρ), and c = ?")
        super()._solve()
        if self._switch:
            from pymacro103._live import Engine

            path = Engine(self._lines, here, self._plan(), self._needed()).path(here, here_until(self) + 1)
            fixed = {i for i in self._values if i.endswith("*") or i in ("k_G", "c_G", "det", "λ_1", "λ_2", "half_life")}
            self._values |= {i: v for i, v in path[0].items() if i in self._values and i not in fixed and i not in here}
            self._values |= {i: path[-1][i] for i in fixed}  # the steady state to which the economy goes in the end

    def _switch_words(self) -> set[str]:
        """lasts or begins, when this economy has a change that ends or begins later."""
        return {i for i in SWITCH if i in self._numbers} if self._switch else set()

    def _plan(self) -> dict:
        if "lasts" in self._numbers and self._switch:
            return {i: {"first": 0, "last": "lasts", "rest": v} for i, v in self._switch.items()}
        if "begins" in self._numbers and self._switch:
            return {i: {"first": "begins", "last": eq.ALWAYS, "rest": v} for i, v in self._switch.items()}
        return {}

    def _flow_arms(self):
        """The saddle path as the computer finds it, without the closed forms of the book."""
        return eq.flow_of(self._lines, self._numbers, self._needed()).arms(self._numbers)

    # A change for some years, or one that comes later --------------------------------------------------------

    def change(self, *lines: str, name: str | None = None, lasts: int | None = None, begins: int | None = None, **new):
        """A copy of the economy with other numbers or another equation. The first economy stays as it is.

        islandia.change(discount_rate=0.03)               people become more patient, today and for good
        islandia.change(k0=12)                            a war destroys half of the capital
        islandia.change(productivity=1.2)                 better technology
        islandia.change("dk/dt = y - n k - c - 0.1")      another equation

        Two more arguments say when a change ends, or when it begins. Everybody knows this today:

        islandia.change(discount_rate=0.06, lasts=10)     ten impatient years, and then 0.04 again
        islandia.change(productivity=1.2, begins=10)      people learn today about a better technology in ten years

        The economy starts with the capital of before, because capital cannot jump. Consumption can.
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
        if "k" in letters:
            raise ValueError("k0 is the capital of year 0, so it has no end and no later beginning. Leave out lasts= and begins=, or k0=.")
        first = self._with({i for i in letters if i in self.optional})
        first = first._added(word, first._number(word, years))
        made = super(Ramsey, first).change(name=name, **new)
        made._switch = {i: first._numbers[i] for i in letters if abs(made._numbers[i] - first._numbers[i]) > 1e-12}
        made._solve()
        until = f"for {years} year{'' if years == 1 else 's'}" if word == "lasts" else f"from year {years} on"
        made.name = name or f"{made.name}, {until}"
        return made

    def _added(self, letter: str, value: float) -> Ramsey:
        """The same economy with one more number that does nothing yet."""
        made = copy.copy(self)
        note = type(self).meaning[letter]
        made._read(f"{letter} = {typed(value)}   # {note}\n{self._text()}")
        return made

    def _own_names(self, numbers: dict[str, object]) -> dict[str, object]:
        """The share of labor and the share of capital are two names for one choice."""
        numbers = dict(numbers)
        for mine, other in (("capital_share", ("labor_share", "alpha", "α")), ("α", ("capital_share",))):
            if mine in self._numbers:
                for i in other:
                    if i in numbers and isinstance(numbers[i], (int, float)):
                        numbers[mine if mine != "α" else "labor_share"] = 1 - numbers.pop(i)
                    elif i in numbers and isinstance(numbers[i], (list, tuple)):
                        numbers[mine if mine != "α" else "labor_share"] = [1 - v for v in numbers.pop(i)]
        return super()._own_names(numbers)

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

    def python(self, years: int | None = None, **months) -> Code:
        """The Python program that does the same calculation with SciPy, without this library."""
        from pymacro103.models.ramseycode import program

        years = self._how_long(years, months)
        if self._switch:
            raise ValueError("The Python program is for a change that lasts forever. Leave out lasts= and begins=.")
        return Code(program(self, 100 if years is None else int(years)))

    # What the graphs share -----------------------------------------------------------------------------------

    def _plot(self, graph, x, y) -> Graph:
        graph = graph.replace("_", " ").replace("-", " ").lower() if isinstance(graph, str) else graph
        if x is None and y is None and graph != "data":
            whole = None if self._as_taught() else self._library() or self._completed()
            if whole is not None:
                return self._also_typed(whole._plot(graph, None, None), whole)
            if not {"k_dot", "c_dot"} <= set(self._values):
                raise ValueError("The graphs of this model need both equations of motion. Add the lines dk/dt = … and dc/dt = …, or draw one of your equations with .plot(x=\"k\", y=\"y\").")
            graph = graph or next(iter(self.graphs))
            if graph in self.graphs:
                self._need(graph, *self.lines_of.get(graph, ()))
                return self._key_graph(graph)
        made = Model._plot(self, graph, x, y)
        return made

    def _completed(self) -> Ramsey | None:
        """A typed economy with the lines that the student left out, when every line of the student is one of the book."""
        own = {x.name for x in self._lines if x.name and not x.is_number and not x.is_open}
        if not {"k_dot", "c_dot"} <= own:
            return None
        rows = rows_for(set(self._numbers))
        asked = {x.name for x in self._lines if x.is_open}
        text = "\n".join(row for row in self._text().splitlines() if row.partition(" = ")[0] not in asked)
        more = [row for row in rows if eq.dotted(row.partition(" = ")[0]) not in own]
        before = self._before and self._before._completed()
        if self._before and before is None:
            return None
        made = copy.copy(self)
        try:
            made._read("\n".join([text, *more]))
        except (eq.EquationError, ValueError):
            return None
        made._before = before
        return made if made._as_taught() else None

    def _letters_of(self, d: Drawing, *sources: str) -> list[str]:
        found = d.needs(*sources)
        return [i for i in d.now_numbers if i in found or i in SWITCH]

    def _drawn(self, year: int | None = None) -> Drawing:
        return Drawing(self, plan=self._plan(), year=year)

    def _end(self, d: Drawing, letter: str) -> dict:
        """A letter with a star in the end: after a change for some years, it is the one of before."""
        return d.now(letter, start=list(self._switch)) if "lasts" in d.now_numbers and self._switch else d.now(letter)

    def _dashed(self, d: Drawing) -> object:
        """What the dashed lines are: the ones of before, which also come back, or which stay for some years."""
        if "lasts" in self._switch_words():
            return words("dashed: before the change, and again from year ", d.now("lasts"))
        return words("dashed: until year ", d.now("begins")) if "begins" in self._switch_words() else "dashed: before the change"

    # The graphs ----------------------------------------------------------------------------------------------

    def _phase_lines(self, d: Drawing, high: object, height: list, field: bool = True) -> tuple:
        """The two lines on which one of the variables does not change, the saddle path, and the arrows between them."""
        dark = {"even": False, "rides": False, "straight": False}
        with d.part("lines"):
            still_k = d.pair("", "c + k_dot", "c + k_dot", "k", (0, high), height[1], BLUE, "k̇ = 0", "k = %{x:.3~g}<br>capital stands still at c = %{y:.3~g}", pivot=d.start("k*"), **dark)
            path = d.pair("", "c", "c", "k", (0, high), height[1], GUESS, "saddle path", "k = %{x:.3~g}<br>saddle path: c = %{y:.3~g}", pivot=d.now("k"), **dark)
            new, old = d.now("k*"), d.start("k*")
            tall = [0, height[1]]
            of = d.old([old, old], tall, ([new, new], tall), INK, "ċ = 0<br>k* = %{x:.3~g}", visible=when(d.shift, True, False))
            d.line([new, new], tall, INK, "ċ = 0<br>k* = %{x:.3~g}", width=2.4)
        gap, small = calc("-", new, old), calc("*", high, 0.004)
        d.told("ċ = 0", INK, gap, small, across=True)
        with d.part("tags"):
            seen = if_positive(calc("-", calc("size", gap), calc("*", high, 0.035)), True, False)
            left = if_positive(gap, -1, 1)
            d.note(new, height[1], "ċ = 0", INK, yanchor="top", xanchor=if_positive(left, "right", "left"), xshift=if_positive(left, -5, 5))
            d.old_name(of, old, height[1], "before", INK, yanchor="top", xanchor=if_positive(left, "left", "right"), xshift=if_positive(left, 5, -5))
            d.layout["annotations"][-1]["visible"] = seen
            del d.layout["annotations"][-1]["of"]
            low = calc("*", high, 0.985)
            above = calc("-", d.now("c", at={"k": low}), d.now("c + k_dot", at={"k": low}))
            d.note(high, d.now("c + k_dot", at={"k": high}), "k̇ = 0", BLUE, xanchor="left", xshift=6)
            d.note(high, calc("least", d.now("c", at={"k": high}), calc("*", height[1], 0.97)), "saddle<br>path", GUESS, xanchor="left", align="left", xshift=6, yshift=if_positive(above, 6, -6))
        if field:
            with d.part("field"):
                self._field(d, high, height)
        return still_k, path

    @staticmethod
    def _field(d: Drawing, high: object, height: list) -> None:
        """Small gray arrows: where capital and consumption go in each of the four parts of the picture."""
        across, up = calc("*", high, 0.055), calc("*", height[1], 0.085)
        rest = d.now("k*")
        for part, share in ((0.45, 1), (0.45, -1), (1.55, 1), (1.55, -1)):
            k = calc("*", rest, part) if part < 1 else calc("+", rest, calc("*", calc("-", high, rest), 0.62))
            still = d.now("c + k_dot", at={"k": k})
            c = calc("+", still, calc("*", calc("-", height[1], still), 0.5)) if share > 0 else calc("*", still, 0.34)
            at = {"k": k, "c": c}
            goes_k, goes_c = (calc("side", d.now(i, at=at), 0) for i in ("k_dot", "c_dot"))
            for x, y in (([k, calc("+", k, calc("*", across, goes_k))], [c, c]), ([k, k], [c, calc("+", c, calc("*", up, goes_c))])):
                d.arrow(x, y, GRAY, 1)
                d.data[-1]["line"], d.data[-1]["long"] = {"color": GRAY, "width": 1.6}, 1e-6
                d.data[-1]["marker"] |= {"size": [0, 9], "standoff": [0, 0]}

    def _sizes(self, d: Drawing) -> tuple[object, list]:
        """The two axes: they hold the steady states and the start, and grow when a slider moves them."""
        rest, first = d.value_of(d.start("k*")), d.start_numbers["k"]
        high = level(2.1 * max(rest, 0.6 * first), calc("*", calc("most", d.now("k*"), d.now("k")), 1.25))
        at = [d.now(i, at={"k": high}, **more) for i in ("c + k_dot", "c") for more in ({}, {"start": True})]
        base = max(d.value_of(d.start("c + k_dot", at={"k": 2.1 * max(rest, 0.6 * first)})), d.value_of(d.start("c*")))
        need = calc("max", [*at[:1], *at[2:3], d.now("c*"), d.now("c", year=0)])
        return high, [0, level(1.28 * base, calc("*", need, 1.08))]

    def _draw_phase(self) -> Graph:
        """The phase diagram: Figures 3.1 to 3.3, 3.5, 3.7, and 3.8."""
        d = self._drawn(0)
        letters = self._letters_of(d, "c", "k*", "c*", "k_dot", "c_dot")
        d.shift = [*letters, "equation"]
        d.brief = True
        high, height = self._sizes(d)
        still_k, path = self._phase_lines(d, high, height)
        years = self.years
        k0, c0, k1, c1 = d.start("k", year=0), d.start("c", year=0), d.now("k", year=0), d.now("c", year=0)
        at = {"year": CLOCK}
        with d.part("path"):
            d.line(d.years(years, "k"), d.years(years, "c"), ALONG, "k = %{x:.3~g}<br>c = %{y:.3~g}<br>the path of the economy", width=3.6)
            half = half_way(d, years)  # the head stands in the middle of the way, where it does not cover the steady state
            d.arrow(*([d.now(i, year=calc("-", half, 1)), d.now(i, year=half)] for i in ("k", "c")), ALONG, 1)
            d.data[-1]["long"] = 1e-6
        with d.part("was"):
            d.old_dot(k0, c0, (k1, c1), INK, words("k = ", k0, "<br>c = ", c0))
            d.arrow([k0, k1], [c0, c1], QUIET, 1)
            d.data[-1]["line"] = {"color": QUIET, "width": 2.4, "dash": "dot"}
        with d.part("rest"):
            what = "the lines of these years cross here" if "lasts" in self._switch_words() else "steady state"
            d.mark(d.now("k*"), d.now("c*"), hover=words(f"{what}<br>k* = ", d.now("k*"), "<br>c* = ", d.now("c*")))
        with d.part("point"):
            d.dot(d.now("k", **at), d.now("c", **at), color=ALONG, hover=words("year ", CLOCK, "<br>k = ", d.now("k", **at), "<br>c = ", d.now("c", **at)))
        d.layout["xaxis"] = axis("Capital per person, k", range=[0, high])
        d.layout["yaxis"] = axis("Consumption per person, c", range=height)
        d.layout["margin"] |= {"r": 66}
        d.legend = [
            {"mark": "line", "text": "k̇ = 0: capital stands still", "color": BLUE, "show": True},
            {"mark": "line", "text": "ċ = 0: consumption stands still", "color": INK, "show": True},
            {"mark": "line", "text": "saddle path", "color": GUESS, "show": True},
            {"mark": "line", "text": "the path of the economy", "color": ALONG, "traces": d.parts["path"][0]},
            {"mark": "dash", "text": self._dashed(d), "color": QUIET, "traces": [i for i in d.parts["lines"][0] if d.data[i].get("line", {}).get("dash") == "dash"]},
        ]
        if self._as_taught():
            phase_steps(self, d, still_k, path, high, height)
        speed, eats = d.now("k_dot", **at), d.now("c_dot", **at)
        near = both(*(calc("-", calc("*", self._end(d, i + "*"), 0.002), size(calc("-", d.now(i, **at), self._end(d, i + "*")))) for i in ("k", "c")))

        def way(x: object, up: str, down: str, small: object) -> dict:
            return if_positive(calc("-", size(x), small), if_positive(x, up, down), "stands still")

        k_goes, c_goes = way(speed, "grows", "falls", calc("*", d.now("k*"), 1e-5)), way(eats, "grows", "falls", calc("*", d.now("c*"), 1e-5))
        first = words(
            "Year ", CLOCK, ": capital is ", d.now("k", **at), " and consumption is ", d.now("c", **at), ". ",
            if_positive(near, "This is the steady state.", words("Capital ", k_goes, ", and consumption ", c_goes, ".")),
        )  # fmt: skip
        ends = self._end(d, "k*"), self._end(d, "c*")
        jumps = words("consumption ", if_positive(differ(c1, c0, 1e-6), words("jumps ", if_positive(calc("-", c1, c0), "up", "down"), " from ", c0, " to ", c1), "does not jump"), " in year 0")
        tell = [words(jumps, ", and in the steady state ", goes(d, "capital", ends[0], d.start("k*")), " and ", goes(d, "consumption", ends[1], d.start("c*")))]
        still = if_positive(
            calc("-", calc("*", d.now("k*"), 1e-4), size(calc("-", d.now("k"), d.now("k*")))),
            "This economy does not move. Lower ρ, so that people become more patient, and then press Play. Why does consumption fall first?",
            "Press Play to follow the economy along the saddle path. Then lower ρ. Why does consumption fall first?",
        )  # fmt: skip
        return self._ended(d.finish(
            words("The phase diagram of ", d.place()),
            d.story([], letters, still, [], first, tell), d.sliders(letters),
            [*d.equation("k_dot"), *d.equation("c_dot"), *d.equation("k*")],
            "the economy jumps to the saddle path, and then it moves along it", clock={"last": years, "unit": "year", "pace": 110}, height=430,
        ))  # fmt: skip

    @staticmethod
    def _ended(made: Graph) -> Graph:
        """What the graph says when ρ is not above n any more."""
        made._picture.story["answer"] = {"$": "value", "of": "c"}
        made._picture.story["none"] = f"{RULE} Move ρ up or n down."
        return made

    def _draw_others(self) -> Graph:
        """Paths that do not lead to the steady state: Figure 3.6. A slider chooses the first consumption."""
        if self._switch:
            raise ValueError("This graph is for an economy whose numbers stay. Leave out lasts= and begins=.")
        first = 1.12 * self["c"]
        d = Drawing(self, text=lambda m: f"{m._text()}\nguess = {typed(float(f'{first:.3g}'))}   # your first consumption, c(0)")
        letters = ["guess", *self._letters_of(d, "c", "k*", "k_dot", "c_dot")]
        d.shift = [*letters, "equation"]
        d.brief = True
        high, height = self._sizes(d)
        self._phase_lines(d, high, height)
        k0, right, mine = d.now("k"), d.now("c"), d.now("guess")
        far = calc("*", high, 1.02)

        def trail(of: str, c: object, years: int = 200) -> dict:
            return {"$": "trail", "of": d.tree(of, ("years gone",)), "k": k0, "c": c, "years": years, "most": far}

        with d.part("others"):
            for part in (0.55, 0.8, 0.94, 1.06, 1.25, 1.5):
                c = calc("*", right, part)
                d.line(trail("k", c), trail("c", c), GRAY, "", width=1.5)
        with d.part("mine"):
            x, y = trail("k", mine), trail("c", mine)
            d.line(x, y, ALONG, "k = %{x:.3~g}<br>c = %{y:.3~g}<br>your path", width=3.6)
            d.dot(calc("last", x), calc("last", y), color=ALONG, hollow=True, hover=words("the end of your path<br>k = ", calc("last", x), "<br>c = ", calc("last", y)))
        d.dot(k0, mine, "your c(0)", if_positive(calc("-", mine, right), "top left", "bottom left"), ALONG, words("your first consumption: ", mine))
        d.dot(k0, right, color=GUESS, hover=words("the right first consumption: ", right))
        d.mark(d.now("k*"), d.now("c*"), hover=words("steady state<br>k* = ", d.now("k*"), "<br>c* = ", d.now("c*")))
        d.layout["xaxis"] = axis("Capital per person, k", range=[0, high])
        d.layout["yaxis"] = axis("Consumption per person, c", range=height)
        d.layout["margin"] |= {"r": 66}
        d.legend = [
            {"mark": "line", "text": "your path", "color": ALONG, "show": True}, {"mark": "line", "text": "saddle path", "color": GUESS, "show": True},
            {"mark": "line", "text": "other first values", "color": GRAY, "show": True}, {"mark": "line", "text": "k̇ = 0", "color": BLUE, "show": True}, {"mark": "line", "text": "ċ = 0", "color": INK, "show": True},
        ]  # fmt: skip
        gone = calc("/", calc("sum", calc("above", 1e9, trail("k", mine))), 10)
        gap = calc("-", mine, right)
        close = calc("-", calc("*", right, 2e-3), size(gap))
        out = calc("round", gone)
        too_much = words("You start with c = ", mine, ", which is too much. The saddle path begins at ", right, ". Consumption grows for a while, but capital runs out after about ", out, " years, and then nobody can consume. No plan can end like this.")
        too_little = words("You start with c = ", mine, ", which is too little. The saddle path begins at ", right, ". Capital grows beyond its steady state, and consumption falls towards zero. People save for a future that they never enjoy, so this path breaks the transversality condition.")
        very = words("You start with c = ", mine, ", almost exactly on the saddle path. Even so, a very small mistake grows with the years, because one eigenvalue is above zero: λ₂ = ", d.now("λ_2") if "λ_2" in d.names else "", ".")
        text = if_positive(close, very, if_positive(gap, too_much, too_little))
        made = d.finish(
            words("Only one first consumption leads to the steady state, ", d.place()),
            d.story([], letters, "", [], text, []), d.sliders(letters), [*d.equation("k_dot"), *d.equation("c_dot")],
            "all paths obey both equations of motion, and only the transversality condition chooses one of them", height=430,
        )  # fmt: skip
        made._picture.story["inputs"] = []
        return self._ended(made)

    def _panel(self, d: Drawing, y: str, panel: str, years: int, rest: str | None = None, room: float = 1.25) -> None:
        end = None if rest is None or rest not in d.names else self._end(d, rest)
        d.time([y], years, panel=panel, rest=end, room=room)
        for a in d.layout["annotations"]:
            if a.get("yref") == "y" + panel and not isinstance(a["text"], str):
                a["text"] = ""  # "steady state": the key names the dotted line once
            elif a.get("yref") == "y" + panel and a["text"] == "steady state":
                a["text"] = ""

    def _over_time(self, d: Drawing, last: int) -> tuple[object, list]:
        """The words for the two graphs over the years."""
        c0, c1 = d.start("c", year=0), d.now("c", year=0)
        jump = differ(c1, c0, 1e-6)
        if d.named:
            first = words("In year 0, ", THE_NAME, " consumes ", c1, " for each person. After ", last, " years, it is ", d.now("c", year=last), ".")
            tell = [words(goes(d, "consumption in year 0", c1, c0), ", ", goes(d, f"and after {last} years it", d.now("c", year=last), d.start("c", year=last)))]
            return first, tell
        first = if_positive(
            calc("-", size(calc("-", d.now("k"), self._end(d, "k*"))), calc("*", d.now("k*"), 1e-4)),
            words("Capital starts at ", d.now("k"), ", and in the steady state it is ", self._end(d, "k*"), "."), "The economy is in its steady state.",
        )  # fmt: skip
        tell = [words("consumption ", if_positive(jump, words("jumps from ", c0, " to ", c1), "does not jump"), f" in year 0, and after {last} years it is ", d.now("c", year=last), " instead of ", d.start("c", year=last))]
        return first, tell

    def _draw_over_time(self) -> Graph:
        """Capital, consumption, output, and the saving rate over the years."""
        d = self._drawn()
        letters = self._letters_of(d, "c", "k*", "k_dot", "c_dot")
        d.shift, d.timed = [*letters, "equation"], True
        years = self.years
        for y, panel, rest in (("k", "", "k*"), ("c", "2", "c*"), ("y", "3", "y*"), ("s", "4", "s*")):
            self._panel(d, y, panel, years, rest)
        for i, one in (("", "k"), ("2", "c"), ("3", "y"), ("4", "s")):  # the panels have full names, and a phone has no room for both
            d.layout["yaxis" + i]["title"]["text"] = one
        solid = [i for i, t in enumerate(d.data) if t["line"]["color"] == BLUE and "dash" not in t["line"]] if not d.named else []
        d.four_panels(
            [("Capital", "per person, k"), ("Consumption", "per person, c"), ("Output", "per person, y"), ("Saving rate", "s = 1 − c/y")],
            [("line", THE_NAME if d.named else "now", BLUE), ("dash", self._before.place if d.named and self._before else "without the change", QUIET), ("dots", "steady state", INK)],
        )  # fmt: skip
        d.legend[0] |= {"show": True, "traces": solid} if solid else {"show": True}
        if self._as_taught() and not d.named:
            paths_steps(self, d, years)
        first, tell = self._over_time(d, years)
        made = d.finish(
            words(d.place() if d.named else "", if_positive(1, "", "") if d.named else "", " and " if d.named else "", self._before.place if d.named and self._before else words("The transition of ", d.place())),
            d.story([], letters, "Move ρ, σ, or k₀. Which of the four lines jumps in year 0, and which ones cannot?", [], first, tell),
            d.sliders(letters), [], "capital cannot jump, so output cannot jump either", height=520,
        )  # fmt: skip
        return self._ended(made)

    def _draw_prices(self) -> Graph:
        """The market economy: the interest rate and the wage over the years. Its path is the one of the planner."""
        d = self._drawn()
        letters = self._letters_of(d, "c", "r", "w", "k*")
        d.shift, d.timed, d.brief = [*letters, "equation"], True, True
        years = self.years
        self._panel(d, "r", "", years, None)
        end = self._end(d, "ρ")
        d.line([0, years], [end, end], INK, width=1.4, dash="dot")
        d.note(years, end, "r = ρ", INK, xanchor="right", yanchor="top", yshift=-3)
        self._panel(d, "w", "2", years, None)
        d.two_panels()
        d.layout["yaxis"]["title"]["text"], d.layout["yaxis2"]["title"]["text"] = "Interest rate, r", "Wage, w"
        d.layout["margin"] |= {"r": 20}
        r0, r1, w0, w1 = d.start("r", year=0), d.now("r", year=0), d.start("w", year=0), d.now("w", year=0)
        first = words("Firms pay each factor its marginal product. In year 0, the interest rate is ", calc("*", r1, 100), " percent, and the wage is ", w1, ". In the steady state, the interest rate is equal to the discount rate, ", calc("*", end, 100), " percent.")
        tell = [words(goes(d, "the interest rate in year 0", calc("*", r1, 100), calc("*", r0, 100)), " percent, and ", goes(d, "the wage in year 0", w1, w0), ". ", instead(f"After {years} years, the wage", d.start("w", year=years), d.now("w", year=years)))]
        return self._ended(d.finish(
            words("The interest rate and the wage in ", d.place()),
            d.story([], letters, "Lower k₀. Who gains when capital is scarce, the owners of capital or the workers?", [], first, tell),
            d.sliders(letters), [*d.equation("r"), *d.equation("w")], "the market economy follows the same path as the planner",
        ))  # fmt: skip

    def _draw_euler(self) -> Graph:
        """The Euler equation: consumption grows when capital is scarce, and falls when there is too much of it."""
        d = self._drawn()
        rest = d.now("k*")
        k0 = d.start_numbers["k"]
        high = level(2.1 * max(d.value_of(d.start("k*")), 0.6 * k0), calc("*", calc("most", rest, d.now("k")), 1.25))
        low = calc("*", high, 0.06)
        top = level(max(0.04, 1.5 * d.value_of(d.start("g_c"))), calc("*", calc("most", d.now("g_c"), 0), 1.15))
        bottom = calc("*", level(0.02, calc("*", d.now("g_c", at={"k": high}), -1.2)), -1)
        made = d.curve(
            "k", "g_c", ends=(low, high), height=[bottom, top], title=words("The Euler equation in ", d.place()), reasons=REASONS["euler"],
            still="Where does consumption stop growing? Move σ. Which point of the curve does not move?",
            first=words("With k = ", d.now("k"), ", an investment pays r = ", calc("*", d.now("r"), 100), " percent, and people discount the future by ρ = ", calc("*", d.now("ρ"), 100), " percent. So their consumption ", if_positive(calc("-", size(d.now("g_c")), 5e-6), words(if_positive(d.now("g_c"), "grows", "falls"), " by ", calc("*", size(d.now("g_c")), 100), " percent a year."), "stands still.")),
        )  # fmt: skip
        note = Drawing(self)
        note.mark(rest, 0, hover=words("steady state<br>k* = ", rest, "<br>consumption stands still"))
        note.note(rest, 0, words("k* = ", rest), INK, yanchor="bottom", xanchor="left", yshift=5, xshift=4)
        for t in note.data:
            for key in ("twin", "key", "long"):
                t.pop(key, None)
        p = made._picture
        p.data += note.data
        p.layout["annotations"] += note.layout["annotations"]
        p.layout["yaxis"]["title"] = {"text": "Growth rate of consumption, ċ/c", "standoff": 8}
        p.equations = [*d.equation("r"), *d.equation("g_c")]
        p.subtitle = "consumption grows as long as the interest rate is above the discount rate"
        return self._ended(made)

    def _draw_golden_rule(self) -> Graph:
        """The steady state that people choose, and the one with the highest consumption."""
        if self._switch:
            raise ValueError("This graph compares steady states, so it needs numbers that stay. Leave out lasts= and begins=.")
        d = self._drawn()
        letters = self._letters_of(d, "k_G", "k*", "c*")
        d.shift = [*letters, "equation"]
        rest, eats, gold, best = (d.now(i) for i in ("k*", "c*", "k_G", "c_G"))
        there = if_positive(gold, True, False)
        g0 = d.value_of(d.start("k_G"))
        base = 1.35 * (g0 if g0 == g0 else 5 * d.value_of(d.start("k*")))
        high = level(base, calc("*", if_positive(gold, calc("most", gold, rest), calc("*", rest, 3)), 1.2))
        line = d.now("c + k_dot", at={"k": high})
        height = [0, level(1.2 * max(d.value_of(d.start("c_G")) if g0 == g0 else 0, d.value_of(d.start("c*"))), calc("*", if_positive(gold, best, line), 1.12))]
        d.pair("", "c + k_dot", "c + k_dot", "k", (0, high), height[1], BLUE, "consumption that lasts", "k = %{x:.3~g}<br>c = %{y:.3~g}", straight=False, even=False, rides=False, pivot=rest)
        for x, y, x0, y0, color in ((rest, eats, d.start("k*"), d.start("c*"), INK), (gold, best, d.start("k_G"), d.start("c_G"), GAP)):
            seen = {} if color == INK else {"visible": there}
            d.old_dot(x0, y0, (x, y), color, symbol="square", **({} if color == INK else {"visible": if_positive(x0, True, False)}))
            d.line([x, x], [0, y], color, width=1.4, dash="dot", **seen)
            d.mark(x, y, color=color, hover=words("the steady state" if color == INK else "the golden rule", "<br>k = ", x, "<br>c = ", y), **seen)
        d.note(rest, 0, words("k* = ", rest), INK, yanchor="bottom", xanchor="left", xshift=4, yshift=3)
        d.note(gold, 0, if_positive(gold, words("k<sub>G</sub> = ", gold), ""), GAP, yanchor="bottom", xanchor="left", xshift=4, yshift=3)
        d.layout["xaxis"] = axis("Capital per person in the steady state, k", range=[0, high])
        d.layout["yaxis"] = axis("Consumption in the steady state, c", range=height)
        d.layout["margin"] |= {"r": 30}
        more = calc("*", calc("-", calc("/", best, eats), 1), 100)
        first = if_positive(gold, words(
            "People choose k* = ", rest, " and consume ", eats, " in the steady state. The golden rule, k", "_G = ", gold, ", would give ", calc("round", more), " percent more consumption. But the way there needs years of low consumption, and with ρ above n, the higher consumption of later is not worth it.",
        ), words("People choose k* = ", rest, " and consume ", eats, ". With this n, more capital always means more consumption, so the golden rule has no highest point."))  # fmt: skip
        tell = [words(goes(d, "capital in the steady state", rest, d.start("k*")), ", and ", goes(d, "consumption", eats, d.start("c*")))]
        return self._ended(d.finish(
            words("The steady state and the golden rule in ", d.place()),
            d.story([], letters, "Move ρ towards n. What happens to the distance between the two points?", [], first, tell),
            d.sliders(letters), [*d.equation("k*"), *d.equation("k_G")], "the modified golden rule f′(k*) = ρ, and the golden rule f′(k_G) = n" if "δ" not in d.now_numbers else "the modified golden rule f′(k*) = ρ + δ, and the golden rule f′(k_G) = n + δ",
        ))  # fmt: skip

    def _draw_data(self) -> Graph:
        return data_path_graph(self)


def here_until(model: Ramsey) -> int:
    """The number of years after which nothing changes any more."""
    return int(max(model._numbers.get(i, 0) for i in SWITCH))


def typed_text(text: str) -> str:
    """A student writes k0 = 8 for the start of k, as the book does."""
    if not isinstance(text, str):
        return text
    return re.sub(r"(^|[,;\n])(\s*)k_?0(\s*=)", r"\1\2k\3", own_letters(Ramsey, text))


def ramsey(
    capital_share: float = Usual(1 / 3), discount_rate: float = Usual(0.04), population_growth: float = Usual(0.01), intertemporal_elasticity: float = Usual(1),
    productivity: float = Usual(1), k0: float | None = None, depreciation_rate: float | None = None, *, labor_share: float | None = None, name: str | None = None,
    country: str | None = None, start: int | None = None, end: int | None = None, data: object = None,
) -> Ramsey:  # fmt: skip
    """The Ramsey model of Chapter 3: an economy in which households choose how much to save.

    islandia = pm.ramsey(k0=8)                         capital starts at a third of its steady state
    islandia.plot()                                    the phase diagram, with a slider for each number
    islandia.plot("other paths")                       what happens with another first consumption
    islandia.plot("over time")                         capital, consumption, output, and the saving rate over the years

    pm.ramsey().change(discount_rate=0.03).plot()              people become more patient
    pm.ramsey().change(discount_rate=0.03).plot(steps=True)    the same change, step by step
    pm.ramsey().change(discount_rate=0.06, lasts=10).plot()    ten impatient years, and everybody knows when they end
    pm.ramsey().change(productivity=1.2, begins=10).plot()     news today about a better technology in ten years

    With true data:

    korea = pm.ramsey(country="South Korea", start=1970)       the numbers of South Korea
    korea.plot("data")                                         the path of the model beside the income in the data
    korea.sources()                                            where each number comes from

    capital_share: the part of income that goes to capital. The book writes 1 − α, because its α in this chapter is the share of labor.
    discount_rate: ρ, how much less a year from now counts, such as 0.04. It has to be higher than population growth.
    population_growth: n, such as 0.01 for 1 percent a year
    intertemporal_elasticity: σ, how easily people move consumption between years. With 1, utility is the logarithm of consumption.
    productivity: A
    k0: capital per person in year 0. Without it, the economy starts in its steady state.
    depreciation_rate: δ, the part of capital that wears out each year. The book leaves it out, and so does this function without it.
    labor_share: α of the book. Write it in the place of capital_share if you like.
    name: the name of the economy
    country: a real country, such as "Bolivia" or "BOL". Then the data set the capital share, population growth, depreciation, productivity, and k0.
    start, end: the first and the last year of the data. Without them, all years since 1990.
    data: your own table, with the names and units of pm.data("variables").

    The graphs are "phase diagram", "other paths", "over time", "prices", "euler equation", and "golden rule". With a country, there is also "data".
    """
    if labor_share is not None and not isinstance(capital_share, Usual):
        raise ValueError("Write capital_share or labor_share, and not both. Together they are 1.")
    if country is not None or data is not None or start is not None or end is not None:
        refuse(country, data, capital_share=capital_share, labor_share=labor_share, population_growth=population_growth, productivity=productivity, k0=k0)
        real = Real(country, start, end, data)
        facts, note, derived = facts_of(real, depreciation_rate, discount_rate)
        real.fits(Ramsey, {i: v for i, v in facts.items()})
        wear = facts.get("δ") if depreciation_rate is None else depreciation_rate
        made = ramsey(
            facts["capital_share"], discount_rate, facts["n"], intertemporal_elasticity, facts["A"], facts["k"], wear, name=name or real.country,
        )  # fmt: skip
        return real.tell(made, {i: v for i, v in facts.items() if i != "δ" or depreciation_rate is None}, note, derived)
    share = {"capital_share": capital_share} if labor_share is None else {"α": labor_share}
    numbers = share | {"ρ": discount_rate, "n": population_growth, "σ": intertemporal_elasticity, "A": productivity} | ({} if depreciation_rate is None else {"δ": depreciation_rate})
    name = name or "Islandia"
    first = Ramsey.make(name, **numbers, k=1 if k0 is None else k0)  # every number is checked before the steady state needs it
    return first if k0 is not None else Ramsey.make(name, **numbers, k=first["k*"])


__all__ = ["Ramsey", "ramsey", "same_story", "typed_text"]
