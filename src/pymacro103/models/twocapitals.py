"""Two kinds of capital, and an economy that can be caught in poverty: Chapter 5."""

from __future__ import annotations

from pymacro103._draw import Drawing
from pymacro103._facts import Real, Usual, refuse
from pymacro103._live import CLOCK, Graph, calc, if_positive, level, when, words
from pymacro103._look import ALONG, BLUE, GAP, GRAY, INK, QUIET, SHIFT, axis
from pymacro103._say import goes
from pymacro103._steps import both, instead, size
from pymacro103.models._make import fast
from pymacro103.models._paths import one_letter_steps, panel_steps, path_steps
from pymacro103.models._timed import LIMITS, MEANING, REACH, SHOWN, SYMBOLS, Timed

WHY = {
    "s_K": ("People invest a larger part of income in machines and buildings", "People invest a smaller part of income in machines and buildings"),
    "s_H": ("People invest a larger part of income in schooling", "People invest a smaller part of income in schooling"),
    "s": ("People save a larger part of their income", "People save a smaller part of their income"),
    "n": ("The population grows faster", "The population grows more slowly"),
    "δ": ("Capital wears out faster", "Capital wears out more slowly"),
    "A": ("The same capital produces more", "The same capital produces less"),
    "α": ("Physical capital becomes more important", "Physical capital becomes less important"),
    "β": ("Human capital becomes more important", "Human capital becomes less important"),
    "k": ("The economy starts with more capital", "The economy starts with less capital"),
    "h": ("The economy starts with more human capital", "The economy starts with less human capital"),
    "k_T": ("Modern production needs more capital", "Modern production needs less capital"),
    "G": ("Modern production is better", "Modern production is less good"),
}  # fmt: skip


# Human capital --------------------------------------------------------------------------------------------


def human_rows(lasting: bool) -> list[str]:
    """With α + β = 1, the two kinds of capital together have no diminishing returns, so growth lasts and there is no steady state."""
    head = ["y = A k^α h^β", "c = (1 − s_K − s_H) y", "dk/dt = s_K y − (n + δ) k", "dh/dt = s_H y − (n + δ) h", "g_y = α k_dot / k + β h_dot / h"]
    if lasting:
        return ["β = 1 − α", *head, "g = A s_K^α s_H^β − (n + δ)"]
    return [
        *head, "k* = (A s_K^(1 − β) s_H^β / (n + δ))^(1 / (1 − α − β))", "h* = (A s_K^α s_H^(1 − α) / (n + δ))^(1 / (1 − α − β))", "y* = A (k*)^α (h*)^β",
        "speed = (1 − α − β) (n + δ)", "half_life = ln(2) / speed",
    ]  # fmt: skip


