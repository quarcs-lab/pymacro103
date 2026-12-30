"""The models of Chapters 2, 4, 5, and 6 against calculations that do not use the library: formulas, SciPy, and budgets added up by hand."""

import contextlib
import inspect
import io
import re
import textwrap

import numpy as np
import pytest
from economies import ECONOMIES
from helpers import made
from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq, minimize_scalar

import pymacro103 as pm

CLOSE = {"rel": 1e-6, "abs": 1e-8}
FLOWS = ["solow", "small_open_economy", "ak", "human_capital", "poverty_trap", "semi_endogenous_growth"]


def path(motion, start: list[float], years: int, breaks: tuple = ()) -> np.ndarray:
    """SciPy, stopped at each year in which a number changes."""
    every, x, rows = [0, *breaks, years], start, []
    for a, b in zip(every[:-1], every[1:], strict=True):
        found = solve_ivp(lambda t, x, a=a: motion(a, x), [a, b], x, t_eval=range(a, b + 1), rtol=1e-11, atol=1e-13)
        rows += list(found.y.T[:-1] if b != years else found.y.T)
        x = found.y[:, -1]
    return np.array(rows)


def column(model, letter: str, years: int) -> np.ndarray:
    return model.table(years=years).data[letter].to_numpy(dtype=float)


# Solow -----------------------------------------------------------------------------------------------------


@pytest.mark.parametrize(("k0", "s", "g"), [(2, 0.2, 0), (20, 0.35, 0), (1, 0.25, 0.02)])
def test_solow_has_the_known_formula(k0, s, g):
    a, n, d = 0.4, 0.01, 0.05
    m = pm.solow(capital_share=a, saving_rate=s, k0=k0, technology_growth=g or None, productivity=1.2)
    t = np.arange(101)
    best = (s * 1.2 / (n + d + g)) ** (1 / (1 - a))
    exact = (best ** (1 - a) + (k0 ** (1 - a) - best ** (1 - a)) * np.exp(-(1 - a) * (n + d + g) * t)) ** (1 / (1 - a))
    assert column(m, "k", 100) == pytest.approx(exact, **CLOSE)
    assert m["k*"] == pytest.approx(best)


def test_solow_golden_rule_is_the_highest_consumption():
    m = pm.solow()
    consumption = lambda s: -pm.solow(saving_rate=float(s))["c*"]  # noqa: E731
    best = minimize_scalar(consumption, bounds=(0.05, 0.9), method="bounded", options={"xatol": 1e-9})
    assert best.x == pytest.approx(m["α"], abs=1e-4)
    assert -best.fun == pytest.approx(m["c_G"])


def test_solow_with_a_change_for_ten_years():
    m = pm.solow().change(saving_rate=0.3, lasts=10)
    start = pm.solow()["k*"]
    found = path(lambda year, x: [(0.3 if year < 10 else 0.2) * x[0] ** (1 / 3) - 0.06 * x[0]], [start], 60, (10,))
    assert column(m, "k", 60) == pytest.approx(found[:, 0], **CLOSE)
    assert m["k*"] == pytest.approx(start)


def test_solow_with_the_saving_of_the_ramsey_model():
    r = pm.ramsey(productivity_growth=0.02, depreciation_rate=0.05)
    s = 1 - r["c*"] / r["y*"]
    m = pm.solow(capital_share=1 - r["α"], saving_rate=s, technology_growth=0.02, depreciation_rate=0.05)
    assert m["k*"] == pytest.approx(r["k*"])


# The small open economy --------------------------------------------------------------------------------------


