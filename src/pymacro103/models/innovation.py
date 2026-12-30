"""Growth from new ideas, Chapter 6: more kinds of goods, better goods, and an economy in which ideas become harder to find."""

from __future__ import annotations

import math

import numpy as np

from pymacro103._draw import Drawing
from pymacro103._facts import Usual
from pymacro103._live import Graph, calc, if_positive, level, pick, when, words
from pymacro103._look import ALONG, BLUE, GAP, GRAY, QUIET, axis
from pymacro103._say import goes, tenth
from pymacro103._steps import instead
from pymacro103.models._make import Book
from pymacro103.models._paths import lines_over_time, one_letter_steps, path_steps, several
from pymacro103.models._timed import LIMITS, MEANING, REACH, SHOWN, SYMBOLS, Timed

WHY = {
    "B": ("Research becomes more productive", "Research becomes less productive"),
    "L": ("More people live in this economy", "Fewer people live in this economy"),
    "ρ": ("People become less patient", "People become more patient"),
    "m": ("Firms can ask for a higher price", "Firms can only ask for a lower price"),
    "λ": ("Each new version of a good is better by more", "Each new version of a good is better by less"),
    "n": ("The population grows faster", "The population grows more slowly"),
    "β": ("New ideas become harder to find more quickly", "New ideas become harder to find more slowly"),
    "z": ("More people do research, and fewer people produce goods", "Fewer people do research, and more people produce goods"),
    "M": ("The economy starts with more ideas", "The economy starts with fewer ideas"),
}  # fmt: skip


def percent(x: object) -> dict:
    return calc("*", x, 100)


class Ideas(Book):
    """What the two models with a constant growth rate share: the market, and the best plan."""

    speak = "level"
    main = "g"
    shape = "curve"
    level_of: dict[str, str] = {}  # output in year 0 in the market and with the best plan

    def _told(self, d: Drawing) -> tuple[object, object]:
        g, best = d.now("g"), d.now("g_S")
        first = if_positive(
            calc("-", g, 1e-9), words("The market economy grows by ", percent(g), " percent a year, and the best plan by ", percent(best), " percent. ", self._verdict(d)),
            words("Research does not pay here, so nobody looks for ideas, and the market economy does not grow. ", if_positive(calc("-", best, 1e-9), words("The best plan would grow by ", percent(best), " percent a year."), "The best plan has no research either."))
        )  # fmt: skip
        tell = [words(goes(d, "growth of the market economy", percent(g), percent(d.start("g"))), " percent, and ", goes(d, "growth with the best plan", percent(best), percent(d.start("g_S"))), " percent")]
        return first, tell

    def _verdict(self, d: Drawing) -> object:
        return "The market has too little research."

    def _change_steps(self, d: Drawing, why: dict[str, str], x: str, what: str) -> None:
        if not self._as_taught() or d.named:
            return
        result = words(goes(d, "Growth of the market economy", percent(d.now("g")), percent(d.start("g"))), " percent, and ", goes(d, "growth with the best plan", percent(d.now("g_S")), percent(d.start("g_S"))), " percent. The new growth rate begins at once.")
        one_letter_steps(d, words("The market economy grows by ", percent(d.start("g")), " percent, and the best plan by ", percent(d.start("g_S")), " percent."), {i: (*WHY[i], v) for i, v in why.items()}, result, x, what)

    def _against(self, x: str, ends: tuple, title: str, why: dict[str, str], still: str, subtitle: str, head: str) -> Graph:
        """The growth rate of the market and of the best plan for every number of one letter."""
        d = Drawing(self)
        letters = d.needs("g", "g_S")
        d.shift = [i for i in letters if i != x] + ["equation"]
        low, high = ends
        base = max(d.value_of(d.start(f"100 {i}")) for i in ("g", "g_S"))
        far = [d.now(f"100 {i}", at={x: high}) for i in ("g", "g_S")]
        top = level(max(1.5 * base, 1.1 * max(d.value_of(i) for i in far)), calc("*", calc("most", calc("most", *far), d.now("100 g_S")), 1.05))
        several(d, x, [("100 g_S", "with the best plan", ALONG), ("100 g", "in the market economy", BLUE)], ends, (title, "Growth rate (percent a year)"), top)
        self._change_steps(d, why, x, "curves")
        first, tell = self._told(d)
        return d.finish(words(head, d.place()), d.story([], letters, still, [], first, tell), d.sliders(letters, (x,)), [*d.equation("g"), *d.equation("g_S")], subtitle, height=430)

    def _paths(self, why: dict[str, str], still: str, subtitle: str) -> Graph:
        """Output per person in the market economy and with the best plan. The best plan starts lower, because more people do research."""
        d = Drawing(self)
        letters = d.needs("g", "g_S", *self.level_of.values())
        d.shift, d.timed = [*letters, "equation"], True
        n = 100
        time = list(range(n + 1))
        path = {i: [d.at("time", time, f"100 {self.level_of[i]} exp({i} time)", **more) for more in ({}, {"start": True})] for i in ("g", "g_S")}
        lines_over_time(self, d, [(*path["g_S"], ALONG, "with the best plan"), (*path["g"], BLUE, "in the market economy")], n, label="Output per person (ratio scale)")
        if self._as_taught() and not d.named:
            at = lambda t, old: (d.start if old else d.now)(f"100 {self.level_of['g']} exp(g × {t})")  # noqa: E731
            path_steps(d, at, n, "output of the market economy", [(i, *WHY[i], v) for i, v in why.items()])
        first, _ = self._told(d)
        tell = [words(instead(f"output of the market economy after {n} years", pick(n, path["g"][1]), pick(n, path["g"][0])))]
        return d.finish(words("Growth from ideas in ", d.place()), d.story([], letters, still, [], first, tell), d.sliders(letters), [*d.equation("Z"), *d.equation("g")] if "Z" in d.names else [*d.equation("i"), *d.equation("g")], subtitle, ratio="on", height=430)


