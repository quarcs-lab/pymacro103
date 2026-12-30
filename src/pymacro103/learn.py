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
from pymacro103.models import ramsey as _ramsey
from pymacro103.models._make import own_letters

__all__ = ["model", "ramsey"]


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
