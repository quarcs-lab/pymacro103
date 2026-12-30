"""The small open economy of Chapter 4: it lends and borrows abroad at a given interest rate, so its people can smooth their consumption.

People own a, which is capital at home and foreign assets together. Capital moves between countries at once, so k jumps when productivity
changes, and foreigners pay for the difference. What people own cannot jump. So a is the stock of this model, and foreign assets are b = a − k.
"""

from __future__ import annotations

from pymacro103._facts import Usual
from pymacro103._live import Graph, calc, if_positive, level, words
from pymacro103._look import ALONG, BLUE, GAP, INK, QUIET, axis
from pymacro103._say import goes
from pymacro103._steps import instead, size
from pymacro103._words import typed
from pymacro103.models._make import fast
from pymacro103.models._paths import one_letter_steps, panel_steps
from pymacro103.models._timed import LIMITS, MEANING, REACH, SHOWN, SYMBOLS, Announced

WHY = {
    "A": ("Productivity rises", "Productivity falls"),
    "r": ("The world interest rate rises", "The world interest rate falls"),
    "ρ": ("People become less patient", "People become more patient"),
    "a": ("People own more", "People own less"),
    "α": ("Capital becomes more important in production", "Capital becomes less important in production"),
    "σ": ("People move consumption between years more easily", "People want a smoother consumption"),
    "A_2": ("Productivity will be higher from year T on", "Productivity will be lower from year T on"),
}  # fmt: skip


def rows_for(letters: set[str]) -> list[str]:
    plan = next((i for i in ("lasts", "begins") if i in letters), None)
    return [
        "k = (α A / r)^(1 / (1 − α))",
        "y = A k^α",
        "w = y − r k",
        "g_c = σ (r − ρ)",
        *([] if plan is None else [
            "w_2 = (1 − α) A_2 (α A_2 / r)^(α / (1 − α))",
            f"W = w / r + (w_2 − w) / r × exp(−r ({plan} − t))",
            "dt/dt = 1",
        ]),
        *(["W = w / r"] if plan is None else []),
        "c = (r − g_c) (a + W)",
        "b = a − k",
        "da/dt = r a + w − c",
        "CA = 100 × a_dot / y",
        "TB = 100 × (y − c) / y",
    ]  # fmt: skip


RULE = "The interest rate has to be higher than the growth rate of consumption, r > σ (r − ρ). If not, no plan is the best one."


