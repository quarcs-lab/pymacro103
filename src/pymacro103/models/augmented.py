"""The Solow model with human capital, Chapter 7: can investment, population growth, and schooling explain who is rich?

N. G. Mankiw, D. Romer, and D. N. Weil (1992) turned the steady state of the model of Solow into a regression across countries. This file does the same with open
data of today. The published estimates stand beside the new ones as numbers. Their table of countries is not here.
"""

from __future__ import annotations

import math
from functools import lru_cache

import numpy as np
import pandas as pd

from pymacro103 import _data
from pymacro103._evidence import Evidence
from pymacro103._facts import find, world
from pymacro103._live import NAME, THE_NAME, Graph, calc, if_positive, pick, words
from pymacro103._look import BLUE, INK, axis
from pymacro103._regression import Fit, least_squares, two_sided
from pymacro103._table import Table
from pymacro103.models.growthfacts import (
    FEW_TICKS,
    OIL,
    TICKS,
    _conditional_graph,
    _enough,
    _sample,
    _speed,
    _year,
    oil_producers,
)
from pymacro103.models.realdata import World, cloud, named_points

REPLACED = 5  # growth of technology plus depreciation in percent a year, the number of Mankiw, Romer, and Weil
SCHOOL_YEARS = ((1960, 1985), (1990, 2023))
KINDS = {"schooling": "secondary school", "index": "human capital"}
MRW = "N. G. Mankiw, D. Romer, and D. N. Weil (1992), Quarterly Journal of Economics 107(2), 98 countries, 1960 to 1985"
PUBLISHED = {  # their Tables I and II, the sample without oil producers, with the standard errors of the paper
    "MRW, Solow": ["1.42 (0.14)", "−1.97 (0.56)", "", "0.59", "98", "0.60", "", ""],
    "MRW, with human capital": ["0.69 (0.13)", "−1.73 (0.41)", "0.66 (0.07)", "0.78", "98", "0.31", "0.28", ""],
}
PUBLISHED_SPEED = [("0.09 (0.05)", "−0.36"), ("−0.14 (0.05)", "0.61"), ("−0.29 (0.06)", "1.42")]  # Tables III, IV, and V


class Shares(World):
    """The letters of the graph: two shares, or a share and the effect of the index."""

    meaning = World.meaning | {"β": "share of human capital in income", "φ": "effect of human capital: percent more income for 1 percent more human capital"}
    arguments = World.arguments | {"β": "share_of_human_capital", "φ": "effect"}
    reach = World.reach | {"α": (0.05, 0.6), "β": (0.0, 0.35), "φ": (0.0, 4.0)}
    parts = ("α",)
    limits = {"β": (0, 0.39, "α and β together have to stay below one.")}
    positive = ("α",)


@lru_cache
def _numbers(start: int, end: int, kind: str) -> pd.DataFrame:
    """One row for each country: income in the first and in the last year, and what the model says about its steady state."""
    t = world()
    t = t[(t.year >= start) & (t.year <= end)]
    income, people = (t.pivot(index="year", columns="country", values=c) for c in ("gdp_per_person", "population"))
    by = t.groupby("country")
    if kind == "schooling":
        s = _data._file("schooling.csv")
        human = s[(s.first_year == start) & (s.last_year == end)].set_index("country").schooling
        first = human
    else:
        human, first = by.human_capital.mean().where(by.human_capital.count() == end - start + 1), t[t.year == start].set_index("country").human_capital
    out = pd.DataFrame({
        "first_income": income.loc[start], "income": income.loc[end], "investment": by.investment_rate.mean().where(by.investment_rate.count() >= 0.9 * (end - start + 1)),
        "population_growth": 100 * np.log(people.loc[end] / people.loc[start]) / (end - start), "human_capital": human, "first_human_capital": first, "people": people.loc[end],
    })  # fmt: skip
    out = out[(out.people >= 1) & (out.investment > 0) & (out.human_capital > 0) & (out.population_growth > -REPLACED + 0.5)].dropna()
    return out[~out.index.isin([*oil_producers(), *_data.LEFT_OUT])]


def _error(fit: Fit, slope: np.ndarray) -> float:
    """The standard error of a number that is made of several slopes."""
    return math.sqrt(float(slope @ fit.covariance @ slope))


def _minus(x: float, digits: int = 2) -> str:
    return f"{x:.{digits}f}".replace("-", "−")


