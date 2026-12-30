"""Growth that lasts, Chapter 5: the AK model and learning by doing. Both have no slow way to a steady state, because capital has no diminishing returns."""

from __future__ import annotations

from pymacro103._draw import Drawing
from pymacro103._facts import Usual
from pymacro103._live import Graph, calc, if_positive, level, pick, when, words
from pymacro103._look import ALONG, BLUE, GAP, INK, SHIFT, axis
from pymacro103._say import goes, tenth
from pymacro103._steps import instead, size
from pymacro103.models._make import Book
from pymacro103.models._paths import lines_over_time, one_letter_steps, path_steps, several
from pymacro103.models._timed import LIMITS, MEANING, REACH, SHOWN, SYMBOLS, Announced


def percent(x: object) -> dict:
    return calc("*", x, 100)


def grows(who: str, rate: object) -> dict:
    """Output grows by 2 percent a year. A rate below zero is a fall."""
    return words(who, " ", if_positive(calc("-", size(rate), 5e-5), words(if_positive(rate, "grows by ", "falls by "), size(percent(rate)), " percent a year"), "does not grow"))


WHY = {
    "ρ": ("People become less patient, so they save less", "People become more patient, so they save more"),
    "A": ("Each unit of capital produces more", "Each unit of capital produces less"),
    "σ": ("People move consumption between years more easily", "People want a smoother consumption"),
    "k": ("The economy starts with more capital", "The economy starts with less capital"),
    "ρ_2": ("People will be less patient from year T on", "People will be more patient from year T on"),
    "A_2": ("Capital will produce more from year T on", "Capital will produce less from year T on"),
    "lasts": ("The change lasts longer", "The change ends earlier"), "begins": ("The change comes later", "The change comes earlier"),
}  # fmt: skip


# The AK model --------------------------------------------------------------------------------------------


def ak_rows(letters: set[str]) -> list[str]:
    plan = next((i for i in ("lasts", "begins") if i in letters), None)
    return [
        "y = A k",
        "θ = (1 − σ) A + σ ρ",
        *(["c = θ k"] if plan is None else [
            "θ_2 = (1 − σ) A_2 + σ ρ_2",
            f"v = 1 / θ + (1 / θ_2 − 1 / θ) exp(−θ ({plan} − t))",
            "c = k / v",
            "dt/dt = 1",
        ]),
        "dk/dt = y − c",
        "g = σ (A − ρ)",
        "g_y = k_dot / k",
        "s = 1 − c / y",
    ]  # fmt: skip


RULE = "Consumption has to be above zero: (1 − σ) A + σ ρ > 0. If not, people would save all their income for a future that never comes, and no plan is the best one."