# More kinds of goods -----------------------------------------------------------------------------------------


class ExpandingVarieties(Ideas):
    """Researchers invent new kinds of goods, and each new good makes the others more useful."""

    function = called = "expanding_varieties"
    keywords = ("B", "L", "ρ", "m")
    arguments = {"B": "research_productivity", "L": "population", "ρ": "discount_rate", "m": "markup"}
    symbols = {"m": "1/α"}
    also = {"markup": "m"}
    example = "g = (1 − α) / α × B Z"
    positive = ("B", "L", "ρ", "m")
    parts = ("ρ",)
    limits = {"m": (1.02, 10, "It is the price of a good divided by its cost, so 1.5 means that the price is 50 percent above the cost."), "ρ": (0.0001, 0.5, "It is a fraction, so 2 percent is discount_rate=0.02.")}
    meaning = {
        "B": "research productivity", "L": "population", "ρ": "discount rate", "m": "markup, the price of a good divided by its cost", "α": "how alike the goods are: with 1, they are the same", "Z": "people in research in the market economy",
        "Z_S": "people in research with the best plan", "g_M": "growth rate of the number of goods", "g": "growth rate of output in the market economy", "g_S": "growth rate of output with the best plan", "r": "interest rate in the market economy",
        "y": "part of the people who produce goods, in the market economy", "y_S": "part of the people who produce goods, with the best plan",
    }  # fmt: skip
    shown = {"m": (r"\frac{1}{\alpha}", "1/α"), "Z": ("Z", "Z"), "Z_S": ("Z_S", "Z<sub>S</sub>"), "g_M": (r"\frac{\dot{M}}{M}", "Ṁ/M"), "g_S": ("g_S", "g<sub>S</sub>"), "y": (r"\frac{L - Z}{L}", "(L − Z)/L"), "y_S": (r"\frac{L - Z_S}{L}", "(L − Z<sub>S</sub>)/L")}
    rows = [
        "α = 1 / m", "Z = max(0, (1 − α) L − α ρ / B)", "Z_S = max(0, L − α ρ / ((1 − α) B))", "g_M = B Z", "g = (1 − α) / α × B Z", "g_S = (1 − α) / α × B Z_S", "r = ρ + g", "y = 1 − Z / L", "y_S = 1 − Z_S / L",
    ]  # fmt: skip
    axis_names = {"g": "Growth rate of output, g", "Z": "People in research, Z"}
    axes = (("L", "g"), ("m", "g"), ("B", "g"), ("ρ", "g"), ("m", "Z"), ("L", "Z"))
    reach = {"B": (0.01, 0.1), "L": (0.4, 3.0), "ρ": (0.005, 0.06), "m": (1.1, 3.0)}
    graphs = {"growth": "_draw_growth", "over time": "_draw_over_time", "markup": "_draw_markup"}
    level_of = {"g": "y", "g_S": "y_S"}

    def _verdict(self, d: Drawing) -> object:
        return words("The market has too little research: ", tenth(percent(calc("-", 1, d.now("y")))), " percent of the people do it, and the best plan has ", tenth(percent(calc("-", 1, d.now("y_S")))), " percent.")

    MOVES = {
        "B": "Each researcher finds more, or less, and the profit of a new good stays.", "L": "A new good has more, or fewer, buyers, and the economy has more, or fewer, researchers. This is the scale effect.",
        "ρ": "The profits of later years count less, or more.", "m": "The price above the cost pays for research, so growth changes with it.",
    }  # fmt: skip

    def _draw_growth(self) -> Graph:
        """The growth rate for every size of the population: the scale effect."""
        end = level(3, calc("*", _now(self, "L"), 1.1))
        return self._against("L", (0.05, end), "Population, L", self.MOVES, "Double L. What happens to growth? Do large countries grow faster in the data?", "a larger market pays more for each idea, and more people look for ideas", "The size of the economy and growth in ")

    def _draw_markup(self) -> Graph:
        """The growth rate for every markup: competition lowers prices, and it also lowers the reward for research."""
        return self._against("m", (1.02, level(3, calc("*", _now(self, "m"), 1.1))), "Price divided by cost, 1/α", self.MOVES, "Move the markup close to 1. Why does nobody do research then?", "without a price above the cost, nobody could pay for research", "Prices, profits, and growth in ")

    def _draw_over_time(self) -> Graph:
        """Output per person in the market economy and with the best plan, on a ratio scale."""
        slope = "The slope of the line is another one forever, and there is no slow transition."
        return self._paths(dict.fromkeys(self.MOVES, slope), "Raise L. Which line becomes steeper by more?", "the best plan starts with fewer goods to consume, because more people do research, and it wins later")


