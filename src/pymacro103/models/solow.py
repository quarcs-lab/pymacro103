"""The Solow model of Chapter 2 in continuous time: capital, the steady state, and the way there.

In the equations of this chapter, α is the share of CAPITAL in income. In the Ramsey model of Chapter 3, α is the share of labor. The
arguments have full names for this reason: capital_share means the same everywhere.
"""

from __future__ import annotations

from pymacro103._draw import Drawing
from pymacro103._facts import Real, Usual, refuse
from pymacro103._live import CLOCK, Graph, calc, if_positive, level, words
from pymacro103._look import BLUE, GAP, INK, QUIET, axis
from pymacro103._say import goes
from pymacro103._steps import change, instead, moves, one_by_one, size
from pymacro103.models._paths import in_other_words, panel_steps, path_beside_data, per_person_graph
from pymacro103.models._timed import LIMITS, MEANING, REACH, SHOWN, SYMBOLS, Timed
from pymacro103.models.solowdata import country_facts, incomes_graph
from pymacro103.models.solowsteps import REASONS, golden_rule_steps, growth_reasons, solow_steps

EFFECTIVE = "per effective worker"


def needed_of(letters: set[str]) -> str:
    """The rate at which capital has to grow only to stay the same for each worker."""
    return " + ".join(i for i in ("n", "g", "δ") if i in letters)


def rows_for(letters: set[str]) -> list[str]:
    rate = needed_of(letters)
    return [
        "y = A k^α",
        "c = (1 − s) y",
        f"dk/dt = s y − ({rate}) k",
        f"g_k = s y / k − ({rate})",
        *(["g_y = α g_k + g"] if "g" in letters else ["g_y = α g_k"]),
        f"k* = (s A / ({rate}))^(1 / (1 − α))",
        "y* = A (k*)^α",
        "c* = (1 − s) (y*)",
        f"k_G = (α A / ({rate}))^(1 / (1 − α))",
        "c_G = (1 − α) A k_G^α",
        f"β = (1 − α) ({rate})",
        "half_life = ln(2) / β",
    ]