class AK(Announced):
    """Output is proportional to capital, so growth never slows down."""

    function = called = "ak"
    keywords = ("A", "ρ", "σ", "A_2", "ρ_2", "lasts", "begins", "k", "t")
    arguments = {"A": "productivity", "ρ": "discount_rate", "σ": "intertemporal_elasticity", "A_2": "later_productivity", "ρ_2": "later_discount_rate", "k": "k0"}
    symbols = {"k": "k₀", "A_2": "A₂", "ρ_2": "ρ₂"} | SYMBOLS
    also = {"k0": "k", "k_0": "k"}
    later = {"A": "A_2", "ρ": "ρ_2"}
    needs = "(1 − σ) A + σ ρ"
    no_path = f"{RULE} Move ρ up or A down."
    main_answer = "c"
    example = "dk/dt = A k − c"
    positive = ("A", "ρ", "σ", "k", "A_2", "ρ_2")
    parts = ("ρ", "ρ_2")
    limits = LIMITS | {"A": (0.001, 2, "It is output for each unit of capital, minus depreciation, so it is also the interest rate, such as 0.06."), "ρ": (0.0001, 0.5, "It is a fraction, so 4 percent is discount_rate=0.04."), "σ": (0.05, 10, "It is about 1 in many textbooks.")}
    meaning = {
        "A": "productivity, output for each unit of capital", "ρ": "discount rate", "σ": "intertemporal elasticity", "A_2": "productivity from year T on", "ρ_2": "discount rate from year T on",
        "k": "capital per person", "t": "the year", "y": "output per person", "θ": "consumption for each unit of capital", "θ_2": "consumption for each unit of capital from year T on",
        "v": "capital for each unit of consumption", "c": "consumption per person", "k_dot": "change of capital per person", "g": "growth rate of consumption",
        "g_y": "growth rate of output and capital", "s": "saving rate", "t_dot": "one year follows another",
    } | MEANING  # fmt: skip
    shown = {"g": ("g", "g"), "g_y": (r"\frac{\dot{y}}{y}", "ẏ/y"), "A_2": ("A_2", "A<sub>2</sub>"), "ρ_2": (r"\rho_2", "ρ<sub>2</sub>"), "θ_2": (r"\theta_2", "θ<sub>2</sub>")} | SHOWN
    starts = {"k": ("k_0", "k<sub>0</sub>")}
    axis_names = {"g": "Growth rate, g", "s": "Saving rate, s"}
    axes = (("ρ", "g"), ("A", "g"), ("σ", "g"), ("ρ", "s"), ("A", "s"), ("k", "c"), ("k", "y"))
    reach = REACH | {"A": (0.03, 0.15), "ρ": (0.01, 0.1), "σ": (0.2, 2.0), "k": 3.0, "A_2": (0.03, 0.15), "ρ_2": (0.01, 0.1)}
    graphs = {"over time": "_draw_over_time", "growth": "_draw_growth", "returns": "_draw_returns"}
    path_graph = "over time"
    columns = ("c", "y")
    main = "g"
    years = 60
    when = 60

    @classmethod
    def rows_of(cls, letters: set[str]) -> list[str]:
        return ak_rows(letters)

    def _read(self, text: str) -> None:
        super()._read(text)
        if "A_2" in self._numbers:  # both the numbers of today and the ones of later
            self.needs = "min((1 − σ) A + σ ρ, (1 − σ) A_2 + σ ρ_2)"
        self.graphs = {i: v for i, v in type(self).graphs.items() if i == "over time" or not self._switch_words()}  # the others have no time

    def _solve(self) -> None:
        v = self._numbers
        for a, r in (("A", "ρ"), ("A_2", "ρ_2")):
            if {a, r, "σ"} <= v.keys() and not (1 - v["σ"]) * v[a] + v["σ"] * v[r] > 1e-9:
                raise ValueError(RULE)
        super()._solve()

    def _draw_over_time(self) -> Graph:
        """Output and consumption over the years, on a ratio scale."""
        d = self._drawn()
        letters = self._letters_of(d, "c", "y")
        d.shift, d.timed = [*letters, "equation"], True
        n = self.years
        lines = [(d.years(n, i), d.years(n, i, start=True), color, name) for i, color, name in (("y", BLUE, "output per person"), ("c", ALONG, "consumption per person"))]
        lines_over_time(self, d, lines, n)
        c0, c1 = d.start("c", year=0), d.now("c", year=0)
        plan = self._switch_words()
        word = next(iter(plan), None)
        if word:
            until = d.now(word)
            d.line([until, until], [d.now("c", year=until), d.now("y", year=until)], INK, words("year ", until, ": the numbers change again"), width=1.4, dash="dot")
        if self._as_taught() and not d.named:
            rate = words("In the long run, the economy grows by ", percent(d.now("g", year=n)), " percent a year, and not by ", percent(d.start("g", year=n)), ".")
            path_steps(d, lambda t, old: (d.start if old else d.now)("c", year=t), n, "consumption", [
                *((i, *WHY[i], words("Growth is another one from the first day, without a slow transition. ", rate)) for i in ("ρ", "A", "σ")), ("k", *WHY["k"], words("The line is higher or lower forever, and its slope is the same. A poor economy does not catch up. ", rate)),
                *((i, *WHY[i], words("People know this in year 0, so consumption jumps at once, and not in year T. ", rate)) for i in ("ρ_2", "A_2", "lasts", "begins")),
            ])  # fmt: skip
        still = words(grows("Output", d.now("g_y", year=0)), if_positive(1, " in year 0" if word else " in every year", ""), ", and people save ", tenth(percent(d.now("s", year=0))), " percent of their income. ", *(["In the end, ", grows("it", d.now("g", year=n)), "."] if word else ["The growth rate has no transition: it is the same from the first day on."]))
        tell = [words(goes(d, "consumption in year 0", c1, c0), ", and ", instead(f"output after {n} years", d.start("y", year=n), d.now("y", year=n)))]
        return d.finish(
            words("Growth without an end in ", d.place()), d.story([], letters, "Lower k₀. Does the poorer economy catch up? Then lower ρ.", [], still, tell), d.sliders(letters),
            [*d.equation("g"), *d.equation("c"), *(d.equation("v") if word else [])], "a straight line on a ratio scale is constant growth", ratio="on", height=430,
        )  # fmt: skip

    def _draw_growth(self) -> Graph:
        """The growth rate for every discount rate."""
        d = Drawing(self)
        return d.curve(
            "ρ", "g", ends=(0.0, 0.12), title=words("What decides growth in ", d.place()), still="For which ρ does the economy not grow at all?",
            reasons={"said": "the growth rate, g,", "ρ": (*WHY["ρ"], "In this model, saving changes growth forever, and not only the level of output."), "A": (*WHY["A"], "Capital pays more, so people save more, and they grow faster."), "σ": (*WHY["σ"], "The line turns around the point ρ = A, where nobody wants another consumption later than today.")},
        )  # fmt: skip

    def _draw_returns(self) -> Graph:
        """What one more unit of capital pays, here and in the Ramsey model: the reason why growth goes on or ends."""
        d = self._drawn(0)
        letters = [i for i in self._letters_of(d, "g", "k") if i not in ("k",)]
        d.shift = [*letters, "equation"]
        top = level(200 * d.start_numbers["A"], calc("*", calc("most", d.now("A"), d.now("ρ")), 130))
        # the curve of an economy with diminishing returns, which earns A at k = 1
        lines = [("100 A", "one more unit of capital in this model, A", BLUE), ("100 A side^(−2/3)", "with diminishing returns, as in Chapter 3", GAP), ("100 ρ", "discount rate, ρ", INK)]
        for source, name, color in lines:
            xs = d.sweep("side", 0.05, 6, "side")
            d.old(xs, d.sweep("side", 0.05, 6, source, start=True), d.sweep("side", 0.05, 6, source), color, name, visible=when(d.shift, True, False))
            d.line(xs, d.sweep("side", 0.05, 6, source), color, f"k = %{{x:.3~g}}<br>{name}: %{{y:.3~g}} percent")
        stop = calc("power", calc("/", d.now("A"), d.now("ρ")), 1.5)
        d.mark(stop, percent(d.now("ρ")), color=GAP, hover=words("with diminishing returns, growth ends here: k = ", stop), visible=if_positive(calc("-", 6, stop), True, False))
        d.line([3, 3], [percent(d.now("ρ")), percent(d.now("A"))], SHIFT, words("growth of consumption, for σ = 1: A − ρ = ", percent(d.now("A − ρ")), " percent"), width=6)
        d.legend = [*({"mark": "line", "text": name, "color": color, "show": True} for _, name, color in lines), {"mark": "line", "text": "A − ρ, the reason to save", "color": SHIFT, "show": True}]
        d.layout["xaxis"], d.layout["yaxis"] = axis("Capital per person, k", range=[0, 6]), axis("Percent a year", range=[0, top])
        d.layout["margin"] |= {"r": 24}
        first = words("One more unit of capital always pays ", percent(d.now("A")), " percent, although there is more and more capital. People ask for ", percent(d.now("ρ")), " percent, so ", if_positive(calc("-", d.now("A"), d.now("ρ")), "they never stop saving. With diminishing returns, growth ends where the curve meets the line ρ.", "nobody wants to save for growth."))
        return d.finish(words("Why growth does not end in ", d.place()), d.story([d.outcome("g", name="growth rate of consumption")], letters, "Raise ρ to A. What happens to growth?", [], first), d.sliders(letters), d.equation("g"),
                        "growth ends when capital has diminishing returns, and it goes on when it has none", height=430)  # fmt: skip


