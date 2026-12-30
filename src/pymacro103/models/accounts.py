"""Growth accounting and development accounting, Chapter 7: which part of growth, or of the distance to another country, comes from capital, from workers,
and from productivity.

In this chapter, α is the share of CAPITAL in income. The Ramsey model of Chapter 3 uses α for the share of labor, so the arguments have full names.
"""

from __future__ import annotations

import math
from functools import lru_cache

import pandas as pd

from pymacro103._data import LEFT_OUT, PENN, data
from pymacro103._draw import Drawing
from pymacro103._facts import OWN as MINE
from pymacro103._facts import YOURS, Real, Usual, find, listed, refuse, same, world
from pymacro103._live import NAME, THE_NAME, Graph, calc, if_positive, level, pick, words
from pymacro103._look import ALONG, BLUE, GAP, INK, SHIFT, axis
from pymacro103._say import first_of, minus, tenth
from pymacro103._steps import Steps, change, goes, moves
from pymacro103._steps import grows as growth_of
from pymacro103._words import show, the
from pymacro103.models._make import Book
from pymacro103.models.realdata import cloud, named_points

LABOR = ("workers", "hours", "human capital")
PARTS = (("capital", BLUE), ("labor", SHIFT), ("total factor productivity", ALONG))
FIRST, LAST = 1970, 2023
SHARE = 1 / 3  # the share of capital, as Hall and Jones (1999) use it for all countries


def grows(who: object, rate: object, per: str = "", up: str = "grows", down: str = "falls", still: str = "does not change") -> dict:
    """Output grows by 3 percent. A rate below zero is a fall, and nothing grows by −3 percent."""
    seen = calc("-", calc("size", rate), 0.005)
    return words(who, " ", if_positive(seen, words(if_positive(rate, words(up, " by ", rate), words(down, " by ", minus(rate))), " percent" + per), still))


def _not_used(model, *used: str) -> str:
    """A graph of all countries does not use every number of the model. This sentence says so for the ones that the student moved or typed."""
    if model.true is None:
        return ""
    at = model.of_data_all | model.of_data
    mine = [i for i, v in model._numbers.items() if i in at and i not in used and (not same(v, at[i]) or model.true.derived.get(i) == YOURS)]
    return f"This graph shows the data. It does not use your number{'s' if len(mine) > 1 else ''} {listed([f'{model._symbol(i)} = {show(model._numbers[i])}' for i in mine])}." if mine else ""


def _with_note(graph: Graph, text: str) -> Graph:
    graph._picture.source = " ".join(i for i in (text, graph._picture.source) if i)
    return graph


def _country(name: object, names: list[str], when: str = "") -> str:
    """The name of a country that has all of the numbers."""
    one = find(name, world())
    if one in names:
        return one
    if one in LEFT_OUT:
        raise ValueError(f"{the(one)[0].upper()}{the(one)[1:]} is left out here, because {LEFT_OUT[one]}.")
    raise ValueError(f"The data for this accounting are not complete for {the(one)}{when}. Choose another country, or other years.")


@lru_cache
def _table() -> pd.DataFrame:
    """The Penn World Table with hours of work and the levels that two countries can compare."""
    keys = ["country", "code", "year"]
    return data("accounting").merge(world()[[*keys, "real_gdp", "real_capital", "workers", "human_capital"]], how="left", on=keys)


def _all_years(years: list[int]) -> str:
    return str(years[0]) if len(years) == 1 else ", ".join(map(str, years[:-1])) + f" and {years[-1]}"


@lru_cache
def _rates(labor: str) -> pd.DataFrame:
    """Growth of output, capital, and labor in percent, one row for each country and year."""
    t = _table().sort_values(["country", "year"])
    work = t.workers * (t.hours if labor != "workers" else 1) * (t.human_capital if labor == "human capital" else 1)
    t = t.assign(work=work)
    rates = t.groupby("country")[["real_gdp", "real_capital", "work"]].pct_change(fill_method=None) * 100
    return pd.DataFrame({"country": t.country, "year": t.year, "g_Y": rates.real_gdp, "g_K": rates.real_capital, "g_L": rates.work}).dropna()


def _check_labor(labor: str) -> None:
    if labor not in LABOR:
        raise ValueError(f"labor_input is one of {', '.join(repr(i) for i in LABOR)}, and not {labor!r}.")


