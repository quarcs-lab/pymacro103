"""Growth in true data: every number against another calculation, against the source, or against a published value."""

import inspect
import math
import re
from importlib.resources import files

import numpy as np
import pandas as pd
import pytest
from economies import ONLINE

import pymacro103 as pm
from pymacro103._groups import members
from pymacro103._regression import critical, least_squares, two_sided, two_stages
from pymacro103.models import accounts, augmented, growthfacts, institutions

NEW = ("income_since_1820", "long_run_growth", "convergence", "current_account", "research_spending", "world_population", "growth_accounting", "development_accounting", "augmented_solow", "institutions_and_income")
draws = np.random.default_rng(103)
X, W, Z = draws.normal(size=(3, 50))
CAUSE = 0.6 * Z + 0.5 * W + draws.normal(size=50)
Y = 1 + 2 * CAUSE - W + draws.normal(size=50) * (1 + abs(X))
needs_ajr = pytest.mark.skipif(not ONLINE, reason="needs PYMACRO103_DATA, a copy of the public data folder, because the data have no clear license")


def rows(country: str) -> pd.DataFrame:
    t = pm.data("countries")
    return t[t.country == country].set_index("year")


# The regressions ----------------------------------------------------------------------------------------------


def test_the_regressions_agree_with_statsmodels():
    sm = pytest.importorskip("statsmodels.api")
    gmm = pytest.importorskip("statsmodels.sandbox.regression.gmm")
    mine = least_squares(Y, cause=CAUSE, w=W)
    exogenous = sm.add_constant(np.column_stack([CAUSE, W]))
    theirs = sm.OLS(Y, exogenous).fit()
    robust = sm.OLS(Y, exogenous).fit(cov_type="HC1", use_t=True)
    assert np.allclose(mine.slopes, theirs.params) and np.allclose([mine.error(i, plain=True) for i in mine.names], theirs.bse)
    assert np.allclose([mine.error(i) for i in mine.names], robust.bse) and np.allclose([mine.p(i) for i in mine.names], robust.pvalues)
    assert mine.r2 == pytest.approx(theirs.rsquared) and mine.adjusted == pytest.approx(theirs.rsquared_adj)
    iv = gmm.IV2SLS(Y, exogenous, sm.add_constant(np.column_stack([Z, W]))).fit()
    ours = two_stages(Y, ("cause", CAUSE), Z, w=W)
    assert np.allclose(ours.slopes, iv.params) and np.allclose([ours.error(i, plain=True) for i in ours.names], iv.bse)


def test_the_regressions_agree_with_the_formulas():
    fit = least_squares(Y, cause=CAUSE)
    assert fit["cause"] == pytest.approx(np.cov(CAUSE, Y)[0, 1] / np.var(CAUSE, ddof=1))
    assert two_stages(Y, ("cause", CAUSE), Z)["cause"] == pytest.approx(np.cov(Z, Y)[0, 1] / np.cov(Z, CAUSE)[0, 1])
    stats = pytest.importorskip("scipy.stats")
    for t, free in ((0.3, 5), (2.1, 60), (-3.4, 61), (8, 120)):
        assert two_sided(t, free) == pytest.approx(2 * stats.t.sf(abs(t), free), abs=1e-12)
        assert critical(free) == pytest.approx(stats.t.ppf(0.975, free))


# Accounting ---------------------------------------------------------------------------------------------------


def test_growth_accounting_of_a_country():
    t = rows("South Korea").loc[1970:2000]
    rates = 100 * t[["real_gdp", "real_capital", "workers"]].pct_change().loc[1971:]
    m = pm.growth_accounting(country="South Korea", start=1971, end=2000, capital_share=0.4)
    y, k, n = rates.mean()
    assert [m[i] for i in ("g_Y", "g_K", "g_L")] == pytest.approx([y, k, n], abs=6e-3)
    assert m["g_A"] == pytest.approx(y - 0.4 * k - 0.6 * n, abs=1e-2)
    assert m["from capital"] + m["from labor"] + m["g_A"] == pytest.approx(m["g_Y"])


