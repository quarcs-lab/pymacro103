# pymacro103

Models of advanced macroeconomics, in Python. This library is the companion of the book Advanced Macroeconomics: An Interactive Python Approach (Macro 103) by Carlos Mendez, for master's students in economics, development, and public policy.

Every graph has a slider for each parameter, so you can move an economy and watch what happens.

```python
import pymacro103 as pm

pm.solow().change(saving_rate=0.3).plot(steps=True)                    # people save more, step by step
pm.ramsey(k0=8).plot()                                                 # the phase diagram of the Ramsey model
pm.small_open_economy().change(productivity=0.9, lasts=5).plot()       # a bad time that ends: the country borrows
pm.poverty_trap().change(saving_rate=0.3, lasts=25).plot("over time")  # a big effort that changes the future
pm.development_accounting(country="Bolivia").plot()                    # why is output per worker lower?
```

This version has the models of growth. Names can still change.

## The lessons in Google Colab

Each lesson asks questions, and there is nothing to install on your computer.

- Chapter 2: [The Solow model](https://colab.research.google.com/github/quarcs-lab/pymacro103/blob/main/notebooks/ch02-the-solow-model.ipynb)
- Chapter 3: [The Ramsey model](https://colab.research.google.com/github/quarcs-lab/pymacro103/blob/main/notebooks/ch03-the-ramsey-model.ipynb)
- Chapter 4: [The small open economy](https://colab.research.google.com/github/quarcs-lab/pymacro103/blob/main/notebooks/ch04-the-small-open-economy.ipynb)
- Chapter 5: [Lasting growth](https://colab.research.google.com/github/quarcs-lab/pymacro103/blob/main/notebooks/ch05-lasting-growth.ipynb)
- Chapter 6: [Growth from ideas](https://colab.research.google.com/github/quarcs-lab/pymacro103/blob/main/notebooks/ch06-growth-from-ideas.ipynb)
- Chapter 7: [Why are some countries rich?](https://colab.research.google.com/github/quarcs-lab/pymacro103/blob/main/notebooks/ch07-why-some-countries-are-rich.ipynb)
- Chapter 8: [Institutions and income](https://colab.research.google.com/github/quarcs-lab/pymacro103/blob/main/notebooks/ch08-institutions-and-income.ipynb)

## All functions

Every function has a notebook of its own, with every argument and every graph.

Models:

- [`pm.solow()`](https://colab.research.google.com/github/quarcs-lab/pymacro103/blob/main/notebooks/reference/solow.ipynb): saving, the golden rule, and convergence, in continuous time
- [`pm.ramsey()`](https://colab.research.google.com/github/quarcs-lab/pymacro103/blob/main/notebooks/reference/ramsey.ipynb): how much an economy should save
- [`pm.small_open_economy()`](https://colab.research.google.com/github/quarcs-lab/pymacro103/blob/main/notebooks/reference/small_open_economy.ipynb): when a country should borrow
- [`pm.human_capital()`](https://colab.research.google.com/github/quarcs-lab/pymacro103/blob/main/notebooks/reference/human_capital.ipynb): machines and knowledge
- [`pm.ak()`](https://colab.research.google.com/github/quarcs-lab/pymacro103/blob/main/notebooks/reference/ak.ipynb): growth that never ends
- [`pm.learning_by_doing()`](https://colab.research.google.com/github/quarcs-lab/pymacro103/blob/main/notebooks/reference/learning_by_doing.ipynb): firms that learn from each other
- [`pm.poverty_trap()`](https://colab.research.google.com/github/quarcs-lab/pymacro103/blob/main/notebooks/reference/poverty_trap.ipynb): two equal countries that end in two places
- [`pm.expanding_varieties()`](https://colab.research.google.com/github/quarcs-lab/pymacro103/blob/main/notebooks/reference/expanding_varieties.ipynb): new kinds of goods
- [`pm.quality_ladder()`](https://colab.research.google.com/github/quarcs-lab/pymacro103/blob/main/notebooks/reference/quality_ladder.ipynb): better goods, and creative destruction
- [`pm.semi_endogenous_growth()`](https://colab.research.google.com/github/quarcs-lab/pymacro103/blob/main/notebooks/reference/semi_endogenous_growth.ipynb): ideas that become harder to find
- [`pm.growth_accounting()`](https://colab.research.google.com/github/quarcs-lab/pymacro103/blob/main/notebooks/reference/growth_accounting.ipynb): where growth came from
- [`pm.development_accounting()`](https://colab.research.google.com/github/quarcs-lab/pymacro103/blob/main/notebooks/reference/development_accounting.ipynb): why one country is richer than another

True data:

- [`pm.income_since_1820()`](https://colab.research.google.com/github/quarcs-lab/pymacro103/blob/main/notebooks/reference/income_since_1820.ipynb): two centuries of income per person
- [`pm.convergence()`](https://colab.research.google.com/github/quarcs-lab/pymacro103/blob/main/notebooks/reference/convergence.ipynb): do poor countries catch up?
- [`pm.consumption_growth_and_interest_rate()`](https://colab.research.google.com/github/quarcs-lab/pymacro103/blob/main/notebooks/reference/consumption_growth_and_interest_rate.ipynb): the Euler equation in the data
- [`pm.current_account()`](https://colab.research.google.com/github/quarcs-lab/pymacro103/blob/main/notebooks/reference/current_account.ipynb): saving, investment, and foreign lending
- [`pm.long_run_growth()`](https://colab.research.google.com/github/quarcs-lab/pymacro103/blob/main/notebooks/reference/long_run_growth.ipynb): does growth last?
- [`pm.research_spending()`](https://colab.research.google.com/github/quarcs-lab/pymacro103/blob/main/notebooks/reference/research_spending.ipynb): does more research bring faster growth?
- [`pm.world_population()`](https://colab.research.google.com/github/quarcs-lab/pymacro103/blob/main/notebooks/reference/world_population.ipynb): 12,000 years of people and ideas
- [`pm.augmented_solow()`](https://colab.research.google.com/github/quarcs-lab/pymacro103/blob/main/notebooks/reference/augmented_solow.ipynb): the regressions of Mankiw, Romer, and Weil (1992) with new data
- [`pm.institutions_and_income()`](https://colab.research.google.com/github/quarcs-lab/pymacro103/blob/main/notebooks/reference/institutions_and_income.ipynb): the regressions of Acemoglu, Johnson, and Robinson (2001)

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

- `.plot()` draws the main graph, and `.graphs` lists the others, such as `"over time"`
- `.change(discount_rate=0.03)` makes a second economy, and the graphs show both
- `.change(discount_rate=0.06, lasts=10)` is a change that ends after ten years
- `.change(productivity=1.2, begins=10)` is a change that people expect in ten years
- `.table(years=20)` shows the numbers of each year
- `.simulate(discount_rate=[0.03, 0.04, 0.05])` compares several values
- `.predict(discount_rate=0.03, c="up")` compares your prediction with the result
- `.compare(...)` puts economies side by side

## True data

- `country="Bolivia"` sets the numbers of a model with true data, for example the capital share, the saving rate, population growth, and the first capital
- `.plot("data")` shows the model beside the GDP per person of this country
- `.sources()` says where each number comes from
- `pm.data()` lists the tables, and `data=` takes your own table

```python
bolivia = pm.ramsey(country="Bolivia")
bolivia.sources()
bolivia.plot("data")
pm.convergence("OECD")
pm.current_account("Bolivia")
```

## Install it on your computer

```
pip install git+https://github.com/quarcs-lab/pymacro103
```

## How the library is checked

- Every model agrees with a calculation that does not use the library: a known formula, a solver of SciPy, or a budget added up by hand
- The regressions agree with statsmodels, and with the published numbers where the same data exist
- The browser draws the same picture as Python, at many positions of the sliders
- Every sentence of a graph is checked for the numbers in it, and every notebook runs from the first cell to the last

Run `uv sync` and `uv run pytest` for all checks.

## Credits

- The models and their notation follow Chapters 2 to 7 of [Advanced Macroeconomics: An Easy Guide](https://doi.org/10.31389/lsepress.ame), by Filipe Campante, Federico Sturzenegger, and Andrés Velasco (LSE Press, 2021, CC BY-NC 4.0). The code and the explanations of this library are new.
- Data: Penn World Table 11.0, Maddison Project Database 2023, and World Bank (all CC BY 4.0), U.S. Census Bureau, and the U.S. Bureau of Economic Analysis and the Federal Reserve via FRED. The [notes on the data](src/pymacro103/datasets/README.md) have the details.
- The sister libraries are [pymacro101](https://github.com/quarcs-lab/pymacro101) for a first course and [pymacro102](https://github.com/quarcs-lab/pymacro102) for intermediate macroeconomics.

License: MIT.