def _regressions(t: pd.DataFrame, kind: str) -> dict:
    """The model of Solow without and with human capital. The free regression has a slope for each cause, and the other one has the restriction of the model."""
    y, s, n, h = np.log(t.income), np.log(t.investment), np.log(t.population_growth + REPLACED), np.log(t.human_capital)
    share = kind == "schooling"  # a flow of new human capital, as investment. The index is a level.
    basic, more = least_squares(y, s=s, n=n), least_squares(y, s=s, n=n, h=h)
    tight, tight_more = least_squares(y, s=s - n), least_squares(y, s=s - n, h=h - n if share else h)
    a, b, c = tight["s"], tight_more["s"], tight_more["h"]
    whole = 1 + b + c if share else 1 + b
    found = {
        "Solow": (basic, a / (1 + a), _error(tight, np.array([0, 1 / (1 + a) ** 2])), None, None, two_sided((basic["s"] + basic["n"]) / _error(basic, np.array([0, 1, 1])), basic.free)),
        "with human capital": (
            more, b / whole, _error(tight_more, np.array([0, (1 + c) / whole**2, -b / whole**2] if share else [0, 1 / whole**2, 0])),
            c / whole if share else c, _error(tight_more, np.array([0, -c / whole**2, (1 + b) / whole**2])) if share else tight_more.error("h"),
            two_sided(sum(more[i] for i in ("s", "n", *("h" * share))) / _error(more, np.array([0, 1, 1, int(share)])), more.free),
        ),
    }  # fmt: skip
    return found


def _level_table(t: pd.DataFrame, kind: str, start: int, end: int) -> Table:
    school = "ln(school)" if kind == "schooling" else "ln(human capital)"
    last = "β, share of human capital" if kind == "schooling" else "φ, effect of human capital"
    rows = ["ln(investment)", "ln(n + g + δ)", school, "adjusted R²", "countries", "α, share of capital", last, "p value of the restriction"]
    out = {}
    for name, (fit, a, a_error, b, b_error, p) in _regressions(t, kind).items():
        out[name] = [f"{_minus(fit[i])} ({fit.error(i):.2f})" if i in fit.names else "" for i in ("s", "n", "h")] + [_minus(fit.adjusted), str(fit.count), f"{_minus(a)} ({a_error:.2f})", "" if b is None else f"{_minus(b)} ({b_error:.2f})", f"{p:.2f}"]
    table = pd.DataFrame(out | PUBLISHED, index=rows)
    table.index.name = "cause"
    if kind == "index":
        table.loc[[school, last], "MRW, with human capital"] = ""
    return Table(
        f"Income per person in {end} and its causes", table,
        f"The first four rows are regressions of ln(income), with robust standard errors in parentheses. g + δ is {REPLACED} percent. α and {last[0]} come from the regression with the restriction of the model, and a high p value says that the data accept this restriction. "
        + ("" if kind == "schooling" else "With the index, φ would be 1 if workers with more schooling were better only by what the index counts. The published numbers use school enrollment, so their part for human capital is left out here. ")
        + f"{OIL} Data: {_data.PENN}{'; ' + _data.SCHOOLING if kind == 'schooling' else ''}. MRW: {MRW}.",
    )  # fmt: skip


def _convergence_table(t: pd.DataFrame, kind: str, start: int, end: int) -> Table:
    years, growth, first = end - start, np.log(t.income / t.first_income), np.log(t.first_income)
    s, n, h = np.log(t.investment), np.log(t.population_growth + REPLACED), np.log(t.first_human_capital)
    rows = {}
    for (name, causes), (slope, speed) in zip({"nothing": {}, "investment and population growth": {"s": s, "n": n}, "these and human capital": {"s": s, "n": n, "h": h}}.items(), PUBLISHED_SPEED, strict=True):
        fit = least_squares(growth, first=first, **causes)
        left = 1 + fit["first"]
        rows[name] = [f"{_minus(fit['first'])} ({fit.error('first'):.2f})", _minus(-100 * math.log(left) / years) if left > 0 else "", _minus(fit.adjusted), str(fit.count), slope, speed]
    out = pd.DataFrame(rows, index=["ln(first income)", "speed", "adjusted R²", "countries", "MRW, ln(first income)", "MRW, speed"]).T
    out.index.name = "held constant"
    return Table(f"Growth from {start} to {end} and the first income", out, f"The regressions explain the change of ln(income) over all years together. speed: the percent of the gap to its own steady state that a country closes each year. Robust standard errors are in parentheses. {OIL} Data: {_data.PENN}{'; ' + _data.SCHOOLING if kind == 'schooling' else ''}. MRW: {MRW}, with the standard errors of the paper.")