@pytest.mark.parametrize("change", [{}, {"productivity": 0.9}, {"productivity": 0.9, "lasts": 5}, {"productivity": 1.2, "begins": 10}, {"productivity": 1.1, "lasts": 1}])
@pytest.mark.parametrize("rho", [0.04, 0.03, 0.045])
def test_the_open_economy_spends_what_it_has(change, rho):
    """The value today of all consumption is the wealth of today plus the value today of all labor income."""
    first = pm.small_open_economy(discount_rate=rho, foreign_assets=2)
    m = first.change(**change) if change else first
    r, a, sigma = 0.04, 1 / 3, 1
    word = next((i for i in ("lasts", "begins") if i in change), None)
    new, when = change.get("productivity", 1), change.get(word, 0)

    def productivity(t: float) -> float:
        return (new if t < when else 1) if word == "lasts" else (new if t >= when else 1)

    wage = lambda A: (1 - a) * A * (a * A / r) ** (a / (1 - a))  # noqa: E731
    income = quad(lambda t: wage(productivity(t)) * np.exp(-r * t), 0, when)[0] if when else 0
    income += wage(productivity(when)) * np.exp(-r * when) / r
    wealth = 2 + (a / r) ** (1 / (1 - a))  # people own the capital of before the change
    c = (wealth + income) * (r - sigma * (r - rho))  # c(t) = c exp(σ (r − ρ) t)
    years = np.arange(41)
    assert column(m, "c", 40) == pytest.approx(c * np.exp(sigma * (r - rho) * years), **CLOSE)
    motion = lambda year, x: [r * x[0] + wage(productivity(year)) - c * np.exp(sigma * (r - rho) * x[1]), 1]  # noqa: E731
    found = path(motion, [wealth, 0], 40, (when,) if when else ())
    assert column(m, "a", 40) == pytest.approx(found[:, 0], rel=1e-5, abs=1e-6)


# The AK model ---------------------------------------------------------------------------------------------------


@pytest.mark.parametrize("sigma", [1, 0.5, 1.5])
@pytest.mark.parametrize("change", [{"discount_rate": 0.05, "lasts": 10}, {"productivity": 0.07, "lasts": 10}, {"productivity": 0.07, "begins": 12}, {"discount_rate": 0.045}])
def test_ak_with_a_known_change_is_the_best_plan(change, sigma):
    """The Euler equation holds in every year, consumption does not jump when the change ends, and nothing is left at the end of time."""
    m = pm.ak(intertemporal_elasticity=sigma).change(**change)
    word = next((i for i in ("lasts", "begins") if i in change), None)
    T, new = change.get(word, 0), {"A": change.get("productivity", 0.06), "ρ": change.get("discount_rate", 0.04)}
    old = {"A": 0.06, "ρ": 0.04}
    one, two = (new, old) if word == "lasts" else (old, new)

    def motion(year, x):
        now = one if year < T else two
        return [now["A"] * x[0] - x[1], sigma * (now["A"] - now["ρ"]) * x[1]]

    def left(c0: float) -> float:
        """Capital minus what the constant plan of later needs, at the year of the change."""
        k, c = path(motion, [50, c0], T)[-1] if T else (50, c0)
        return k - c / ((1 - sigma) * two["A"] + sigma * two["ρ"])

    c0 = brentq(left, 0.1, 4.5)
    found = path(motion, [50, c0], T or 30)
    assert column(m, "c", T or 30) == pytest.approx(found[:, 1], **CLOSE)
    assert column(m, "k", T or 30) == pytest.approx(found[:, 0], **CLOSE)


# More models of Chapter 5 -------------------------------------------------------------------------------------------


def test_learning_by_doing_and_the_subsidy():
    m = pm.learning_by_doing(capital_share=0.6, spillover=0.3, k0=20)
    a, e, A, k = 0.6, 0.3, 0.1, 20
    one = lambda x, everybody: A * x**a * everybody**e  # noqa: E731  output of a firm, with the knowledge that everybody has
    h = 1e-5
    private = (one(k + h, k) - one(k - h, k)) / (2 * h)
    together = (one(k + h, k + h) - one(k - h, k - h)) / (2 * h)
    assert (m["r"], m["r_S"]) == pytest.approx((private, together))
    assert private / (1 - m["s_I"]) == pytest.approx(together)  # the subsidy lowers the price of a machine
    assert m["g"] == pytest.approx(private - 0.04)