class GrowthAccounting(Book):
    """Growth of output, split into the parts of capital, labor, and productivity."""

    function = "growth_accounting"
    called = "growth_accounting"
    keywords = ("g_Y", "g_K", "g_L", "α")
    arguments = {"g_Y": "output_growth", "g_K": "capital_growth", "g_L": "labor_growth", "α": "capital_share"}
    symbols = {"g_Y": "output growth", "g_K": "capital growth", "g_L": "labor growth"}
    example = "g_A = g_Y − α g_K − (1 − α) g_L"
    limits = {"α": (0, 1, "It is the share of capital in income, so it is between zero and one.")}
    meaning = {
        "g_Y": "output growth, percent a year",
        "g_K": "capital growth, percent a year",
        "g_L": "labor growth, percent a year",
        "α": "share of capital in income",
        "from capital": "growth that comes from capital (points)",
        "from labor": "growth that comes from labor (points)",
        "g_A": "growth of total factor productivity (percent)",
        "g_y": "growth of output per worker (percent)",
    }
    shown = {"g_Y": ("g_Y", "g<sub>Y</sub>"), "g_K": ("g_K", "g<sub>K</sub>"), "g_L": ("g_L", "g<sub>L</sub>"), "g_A": ("g_A", "g<sub>A</sub>"), "g_y": ("g_y", "g<sub>y</sub>"), "α": (r"\alpha", "α"), "from capital": (r"\text{from capital}", "from capital"), "from labor": (r"\text{from labor}", "from labor")}
    rows = ["from capital = α g_K", "from labor = (1 − α) g_L", "g_A = g_Y − from capital − from labor", "g_y = g_Y − g_L"]
    axes = (("g_K", "g_A"), ("g_L", "g_A"), ("α", "g_A"), ("g_Y", "g_A"))
    reach = {"g_Y": (-4.0, 12.0), "g_K": (-2.0, 14.0), "g_L": (-3.0, 6.0), "α": (0.2, 0.5)}
    graphs = {"contributions": "_draw_parts", "data": "_draw_data", "countries": "_draw_world"}
    real_letters = ("g_Y", "g_K", "g_L")
    worlds = ("data", "countries")
    main = "g_A"
    shape = "line"

    def _draw_parts(self) -> Graph:
        """The contributions to growth, and the residual of Solow"""
        d = Drawing(self)
        letters = list(self.keywords)
        now, old = ([f(i) for i in ("from capital", "from labor", "g_A")] for f in (d.now, d.start))
        names = ["Output", "Capital", "Labor", "Productivity"]
        xs, was = list(range(4)), [d.start("g_Y"), *old]
        ys = [d.now("g_Y"), *now]
        d.frame(xs, was, ys, width=0.74)
        d.data.append({"type": "bar", "x": xs, "y": ys, "width": 0.6, "marker": {"color": [INK, BLUE, SHIFT, ALONG], "opacity": 0.88}, "customdata": names, "hovertemplate": "%{customdata}: %{y:.3~g} points<extra></extra>"})
        for k, y in enumerate(ys):
            d.note(k, calc("most", y, 0), words("<b>", y, "</b>"), INK, yanchor="bottom", yshift=3)
        top = level(4, calc("*", calc("most", calc("max", ys), calc("max", was)), 1.25))
        least = calc("least", calc("min", ys), calc("min", was))
        d.layout["xaxis"] = axis("Where growth comes from", range=[-0.6, 3.6], tickvals=xs, ticktext=["Growth of<br>output", "from<br>capital", "from<br>labor", "from<br>productivity"], showgrid=False, zeroline=False, tickangle=0)
        d.layout["yaxis"] = axis("Percentage points a year", range=[if_positive(calc("*", least, -1), calc("*", level(1, calc("*", calc("size", least), 1.2)), -1), 0), top], zerolinewidth=1.6)
        d.layout["margin"] |= {"r": 20, "b": 76}
        d.layout["barmode"] = "overlay"
        told = words(grows("Output", d.now("g_Y"), " a year", still="does not grow"), ". The contribution of capital is ", now[0], ", and the one of labor is ", now[1], ". ", _residual(*now, d.now("g_Y")))
        why = {
            "g_Y": ("Output", "Capital and labor give the same as before, so the whole difference goes to productivity."),
            "g_K": ("Capital", "Output grows as before, so productivity, the residual, takes the difference."),
            "g_L": ("Labor", "Output grows as before, so productivity, the residual, takes the difference."),
            "α": ("Capital has a larger share in income", "Capital has a smaller share in income", "Capital has another weight now, and labor has the rest."),
        }  # fmt: skip
        s = Steps(d, ())
        s.start("Start", words(grows("Output", d.start("g_Y"), " a year", still="does not grow"), ". The contribution of capital is ", old[0], ", of labor ", old[1], ", and of productivity ", old[2], "."))
        for i in letters:
            s.round([i])
            cause = growth_of(d, i, why[i][0]) if len(why[i]) == 2 else moves(d, i, words(why[i][0], ": ", change(d, i), ". "), words(why[i][1], ": ", change(d, i), ". "))
            s.step("plain", "The parts", words(cause, goes("The contribution of capital", old[0], now[0]), ", and ", goes("the contribution of labor", old[1], now[1]), "."), again="Now the next change.")
            s.step("end", "Productivity", words(why[i][-1], " ", goes("Growth of productivity", old[2], now[2], " percent"), "."))
        s.finish()
        return d.finish(words("Where does growth come from in ", d.place(), "?"), d.story([], letters, "Raise the growth of capital. Output grows as before. What happens to productivity?", [], told), d.sliders(letters), [*d.equation("from capital"), *d.equation("from labor"), *d.equation("g_A")])  # fmt: skip

    def _draw_world(self, country: str = "China") -> Graph:
        """The contributions in one real country, decade by decade."""
        return accounting_by_decade(country, self._numbers.get("α", SHARE))

    def _draw_data(self, country: str | None = None) -> Graph:
        """The same graph as "countries", with the country of the model."""
        real = self.true.real if self.true is not None else None
        if country is None and real is not None and real.own:
            raise ValueError('This graph compares the decades since 1970, and your table stands in the graph "contributions". Name a country of the list for this one, such as .plot("data", country="China").')
        return _with_note(accounting_by_decade(country or (real.country if real is not None else "China"), self._numbers.get("α", SHARE)), _not_used(self, "α"))