def ak(productivity: float = Usual(0.06), discount_rate: float = Usual(0.04), intertemporal_elasticity: float = Usual(1), k0: float = Usual(50), *, name: str | None = None) -> AK:
    """The AK model of Chapter 5: output is proportional to capital, so growth never ends.

    islandia = pm.ak()
    islandia.plot()                                             output and consumption on a ratio scale
    islandia.change(discount_rate=0.03).plot()                  more patience means faster growth, forever
    islandia.change(k0=25).plot()                               a poorer economy never catches up
    islandia.change(discount_rate=0.05, lasts=10).plot()        ten impatient years leave a loss that never goes away
    islandia.plot("growth")                                     the growth rate for every discount rate
    islandia.plot("returns")                                    why growth does not end here

    productivity: A, output for each unit of capital, after depreciation. It is also the interest rate.
    discount_rate: ρ
    intertemporal_elasticity: σ
    k0: capital per person in year 0
    name: the name of the economy

    lasts= and begins= in .change() work with productivity and discount_rate. Everybody knows the plan in year 0, so consumption jumps only in year 0.

    The graphs are "over time", "growth", and "returns".
    """
    return AK.make(name or "Islandia", A=productivity, ρ=discount_rate, σ=intertemporal_elasticity, k=k0)


# Learning by doing ---------------------------------------------------------------------------------------


