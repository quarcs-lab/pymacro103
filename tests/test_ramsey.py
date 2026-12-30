"""The economics of the Ramsey model, its two forms, its data, and its messages."""

import inspect
import math
import re
import subprocess
import sys

import pytest
from economies import ECONOMIES, TYPED
from helpers import ROOT, made

import pymacro103 as pm


def test_the_steady_state_of_the_book():
    """Section 3.1: f′(k*) = ρ, c* = f(k*) − n k*, and the golden rule f′(k_G) = n."""
    m = pm.ramsey(capital_share=0.4, discount_rate=0.05, population_growth=0.02, productivity=1.5, intertemporal_elasticity=0.7)
    a, A = 0.4, 1.5
    assert a * A * m["k*"] ** (a - 1) == pytest.approx(0.05) and a * A * m["k_G"] ** (a - 1) == pytest.approx(0.02)
    assert m["c*"] == pytest.approx(A * m["k*"] ** a - 0.02 * m["k*"]) and m["k*"] < m["k_G"] and m["c*"] < m["c_G"]
    second = a * (a - 1) * A * m["k*"] ** (a - 2)
    assert m["det"] == pytest.approx(0.7 * m["c*"] * second) and m["det"] < 0
    assert m["half_life"] == pytest.approx(math.log(2) / -m["λ_1"])


def test_factor_payments_exhaust_output():
    m = pm.ramsey(k0=8)
    assert m["r"] * m["k"] + m["w"] == pytest.approx(m["y"]) and m["w"] == pytest.approx(2 / 3 * m["y"])
    m = pm.ramsey(k0=3, depreciation_rate=0.05)
    assert (m["r"] + 0.05) * m["k"] + m["w"] == pytest.approx(m["y"])


def test_a_known_answer_of_the_saddle_path():
    """With n = 0 and σ (1 − α) = 1, the saddle path is a straight line: c = σ ρ k. The guess c = z k solves both equations of motion only then."""
    a, rho = 0.5, 0.04
    for k0 in (5, 50, 300):
        m = pm.ramsey(capital_share=a, discount_rate=rho, population_growth=0, intertemporal_elasticity=1 / a, k0=k0)
        assert m["c"] == pytest.approx(rho / a * k0, rel=5e-6)


def test_patience():
    """Figure 3.7: consumption falls at once, and it is higher in the end."""
    base, new = pm.ramsey(), pm.ramsey().change(discount_rate=0.03)
    assert new["c"] < base["c"] < new["c*"] and new["k*"] > base["k*"] and new["k"] == base["k"]


def test_population_growth_does_not_move_the_steady_state_of_capital():
    assert pm.ramsey(population_growth=0.03)["k*"] == pytest.approx(pm.ramsey()["k*"])


def test_a_shock_that_ends_moves_consumption_less():
    base = pm.ramsey()
    jumps = [base.change(discount_rate=0.06, lasts=n)["c"] - base["c"] for n in (1, 5, 10, 40)] + [base.change(discount_rate=0.06)["c"] - base["c"]]
    assert jumps == sorted(jumps) and jumps[0] > 0
    assert base.change(discount_rate=0.06, lasts=10)["k*"] == pytest.approx(base["k*"])


def test_news_moves_the_economy_before_the_change():
    base, news = pm.ramsey(), pm.ramsey().change(productivity=1.2, begins=10)
    path = news.table(years=60).data
    assert news["c"] > base["c"] and path.k[10] < path.k[0] and path.y[10] > 1.15 * path.y[9] and path.k[60] > path.k[0]


def test_both_forms_agree():
    typed, short = pm.learn.ramsey(TYPED), pm.ramsey(k0=8)
    for i in ("y", "r", "c", "k_dot", "c_dot", "k*", "c*"):
        assert typed[i] == pytest.approx(short[i], rel=1e-7), i
    words = TYPED.replace("α", "alpha").replace("ρ", "rho").replace("σ", "sigma").replace("k0", "k_0")
    assert pm.learn.ramsey(words)["c"] == pytest.approx(short["c"]) and typed.check().good
    assert pm.ramsey(labor_share=2 / 3, k0=8)["c"] == pytest.approx(short["c"])
    assert typed.plot().figure.data[0].y == pytest.approx(pm.ramsey(k0=8).plot().figure.data[0].y)