def test_more_schooling_leaves_less_for_productivity():
    a, b = (pm.growth_accounting(country="South Korea", labor_input=i)["g_A"] for i in ("workers", "human capital"))
    c, d = (pm.growth_accounting(country="South Korea", labor_input=i)["g_L"] for i in ("hours", "human capital"))
    assert b != a and d > c


def test_development_accounting_multiplies_to_the_gap():
    for other in ("United States", "Chile", "Switzerland"):
        m = pm.development_accounting(country="Bolivia", compared_with=other)
        assert m["from capital"] * m["h"] * m["A"] == pytest.approx(m["y"])
        assert m["share_K"] + m["share_h"] + m["share_A"] == pytest.approx(100)
        assert m["from capital"] == pytest.approx(m["KY"] ** 0.5)
    here, there = (pm.development_accounting(country=a, compared_with=b, year=2000)["A"] for a, b in (("Bolivia", "Chile"), ("Chile", "Bolivia")))
    assert here * there == pytest.approx(1, rel=2e-3)


def test_the_example_of_hall_and_jones():
    """Their five richest and five poorest countries: 1.8 from capital, 2.2 from human capital, and 8.3 from productivity make about 32."""
    m = pm.development_accounting(output_per_worker=31.7, capital_output_ratio=1.8**2, human_capital=2.2)
    assert m["from capital"] == pytest.approx(1.8) and m["A"] == pytest.approx(8.0, abs=0.05)


def test_the_world_graph_has_the_same_numbers_as_the_model():
    m = pm.development_accounting(country="Bolivia", compared_with="Chile")
    text = m.plot("data").text
    assert f"output per worker of Bolivia was {m['y']:.3g} times" in text and f"productivity a factor of {m['A']:.3g}" in text
    t = accounts.relative_to("Chile", 2023).drop(index="Chile")
    a = np.log(t.y) - 0.5 * np.log(t.KY) - np.log(t.h)
    share = np.cov(a, np.log(t.y))[0, 1] / np.var(np.log(t.y), ddof=1)
    assert f"goes with {round(100 * share)} percent" in text


# The Solow model with human capital ------------------------------------------------------------------------------


@pytest.mark.parametrize(("start", "end", "kind"), [(1990, 2023, "schooling"), (1960, 1985, "schooling"), (1970, 2010, "index")])
def test_the_shares_are_the_ones_of_the_restricted_model(start, end, kind):
    """The shares minimize the squared misses of the model itself, so no other pair near them does better."""
    t = augmented._numbers(start, end, kind)
    found = augmented._regressions(t, kind)["with human capital"]
    a, b = found[1], found[3]
    y, n = np.log(t.income), np.log(t.population_growth + 5)
    s, h = np.log(t.investment) - n, np.log(t.human_capital) - (n if kind == "schooling" else 0)

    def misses(a: float, b: float) -> float:
        left = y - (a * s + b * h) / (1 - a - b) if kind == "schooling" else y - a / (1 - a) * s - b * h
        return float(((left - left.mean()) ** 2).sum())

    assert all(misses(a, b) <= misses(a + p, b + q) for p in (-0.01, 0, 0.01) for q in (-0.01, 0, 0.01))


def test_human_capital_brings_the_share_of_capital_down():
    found = augmented._regressions(augmented._numbers(1990, 2023, "schooling"), "schooling")
    assert found["Solow"][1] > 0.55 and found["with human capital"][1] < 0.5
    assert found["with human capital"][0].adjusted > found["Solow"][0].adjusted


def test_the_graph_explains_what_the_regression_explains():
    t = augmented._numbers(1990, 2023, "schooling")
    graph = pm.augmented_solow().plot()
    now = graph._state.now
    n = np.log(t.population_growth + 5)
    a, b = now["α"], now["β"]
    says = (a * (np.log(t.investment) - n) + b * (np.log(t.human_capital) - n)) / (1 - a - b)
    left = np.log(t.income) - says
    assert f"explains {round(100 * (1 - left.var() / np.log(t.income).var()))} percent" in graph.text


