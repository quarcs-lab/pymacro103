"""The saddle path of the library beside SciPy, and the shocks that end or come later."""

import numpy as np
import pytest
from scipy.integrate import solve_bvp, solve_ivp

import pymacro103 as pm

SETS = [
    {}, {"intertemporal_elasticity": 0.1}, {"intertemporal_elasticity": 0.5, "discount_rate": 0.06}, {"intertemporal_elasticity": 3}, {"capital_share": 0.7, "population_growth": 0.02, "discount_rate": 0.05},
    {"intertemporal_elasticity": 6, "capital_share": 0.25}, {"depreciation_rate": 0.05}, {"productivity": 5, "depreciation_rate": 0.1, "population_growth": -0.01},
]  # fmt: skip


def rates(m, **other):
    a, rho, n, s, A = (other.get(i, m[i]) for i in ("capital_share", "ρ", "n", "σ", "A"))
    d = m._numbers.get("δ", 0)
    return lambda k, c: (A * k**a - (n + d) * k - c, s * c * (a * A * k ** (a - 1) - d - rho))


@pytest.mark.parametrize("numbers", SETS)
@pytest.mark.parametrize("part", [0.02, 0.3, 0.9, 1.5, 4])
def test_the_saddle_path_agrees_with_scipy(numbers, part):
    """SciPy goes backward in time from a point close to the steady state, on the line of the eigenvector."""
    rest = pm.ramsey(**numbers)
    k0 = part * rest["k*"]
    m, f = pm.ramsey(**numbers, k0=k0), rates(rest)
    slope = rest["ρ"] - rest["n"] - rest["λ_1"]  # dc/dk of the eigenvector: k̇ = (ρ − n) k − c near the steady state
    side = np.sign(part - 1) * 1e-6 * rest["k*"]
    stop = lambda t, x: x[0] - k0  # noqa: E731
    stop.terminal = True
    path = solve_ivp(lambda t, x: f(*x), [0, -20000], [rest["k*"] + side, rest["c*"] + slope * side], events=stop, rtol=1e-11, atol=1e-13, method="DOP853")
    assert m["c"] == pytest.approx(path.y[1, -1], rel=5e-6)


@pytest.mark.parametrize("numbers", SETS)
def test_the_eigenvalues_are_the_ones_of_the_numbers(numbers):
    m = pm.ramsey(**numbers)
    f, h = rates(m), 1e-5
    k, c = m["k*"], m["c*"]
    J = np.array([[(f(k * (1 + h), c)[i] - f(k * (1 - h), c)[i]) / (2 * h * k), (f(k, c * (1 + h))[i] - f(k, c * (1 - h))[i]) / (2 * h * c)] for i in (0, 1)])
    assert sorted(np.linalg.eigvals(J).real) == pytest.approx([m["λ_1"], m["λ_2"]], rel=1e-5)
    assert np.linalg.det(J) == pytest.approx(m["det"], rel=1e-5) and m["λ_1"] < 0 < m["λ_2"]
    arms = pm.ramsey(**numbers)._flow_arms()
    assert (arms.stable, arms.unstable) == pytest.approx((m["λ_1"], m["λ_2"]), rel=1e-6)


@pytest.mark.parametrize("change", [{"discount_rate": 0.06, "lasts": 10}, {"discount_rate": 0.03, "lasts": 25}, {"productivity": 1.2, "begins": 10}, {"population_growth": 0.03, "begins": 5}, {"productivity": 0.7, "lasts": 3}])
def test_a_change_that_ends_or_comes_later_agrees_with_scipy(change):
    """A boundary value problem: capital of today at the start, and the last saddle path at year T."""
    base = pm.ramsey()
    m = base.change(**change)
    letter, word = next(iter(change)), "lasts" if "lasts" in change else "begins"
    T, name = change[word], {"discount_rate": "ρ", "productivity": "A", "population_growth": "n"}[letter]
    other = base.change(**{letter: change[letter]})
    during, after = (rates(other), base) if word == "lasts" else (rates(base), other)

    def end(k: float) -> float:
        return after.change(k0=float(k))["c"]

    grid = np.linspace(0, T, 40)
    found = solve_bvp(lambda t, x: np.array(during(x[0], x[1])), lambda a, b: np.array([a[0] - base["k"], b[1] - end(b[0])]), grid, np.vstack([np.full(40, base["k"]), np.full(40, base["c"])]), tol=1e-8)
    assert found.success and m["c"] == pytest.approx(found.y[1, 0], rel=1e-5), name
    table = m.table(years=T + 40).data
    assert table.k[T] == pytest.approx(found.y[0, -1], rel=1e-5) and table.c[T] == pytest.approx(end(table.k[T]), rel=1e-5)


def test_consumption_never_jumps_after_year_0():
    """The Euler equation holds on both sides of the year in which the change ends."""
    path = pm.ramsey().change(discount_rate=0.06, lasts=10).table(years=60).data
    assert (path.c.diff().abs().iloc[1:] < 0.08).all() and abs(path.c[0] - pm.ramsey()["c"]) > 0.3


def test_the_path_obeys_the_budget():
    """All consumption of the future is worth the capital and the wages of the future: the transversality condition."""
    m = pm.ramsey(k0=8)
    path = m.table(years=1500).data
    t = np.arange(len(path))
    r = path.r.to_numpy() - m["n"]
    discount = np.exp(-np.concatenate([[0], np.cumsum((r[1:] + r[:-1]) / 2)]))
    worth = np.trapezoid(discount * (path.c - path.w).to_numpy(), t)
    assert worth == pytest.approx(8, rel=3e-3) and discount[-1] * path.k.iloc[-1] < 1e-6


def test_a_typed_flow_without_lines_for_the_steady_state():
    text = "s = 0.5, ρ = 0.05, d = 0.1, q0 = 1 \n dK/dt = K (q - 1) / 2 - 0 K \n dq/dt = 0.05 q - 0.1 K^(-0.5) \n K = 3 \n q = ? \n K* = ? \n q* = ?".replace("q0 = 1", "z = 1")
    m = pm.learn.model(text)  # Tobin's q: another stock and another jump
    assert m["q*"] == pytest.approx(1) and m["K*"] == pytest.approx(4) and m["q"] > 1
