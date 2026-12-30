"""True data beside the Solow model: the numbers of a country, and the steady state of the model beside the income of all countries."""

from __future__ import annotations

import pandas as pd

from pymacro103._data import PENN, _file
from pymacro103._facts import Real, across, find, world
from pymacro103._live import NAME, THE_NAME, Graph, calc, if_positive, pick, words
from pymacro103._look import INK, axis
from pymacro103._say import tenth
from pymacro103._words import clean
from pymacro103.models.realdata import World, cloud, moves_by, named_points

DEPRECIATION = 0.05  # the capital of the data is estimated with this rate
FIRST, LAST = 1990, 2023
US = "United States"
LOW, HIGH = -6.5, 1.4  # the ends of a ratio scale from 1/90 to 2.6 times the United States
NARROW = -3.4  # the model itself predicts smaller differences


class Physical(World):
    """The world with one kind of capital. A share of 1 has no steady state, so the slider stops before it."""

    meaning = World.meaning | {"capital_share": "the part of income that goes to capital, α"}
    reach = World.reach | {"capital_share": (0.1, 0.75)}
    limits = World.limits | {"capital_share": (0.01, 0.9, "It is a fraction, so one third is 1/3.")}


class Human(World):
    """The same cloud with a second share."""

    arguments = World.arguments | {"human_capital_share": "human_capital_share"}
    meaning = World.meaning | {"capital_share": "share of physical capital", "human_capital_share": "share of human capital"}
    reach = World.reach | {"capital_share": (0.2, 0.45), "human_capital_share": (0.0, 0.45)}
    parts = (*World.parts, "human_capital_share")


def country_facts(real: Real, depreciation: float | None, saves: bool = True) -> tuple[dict, dict, dict[str, str]]:
    """The numbers of the model that the data set, notes on them, and the story of the others."""
    real.need("gdp_per_person", "capital_per_person", "population", *(["investment_rate"] if saves else []))
    measured = real.has("labor_share") and real.all.get("labor_share", pd.Series(dtype=float)).notna().any()
    labor = real.mean("labor_share", 0.01) if measured else None
    levels = real.values("gdp_per_person", "capital_per_person", least=2)
    first = int(levels.index[0])
    y, k = float(levels.gdp_per_person.iloc[0]) / 1000, float(levels.capital_per_person.iloc[0]) / 1000
    share = real.fact(1 - labor, f"1 minus {labor.what}", labor.years, "labor_share") if measured else 1 / 3
    facts = {
        "α": share,
        "s": real.mean("investment_rate", 0.01) if saves else None,
        "n": real.growth("population", 0.01),
        "δ": DEPRECIATION if depreciation is None else depreciation,
        "A": real.fact(y / k ** float(share), f"the productivity of {first}: with it, the model produces the GDP per person of {first}", [first], "gdp_per_person", "capital_per_person", *(["labor_share"] if measured else [])),
        "k": real.fact(k, f"the capital per person of {first}, in thousands of US dollars of 2021", [first], "capital_per_person"),
    }  # fmt: skip
    note = {"": f"GDP and capital per person are in thousands of US dollars of 2021. Year 0 is {first}."}
    if saves:
        note["s"] = "The saving rate is the investment rate of the data, because saving and investment are the same in this model."
    if abs(float(facts["δ"]) - DEPRECIATION) < 1e-12:
        note["δ"] = "The capital of the data is estimated with 5 percent depreciation."
    derived = {} if depreciation is not None else {"δ": "the rate with which the capital of the data is estimated"}
    if not measured:
        derived["α"] = "the usual value, because the data have no labor share of this country"
    return {i: v for i, v in facts.items() if v is not None}, note, derived