class HumanCapital(Timed):
    """People build machines and skills, and both help them to produce."""

    function = called = "human_capital"
    keywords = ("α", "β", "s_K", "s_H", "n", "δ", "A", "k", "h")
    arguments = {"α": "capital_share", "β": "human_capital_share", "s_K": "saving_rate", "s_H": "schooling_rate", "n": "population_growth", "δ": "depreciation_rate", "A": "productivity", "k": "k0", "h": "h0"}
    symbols = {"k": "k₀", "h": "h₀", "s_K": "s_K", "s_H": "s_H"} | SYMBOLS
    also = {"k0": "k", "k_0": "k", "h0": "h", "h_0": "h"}
    stocks = ("k", "h")
    example = "dh/dt = s_H y − (n + δ) h"
    positive = ("α", "β", "s_K", "s_H", "A", "k", "h")
    parts = ("s_K", "s_H", "n", "δ")
    limits = LIMITS | {
        "α": (0.05, 0.9, "It is the part of income that goes to machines and buildings. Together with human_capital_share, it is at most 1."),
        "β": (0.02, 0.9, "It is the part of income that goes to human capital. Together with capital_share, it is at most 1."),
        "s_K": (0.001, 0.8, "It is a part of income, so 20 percent is saving_rate=0.2."), "s_H": (0.001, 0.8, "It is a part of income, so 10 percent is schooling_rate=0.1."),
        "n": (-0.03, 0.5, "It is a fraction, so 1 percent is population_growth=0.01."), "δ": (0, 1, "It is a fraction, so 5 percent is depreciation_rate=0.05."),
    }  # fmt: skip
    meaning = {
        "α": "share of physical capital in income", "β": "share of human capital in income", "s_K": "part of income invested in physical capital", "s_H": "part of income invested in human capital",
        "n": "population growth", "δ": "depreciation rate", "A": "productivity", "k": "physical capital per person", "h": "human capital per person", "y": "output per person", "c": "consumption per person",
        "k_dot": "change of physical capital per person", "h_dot": "change of human capital per person", "g_y": "growth rate of output per person", "k*": "physical capital per person in the steady state",
        "h*": "human capital per person in the steady state", "y*": "output per person in the steady state", "speed": "speed of convergence", "half_life": "years until half of the way to the steady state is done", "g": "growth rate in the long run",
    } | MEANING  # fmt: skip
    shown = {"g_y": (r"\frac{\dot{y}}{y}", "ẏ/y"), "speed": (r"\text{speed}", "speed"), "half_life": (r"\text{half-life}", "half-life")} | SHOWN
    starts = {"k": ("k_0", "k<sub>0</sub>"), "h": ("h_0", "h<sub>0</sub>")}
    axis_names = {"half_life": "Half-life (years)", "y*": "Output per person in the steady state, y*"}
    axes = (("s_K", "y*"), ("s_H", "y*"), ("β", "half_life"), ("α", "half_life"), ("n", "y*"), ("s_H", "g"), ("s_K", "g"), ("k", "y"), ("h", "y"))
    reach = REACH | {"α": (0.2, 0.5), "β": (0.05, 0.45), "s_K": (0.05, 0.5), "s_H": (0.02, 0.4), "n": (0.0, 0.04), "δ": (0.01, 0.12), "A": (0.5, 2.0), "k": 3.0, "h": 3.0}
    graphs = {"phase diagram": "_draw_phase", "over time": "_draw_over_time", "slower convergence": "_draw_slower"}
    forever = ("speed", "half_life", "g")
    still = forever
    path_graph = "over time"
    columns = ("h",)
    main = "y"
    years = 150
    when = 150
    real_letters = ("s_K", "s_H", "n", "α")

    @classmethod
    def rows_of(cls, letters: set[str]) -> list[str]:
        return human_rows("β" not in letters)

    @property
    def lasting(self) -> bool:
        return "g" in self._values

    def _read(self, text: str) -> None:
        super()._read(text)
        self.graphs = {i: v for i, v in type(self).graphs.items() if i != "slower convergence" or not self.lasting}

    def share_limit(self, letter: str) -> float | None:
        if letter in ("α", "β") and {"α", "β"} <= self._numbers.keys():  # the two shares leave room for each other
            other = "β" if letter == "α" else "α"
            return max(self._numbers[letter], round(min(0.45, 0.9 - self._numbers[other]), 6))  # with both sliders at their ends, a steady state is still there
        return None

    def _solve(self) -> None:
        v = self._numbers
        if {"α", "β"} <= v.keys() and not v["α"] + v["β"] < 1 - 1e-9:
            raise ValueError("The two shares have to stay below 1 together. For the case in which they are exactly 1, start a new economy: pm.human_capital(human_capital_share=None).")
        if {"s_K", "s_H"} <= v.keys() and not v["s_K"] + v["s_H"] < 1:
            raise ValueError("saving_rate and schooling_rate are parts of the same income, so together they are below 1.")
        if {"n", "δ"} <= v.keys() and not v["n"] + v["δ"] > 1e-12:
            raise ValueError("n + δ has to be above zero. Without it, there is no steady state.")
        super()._solve()

    def _draw_phase(self) -> Graph:
        """Physical and human capital: the two lines on which one of them stands still, and the way of the economy."""
        d = self._drawn(0)
        letters = self._letters_of(d, "k_dot", "h_dot")
        d.shift = [*letters, "equation"]
        n = self.years
        lasting = self.lasting
        ends = [d.now(i, year=n) if lasting else d.now(i + "*") for i in "kh"]
        begins = [d.value_of(d.start(i, year=n) if lasting else d.start(i + "*")) for i in "kh"]
        if lasting:  # growth without an end: the picture shows the first decades
            ends, begins = [d.now(i, year=40) for i in "kh"], [d.value_of(d.start(i, year=40)) for i in "kh"]
        high = [level(1.6 * max(b, d.start_numbers[i]), calc("*", calc("most", e, d.now(i)), 1.2)) for i, b, e in zip("kh", begins, ends, strict=True)]
        lines = [("((n + δ) k^(1 − α) / (s_K A))^(1 / β)", BLUE, "k̇ = 0"), ("(s_H A k^α / (n + δ))^(1 / (1 − β))", ALONG, "ḣ = 0")]
        for source, color, name in lines:
            xs = d.sweep("k", 0, high[0], "k")
            d.old(xs, d.sweep("k", 0, high[0], source, start=True), d.sweep("k", 0, high[0], source), color, name, visible=when(d.shift, True, False))
            d.line(xs, d.sweep("k", 0, high[0], source), color, f"{name}<br>k = %{{x:.3~g}}<br>h = %{{y:.3~g}}")
        path = [d.years(n, i) for i in "kh"]
        old = [d.years(n, i, start=True) for i in "kh"]
        d.old(old[0], old[1], (path[0], path[1]), INK, "the way without the change", visible=when(d.shift, True, False))
        d.line(path[0], path[1], INK, "k = %{x:.3~g}<br>h = %{y:.3~g}<br>the way of the economy", width=3.4)
        if not lasting:
            d.old_dot(d.start("k*"), d.start("h*"), (ends[0], ends[1]), INK, symbol="square", hover="the steady state of before")
            d.mark(*ends, hover=words("steady state<br>k* = ", ends[0], "<br>h* = ", ends[1]))
        at = {"year": CLOCK}
        d.dot(d.now("k", **at), d.now("h", **at), color=INK, hover=words("year ", CLOCK, "<br>k = ", d.now("k", **at), "<br>h = ", d.now("h", **at)))
        d.layout["xaxis"], d.layout["yaxis"] = axis("Physical capital per person, k", range=[0, high[0]]), axis("Human capital per person, h", range=[0, high[1]])
        d.layout["margin"] |= {"r": 24}
        d.legend = [
            {"mark": "line", "text": "k̇ = 0: physical capital stands still", "color": BLUE, "show": True}, {"mark": "line", "text": "ḣ = 0: human capital stands still", "color": ALONG, "show": True},
            {"mark": "line", "text": "the way of the economy", "color": INK, "show": True}, {"mark": "dash", "text": self._dashed(d), "color": QUIET, "traces": [i for i, t in enumerate(d.data) if t.get("line", {}).get("dash") == "dash"]},
        ]  # fmt: skip
        if self._as_taught() and not d.named and not self._switch:
            text = {
                "s_K": "The line k̇ = 0 moves, and the line ḣ = 0 stays.", "s_H": "The line ḣ = 0 moves, and the line k̇ = 0 stays.", "A": "Both lines move.", "n": "Both lines move, because both kinds of capital are shared among more people, or fewer.",
                "δ": "Both lines move.", "α": "Both lines have another form.", "β": "Both lines have another form.", "k": "k is on the axis, so no line moves.", "h": "h is on the axis, so no line moves.",
            }  # fmt: skip
            result = words("In the long run, output per person grows by ", calc("*", d.now("g"), 100), " percent a year, and not by ", calc("*", d.start("g"), 100), ".") if lasting else words(goes(d, "In the steady state, physical capital", ends[0], d.start("k*")), ", and ", goes(d, "human capital", ends[1], d.start("h*")), ". The stocks need many years to get there.")
            one_letter_steps(d, "The economy is on its way, or in its steady state. The two lines show where one kind of capital stands still.", {i: (*WHY[i], v) for i, v in text.items() if i in letters}, result, what="lines")
        kd, hd = d.now("k_dot", **at), d.now("h_dot", **at)

        def way(x: object, by: object) -> dict:
            return if_positive(calc("-", size(x), calc("*", by, 1e-5)), if_positive(x, "grows", "falls"), "stands still")

        first = words("Year ", CLOCK, ": physical capital is ", d.now("k", **at), " and ", way(kd, d.now("k", **at)), ". Human capital is ", d.now("h", **at), " and ", way(hd, d.now("h", **at)), ".")
        if lasting:
            first = words(first, " The two shares add up to 1, so the two lines meet only at zero, and the economy grows forever.")
            tell = [words(instead("growth in the long run", calc("*", d.start("g"), 100), calc("*", d.now("g"), 100), " percent a year"))]
        else:
            tell = [words(goes(d, "output per person in the steady state", self._end(d, "y*"), d.start("y*")))]
        return d.finish(
            words("Physical and human capital in ", d.place()), d.story([], letters, "Press Play. Then raise s_H. Does physical capital grow too, although nobody saves more for it?" if not lasting else "Press Play. Which ratio of h to k does the economy keep in the long run?", [], first, tell),
            d.sliders(letters), [*d.equation("k_dot"), *d.equation("h_dot"), *d.equation("g")], "more schooling raises income, and a part of it becomes machines", clock={"last": n, "unit": "year", "pace": 80}, height=430,
        )  # fmt: skip

    def _draw_over_time(self) -> Graph:
        """Both kinds of capital, output, and its growth rate over the years."""
        d = self._drawn()
        letters = self._letters_of(d, "k_dot", "h_dot", "g_y")
        d.shift, d.timed = [*letters, "equation"], True
        n = self.years if not self.lasting else 60
        rest = (lambda i: None) if self.lasting else (lambda i: i + "*")
        self._four(d, [("k", "Physical capital", "per person, k", rest("k")), ("h", "Human capital", "per person, h", rest("h")), ("y", "Output", "per person, y", rest("y")), ("100 g_y", "Growth of output", "percent a year, ẏ/y", None)], n)
        g0, g1 = d.start("100 g_y", year=0), d.now("100 g_y", year=0)
        lasts = words("In the long run, output grows by ", calc("*", d.now("g"), 100), " percent a year.") if self.lasting else words("In the steady state, output is ", self._end(d, "y*"), ", and it does not grow. This is a level effect.")
        if self._as_taught() and not d.named and not self._switch:
            panel_steps(d, {i: WHY[i] for i in letters}, n, [("4", "100 g_y", "the growth rate of output")], "Both kinds of capital were built in the past, so their lines have no jump.", words(instead("Output per person", d.start("y", year=n), d.now("y", year=n)), ". ", lasts), words("Without a change, output per person starts at ", d.start("y"), "."))
        first = words("Output per person starts at ", d.now("y", year=0), " and grows by ", g1, " percent in the first moment. ", lasts)
        tell = [words(goes(d, "the growth rate in year 0", g1, g0, " percent"), ", and ", instead(f"output after {n} years", d.start("y", year=n), d.now("y", year=n)))]
        return d.finish(words("The transition of ", d.place()), d.story([], letters, "Raise s_H, and then raise s_K by the same number. Which one raises output more?", [], first, tell), d.sliders(letters), [*d.equation("y"), *d.equation("y*"), *d.equation("g")],
                        "one more school year pays twice: people produce more, and they save a part of it", height=520)  # fmt: skip

    def _draw_slower(self) -> Graph:
        """The half-life for every share of human capital: with more kinds of capital, diminishing returns are weaker."""
        d = Drawing(self)
        made = d.curve(
            "β", "half_life", ends=(0.0, calc("-", 0.95, d.now("α"))), height=[0, level(60, calc("*", d.now("half_life"), 1.3))], title=words("Human capital makes convergence slower in ", d.place()), still="For which β does half of the way need 35 years, as in many studies of countries?",
            reasons={"said": "the half-life", "β": (*WHY["β"], "Two kinds of capital grow together, so diminishing returns are weaker, or stronger."), "α": (*WHY["α"], "Diminishing returns are weaker, or stronger."), "n": (*WHY["n"], "Capital is shared faster, or more slowly, so the way needs less, or more, time."), "δ": (*WHY["δ"], "Old capital goes away faster, or more slowly.")},
        )  # fmt: skip
        note = Drawing(self)
        note.line([0, 0.9], [35, 35], GRAY, "2 percent of the gap closes in a year", width=1.4, dash="dot")
        note.note(0.6, 35, "2 percent of the gap a year", GRAY, xanchor="right", yanchor="top")
        for t in note.data:
            for key in ("twin", "key", "long"):
                t.pop(key, None)
        made._picture.data += note.data
        made._picture.layout["annotations"] += note.layout["annotations"]
        return made

    def _draw_data(self) -> Graph:
        """The steady state of the model beside the income of all countries."""
        from pymacro103.models.solowdata import incomes_graph

        return incomes_graph(self.true.country if self.true is not None else "Bolivia", self._numbers.get("α", 1 / 3), self._numbers.get("β", 1 / 3))