LEARNS = {
    "α": ("Capital becomes more important for the firm that owns it", "Capital becomes less important for the firm that owns it"),
    "η": ("Workers of all firms learn more from new capital", "Workers of all firms learn less from new capital"),
    "ρ": WHY["ρ"], "A": WHY["A"], "σ": WHY["σ"], "k": ("The economy has more capital", "The economy has less capital"),
}  # fmt: skip


class LearningByDoing(Book):
    """New capital teaches the workers of all firms, and no firm is paid for that."""

    function = called = "learning_by_doing"
    keywords = ("α", "η", "A", "ρ", "σ", "k")
    arguments = {"α": "capital_share", "η": "spillover", "A": "productivity", "ρ": "discount_rate", "σ": "intertemporal_elasticity", "k": "k0"}
    also = {"k0": "k", "k_0": "k"}
    example = "g = σ (r − ρ)"
    positive = ("α", "η", "A", "ρ", "σ", "k")
    parts = ("ρ",)
    limits = {
        "α": (0.05, 0.9, "It is the part of income that goes to capital, so about a third is capital_share=1/3."), "η": (0.0, 1, "It is the effect of all capital together on what each worker produces. With spillover = 1 − capital_share, growth never ends."),
        "ρ": (0.0001, 0.5, "It is a fraction, so 4 percent is discount_rate=0.04."), "σ": (0.05, 10, "It is about 1 in many textbooks."),
    }  # fmt: skip
    meaning = {
        "α": "capital share, the part of income that goes to capital", "η": "spillover, the effect of all capital together", "A": "productivity", "ρ": "discount rate", "σ": "intertemporal elasticity",
        "k": "capital per person", "y": "output per person", "r": "interest rate, what new capital pays its owner", "r_S": "what new capital pays everybody together", "g": "growth rate of consumption in the market economy",
        "g_S": "growth rate of consumption with the best plan", "s_I": "subsidy that makes both the same, a part of the cost of capital",
    }  # fmt: skip
    shown = {"r_S": ("r_S", "r<sub>S</sub>"), "g_S": ("g_S", "g<sub>S</sub>"), "s_I": (r"\text{subsidy}", "subsidy")}
    rows = ["y = A k^(α + η)", "r = α A k^(α + η − 1)", "r_S = (α + η) A k^(α + η − 1)", "g = σ (r − ρ)", "g_S = σ (r_S − ρ)", "s_I = η / (α + η)"]
    axis_names = {"g": "Growth rate in the market economy, g", "g_S": "Growth rate with the best plan, g_S", "s_I": "Subsidy"}
    axes = (("k", "g"), ("η", "g_S"), ("η", "s_I"), ("ρ", "g"), ("A", "g"), ("k", "y"))
    reach = {"α": (0.2, 0.6), "η": (0.0, 0.9), "A": (0.05, 0.4), "ρ": (0.01, 0.1), "σ": (0.2, 2.0), "k": 4.0}
    graphs = {"growth": "_draw_growth", "over time": "_draw_over_time", "subsidy": "_draw_subsidy"}
    speak = "level"
    main = "g"
    shape = "curve"

    def _draw_growth(self) -> Graph:
        """The growth rate for every stock of capital: in the market, and with the best plan."""
        d = Drawing(self)
        letters = d.needs("g", "g_S")
        d.shift = [i for i in letters if i != "k"] + ["equation"]
        high = level(4 * d.start_numbers["k"], calc("*", d.now("k"), 1.2))
        ends = (calc("*", high, 0.05), high)
        near = [d.now(i, at={"k": calc("*", high, 0.2)}) for i in ("100 g_S", "100 g")]
        top = level(max(2.0, 1.6 * max(d.value_of(i) for i in near)), calc("*", calc("most", calc("most", *near), d.now("100 g_S")), 1.15))
        bottom = calc("*", level(1, calc("*", calc("least", 0, d.now("100 g", at={"k": high})), -1.2)), -1)
        several(d, "k", [("100 g_S", "with the best plan", ALONG), ("100 g", "in the market economy", BLUE)], ends, ("Capital per person, k", "Growth rate (percent a year)"), top, bottom=bottom)
        edge = d.now("α + η − 1")
        kind = if_positive(calc("-", size(edge), 1e-6), if_positive(edge, "Here α + η is above 1, so growth becomes faster and faster.", "Here α + η is below 1, so capital still has diminishing returns, and growth slows down until it ends."), "Here α + η = 1, so growth is the same for every k, and it never ends.")
        if self._as_taught() and not d.named:
            result = words(goes(d, "Growth in the market", percent(d.now("g")), percent(d.start("g"))), " percent, and ", goes(d, "growth with the best plan", percent(d.now("g_S")), percent(d.start("g_S"))), " percent.")
            why = {"α": "The owner of capital gets α of its fruits, so the market line moves more than the other one.", "η": "What others learn does not pay the owner. So the line of the best plan moves, and the gap between the two lines is another one.", "A": "Both lines move.", "ρ": "Both lines move by the same distance.", "σ": "People react more, or less, to what capital pays.", "k": "Capital is on the axis, so no line moves."}
            one_letter_steps(d, words("The market economy grows by ", percent(d.start("g")), " percent, and the best plan by ", percent(d.start("g_S")), " percent."), {i: (*LEARNS[i], why[i]) for i in letters}, result, "k", "lines")
        first = words(kind, " The market grows by ", percent(d.now("g")), " percent a year, and the best plan by ", percent(d.now("g_S")), " percent, because the owner of new capital is not paid for what others learn.")
        return d.finish(words("Learning by doing in ", d.place()), d.story([], letters, "Move η to 0.3. Why does growth end now, although people still learn?", [], first), d.sliders(letters, ("k",)), [*d.equation("g"), *d.equation("g_S")],
                        "the owner gets α of the fruits of new capital, and everybody together gets α + η", height=430)  # fmt: skip

    def _draw_over_time(self) -> Graph:
        """Output in the market economy and with the best plan, when α + η = 1."""
        if abs(self["α"] + self["η"] - 1) > 1e-6:
            raise ValueError(f"This graph is for constant growth, so capital_share and spillover have to add up to 1. Here they add up to {self['α'] + self['η']:.3g}. Write spillover={1 - self['α']:.4g}, or use .plot(\"growth\").")
        d = Drawing(self, text=lambda m: "\n".join("η = 1 − α   # spillover" if row.startswith("η = ") else row for row in m._text().splitlines()))
        letters = d.needs("g", "g_S", "k")
        d.shift, d.timed = [*letters, "equation"], True
        n = 60
        time = list(range(n + 1))
        path = {i: [d.at("time", time, f"y exp({i} time)", **more) for more in ({}, {"start": True})] for i in ("g", "g_S")}
        lines_over_time(self, d, [(*path["g_S"], ALONG, "with the best plan"), (*path["g"], BLUE, "in the market economy")], n, label="Output per person (ratio scale)")
        if self._as_taught() and not d.named:
            at = lambda t, old: (d.start if old else d.now)(f"y exp(g × {t})")  # noqa: E731
            path_steps(d, at, n, "output in the market economy", [(i, *LEARNS[i], "The slope of the line is another one, so the distance to the dashed line grows forever." if i != "k" else "The slope of the line is the same.") for i in letters])
        ends = [pick(n, path[i][0]) for i in ("g", "g_S")]
        first = words("The market economy grows by ", percent(d.now("g")), " percent a year, and the best plan by ", percent(d.now("g_S")), " percent. After ", n, " years, output with the best plan is ", tenth(calc("/", ends[1], ends[0])), " times as high.")
        tell = [words(instead(f"output of the market economy after {n} years", pick(n, path["g"][1]), ends[0]))]
        return d.finish(words("The market and the best plan in ", d.place()), d.story([], letters, "Raise α. Why do the two lines come closer?", [], first, tell), d.sliders(letters), [*d.equation("g"), *d.equation("g_S")],
                        "both economies start with the same output, and the best plan begins with more saving", ratio="on", height=430)  # fmt: skip

    def _draw_subsidy(self) -> Graph:
        """The subsidy that pays the owner of capital for what others learn."""
        d = Drawing(self)
        return d.curve("η", "s_I", ends=(0, 1), height=[0, 1], title=words("A subsidy for new capital in ", d.place()), still="Move η to zero. Why is no subsidy needed then?",
                       reasons={"said": "the subsidy", "η": (*LEARNS["η"], "The subsidy pays the owner for what others learn."), "α": (*LEARNS["α"], "The owner already gets a larger, or a smaller, part of the fruits.")})  # fmt: skip


