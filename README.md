# pymacro103

Models of advanced macroeconomics, in Python. This library is the companion of the book Advanced Macroeconomics: An Interactive Python Approach (Macro 103) by Carlos Mendez, for master's students in economics, development, and public policy.

Every graph has a slider for each parameter, so you can move an economy and watch what happens.

```python
import pymacro103 as pm

pm.ramsey(k0=8).plot()                                          # the phase diagram of the Ramsey model
pm.ramsey().change(discount_rate=0.03).plot(steps=True)         # people become more patient, step by step
pm.ramsey(country="South Korea", start=1970).plot("data")       # the model beside a real country
```

This is a first version with one model, the **Ramsey model** of Chapter 3. Names can still change.

## Open it in Google Colab

There is nothing to install on your computer.

- Chapter 3: [The Ramsey model](https://colab.research.google.com/github/quarcs-lab/pymacro103/blob/main/notebooks/ch03-the-ramsey-model.ipynb), a lesson with questions
- [`pm.ramsey()`](https://colab.research.google.com/github/quarcs-lab/pymacro103/blob/main/notebooks/reference/ramsey.ipynb), every argument and every graph
- [`pm.consumption_growth_and_interest_rate()`](https://colab.research.google.com/github/quarcs-lab/pymacro103/blob/main/notebooks/reference/consumption_growth_and_interest_rate.ipynb), the Euler equation in the data

## Two forms of every model

Both forms give the same numbers and the same graphs.

**Learn:** type the equations in normal mathematics.

```python
islandia = pm.learn.ramsey("""
    α = 2/3, ρ = 0.04, n = 0.01, σ = 1, A = 1, k0 = 8
    y = A k^(1 - α)            # output per person
    r = (1 - α) A k^(-α)       # interest rate
    dk/dt = y - n k - c        # capital per person
    dc/dt = σ c (r - ρ)        # the Euler equation
""")
islandia.plot()       # the phase diagram of your own equations
islandia.check()      # do you agree with the library?
islandia.steps()      # each equation with its numbers
islandia.python()     # the same calculation with SciPy
```

You can also write alpha, rho, and sigma. The library finds the steady state, and the only first consumption that leads to it.

**Simulate:** get the results in one line.

```python
pm.ramsey(capital_share=0.4, discount_rate=0.05, k0=8).table(years=20)
```

The arguments have full names, because Greek letters change their meaning from chapter to chapter. In Chapter 3, α is the share of labor, so `capital_share` is 1 − α.

## What you can do with a model

- `.plot()` draws the main graph. The Ramsey model also has `"other paths"`, `"over time"`, `"prices"`, `"euler equation"`, and `"golden rule"`
- `.change(discount_rate=0.03)` makes a second economy, and the graphs show both
- `.change(discount_rate=0.06, lasts=10)` is a change that ends after ten years
- `.change(productivity=1.2, begins=10)` is a change that people expect in ten years
- `.table(years=20)` shows the numbers of each year
- `.simulate(discount_rate=[0.03, 0.04, 0.05])` compares several values
- `.predict(discount_rate=0.03, c="up")` compares your prediction with the result
- `.compare(...)` puts economies side by side

## True data

- `country="Bolivia"` sets the capital share, population growth, productivity, and the first capital with data of the Penn World Table 11.0
- `.plot("data")` shows the model beside the GDP per person of this country
- `.sources()` says where each number comes from
- `pm.data()` lists the tables, and `data=` takes your own table

```python
bolivia = pm.ramsey(country="Bolivia")
bolivia.sources()
bolivia.plot("data")
pm.consumption_growth_and_interest_rate(start=1980, average=5)
```

## Install it on your computer

```
pip install git+https://github.com/quarcs-lab/pymacro103
```

## How the library is checked

- The saddle path, and the shocks that end or come later, agree with two solvers of SciPy
- The browser draws the same picture as Python, at many positions of the sliders
- Every sentence of a graph is checked for the numbers in it, and every notebook runs from the first cell to the last

Run `uv sync` and `uv run pytest` for all checks.

## Credits

- The model and its notation follow Chapter 3 of [Advanced Macroeconomics: An Easy Guide](https://doi.org/10.31389/lsepress.ame), by Filipe Campante, Federico Sturzenegger, and Andrés Velasco (LSE Press, 2021, CC BY-NC 4.0). The code and the explanations of this library are new.
- Data: Penn World Table 11.0 (CC BY 4.0), and the U.S. Bureau of Economic Analysis and the Federal Reserve via FRED. The [notes on the data](src/pymacro103/datasets/README.md) have the details.
- The sister libraries are [pymacro101](https://github.com/quarcs-lab/pymacro101) for a first course and [pymacro102](https://github.com/quarcs-lab/pymacro102) for intermediate macroeconomics.

License: MIT.
