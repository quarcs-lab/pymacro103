"""pymacro103: the models of advanced macroeconomics, to learn and to simulate.

The companion library of the book "Advanced Macroeconomics: An Interactive Python Approach" (Macro 103).

Learn: type the numbers and the equations in normal mathematics.

    import pymacro103 as pm

    islandia = pm.learn.ramsey('''
        α = 2/3, ρ = 0.04, n = 0.01, σ = 1, A = 1, k0 = 8
        y = A k^(1 - α)           # output per person
        r = (1 - α) A k^(-α)      # interest rate
        dk/dt = y - n k - c       # capital per person
        dc/dt = σ c (r - ρ)       # the Euler equation
    ''')
    islandia.plot()               # the phase diagram of your own equations

Simulate: get the same results in one line.

    pm.ramsey(k0=8).plot()

Begin with .plot(), the graph with sliders. .table() shows the exact numbers.
"""

from pymacro103 import learn
from pymacro103._look import save
from pymacro103._table import data, table
from pymacro103.models.accounts import development_accounting, growth_accounting
from pymacro103.models.augmented import augmented_solow
from pymacro103.models.growthfacts import (
    convergence,
    current_account,
    income_since_1820,
    long_run_growth,
    research_spending,
    world_population,
)
from pymacro103.models.innovation import expanding_varieties, quality_ladder, semi_endogenous_growth
from pymacro103.models.institutions import institutions_and_income
from pymacro103.models.lasting import ak, learning_by_doing
from pymacro103.models.openeconomy import small_open_economy
from pymacro103.models.ramsey import ramsey
from pymacro103.models.ramseydata import consumption_growth_and_interest_rate
from pymacro103.models.solow import solow
from pymacro103.models.twocapitals import human_capital, poverty_trap

__version__ = "0.1.0"
__all__ = [
    "ak", "augmented_solow", "consumption_growth_and_interest_rate", "convergence", "current_account", "data", "development_accounting", "expanding_varieties", "growth_accounting", "human_capital", "income_since_1820", "institutions_and_income", "learn", "learning_by_doing", "long_run_growth",
    "poverty_trap", "quality_ladder", "ramsey", "research_spending", "save", "semi_endogenous_growth", "small_open_economy", "solow", "table", "world_population",
]  # fmt: skip


def __getattr__(word: str):
    """Python asks here only for a name that the library does not have, such as pm.ramsy."""
    if word.startswith("_"):
        raise AttributeError(f"module 'pymacro103' has no attribute {word!r}")
    from pymacro103._words import suggest

    known = " It has: " + ", ".join(__all__) + "."
    raise AttributeError(f"The library has no {word!r}." + (suggest(word, __all__) or known))


def __dir__() -> list[str]:
    return [*__all__, "__version__"]  # a notebook suggests only these names