class SmallOpenEconomy(Announced):
    """A country that is too small to move the interest rate of the world."""

    function = called = "small_open_economy"
    keywords = ("α", "r", "ρ", "σ", "A", "A_2", "lasts", "begins", "a", "t")
    arguments = {"α": "capital_share", "r": "world_interest_rate", "ρ": "discount_rate", "σ": "intertemporal_elasticity", "A": "productivity", "A_2": "later_productivity", "a": "wealth"}
    symbols = {"a": "a₀", "A_2": "A₂"} | SYMBOLS
    also = {"a0": "a", "a_0": "a"}
    needs = "r − σ (r − ρ)"
    no_path = f"{RULE} Move ρ up or σ down."
    main_answer = "c"
    later = {"A": "A_2"}
    stocks = ("a",)
    example = "da/dt = r a + w − c"
    positive = ("r", "A", "α", "A_2", "σ")
    parts = ("r", "ρ")
    limits = LIMITS | {
        "α": (0.05, 0.8, "It is the part of income that goes to capital, so about a third is capital_share=1/3."),
        "r": (0.001, 0.5, "It is a fraction, so 4 percent is world_interest_rate=0.04."), "ρ": (0.001, 0.5, "It is a fraction, so 4 percent is discount_rate=0.04."),
        "σ": (0.05, 1, "In this model it is at most 1. With more, people would save without an end when the interest rate is high."),
    }  # fmt: skip
    meaning = {
        "α": "capital share, the part of income that goes to capital", "r": "world interest rate", "ρ": "discount rate", "σ": "intertemporal elasticity", "A": "productivity",
        "A_2": "productivity from year T on", "a": "wealth per person, capital at home and foreign assets together", "t": "the year", "k": "capital per person at home",
        "y": "output per person", "w": "labor income per person", "w_2": "labor income per person from year T on", "g_c": "growth rate of consumption",
        "W": "value today of all future labor income", "c": "consumption per person", "b": "foreign assets per person (below zero: foreign debt)", "a_dot": "saving per person, the current account",
        "CA": "current account (percent of output)", "TB": "trade balance (percent of output)", "t_dot": "one year follows another",
    } | MEANING | {"begins": "year in which productivity changes", "lasts": "years until productivity changes again"}  # fmt: skip
    shown = {"A_2": ("A_2", "A<sub>2</sub>"), "w_2": ("w_2", "w<sub>2</sub>"), "CA": (r"\frac{\dot{a}}{y}", "ȧ/y"), "TB": (r"\frac{y - c}{y}", "(y − c)/y"), "g_c": (r"\frac{\dot{c}}{c}", "ċ/c")} | SHOWN
    starts = {"a": ("a_0", "a<sub>0</sub>")}
    axis_names = {"c": "Consumption per person, c", "CA": "Current account (percent of output)", "b": "Foreign assets per person, b", "k": "Capital per person at home, k"}
    axes = (("A", "c"), ("r", "k"), ("r", "b"), ("a", "c"), ("ρ", "c"), ("A", "k"), ("ρ", "CA"))
    reach = REACH | {"α": (0.2, 0.5), "r": (0.02, 0.1), "ρ": (0.02, 0.1), "σ": (0.1, 1.0), "A": (0.6, 1.5), "A_2": (0.6, 1.5), "a": (0.0, 60.0)}
    graphs = {"over time": "_draw_over_time", "capital": "_draw_capital", "how long": "_draw_how_long"}
    path_graph = "over time"
    columns = ("c", "b", "CA")
    main = "c"
    years = 50
    when = 50

    @classmethod
    def rows_of(cls, letters: set[str]) -> list[str]:
        return rows_for(letters)

    def _read(self, text: str) -> None:
        super()._read(text)
        self.graphs = {i: v for i, v in type(self).graphs.items() if i != "how long" or self._switch_words()}

    def _solve(self) -> None:
        v = self._numbers
        if {"r", "ρ", "σ"} <= v.keys() and not v["r"] - v["σ"] * (v["r"] - v["ρ"]) > 1e-9:
            raise ValueError(RULE)
        super()._solve()

    def change(self, *lines: str, name: str | None = None, lasts: int | None = None, begins: int | None = None, foreign_assets: float | None = None, **new):
        """A copy of the economy with other numbers. The first economy stays as it is.

        chile.change(productivity=0.9)                 productivity falls for good
        chile.change(productivity=0.9, lasts=5)        it falls for five years, and everybody knows it
        chile.change(productivity=1.2, begins=10)      news today: in ten years, productivity will be higher
        chile.change(world_interest_rate=0.05)         the world interest rate rises
        chile.change(foreign_assets=-3)                another debt in year 0

        What people own, a, cannot jump. Capital can: foreigners bring it, or take it away, at once.
        """
        if foreign_assets is not None:
            if lasts is not None or begins is not None:
                raise ValueError("foreign_assets is a number of year 0, so it has no end and no later beginning.")
            made = super().change(*lines, **new) if lines or new else self
            return super().change(*lines, name=name, **new, wealth=float(foreign_assets) + made["k"])
        return super().change(*lines, name=name, lasts=lasts, begins=begins, **new)

    # The graphs ---------------------------------------------------------------------------------------------

    def _draw_over_time(self) -> Graph:
        """Output, consumption, foreign assets, and the current account over the years."""
        d = self._drawn()
        letters = self._letters_of(d, "c", "b", "CA")
        d.shift, d.timed = [*letters, "equation"], True
        n = self.years
        self._four(d, [("y", "Output", "per person, y", None), ("c", "Consumption", "per person, c", None), ("b", "Foreign assets", "per person, b", None), ("CA", "Current account", "percent of output, ȧ/y", None)], n)
        d.legend = d.legend[:2]
        for t in d.data:  # output and the current account jump in one moment, so their lines have steps
            if t.get("yaxis") in ("y", "y4") and "line" in t:
                t["line"]["shape"] = "hv"
        both = [d.years(n, i, **more) for i in ("y", "c") for more in ({}, {"start": True})]
        most, least = calc("max", both[0]), calc("min", both[0])
        for one in both[1:]:
            most, least = calc("most", most, calc("max", one)), calc("least", least, calc("min", one))
        room = calc("*", calc("most", calc("-", most, least), calc("*", most, 0.1)), 0.25)
        for i in ("yaxis", "yaxis2"):  # the same part of the axis for output and consumption, so that their jumps can be compared
            d.layout[i]["range"] = [calc("-", least, room), calc("+", most, room)]
        c0, c1, y0, y1 = d.start("c", year=0), d.now("c", year=0), d.start("y", year=0), d.now("y", year=0)
        ca = d.now("CA", year=0)
        if self._as_taught() and not d.named:
            late = words(instead("Consumption", d.start("c", year=n), d.now("c", year=n)), ", and ", instead("foreign assets", d.start("b", year=n), d.now("b", year=n)), ". Consumption had only one jump, in year 0, because people knew the whole plan.")
            panel_steps(
                d, {i: v for i, v in WHY.items() if i in letters}, n, [("", "y", "output"), ("2", "c", "consumption"), ("4", "CA", "the current account, in percent of output,")],
                "Capital leaves or enters the country at once, until it earns the world interest rate again. So output jumps too. Consumption jumps to the level that people can keep with all their future income.",
                late, words("Without a change, people consume ", d.start("c"), " a year, and the current account is ", d.start("CA"), " percent of output."), "Year 0: capital, output, and consumption jump",
            )  # fmt: skip
        calm = calc("-", 0.005, size(ca))
        still = words("In year 0, output is ", y1, " and consumption is ", c1, ". ", if_positive(calm, "The current account is zero: people consume all their income.", words("The current account is ", ca, " percent of output, so the country ", if_positive(ca, "lends to the rest of the world.", "borrows from the rest of the world."))))
        tell = [words(goes(d, "output in year 0", y1, y0), ", and ", goes(d, "consumption", c1, c0))]
        ask = "Lower A₂ to the new A, so that the change lasts forever. What happens to the current account?" if self._switch_words() else "Lower A. Does the current account change? Then try .change(productivity=0.9, lasts=5) and compare."
        return d.finish(
            words("Consumption and foreign assets in ", d.place()), d.story([], letters, ask, [], still, tell), d.sliders(letters),
            [*d.equation("c"), *d.equation("a_dot")], "people consume what their wealth and all their future labor income pay forever", height=520,
        )  # fmt: skip

    def _draw_capital(self) -> Graph:
        """The world interest rate decides how much capital works at home. What people own decides who owns it."""
        d = self._drawn(0)
        letters = self._letters_of(d, "k", "a")
        d.shift = [*letters, "equation"]
        k, a = d.now("k", year=0), d.now("a", year=0)
        high = level(1.5 * max(d.value_of(d.start("k")), d.start_numbers["a"]), calc("*", calc("most", k, a), 1.2))
        low = calc("*", high, 0.03)
        top = level(300 * d.start_numbers["r"], calc("*", d.now("r"), 180))
        d.pair("", "100 α A side^(α − 1)", "100 α A side^(α − 1)", "side", (low, high), top, BLUE, "what capital earns at home", "k = %{x:.3~g}<br>f′(k) = %{y:.3~g} percent", straight=False, even=False, rides=False, pivot=k)
        d.pair("", "100 r", "100 r", "side", (low, high), top, INK, "the world interest rate", "r = %{y:.3~g} percent", straight=True, rides=False)
        rate = calc("*", d.now("r"), 100)
        d.line([k, a], [rate, rate], GAP, words("foreign assets: b = ", d.now("b", year=0)), width=7)
        for x, x0, text, color in ((k, d.start("k", year=0), "k", INK), (a, d.start("a", year=0), "a", ALONG)):
            d.old_dot(x0, calc("*", d.start("r"), 100), (x, rate), color)
            d.line([x, x], [0, rate], color, width=1.3, dash="dot")
            d.dot(x, rate, color=color, hover=words(f"{text} = ", x))
            d.note(x, 0, words(f"{text} = ", x), color, yanchor="bottom", xanchor="left", xshift=4, yshift=3 if text == "k" else 21)
        d.layout["xaxis"], d.layout["yaxis"] = axis("Capital per person, k", range=[0, high]), axis("Percent a year", range=[0, top])
        d.layout["margin"] |= {"r": 24}
        d.legend = [
            {"mark": "line", "text": "what capital earns at home, f′(k)", "color": BLUE, "show": True}, {"mark": "line", "text": "world interest rate, r", "color": INK, "show": True},
            {"mark": "line", "text": "foreign assets, or foreign debt", "color": GAP, "show": True}, {"mark": "dash", "text": "dashed: before the change", "color": QUIET, "traces": [i for i, t in enumerate(d.data) if t.get("line", {}).get("dash") == "dash"]},
        ]  # fmt: skip
        b = d.now("b", year=0)
        result = words(goes(d, "Capital at home", d.start("k", year=0), k), ", and ", goes(d, "foreign assets", d.start("b", year=0), b), ".")
        if self._as_taught() and not d.named:
            result = words(goes(d, "Capital at home", k, d.start("k", year=0)), ", and ", goes(d, "foreign assets", b, d.start("b", year=0)), ".")
            text = {"A": "The curve shifts, and the world interest rate stays. Capital moves until it earns the same at home and abroad.", "α": "The curve has another form, and the world interest rate stays.", "r": "The line shifts, and the curve stays. The economy moves along the curve.", "a": "Neither line moves. Another part of the same capital belongs to the people of the country."}
            one_letter_steps(d, words("Capital at home is ", d.start("k", year=0), ", because there it earns the world interest rate. People own ", d.start("a", year=0), "."), {i: (*WHY[i], v) for i, v in text.items()}, result, what="picture")
        first = words("At the world interest rate, k = ", k, " works at home. People own a = ", a, ", so ", if_positive(b, words("they have ", b, " of foreign assets."), words("foreigners own ", size(b), " of the capital at home.")))
        tell = [words(goes(d, "capital at home", k, d.start("k", year=0)), ", and ", goes(d, "foreign assets", b, d.start("b", year=0)))]
        return d.finish(
            words("Capital and foreign assets of ", d.place()), d.story([], letters, "Lower r. Who pays for the new capital?", [], first, tell), d.sliders(letters), [*d.equation("k"), *d.equation("b")],
            "in a closed economy, k would be equal to a", height=430,
        )  # fmt: skip

    def _draw_how_long(self) -> Graph:
        """The jump of consumption and the current account of year 0, for changes that last a short or a long time."""
        word = next(iter(self._switch_words()), None)
        if word is None:
            raise ValueError('This graph is about a change that ends or begins later, such as .change(productivity=0.9, lasts=5).plot("how long").')
        d = self._drawn()
        letters = self._letters_of(d, "c", "CA")
        d.shift = [i for i in letters if i != word] + ["equation"]
        d.timed = True
        xs = list(range(1, 61))
        c, ca = d.at(word, xs, "c"), d.at(word, xs, "CA")
        before = d.start("c")
        d.line(xs, c, BLUE, "%{x} years<br>consumption in year 0: %{y:.3~g}")
        d.line([1, 60], [before, before], INK, width=1.4, dash="dot")
        d.note(60, before, "without the change", INK, xanchor="right", yanchor="bottom")
        d.dot(d.now(word), d.now("c"), color=BLUE, hover=words("consumption in year 0: ", d.now("c")))
        d.line(xs, ca, ALONG, "%{x} years<br>current account in year 0: %{y:.3~g} percent of output", panel="2")
        d.dot(d.now(word), d.now("CA"), color=ALONG, panel="2", hover=words("current account in year 0: ", d.now("CA")))
        base = d.value_of(d.start("c"))
        most, least = (calc(i[0], calc(i[1], c), before) for i in (("most", "max"), ("least", "min")))
        room = calc("+", calc("*", calc("-", most, least), 0.15), 0.01 * base)
        titles = ("Years until the change ends, T" if word == "lasts" else "Years until the change comes, T")
        d.layout["xaxis"], d.layout["xaxis2"] = axis(titles, range=[0, 60]), axis(titles, range=[0, 60], anchor="y2")
        d.layout["yaxis"] = axis("Consumption in year 0", range=[calc("-", least, room), calc("+", most, room)])
        d.layout["yaxis2"] = axis("Current account in year 0 (percent)", range=d.range([ca], [ca, 0]), anchor="x2")
        d.two_panels()
        d.layout["margin"] |= {"r": 20}
        first = words("The change ", "lasts " if word == "lasts" else "comes in ", d.now(word), " years. Consumption is ", d.now("c"), " in year 0 and not ", before, ", and the current account is ", d.now("CA"), " percent of output.")
        ask = "Move T. When does the country borrow, and when does it accept lower consumption?" if word == "lasts" else "Move T. Why does good news lead to foreign debt?"
        made = d.finish(words("How long a change lasts, and what people do in ", d.place()), d.story([], letters, ask, [], first, []), d.sliders(letters, (word,)), [*d.equation("W"), *d.equation("c")],
                        "people borrow for a bad time that ends, and they adjust to one that stays" if word == "lasts" else "news about the future works today", height=420)  # fmt: skip
        made._picture.story["inputs"] = []
        return made


