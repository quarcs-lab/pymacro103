"""The Ramsey model as a short program with NumPy and SciPy, for a student who wants to see the whole calculation."""

from __future__ import annotations

from pymacro103 import _equations as eq
from pymacro103._words import typed


def program(model, years: int) -> str:
    """The equations of this model, the steady state, and the saddle path by shooting backward in time."""
    names = {"y", "r", "k_dot", "c_dot"}
    todo = list(names)
    lines = {x.name: x for x in model._lines if x.name and not x.is_number and not x.is_open}
    while todo:  # also the letters behind these ones, such as α
        for i in eq.letters_in(lines[one].right) if (one := todo.pop()) in lines else ():
            if i in lines and i not in names:
                names.add(i)
                todo.append(i)
    found, order = eq.solve(model._lines, model._numbers, model._needed())
    steps = [g[0] for g in order if len(g) == 1 and g[0].name in names and not g[0].is_open]
    before, inside = [x for x in steps if not _moves(x, lines)], [x for x in steps if _moves(x, lines)]

    def say(x: object) -> str:
        return eq.write(x, "python").replace("np.", "")

    numbers = [(f"{eq._write_name(i, 'python')} = {typed(v)}", model.meaning.get(i, "")) for i, v in model._numbers.items() if i != "k"]
    numbers += [(f"{eq._write_name('k', 'python')}_0 = {typed(model._numbers['k'])}", "capital per person in year 0")]
    numbers += [(say(x), model.meaning.get(x.name, "")) for x in before]
    wide = max(len(a) for a, _ in numbers) + 2
    guess = (model["k*"], model["c*"])
    body = "\n".join(f"    {say(x)}" for x in inside)
    return f'''"""The Ramsey model, solved without the library pymacro103."""
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import fsolve

# The numbers
{chr(10).join(f"{a:<{wide}}# {b}" if b else a for a, b in numbers)}


def motion(t, x):
    """How capital and consumption change."""
    k, c = x
{body}
    return [{eq._write_name("k_dot", "python")}, {eq._write_name("c_dot", "python")}]


# The steady state: neither capital nor consumption changes
k_star, c_star = fsolve(lambda x: motion(0, x), [{0.9 * guess[0]:.4g}, {0.9 * guess[1]:.4g}], xtol=1e-12)
print(f"steady state: k* = {{k_star:.4f}}, c* = {{c_star:.4f}}")

# Near the steady state, the model is linear. One eigenvalue is below zero, and its eigenvector is the direction of the saddle path
h = 1e-6
columns = [(np.array(motion(0, [k_star + h * a, c_star + h * b])) - motion(0, [k_star - h * a, c_star - h * b])) / (2 * h) for a, b in [(1, 0), (0, 1)]]
values, vectors = np.linalg.eig(np.array(columns).T)
stable = np.argmin(values.real)
direction = vectors[:, stable].real
print(f"eigenvalues: {{np.sort(values.real).round(4)}}")

# The saddle path: start close to the steady state, and go backward in time until capital is k_0
years = np.arange({years} + 1)
if abs(k_0 - k_star) < 1e-6 * k_star:
    k, c = np.full(len(years), k_star), np.full(len(years), c_star)
else:
    start = np.array([k_star, c_star]) + 1e-5 * k_star * np.sign(k_0 - k_star) * direction / direction[0]
    arrived = lambda t, x: x[0] - k_0
    arrived.terminal = True
    path = solve_ivp(motion, [0, -10000], start, events=arrived, dense_output=True, rtol=1e-10, atol=1e-12)
    begin = path.t[-1]                                   # so many years before the start above, capital was k_0
    k, c = path.sol(np.minimum(begin + years, 0))

print(f"consumption in year 0: {{c[0]:.4f}}")
for t in years[::10]:
    print(f"year {{t:3d}}: k = {{k[t]:.3f}}, c = {{c[t]:.3f}}")
'''


def _moves(x: eq.Line, lines: dict) -> bool:
    """Does this line need k or c?"""
    seen, todo = set(), [x.name]
    while todo:
        i = todo.pop()
        if i in ("k", "c"):
            return True
        if i in lines and i not in seen:
            seen.add(i)
            todo += eq.letters_in(lines[i].right)
    return False