def human_capital(
    capital_share: float = Usual(1 / 3), human_capital_share: float | None = Usual(1 / 3), saving_rate: float = Usual(0.2), schooling_rate: float = Usual(0.1), population_growth: float = Usual(0.01), depreciation_rate: float = Usual(0.05),
    productivity: float | None = None, k0: float | None = None, h0: float | None = None, *, name: str | None = None, country: str | None = None, start: int | None = None, end: int | None = None, data: object = None,
) -> HumanCapital:  # fmt: skip
    """Growth with physical and human capital, Chapter 5: people invest a part of their income in machines, and another part in schooling.

    islandia = pm.human_capital(k0=2, h0=1)
    islandia.plot()                                            both kinds of capital, with a Play button
    pm.human_capital().change(schooling_rate=0.15).plot()      more schooling
    pm.human_capital().plot("slower convergence")              why countries converge so slowly
    pm.human_capital(human_capital_share=None).plot()          the two shares add up to 1, and growth never ends
    pm.human_capital(country="Bolivia").plot("over time")      investment, schooling, and population growth of a real country

    capital_share: α, the share of physical capital in income
    human_capital_share: β, the share of human capital. With None, it is 1 − capital_share. Then there is no steady state, and growth lasts.
    saving_rate: s_K, the part of income that people invest in physical capital
    schooling_rate: s_H, the part of income that people invest in human capital
    population_growth: n
    depreciation_rate: δ, the same for both kinds of capital
    productivity: A. Without it, 1, and in the case without a steady state a number with which the economy grows by 2 percent a year.
    k0, h0: both kinds of capital per person in year 0. Without them, the economy starts in its steady state.
    name: the name of the economy
    country: a real country. Then the data set saving_rate, schooling_rate (people of working age in secondary school), and population_growth.
    start, end, data: the years, or your own table with investment_rate and population

    The graphs are "phase diagram", "over time", and "slower convergence". With a country, there is also "data". For regressions with all countries, use pm.augmented_solow().
    """
    if country is not None or data is not None or start is not None or end is not None:
        refuse(country, data, saving_rate=saving_rate, population_growth=population_growth, schooling_rate=schooling_rate if data is None else Usual(0))
        real = Real(country, start, end, data)
        facts = {"s_K": real.mean("investment_rate", 0.01), "n": real.growth("population", 0.01)}
        school = _schooling(real.country) if data is None else None
        real.fits(HumanCapital, facts)
        made = human_capital(capital_share, human_capital_share, facts["s_K"], school or schooling_rate, facts["n"], depreciation_rate, productivity, k0, h0, name=name or real.country)
        note = {"": "The economy starts in its steady state."} if k0 is None and h0 is None else {}
        derived = {} if school is None else {"s_H": "the part of the people of working age who were in secondary school, average of 1990 to 2023, from the World Bank. It is a rough measure of investment in human capital, as in the study of Mankiw, Romer, and Weil"}
        return real.tell(made, facts, note, derived)
    numbers = {"α": capital_share, "β": human_capital_share, "s_K": saving_rate, "s_H": schooling_rate, "n": population_growth, "δ": depreciation_rate}
    numbers = {i: v for i, v in numbers.items() if v is not None}
    name = name or "Islandia"
    lasting = human_capital_share is None
    if not lasting and isinstance(human_capital_share, (int, float)) and abs(capital_share + human_capital_share - 1) < 1e-9:
        lasting = True
        numbers.pop("β")
    if productivity is None:
        productivity = 1.0
        if lasting and isinstance(capital_share, (int, float)) and 0 < capital_share < 1:
            productivity = float(f"{(0.02 + population_growth + depreciation_rate) / (saving_rate**capital_share * schooling_rate ** (1 - capital_share)):.4g}")
    numbers["A"] = productivity
    rows = human_rows(lasting)
    first = fast(HumanCapital, name, numbers | {"k": 1, "h": 1}, rows)  # every number is checked before the steady state needs it
    k = k0 if k0 is not None else first["k*"] if not lasting else 1.0
    h = h0 if h0 is not None else first["h*"] if not lasting else k * schooling_rate / saving_rate
    return fast(HumanCapital, name, numbers | {"k": k, "h": h}, rows)


