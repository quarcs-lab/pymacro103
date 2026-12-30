# The engine

pymacro103 has its own copy of the engine of [pymacro102](https://github.com/quarcs-lab/pymacro102): the reader of equations, the live graphs, the steps, and the tables. The libraries do not depend on each other, so a change in one of them cannot change a course that uses the other one.

- **Copied from:** pymacro102, version 0.9.0, commit 619e9bd (December 2026)
- **Files:** `src/pymacro103/_*.py`, `src/pymacro103/web/`, `src/pymacro103/models/_make.py`, and `src/pymacro103/models/realdata.py`

## What is new here

- **Continuous time:** the reader of equations knows `dk/dt = …`. A letter with such an equation is a stock, with a start such as `k0 = 8`, or a letter that can jump, with the line `c = ?`.
- **Saddle paths:** `_flow.py` finds the steady state, the two eigenvalues, the saddle path, and the path over the years, for any model with one stock and one jump. It needs no closed form. `web/live.js` holds the same steps for the browser.
- **Shocks that end or come later:** a plan says in which year a number changes, and everybody in the model knows it in year 0. The path arrives on the last saddle path exactly in that year.
- **Wrong paths:** the recipe `trail` follows the economy from any first point.
- **Full names in the code, letters in the graphs:** `discount_rate=0.03` in Python is ρ in the sliders and the sentences. `symbols` in the class of a model holds what a graph shows.
- **Stocks without a jump:** a model with `dk/dt = …` and no letter that jumps follows its stocks from year to year with small steps (`_flow.onward`), also with several stocks and with numbers that change in some year.
- **Models with a known solution:** when consumption has a formula, `t` is a stock with `dt/dt = 1`, and the equations hold the year (`models/_timed.py`, class `Announced`).
- **Conditions of a model:** `needs = "ρ − n"` has to be above zero. If it is not, the graph explains why there is no answer.

## What is not here

The data of the IMF and `latest=True` stay in pymacro102 until a model needs them. The regressions here (`_regression.py`) are new, and they agree with statsmodels.

## How to bring over a correction from pymacro102

1. Look at what changed: in a clone of pymacro102, `git diff 619e9bd main -- src/pymacro102/_*.py src/pymacro102/web`.
2. Apply the lines that matter here by hand.
3. Run `uv run pytest`. `tests/test_live.py` compares the browser with Python at many slider positions, and `tests/test_flow.py` compares the saddle path with SciPy.
4. Write the new version and commit into this file.
