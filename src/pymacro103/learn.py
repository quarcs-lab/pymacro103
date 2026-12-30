"""The learning group: you type the numbers and the equations in normal mathematics.

    islandia = pm.learn.ramsey('''
        α = 2/3, ρ = 0.04, n = 0.01, σ = 1, A = 1, k0 = 8
        y = A k^(1 - α)            # output per person
        r = (1 - α) A k^(-α)       # interest rate
        dk/dt = y - n k - c        # capital per person
        dc/dt = σ c (r - ρ)        # the Euler equation
    ''')
    islandia.plot()                # the phase diagram of your own equations, with a slider for each number
    islandia.check()               # do you agree with pm.ramsey?
    islandia.steps()               # each equation with its numbers
    islandia.python()              # the same calculation with SciPy

The function without `learn`, such as pm.ramsey(k0=8), gives the same results in one line.
"""

from __future__ import annotations

import re
from collections.abc import Callable

from pymacro103 import _equations as eq
from pymacro103._draw import UNNAMED
from pymacro103._model import Model
from pymacro103.models import accounts as _accounts
from pymacro103.models import innovation as _innovation
from pymacro103.models import lasting as _lasting
from pymacro103.models import openeconomy as _openeconomy
from pymacro103.models import ramsey as _ramsey
from pymacro103.models import solow as _solow
from pymacro103.models import twocapitals as _twocapitals
from pymacro103.models._make import own_letters

__all__ = [
    "ak", "development_accounting", "expanding_varieties", "growth_accounting", "human_capital", "learning_by_doing", "model", "poverty_trap", "quality_ladder", "ramsey", "semi_endogenous_growth", "small_open_economy", "solow",
]  # fmt: skip


def __dir__() -> list[str]:
    return __all__  # a notebook suggests only these names


def model(text: str, name: str = UNNAMED) -> Model:
    """Your own model, with any letters.

    Each line is a number (A = 2), an equation (y = A k^(1/3)), or a letter to find (P = ?).
    The words after # say what a letter means. The graph gets a slider for each number.

    In continuous time, dk/dt = … says how a stock changes, and k0 = 8 is its start. When a second letter can jump, such as
    consumption, write its equation dc/dt = … and the line c = ?. Then the library puts the economy on its saddle path.

    A name can have a small letter or a bar: g_k, r_bar. The equations show them as in the book.
    """
    if isinstance(text, str):
        for letter in set(re.findall(r"(?m)^[^#\n]*?\bd(\w+)\s*/\s*dt", text)):  # k0 = 8 is the start of k when the model says how k changes
            text = re.sub(rf"(^|[,;\n])(\s*){letter}_?0(\s*=)", rf"\1\2{letter}\3", text)
    return Model(text, name)


def _typed(kind: type[Model], text: str, name: str, fast: Callable) -> Model:
    """A model of the library, written by a student."""
    made = kind(own_letters(kind, text), name)
    made.only_positive = False
    for i in (*made.parts, *made.limits, *made.positive):
        if i in made._numbers:
            made._number(i, made._numbers[i])

    def short_form(numbers: dict[str, float]) -> Model:
        also = getattr(kind, "also", {})
        known = {also.get(i, i): v for i, v in numbers.items()}
        return fast(name=name, **{kind.arguments.get(i, i): v for i, v in known.items() if i in kind.keywords})

    made._fast = short_form
    if len(made._lines) == len(made._numbers):
        raise eq.EquationError(f"The model has numbers but no equation yet. Add one, for example: {kind.example}")
    return made


def ramsey(text: str, name: str = "Islandia") -> _ramsey.Ramsey:
    """The Ramsey model of Chapter 3, written by you.

    The numbers are α (the labor share, as in the book) or capital_share, ρ, n, σ, A, and k0. The main lines are the two
    equations of motion: dk/dt = … for capital, and dc/dt = … for consumption, which is the Euler equation. You can leave
    out c = ?, k* = ?, and c* = ?, because the library finds them: the jump of consumption, and the steady state.

        islandia = pm.learn.ramsey('''
            α = 2/3, ρ = 0.04, n = 0.01, σ = 1, A = 1, k0 = 8
            y = A k^(1 - α)
            r = (1 - α) A k^(-α)
            dk/dt = y - n k - c
            dc/dt = σ c (r - ρ)
        ''')
        islandia.plot()

    Greek letters also have names: write alpha, rho, sigma, or delta when your keyboard has no α.
    """
    return _typed(_ramsey.Ramsey, _ramsey.typed_text(text), name, _ramsey.ramsey)


def solow(text: str, name: str = "Islandia") -> _solow.Solow:
    """The Solow model of Chapter 2 in continuous time, written by you.

        islandia = pm.learn.solow('''
            α = 1/3, s = 0.2, n = 0.01, δ = 0.05, A = 1, k0 = 2
            y = A k^α
            c = (1 - s) y
            dk/dt = s y - (n + δ) k
            k* = (s A / (n + δ))^(1 / (1 - α))
        ''')
        islandia.plot()
    """
    return _typed(_solow.Solow, text, name, _solow.solow)


def small_open_economy(text: str, name: str = "Islandia") -> _openeconomy.SmallOpenEconomy:
    """The small open economy of Chapter 4, written by you. The letter a is the wealth of a person: capital at home and foreign assets.

        islandia = pm.learn.small_open_economy('''
            α = 1/3, r = 0.04, ρ = 0.03, σ = 1, A = 1, a0 = 24
            k = (α A / r)^(1 / (1 - α))
            w = (1 - α) A k^α
            c = (r - σ (r - ρ)) (a + w / r)
            b = a - k
            da/dt = r a + w - c
        ''')
        islandia.table(years=50)
    """
    return _typed(_openeconomy.SmallOpenEconomy, text, name, _openeconomy.with_wealth)