def _level_graph(t: pd.DataFrame, kind: str, me: str, said: str, start: int, end: int) -> Graph:
    """The income that the model says beside the income in the data. The shares have sliders, and they begin at the estimates."""
    share, names = kind == "schooling", list(t.index)
    a, b = (round(max(low, min(high, v)), 2) for v, low, high in ((_regressions(t, kind)["with human capital"][1], 0.05, 0.6), (_regressions(t, kind)["with human capital"][3], 0, 0.35 if share else 4)))
    second = "β" if share else "φ"
    d, places = cloud(me, names, {"α": a, second: b}, None, Shares)
    n = np.log2(t.population_growth + REPLACED)
    y, u, w = np.log2(t.income), np.log2(t.investment) - n, np.log2(t.human_capital) - (n if share else 0)
    where = [d.table(i, [round(float(v), 4) for v in x - x.mean()]) for i, x in (("u", u), ("w", w))]
    middle, ys = round(float(y.mean()), 4), d.table("y", [round(float(v), 4) for v in y])
    spread = {i: round(float(np.cov(p, q)[0, 1] / y.var()), 5) for i, (p, q) in {"uu": (u, u), "ww": (w, w), "uw": (u, w), "yu": (y, u), "yw": (y, w)}.items()}
    weights = ("α / (1 − α − β)", "β / (1 − α − β)") if share else ("α / (1 − α)", "φ")

    def said_by(at) -> tuple[object, object]:
        p, q = (at(i) for i in weights)
        xs = calc("+", calc("+", calc("*", where[0], p), calc("*", where[1], q)), middle)
        miss = 1
        for i, by in (("uu", calc("*", p, p)), ("ww", calc("*", q, q)), ("uw", calc("*", 2, calc("*", p, q))), ("yu", calc("*", -2, p)), ("yw", calc("*", -2, q))):
            miss = calc("+", miss, calc("*", by, spread[i]))
        return xs, calc("round", calc("*", 100, calc("-", 1, miss)))

    (xs, explained), (old, was) = said_by(d.now), said_by(d.start)
    low, high = math.floor(float(y.min())) - 0.5, math.ceil(float(y.max())) + 0.3
    d.line([low, high], [low, high], INK, "", width=1.4, dash="dot")
    of = d.table("income", [round(float(v)) for v in t.income])
    mine = [pick(d.now("me"), i) for i in (of, xs, ys, old)]
    d.old_dot(mine[3], mine[2], (mine[1], mine[2]), BLUE, words("<b>", NAME, "</b> with the first numbers"))
    factor = calc("power", 2, calc("-", mine[2], mine[1]))
    named_points(d, xs, ys, names, of, f"income in {end}: %{{customdata:,}} dollars", words("<b>", NAME, f"</b><br>income in {end}: ", mine[0], " dollars<br>", factor, " times what the model says"))
    d.legend = [{"mark": "dots", "text": "the model is right", "color": INK, "show": True}, {"mark": "point", "text": THE_NAME, "color": BLUE, "show": True}]
    for one, title, ticks in (("xaxis", f"Income in {end} that the model says (dollars, ratio scale)", FEW_TICKS), ("yaxis", f"Income per person in {end} (dollars, ratio scale)", TICKS)):
        d.layout[one] = axis(title, range=[low, high], tickvals=[math.log2(v) for v in ticks], ticktext=[f"{v:,}" for v in ticks], zeroline=False)
    d.layout["margin"] |= {"r": 24}
    moved = calc("+", calc("size", calc("-", d.now("α"), d.start("α"))), calc("size", calc("-", d.now(second), d.start(second))))
    seen = if_positive(calc("+", explained, 0.5), words("explains ", explained, " percent of the differences in log income"), "misses by more than a model that gives every country the same income")
    before = if_positive(calc("-", moved, 1e-9), words(" With the first numbers, α = ", d.start("α"), f" and {second} = ", d.start(second), if_positive(calc("+", was, 0.5), words(", it was ", was, " percent."), ", it missed by even more.")), " These two numbers are the estimates.")
    first = words("With α = ", d.now("α"), f" and {second} = ", d.now(second), ", the model ", seen, ".", before, " The income of ", THE_NAME, " was ", factor, " times what the model says. The rest is productivity, and everything else that the model leaves out.")
    cause = "secondary school (percent of the people from 15 to 64 years)" if share else "the human capital index"
    d.source = f"Averages of {start} to {end}: investment, population growth, and {cause}. The level of technology is the same for all countries, so that the average country is on the line. {OIL} Rich countries can also invest and learn more because they are rich, so this is no proof of a cause. Data: {_data.PENN}{'; ' + _data.SCHOOLING if share else ''}"
    rule = "ln y = a + α/(1 − α − β) ln(s_k/(n + g + δ)) + β/(1 − α − β) ln(s_h/(n + g + δ))" if share else "ln y = a + α/(1 − α) ln(s_k/(n + g + δ)) + φ ln h"
    return d.finish(f"Can the Solow model with human capital explain who is rich? {len(names)} {'countries' if said in ('countries', 'your countries') else said}", d.story([], [], f"Set {second} to 0, and α to 1/3. How much can the model explain without human capital?", [], first), d.sliders(["α", second]), [], rule, places=places, height=510)