# Facts of growth ---------------------------------------------------------------------------------------------------


def test_income_since_1820_has_the_published_numbers():
    """The Maddison Project Database 2023 in dollars of 2011: the United States 2,674 in 1820, and South Korea 41,320 in 2022 (within its rounding)."""
    t = pm.data("maddison").set_index(["country", "year"]).gdp_per_person
    assert t["United States", 1820] == pytest.approx(2674, rel=2e-3) and t["United States", 2022] == pytest.approx(58487, rel=2e-3)
    table = pm.income_since_1820(["United States"]).table().data
    assert table.growth.iloc[0] == pytest.approx(100 * ((t["United States", 2022] / t["United States", 1820]) ** (1 / 202) - 1))


def test_convergence_is_a_regression():
    t = pm.data("countries").pivot(index="country", columns="year", values="gdp_per_person")
    wide = growthfacts._income_table(1970, 2023)
    chosen = [i for i in wide if i in set(members("OECD")[0])]
    growth, first = np.log(t.loc[chosen, 2023] / t.loc[chosen, 1970]) / 53, np.log(t.loc[chosen, 1970])
    slope = np.polyfit(first, growth, 1)[0]
    row = pm.convergence("OECD", start=1970).table().data.iloc[0]
    assert row["slope"] == pytest.approx(100 * slope) and row["speed"] == pytest.approx(-100 * math.log(1 + 53 * slope) / 53)


def test_conditional_convergence_has_the_slope_of_the_whole_regression():
    """The line through what is left of both variables has the slope of the regression with all causes (Frisch, Waugh, and Lovell)."""
    graph = pm.convergence(conditional=True)
    d = graph._state.tables
    slope = np.polyfit(d["x"], d["y"], 1)[0] / math.log(2)
    assert slope == pytest.approx(graph.table().data["slope"].iloc[0], rel=2e-3)
    assert 1.5 < graph.table().data["speed"].iloc[0] < 3  # close to the 2 percent of the literature


def test_the_current_account_is_saving_minus_investment():
    t = pm.data("current account")
    assert np.allclose(t.saving - t.investment, t.current_account, atol=2e-3)
    assert t[(t.country == "Norway") & (t.year == 2023)].current_account.iloc[0] > 10


def test_the_numbers_on_research():
    t = pm.data("research spending")
    assert t.research_spending.between(0.005, 7).all()  # no broken number of the World Bank is left
    us = t[t.country == "United States"].set_index("year").research_spending
    assert us.index[0] == 1996 and us.iloc[-1] > us.iloc[0] and us.iloc[-1] == pytest.approx(3.4, abs=0.2)


def test_world_population_follows_kremer():
    """M. Kremer (1993) finds a growth rate that rises by about 0.52 points for each billion people, until 1960."""
    t = growthfacts._population_growth()
    old = t[t.end <= 1960]
    slope = 1000 * (old.population * old.growth).sum() / (old.population**2).sum()
    assert slope == pytest.approx(0.52, abs=0.03)
    assert f"b = {slope:.2g}" in pm.world_population().plot("over time").text


# Institutions -------------------------------------------------------------------------------------------------------


@needs_ajr
def test_the_published_estimates_of_acemoglu_johnson_and_robinson():
    ols, first, reduced, iv = institutions._four(institutions._choose("all", ()), [])
    assert (round(ols["institutions"], 2), round(first["mortality"], 2), round(iv["institutions"], 2), iv.count) == (0.52, -0.61, 0.94, 64)
    assert (round(ols.error("institutions", True), 2), round(first.error("mortality", True), 2), round(iv.error("institutions", True), 2)) == (0.06, 0.13, 0.16)
    assert iv["institutions"] == pytest.approx(reduced["mortality"] / first["mortality"])
    table = pm.institutions_and_income().table().data
    assert (table["errors of the paper"][table.published != ""] == table.published[table.published != ""]).all()