@pytest.mark.parametrize("share", [None, 0.3])
def test_human_capital_against_scipy(share):
    m = pm.human_capital(human_capital_share=share, k0=2, h0=6)
    b = m["β"]

    def motion(year, x):
        y = m["A"] * x[0] ** (1 / 3) * x[1] ** b
        return [0.2 * y - 0.06 * x[0], m["s_H"] * y - 0.06 * x[1]]

    found = path(motion, [2, 6], 120)
    assert column(m, "k", 120) == pytest.approx(found[:, 0], **CLOSE)
    assert column(m, "h", 120) == pytest.approx(found[:, 1], **CLOSE)
    if share is None:
        k, h = path(motion, [2, 6], 600)[-1]
        assert k / h == pytest.approx(0.2 / m["s_H"], rel=1e-4)
        assert m["g"] == pytest.approx(motion(0, [k, h])[0] / k, abs=1e-6)
    else:
        assert motion(0, [m["k*"], m["h*"]]) == pytest.approx([0, 0], abs=1e-9)
        h = 1e-5
        by = np.array([(np.array(motion(0, x)) - motion(0, z)) / (2 * h) for x, z in [([m["k*"] + h, m["h*"]], [m["k*"] - h, m["h*"]]), ([m["k*"], m["h*"] + h], [m["k*"], m["h*"] - h])]])
        assert max(np.linalg.eigvals(by.T).real) == pytest.approx(-m["speed"], rel=1e-5)


def poor_or_rich(s: float, k: float) -> float:
    more = min(max(k / 8, 1), 2) ** (np.log(3) / np.log(2))
    return s * k ** (1 / 3) * more - 0.06 * k


def test_poverty_trap_has_three_steady_states():
    m = pm.poverty_trap()
    roots = [brentq(lambda k: poor_or_rich(0.2, k), *ends) for ends in [(1, 7.9), (8, 15.9), (16.1, 60)]]
    assert [m["k_L"], m["k_M"], m["k_H"]] == pytest.approx(roots)


@pytest.mark.parametrize(("years", "rich"), [(15, False), (25, True)])
def test_a_big_push_works_only_when_it_lasts(years, rich):
    m = pm.poverty_trap().change(saving_rate=0.3, lasts=years)
    found = path(lambda year, x: [poor_or_rich(0.3 if year < years else 0.2, x[0])], [m.table(years=1).data["k"].iloc[0]], 300, (years,))
    assert column(m, "k", 300) == pytest.approx(found[:, 0], rel=1e-4)  # the equation has two corners
    assert (found[-1, 0] > 30) == rich


# Ideas ---------------------------------------------------------------------------------------------------------------


@pytest.mark.parametrize(("B", "L", "rho", "markup"), [(0.05, 1, 0.02, 2), (0.04, 2, 0.03, 1.5), (0.08, 1.3, 0.05, 3), (0.05, 1, 0.02, 1.1)])
def test_varieties(B, L, rho, markup):
    m, a = pm.expanding_varieties(B, L, rho, markup), 1 / markup

    def gain(Z: float) -> float:
        """The value of a new good minus the wage of the people who find it, when output and the number of goods are 1 today."""
        profit, wage = (1 - a), a / (L - Z)  # a part 1 − α of all sales is profit, and the rest pays the people in production
        return B * profit / (rho + B * Z) - wage  # profits of one good grow by g − g_M, and people discount them with r = ρ + g

    Z = brentq(gain, 0, L - 1e-9) if gain(0) > 0 else 0
    assert m["Z"] == pytest.approx(Z)
    assert m["g"] == pytest.approx((1 / a - 1) * B * Z)
    utility = lambda Z: -(np.log(L - Z) + (1 / a - 1) * B * Z / rho)  # noqa: E731  lifetime utility times ρ, with constant growth
    best = minimize_scalar(utility, bounds=(0, L - 1e-9), method="bounded", options={"xatol": 1e-10})
    assert m["Z_S"] == pytest.approx(best.x if best.x > 1e-6 else 0, abs=1e-6)
    assert m["g_S"] >= m["g"]


@pytest.mark.parametrize(("B", "step", "rho", "L"), [(0.25, 1.4, 0.02, 1), (0.05, 1.5, 0.02, 1), (0.3, 1.1, 0.03, 2), (0.05, 1.2, 0.02, 1)])
def test_quality(B, step, rho, L):
    m = pm.quality_ladder(B, step, rho, L)

    def gain(i: float) -> float:
        """With sales of 1 for each good and a price of λ times the wage: the value of being the leader minus the cost of becoming it."""
        wage = 1 / (step * (L - i / B))
        return B * (1 - 1 / step) / (rho + i) - wage

    i = brentq(gain, 0, B * L * (1 - 1e-9)) if gain(0) > 0 else 0
    assert m["i"] == pytest.approx(i)
    utility = lambda i: -(np.log(L - i / B) + i * np.log(step) / rho)  # noqa: E731
    best = minimize_scalar(utility, bounds=(0, B * L * (1 - 1e-9)), method="bounded", options={"xatol": 1e-10})
    assert m["i_S"] == pytest.approx(best.x if best.x > 1e-6 else 0, abs=1e-6)


