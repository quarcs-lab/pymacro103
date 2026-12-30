"""Facts of growth that the models of Chapters 2 and 4 to 6 want to explain, in true data.

Income since 1820, growth over long periods, convergence, the current account, spending on research, and world population. Each function gives an
interactive graph, and its `.table()` has the numbers.
"""

from __future__ import annotations

import math

import numpy as np
import pandas as pd

from pymacro103 import _data
from pymacro103._evidence import Evidence
from pymacro103._facts import find, listed, world
from pymacro103._groups import group_names, members
from pymacro103._live import CLOCK, NAME, THE_NAME, Graph, calc, if_positive, level, pick, words
from pymacro103._look import ALONG, BLUE, GAP, GRAY, GUESS, INK, QUIET, SHIFT, axis
from pymacro103._regression import Fit, critical, least_squares
from pymacro103._say import first_of, tenth
from pymacro103._table import Table
from pymacro103._words import clean, show, suggest, the
from pymacro103.models.realdata import cloud, moves_by, named_points

OTHERS = (INK, ALONG, SHIFT, GUESS, GAP, GRAY)
PERIODS = (1820, 1870, 1913, 1950, 1973, 2000, 2022)
DOLLARS = "US dollars of 2011, international prices"
CAREFUL = "Incomes of the 19th century are rough estimates."


def _digits(x: float, n: int = 4) -> float:
    return clean(float(f"{float(x):.{n}g}"))


def _year(name: str, value: object, low: int, high: int) -> int:
    if isinstance(value, bool) or not isinstance(value, (int, np.integer)) or not low <= value <= high:
        raise ValueError(f"{name} is a year from {low} to {high}, and not {value!r}.")
    return int(value)


def _countries(typed: object, t: pd.DataFrame, most: int) -> list[str]:
    """One name or several, as they stand in the table."""
    typed = [typed] if isinstance(typed, str) else list(typed) if isinstance(typed, (list, tuple)) else typed
    if not isinstance(typed, list) or not typed:
        raise ValueError(f'countries needs one name or a list of names, such as countries=["Japan", "Bolivia"], and not {typed!r}.')
    known, found = list(t.country.unique()), []
    for i in typed:
        one = _data.match(i, t)
        if one is None:
            raise ValueError(f"These data have no country {i!r}.{suggest(str(i), known)}")
        found.append(one)
    found = list(dict.fromkeys(found))
    if len(found) > most:
        raise ValueError(f"The graph has room for {most} countries. The list below it shows all the others, one at a time.")
    return found


def _rate(first: float, last: float, years: int) -> float:
    """The constant growth rate between two years, in percent."""
    return 100 * ((last / first) ** (1 / years) - 1)


# Income since 1820, Chapters 2 and 5 --------------------------------------------------------------------------


def income_since_1820(countries: str | list[str] = ("South Korea", "United States", "United Kingdom", "China", "India", "Bolivia"), start: int = 1820, end: int = 2022) -> Evidence:
    """Income per person over two centuries: when did growth begin, and who grew?

    pm.income_since_1820()                                     six countries, and a list with all others
    pm.income_since_1820(["Japan", "Argentina", "Ghana"])      your own countries. The first one is the thick line.
    pm.income_since_1820("Bolivia", start=1950)
    pm.income_since_1820().table()                             income in some years, and the average growth rate

    The graph starts with a ratio scale: the same distance is the same growth in percent, so a straight line is constant growth.

    countries: one country, or up to seven
    start, end: the first and the last year, from 1820 to 2022
    """
    t = _data.data("maddison")
    start, end = _year("start", start, 1820, 2012), _year("end", end, 1830, 2022)
    if end - start < 10:
        raise ValueError("This graph is about the long run, so it needs at least 10 years between start and end.")
    t = t[(t.year >= start) & (t.year <= end)]
    every = {i: one.set_index("year").gdp_per_person for i, one in t.groupby("country") if len(one) > 1}
    shown = _countries(countries, t, 7)
    if few := [i for i in shown if i not in every]:
        raise ValueError(f"The data have fewer than two years of {listed([the(i) for i in few])} from {start} to {end}. Choose other years.")

    def graph() -> Graph:
        names = list(every)
        d, places = cloud(shown[0], names, {}, None)
        me = d.now("me")

        def row(name: str, make) -> dict:
            return pick(me, d.table(name, [make(every[i]) for i in names]))

        for name, color in zip(shown[1:], OTHERS, strict=False):
            d.line([int(i) for i in every[name].index], [_digits(v) for v in every[name]], color, f"<b>{name}</b>, %{{x}}<br>%{{y:,.0f}} dollars", width=2)
        xs, ys = row("years", lambda s: [int(i) for i in s.index]), row("income", lambda s: [_digits(v) for v in s])
        d.data.append({"type": "scatter", "mode": "lines", "x": xs, "y": ys, "line": {"color": BLUE, "width": 4}, "hovertemplate": words("<b>", NAME, "</b>, %{x}<br>%{y:,.0f} dollars<extra></extra>")})
        d.legend = [{"mark": "line", "text": THE_NAME, "color": BLUE, "show": True}, *({"mark": "line", "text": n, "color": c, "show": True} for n, c in zip(shown[1:], OTHERS, strict=False))]
        top = max(max(every[i].max() for i in shown[1:]) if shown[1:] else 0, every[shown[0]].max())
        d.layout["xaxis"] = axis("Year", range=[start, end])
        d.layout["yaxis"] = axis("GDP per person (US dollars of 2011)", range=[0, level(1.1 * top, calc("*", calc("max", ys), 1.05))])
        d.layout["margin"] |= {"r": 24}
        first = words(
            "From ", row("first", lambda s: str(s.index[0])), " to ", row("last", lambda s: str(s.index[-1])), ", income per person of ", THE_NAME, " went from ", row("y0", lambda s: show(_digits(s.iloc[0], 3))), " to ",
            row("y1", lambda s: show(_digits(s.iloc[-1], 3))), " dollars. It ", moves_by(row("rate", lambda s: round(_rate(s.iloc[0], s.iloc[-1], int(s.index[-1] - s.index[0])), 3)), unit=" percent a year"), " on average.",
        )  # fmt: skip
        d.source = f"GDP per person in {DOLLARS}. {CAREFUL} Before 1950, some countries have only a few years, and the line connects them. Data: {_data.MADDISON}"
        return d.finish("Income per person in the long run", d.story([], [], "Choose a country in the list. When does its line become steep, and does it stay steep?", [], first), [], [], places=places, ratio="on", height=460)

    def table() -> Table:
        years = [y for y in (start, 1870, 1913, 1950, 1973, 2000, end) if start <= y <= end]
        rows = {i: [every[i].get(y, np.nan) for y in dict.fromkeys(years)] for i in shown}
        out = pd.DataFrame(rows, index=[str(y) for y in dict.fromkeys(years)]).T
        out["growth"] = [_rate(every[i].iloc[0], every[i].iloc[-1], int(every[i].index[-1] - every[i].index[0])) for i in shown]
        out.index.name = "country"
        return Table(f"Income per person, {start} to {end}", out, f"In {DOLLARS}. growth is the average rate in percent a year between the first and the last year with data. Data: {_data.MADDISON}")

    return Evidence({"income": graph}, {"income": table}, t.reset_index(drop=True))