class Solow(Timed):
    """Capital that people build with a constant part of their income."""

    function = called = "solow"
    keywords = ("α", "s", "n", "g", "δ", "A", "k")
    arguments = {"α": "capital_share", "s": "saving_rate", "n": "population_growth", "g": "technology_growth", "δ": "depreciation_rate", "A": "productivity", "k": "k0"}
    symbols = {"k": "k₀"} | SYMBOLS
    also = {"k0": "k", "k_0": "k"}
    example = "dk/dt = s y − (n + δ) k"
    positive = ("s", "A", "k", "α")
    parts = ("s", "δ", "n", "g")
    limits = LIMITS | {
        "α": (0.05, 0.95, "It is the part of income that goes to capital, so about a third is capital_share=1/3."),
        "s": (0.001, 0.99, "It is the part of income that people save, so 20 percent is saving_rate=0.2."),
        "n": (-0.03, 0.5, "It is a fraction, so 1 percent is population_growth=0.01."), "g": (0, 0.2, "It is a fraction, so 2 percent is technology_growth=0.02."),
        "δ": (0, 1, "It is a fraction, so 5 percent is depreciation_rate=0.05."),
    }  # fmt: skip
    optional = {"g": 0.0}
    meaning = {
        "α": "capital share, the part of income that goes to capital", "s": "saving rate", "n": "population growth", "g": "technology growth", "δ": "depreciation rate", "A": "productivity",
        "k": "capital per person", "y": "output per person", "c": "consumption per person", "k_dot": "change of capital per person", "g_k": "growth rate of capital per person",
        "g_y": "growth rate of output per person", "k*": "capital per person in the steady state", "y*": "output per person in the steady state",
        "c*": "consumption per person in the steady state", "k_G": "capital per person of the golden rule", "c_G": "consumption per person of the golden rule",
        "β": "speed of convergence, the part of the gap that closes in a year", "half_life": "years until half of the way to the steady state is done",
    } | MEANING  # fmt: skip
    shown = {"g_k": (r"\frac{\dot{k}}{k}", "k̇/k"), "g_y": (r"\frac{\dot{y}}{y}", "ẏ/y"), "k_G": ("k_G", "k<sub>G</sub>"), "c_G": ("c_G", "c<sub>G</sub>"), "half_life": (r"\text{half-life}", "half-life")} | SHOWN
    starts = {"k": ("k_0", "k<sub>0</sub>")}
    axis_names = {"half_life": "Half-life (years)", "g_k": "Growth rate of capital per person"}
    axes = (("k", "y"), ("s", "y*"), ("s", "k*"), ("s", "c*"), ("k", "g_k"), ("k", "g_y"), ("α", "half_life"), ("n", "y*"), ("A", "y*"), ("δ", "y*"))
    reach = REACH | {"α": (0.15, 0.7), "s": (0.02, 0.8), "n": (0.0, 0.04), "g": (0.0, 0.04), "δ": (0.01, 0.15), "A": (0.5, 2.0), "k": 3.0}
    graphs = {"diagram": "_draw_diagram", "over time": "_draw_over_time", "growth rates": "_draw_growth", "golden rule": "_draw_golden_rule", "per person": "_draw_per_person", "countries": "_draw_countries"}
    forever = ("k_G", "c_G", "β", "half_life")
    still = forever
    path_graph = "over time"
    columns = ("c",)
    main = "y"
    years = 100
    when = "steady state"
    worlds = ("countries",)
    real_letters = ("α", "s", "n", "δ", "A", "k")

    @classmethod
    def rows_of(cls, letters: set[str]) -> list[str]:
        return rows_for(letters)

    def _read(self, text: str) -> None:
        super()._read(text)
        self.graphs = {i: v for i, v in type(self).graphs.items() if i != "per person" or "g" in self._numbers}
        if "g" in self._numbers:
            self.meaning = {i: said.replace("per person", EFFECTIVE) if i not in ("g_y",) and said == type(self).meaning.get(i) else said for i, said in self.meaning.items()}

    def _solve(self) -> None:
        here = self._numbers
        if {"n", "δ"} <= here.keys() and not here["n"] + here["δ"] + here.get("g", 0) > 1e-12:
            raise ValueError("n + δ has to be above zero. Without it, capital per person grows without a steady state.")
        super()._solve()

    def _plot(self, graph, x, y) -> Graph:
        made = super()._plot(graph, x, y)
        named = graph.replace("_", " ").replace("-", " ") if isinstance(graph, str) else graph
        if "g" in self._numbers and x is None and y is None and named not in ("per person", "countries", "data"):
            return in_other_words(made, "per person", EFFECTIVE)
        return made

    # The graphs ---------------------------------------------------------------------------------------------

    def _rate(self, d: Drawing) -> str:
        return needed_of(set(d.now_numbers))

    def _draw_diagram(self) -> Graph:
        """The Solow diagram beside output over the years: Figures 2.4 and 2.6."""
        d = self._drawn(0)
        rate = self._rate(d)
        gain, loss = "s y", f"({rate}) k"
        letters = self._letters_of(d, "y", gain, loss)
        d.shift = [*letters, "equation"]
        new, old = d.now("k*"), d.start("k*")
        high = level(1.7 * max(d.value_of(old), d.start_numbers["k"]), calc("*", calc("most", new, d.now("k")), 1.12))
        d.timed = d.brief = True
        height, pairs = d.range([d.sweep("k", 0, high, i, start=True) for i in (gain, loss)], [d.sweep("k", 0, high, i) for i in (gain, loss)], 1.1), []
        for source, color, name in ((gain, BLUE, "investment"), (loss, INK, f"({rate}) k")):
            hover = f"k = %{{x:.3~g}}<br>{'investment' if color == BLUE else 'needed to keep k'} = %{{y:.3~g}}"
            pairs.append(d.pair("", source, source, "k", (0, high), height[1], color, name, hover, pivot=high if color == BLUE else 0, straight=color == INK, even=False, rides=False))
        spot = d.now(loss, at={"k": new})
        with d.part("was"):
            d.old_dot(old, d.start(loss, at={"k": old}), (new, spot), symbol="square", hover=words("steady state: k* = ", old))
        with d.part("tags"):  # the names of the two lines stand above the picture
            pass
        left = calc("-", new, calc("*", high, 0.5))
        with d.part("rest"):
            d.line([new] * 2, [0, spot], INK, width=1.4, dash="dot")
            d.mark(new, spot, hover=words("steady state<br>k* = ", new))
            d.note(new, 0, words("k* = ", new), yanchor="bottom", yshift=3, xanchor=if_positive(left, "right", "left"), xshift=if_positive(left, -4, 4))
        at = {"year": CLOCK}
        with d.part("gap"):
            d.line([d.now("k", **at)] * 2, [d.now(loss, **at), d.now(gain, **at)], GAP, words("change of capital: k̇ = ", d.now("k_dot", **at)), width=6)
        with d.part("point"):
            d.dot(d.now("k", **at), d.now(gain, **at), color=INK, hover=words("year ", CLOCK, "<br>k = ", d.now("k", **at)))
        d.layout["xaxis"] = axis("Capital per person, k", range=[0, high])
        d.layout["yaxis"] = axis("Per person and year", range=height)
        d.time(["y"], self.years, panel="2", clock=True, rest=self._end(d, "y*"))
        d.two_panels()
        d.layout["margin"] |= {"r": 20}
        d.legend = [
            {"mark": "line", "text": "investment, s y", "color": BLUE, "show": True}, {"mark": "line", "text": f"investment that keeps k the same, {loss}", "color": INK, "show": True},
            {"mark": "line", "text": "the change of capital, k̇", "color": GAP, "show": True}, {"mark": "dash", "text": self._dashed(d), "color": QUIET, "traces": [i for i, t in enumerate(d.data) if t.get("line", {}).get("dash") == "dash"]},
        ]  # fmt: skip
        takes = f"{'depreciation and new people' if 'g' not in d.now_numbers else 'depreciation, new people, and better technology'} need"
        if self._as_taught() and not self._switch:
            solow_steps(d, *pairs, (old, new), (d.start("y*"), d.now("y*")), high, height[1], loss, takes)
        plus, minus = d.now(gain, **at), d.now(loss, **at)
        net = calc("-", plus, minus)
        close = calc("-", calc("*", minus, 0.004), size(net))
        first = words(
            "Year ", CLOCK, ": investment adds ", plus, f" to capital per person, and {takes} ", minus, ". ",
            if_positive(close, "Capital per person does not change: this is the steady state.", words("The difference is k̇ = ", net, ", so capital per person ", if_positive(net, "grows.", "falls."))),
        )  # fmt: skip
        ends = self._end(d, "k*"), self._end(d, "y*")
        tell = [words(goes(d, "capital per person in the steady state", ends[0], old), ", and ", goes(d, "output per person", ends[1], d.start("y*")))]
        calm = calc("-", calc("*", d.now(loss, year=0), 0.004), size(calc("-", d.now(gain, year=0), d.now(loss, year=0))))
        still = if_positive(calm, "This economy does not move. Raise s, and then press Play: does output per person grow forever?", "Press Play to follow the economy. Then raise s: does output per person grow forever?")
        return d.finish(
            words("The Solow diagram of ", d.place()), d.story([], letters, still, [], first, tell), d.sliders(letters), [*d.equation("k_dot"), *d.equation("k*")],
            "capital grows as long as investment is above the investment that keeps k the same", clock={"last": self.years, "unit": "year", "pace": 110},
        )  # fmt: skip

    def _draw_over_time(self) -> Graph:
        """Capital, output, consumption, and the growth rate over the years."""
        d = self._drawn()
        letters = self._letters_of(d, "k_dot", "c", "g_k")
        d.shift, d.timed = [*letters, "equation"], True
        years = self.years
        self._four(d, [("k", "Capital", "per person, k", "k*"), ("y", "Output", "per person, y", "y*"), ("c", "Consumption", "per person, c", "c*"), ("100 g_k", "Growth of capital", "percent a year, k̇/k", None)], years)
        if self._as_taught() and not d.named and not self._switch:
            lasts = "In the long run, the growth rate of capital is zero again. This is a level effect, and no growth effect."
            panel_steps(
                d, {i: v for i, v in REASONS.items() if i in letters}, years, [("3", "c", "consumption"), ("4", "100 g_k", "the growth rate of capital")],
                "Capital was built in the past, so its line has no jump. Output is made with this capital, so it jumps only when productivity or the capital share is another one.",
                words(instead("Output per person", d.start("y", year=years), d.now("y", year=years)), ", and ", instead("consumption", d.start("c", year=years), d.now("c", year=years)), ". ", lasts),
                words("Without a change, output per person starts at ", d.start("y"), ", and its steady state is ", d.start("y*"), "."),
            )  # fmt: skip
        y0, y1 = d.start("y", year=0), d.now("y", year=0)
        first = if_positive(
            calc("-", size(calc("-", d.now("k"), self._end(d, "k*"))), calc("*", d.now("k*"), 1e-4)),
            words("Capital starts at ", d.now("k"), ", and in the steady state it is ", self._end(d, "k*"), ". Half of the way needs about ", d.now("half_life"), " years."), "The economy is in its steady state.",
        )  # fmt: skip
        tell = [words(goes(d, "output per person in year 0", y1, y0), ", and ", instead(f"after {years} years it", d.start("y", year=years), d.now("y", year=years)))]
        return d.finish(
            words("The transition of ", d.place()), d.story([], letters, "Raise s. Why does consumption fall first, and rise later?", [], first, tell), d.sliders(letters), [*d.equation("y*"), *d.equation("half_life")],
            "only capital has to wait: output follows capital, and consumption is a part of output", height=520,
        )  # fmt: skip

    def _draw_growth(self) -> Graph:
        """The growth rate of capital as the distance between a curve and a line: Figures 2.5 and 2.7."""
        d = self._drawn()
        rate = self._rate(d)
        letters = self._letters_of(d, "g_k")
        d.shift = [*letters, "equation"]
        new, old = d.now("k*"), d.start("k*")
        high = level(1.9 * max(d.value_of(old), d.start_numbers["k"]), calc("*", calc("most", new, d.now("k")), 1.15))
        low = calc("*", high, 0.03)
        needs = d.value_of(d.start(rate))
        top = level(max(3 * needs, 1.25 * d.value_of(d.start("s y / k"))), calc("*", calc("most", d.now("s y / k"), d.now(rate)), 1.2))
        d.pair("", "100 s y / k", "100 s y / k", "k", (low, high), calc("*", top, 100), BLUE, "investment for each unit of capital", "k = %{x:.3~g}<br>s y/k = %{y:.3~g} percent", straight=False, even=False, rides=False, pivot=new)
        d.pair("", f"100 ({rate})", f"100 ({rate})", "k", (low, high), calc("*", top, 100), INK, f"the line {rate}", "%{y:.3~g} percent", straight=True, rides=False)
        percent = lambda x: calc("*", x, 100)  # noqa: E731
        k, gain, loss = d.now("k"), percent(d.now("s y / k")), percent(d.now(rate))
        d.line([k, k], [loss, gain], GAP, words("growth of capital per person: ", percent(d.now("g_k")), " percent a year"), width=6)
        d.old_dot(old, percent(d.start(rate)), (new, loss), INK, symbol="square", hover=words("steady state: k* = ", old))
        d.mark(new, loss, hover=words("steady state<br>k* = ", new))
        d.note(new, loss, words("k* = ", new), INK, xanchor="left", yanchor="bottom", xshift=6, yshift=5)
        d.old_dot(d.start("k"), percent(d.start("s y / k")), (k, gain), BLUE, words("k = ", d.start("k")))
        d.dot(k, gain, color=INK, hover=words("the economy in year 0<br>k = ", k))
        d.layout["xaxis"] = axis("Capital per person, k", range=[0, high])
        d.layout["yaxis"] = axis("Percent a year", range=[0, calc("*", top, 100)])
        d.layout["margin"] |= {"r": 24}
        d.legend = [
            {"mark": "line", "text": "investment for each unit of capital, s y/k", "color": BLUE, "show": True}, {"mark": "line", "text": f"what each unit of capital needs, {rate}", "color": INK, "show": True},
            {"mark": "line", "text": "growth of capital per person", "color": GAP, "show": True}, {"mark": "dash", "text": self._dashed(d), "color": QUIET, "traces": [i for i, t in enumerate(d.data) if t.get("line", {}).get("dash") == "dash"]},
        ]  # fmt: skip
        g = percent(d.now("g_k"))
        near = calc("-", 0.005, size(g))
        first = if_positive(near, "The economy is in its steady state, so capital per person does not grow.", words("With k = ", k, ", capital per person ", if_positive(g, "grows", "falls"), " by ", size(g), " percent a year. The farther below the steady state, the faster it grows."))
        tell = [words(goes(d, "the growth rate in year 0", g, percent(d.start("g_k")), " percent"), ", and ", goes(d, "the steady state", new, old))]
        reasons = growth_reasons(d)
        if self._as_taught() and not d.named and not self._switch:
            one_by_one(d, words("The distance between the curve and the line is the growth rate of capital per person: ", percent(d.start("g_k")), " percent. It is zero where they cross, at k* = ", old, "."), [
                ([i], [("plain" if i == "k" else "turn" if i in ("n", "g", "δ") else "shift", words(_moved_line(i, rate)), words(_because(d, i, reasons[i]), "The growth rate goes from ", percent(d.start("g_k")), " to ", g, " percent, and the steady state from ", old, " to ", new, ". ", reasons[i][2]))])
                for i in letters if i in reasons
            ], words("Together, the growth rate is ", g, " percent, and the steady state is k* = ", new, "."))  # fmt: skip
        return d.finish(
            words("Why growth slows down in ", d.place()), d.story([], letters, "Lower k₀. Does a poorer economy grow faster? Then compare it with a rise in s.", [], first, tell), d.sliders(letters), [*d.equation("g_k"), *d.equation("k*")],
            "growth is the distance between the curve and the line, and diminishing returns bend the curve down", height=430,
        )  # fmt: skip

    def _draw_golden_rule(self) -> Graph:
        """Output and consumption in the steady state for every saving rate."""
        if self._switch:
            raise ValueError("This graph compares steady states, so it needs numbers that stay. Leave out lasts= and begins=.")
        d = Drawing(self)
        taught = self._as_taught() and not d.named
        if taught:
            golden_rule_steps(d)
        made = d.curves("s", ["y*", "c*"], title=words("The golden rule in ", d.place()))
        p = made._picture
        p.equations = [*d.equation("c*"), *d.equation("c_G")]
        p.layout["xaxis"]["title"] = {"text": "Saving rate, s", "standoff": 8}
        p.layout["yaxis"]["title"] = {"text": "Per person, in the steady state", "standoff": 8}
        p.story["still"] = "Which saving rate gives the highest consumption in the steady state?"
        p.subtitle = "the golden rule: f′(k_G) = " + self._rate(d) + ", which needs the saving rate s = α"
        gold, best = d.now("α"), d.now("c_G")
        note = Drawing(self)
        note.line([gold] * 2, [0, best], GAP, "", width=1.6, dash="dot")
        note.dot(gold, best, color=GAP, hover=words("golden rule: s = α = ", gold, "<br>c = ", best), symbol="diamond")
        note.note(gold, 0, words("golden rule: s = α = ", gold), GAP, yanchor="bottom", xanchor="left", xshift=5, yshift=3)
        for t in note.data:
            for key in ("twin", "key", "long"):
                t.pop(key, None)
        p.data += note.data
        p.layout["annotations"] += note.layout["annotations"]
        more = calc("-", d.now("s"), gold)
        near = calc("-", calc("*", best, 0.01), calc("-", best, d.now("c*")))  # rounded, both numbers can be the same
        p.story["first"] = if_positive(
            calc("-", 5e-4, size(more)), "This is the golden rule: no other saving rate gives more consumption in the steady state.",
            if_positive(near, words("This saving rate is close to the golden rule, s = α = ", gold, ", so consumption is almost at its highest."),
            if_positive(more, words("People save more than α = ", gold, ". This is too much: with a lower saving rate they could consume more in the steady state, and also in every year on the way there."),
                        words("People save less than α = ", gold, ". With a higher saving rate, consumption would be ", best, " in the steady state and not ", d.now("c*"), ". But they would have to consume less at first, so this economy is not inefficient."))),
        )  # fmt: skip
        return made

    def _draw_per_person(self) -> Graph:
        if "g" not in self._numbers:
            raise ValueError('This graph is for an economy with better and better technology, such as pm.solow(technology_growth=0.02).plot("per person"). Without it, the graph "over time" shows the numbers per person.')
        return per_person_graph(self, "k_dot", "c", "y", said="In the long run, output, consumption, and capital of a person all grow by g = ", why=" percent a year. Saving does not change this rate: it comes from outside the model.",
                                still="Raise s, and then raise g. Which change makes the lines steeper forever, and which one only moves them up?", equations=("k*", "y*"))  # fmt: skip

    def _draw_data(self) -> Graph:
        return path_beside_data(self, "k_dot", "y", still="Which part of the growth of this country comes from more capital? Then give the model technology_growth=0.02.")

    def _draw_countries(self, country: str | None = None) -> Graph:
        return incomes_graph(country or (self.true.country if self.true is not None else "Bolivia"), self._numbers.get("α", 1 / 3))