@pytest.mark.parametrize("old, new, words", [("- n k", "", "dk/dt"), ("(r - ρ)", "(r - n)", "dc/dt"), ("k^(1 - α)", "k^α", "y"), ("(1 - α) A k^(-α)", "A k^(-α)", "r")])
def test_a_wrong_line_is_found(old, new, words):
    check = pm.learn.ramsey(TYPED.replace(old, new)).check()
    assert check.good is False and re.search(rf"≠ Your equation {re.escape(words)} =", str(check)), str(check)


@pytest.mark.parametrize("call, words", [
    ("pm.ramsey(discount_rate=0.01)", "higher than population growth"), ("pm.ramsey(k0=-1)", "larger than zero"), ("pm.ramsey(capital_share=33)", "about a third"),
    ("pm.ramsey(capital_share=0.3, labor_share=0.7)", "not both"), ("pm.ramsey(country='Bolivia', k0=3)", "come from the data|comes from the data"), ("pm.ramsey(country='Atlantis')", "no country"),
    ("pm.ramsey().change(discount_rate=0.06, lasts=10, begins=3)", "not both"), ("pm.ramsey().change(lasts=10)", "belong to a change"), ("pm.ramsey().change(k0=3, lasts=10)", "k0"),
    ("pm.ramsey().change(discount_rate=0.06, lasts=0)", "whole number of years"), ("pm.ramsey().change(discount_rate=0.06, lasts=10).change(productivity=2, lasts=3)", "already has a change"),
    ("pm.ramsey().table(years=5, discount_rate={1: 0.05})", "lasts|continuous"), ("pm.ramsey(population_growth=-0.02)", "below zero"), ("pm.ramsey().plot('phase')", "phase diagram"),
    ("pm.ramsey(country='Venezuela')", "hyperinflation"), ("pm.consumption_growth_and_interest_rate(start=1900)", "1947"), ("pm.consumption_growth_and_interest_rate(discount_rate=900)", "percent"),
    ("pm.ramsey().plot('data')", "country"),
])  # fmt: skip
def test_mistakes_get_a_clear_message(call, words):
    with pytest.raises(ValueError, match=words) as problem:
        eval(call, {"pm": pm})  # noqa: S307
    assert len(str(problem.value)) < 420


@pytest.mark.parametrize("call", ECONOMIES["ramsey"])
def test_the_equations_make_the_same_model_again(call):
    m = made(call)
    if not m._switch:
        again = pm.learn.ramsey(re.sub(r"(?m)^(\w+) =", lambda x: {"discount_rate": "ρ", "population_growth": "n", "intertemporal_elasticity": "σ", "productivity": "A", "depreciation_rate": "δ", "productivity_growth": "g", "labor_share": "α"}.get(x[1], x[1]) + " =", repr(m.equations())))
        assert again["c"] == pytest.approx(m["c"], rel=1e-6)
    assert "\\dot{k}" in m.equations()._repr_latex_()


@pytest.mark.parametrize("call", ["pm.ramsey(k0=8)", "pm.ramsey()", "pm.ramsey(k0=40, depreciation_rate=0.05, intertemporal_elasticity=0.4)", "pm.learn.ramsey(TYPED)"])
def test_the_program_with_scipy_gives_the_same_numbers(call):
    m = made(call)
    done = subprocess.run([sys.executable, "-c", str(m.python(years=30))], capture_output=True, text=True, check=True)
    assert float(re.search(r"consumption in year 0: ([\d.]+)", done.stdout)[1]) == pytest.approx(m["c"], abs=2e-4)
    assert float(re.search(r"year  30: k = ([\d.]+)", done.stdout)[1]) == pytest.approx(m.table(years=30).data.k[30], abs=2e-3)


def test_true_data_make_the_first_year():
    m = pm.ramsey(country="South Korea", start=1970)
    t = pm.data("countries").set_index(["country", "year"]).loc[("South Korea", 1970)]
    assert m["y"] == pytest.approx(t.gdp_per_person / 1000, rel=1e-3) and m["k"] == pytest.approx(t.capital_per_person / 1000, rel=1e-3)
    assert m["δ"] == 0.05 and "Penn World Table" in str(m.sources()) and "usual value" in str(m.sources()).lower()


def test_every_country_with_data_gets_a_model_or_a_reason():
    t = pm.data("country list")
    made_, refused = 0, []
    for name in t.country:
        try:
            m = pm.ramsey(country=name)
            assert m["c"] > 0 and m["k*"] > 0
            made_ += 1
        except ValueError as why:
            refused.append((name, str(why)))
    assert made_ >= 180, (made_, refused[:9])
    assert all("data" in why or "population" in why or "left out" in why for _, why in refused), refused