def _now(model: Book, letter: str) -> dict:
    return {"$": "value", "of": letter}


def expanding_varieties(research_productivity: float = Usual(0.05), population: float = Usual(1), discount_rate: float = Usual(0.02), markup: float = Usual(2), *, name: str | None = None) -> ExpandingVarieties:
    """Growth with more and more kinds of goods, Chapter 6: researchers invent new goods, and patents pay them with a price above the cost.

    islandia = pm.expanding_varieties()
    islandia.plot()                                    growth and the size of the population
    islandia.change(population=1.5).plot("over time")  a larger economy grows faster, forever
    islandia.plot("markup")                            why competition is not always good for growth
    islandia.change(research_productivity=0.06).plot("over time")

    research_productivity: B, the growth rate of the number of goods when one unit of people does research
    population: L. The units are free, so 1 can be all people of the country.
    discount_rate: ρ
    markup: the price of a good divided by its cost, 1/α. The better other goods can replace a good, the lower it is.
    name: the name of the economy

    People have a logarithmic utility, as in the book. The best plan is the one of a planner who also counts what each idea does for later research.

    The graphs are "growth", "over time", and "markup".
    """
    return ExpandingVarieties.make(name or "Islandia", B=research_productivity, L=population, ρ=discount_rate, m=markup)


# Better goods -----------------------------------------------------------------------------------------------