def _residual(capital: object, labor: object, rest: object, output: object) -> dict:
    """The words for productivity. It has a share of growth only when all three parts are positive."""
    share = tenth(calc("*", calc("/", rest, output), 100))
    parts = calc("least", calc("least", capital, labor), rest)
    return words("What is left, ", rest, ", is growth of total factor productivity", first_of(
        (calc("-", -0.0005, rest), ". It is below zero: productivity falls, so growth of output is lower than capital and labor alone would give."),
        (calc("-", 0.0005, rest), ": it does not grow."),
        (calc("least", calc("+", parts, 1e-9), calc("-", output, 0.05)), words(": ", share, " percent of all growth.")),
        otherwise="."))  # fmt: skip


def accounting_by_decade(country: str, share_of_capital: float = SHARE) -> Graph:
    """Growth accounting for one country after the other: the averages of each decade."""
    t = _rates("workers")
    t = t[~t.country.isin(LEFT_OUT)].assign(decade=lambda x: x.year // 10 * 10)
    means = t.groupby(["country", "decade"])[["g_Y", "g_K", "g_L"]].mean()
    decades = [1970, 1980, 1990, 2000, 2010, 2020]
    names = [i for i, one in t.groupby("country") if len(one) == LAST - FIRST]  # every year, so that each bar is a whole decade
    whole = t.groupby("country")[["g_Y", "g_K", "g_L"]].mean()
    me = _country(country, names, " from 1970 to 2023")
    d, places = cloud(me, names, {"α": share_of_capital}, None)
    of = {i: pick(d.now("me"), d.table(i, [[round(float(means.loc[(n, t0), i]), 4) for t0 in decades] for n in names])) for i in ("g_Y", "g_K", "g_L")}
    a = d.now("α")
    capital, labor = calc("*", of["g_K"], a), calc("*", of["g_L"], calc("-", 1, a))
    rest = calc("-", calc("-", of["g_Y"], capital), labor)
    for (name, color), ys in zip(PARTS, (capital, labor, rest), strict=True):
        d.data.append({"type": "bar", "x": decades, "y": ys, "width": 6.4, "name": name, "marker": {"color": color, "opacity": 0.88}, "hovertemplate": f"%{{x}}s<br>{name}: %{{y:.3~g}} points<extra></extra>"})
    d.data.append({"type": "scatter", "mode": "markers", "x": decades, "y": of["g_Y"], "marker": {"symbol": "diamond", "size": 11, "color": INK, "line": {"color": "white", "width": 1.4}}, "hovertemplate": "%{x}s<br>growth of output: %{y:.3~g} percent<extra></extra>"})
    d.legend = [{"mark": "line", "text": "growth of output (points)", "color": INK, "show": True}, *({"mark": "line", "text": n, "color": c, "show": True} for n, c in PARTS)]
    d.layout["barmode"] = "relative"
    slider = d.sliders(["α"])
    ends = [slider[0]["values"][0], slider[0]["values"][-1]]  # the highest and the lowest bar stand at one of these ends

    def stacks(n: str, side: int) -> list[float]:
        return [sum(side * max(0, side * v) for v in (b * r.g_K, (1 - b) * r.g_L, r.g_Y - b * r.g_K - (1 - b) * r.g_L)) for b in ends for _, r in means.loc[n].loc[decades].iterrows()]

    most, least = ([stacks(n, side) for n in names] for side in (1, -1))
    top = pick(d.now("me"), d.table("top", [round(1.3 * max(m), 2) for m in most]))
    low = pick(d.now("me"), d.table("low", [round(1.5 * min(m), 2) for m in least]))
    d.layout["xaxis"] = axis("Decade", range=[1964, 2026], tickvals=decades, ticktext=[f"{t0}s" for t0 in decades], showgrid=False, zeroline=False)
    d.layout["yaxis"] = axis("Percentage points a year", range=[calc("least", low, -1), calc("most", top, 4)], zerolinewidth=1.6)
    d.layout["margin"] |= {"r": 20}
    all_ = {i: pick(d.now("me"), d.table(f"all {i}", [round(float(whole.loc[n, i]), 4) for n in names])) for i in ("g_Y", "g_K", "g_L")}
    parts = [calc("*", all_["g_K"], a), calc("*", all_["g_L"], calc("-", 1, a))]
    left = calc("-", calc("-", all_["g_Y"], parts[0]), parts[1])
    share = tenth(calc("*", calc("/", left, all_["g_Y"]), 100))
    long = first_of(
        (calc("-", -0.05, left), words("fell by ", tenth(calc("size", left)), " percent a year, so growth of output was lower than capital and labor alone would give.")),
        (calc("-", 0.05, left), "hardly changed."),
        (calc("least", calc("least", *parts), calc("-", all_["g_Y"], 0.05)), words("gave ", share, " percent of growth.")),
        otherwise=words("grew by ", tenth(left), " percent a year."))  # fmt: skip
    first = words(grows(words("In ", THE_NAME, ", output"), tenth(pick(2, of["g_Y"])), " a year", "grew", "fell", "did not grow"), " in the 1990s. The contribution of capital was ", tenth(pick(2, capital)), ", of labor ", tenth(pick(2, labor)), ", and of productivity ", tenth(pick(2, rest)), f". From {FIRST + 1} to {LAST}, productivity ", long)
    d.source = f"Averages of the yearly growth rates of each decade. The first one is the growth from 1970 to 1971, and the 2020s end in 2023. Labor is the number of workers. Data: {PENN}"
    return d.finish(words("Growth accounting in ", THE_NAME), d.story([], [], "In which decade did productivity give the most? Move the share of capital: do the answers change?", [], first), slider, [], "g_A = g_Y − α g_K − (1 − α) g_L", places=places, height=460)


def growth_accounting(
    output_growth: float = Usual(3), capital_growth: float = Usual(3), labor_growth: float = Usual(1.5), capital_share: float = Usual(1 / 3), *,
    country: str | None = None, start: int | None = None, end: int | None = None, labor_input: str | None = None, name: str | None = None, data: object = None,
) -> GrowthAccounting:  # fmt: skip
    """Growth accounting, Chapter 7: the growth of output that capital and labor do not explain is growth of total factor productivity.

    pm.growth_accounting().plot()                                           the contributions of capital, labor, and productivity
    pm.growth_accounting().change(capital_growth=6).plot(steps=True)        more investment, step by step
    pm.growth_accounting(country="China").plot()                            a real country, from 1990 to 2023
    pm.growth_accounting(country="Japan", start=1971, end=1990).plot()
    pm.growth_accounting(country="South Korea", labor_input="human capital")    labor counts more when workers have more schooling
    pm.growth_accounting(country="China").plot("data")                      decade by decade, with a list of countries
    pm.growth_accounting(country="China").sources()                         where each number comes from

    output_growth, capital_growth, labor_growth: g_Y, g_K, and g_L, in percent a year
    capital_share: α, the part of income that goes to capital. In Chapter 3, the letter α is the share of labor.
    country: a real country. Then the three growth rates are averages of the Penn World Table.
    start, end: the first and the last year of these averages, from 1971 to 2023. Without them: 1990 and 2023, and a later first year for a country whose data begin later. The growth of 1990
        is the growth from 1989 to 1990, so the growth between 1990 and 2023 begins with start=1991. The same year twice gives
        this one year.
    labor_input: "workers", "hours" for hours of work, or "human capital" for hours weighted with human capital. Without it: "workers".
    name: the name of the economy
    data: your own table, with the columns year, real_gdp, real_capital (both without inflation), and workers. Its first growth rate
        is the one from its first year to the second one.

    The graphs are "contributions", "data", and "countries". The last two show the same: the contributions of each decade.
    """
    if country is None and data is None:
        if (start, end, labor_input) != (None, None, None):
            raise ValueError('start, end, and labor_input choose the data of a real country, for example pm.growth_accounting(country="Japan", start=1971, end=1990).')
        return GrowthAccounting.make(name or "Islandia", g_Y=output_growth, g_K=capital_growth, g_L=labor_growth, α=capital_share)
    refuse(country, data, output_growth=output_growth, capital_growth=capital_growth, labor_growth=labor_growth)
    labor = "workers" if labor_input is None else labor_input
    _check_labor(labor)
    real = Real(country, start, end, data)
    share = capital_share
    if real.own and real.country in real.mine:
        return _own_accounting(real, share, labor, name)
    t = _rates(labor)
    if start is None:  # 1990, or the first year of a country whose data begin later
        begins = t.year[t.country == real.country]
        start = max(1990, int(begins.min())) if len(begins) else 1990
    end = LAST if end is None else end
    if not FIRST <= start <= end <= LAST:
        raise ValueError(f"Choose years between {FIRST + 1} and {LAST}, and start is not later than end.")
    if end == FIRST:
        raise ValueError(f"The first growth rate is the one from {FIRST} to {FIRST + 1}, so choose {FIRST + 1} or a later year.")
    me, start = _country(real.country, sorted(set(t.country))), max(start, FIRST + 1)
    mine = t[t.country == me]
    one = mine[(mine.year >= start) & (mine.year <= end)]
    if len(one) < end - start + 1:
        first, last = int(mine.year.min()), int(mine.year.max())
        holes = sorted(set(range(first, last + 1)) - set(mine.year))
        without = f", without {_all_years(holes)}" if holes else ""
        raise ValueError(f'{me} has no complete data for these years with labor_input="{labor}". It has growth rates from {first} to {last}{without}.')
    numbers = {i: round(float(one[i].mean()), 3) for i in ("g_Y", "g_K", "g_L")}
    return _told_accounting(real, numbers, [int(i) for i in one.year], share, labor, name)


WORK = {"workers": "the number of workers", "hours": "the hours of work", "human capital": "the hours of work, weighted with human capital"}


def _told_accounting(real: Real, numbers: dict[str, float], years: list[int], share: float, labor: str, name: str | None) -> GrowthAccounting:
    """The model, with the story of its three growth rates."""
    made = GrowthAccounting.make(name or real.country, **numbers, α=share)
    first = "the growth rate of" if len(years) == 1 else "the average of the yearly growth rates of"
    when = str(years[0]) if len(years) == 1 else f"{years[0]} to {years[-1]}"
    what = {"g_Y": ("real GDP", ("real_gdp",)), "g_K": ("the capital stock", ("real_capital",)), "g_L": (WORK[labor], ("workers", *(("human_capital",) if labor == "human capital" else ())))}
    facts = {i: real.fact(v, f"{first} {what[i][0]}, {when}", years, *what[i][1]) for i, v in numbers.items()}
    return real.tell(made, facts)


def _own_accounting(real: Real, share: float, labor: str, name: str | None) -> GrowthAccounting:
    """Growth accounting with the table of a student. Every growth rate needs the year before it."""
    if labor != "workers":
        raise ValueError(f'Your own table has no hours of work, so labor_input={labor!r} does not work with data=. Leave out labor_input.')
    needs = ("real_gdp", "real_capital", "workers")
    real.need(*needs)
    t = real.all.dropna(subset=[*needs]).set_index("year")[[*needs]]
    rates = (100 * t.pct_change(fill_method=None))[[False, *(t.index[1:] - t.index[:-1] == 1)]] if len(t) else t
    rates = rates.loc[(rates.index >= (real.start or 0)) & (rates.index <= (real.end or 9999))]
    if rates.empty:
        raise ValueError("A growth rate needs two years in a row, and your table has none in these years.")
    numbers = {i: round(float(rates[c].mean()), 3) for i, c in zip(("g_Y", "g_K", "g_L"), needs, strict=True)}
    return _told_accounting(real, numbers, [int(i) for i in rates.index], share, labor, name)


# Development accounting ----------------------------------------------------------------------------

NEAR = 0.02  # below this distance in logs, there is no gap to explain


class DevelopmentAccounting(Book):
    """Output per worker compared with another country, split into capital, human capital, and productivity, as in Hall and Jones (1999)."""

    function = called = "development_accounting"
    other = "United States"  # the country of comparison. `_beside` makes the same model for another one.
    keywords = ("y", "KY", "h", "α")
    arguments = {"y": "output_per_worker", "KY": "capital_output_ratio", "h": "human_capital", "α": "capital_share"}
    example = "A = y / (from capital × h)"
    positive = ("y", "KY", "h")
    limits = {"α": (0, 0.9, "It is the share of capital in income, so it is between zero and one.")}
    shown = {
        "KY": (r"\frac{K}{Y}", "(K/Y)"), "α": (r"\alpha", "α"), "from capital": (r"\text{from capital}", "from capital"), "share_K": (r"\text{share}_{K}", "share<sub>K</sub>"),
        "share_h": (r"\text{share}_{h}", "share<sub>h</sub>"), "share_A": (r"\text{share}_{A}", "share<sub>A</sub>"),
    }  # fmt: skip
    symbols = {"KY": "K/Y"}
    rows = [
        "from capital = KY^(α / (1 − α))",
        "A = y / (from capital × h)",
        "share_K = 100 ln(from capital) / ln(y)",
        "share_h = 100 ln(h) / ln(y)",
        "share_A = 100 ln(A) / ln(y)",
    ]
    axes = (("y", "A"), ("KY", "A"), ("h", "A"), ("α", "A"), ("α", "share_A"))
    reach = {"y": (0.02, 2.0), "KY": (0.2, 2.0), "h": (0.3, 1.5), "α": (0.2, 0.5)}
    graphs = {"parts": "_draw_parts", "data": "_draw_data", "countries": "_draw_world"}
    real_letters = ("y", "KY", "h")
    worlds = ("data", "countries")
    main = "A"

    def _solve(self) -> None:
        if abs(self._numbers.get("y", 0) - 1) < 1e-9:
            raise ValueError("With output_per_worker=1, output per worker is the same in both countries, so there is no gap to explain. Choose a number below or above 1.")
        super()._solve()

    def _draw_parts(self) -> Graph:
        """The three parts, and the output per worker that they make together."""
        d, there = Drawing(self), the(self.other)
        letters = list(self.keywords)
        sources = ("y", "from capital", "h", "A")
        ys, was, xs = [d.now(i) for i in sources], [d.start(i) for i in sources], list(range(4))
        names = ["Output per worker", "Capital", "Human capital", "Productivity"]
        d.line([-0.6, 3.6], [1, 1], INK, there, width=1.3, dash="dot")
        d.frame(xs, was, ys, width=0.74)
        d.data.append({"type": "bar", "x": xs, "y": ys, "width": 0.6, "marker": {"color": [INK, BLUE, GAP, ALONG], "opacity": 0.88}, "customdata": names, "hovertemplate": f"%{{customdata}}: %{{y:.3~g}} times the one of {there}<extra></extra>"})
        for k, y in enumerate(ys):
            d.note(k, y, words("<b>", y, "</b>"), INK, yanchor="bottom", yshift=3)
        d.legend = [{"mark": "dots", "text": there, "color": INK, "show": True}]
        d.layout["xaxis"] = axis("Where the gap comes from", range=[-0.6, 3.6], tickvals=xs, ticktext=["Output per<br>worker", "from<br>capital", "from human<br>capital", "from<br>productivity"], showgrid=False, zeroline=False, tickangle=0)
        d.layout["yaxis"] = axis(f"Compared with {there}", range=[0, level(1.3, calc("*", calc("most", calc("max", ys), calc("max", was)), 1.2))])
        d.layout["margin"] |= {"r": 20, "b": 76}
        d.layout["barmode"] = "overlay"
        share = tenth(d.now("share_A"))
        told = words(d.now("from capital"), " × ", d.now("h"), " × ", d.now("A"), " = ", d.now("y"), ". With the capital-output ratio and the human capital of ", there, ", output per worker would be ", d.now("A"), " times the one there. ", first_of(
            (calc("-", NEAR, calc("size", d.now("ln(y)"))), "Output per worker is almost the same in both countries, so there is no gap to explain."),
            (calc("-", -0.05, share), "In logs, productivity makes the gap smaller, so capital and human capital explain more than all of it."),
            (calc("-", share, 100.05), words("In logs, productivity explains ", share, " percent of the gap, which is more than all of it, because the other parts together make it smaller.")),
            otherwise=words("In logs, productivity explains ", share, " percent of the gap.")))  # fmt: skip
        why = {
            "y": ("Output per worker is higher", "Output per worker is lower", "Capital and human capital are the same, so the whole difference goes to productivity."),
            "KY": ("The economy has more capital for each unit of output", "The economy has less capital for each unit of output", "Output is the same, so productivity, the residual, takes the difference."),
            "h": ("Workers have more human capital", "Workers have less human capital", "Output is the same, so productivity, the residual, takes the difference."),
            "α": ("Capital has a larger share in income", "Capital has a smaller share in income", "The same difference in capital explains another part of the gap."),
        }  # fmt: skip
        s = Steps(d, ())
        s.start("Start", words("The three parts multiply to output per worker: ", was[1], " × ", was[2], " × ", was[3], " = ", was[0], "."))
        for i in letters:
            s.round([i])
            s.step("plain", "The parts", words(moves(d, i, words(why[i][0], ": ", change(d, i), ". "), words(why[i][1], ": ", change(d, i), ". ")), goes("The part of capital", was[1], ys[1]), ", and ", goes("the part of human capital", was[2], ys[2]), "."), again="Now the next change.")
            s.step("end", "Productivity", words(why[i][2], " ", goes("The part of productivity", was[3], ys[3]), "."))
        s.finish()
        d.source = " ".join(i for i in ("The share in logs is ln A / ln y. The three shares add up to 100 percent.", d.source) if i)
        still = first_of(
            (calc("-", 0.995, d.start("h")), "Raise h to 1. Output per worker stays the same. What happens to the part of productivity?"),
            otherwise="Lower h to 0.7. Output per worker stays the same. What happens to the part of productivity?")  # fmt: skip
        return d.finish(words("Output per worker in ", d.place(), f", compared with {there}"), d.story([], letters, still, [], told), d.sliders(letters), [*d.equation("from capital"), *d.equation("A")])  # fmt: skip

    def _draw_world(self, country: str | None = None) -> Graph:
        """Output per worker and productivity in all countries of the table."""
        return self._draw_data(country)

    def _draw_data(self, country: str | None = None) -> Graph:
        """The same graph as "countries". It has the year of the model, and without a country also the country of the model."""
        real, share = self.true.real if self.true is not None else None, self._numbers.get("α", SHARE)
        if real is None:
            return development_world(country or ("Bolivia" if self.other != "Bolivia" else "Mexico"), LAST, share, self.other)
        mine = {real.country: {i: self.of_data[i] for i in ("y", "KY", "h")}} if real.own and set(self.of_data) >= {"y", "KY", "h"} else None
        return _with_note(development_world(country or real.country, real.start, share, self.other, mine), _not_used(self, "α"))


@lru_cache
def _beside(other: str) -> type[DevelopmentAccounting]:
    """The model with the name of the country of comparison in its words."""
    there = f"({the(other)} = 1)"
    words_ = {
        "y": f"output per worker {there}",
        "KY": f"capital-output ratio {there}",
        "h": f"human capital of a worker {there}",
        "α": "share of capital in income",
        "from capital": f"part of capital, (K/Y)^(α/(1 − α)) {there}",
        "A": f"productivity {there}",
        "share_K": "share of the gap from capital, in logs (percent)",
        "share_h": "share of the gap from human capital, in logs (percent)",
        "share_A": "share of the gap from productivity, in logs (percent)",
    }
    return type("DevelopmentAccounting", (DevelopmentAccounting,), {"other": other, "meaning": words_, "__doc__": DevelopmentAccounting.__doc__})


DevelopmentAccounting.meaning = _beside("United States").meaning


@lru_cache
def _levels(year: int) -> pd.DataFrame:
    t = _table()
    t = t[(t.year == year) & ~t.country.isin(LEFT_OUT)]
    return t[["country", "output_per_worker", "capital_output_ratio", "human_capital"]].dropna().set_index("country").set_axis(["y", "KY", "h"], axis=1)


def relative_to(other: str, year: int) -> pd.DataFrame:
    """Output per worker, the capital-output ratio, and human capital in one year, with one country equal to one."""
    t = _levels(year)
    if other not in t.index:
        raise ValueError(f"The table has no complete data of {the(other)} for {year}, and every number here is compared with them.")
    return t / t.loc[other]


def _as_fraction(n: int) -> str:
    return f"1/{2**-n}" if n < 0 else str(2**n)


def development_world(country: str, year: int, share: float, other: str = "United States", mine: dict[str, dict[str, float]] | None = None) -> Graph:
    """Is a country poor because of its inputs, or because of its productivity?"""
    t, there = relative_to(other, year), the(other)
    if mine:  # the table of a student
        t = pd.concat([t.drop(index=[*mine], errors="ignore"), pd.DataFrame(mine).T])
    names = [i for i in t.index if i != other]
    t = t.loc[names]
    me = country if mine and country in mine else _country(country, names, f" in {year}")
    d, places = cloud(me, names, {"α": share}, None)
    slider = d.sliders(["α"])
    y, ky, h = (d.table(i, [round(float(v), 4) for v in t[i]]) for i in ("y", "KY", "h"))
    power = calc("/", d.now("α"), calc("-", 1, d.now("α")))
    inputs = calc("*", calc("power", ky, power), h)
    productivity = calc("/", y, inputs)
    ends = [slider[0]["values"][0], slider[0]["values"][-1]]
    every = [math.log2(v) for v in t.y] + [math.log2(v) for a in ends for v in t.y / (t.KY ** (a / (1 - a)) * t.h)]
    low, high = min(every) - 0.3, max(every) + 0.4
    d.line([low, high], [low, high], INK, "", width=1.3, dash="dot")
    here = [pick(d.now("me"), i) for i in (y, productivity, inputs)]
    named_points(d, calc("log2", y), calc("log2", productivity), names, y, f"output per worker: %{{customdata:.3~g}} times the one of {there}", words("<b>", NAME, "</b><br>output per worker: ", here[0], "<br>capital and human capital: ", here[2], "<br>productivity: ", here[1]))
    d.legend = [{"mark": "dots", "text": "productivity is the whole gap", "color": INK, "show": True}, {"mark": "point", "text": THE_NAME, "color": BLUE, "show": True}]
    ticks = list(range(math.ceil(low), math.floor(high) + 1))
    for one, title in (("xaxis", f"Output per worker ({there} = 1, ratio scale)"), ("yaxis", f"Productivity ({there} = 1, ratio scale)")):
        d.layout[one] = axis(title, range=[low, high], tickvals=ticks, ticktext=[_as_fraction(i) for i in ticks], zeroline=False)
    d.layout["margin"] |= {"r": 24}
    logs = t.apply(lambda c: c.map(math.log))
    from_capital, from_school = (float(logs.y.cov(logs[i]) / logs.y.var()) for i in ("KY", "h"))
    part = calc("-", 1 - round(from_school, 5), calc("*", power, round(from_capital, 5)))
    first = words("In ", str(year), ", output per worker of ", THE_NAME, " was ", here[0], f" times the one of {there}. Capital and human capital together explain a factor of ", here[2], ", and productivity a factor of ", here[1], ". Among all countries, productivity goes with ", calc("round", calc("*", part, 100)), " percent of the differences in log output per worker.")
    d.source = f"The last number is the covariance of ln A and ln y, divided by the variance of ln y. {''.join(f'{i} is left out, because {why}. ' for i, why in LEFT_OUT.items())}Data: {f'{MINE} for {the(next(iter(mine)))}; the other countries: ' if mine else ''}{PENN}"
    return d.finish(f"Capital or productivity? {len(names)} countries compared with {there}", d.story([], [], "On the dotted line, productivity is the whole gap. Which countries are far from it? Move α: does the picture change?", [], first), slider, [], "output per worker = (K/Y)^(α/(1 − α)) × h × A", places=places, height=490)


def development_accounting(
    output_per_worker: float = Usual(0.25), capital_output_ratio: float = Usual(0.8), human_capital: float = Usual(0.7), capital_share: float = Usual(1 / 3), *,
    country: str | None = None, compared_with: str = "United States", year: int | None = None, name: str | None = None, data: object = None,
) -> DevelopmentAccounting:  # fmt: skip
    """Development accounting, Chapter 7: why output per worker is lower, or higher, than in another country.

    pm.development_accounting().plot()                                               the parts of capital, human capital, and productivity
    pm.development_accounting().change(human_capital=1).plot(steps=True)             the same schooling as in the other country, step by step
    pm.development_accounting(country="Bolivia").plot()                              a real country and the United States in 2023
    pm.development_accounting(country="Bolivia", compared_with="Chile").plot()       any two countries
    pm.development_accounting(country="South Korea", year=1970).plot()
    pm.development_accounting(country="Bolivia").plot("data")                        Bolivia among all countries of the table
    pm.development_accounting(country="Bolivia").sources()                           where each number comes from

    The production function is Y = K^α (A H)^(1 − α), as in Hall and Jones (1999). So output per worker is (K/Y)^(α/(1 − α)) × h × A, and productivity A is what is left. Every
    number is compared with the other country: 0.25 is one quarter of its value.

    output_per_worker: y
    capital_output_ratio: K/Y
    human_capital: h, the human capital of one worker
    capital_share: α, the part of income that goes to capital. In Chapter 3, the letter α is the share of labor.
    country: a real country. Then the first three numbers come from the Penn World Table.
    compared_with: the other country, with the value 1 for everything
    year: the year of these numbers, from 1970 to 2023. Without it: 2023.
    name: the name of the economy
    data: your own table, with the columns year, gdp_per_person and capital_per_person (US dollars of 2021, PPPs), population and
        workers (millions of people), and human_capital (the index of the Penn World Table). Without year=, its last year counts.

    The graphs are "parts", "data", and "countries". The last two show the same: every country of the table in one year.
    """
    if country is None and data is None:
        if year is not None:
            raise ValueError('year chooses the data of a real country, for example pm.development_accounting(country="Bolivia", year=1990).')
        other = compared_with if not isinstance(compared_with, str) or compared_with == "United States" else _country(compared_with, list(_table().country.unique()))
        return _beside(other).make(name or "Islandia", y=output_per_worker, KY=capital_output_ratio, h=human_capital, α=capital_share)
    refuse(country, data, output_per_worker=output_per_worker, capital_output_ratio=capital_output_ratio, human_capital=human_capital)
    if (own := _own_development(country, compared_with, year, data, capital_share, name)) is not None:
        return own
    year = LAST if year is None else year
    if isinstance(year, bool) or not isinstance(year, int) or not FIRST <= year <= LAST:
        raise ValueError(f"year is a year from {FIRST} to {LAST}, and not {year!r}.")
    known = list(_levels(year).index)
    me, other = (_country(i, known, f" in {year}") for i in (country, compared_with))
    _two_countries(me, other)
    t = relative_to(other, year)
    return _told_development(Real(me, year, year, data), other, {i: round(float(t.loc[me, i]), 4) for i in ("y", "KY", "h")}, capital_share, name)


def _two_countries(me: str, other: str) -> None:
    if me == other:
        raise ValueError(f'{the(me)[0].upper()}{the(me)[1:]} is the country of comparison, so it has no gap to itself. Choose another one with compared_with=, such as compared_with="{"Japan" if other != "Japan" else "Chile"}".')


def _told_development(real: Real, other: str, numbers: dict[str, float], share: float, name: str | None) -> DevelopmentAccounting:
    """The model, with the story of its three numbers."""
    year = real.start
    what = {"y": ("output per worker", ("gdp_per_person", "workers")), "KY": ("capital-output ratio", ("capital_per_person",) if real.own else ("real_capital",)), "h": ("human capital of a worker", ("human_capital",))}
    made = _beside(other).make(name or real.country, **numbers, α=share)
    return real.tell(made, {i: real.fact(v, f"the {what[i][0]} of {year}, compared with {the(other)}", [year], *what[i][1]) for i, v in numbers.items()})


def _own_development(country: str | None, compared_with: str, year: int | None, data: object, share: float, name: str | None) -> DevelopmentAccounting | None:
    """Development accounting with the table of a student. The numbers of the other country come from the library, or from this table too."""
    needs = ["gdp_per_person", "capital_per_person", "population", "workers", "human_capital"]
    real = Real(country, year, year, data)
    if not real.own or real.country not in real.mine:
        return None
    real.need(*needs)
    if year is None:
        have = real.all.dropna(subset=needs).year
        if have.empty:
            raise ValueError("Your table needs one year with all of its columns.")
        real = Real(country, int(have.max()), int(have.max()), data)
    year, other = real.start, _country(compared_with, list(real.table.country.unique()))
    _two_countries(real.country, other)
    mine = real.values(*needs).iloc[0]
    theirs = real.table[(real.table.country == other) & (real.table.year == year)].dropna(subset=needs)
    if theirs.empty:
        raise ValueError(f"The data have no numbers of {the(other)} for {year}, and every number here is compared with them.")

    def made(t) -> list[float]:
        return [float(t.gdp_per_person * t.population / t.workers), float(t.capital_per_person / t.gdp_per_person), float(t.human_capital)]

    numbers = {i: round(a / b, 4) for i, a, b in zip(("y", "KY", "h"), made(mine), made(theirs.iloc[0]), strict=True)}
    return _told_development(real, other, numbers, share, name)


__all__ = ["DevelopmentAccounting", "GrowthAccounting", "development_accounting", "growth_accounting"]