def test_own_table():
    own = {"year": [2000, 2010, 2020], "gdp_per_person": [5000, 7000, 9000], "capital_per_person": [12000, 17000, 24000], "labor_share": [60, 60, 60], "population": [10, 11, 12]}
    m = pm.ramsey(data=own, name="My island")
    assert m["y"] == pytest.approx(5, rel=1e-3) and m["capital_share"] == pytest.approx(0.4) and m.plot("data").figure.data


def test_the_help_names_every_argument_and_every_graph():
    told = inspect.getdoc(pm.ramsey)
    assert all(re.search(rf"(?m)\b{i}\b", told) for i in inspect.signature(pm.ramsey).parameters)
    assert all(f'"{g}"' in told for g in pm.ramsey().graphs)


def test_the_examples_of_the_readme_run():
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    names: dict = {}
    blocks = re.findall(r"```python\n(.*?)```", text, re.S)
    assert len(blocks) >= 4 and not re.search(r"(?m)^\|", text)  # lists and no tables
    for block in blocks:
        exec(block, names)  # noqa: S102


def test_no_text_of_another_library():
    for file in (ROOT / "src").rglob("*.py"):
        text = file.read_text(encoding="utf-8").replace("pymacro102 has a Solow model too", "")  # one note about yearly steps
        assert not re.search(r"pymacro10[12](?!.*engine)", text), file.name


def test_the_change_over_time_is_a_letter_with_a_dot():
    page = pm.ramsey(k0=8).table(years=3)._repr_html_()
    assert "k\u0307" in page and "k_dot" not in page
    said = str(pm.learn.ramsey("α = 2/3, ρ = 0.04, n = 0.01, σ = 1, A = 1, k0 = 8\ny = A k^(1 - α)\nr = (1 - α) A k^(-α)\ndk/dt = y - n k - c\ndc/dt = σ c (r - ρ)").check())
    assert "k\u0307 = 0.583" in said and "_dot" not in said


def test_productivity_growth():
    """Per effective worker: r* = ρ + g/σ, and with g = 0 every number is the one of the model without it."""
    from scipy.integrate import solve_ivp

    ρ, n, g, σ, δ, A, b = 0.04, 0.01, 0.02, 0.5, 0.05, 1.1, 0.35
    m = pm.ramsey(b, ρ, n, σ, A, 3, δ, g)
    k = (b * A / (ρ + g / σ + δ)) ** (1 / (1 - b))
    c = A * k**b - (n + g + δ) * k
    assert m["r*"] == pytest.approx(0.08) and m["k*"] == pytest.approx(k) and m["c*"] == pytest.approx(c)
    assert m._flow_arms().stable == pytest.approx(m["λ_1"], rel=1e-6) and m._flow_arms().k == pytest.approx(k, rel=1e-8)

    def back(t, x):
        return [-(A * x[0] ** b - (n + g + δ) * x[0] - x[1]), -x[1] * (σ * (b * A * x[0] ** (b - 1) - δ - ρ) - g)]

    slope = b * A * k ** (b - 1) - (n + g + δ) - m["λ_1"]
    arrive = lambda t, x: x[0] - 3  # noqa: E731
    arrive.terminal = True
    path = solve_ivp(back, [0, 1000], [k - 1e-6, c - 1e-6 * slope], events=arrive, rtol=1e-11, atol=1e-13)
    assert m["c"] == pytest.approx(path.y[1, -1], rel=1e-6)
    calm, zero = pm.ramsey(k0=8), pm.ramsey(k0=8, productivity_growth=0)
    assert all(zero[i] == pytest.approx(calm[i], abs=1e-9) for i in calm._values)
    with pytest.raises(ValueError, match="ρ . g/σ > n . g"):
        pm.ramsey(productivity_growth=0.05, intertemporal_elasticity=3)


def test_the_base_case_with_two_percent_population_growth():
    """Numbers that another program calculated for the base case with n = 0.02."""
    m = pm.ramsey(population_growth=0.02)
    assert (m["k*"], m["c*"], m["k_G"], m["c_G"], m["λ_1"], m["half_life"]) == pytest.approx((24.0563, 2.40563, 68.0414, 2.72166, -0.042599, 16.27), rel=1e-4)
    assert (m.change(k0=10)["c"], m.change(k0=6)["c"], m.change(discount_rate=0.03)["c"]) == pytest.approx((1.412797, 1.05211, 1.99977), rel=1e-5)
    assert m.change(discount_rate=0.05, lasts=20)["c"] == pytest.approx(2.68713, rel=1e-5)