def small_open_economy(
    world_interest_rate: float = Usual(0.04), discount_rate: float | None = None, productivity: float = Usual(1), foreign_assets: float = Usual(0), capital_share: float = Usual(1 / 3),
    intertemporal_elasticity: float = Usual(1), *, name: str | None = None,
) -> SmallOpenEconomy:  # fmt: skip
    """The small open economy of Chapter 4: a country that lends and borrows at the interest rate of the world.

    islandia = pm.small_open_economy()
    islandia.change(productivity=0.9).plot()               productivity falls for good: consumption falls as much as income
    islandia.change(productivity=0.9, lasts=5).plot()      it falls for five years: people borrow abroad, and consumption falls much less
    islandia.change(productivity=1.2, begins=10).plot()    good news about the future: people consume more today, and borrow
    islandia.change(productivity=0.9, lasts=5).plot("how long")
    islandia.change(world_interest_rate=0.03).plot("capital")    foreign capital comes in

    world_interest_rate: r, which this country cannot change
    discount_rate: ρ. Without it, it is equal to the world interest rate, as in the book. Then consumption is the same in every year.
    productivity: A
    foreign_assets: b in year 0, what people own abroad. Below zero, it is foreign debt.
    capital_share: α, the part of income that goes to capital
    intertemporal_elasticity: σ. It matters only when the discount rate is not equal to the interest rate.
    name: the name of the economy

    The graphs are "over time" and "capital", and "how long" for a change with lasts= or begins=. For the current account of a real country, use
    pm.current_account("Bolivia").
    """
    numbers = {"α": capital_share, "r": world_interest_rate, "ρ": world_interest_rate if discount_rate is None else discount_rate, "σ": intertemporal_elasticity, "A": productivity}
    name = name or "Islandia"
    first = fast(SmallOpenEconomy, name, numbers | {"a": 1}, rows_for(set()))  # every number is checked before wealth needs it
    if isinstance(foreign_assets, bool) or not isinstance(foreign_assets, (int, float)):
        raise ValueError(f"foreign_assets is a number, such as foreign_assets=-2 for a debt, and not {typed(foreign_assets) if isinstance(foreign_assets, float) else repr(foreign_assets)}.")
    return fast(SmallOpenEconomy, name, numbers | {"a": float(foreign_assets) + first["k"]}, rows_for(set()))




def with_wealth(*, name: str | None = None, **numbers) -> SmallOpenEconomy:
    """The same economy when a student types the wealth a instead of the foreign assets."""
    letters = {word: letter for letter, word in SmallOpenEconomy.arguments.items()}
    return SmallOpenEconomy.make(name or "Islandia", **{letters.get(i, i): v for i, v in numbers.items()})


__all__ = ["SmallOpenEconomy", "small_open_economy"]