# Growth over long periods, Chapter 5 ---------------------------------------------------------------------------


def long_run_growth(country: str = "United States", periods: tuple[int, ...] = PERIODS, fit: tuple[int, int] | None = None) -> Evidence:
    """Does growth last? The growth of income per person in long periods since 1820.

    pm.long_run_growth()                                       the United States beside the typical country
    pm.long_run_growth("Japan")
    pm.long_run_growth("Bolivia", periods=(1950, 1985, 2022))  your own periods
    pm.long_run_growth().plot("trend")                         a line with constant growth from old years, continued until today
    pm.long_run_growth("South Korea", fit=(1970, 1990)).plot("trend")

    Models of lasting growth, such as the AK model, want to explain why the growth rate of a country such as the United States is
    almost the same in every period. In the model of Ramsey without better technology, growth fades.

    country: the country with the blue bars. The list below the graph has all others.
    periods: the years between the periods
    fit: for the graph "trend", the years behind the line. Without them: 1870 to 1929, or the first half of the years with data.
    """
    t = _data.data("maddison")
    edges = [_year("Each number in periods", y, 1820, 2022) for y in periods] if isinstance(periods, (list, tuple)) else []
    if len(edges) < 2 or edges != sorted(set(edges)) or len(edges) > 9:
        raise ValueError("periods needs from two to nine years in order, such as periods=(1870, 1950, 2022).")
    if min(np.diff(edges)) < 5:
        raise ValueError("A period needs at least 5 years, because a crisis or a boom decides the growth of a short time.")
    wide = t.pivot(index="year", columns="country", values="gdp_per_person")
    if lost := [y for y in edges if y not in wide.index]:
        raise ValueError(f"The data have no countries for {listed([str(y) for y in lost])}. Before 1870, they have only 1820.")
    rates = pd.DataFrame({f"{a}–{b}": 100 * ((wide.loc[b] / wide.loc[a]) ** (1 / (b - a)) - 1) for a, b in zip(edges, edges[1:])})
    names = list(rates.index[rates.notna().any(axis=1)])
    me = find(country, t, names, " in any of these periods") if _data.match(country, t) else _countries(country, t, 1)[0]
    window = _fit_years(fit)

    def bars() -> Graph:
        d, places = cloud(me, names, {}, None)
        rows = d.table("rates", [[None if pd.isna(v) else round(float(v), 3) for v in rates.loc[i]] for i in names])
        ys, xs = pick(d.now("me"), rows), list(range(len(rates.columns)))
        middle, count = rates.median(), rates.notna().sum()
        d.data.append({"type": "bar", "x": xs, "y": ys, "width": 0.62, "marker": {"color": BLUE, "opacity": 0.9}, "customdata": list(rates.columns), "hovertemplate": words("<b>", NAME, "</b>, %{customdata}<br>%{y:.2f} percent a year<extra></extra>")})
        for x, m, n in zip(xs, middle, count, strict=True):
            d.line([x - 0.42, x + 0.42], [round(float(m), 3)] * 2, INK, f"the typical country (median of {n}): {m:.2f} percent a year", width=3)
        d.legend = [{"mark": "bar", "text": THE_NAME, "color": BLUE, "show": True}, {"mark": "line", "text": "the typical country (median)", "color": INK, "show": True}]
        full = d.table("known", [[0 if v is None else v for v in row] for row in d.state.tables["rates"]])
        known = pick(d.now("me"), full)
        d.layout["xaxis"] = axis("Period", range=[-0.6, len(xs) - 0.4], tickvals=xs, ticktext=[i.replace("–", "–<br>") for i in rates.columns], showgrid=False, zeroline=False, tickangle=0)
        low = min(0.0, float(middle.min()))
        d.layout["yaxis"] = axis("Growth of income (percent a year)", range=[calc("least", calc("*", level(1, calc("*", calc("min", known), -1.1)), if_positive(calc("*", calc("min", known), -1), -1, 0)), 1.1 * low), level(max(4.0, 1.1 * float(middle.max())), calc("*", calc("max", known), 1.1))], zerolinewidth=1.6)
        d.layout["margin"] |= {"r": 24, "b": 76}
        best = d.table("best", [str(rates.loc[i].idxmax()) for i in names])
        worst = d.table("worst", [str(rates.loc[i].idxmin()) for i in names])
        numbers = d.table("count", [int(rates.loc[i].notna().sum()) for i in names])
        top, bottom = d.table("top", [round(float(rates.loc[i].max()), 3) for i in names]), d.table("bottom", [round(float(rates.loc[i].min()), 3) for i in names])
        mine = lambda x: pick(d.now("me"), x)  # noqa: E731
        first = words(
            if_positive(calc("-", mine(numbers), 1.5), words("Income per person of ", THE_NAME, " ", moves_by(mine(top), unit=" percent a year"), " in its best period, ", mine(best), ", and ", moves_by(mine(bottom), unit=" percent a year"), " in its worst one, ", mine(worst), "."),
                        words("The data have only one of these periods for ", THE_NAME, ": ", mine(best), ", when income per person ", moves_by(mine(top), unit=" percent a year"), ".")),
        )  # fmt: skip
        d.source = f"A bar needs data for the first and the last year of its period. The black lines are the medians of all countries with data, and older periods have fewer countries. {CAREFUL} Data: {_data.MADDISON}"
        return d.finish("Does growth last?", d.story([], [], "Compare the United States with Japan. Whose growth is almost the same in each period since 1870?", [], first), [], [], places=places, height=430)

    def table() -> Table:
        out = pd.DataFrame({"typical country": rates.median(), "countries": rates.notna().sum(), the(me): rates.loc[me]})[[the(me), "typical country", "countries"]]
        out.index.name = "period"
        return Table(f"Growth of income per person, {the(me)}", out, f"In percent a year. The typical country is the median. Data: {_data.MADDISON}")

    def trend() -> Graph:
        return _trend(t, me, window)

    long = rates.reset_index().melt("country", var_name="period", value_name="growth").dropna().reset_index(drop=True)
    return Evidence({"periods": bars, "trend": trend}, {"periods": table}, long)


def _fit_years(fit: object) -> tuple[int, int] | None:
    if fit is None:
        return None
    if not isinstance(fit, (list, tuple)) or len(fit) != 2:
        raise ValueError(f"fit needs two years, such as fit=(1870, 1929), and not {fit!r}.")
    a, b = (_year("Each number in fit", y, 1820, 2022) for y in fit)
    if b - a < 10:
        raise ValueError("The line needs at least 10 years, so choose two years with more time between them.")
    return a, b


