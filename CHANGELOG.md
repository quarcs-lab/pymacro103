# Changelog

## 0.1.0 (December 31, 2026)

The first version, with one model for review.

- `pm.ramsey()` and `pm.learn.ramsey()`: the Ramsey model of Chapter 3, in one line or with typed equations
- Shocks that stay, that end after some years (`lasts=`), and that begin later (`begins=`)
- Seven graphs with sliders: phase diagram, other paths, over time, prices, Euler equation, golden rule, and the data of a country
- `pm.consumption_growth_and_interest_rate()`: the Euler equation beside the data of the United States
- `country=` for more than 180 countries, from the Penn World Table 11.0
- A solver for steady states and saddle paths that later models can share (`src/pymacro103/_flow.py`)