def test_quality_can_have_too_much_or_too_little_research():
    assert (m := pm.quality_ladder())["i"] < m["i_S"]
    assert (m := pm.quality_ladder(0.05, 1.5))["i"] > m["i_S"]


def test_the_average_of_many_ladders():
    m = pm.quality_ladder(step_size=1.7)
    steps = np.random.default_rng(1).poisson(m["i"] * 50, 200_000)
    assert np.mean(steps * np.log(1.7)) / 50 == pytest.approx(m["g"], rel=0.01)


@pytest.mark.parametrize("change", [{"research_share": 0.1}, {"population_growth": 0.02}, {"research_share": 0.1, "lasts": 30}])
def test_ideas_that_become_harder_to_find(change):
    m = pm.semi_endogenous_growth().change(**change)
    until = change.get("lasts", 150)

    def motion(year, x):
        z = change.get("research_share", 0.05) if year < until else 0.05
        return [0.4 * z * x[1] * x[0] ** 0.5, change.get("population_growth", 0.01) * x[1]]

    found = path(motion, [pm.semi_endogenous_growth()["M"], 1], 150, (until,) if until < 150 else ())
    assert column(m, "M", 150) == pytest.approx(found[:, 0], **CLOSE)
    far = m.table(years=1000).data["g_M"].iloc[-1]
    assert float(far) == pytest.approx(change.get("population_growth", 0.01) / 0.5, rel=1e-3)


# Every model ---------------------------------------------------------------------------------------------------------------


@pytest.mark.parametrize("call", [c for f in FLOWS for c in ECONOMIES[f] if "lasts" not in c and "begins" not in c])
def test_the_python_program_gives_the_same_numbers(call):
    m, own = made(call), {}
    with contextlib.redirect_stdout(io.StringIO()):
        exec(str(m.python(years=50)), own)  # noqa: S102
    table = m.table(years=50).data
    for letter in ("k", "h", "a", "c", "y", "M", "b", "g_M"):
        if letter in table:
            assert np.broadcast_to(own[letter], 51)[-1] == pytest.approx(float(table[letter].iloc[-1]), rel=1e-5, abs=1e-6), letter


def test_the_python_program_is_for_changes_that_stay():
    with pytest.raises(ValueError, match="lasts forever"):
        pm.solow().change(saving_rate=0.3, lasts=10).python()


@pytest.mark.parametrize("name", [i for i in pm.learn.__all__ if i != "model"])
def test_the_typed_example_is_the_model_of_the_library(name):
    text = inspect.getdoc(getattr(pm.learn, name))
    example = re.search(r"(?m)(^ *islandia = pm\.learn.*?'''\)\n(?: *islandia\S[^\n]*(?:\n|$))*)", text, re.S)[1]
    own = {"pm": pm}
    exec(textwrap.dedent(example.replace("\n\n", "\n")), own)  # noqa: S102
    islandia = own["islandia"]
    assert islandia._library() is not None
    assert "✗" not in str(islandia.check())
    islandia.plot()


@pytest.mark.parametrize(("call", "words"), [
    ("pm.solow(saving_rate=20)", "0.2"), ("pm.solow(population_growth=0, depreciation_rate=0)", "above zero"), ("pm.small_open_economy(discount_rate=0.0, intertemporal_elasticity=2)", "discount rate"), ("pm.quality_ladder(step_size=0.9)", "1"),
    ("pm.expanding_varieties(markup=1)", "markup"), ("pm.semi_endogenous_growth(population_growth=0)", "population"), ("pm.solow().change(k0=3, lasts=5)", "year 0"), ("pm.ak(intertemporal_elasticity=5)", "above zero"),
])  # fmt: skip
def test_a_number_that_makes_no_sense_gets_an_explanation(call, words):
    with pytest.raises(ValueError, match=words):
        made(call)