def learning_by_doing(
    capital_share: float = Usual(0.6), spillover: float | None = None, discount_rate: float = Usual(0.04), productivity: float = Usual(0.1), intertemporal_elasticity: float = Usual(1), k0: float = Usual(30), *, name: str | None = None,
) -> LearningByDoing:  # fmt: skip
    """Learning by doing, Chapter 5: new capital teaches the workers of all firms, so growth can last. No firm is paid for that, so the market grows too slowly.

    islandia = pm.learning_by_doing()
    islandia.plot()                                    growth in the market, and with the best plan
    islandia.change(spillover=0.3).plot()              with a smaller spillover, growth ends
    islandia.plot("over time")                         how much output the market loses after some decades
    islandia.plot("subsidy")                           the subsidy that repairs this

    capital_share: α, the part of income that goes to capital. The start is 0.6, because capital means machines and skills together here.
    spillover: η, how much all capital together helps each worker. Without it, 1 − capital_share. Then growth never ends.
    discount_rate: ρ
    productivity: A
    intertemporal_elasticity: σ
    k0: capital per person
    name: the name of the economy

    The graphs are "growth", "over time", and "subsidy".
    """
    return LearningByDoing.make(name or "Islandia", α=capital_share, η=1 - capital_share if spillover is None else spillover, A=productivity, ρ=discount_rate, σ=intertemporal_elasticity, k=k0)


__all__ = ["AK", "LearningByDoing", "ak", "learning_by_doing"]