@needs_ajr
def test_the_line_of_the_exclusion_graph_agrees_with_a_regression():
    t = institutions._choose("without neo-europes", ("latitude",))
    others = {"lat_abst": t.lat_abst}
    moved = two_stages(t.logpgp95 + 0.2 * t.logem4, ("institutions", t.avexpr), t.logem4, **others)["institutions"]
    _, first, reduced, _ = institutions._four(t, ["lat_abst"])
    assert moved == pytest.approx((reduced["mortality"] + 0.2) / first["mortality"])


def test_a_class_without_internet_gets_a_clear_message(monkeypatch, tmp_path):
    institutions._colonies.cache_clear()
    monkeypatch.setenv("PYMACRO103_DATA", tmp_path.as_uri())
    with pytest.raises(ConnectionError, match="license is not clear"):
        pm.institutions_and_income()
    monkeypatch.undo()
    institutions._colonies.cache_clear()


def test_the_library_has_no_copy_of_data_without_a_license():
    names = [p.name for p in (files("pymacro103") / "datasets").iterdir()]
    assert "penn.csv" in names and not [n for n in names if re.search("ajr|mrw", n)]


# Messages and help -----------------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("call", "words"),
    [
        ('pm.income_since_1820("Atlantis")', "Atlantis"), ("pm.income_since_1820(start=2012, end=2020)", "10 years"), ("pm.long_run_growth(periods=(1870,))", "periods"),
        ('pm.convergence("Mars")', "no group"), ("pm.convergence(start=2015)", "start"), ('pm.research_spending().plot("time")', "over time"), ("pm.world_population(until=1700)", "until"),
        ('pm.augmented_solow(human_capital="books")', "schooling"), ("pm.augmented_solow(start=1970)", "index"), ('pm.development_accounting(country="Japan", compared_with="Japan")', "Japan"),
        ("pm.development_accounting(output_per_worker=1)", "no gap"), ('pm.growth_accounting(country="Bolivia", capital_growth=3)', "change"), ("pm.growth_accounting(start=1990)", "country"),
        ('pm.growth_accounting(country="Bolivia", labor_input="days")', "hours"), ('pm.institutions_and_income("Asia")', "without Africa"),
    ],
)  # fmt: skip
def test_mistakes_get_a_clear_message(call, words):
    with pytest.raises((ValueError, TypeError), match=re.escape(words)):
        eval(call)  # noqa: S307


@pytest.mark.parametrize("name", NEW)
def test_the_help_names_every_argument(name):
    f = getattr(pm, name)
    for i in inspect.signature(f).parameters:
        assert re.search(rf"(?m)^\s*(\w+, )*{i}(, \w+)*:", f.__doc__), (name, i)
    assert not re.search(r"—|\w'(s|t|re|ll)\b", f.__doc__), name


@pytest.mark.parametrize("name", [i for i in NEW if i != "institutions_and_income" or ONLINE])
def test_the_examples_of_the_help_run(name):
    lines = [re.split(r"\s{2,}", i.strip())[0] for i in getattr(pm, name).__doc__.splitlines() if i.strip().startswith("pm.")]
    assert lines
    for line in lines:
        if "…" not in line:
            eval(line)  # noqa: S307


@pytest.mark.parametrize("name", [i for i in NEW if "accounting" not in i and i != "institutions_and_income"])
def test_every_graph_has_a_table_and_a_source(name):
    made = getattr(pm, name)()
    assert made.graphs and made.tables and len(made.data) > 20
    for g in made.graphs:
        text = made.plot(g).text + made.plot(g)._picture.source
        assert "Data: " in text and not re.search(r"—|\w'(s|t|re|ll)\b", text), g
    for t in made.tables:
        assert "Data: " in made.table(t).text and len(made.table(t).data)