def ak(text: str, name: str = "Islandia") -> _lasting.AK:
    """The AK model of Chapter 5, written by you.

        islandia = pm.learn.ak('''
            A = 0.06, ρ = 0.04, σ = 1, k0 = 50
            y = A k
            g = σ (A - ρ)
            c = ((1 - σ) A + σ ρ) k
            dk/dt = y - c
        ''')
        islandia.plot()
    """
    return _typed(_lasting.AK, text, name, _lasting.ak)


def learning_by_doing(text: str, name: str = "Islandia") -> _lasting.LearningByDoing:
    """Learning by doing, Chapter 5, written by you.

        islandia = pm.learn.learning_by_doing('''
            α = 0.6, η = 0.4, A = 0.1, ρ = 0.04, σ = 1, k = 30
            r = α A k^(α + η - 1)
            r_S = (α + η) A k^(α + η - 1)
            g = σ (r - ρ)
            g_S = σ (r_S - ρ)
        ''')
        islandia.plot()
    """
    return _typed(_lasting.LearningByDoing, text, name, _lasting.learning_by_doing)


def human_capital(text: str, name: str = "Islandia") -> _twocapitals.HumanCapital:
    """The model with human capital of Chapter 5, written by you.

        islandia = pm.learn.human_capital('''
            α = 1/3, β = 1/3, s_K = 0.2, s_H = 0.1, n = 0.01, δ = 0.05, A = 1, k0 = 2, h0 = 1
            y = A k^α h^β
            dk/dt = s_K y - (n + δ) k
            dh/dt = s_H y - (n + δ) h
        ''')
        islandia.table(years=50)
    """
    return _typed(_twocapitals.HumanCapital, text, name, _twocapitals.human_capital)


def poverty_trap(text: str, name: str = "Islandia") -> _twocapitals.PovertyTrap:
    """The poverty trap of Chapter 5, written by you. m says how much modern production adds.

        islandia = pm.learn.poverty_trap('''
            s = 0.2, k_T = 8, A = 1, G = 3, α = 1/3, n = 0.01, δ = 0.05, k0 = 12
            μ = ln(G) / ln(2)
            m = min(max(k / k_T, 1), 2)^μ
            y = A k^α m
            dk/dt = s y - (n + δ) k
        ''')
        islandia.table(years=100)
    """
    return _typed(_twocapitals.PovertyTrap, text, name, _twocapitals.poverty_trap)


def expanding_varieties(text: str, name: str = "Islandia") -> _innovation.ExpandingVarieties:
    """Growth with more kinds of goods, Chapter 6, written by you. You can type α, or the markup 1/α.

        islandia = pm.learn.expanding_varieties('''
            B = 0.05, L = 1, ρ = 0.02, markup = 2
            α = 1 / markup
            Z = max(0, (1 - α) L - α ρ / B)
            g = B Z (1 - α) / α
        ''')
        islandia.plot()
    """
    return _typed(_innovation.ExpandingVarieties, text, name, _innovation.expanding_varieties)


def quality_ladder(text: str, name: str = "Islandia") -> _innovation.QualityLadder:
    """Growth with better goods, Chapter 6, written by you.

        islandia = pm.learn.quality_ladder('''
            B = 0.25, λ = 1.4, ρ = 0.02, L = 1
            i = max(0, (1 - 1/λ) B L - ρ/λ)
            g = i ln(λ)
        ''')
        islandia.plot("ladder")
    """
    return _typed(_innovation.QualityLadder, text, name, _innovation.quality_ladder)


def semi_endogenous_growth(text: str, name: str = "Islandia") -> _innovation.SemiEndogenousGrowth:
    """Growth with ideas that become harder to find, Chapter 6, written by you.

        islandia = pm.learn.semi_endogenous_growth('''
            n = 0.01, B = 0.4, β = 0.5, z = 0.05, L0 = 1, M0 = 1
            Z = z L
            dM/dt = B Z M^(1 - β)
            dL/dt = n L
            y = (1 - z) M
        ''')
        islandia.plot("over time")
    """
    return _typed(_innovation.SemiEndogenousGrowth, text, name, _innovation.semi_endogenous_growth)


def growth_accounting(text: str, name: str = "Islandia") -> _accounts.GrowthAccounting:
    """Growth accounting, Chapter 7, written by you. The numbers are growth rates in percent.

        islandia = pm.learn.growth_accounting('''
            g_Y = 5, g_K = 6, g_L = 1, α = 1/3
            g_A = g_Y - α g_K - (1 - α) g_L
        ''')
        islandia.plot()
    """
    return _typed(_accounts.GrowthAccounting, text, name, _accounts.growth_accounting)


def development_accounting(text: str, name: str = "Islandia") -> _accounts.DevelopmentAccounting:
    """Development accounting, Chapter 7, written by you. Each number compares the country with the United States, which is 1.

        islandia = pm.learn.development_accounting('''
            y = 0.25, KY = 0.8, h = 0.7, α = 1/3
            from capital = KY^(α / (1 - α))
            A = y / (from capital h)
        ''')
        islandia.plot()
    """
    return _typed(_accounts.DevelopmentAccounting, text, name, _accounts.development_accounting)