def _schooling(country: str) -> float | None:
    from pymacro103 import _data

    t = _data._file("schooling.csv")
    found = t[(t.country == country) & (t.first_year == 1990)].schooling.dropna()
    return round(float(found.iloc[0]) / 100, 4) if len(found) else None


# The poverty trap -----------------------------------------------------------------------------------------


WIDE = 2  # modern production works fully at so many times the threshold


class PovertyTrap(Timed):
    """An economy with two stable steady states: a poor one, and a rich one."""

    function = called = "poverty_trap"
    keywords = ("s", "k_T", "G", "A", "α", "n", "δ", "k")
    arguments = {"s": "saving_rate", "k_T": "threshold", "G": "gain", "A": "productivity", "α": "capital_share", "n": "population_growth", "δ": "depreciation_rate", "k": "k0"}
    symbols = {"k": "k₀", "k_T": "k_T"} | SYMBOLS
    also = {"k0": "k", "k_0": "k"}
    example = "dk/dt = s y − (n + δ) k"
    positive = ("s", "k_T", "G", "A", "α", "k")
    parts = ("s", "n", "δ")
    limits = LIMITS | {
        "s": (0.001, 0.99, "It is a part of income, so 20 percent is saving_rate=0.2."), "G": (1.7, 10, "It says how many times as much modern production makes with the same capital. Below 1.7, there is no trap."),
        "α": (0.2, 0.7, "It is the part of income that goes to capital, so about a third is capital_share=1/3."), "n": (-0.03, 0.5, "It is a fraction, so 1 percent is population_growth=0.01."), "δ": (0, 1, "It is a fraction, so 5 percent is depreciation_rate=0.05."),
    }  # fmt: skip
    meaning = {
        "s": "saving rate", "k_T": "threshold, the capital per person at which modern production begins", "G": "gain, how many times as much modern production makes with the same capital", "A": "productivity of simple production", "α": "capital share",
        "n": "population growth", "δ": "depreciation rate", "k": "capital per person", "μ": "strength of the increasing returns between the two ways to produce", "m": "how modern production is: 1 is simple, and G is modern", "y": "output per person",
        "c": "consumption per person", "k_dot": "change of capital per person", "g_k": "growth rate of capital per person", "k_L": "capital in the poor steady state", "k_M": "capital at the border of the trap", "k_H": "capital in the rich steady state",
    } | MEANING  # fmt: skip
    rows = [
        "μ = ln(G) / ln(2)", "m = min(max(k / k_T, 1), 2)^μ", "y = A k^α m", "c = (1 − s) y", "dk/dt = s y − (n + δ) k", "g_k = s y / k − (n + δ)",
        "k_L = (s A / (n + δ))^(1 / (1 − α))", "k_M = ((n + δ) k_T^μ / (s A))^(1 / (α + μ − 1))", "k_H = (s A G / (n + δ))^(1 / (1 − α))",
    ]  # fmt: skip
    shown = {"g_k": (r"\frac{\dot{k}}{k}", "k̇/k"), "k_T": ("k_T", "k<sub>T</sub>"), "k_L": ("k_L", "k<sub>L</sub>"), "k_M": ("k_M", "k<sub>M</sub>"), "k_H": ("k_H", "k<sub>H</sub>")} | SHOWN
    starts = {"k": ("k_0", "k<sub>0</sub>")}
    axis_names = {"g_k": "Growth rate of capital per person"}
    axes = (("k", "y"), ("k", "g_k"), ("s", "k_L"), ("s", "k_H"), ("s", "k_M"))
    reach = REACH | {"s": (0.1, 0.4), "k_T": (5.0, 20.0), "G": (2.0, 5.0), "A": (0.5, 2.0), "α": (0.25, 0.5), "n": (0.0, 0.04), "δ": (0.02, 0.1), "k": 6.0}
    graphs = {"growth rates": "_draw_growth", "over time": "_draw_over_time", "different starts": "_draw_starts"}
    forever = ("k_L", "k_M", "k_H", "μ")
    still = forever
    path_graph = "over time"
    main = "y"
    years = 150
    when = 150

    def _solve(self) -> None:
        v = self._numbers
        if {"n", "δ"} <= v.keys() and not v["n"] + v["δ"] > 1e-12:
            raise ValueError("n + δ has to be above zero. Without it, capital per person never stops growing.")
        super()._solve()

    def _there(self, d: Drawing, start: bool = False) -> dict[str, object]:
        """Positive when the steady state exists."""
        of = d.start if start else d.now
        low, high = calc("-", of("k_T"), of("k_L")), calc("-", of("k_H"), of(f"{WIDE} k_T"))
        return {"k_L": low, "k_M": both(low, high), "k_H": high}

    def _draw_growth(self) -> Graph:
        """The growth rate of capital for every stock of capital: with increasing returns in the middle, the curve crosses the line three times."""
        d = self._drawn(0)
        letters = self._letters_of(d, "g_k", "k_M", "k_H")
        d.shift = [*letters, "equation"]
        base = max(1.4 * d.value_of(d.start("k_H")), 2.6 * d.start_numbers["k_T"], 1.3 * d.start_numbers["k"])
        high = level(base, calc("*", calc("most", calc("most", d.now("k_H"), d.now(f"{WIDE} k_T")), d.now("k")), 1.15))
        low = calc("*", high, 0.02)
        rate = d.value_of(d.start("n + δ"))
        top = level(300 * rate, calc("*", calc("most", d.now("100 (n + δ)"), calc("most", d.now("100 s y / k", at={"k": d.now(f"{WIDE} k_T")}), d.now("100 s y / k", at={"k": d.now("k_T")}))), 1.4))
        for source, color, name in (("100 s y / k", BLUE, "investment for each unit of capital"), ("100 (n + δ)", INK, "what each unit of capital needs")):
            xs = d.sweep("k", low, high, "k", 240)
            d.old(xs, d.sweep("k", low, high, source, 240, start=True), d.sweep("k", low, high, source, 240), color, name, visible=when(d.shift, True, False))
            d.line(xs, d.sweep("k", low, high, source, 240), color, f"k = %{{x:.3~g}}<br>{name}: %{{y:.3~g}} percent")
        line = d.now("100 (n + δ)")
        there = self._there(d)
        for i, name, color in (("k_L", "poor", INK), ("k_M", "border", ALONG), ("k_H", "rich", GAP)):
            seen = if_positive(there[i], True, False)
            hover = words(f"{'the border of the trap' if i == 'k_M' else f'the {name} steady state'}<br>k = ", d.now(i))
            if i == "k_M":
                d.dot(d.now(i), line, color=color, hollow=False, symbol="diamond", hover=hover, visible=seen)
            else:
                d.mark(d.now(i), line, color=color, hover=hover, visible=seen)
            d.note(d.now(i), line, if_positive(there[i], words(f"<b>{name}</b><br>k = ", d.now(i)), ""), color, yanchor="top" if i != "k_M" else "bottom", yshift=-8 if i != "k_M" else 8)
        k, at = d.now("k", year=CLOCK), {"year": CLOCK}
        gain = d.now("100 s y / k", **at)
        d.line([k, k], [d.now("100 (n + δ)", **at), gain], SHIFT, words("growth of capital: ", d.now("100 g_k", **at), " percent a year"), width=6)
        d.dot(k, gain, color=INK, hover=words("year ", CLOCK, "<br>k = ", k))
        d.layout["xaxis"], d.layout["yaxis"] = axis("Capital per person, k", range=[0, high]), axis("Percent a year", range=[0, top])
        d.layout["margin"] |= {"r": 24}
        d.legend = [
            {"mark": "line", "text": "investment for each unit of capital, s y/k", "color": BLUE, "show": True}, {"mark": "line", "text": "what each unit needs, n + δ", "color": INK, "show": True}, {"mark": "line", "text": "growth of capital", "color": SHIFT, "show": True},
            {"mark": "dash", "text": self._dashed(d), "color": QUIET, "traces": [i for i, t in enumerate(d.data) if t.get("line", {}).get("dash") == "dash"]},
        ]  # fmt: skip
        now, old = self._fate(d), self._fate(d, True)
        if self._switch:
            now = words("The lines are the ones of the years ", "until" if "lasts" in self._switch_words() else "from", " year ", d.now(next(iter(self._switch_words()))), if_positive(1, "." if "lasts" in self._switch_words() else " on.", ""))
        if self._as_taught() and not d.named and not self._switch:
            text = {
                "s": "The curve moves, and the line stays.", "A": "The curve moves, and the line stays.", "k_T": "The middle part of the curve moves.", "G": "The right part of the curve moves.", "α": "The curve has another form.",
                "n": "The line moves, and the curve stays.", "δ": "The line moves, and the curve stays.", "k": "k is on the axis, so nothing moves. The economy only starts at another place.",
            }  # fmt: skip
            one_letter_steps(d, old, {i: (*WHY[i], v) for i, v in text.items()}, now, what="picture")
        g = d.now("100 g_k", **at)
        first = words("Year ", CLOCK, ": k = ", k, ", and capital per person ", if_positive(calc("-", size(g), 0.005), words(if_positive(g, "grows", "falls"), " by ", size(g), " percent a year"), "stands still"), ". ", now)
        return d.finish(
            words("Is ", d.place(), " caught in poverty?"), d.story([], letters, "Raise s until the poor steady state disappears. What happens when you press Play then?", [], first, []), d.sliders(letters),
            [*d.equation("g_k"), *d.equation("k_L"), *d.equation("k_H")], "between the two ways to produce, more capital makes each unit of capital more productive", clock={"last": self.years, "unit": "year", "pace": 70}, height=440,
        )  # fmt: skip

    def _fate(self, d: Drawing, start: bool = False) -> object:
        """Where the economy goes in the end, in words."""
        of = d.start if start else d.now
        there = self._there(d, start)
        end = of("k", year=1000)
        poor = both(there["k_L"], calc("-", calc("*", of("k_L"), 0.02), size(calc("-", end, of("k_L")))))
        return if_positive(
            there["k_M"],
            if_positive(poor, words("The economy goes to the poor steady state, k = ", of("k_L"), ", because it starts below the border, k = ", of("k_M"), "."), words("The economy goes to the rich steady state, k = ", of("k_H"), ".")),
            if_positive(there["k_H"], words("There is no trap: every start leads to k = ", of("k_H"), "."), words("There is no rich steady state: every start leads to k = ", end, ".")),
        )  # fmt: skip

    def _draw_over_time(self) -> Graph:
        """Output per person over the years, on a ratio scale."""
        d = self._drawn()
        letters = self._letters_of(d, "k_dot", "y")
        d.shift, d.timed = [*letters, "equation"], True
        n = self.years
        d.time(["y"], n, label="Output per person, y")
        until = next(iter(self._switch_words()), None)
        if until == "lasts":
            t = d.now("lasts")
            d.line([t, t], [0, d.now("y", year=t)], GAP, words("the change ends in year ", t), width=1.6, dash="dot")
        d.layout["margin"] |= {"r": 90}
        now, old = self._fate(d) if not self._switch else "", self._fate(d, True)
        if self._as_taught() and not d.named and not self._switch:
            path_steps(d, lambda t, was: (d.start if was else d.now)("y", year=t), n, "output per person", [(i, *WHY[i], now) for i in letters], begin=old, jumps=False)
        if until == "lasts":
            passed = calc("-", d.now("k", year=d.now("lasts")), d.start("k_M"))
            now = words("When the change ends in year ", d.now("lasts"), ", capital is ", d.now("k", year=d.now("lasts")), ". ", if_positive(passed, "This is above the border of the trap, so the economy goes on to the rich steady state alone. A policy for some years changed the future forever.", "This is still below the border of the trap, so the economy falls back to the poor steady state. The policy ended too early."))
        tell = [words(instead(f"output per person after {n} years", d.start("y", year=n), d.now("y", year=n)))]
        return d.finish(
            words("The way of ", d.place(), " over the years"), d.story([], letters, "Move T. How many years does the policy need?" if until == "lasts" else "Raise k₀ slowly. Where is the border?", [], now or old, tell), d.sliders(letters), [*d.equation("k_dot"), *d.equation("k_M")],
            "a small difference at the start can become a large one", height=430,
        )  # fmt: skip

    def _draw_starts(self) -> Graph:
        """The same economy with different starts: some go to the poor steady state, and the others to the rich one."""
        if self._switch:
            raise ValueError("This graph is for an economy whose numbers stay. Leave out lasts= and begins=.")
        d = Drawing(self)
        letters = [i for i in d.needs("k_dot", "y") if i != "k"]
        d.shift = [*letters, "equation"]
        n = 120
        time = list(range(n + 1))
        top = level(1.4 * max(d.value_of(d.start("k_H")), 2.2 * d.start_numbers["k_T"]), calc("*", calc("most", d.now("k_H"), d.now(f"{WIDE} k_T")), 1.2))
        there = self._there(d)
        scale = d.now(f"{WIDE} k_T")
        for part in (0.1, 0.25, 0.4, 0.5, 0.55, 0.6, 0.65, 0.7, 0.8, 1.0, 1.3, 1.7, 2.1):
            first = calc("*", scale, part)
            ys = d.years(n, "k", at={"k": first})
            end = calc("last", ys)
            d.line(time, ys, if_positive(calc("-", end, d.now(f"{WIDE} k_T × 0.98")), GAP, INK), "year %{x}<br>k = %{y:.3~g}", width=1.8)
        border = d.now("k_M")
        d.line([0, n], [border, border], ALONG, words("the border of the trap: k = ", border), width=1.8, dash="dot", visible=if_positive(there["k_M"], True, False))
        d.note(n, border, if_positive(there["k_M"], "the border", ""), ALONG, xanchor="right", yanchor="bottom")
        d.layout["xaxis"], d.layout["yaxis"] = axis("Year", range=[0, n]), axis("Capital per person, k", range=[0, top])
        d.layout["margin"] |= {"r": 24}
        d.legend = [{"mark": "line", "text": "starts that lead to the rich steady state", "color": GAP, "show": True}, {"mark": "line", "text": "starts that lead to poverty", "color": INK, "show": True}, {"mark": "dots", "text": "the border", "color": ALONG, "show": True}]
        first = if_positive(there["k_M"], words("Economies that start below k = ", border, " end poor, and the ones that start above it end rich, although all of them have the same saving rate and the same technology."), if_positive(there["k_H"], "There is no trap: all starts lead to the same rich steady state.", "There is no rich steady state: all starts lead to the same poor one."))
        return d.finish(words("Where different starts lead in ", d.place()), d.story([], letters, "Raise s a little. How does the border move?", [], first, []), d.sliders(letters), d.equation("k_M"), "history matters when there are two stable steady states", height=430)  # fmt: skip