def _because(d: Drawing, letter: str, reason: tuple) -> object:
    return moves(d, letter, words(reason[0], ": ", change(d, letter), ". "), words(reason[1], ": ", change(d, letter), ". "))


def _moved_line(letter: str, rate: str) -> str:
    if letter == "k":
        return "Another place on the same curve"
    return f"Shift of the line {rate}" if letter in ("n", "g", "δ") else "Shift of the curve s y/k"


def solow(
    capital_share: float = Usual(1 / 3), saving_rate: float = Usual(0.2), population_growth: float = Usual(0.01), technology_growth: float | None = None, depreciation_rate: float = Usual(0.05),
    productivity: float = Usual(1), k0: float | None = None, *, name: str | None = None, country: str | None = None, start: int | None = None, end: int | None = None, data: object = None,
) -> Solow:  # fmt: skip
    """The Solow model of Chapter 2, in continuous time: people save a constant part of their income.

    islandia = pm.solow(k0=2)                             capital starts at about a third of its steady state
    islandia.plot()                                       the Solow diagram, with a slider for each number and a Play button
    islandia.plot("growth rates")                         why growth slows down
    islandia.plot("over time")                            capital, output, consumption, and the growth rate over the years

    pm.solow().change(saving_rate=0.3).plot()             people save more
    pm.solow().change(saving_rate=0.3).plot(steps=True)   the same change, step by step
    pm.solow().change(saving_rate=0.3, lasts=20).plot("over time")    they save more for 20 years only
    pm.solow().plot("golden rule")                        which saving rate gives the highest consumption?
    pm.solow(technology_growth=0.02).plot("per person")   growth that does not end

    With true data:

    korea = pm.solow(country="South Korea", start=1970)   the numbers of South Korea
    korea.plot("data")                                    the path of the model beside the income in the data
    korea.plot("countries")                               the steady state of the model beside the income of all countries
    korea.sources()                                       where each number comes from

    capital_share: α, the part of income that goes to capital. In the Ramsey model of Chapter 3, the book uses α for the share of labor.
    saving_rate: s, the part of income that people save and invest
    population_growth: n, such as 0.01 for 1 percent a year
    technology_growth: g, the growth rate of the technology that makes each worker more productive. Without it, technology stays the same. With it, k, y, and c are
        measured per effective worker, and k0 too.
    depreciation_rate: δ, the part of capital that wears out each year
    productivity: A
    k0: capital per person in year 0. Without it, the economy starts in its steady state.
    name: the name of the economy
    country: a real country, such as "Bolivia" or "BOL". Then the data set all numbers but depreciation.
    start, end: the first and the last year of the data. Without them, all years since 1990.
    data: your own table, with the names and units of pm.data("variables").

    pymacro102 has a Solow model too. There, time goes in steps of one year, and here it flows without steps. The steady state is the same. On the way
    there, the two differ a little, because here new capital works at once and not only in the next year.

    The graphs are "diagram", "over time", "growth rates", "golden rule", and "countries". With technology_growth, there is also "per person", and with a
    country, there is also "data".
    """
    if country is not None or data is not None or start is not None or end is not None:
        refuse(country, data, capital_share=capital_share, saving_rate=saving_rate, population_growth=population_growth, productivity=productivity, k0=k0)
        real = Real(country, start, end, data)
        facts, note, derived = country_facts(real, None if isinstance(depreciation_rate, Usual) else depreciation_rate)
        real.fits(Solow, facts)
        made = solow(facts["α"], facts["s"], facts["n"], technology_growth, facts["δ"], facts["A"], facts["k"], name=name or real.country)
        return real.tell(made, {i: v for i, v in facts.items() if i != "δ" or isinstance(depreciation_rate, Usual)}, note, derived)
    numbers = {"α": capital_share, "s": saving_rate, "n": population_growth, "g": technology_growth, "δ": depreciation_rate, "A": productivity}
    name = name or "Islandia"
    first = Solow.make(name, **numbers, k=1 if k0 is None else k0)  # every number is checked before the steady state needs it
    return first if k0 is not None else Solow.make(name, **numbers, k=first["k*"])


__all__ = ["Solow", "solow"]