class QualityLadder(Ideas):
    """Researchers make better versions of the same goods, and each new version replaces the old one."""

    function = called = "quality_ladder"
    keywords = ("B", "λ", "ρ", "L")
    arguments = {"B": "research_productivity", "λ": "step_size", "ρ": "discount_rate", "L": "population"}
    example = "g = i ln(λ)"
    positive = ("B", "λ", "ρ", "L")
    parts = ("ρ",)
    limits = {"λ": (1.01, 10, "It says how many times as good each new version is, so 1.2 is 20 percent better."), "ρ": (0.0001, 0.5, "It is a fraction, so 2 percent is discount_rate=0.02.")}
    meaning = {
        "B": "research productivity", "λ": "step size, how many times as good each new version is", "ρ": "discount rate", "L": "population", "i": "innovation rate, new versions of each good in a year", "i_S": "innovation rate with the best plan",
        "g": "growth rate in the market economy", "g_S": "growth rate with the best plan", "life": "years until a firm loses its market", "r": "interest rate", "y": "goods for each person, in the market economy", "y_S": "goods for each person, with the best plan",
    }  # fmt: skip
    shown = {"i_S": ("i_S", "i<sub>S</sub>"), "g_S": ("g_S", "g<sub>S</sub>"), "life": (r"\frac{1}{i}", "1/i"), "y": (r"\frac{L - i/B}{L}", "(L − i/B)/L"), "y_S": (r"\frac{L - i_S/B}{L}", "(L − i<sub>S</sub>/B)/L")}
    rows = ["i = max(0, (1 − 1 / λ) B L − ρ / λ)", "i_S = max(0, B L − ρ / ln(λ))", "g = i ln(λ)", "g_S = i_S ln(λ)", "r = ρ + g", "y = 1 − i / (B L)", "y_S = 1 − i_S / (B L)"]
    axis_names = {"g": "Growth rate, g", "i": "Innovation rate, i"}
    axes = (("λ", "g"), ("λ", "i"), ("B", "g"), ("L", "g"), ("ρ", "g"))
    reach = {"B": (0.05, 0.6), "λ": (1.05, 3.0), "ρ": (0.005, 0.06), "L": (0.4, 3.0)}
    graphs = {"growth": "_draw_growth", "over time": "_draw_over_time", "ladder": "_draw_ladder"}
    level_of = {"g": "y", "g_S": "y_S"}

    def _verdict(self, d: Drawing) -> object:
        gap = calc("-", d.now("i"), d.now("i_S"))
        return if_positive(
            calc("-", gap, 1e-6), "The market has too much research. A new firm takes the profits of the old one, although it adds only a small step.",
            if_positive(calc("-", -1e-6, gap), "The market has too little research. A new firm is not paid for the better versions that others will build on its idea.", "The market has just as much research as the best plan."),
        )  # fmt: skip

    MOVES = {
        "B": "Each researcher finds more, or fewer, new versions.", "L": "Each market has more, or fewer, buyers and researchers.", "ρ": "The profits of later years count less, or more.",
        "λ": "A larger step means more profit for each new version, and also more growth for each innovation.",
    }  # fmt: skip

    def _draw_growth(self) -> Graph:
        """The growth rate for every step size: the market can have too little research, and also too much."""
        return self._against("λ", (1.02, level(2.6, calc("*", _now(self, "λ"), 1.1))), "How many times as good a new version is, λ", self.MOVES, "Lower B to 0.05. For which λ does the market have too much research?", "a new firm adds its step to the old quality, but it takes all profits of the old firm", "Steps of quality and growth in ")

    def _draw_over_time(self) -> Graph:
        """Output per person in the market economy and with the best plan, on a ratio scale."""
        slope = "The slope of the line is another one forever, and there is no slow transition."
        return self._paths(dict.fromkeys(self.MOVES, slope), "Lower λ to 1.15. Does research still pay?", "quality grows by ln λ with each innovation, and there are i innovations a year for each good")

    def _draw_ladder(self) -> Graph:
        """The quality of a few goods over the years, and the average of all goods. The steps come by chance."""
        d = Drawing(self)
        letters = d.needs("g")
        d.shift, d.timed = [*letters, "equation"], True
        n = 60
        luck = -np.log(1 - np.random.default_rng(103).random((3, 45)))  # the waiting times between two innovations, for a rate of 1
        top = level(math.exp(max(0.5, 1.6 * n * d.value_of(d.start("g")))), calc("*", d.now(f"exp(g × {n})"), 1.5))
        for k, (color, name) in enumerate(((GRAY, "good 1"), (GAP, "good 2"), (QUIET, "good 3"))):
            waits = d.table(f"luck {k}", [round(float(v), 5) for v in np.cumsum(luck[k])])
            rate = calc("most", d.now("i"), 1e-9)
            steps = list(range(1, 46))
            xs = calc("least", calc("/", waits, rate), 1e6)
            d.line(xs, d.at("steps", steps, "λ^steps"), color, words(f"{name}<br>year %{{x:.0f}}: a new version<br>quality %{{y:.3~g}}"), width=1.8)
            d.data[-1]["line"]["shape"] = "hv"
            d.line([0, pick(0, xs), pick(0, xs)], [1, 1, d.now("λ")], color, "", width=1.8)
        time = list(range(n + 1))
        old, now = d.at("time", time, "exp(g time)", start=True), d.at("time", time, "exp(g time)")
        d.old(time, old, now, BLUE, "the average before the change", visible=when(d.shift, True, False))
        dashes = [len(d.data) - 1]
        d.line(time, now, BLUE, "year %{x}<br>the average of all goods: %{y:.3~g}", width=3.4)
        d.layout["xaxis"], d.layout["yaxis"] = axis("Year", range=[0, n]), axis("Quality (year 0 = 1)", range=[0, top])
        d.layout["margin"] |= {"r": 24}
        d.legend = [{"mark": "line", "text": "the average of all goods", "color": BLUE, "show": True}, {"mark": "line", "text": "three goods, with new versions by chance", "color": GRAY, "show": True}, {"mark": "dash", "text": "the average before the change", "color": BLUE, "traces": dashes}]
        i = d.now("i")
        first = if_positive(calc("-", i, 1e-9), words("Each good gets ", i, " new versions a year on average, so a firm keeps its market for ", tenth(calc("/", 1, i)), " years. Then a better version replaces it. For one good this is luck, and the average of all goods grows by ", percent(d.now("g")), " percent every year."), "Nobody does research, so no good becomes better.")
        if self._as_taught() and not d.named:
            result = words(goes(d, "The innovation rate", i, d.start("i")), ", and ", goes(d, "the growth rate of the average quality", percent(d.now("g")), percent(d.start("g"))), " percent.")
            one_letter_steps(d, words("Each good gets ", d.start("i"), " new versions a year on average."), {j: (*WHY[j], v) for j, v in self.MOVES.items()}, result, what="lines")
        return d.finish(words("The quality ladder in ", d.place()), d.story([], letters, "Raise λ. Do the steps come more often, and are they higher?", [], first, []), d.sliders(letters), [*d.equation("i"), *d.equation("g")],
                        "creative destruction: each innovation ends the profits of the firm before", height=430)  # fmt: skip