def poverty_trap(
    saving_rate: float = Usual(0.2), threshold: float = Usual(8), productivity: float = Usual(1), gain: float = Usual(3), capital_share: float = Usual(1 / 3), population_growth: float = Usual(0.01), depreciation_rate: float = Usual(0.05),
    k0: float | None = None, *, name: str | None = None,
) -> PovertyTrap:  # fmt: skip
    """A poverty trap, Chapter 5: with too little capital, a country stays poor, although it could be rich.

    islandia = pm.poverty_trap()
    islandia.plot()                                                three places where capital stands still, with a Play button
    islandia.plot("different starts")                              the same economy with many different starts
    islandia.change(saving_rate=0.25).plot()                       with more saving, the trap disappears
    islandia.change(saving_rate=0.3, lasts=15).plot("over time")   fifteen years of high saving. Are they enough?
    islandia.change(saving_rate=0.3, lasts=25).plot("over time")
    islandia.change(k0=11).plot("over time")                       foreign aid that brings the country over the border

    Production is simple below the threshold, y = A kᵅ. Between the threshold and twice the threshold, it becomes modern step by step. Above that, it is modern, and
    the same capital makes `gain` times as much. In the middle, returns increase, and this makes the trap.

    saving_rate: s
    threshold: k_T, the capital per person at which modern production begins
    productivity: A, the productivity of simple production
    gain: G, how many times as much modern production makes
    capital_share: α
    population_growth: n
    depreciation_rate: δ
    k0: capital per person in year 0. Without it, the economy starts in the poor steady state.
    name: the name of the economy

    The graphs are "growth rates", "over time", and "different starts".
    """
    numbers = {"s": saving_rate, "k_T": threshold, "G": gain, "A": productivity, "α": capital_share, "n": population_growth, "δ": depreciation_rate}
    name = name or "Islandia"
    first = PovertyTrap.make(name, **numbers, k=1 if k0 is None else k0)
    if k0 is not None:
        return first
    return PovertyTrap.make(name, **numbers, k=first["k_L"] if first["k_L"] < first["k_T"] else first["k_H"])


__all__ = ["HumanCapital", "PovertyTrap", "human_capital", "poverty_trap"]
