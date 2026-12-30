"""True data beside the Ramsey model: the numbers of a country, its income over the years, and the Euler equation."""

from __future__ import annotations

import numpy as np
import pandas as pd

from pymacro103 import _data
from pymacro103._draw import Drawing
from pymacro103._facts import Real
from pymacro103._live import THE_NAME, Graph, calc, if_positive, level, words
from pymacro103._look import ALONG, BLUE, GRAY, INK, axis
from pymacro103._model import Model
from pymacro103._say import several
from pymacro103._words import clean, the

DEPRECIATION = 0.05  # the capital of the data is estimated with this rate
COLUMNS = ("gdp_per_person", "capital_per_person", "labor_share", "population")


def facts_of(real: Real, depreciation: float | None, discount: float) -> tuple[dict, object, dict[str, str]]:
    """The numbers of the model that the data set, a note on them, and the story of the others."""
    real.need(*(c for c in COLUMNS if c != "labor_share"))
    measured = real.has("labor_share") and real.all.get("labor_share", pd.Series(dtype=float)).notna().any()
    labor, people = real.mean("labor_share", 0.01) if measured else None, real.growth("population", 0.01)
    levels = real.values("gdp_per_person", "capital_per_person", least=2)
    first = int(levels.index[0])
    y, k = float(levels.gdp_per_person.iloc[0]) / 1000, float(levels.capital_per_person.iloc[0]) / 1000
    share = real.fact(1 - labor, f"1 minus {labor.what}", labor.years, "labor_share") if measured else 1 / 3
    capital = real.fact(k, f"the capital per person of {first}, in thousands of US dollars of 2021", [first], "capital_per_person")
    technology = real.fact(y / k ** float(share), f"the productivity of {first}: with it, the model produces the GDP per person of {first}", [first], "gdp_per_person", "capital_per_person", *(["labor_share"] if measured else []))
    if not people < discount:
        raise ValueError(
            f"The population of {the(real.country)} grew by {100 * people:.3g} percent a year in these years, and the discount rate of {100 * discount:.3g} percent has to be higher. "
            f"Without it, the utility of all future people together has no end. Choose a higher one, such as discount_rate={round(float(people) + 0.02, 2)}, or other years with start= and end=."
        )
    wear = DEPRECIATION if depreciation is None else depreciation
    note = {"": f"GDP and capital per person are in thousands of US dollars of 2021. Year 0 is {first}.", "δ": "The capital of the data is estimated with 5 percent depreciation."}
    if abs(float(wear) - DEPRECIATION) > 1e-12:
        note.pop("δ")
    derived = {} if depreciation is not None else {"δ": "the rate with which the capital of the data is estimated"}
    if not measured:
        derived["capital_share"] = "the usual value, because the data have no labor share of this country"
    return {"capital_share": share, "n": people, "A": technology, "k": capital, "δ": wear}, note, derived


def data_path_graph(model) -> Graph:
    """The income that the model predicts from the first year on, beside the income of the data."""
    real = model.true.real
    t = real.values("gdp_per_person", least=2).gdp_per_person / 1000
    first = int(real.values("gdp_per_person", "capital_per_person", least=2).index[0])
    t = t[t.index >= first]
    last = int(t.index[-1])
    years = last - first
    d = model._drawn()
    letters = model._letters_of(d, "c", "y")
    d.shift, d.timed = [*letters, "equation"], True
    actual = [clean(float(f"{v:.5g}")) for v in t]
    when_ = [int(i) for i in t.index]
    x = list(range(first, last + 1))
    hover = "%{x}<br>the model: %{y:.3~g} thousand dollars"
    before, now = d.years(years, "y", start=True), d.years(years, "y")
    d.old(x, before, now, ALONG, hover)
    d.line(when_, actual, INK, "%{x}<br>the data: %{y:.3~g} thousand dollars", width=2.8)
    d.line(x, now, ALONG, hover, width=3.2)
    top = level(1.15 * max(max(actual), d.value_of(calc("max", before))), calc("*", calc("max", now), 1.05))
    d.layout["xaxis"] = axis("Year", range=[first, last])
    d.layout["yaxis"] = axis("Output per person (thousand US dollars)", range=[0, top])
    d.layout["margin"] |= {"r": 24}
    d.legend = [
        {"mark": "line", "text": "GDP per person in the data", "color": INK, "show": True}, {"mark": "line", "text": "the model", "color": ALONG, "show": True},
        {"mark": "dash", "text": "the model without the change", "color": ALONG, "traces": [0]},
    ]
    end, said = actual[-1], d.now("y", year=years)
    part = calc("/", end, said)
    # the yearly rate at which productivity has to grow to close the gap, when capital keeps its place relative to output
    first_words = words(
        "In ", str(first), ", the model starts with the capital and the output of ", THE_NAME, ". In ", str(last), ", it predicts ", said, " thousand dollars for each person, and the data say ", clean(float(f"{end:.3g}")), ". ",
        if_positive(
            calc("-", part, 1.05), "The model leaves something out: better technology. In the model, A is the same number in every year, so growth ends when capital is near its steady state.",
            if_positive(calc("-", 0.95, part), "The country grew less than the model says. What could have gone wrong? Lost productivity, crises, and high risk for investors are not in this model.", "The two are close."),
        ),
    )  # fmt: skip
    made = d.finish(
        words("The model and the data: ", d.place()),
        d.story([], letters, "Which part of the growth of this country comes from more capital? Move ρ and A.", [], first_words, []),
        d.sliders(letters), [], "output per person of the model, beside GDP per person", height=430,
    )  # fmt: skip
    return model._ended(made)