def quality_ladder(research_productivity: float = Usual(0.25), step_size: float = Usual(1.4), discount_rate: float = Usual(0.02), population: float = Usual(1), *, name: str | None = None) -> QualityLadder:
    """Growth with better and better goods, Chapter 6: each new version of a good replaces the old one. This is creative destruction.

    islandia = pm.quality_ladder()
    islandia.plot()                                 growth for every step size, in the market and with the best plan
    islandia.plot("ladder")                         the quality of three goods, with steps that come by chance
    islandia.change(step_size=1.7).plot("ladder")   larger steps
    pm.quality_ladder(research_productivity=0.05, step_size=1.5).plot()    a small economy, in which the market has too much research

    research_productivity: B, the number of new versions of a good in a year when one unit of people does research. The book writes 1/α.
    step_size: λ, how many times as good each new version is. It is also the price divided by the cost.
    discount_rate: ρ
    population: L. The units are free, so 1 can be all people of the country.
    name: the name of the economy

    The graphs are "growth", "over time", and "ladder".
    """
    return QualityLadder.make(name or "Islandia", B=research_productivity, λ=step_size, ρ=discount_rate, L=population)


# Ideas that become harder to find ------------------------------------------------------------------------------


class SemiEndogenousGrowth(Timed):
    """The more ideas an economy has, the more people it needs to find new ones at the same rate."""

    function = called = "semi_endogenous_growth"
    keywords = ("n", "B", "β", "z", "L", "M")
    arguments = {"n": "population_growth", "B": "research_productivity", "β": "difficulty", "z": "research_share", "L": "population", "M": "ideas"}
    symbols = {"L": "L₀", "M": "M₀"} | SYMBOLS
    also = {"L0": "L", "M0": "M"}
    stocks = ("L", "M")
    example = "dM/dt = B z L M^(1 − β)"
    positive = ("n", "B", "β", "z", "L", "M")
    parts = ("n", "z")
    limits = LIMITS | {
        "n": (0.0005, 0.2, "It is a fraction, so 1 percent is population_growth=0.01. Without population growth, growth of ideas ends in this model."), "β": (0.05, 10, "It says how fast new ideas become harder to find. With 0, the growth rate would depend on the size of the population."),
        "z": (0.0001, 0.9, "It is a part of the people, so 5 percent is research_share=0.05."),
    }  # fmt: skip
    meaning = {
        "n": "population growth", "B": "research productivity", "β": "difficulty, how fast new ideas become harder to find", "z": "part of the people who do research", "L": "population", "M": "stock of ideas", "Z": "people in research",
        "M_dot": "new ideas in a year", "L_dot": "change of the population", "g_M": "growth rate of ideas and of output per person", "y": "output per person", "g*": "growth rate in the long run", "M*": "ideas on the balanced growth path", "y*": "output per person on the balanced growth path",
    } | MEANING  # fmt: skip
    rows = ["Z = z L", "g_M = B Z M^(−β)", "dM/dt = g_M M", "dL/dt = n L", "y = (1 − z) M", "g* = n / β", "M* = (B Z β / n)^(1 / β)", "y* = (1 − z) (M*)"]
    shown = {"g_M": (r"\frac{\dot{M}}{M}", "Ṁ/M"), "M*": (r"M^*", "M*")} | SHOWN
    starts = {"L": ("L_0", "L<sub>0</sub>"), "M": ("M_0", "M<sub>0</sub>")}
    axis_names = {"g*": "Growth rate in the long run, g*", "g_M": "Growth rate of ideas"}
    axes = (("n", "g*"), ("β", "g*"), ("z", "y*"), ("M", "g_M"), ("L", "g_M"))
    reach = REACH | {"n": (0.001, 0.04), "B": (0.1, 1.0), "β": (0.2, 2.0), "z": (0.01, 0.3), "L": 3.0, "M": 3.0}
    graphs = {"growth rate": "_draw_rate", "over time": "_draw_over_time", "long run": "_draw_long_run"}
    path_graph = "over time"
    columns = ("y", "g_M")
    main = "y"
    years = 150
    when = 150

    LATER = {
        "n": "In the long run, growth is n/β, so population growth decides it. This is a growth effect.", "β": "In the long run, growth is n/β, so it is another rate forever.",
        "B": "In the long run, growth returns to n/β. Only the level of output is another one.", "z": "In the long run, growth returns to n/β. More research means more ideas, but no faster growth forever.",
        "L": "In the long run, growth returns to n/β. A larger country is richer here, but it does not grow faster.", "M": "In the long run, both paths meet: the start does not matter.",
    }  # fmt: skip

    def _draw_rate(self) -> Graph:
        """The growth rate of ideas over the years: it always returns to n/β."""
        d = self._drawn()
        letters = self._letters_of(d, "M_dot", "g_M", "g*")
        d.shift = [*letters, "equation"]
        n = self.years
        d.time(["100 g_M"], n, rest=percent(self._end(d, "g*")), label="Growth rate (percent a year)")
        for a in d.layout["annotations"]:
            if a.get("text") == "steady state":
                a["text"] = "the long run, n/β"
        g0, g1 = d.start("100 g_M", year=0), d.now("100 g_M", year=0)
        if self._as_taught() and not d.named and not self._switch:
            path_steps(d, lambda t, old: (d.start if old else d.now)("100 g_M", year=t), n, "the growth rate", [(i, *WHY[i], self.LATER[i]) for i in letters], unit=" percent", begin=words("In the long run, it is n/β = ", percent(d.start("g*")), " percent."))
        first = words("Output per person grows by ", g1, " percent a year at first, and by n/β = ", percent(self._end(d, "g*")), " percent in the long run.")
        tell = [words(goes(d, "the growth rate in year 0", g1, g0, " percent"), ", and ", goes(d, "the one of the long run", percent(self._end(d, "g*")), percent(d.start("g*")), " percent"))]
        return d.finish(words("Growth of ideas in ", d.place()), d.story([], letters, "Raise z, and then raise n. Which change raises growth for some decades, and which one forever?", [], first, tell), d.sliders(letters), [*d.equation("g_M"), *d.equation("g*")],
                        "each new idea makes the next one harder to find, so only more and more researchers keep growth alive", height=430)  # fmt: skip

    def _draw_over_time(self) -> Graph:
        """Output per person and its balanced growth path, on a ratio scale."""
        d = self._drawn()
        letters = self._letters_of(d, "M_dot", "y", "y*")
        d.shift, d.timed = [*letters, "equation"], True
        n = self.years
        now, old = d.years(n, "y"), d.years(n, "y", start=True)
        rest = None if self._switch else (d.years(n, "y*"), "balanced growth path")
        lines_over_time(self, d, [(now, old, BLUE, "output per person")], n, rest, label="Output per person (ratio scale)")
        if self._as_taught() and not d.named and not self._switch:
            path_steps(d, lambda t, was: (d.start if was else d.now)("y", year=t), n, "output per person", [(i, *WHY[i], self.LATER[i]) for i in letters])
        first = words("In the long run, output per person grows by n/β = ", percent(self._end(d, "g*")), " percent a year.")
        tell = [words(goes(d, "output per person in year 0", d.now("y", year=0), d.start("y", year=0)), ", and ", instead(f"after {n} years it", pick(n, old), pick(n, now)))]
        return d.finish(words("Output and ideas in ", d.place()), d.story([], letters, "Raise z. Why is output lower at first?", [], first, tell), d.sliders(letters), [*d.equation("M_dot"), *d.equation("y"), *d.equation("g*")],
                        "more research has a level effect, and more population growth has a growth effect", ratio="on", height=430)  # fmt: skip

    def _draw_long_run(self) -> Graph:
        """The growth rate of the long run for every rate of population growth."""
        d = Drawing(self)
        return d.curve("n", "g*", ends=(0.0, 0.04), title=words("Population growth and growth of income in ", d.place()), still="In many countries, the population will soon fall. What does this model say about growth then?",
                       reasons={"said": "growth in the long run", "n": (*WHY["n"], "More people means more researchers every year."), "β": (*WHY["β"], "The line turns around zero.")})  # fmt: skip