def _trend(t: pd.DataFrame, me: str, window: tuple[int, int] | None) -> Graph:
    """A line with one growth rate, fitted to old years and continued until today. Only a country with constant growth stays on it."""
    every = {}
    for i, one in t.groupby("country"):
        s = one.set_index("year").gdp_per_person
        years = s.index
        a, b = window or ((1870, 1929) if ((years >= 1870) & (years <= 1929)).sum() >= 30 else (int(years[0]), int(years[0] + (years[-1] - years[0]) // 2)))
        old = s[(years >= a) & (years <= b)]
        if len(old) < 5 or old.index[-1] - old.index[0] < 10:
            continue
        slope, constant = np.polyfit(old.index.to_numpy(dtype=float), np.log(old.to_numpy()), 1)
        s = s[years >= old.index[0]]
        every[i] = (s, math.exp(constant + slope * s.index[0]), slope, int(old.index[0]), int(old.index[-1]))
    names = list(every)
    if me not in names:
        raise ValueError(f"The data have too few years of {the(me)} for a line. Choose other years, such as fit=(1950, 1980).")
    d, places = cloud(me, names, {}, None)

    def row(name: str, make) -> dict:
        return pick(d.now("me"), d.table(name, [make(*every[i]) for i in names]))

    xs, ys = row("years", lambda s, *_: [int(i) for i in s.index]), row("income", lambda s, *_: [_digits(v) for v in s])
    ends = row("ends", lambda s, y, g, a, b: [a, b, int(s.index[-1])])
    line = row("line", lambda s, y, g, a, b: [_digits(y * math.exp(g * (x - s.index[0]))) for x in (a, b, int(s.index[-1]))])
    d.line([pick(1, ends), pick(2, ends)], [pick(1, line), pick(2, line)], ALONG, "the line, continued: %{y:,.0f} dollars", width=2.4, dash="dash")
    d.line([pick(0, ends), pick(1, ends)], [pick(0, line), pick(1, line)], ALONG, "a line with one growth rate: %{y:,.0f} dollars", width=3)
    d.data.append({"type": "scatter", "mode": "lines", "x": xs, "y": ys, "line": {"color": BLUE, "width": 3}, "hovertemplate": words("<b>", NAME, "</b>, %{x}<br>%{y:,.0f} dollars<extra></extra>")})
    d.legend = [{"mark": "line", "text": THE_NAME, "color": BLUE, "show": True}, {"mark": "line", "text": "one growth rate, from the old years", "color": ALONG, "show": True}, {"mark": "dash", "text": "the same line, continued", "color": ALONG, "show": True}]
    d.layout["xaxis"] = axis("Year", range=[pick(0, ends), 2022])
    d.layout["yaxis"] = axis("GDP per person (US dollars of 2011)", range=[0, level(1000, calc("*", calc("most", calc("max", ys), calc("max", line)), 1.05))])
    d.layout["margin"] |= {"r": 24}
    gap = row("gap", lambda s, y, g, *_: round(100 * (float(s.iloc[-1]) / (y * math.exp(g * (s.index[-1] - s.index[0]))) - 1), 2))
    first = words(
        "From ", row("a", lambda s, y, g, a, b: str(a)), " to ", row("b", lambda s, y, g, a, b: str(b)), ", the income of ", THE_NAME, " ", moves_by(row("g", lambda s, y, g, *_: round(100 * (math.exp(g) - 1), 3)), unit=" percent a year"), " along the line. ",
        "In ", row("z", lambda s, *_: str(s.index[-1])), ", the income of the data is ", if_positive(calc("-", calc("size", gap), 0.5), words(calc("round", calc("size", gap)), " percent ", if_positive(gap, "above", "below"), " the continued line."), "exactly on the continued line."),
    )  # fmt: skip
    d.source = f"The line is the least squares line of the logarithm of income, for the years with a solid line only. C. I. Jones (1995) used the same exercise for the United States: spending on research rose very much after 1929, and growth did not. {CAREFUL} Data: {_data.MADDISON}"
    return d.finish("One growth rate from old years, continued until today", d.story([], [], "Choose a country. Would people of the old years have guessed its income of today?", [], first), [], [], places=places, ratio="on", height=450)


# Convergence, Chapters 2 and 7 -------------------------------------------------------------------------------


OIL = "Oil producers and countries with fewer than 1 million people are left out."


def _sample(sample: object, names: list[str], t: pd.DataFrame) -> tuple[list[str], str]:
    if isinstance(sample, (list, tuple)):
        mine = [i for i in _countries(sample, t, 500)]
        if lost := [i for i in mine if i not in names]:
            raise ValueError(f"The data are not complete for {listed([the(i) for i in lost])} in these years. Leave them out, or choose other years.")
        return mine, "your countries"
    group = members(sample)
    if group is None:
        raise ValueError(f"There is no group {sample!r}.{suggest(str(sample), group_names())} Write sample=\"all\", a group such as sample=\"OECD\", or a list of countries. The groups are {listed(group_names())}.")
    return [i for i in names if i in set(group[0])], group[1]


def _enough(names: list[str], least: int, what: str = "This regression") -> None:
    if len(names) < least:
        raise ValueError(f"{what} needs at least {least} countries with complete data, and here there are only {len(names)}. Choose a larger sample, or other years.")


def oil_producers() -> set[str]:
    t = _data._file("schooling.csv")
    return set(t.country[t.oil == 1]) | {"Libya", "Timor-Leste", "Sudan"}


def _income_table(start: int, end: int, more: tuple[str, ...] = ()) -> pd.DataFrame:
    """GDP per person by year, only for countries that a regression can use."""
    t = world()
    t = t[(t.year >= start) & (t.year <= end)]
    wide = t.pivot(index="year", columns="country", values="gdp_per_person").dropna(axis=1)
    people = t[t.year == end].set_index("country").population
    keep = [i for i in wide if people.get(i, 0) >= 1 and i not in oil_producers() and i not in _data.LEFT_OUT]
    return wide[keep]


def convergence(sample: str | list[str] = "all", start: int = 1960, end: int = 2023, country: str | None = None, conditional: bool = False) -> Evidence:
    """Do poor countries grow faster than rich ones? Growth against the income of the first year.

    pm.convergence()                                  all countries. Press Play for later first years.
    pm.convergence("OECD")                            only the members of the OECD
    pm.convergence(["Japan", "Italy", …])             your own countries, 8 or more
    pm.convergence(start=1995)
    pm.convergence(conditional=True)                  countries with the same investment, population growth, and human capital
    pm.convergence().table()                          the slope, its t statistic, and the speed of convergence

    Absolute convergence means that the line falls: poorer countries grow faster, whatever their other differences. The model of
    Solow only says that a country grows faster when it is far below its OWN steady state. This is conditional convergence, and the graph with
    conditional=True holds the investment rate, population growth, and human capital constant.

    sample: "all", a group such as "OECD" or "Latin America and Caribbean", or a list of countries
    start, end: the first and the last year of growth, from 1950 to 2023
    country: the blue point. The list below the graph has all others.
    conditional: hold the causes of the steady state constant
    """
    start, end = _year("start", start, 1950, 2013), _year("end", end, 1960, 2023)
    if end - start < 10:
        raise ValueError("Convergence is about the long run, so it needs at least 10 years between start and end.")
    wide = _income_table(start, end)
    names, said = _sample(sample, list(wide), world())
    causes = None
    if conditional:
        causes = _causes(start, end).reindex(names).dropna()
        names = list(causes.index)
    _enough(names, 12 if conditional else 8)
    wide = wide[names]
    me = find(country, world(), names, f" from {start} to {end}, or it is not in this sample") if country else next((i for i in ("South Korea", "Bolivia") if i in names), names[0])
    rows = [_speed(wide, y, end, causes if conditional else None) for y in ((start,) if conditional else range(start, end - 9))]

    def graph() -> Graph:
        return _conditional_graph(wide, causes, rows[0][1], me, said, start, end) if conditional else _absolute_graph(wide, rows, me, said, start, end)

    def table() -> Table:
        years = [rows[0]] if conditional else [r for r in rows if r[0] % 10 == 0 or r[0] == start]
        out = pd.DataFrame([{"first year": str(y), "slope": 100 * f["income"], "robust error": 100 * f.error("income"), "t": f.t("income"), "speed": v, "R²": f.r2, "countries": str(f.count)} for y, f, v in years]).set_index("first year")
        what = "The slope with the same investment rate, population growth, and human capital. " if conditional else ""
        return Table(f"{'Conditional' if conditional else 'Absolute'} convergence, growth until {end}", out, f"{what}slope: how many points growth is lower when the first income is one log point higher, about 2.7 times. speed: the percent of the gap that closes each year. Below zero, the gap grows. {OIL} Data: {_data.PENN}", decimals=2)

    data = pd.DataFrame({"first_income": wide.iloc[0], "last_income": wide.iloc[-1], "growth": 100 * np.log(wide.iloc[-1] / wide.iloc[0]) / (end - start)}).join(causes if causes is not None else pd.DataFrame(index=wide.columns)).rename_axis("country").reset_index()
    return Evidence({"growth": graph}, {"growth": table}, data)


def _causes(start: int, end: int) -> pd.DataFrame:
    """What decides the steady state of the model of Solow with human capital. The human capital is the one of the first year, because growth itself pays for later schooling."""
    t = world()
    t = t[(t.year >= start) & (t.year <= end)]
    by = t.groupby("country")
    people = t.pivot(index="year", columns="country", values="population")
    out = pd.DataFrame({
        "investment": by.investment_rate.mean().where(by.investment_rate.count() >= 0.9 * (end - start + 1)),
        "population_growth": 100 * np.log(people.loc[end] / people.loc[start]) / (end - start),
        "human_capital": t[t.year == start].set_index("country").human_capital,
    })  # fmt: skip
    return out[(out.investment > 0) & (out.population_growth > -4.5)].dropna()


def _controls(causes: pd.DataFrame) -> dict[str, pd.Series]:
    return {"investment": np.log(causes.investment), "replacement": np.log(causes.population_growth + 5), "human capital": np.log(causes.human_capital)}


def _speed(wide: pd.DataFrame, start: int, end: int, causes: pd.DataFrame | None) -> tuple[int, Fit, float]:
    """The regression of growth on the log of the first income, and the speed of convergence in percent a year."""
    years = end - start
    growth = np.log(wide.loc[end] / wide.loc[start]) / years
    fit = least_squares(growth, income=np.log(wide.loc[start]), **(_controls(causes) if causes is not None else {}))
    left = 1 + fit["income"] * years
    return start, fit, 100 * -math.log(left) / years if left > 0 else math.nan


def _verdict(slope: object, t: object, need: object, speed: object, held: str = "") -> dict:
    """What the sign and the size of the slope say."""
    return if_positive(
        calc("-", calc("size", t), need),
        if_positive(slope, words(f"The line rises{held}: richer countries grew faster, and the gaps became larger."), words(f"The line falls{held}: poorer countries grew faster. The gap closed by ", tenth(speed), " percent each year.")),
        words(f"The slope{held} is not clearly different from zero (t = ", tenth(t), "), so these data do not show convergence."),
    )  # fmt: skip


TICKS = (500, 1000, 2000, 5000, 10000, 20000, 50000, 100000)
FEW_TICKS = (500, 2000, 10000, 50000)  # a phone has no room for more below a graph


def _absolute_graph(wide: pd.DataFrame, rows: list, me: str, said: str, start: int, end: int) -> Graph:
    names, firsts = list(wide), [r[0] for r in rows]
    d, places = cloud(me, names, {}, 0)
    logs = np.log2(wide.loc[firsts].to_numpy())
    growth = np.array([100 * np.log(wide.loc[end].to_numpy() / wide.loc[y].to_numpy()) / (end - y) for y in firsts])
    xs, ys = (pick(CLOCK, d.table(i, [[round(float(v), 3) for v in r] for r in m])) for i, m in (("start", logs), ("growth", growth)))
    levels = pick(CLOCK, d.table("income", [[round(float(v)) for v in r] for r in wide.loc[firsts].to_numpy()]))
    ends = [math.floor(2 * logs.min()) / 2, math.ceil(2 * logs.max()) / 2]
    line = pick(CLOCK, d.table("line", [[round(100 * (f["constant"] + f["income"] * x * math.log(2)), 3) for x in ends] for _, f, _ in rows]))
    d.line([ends[0], ends[1]], [0, 0], GRAY, width=1.2)
    d.line(ends, line, SHIFT, "the regression line", width=3)
    mine = [pick(d.now("me"), i) for i in (levels, ys)]
    named_points(d, xs, ys, names, levels, "income in the first year: %{customdata:,} dollars<br>growth: %{y:.1f} percent a year", words("<b>", NAME, "</b><br>income in the first year: ", mine[0], " dollars<br>growth: ", tenth(mine[1]), " percent a year"))
    d.legend = [{"mark": "line", "text": f"regression line of {len(names)} countries", "color": SHIFT, "show": True}, {"mark": "point", "text": THE_NAME, "color": BLUE, "show": True}]
    d.layout["xaxis"] = axis("Income per person in the first year (dollars, ratio scale)", range=ends, tickvals=[math.log2(v) for v in FEW_TICKS], ticktext=[f"{v:,}" for v in FEW_TICKS], zeroline=False)
    spread = growth[: max(1, len(firsts) - 5)]
    d.layout["yaxis"] = axis(f"Growth until {end} (percent a year)", range=[math.floor(spread.min()) - 0.5, math.ceil(spread.max()) + 0.5])
    d.layout["margin"] |= {"r": 24}

    def by_year(name: str, values: list) -> dict:
        return pick(CLOCK, d.table(name, [0 if isinstance(v, float) and not math.isfinite(v) else round(float(v), 4) for v in values]))

    slope, t, speed = by_year("slope", [f["income"] for _, f, _ in rows]), by_year("t", [f.t("income") for _, f, _ in rows]), by_year("speed", [v for *_, v in rows])
    need = round(critical(rows[0][1].free), 3)
    first = words("From ", pick(CLOCK, [str(y) for y in firsts]), f" to {end}, income per person of ", THE_NAME, " ", moves_by(mine[1], unit=" percent a year"), ". ", _verdict(slope, t, need, speed))
    d.source = f"The sample is {said if said != 'countries' else 'all countries'} with complete data from {start}. {OIL} Growth is the average change of the logarithm. A slope counts as clear when its robust t statistic is above {show(round(need, 2))} or below −{show(round(need, 2))}. Data: {_data.PENN}"
    clock = {"last": len(firsts) - 1, "zero": start, "unit": "from", "pace": 300} if len(firsts) > 1 else None
    return d.finish(f"Do poor countries grow faster? {len(names)} {'countries' if said in ('countries', 'your countries') else said}", d.story([], [], "Press Play for later first years. When does the line begin to fall?" if clock else "", [], first), [], [], "absolute convergence: growth = a + b ln(first income), with b below zero", places=places, clock=clock, height=500)


def _conditional_graph(wide: pd.DataFrame, causes: pd.DataFrame, fit: Fit, me: str, said: str, start: int, end: int, school: str = "human capital", source: str = "") -> Graph:
    """The part of growth and the part of the first income that the other causes do not explain."""
    names, years = list(wide), end - start
    others = _controls(causes)
    source = source or f"Similar countries have the same average investment rate and population growth from {start} to {end}, and the same human capital in {start}."
    income, growth = np.log(wide.loc[start]), 100 * np.log(wide.loc[end] / wide.loc[start]) / years
    x, y = least_squares(income, **others).miss / math.log(2), least_squares(growth, **others).miss
    d, places = cloud(me, names, {}, None)
    xs, ys = d.table("x", [round(float(v), 4) for v in x]), d.table("y", [round(float(v), 4) for v in y])
    far = math.ceil(4 * max(abs(x))) / 4
    slope = 100 * fit["income"] * math.log(2)
    d.line([-far, far], [0, 0], GRAY, width=1.2)
    d.line([-far, far], [round(-far * slope, 4), round(far * slope, 4)], SHIFT, "the regression line", width=3)
    mine = [pick(d.now("me"), i) for i in (xs, ys)]
    ratio = pick(d.now("me"), d.table("ratio", [_digits(2 ** float(v), 2) for v in x]))
    named_points(d, xs, ys, names, None, "growth beyond the other causes: %{y:.1f} points", words("<b>", NAME, "</b><br>first income: ", ratio, " times the one of similar countries<br>growth: ", tenth(mine[1]), " points more than similar countries"))
    d.legend = [{"mark": "line", "text": "with the other causes held constant", "color": SHIFT, "show": True}, {"mark": "point", "text": THE_NAME, "color": BLUE, "show": True}]
    ticks = [i for i in range(-4, 5, 2 if far > 2.5 else 1) if abs(i) <= far]
    d.layout["xaxis"] = axis(f"Income in {start}, compared with similar countries", range=[-far, far], tickvals=ticks, ticktext=[f"1/{2**-i}" if i < 0 else "the same" if i == 0 else f"{2**i} times" for i in ticks], zeroline=False)
    d.layout["yaxis"] = axis("Growth, compared with similar countries (points)", range=[math.floor(y.min()) - 0.5, math.ceil(y.max()) + 0.5])
    d.layout["margin"] |= {"r": 24}
    left = 1 + fit["income"] * years
    speed = 100 * -math.log(left) / years if left > 0 else 0
    plain = _speed(wide, start, end, None)[1]
    need = critical(fit.free)
    absolute = f"Without these causes, the slope of the same countries is {show(round(100 * plain['income'], 2)).replace('-', '−')} and not {show(round(100 * fit['income'], 2)).replace('-', '−')}."
    first = words("In ", str(start), ", ", THE_NAME, " had ", if_positive(calc("-", 0.03, calc("size", calc("-", ratio, 1))), "about the same income as countries", words(ratio, " times the income of countries")), f" with the same investment, population growth, and {school}. Its growth was then ", tenth(calc("size", mine[1])), " points a year ", if_positive(mine[1], "higher", "lower"), " than theirs. ",
                  _verdict(round(fit["income"], 5), round(fit.t("income"), 3), round(need, 3), round(speed, 3), " with the other causes held constant"), " ", absolute)  # fmt: skip
    d.source = f"{source} Both axes show what is left of a variable after a regression on these three. {OIL} The three causes can also depend on growth, so this is a description, and no proof of a cause. Data: {_data.PENN}"
    return d.finish(f"Conditional convergence: {len(names)} {'countries' if said in ('countries', 'your countries') else said}", d.story([], [], "Which countries grew much faster than similar ones? What did they have that this regression leaves out?", [], first), [], [], "growth = a + b ln(first income) + causes of the steady state, with b below zero", places=places, height=480)


# The current account, Chapter 4 -------------------------------------------------------------------------------


def current_account(country: str = "Norway", start: int = 1970, end: int = 2025) -> Evidence:
    """Saving, investment, and the current account of a country, in percent of GDP.

    pm.current_account()                              Norway, which saves the income from its oil
    pm.current_account("Bolivia")
    pm.current_account("United States", start=1980)
    pm.current_account("Chile").table()

    A country with a surplus saves more than it invests at home, and it lends the rest to the world. In a small open economy, investment does not wait for the saving of
    the country. So a poor country with good projects has a deficit, and a country with a gift that does not last, such as oil, has a surplus.

    country: the first country. The list below the graph has all others.
    start, end: the first and the last year, from 1970 to 2025
    """
    start, end = _year("start", start, 1970, 2020), _year("end", end, 1975, 2025)
    t = _data.data("current account")
    t = t[(t.year >= start) & (t.year <= end)]
    years = list(range(start, end + 1))
    every = {i: one.set_index("year")[["saving", "investment", "current_account"]].reindex(years) for i, one in t.groupby("country") if len(one) >= 5}
    names = list(every)
    me = find(country, t, names, f" from {start} to {end}") if _data.match(country, t) else _countries(country, t, 1)[0]

    def graph() -> Graph:
        d, places = cloud(me, names, {}, None)

        def row(column: str) -> dict:
            return pick(d.now("me"), d.table(column, [[None if pd.isna(v) else round(float(v), 2) for v in every[i][column]] for i in names]))

        def number(name: str, make) -> dict:
            return pick(d.now("me"), d.table(name, [make(every[i].dropna()) for i in names]))

        balance = row("current_account")
        d.data.append({"type": "bar", "x": years, "y": balance, "width": 0.8, "marker": {"color": ALONG, "opacity": 0.55}, "hovertemplate": "%{x}<br>current account: %{y:.1f} percent of GDP<extra></extra>"})
        for column, color, what in (("saving", BLUE, "saving"), ("investment", INK, "investment")):
            d.line(years, row(column), color, f"%{{x}}<br>{what}: %{{y:.1f}} percent of GDP", width=2.8)
        d.legend = [{"mark": "line", "text": "saving", "color": BLUE, "show": True}, {"mark": "line", "text": "investment", "color": INK, "show": True}, {"mark": "bar", "text": "current account: saving minus investment", "color": ALONG, "show": True}]
        least, most = number("least", lambda s: round(float(s.min().min()), 2)), number("most", lambda s: round(float(s.max().max()), 2))
        d.layout["xaxis"] = axis("Year", range=[start - 1, end + 1])
        d.layout["yaxis"] = axis("Percent of GDP", range=[calc("*", level(10, calc("*", least, -1.08)), -1), level(40, calc("*", most, 1.06))], zerolinewidth=1.6)
        d.layout["margin"] |= {"r": 24}
        mean, last = number("mean", lambda s: round(float(s.current_account.mean()), 2)), number("last", lambda s: round(float(s.current_account.iloc[-1]), 2))
        first = words(
            "From ", number("from", lambda s: str(s.index[0])), " to ", number("to", lambda s: str(s.index[-1])), ", ", THE_NAME, " had ", if_positive(mean, "a surplus", "a deficit"), " of ", tenth(calc("size", mean)), " percent of GDP in the average year, so it ",
            if_positive(mean, "lent to", "borrowed from"), " the rest of the world. In the last year with data, it had ", if_positive(last, "a surplus", "a deficit"), " of ", tenth(calc("size", last)), " percent.",
        )  # fmt: skip
        d.source = f"Saving is calculated here as investment plus the current account, so it is the saving of the whole country: people, firms, and the government. A gap is a year without data. Data: {_data.WORLD_BANK}"
        return d.finish(words("Saving and investment in ", THE_NAME), d.story([], [], "When investment rises, does saving rise with it, or does the country borrow?", [], first), [], [], "current account = saving − investment", places=places, height=440)

    def table() -> Table:
        out = every[me].dropna()[["saving", "investment", "current_account"]].rename(columns={"current_account": "current account"})
        out.index.name = "year"
        return Table(f"Saving, investment, and the current account of {the(me)}", out, f"In percent of GDP. Data: {_data.WORLD_BANK}", decimals=1)

    return Evidence({"current account": graph}, {"current account": table}, t.reset_index(drop=True))


# Research, Chapter 6 ------------------------------------------------------------------------------------------


def research_spending(country: str = "United States") -> Evidence:
    """Spending on research and development, and growth.

    pm.research_spending()                            research in the United States, beside the growth of its productivity
    pm.research_spending("South Korea")
    pm.research_spending().plot("income")             all countries: who spends much on research?
    pm.research_spending().plot("growth")             do countries with more research grow faster?
    pm.research_spending().table()

    In the first models of ideas, more research means faster growth forever. In the data, many countries spend a larger and larger part of their
    income on research, and their productivity does not grow faster. The model of semi-endogenous growth starts from this fact.

    country: the first country. The graph over the years has 12 countries, and the other two graphs have all of them.
    """
    t = _data.data("research spending")
    counts = t.groupby("country").year.count()
    long = list(counts.index[counts >= 10])
    known = _data.match(country, t)
    if known is None:
        known = _countries(country, t, 1)[0]
    first = "over time" if known in long else "income"
    latest = t.sort_values("year").groupby("country").last()

    def time() -> Graph:
        return _research_over_time(t, long, known if known in long else "United States")

    def cross(of: str) -> Graph:
        return _research_across(latest, of, known)

    graphs = {"over time": time, "income": lambda: cross("income"), "growth": lambda: cross("growth")}

    def series() -> Table:
        wide = t[t.country.isin(long)].pivot(index="year", columns="country", values="research_spending")
        chosen = list(dict.fromkeys([*([known] if known in long else []), "United States", "Japan", "South Korea", "China", "Germany"]))[:6]
        return Table("Spending on research and development", wide[chosen].dropna(how="all"), f"In percent of GDP. Data: {_data.RESEARCH}", decimals=2)

    def countries() -> Table:
        out = _research_table(latest).sort_values("research_spending", ascending=False).head(20)
        return Table("The 20 countries with the most spending on research", pd.DataFrame({"year": out.year.astype(int).astype(str), "research": out.research_spending, "income": out.income, "growth": out.growth}), f"research: percent of GDP in the last year with data. income: GDP per person in 2023, dollars of 2021. growth: of GDP per person, 2000 to 2023, percent a year. Data: {_data.RESEARCH}; {_data.PENN}")

    ordered = {first: graphs[first]} | graphs
    return Evidence(ordered, {"over time": series, "countries": countries}, t)


def _research_over_time(t: pd.DataFrame, names: list[str], me: str) -> Graph:
    w = world()
    spending = {i: t[t.country == i].set_index("year").research_spending.sort_index() for i in names}
    paces = {}
    for i in names:  # averages over ten years, because productivity jumps from year to year
        p = w[w.country == i].set_index("year").productivity.dropna()
        paces[i] = (100 * ((p / p.shift(10)) ** 0.1 - 1)).dropna().loc[1980:]
    d, places = cloud(me, names, {}, None)

    def row(name: str, make) -> dict:
        return pick(d.now("me"), d.table(name, [make(i) for i in names]))

    d.line([1980, 2023], [0, 0], GRAY, width=1.2, panel="2")
    for panel, color, of, what in (("", BLUE, spending, "research: %{y:.2f} percent of GDP"), ("2", ALONG, paces, "productivity, average of the 10 years before: %{y:.2f} percent a year")):
        d.line(row(f"x{panel}", lambda i, of=of: [int(y) for y in of[i].index]), row(f"y{panel}", lambda i, of=of: [round(float(v), 3) for v in of[i]]), color, f"%{{x}}<br>{what}", panel=panel, width=3)
    d.layout["xaxis"] = axis("Year", range=[1980, 2024], anchor="y", tickvals=[1980, 2000, 2020])
    d.layout["yaxis"] = axis("Research (percent of GDP)", range=[0, level(4, calc("*", row("most", lambda i: float(spending[i].max())), 1.08))], anchor="x")
    d.layout["xaxis2"] = axis("Year", range=[1980, 2024], anchor="y2", tickvals=[1980, 2000, 2020])
    low, high = row("low", lambda i: round(float(paces[i].min()), 3)), row("high", lambda i: round(float(paces[i].max()), 3))
    d.layout["yaxis2"] = axis("Growth of productivity (percent)", range=[calc("*", level(1, calc("*", low, -1.15)), -1), level(3, calc("*", high, 1.12))], anchor="x2")
    d.two_panels()
    d.layout["margin"] |= {"r": 20}
    d.legend = [{"mark": "line", "text": "research and development", "color": BLUE, "show": True}, {"mark": "line", "text": "growth of productivity, 10 years together", "color": ALONG, "show": True}]
    a, b = row("a", lambda i: float(spending[i].iloc[0])), row("b", lambda i: float(spending[i].iloc[-1]))
    g0 = row("g0", lambda i: round(float(paces[i].loc[int(spending[i].index[0]) :].iloc[0]), 3))
    g1 = row("g1", lambda i: round(float(paces[i].iloc[-1]), 3))
    pace = first_of((calc("-", 0.25, calc("size", calc("-", g1, g0))), "productivity grew about as fast as before."), (calc("-", g1, g0), "productivity grew faster."), otherwise="productivity grew more slowly.")
    did = first_of((calc("-", calc("*", a, 0.95), b), words("Research fell, and ", pace)), (calc("-", b, calc("*", a, 1.05)), words("Research rose, and ", pace)), otherwise=words("Research hardly changed, and ", pace))
    first = words("From ", row("t0", lambda i: str(spending[i].index[0])), " to ", row("t1", lambda i: str(spending[i].index[-1])), ", research spending of ", THE_NAME, " went from ", tenth(a), " to ", tenth(b), " percent of GDP. In the ten years before the first of these years, productivity ",
                  moves_by(g0, unit=" percent a year"), ", and before the last one, it ", moves_by(g1, unit=" percent a year"), ". ", did)  # fmt: skip
    d.source = f"Productivity is total factor productivity in national prices, and its growth is the average of the ten years before. The number for the United Kingdom jumps in 2014, because the way to measure research changed. Data: {_data.RESEARCH}; {_data.PENN}"
    return d.finish(words("Research and the growth of productivity in ", THE_NAME), d.story([], [], "Choose another country. Does more research come with faster growth of productivity?", [], first), [], [], "a model with a scale effect says: more research, faster growth forever", places=places, height=410)


def _research_table(latest: pd.DataFrame) -> pd.DataFrame:
    wide = world().pivot(index="year", columns="country", values="gdp_per_person")
    people = world().query("year == 2023").set_index("country").population
    out = latest[["year", "research_spending"]].assign(income=wide.loc[2023], growth=100 * ((wide.loc[2023] / wide.loc[2000]) ** (1 / 23) - 1), population=people).dropna()
    return out[(out.year >= 2010) & (out.population >= 1) & ~out.index.isin([*_data.LEFT_OUT])]


def _research_across(latest: pd.DataFrame, of: str, me: str) -> Graph:
    t = _research_table(latest)
    names = list(t.index)
    me = find(me, world(), names, ", its data on research are older than 2010, or it has fewer than 1 million people")
    d, places = cloud(me, names, {}, None)
    spending = np.log2(t.research_spending)
    y = np.log2(t.income) if of == "income" else t.growth
    fit = least_squares(y, research=spending)
    xs, ys = d.table("x", [round(float(v), 4) for v in spending]), d.table("y", [round(float(v), 4) for v in y])
    told = d.table("told", [_digits(v, 3) for v in t.research_spending])
    ends = [math.floor(spending.min()), math.ceil(spending.max())]
    d.line(ends, [round(fit["constant"] + fit["research"] * x, 4) for x in ends], SHIFT, "the regression line", width=2.6)
    level_ = d.table("level", [round(float(v)) if of == "income" else round(float(v), 2) for v in (t.income if of == "income" else t.growth)])
    mine = [pick(d.now("me"), i) for i in (told, level_, d.table("year", [str(int(v)) for v in t.year]))]
    what = ("income: ", " dollars a person") if of == "income" else ("growth: ", " percent a year")
    named_points(d, xs, ys, names, told, "research: %{customdata} percent of GDP", words("<b>", NAME, "</b><br>research in ", mine[2], ": ", mine[0], f" percent of GDP<br>{what[0]}", mine[1], what[1]))
    shown = [i for i in range(-6, 4, 2) if ends[0] <= i <= ends[1]]
    d.layout["xaxis"] = axis("Research and development (percent of GDP, ratio scale)", range=ends, tickvals=shown, ticktext=[f"{2.0**i:.2g}" for i in shown], zeroline=False)
    if of == "income":
        d.layout["yaxis"] = axis("GDP per person in 2023 (dollars, ratio scale)", range=[math.floor(y.min()), math.ceil(y.max())], tickvals=[math.log2(v) for v in TICKS], ticktext=[f"{v:,}" for v in TICKS], zeroline=False)
    else:
        d.layout["yaxis"] = axis("Growth of GDP per person, 2000 to 2023 (percent)", range=[math.floor(y.min()), math.ceil(y.max())])
    d.layout["margin"] |= {"r": 24}
    d.legend = [{"mark": "line", "text": f"regression line of {len(names)} countries", "color": SHIFT, "show": True}, {"mark": "point", "text": THE_NAME, "color": BLUE, "show": True}]
    clear = abs(fit.t("research")) > critical(fit.free)
    if of == "income":
        lesson = f"Rich countries spend a larger part of their income on research: this one number goes with {100 * fit.r2:.0f} percent of the differences in log income. It can be a cause of income, and it can also be a result."
        still = "Which countries are rich with little research? Where do their ideas come from?"
    else:
        lesson = (f"With twice the research, growth is {abs(fit['research']):.1f} points {'higher' if fit['research'] > 0 else 'lower'}. " if clear else f"The slope is not clearly different from zero (t = {fit.t('research'):.1f}). ".replace("-", "−")) + f"Research goes with {100 * fit.r2:.0f} percent of the differences in growth. A country can also use the ideas of others."
        still = "Many countries with little research grew fast. How can they grow without their own ideas?"
    first = words("In ", mine[2], ", ", THE_NAME, " spent ", mine[0], " percent of GDP on research. ", *(("Its income is ", mine[1], " dollars for each person. ") if of == "income" else ("Its income per person ", moves_by(mine[1], unit=" percent a year"), ". ")), lesson)
    d.source = f"Research is the number of the last year with data, 2010 or later. Countries with fewer than 1 million people and Venezuela are left out. Data: {_data.RESEARCH}; {_data.PENN}"
    return d.finish("Research and income" if of == "income" else "Research and growth", d.story([], [], still, [], first), [], [], places=places, height=470)


# World population, Chapter 6 -----------------------------------------------------------------------------------


def _population_growth() -> pd.DataFrame:
    """The growth rate of world population between two estimates, and the population at the start."""
    t = _data.data("world population")
    old, new = t[t.year < 1960], t[(t.year >= 1960) & (t.year % 10 == 0) | (t.year == t.year.max())]
    t = pd.concat([old, new]).sort_values("year").reset_index(drop=True)
    years = t.year.diff().shift(-1)
    out = pd.DataFrame({"start": t.year, "end": t.year.shift(-1), "population": t.population, "growth": 100 * np.log(t.population.shift(-1) / t.population) / years}).dropna()
    return out.astype({"end": int})


def _when(year: int) -> str:
    return f"{-year:,} BCE" if year < 0 else str(year)


def world_population(until: int = 1960) -> Evidence:
    """World population and its growth in 12,000 years: did more people mean more ideas?

    pm.world_population()                             the growth rate against the number of people
    pm.world_population().plot("over time")           the population that the model predicts, beside the data
    pm.world_population(until=1900)                   fit the line of the model to other years
    pm.world_population().table()

    M. Kremer (1993) put two old thoughts together. More people have more ideas, and better technology feeds more people. So the growth rate of population rises with
    population itself. The data follow this rule for thousands of years. After about 1960 they break it: people with higher income have fewer children.

    until: the last year for the line of the model, from 1800 to 2020
    """
    t = _population_growth()
    until = _year("until", until, 1800, 2020)
    fitted = t[t.end <= until]
    slope = float((fitted.population * fitted.growth).sum() / (fitted.population**2).sum()) * 1000  # percent a year for each billion people, through the origin
    before = clean(float(f"{slope:.2g}"))

    def growth() -> Graph:
        return _population_line(t, before, until)

    def time() -> Graph:
        return _population_time(before, until)

    def table() -> Table:
        out = pd.DataFrame({"people (millions)": t.population.to_numpy(), "growth": t.growth.to_numpy()}, index=[f"{_when(a)} to {_when(b)}" for a, b in zip(t.start, t.end, strict=True)])
        out.index.name = "years"
        return Table("World population and its growth", out, f"The population at the start of each period, and its growth in percent a year. Data: {_data.POPULATION}", every=1)

    return Evidence({"growth": growth, "over time": time}, {"growth": table}, _data.data("world population"))


class _People:
    """The letters of the two graphs."""

    meaning = {"b": "rise of the growth rate for each billion people (points)", "P": "world population (millions)", "g": "growth rate of population (percent)"}


def _kremer(b: float):
    from pymacro103._model import Model

    class Kremer(Model):
        speak = "level"
        meaning = _People.meaning
        arguments = {"b": "slope"}
        reach = {"b": (0.0, 1.5)}
        positive = ("b",)

    return Kremer(f"b = {b!r}\nP = 170\ng = b P / 1000", "the world")


def _population_line(t: pd.DataFrame, b: float, until: int) -> Graph:
    from pymacro103._draw import Drawing

    d = Drawing(_kremer(b))
    d.shift = ["b"]
    high = 8600
    d.pair("", "g", "g", "P", (0, high), 2.6, ALONG, "the model", "%{x:.0f} million people<br>the model: %{y:.2f} percent a year", straight=True, even=True, rides=False)
    for rows, color in ((t[t.end <= until], BLUE), (t[t.end > until], SHIFT)):
        d.data.append({
            "type": "scatter", "mode": "markers+lines", "x": [_digits(v) for v in rows.population], "y": [round(float(v), 4) for v in rows.growth], "text": [f"{_when(a)} to {_when(z)}" for a, z in zip(rows.start, rows.end, strict=True)],
            "marker": {"color": color, "size": 9, "line": {"color": "white", "width": 1}}, "line": {"color": color, "width": 1, "dash": "dot"},
            "hovertemplate": "<b>%{text}</b><br>%{x:,.0f} million people<br>growth: %{y:.2f} percent a year<extra></extra>",
        })  # fmt: skip
    for year in (1800, 1900, 1950, 1960, 2000):
        one = t[t.start == year]
        if len(one):
            d.note(float(one.population.iloc[0]), float(one.growth.iloc[0]), str(year), QUIET, yanchor="bottom", yshift=6)
    d.legend = [{"mark": "point", "text": f"until {until}", "color": BLUE, "show": True}, {"mark": "point", "text": f"after {until}", "color": SHIFT, "show": bool((t.end > until).any())}, {"mark": "line", "text": "the model: growth rises with population", "color": ALONG, "show": True}]
    d.layout["xaxis"] = axis("World population at the start of a period (millions)", range=[0, high])
    d.layout["yaxis"] = axis("Growth of population (percent a year)", range=[-0.15, 2.6])
    d.layout["margin"] |= {"r": 24}
    last = t.iloc[-1]
    first = words("With one billion more people, the growth rate of the model is higher by ", d.now("b"), f" points. Until {until}, the data are near such a line, although people of different centuries never met. After 1960 they leave it: from {int(last.start)} to {int(last.end)}, population grew by {show(round(float(last.growth), 2))} percent a year, and with this line it would be ", calc("*", d.now("b"), round(float(last.population) / 1000, 3)), " percent.")
    d.source = f"Growth is the average between two estimates. The line of the start is the one of least squares through zero for the years until {until}. The old numbers are rough estimates, and other authors have other ones. The idea is from M. Kremer (1993), and his slope for the years until 1990 is about 0.5. Data: {_data.POPULATION}"
    return d.finish("More people, more ideas, more people", d.story([], [], "Move b. Can one line describe the years before 1960 and the years after it?", [], first), d.sliders(["b"]), [], "growth of population = b × population", height=450)


def _population_time(b: float, until: int) -> Graph:
    from pymacro103._draw import Drawing

    data = _data.data("world population")
    data = data[data.year >= 1]
    d = Drawing(_kremer(b))
    d.shift = ["b"]
    p0, years = float(data.population.iloc[0]), [int(y) for y in data.year]
    grid = sorted({*range(1, 1800, 40), *range(1800, 2024, 4)})

    def left(of) -> list:  # 1 / P falls by b / 100,000 each year, and at zero the model has no answer any more
        return [calc("-", 1 / p0, calc("*", of("b"), (y - 1) / 1e5)) for y in grid]

    def path(of) -> list:
        return [if_positive(calc("-", x, 1 / 20000), calc("/", 1, x), None) for x in left(of)]

    d.line(grid, path(d.start), QUIET, "", width=2, dash="dash")
    d.line(grid, path(d.now), ALONG, "%{x}<br>the model: %{y:,.0f} million people", width=3)
    d.line(years, [_digits(v) for v in data.population], BLUE, "%{x}<br>the data: %{y:,.0f} million people", width=3)
    d.legend = [{"mark": "line", "text": "the data", "color": BLUE, "show": True}, {"mark": "line", "text": "the model, from year 1 on", "color": ALONG, "show": True}, {"mark": "dash", "text": "the model with the first b", "color": QUIET, "show": True}]
    d.layout["xaxis"] = axis("Year", range=[0, 2030])
    d.layout["yaxis"] = axis("World population (millions)", range=[0, 9000])
    d.layout["margin"] |= {"r": 24}
    blow = calc("/", 1e5 / p0, d.now("b"))
    first = words(f"The model starts with the {show(p0)} million people of year 1. With b = ", d.now("b"), ", it says that population becomes infinite after ", calc("round", blow), " years. This cannot happen, so the model has to stop being true before that.")
    d.source = f"The model has one number, b, and no other information about 2,000 years. The value of the start comes from the growth rates until {until}. Data: {_data.POPULATION}"
    return d.finish("Two thousand years of population from one number", d.story([], [], "Move b until the model reaches 1 billion people in 1800. Where does it go after that?", [], first), d.sliders(["b"]), [], "growth of population = b × population, so population grows faster and faster", ratio="offer", height=450)


__all__ = ["convergence", "current_account", "income_since_1820", "long_run_growth", "research_spending", "world_population"]
