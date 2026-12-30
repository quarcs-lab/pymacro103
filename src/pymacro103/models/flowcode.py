"""A model in continuous time without a jump as a short program with NumPy and SciPy."""

from __future__ import annotations

import re

from pymacro103 import _equations as eq
from pymacro103._words import typed


def program(model, years: int) -> str:
    """The equations of this model, and the path of every stock from year 0."""
    found, order = eq.solve(model._lines, model._numbers, model._needed())
    steps = [g[0] for g in order if len(g) == 1 and not g[0].is_open and g[0].name]
    stocks = [x.name.removesuffix("_dot") for x in steps if x.name.endswith("_dot")]
    explicit = stocks == ["t"]  # the equations give every year at once, so nothing has to be added up
    if not stocks or any(len(g) > 1 for g in order):
        raise ValueError("The Python program needs an equation for each letter, and one line such as dk/dt = … for each stock.")
    lines = {x.name: x for x in steps}

    def behind(names: list[str]) -> set[str]:
        """Every letter that these ones need."""
        seen, todo = set(), list(names)
        while todo:
            i = todo.pop()
            if i not in seen:
                seen.add(i)
                todo += eq.letters_in(lines[i].right) if i in lines else []
        return seen

    moving = {x.name for x in steps if behind([x.name]) & set(stocks)}
    inside = behind([f"{i}_dot" for i in stocks])
    own = lambda i: eq._write_name(i, "python")  # noqa: E731
    say = lambda x: eq.write(x, "python")  # noqa: E731
    unit = lambda i: (model.meaning.get(i) or "").replace(" in year 0", "")  # noqa: E731
    numbers = [(f"{own(i)} = {typed(v)}", unit(i)) for i, v in model._numbers.items() if i not in stocks]
    numbers += [] if explicit else [(f"{own(i)}_0 = {typed(model._numbers[i])}", f"{unit(i)}, in year 0") for i in stocks]
    numbers += [(say(x), unit(x.name)) for x in steps if x.name not in moving]
    wide = max(len(a) for a, _ in numbers) + 2
    motion = [say(x) for x in steps if x.name in moving and x.name in inside]
    later = [re.sub(r"(?<![\w.])(min|max)\(", r"np.\1imum(", say(x)) for x in steps if x.name in moving and not (explicit and x.name == "t_dot")]
    shown = list(dict.fromkeys([*stocks, *(i for i in model.columns if i in found and i not in stocks), *([model.main] if model.main in moving else [])]))
    rows = "\n".join
    names = ", ".join(own(i) for i in stocks)
    table = ", ".join(f"{own(i)} = {{{own(i)}[year]:.4f}}" for i in shown if i != "t")
    head = f'"""{model.place}: the same calculation without the library pymacro103."""\nimport numpy as np\n'
    given = "# The numbers\n" + rows(f"{a:<{wide}}# {b}" if b.strip(", ") else a for a, b in numbers)
    end = f'for year in years[::10]:\n    print(f"year {{year:3d}}: {table}")\n'
    if explicit:
        return f"{head}\n{given}\n\n# Every year at once\nyears = np.arange({years} + 1)\nt = years\n{rows(later)}\n\n{end}"
    return f'''{head}from scipy.integrate import solve_ivp

{given}


def motion(t, x):
    """How {"the stock changes" if len(stocks) == 1 else "the stocks change"} at each moment."""
    {names} = x{"[0]" if len(stocks) == 1 else ""}
{rows("    " + i for i in motion)}
    return [{", ".join(own(i + "_dot") for i in stocks)}]


# From year 0 on, in very small steps
years = np.arange({years} + 1)
path = solve_ivp(motion, [0, {years}], [{", ".join(own(i) + "_0" for i in stocks)}], t_eval=years, rtol=1e-10, atol=1e-12)
{names} = path.y{"[0]" if len(stocks) == 1 else ""}

# The other results of every year
{rows(later)}

{end}'''
