"""The words of the website that do not come from a notebook or from the help of a function."""

CHAPTER_WORDS = "A lesson on the Ramsey model: type its two equations, follow the saddle path, and compare the model with South Korea."

MODELS = {
    "ramsey": {
        "title": "The Ramsey model",
        "question": "How much of its income should an economy save, and what does it do when the future changes?",
        "idea": (
            "In the Ramsey model, households choose their consumption for all years to come. They compare the interest rate with their own discount rate. Capital is a stock, so it changes slowly. Consumption can jump, and it jumps to the only path that leads to the steady state, the **saddle path**.\n\n"
            "Be careful with α. In Chapter 3 it is the share of **labor** in income, and in most other chapters it is the share of capital. In the code, the argument has the full name `capital_share`, which is 1 − α here."
        ),
        "parts": [
            ("The phase diagram", "Capital starts at a third of its steady state. **Predict:** does consumption rise or fall on the way? Then press **Play**.", "pm.ramsey(k0=8).plot()"),
            ("The equations", "The library writes the model as the book does. The jump of consumption has no formula, so the line `c = ?` asks the computer for it.", "pm.ramsey(k0=8).equations()"),
            ("A change, step by step", "People become more patient. First a line shifts, then consumption jumps, and only then does the economy move. Press **Next**.", "pm.ramsey().change(discount_rate=0.03).plot(steps=True)"),
            ("A change that ends", "Everybody knows that the change ends in ten years. **Predict:** does consumption jump more or less than after a change that stays?", "pm.ramsey().change(discount_rate=0.06, lasts=10).plot()"),
            ("News about the future", "A better technology comes in ten years. The economy moves today.", 'pm.ramsey().change(productivity=1.2, begins=10).plot("over time")'),
            ("Why there is only one path", "Move **c(0)**. A little too much, and capital runs out. A little too little, and people save for a future that they never enjoy.", 'pm.ramsey(k0=8).plot("other paths")'),
            ("The market economy", "Firms pay each factor its marginal product. After a war, capital is scarce.", 'pm.ramsey().change(k0=12).plot("prices")'),
            ("The Euler equation", "Consumption grows as long as an investment pays more than the discount rate.", 'pm.ramsey(k0=8).plot("euler equation")'),
            ("The golden rule", "The steady state that people choose, beside the one with the highest consumption.", 'pm.ramsey().plot("golden rule")'),
            ("A real country", "With `country=`, true data set the capital share, population growth, productivity, and the first capital.", 'korea = pm.ramsey(country="South Korea", start=1970)\nkorea.plot("data")'),
            ("Where the numbers come from", "No statistical office measures the discount rate or the intertemporal elasticity. They keep the usual values of the library, and you can move them.", "korea.sources()"),
            ("Type the model yourself", "The same model in normal mathematics. The numbers and the graphs are the same.", 'islandia = pm.learn.ramsey("""\n    α = 2/3, ρ = 0.04, n = 0.01, σ = 1, A = 1, k0 = 8\n    y = A k^(1 - α)            # output per person\n    r = (1 - α) A k^(-α)       # interest rate\n    dk/dt = y - n k - c        # capital per person\n    dc/dt = σ c (r - ρ)        # the Euler equation\n""")\nislandia.steps()'),
            ("Are your equations right?", "`.check()` compares each line with the library, also with other numbers.", "islandia.check()"),
            ("The numbers of each year", "", "pm.ramsey(k0=8).table(years=10)"),
        ],
        "end": "## Limits of this version\n\n- There is no growth of productivity over the years, so no line of the model grows in the long run\n- Without `depreciation_rate`, capital does not wear out, as in the source book. With a country, depreciation is 5 percent, the rate with which its capital is estimated\n- Years are whole numbers in the tables and the sliders. Between them, time is continuous\n\n## Source\n\nThe model and its notation follow Chapter 3 of [Advanced Macroeconomics: An Easy Guide](https://doi.org/10.31389/lsepress.ame), by Filipe Campante, Federico Sturzenegger, and Andrés Velasco (LSE Press, 2021, CC BY-NC 4.0). The code and the words are new.",
    },
    "consumption_growth_and_interest_rate": {
        "title": "Consumption growth and the interest rate",
        "question": "Does consumption grow faster when the real interest rate is high?",
        "idea": "The Euler equation says ċ/c = σ (r − ρ). If it holds year by year, the points of the data lie on a line that rises with the slope σ. This page puts the equation beside the data of the United States.",
        "parts": [
            ("Every year since 1947", "**Predict:** how close do the points come to the line?", "pm.consumption_growth_and_interest_rate()"),
            ("Averages over five years", "Averages leave out the noise of single years.", "pm.consumption_growth_and_interest_rate(start=1980, average=5)"),
            ("The numbers behind the graph", "", 'pm.data("united states").tail(6)'),
        ],
        "end": "## What the data cannot say\n\n- The dotted line describes the data. It is no estimate of σ, because consumption and the interest rate react to the same news\n- Many people cannot borrow, and the future is not certain. The simple Euler equation knows neither\n- The interest rate is the one of Treasury bills with 3 months, and not the return of capital in the model",
    },
}
