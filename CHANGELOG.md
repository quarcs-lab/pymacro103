# Changelog

## 0.2.0 (December 31, 2026)

The models of growth, Chapters 2 to 8.

- Chapter 2: `pm.solow()` in continuous time, `pm.income_since_1820()`, and `pm.convergence()`
- Chapter 3: `productivity_growth=` in `pm.ramsey()`. Without it, all numbers are the same as before
- Chapter 4: `pm.small_open_economy()` and `pm.current_account()`
- Chapter 5: `pm.human_capital()`, `pm.ak()`, `pm.learning_by_doing()`, `pm.poverty_trap()`, and `pm.long_run_growth()`
- Chapter 6: `pm.expanding_varieties()`, `pm.quality_ladder()`, `pm.semi_endogenous_growth()`, `pm.research_spending()`, and `pm.world_population()`
- Chapter 7: `pm.growth_accounting()`, `pm.development_accounting()`, and `pm.augmented_solow()`
- Chapter 8: `pm.institutions_and_income()`. Its data have no clear license, so the function downloads them and the library holds no copy
- A lesson for each chapter, a notebook for each function, and `pm.learn.` forms for all models
- Models with stocks and no jump, also with several stocks (`_flow.py`), and `.python()` programs with SciPy for them
- A correction: with depreciation, two sentences of the Ramsey graph named ρ + δ as the interest rate of the steady state. It is ρ, because r is the return after depreciation. The numbers were right

## 0.1.0 (December 31, 2026)

The first version, with one model for review.

- `pm.ramsey()` and `pm.learn.ramsey()`: the Ramsey model of Chapter 3, in one line or with typed equations
- Shocks that stay, that end after some years (`lasts=`), and that begin later (`begins=`)
- Seven graphs with sliders: phase diagram, other paths, over time, prices, Euler equation, golden rule, and the data of a country
- `pm.consumption_growth_and_interest_rate()`: the Euler equation beside the data of the United States
- `country=` for more than 180 countries, from the Penn World Table 11.0
- A solver for steady states and saddle paths that later models can share (`src/pymacro103/_flow.py`)