# The Euler equation in the data ---------------------------------------------------------------------------


class Euler(Model):
    """The points of the data, and the line of the Euler equation. σ and ρ are the sliders."""

    speak = "level"
    meaning = {"σ": "intertemporal elasticity", "ρ": "discount rate (percent)", "g": "growth of consumption (percent)"}
    arguments = {"σ": "intertemporal_elasticity", "ρ": "discount_rate"}
    reach = {"σ": (0.0, 2.0), "ρ": (-6.0, 6.0)}
    positive = ("σ",)


def _years(start: int | None, end: int | None, average: int) -> pd.DataFrame:
    """Consumption growth and the real interest rate, in averages over some years without an overlap."""
    t = _data._united_states()
    every = t.groupby("year")[["consumption_per_person", "consumption_prices", "treasury_bill_rate"]].agg(["mean", "count"])
    mean = every.xs("mean", axis=1, level=1)[every[("treasury_bill_rate", "count")] == 4]  # only years with four quarters
    growth = 100 * (mean.shift(-1) / mean - 1)
    yearly = pd.DataFrame({
        "consumption_growth": growth.consumption_per_person,
        "real_interest_rate": 100 * ((1 + mean.treasury_bill_rate / 100) / (1 + growth.consumption_prices / 100) - 1),
    }).dropna()  # fmt: skip
    low, high = int(yearly.index[0]), int(yearly.index[-1])
    for name, year in (("start", start), ("end", end)):
        if year is not None and (isinstance(year, bool) or not isinstance(year, (int, np.integer)) or not low <= year <= high):
            raise ValueError(f"{name} is a year from {low} to {high}, such as {name}=1980, and not {year!r}.")
    if isinstance(average, bool) or not isinstance(average, (int, np.integer)) or not 1 <= average <= 15:
        raise ValueError(f"average is a whole number of years from 1 to 15, such as average=5, and not {average!r}.")
    yearly = yearly.loc[low if start is None else start : high if end is None else end]
    if len(yearly) < 5 * average:
        raise ValueError(f"The graph needs at least 5 points. With average={average}, choose at least {5 * average} years between start and end, or a smaller average.")
    if average > 1:
        extra = len(yearly) % average  # the last group is complete, so the first years can be left out
        yearly = yearly.iloc[extra:]
        group = np.arange(len(yearly)) // average
        names = [f"{yearly.index[i * average]}–{yearly.index[(i + 1) * average - 1]}" for i in range(len(yearly) // average)]
        yearly = yearly.groupby(group).mean().set_axis(names)
    else:
        yearly.index = [str(i) for i in yearly.index]
    return yearly.round(3)


def consumption_growth_and_interest_rate(start: int | None = None, end: int | None = None, average: int = 1, *, intertemporal_elasticity: float | None = None, discount_rate: float | None = None) -> Graph:
    """Does consumption grow faster when the interest rate is high? The Euler equation in the data of the United States.

    pm.consumption_growth_and_interest_rate()                       one point for each year since 1947
    pm.consumption_growth_and_interest_rate(start=1980)             only the years since 1980
    pm.consumption_growth_and_interest_rate(average=5)              averages over five years, for the longer run
    pm.consumption_growth_and_interest_rate(intertemporal_elasticity=0.5, discount_rate=1)

    The Euler equation says ċ/c = σ (r − ρ). So the points should lie on a line with the slope σ that crosses zero at r = ρ. Without
    your own numbers, σ is 1, and ρ is the one with which the line runs through the average of all points. The dotted line is the one of
    least squares. It describes the data. It is no good estimate of σ, because the interest rate and consumption react to the same news.

    start, end: the first and the last year
    average: the number of years behind each point
    intertemporal_elasticity, discount_rate: σ, and ρ in percent, for your own line
    """
    t = _years(start, end, average)
    x, y = t.real_interest_rate.to_numpy(), t.consumption_growth.to_numpy()
    slope = float(np.cov(x, y, bias=True)[0, 1] / np.var(x))
    sigma = 1.0 if intertemporal_elasticity is None else float(intertemporal_elasticity)
    rho = clean(round(float(x.mean() - y.mean() / sigma) if sigma else 0.0, 1)) if discount_rate is None else float(discount_rate)
    if not 0 < sigma <= 20:
        raise ValueError(f"intertemporal_elasticity is above zero, such as 0.5, and not {intertemporal_elasticity!r}.")
    if discount_rate is not None and not -50 <= rho <= 50:
        raise ValueError(f"discount_rate is in percent here, such as 2 for 2 percent, and not {discount_rate!r}.")
    model = Euler(f"σ = {sigma}\nρ = {rho}\nr = 1\ng = σ (r − ρ)", "the United States")
    d = Drawing(model)
    d.shift = ["σ", "ρ"]
    low, high = float(np.floor(x.min() - 0.5)), float(np.ceil(x.max() + 0.5))
    xs, ys = d.table("rates", [clean(float(v)) for v in x]), d.table("growth", [clean(float(v)) for v in y])
    d.data.append({
        "type": "scatter", "mode": "markers", "x": xs, "y": ys, "text": list(t.index),
        "marker": {"color": BLUE, "size": 9, "opacity": 0.7, "line": {"color": "white", "width": 1}},
        "hovertemplate": "<b>%{text}</b><br>real interest rate: %{x:.1f} percent<br>growth of consumption: %{y:.1f} percent<extra></extra>",
    })  # fmt: skip
    bottom, top = float(np.floor(min(y.min(), 0) - 0.5)), float(np.ceil(y.max() + 0.5))
    d.line([low, high], [clean(float(y.mean() + slope * (v - x.mean()))) for v in (low, high)], INK, f"least squares: slope {slope:.2f}", width=1.6, dash="dot")
    d.pair("", "g", "g", "r", (low, high), top, ALONG, "the Euler equation", "r = %{x:.3~g}<br>ċ/c = %{y:.3~g}", straight=True, even=True, rides=False)
    d.line([low, high], [0, 0], GRAY, width=1.2)
    d.layout["xaxis"] = axis("Real interest rate (percent)", range=[low, high], zeroline=True)
    d.layout["yaxis"] = axis("Growth of consumption per person (percent)", range=[bottom, top], zeroline=True)
    d.layout["margin"] |= {"r": 24}
    error = calc("-", calc("*", d.now("σ"), calc("-", xs, d.now("ρ"))), ys)
    far = calc("root", calc("/", calc("sum", _squares(error)), len(x)))
    what = "year" if average == 1 else f"period of {average} years"
    r2 = float(np.corrcoef(x, y)[0, 1]) ** 2
    first = words(
        "With σ = ", d.now("σ"), ", the Euler equation says: when the interest rate is 1 point higher, consumption grows faster by ", several(d.now("σ"), "point"), ". In the data, it grows ",
        f"by {abs(slope):.2f} points {'more' if slope >= 0 else 'less'}, and the interest rate explains {100 * r2:.0f} percent of the differences between the points. ",
        "The points lie ", calc("/", calc("round", calc("*", far, 10)), 10), " points away from the line of the model in a usual case.",
        if_positive(d.now("ρ"), "", " The discount rate of this line is below zero, which is a known puzzle."),
    )  # fmt: skip
    d.legend = [{"mark": "line", "text": "the Euler equation", "color": ALONG, "show": True}, {"mark": "dots", "text": "least squares, a description of the data", "color": INK, "show": True}]
    d.source = (
        f"Each point is one {what}. Growth and inflation compare the average of a year with the one of the next year, and the interest rate is the one of Treasury bills with 3 months, "
        f"without the inflation of consumption prices. Data: {_data.UNITED_STATES}"
    )
    return d.finish(
        "Consumption growth and the real interest rate in the United States",
        d.story([], [], "Move σ and ρ. Can one line come close to all points?", [], first), d.sliders(["σ", "ρ"]), [],
        "the Euler equation in the data: ċ/c = σ (r − ρ)", height=460,
    )  # fmt: skip


def _squares(x: dict) -> dict:
    return calc("*", x, x)