def augmented_solow(sample: str | list[str] = "all", start: int = 1990, end: int = 2023, human_capital: str = "schooling", country: str | None = None) -> Evidence:
    """The Solow model with human capital, tested across countries, Chapter 7.

    pm.augmented_solow()                                    the income of the model beside the income in the data. Move the two shares.
    pm.augmented_solow().table()                            the regressions, beside the published ones of Mankiw, Romer, and Weil (1992)
    pm.augmented_solow(start=1960, end=1985)                the years of the paper, with the data of today
    pm.augmented_solow("OECD", human_capital="index")       rich countries, with the human capital index of the Penn World Table
    pm.augmented_solow().plot("convergence")                do countries far below their own steady state grow faster?
    pm.augmented_solow().table("convergence")

    In the steady state, income depends on investment, on population growth, and on human capital:
    ln y = a + α/(1 − α − β) ln(s_k/(n + g + δ)) + β/(1 − α − β) ln(s_h/(n + g + δ)). Without human capital, the regression needs a share of capital
    of about 0.6. With it, the share is much closer to the one in the national accounts.

    sample: "all", a group such as "OECD" or "Sub-Saharan Africa", or a list of countries
    start, end: the first and the last year. With human_capital="schooling", they are 1960 and 1985, or 1990 and 2023.
    human_capital: "schooling", the part of the people of working age who are in secondary school, or "index", the human capital index
        of the Penn World Table. The index is a level, and not a rate of investment, so its equation has the number φ, and not β.
    country: the blue point. The list below the graph has all others.

    The graphs are "levels" and "convergence", and the tables have the same names.
    """
    if human_capital not in KINDS:
        raise ValueError(f'human_capital is "schooling" or "index", and not {human_capital!r}.')
    start, end = _year("start", start, 1950, 2013), _year("end", end, 1960, 2023)
    if end - start < 10:
        raise ValueError("The model is about the long run, so it needs at least 10 years between start and end.")
    if human_capital == "schooling" and (start, end) not in SCHOOL_YEARS:
        raise ValueError('The data on schooling have the years 1960 to 1985 and 1990 to 2023. For other years, write human_capital="index".')
    t = _numbers(start, end, human_capital)
    names, said = _sample(sample, list(t.index), world())
    _enough(names, 12)
    t = t.loc[names]
    me = find(country, world(), names, f" from {start} to {end}, or it is not in this sample") if country else next((i for i in ("South Korea", "Bolivia", "United States") if i in names), names[0])

    def convergence() -> Graph:
        wide = pd.DataFrame({start: t.first_income, end: t.income}).T
        causes = t[["investment", "population_growth"]].assign(human_capital=t.first_human_capital)
        school = "schooling" if human_capital == "schooling" else "human capital"
        when = f"and the same average part of the people in secondary school. Schooling: {_data.SCHOOLING}." if human_capital == "schooling" else f"and the same human capital in {start}."
        return _conditional_graph(wide, causes, _speed(wide, start, end, causes)[1], me, said, start, end, school, f"Similar countries have the same average investment rate and population growth from {start} to {end}, {when}")

    return Evidence(
        {"levels": lambda: _level_graph(t, human_capital, me, said, start, end), "convergence": convergence},
        {"levels": lambda: _level_table(t, human_capital, start, end), "convergence": lambda: _convergence_table(t, human_capital, start, end)},
        t.drop(columns=["people"]).reset_index(),
    )  # fmt: skip


__all__ = ["augmented_solow"]