def incomes_graph(country: str, share: float, human: float | None = None) -> Graph:
    """Is the steady state of the model the income of the data? The model gets only investment and population growth, and the same productivity everywhere.

    With `human`, the share of human capital, the model also gets the part of the people of working age who are in secondary school."""
    table = world()
    me = find(country, table)
    t = across(table, FIRST, LAST, {"s": ("investment_rate", "mean"), "n": ("population", "growth"), "y": ("gdp_per_person", "last")}, keep=(me,))
    t = t[(t.s > 0) & (t.s <= 100) & (t.n > -3)]
    if human is not None:
        school = _file("schooling.csv")
        t["school"] = school[school.first_year == FIRST].set_index("country").schooling
        t = t.dropna()
    names = list(t.index)
    find(me, table, names, f" from {FIRST} to {LAST}")
    both = human is not None
    d, places = cloud(me, names, {"capital_share": share} | ({"human_capital_share": human} if both else {}), None, kind=Human if both else Physical)
    s, n, y = (d.table(i, [clean(float(f"{v:.5g}")) for v in col]) for i, col in (("s", t.s / 100), ("n", t.n / 100), ("y", t.y / t.y[US])))
    us = names.index(US)
    more = 0.02 + DEPRECIATION  # better technology and depreciation, the same everywhere
    ratio = calc("/", s, calc("+", n, more))
    far = lambda x: calc("-", calc("log2", x), calc("log2", pick(us, x)))  # noqa: E731
    left = d.now("1 − capital_share − human_capital_share") if both else d.now("1 − capital_share")
    logs = calc("/", calc("*", far(ratio), d.now("capital_share")), left)
    if both:
        logs = calc("+", logs, calc("/", calc("*", far(calc("/", d.table("school", [clean(float(f"{v:.5g}")) for v in t.school]), calc("+", n, more))), d.now("human_capital_share")), left))
    said = calc("power", 2, logs)
    ends = [LOW, HIGH + (0.6 if both else 0)]
    d.line(ends, ends, INK, "", width=1.3, dash="dot")
    d.note(-2.9, -2.9, "the model and the data agree", INK, xanchor="left", yanchor="top", xshift=8, yshift=-4)
    mine = [pick(d.now("me"), i) for i in (said, y, s, n)]
    named_points(
        d, logs, calc("log2", y), names, said, "the model: %{customdata:.2f} times the United States",
        words("<b>", NAME, "</b><br>the model: ", mine[0], " times the United States<br>the data: ", mine[1], " times the United States<br>investment: ", tenth(calc("*", mine[2], 100)), " percent of GDP<br>population growth: ", tenth(calc("*", mine[3], 100)), " percent a year"),
    )  # fmt: skip
    labels = ["1/64", "1/32", "1/16", "1/8", "1/4", "1/2", "1", "2"]
    for one, title in (("xaxis", "Output per person in the model (United States = 1, ratio scale)"), ("yaxis", f"GDP per person in {LAST} (United States = 1, ratio scale)")):
        d.layout[one] = axis(title, range=[(LOW + 1 if both else NARROW) if one == "xaxis" else LOW, HIGH + (0.6 if both else 0)], tickvals=[-6, -5, -4, -3, -2, -1, 0, 1], ticktext=labels, zeroline=False)
    d.layout["margin"] |= {"r": 24}
    gap = calc("/", mine[1], mine[0])
    here = calc("-", 0.5, calc("size", calc("-", d.now("me"), us)))
    first = words(
        f"From {FIRST} to {LAST}, ", THE_NAME, " invested ", tenth(calc("*", mine[2], 100)), " percent of its GDP, and its population ", moves_by(calc("*", mine[3], 100), unit=" percent a year"), ". ",
        if_positive(here, "Every other country is compared with this one.", words(
            "In the steady state, the model predicts ", mine[0], " times the output per person of the United States. In the data, it is ", mine[1], " times. ",
            if_positive(calc("-", 0.05, calc("size", calc("-", gap, 1))), "The two are close.", words("The rest is a factor of ", gap, ", which the model can only explain with another productivity.")))),
    )  # fmt: skip
    d.source = f"Investment is the average of {FIRST} to {LAST}, and population growth the average rate between the two years. g + δ is 7 percent everywhere. Countries with at least 1 million people and complete data. Data: {PENN}"
    if both:
        d.source = f"Schooling is the part of the people of working age who are in secondary school. {d.source}, and World Bank, World Development Indicators"
    return d.finish(
        f"Does human capital explain income? {len(names)} countries" if both else f"Is the Solow model right about income? {len(names)} countries",
        d.story([], [], "Move the share of human capital to zero, and back to 1/3. When are the points closer to the dotted line?" if both else "Move the capital share to 2/3. Does the model come closer to the data? Chapters 5 and 7 ask if human capital is the reason.", [], first),
        d.sliders(["capital_share", "human_capital_share"] if both else ["capital_share"]), [], "the model with the same productivity everywhere, and with investment, schooling, and population growth of each country" if both else "the model with the same productivity everywhere: y* / y*<sub>US</sub> = [ s / (n + g + δ) ]<sup>α/(1 − α)</sup> / [ s<sub>US</sub> / (n<sub>US</sub> + g + δ) ]<sup>α/(1 − α)</sup>", places=places, height=490,
    )  # fmt: skip