def semi_endogenous_growth(
    population_growth: float = Usual(0.01), research_productivity: float = Usual(0.4), difficulty: float = Usual(0.5), research_share: float = Usual(0.05), population: float = Usual(1), ideas: float | None = None, *, name: str | None = None,
) -> SemiEndogenousGrowth:  # fmt: skip
    """Semi-endogenous growth, Chapter 6: new ideas become harder to find, so growth lasts only when the number of researchers grows.

    islandia = pm.semi_endogenous_growth()
    islandia.change(research_share=0.1).plot()                     more research: faster growth for some decades only
    islandia.change(population_growth=0.02).plot()                 more population growth: faster growth forever
    islandia.change(research_share=0.1).plot("over time")          the level effect
    islandia.plot("long run")
    pm.world_population()                                          the same thought in the data of the world

    population_growth: n
    research_productivity: B
    difficulty: β, how fast new ideas become harder to find. The number of new ideas is B Z M^(1 − β), with Z researchers and M ideas.
    research_share: z, the part of the people who do research. It is given here, because the book does not derive it.
    population: L in year 0
    ideas: M in year 0. Without it, the economy starts on its balanced growth path.
    name: the name of the economy

    The graphs are "growth rate", "over time", and "long run".
    """
    numbers = {"n": population_growth, "B": research_productivity, "β": difficulty, "z": research_share, "L": population}
    name = name or "Islandia"
    first = SemiEndogenousGrowth.make(name, **numbers, M=1 if ideas is None else ideas)
    return first if ideas is not None else SemiEndogenousGrowth.make(name, **numbers, M=first["M*"])


__all__ = ["ExpandingVarieties", "QualityLadder", "SemiEndogenousGrowth", "expanding_varieties", "quality_ladder", "semi_endogenous_growth"]
