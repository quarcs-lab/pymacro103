"""The words of the website that do not come from a notebook or from the help of a function."""

CHAPTER_WORDS = {
    "ch02-the-solow-model": "A lesson on the Solow model in continuous time: saving, the golden rule, better technology, and convergence in the data.",
    "ch03-the-ramsey-model": "A lesson on the Ramsey model: type its two equations, follow the saddle path, and compare the model with South Korea.",
    "ch04-the-small-open-economy": "A lesson on the small open economy: when a country should borrow, and when it should not.",
    "ch05-lasting-growth": "A lesson on lasting growth: human capital, the AK model, learning by doing, and a poverty trap.",
    "ch06-growth-from-ideas": "A lesson on growth from ideas: new goods, better goods, and ideas that become harder to find.",
    "ch07-why-some-countries-are-rich": "A lesson on growth accounting, development accounting, and the Solow model with human capital in the data.",
    "ch08-institutions-and-income": "A lesson on institutions and income: a famous instrument, and the doubts about it.",
}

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
            ("Growing technology", "With `productivity_growth`, consumption, output, and capital of a person grow in the long run. The argument has no effect when you leave it out.", 'pm.ramsey(productivity_growth=0.02, k0=5).plot("per person")'),
            ("A real country", "With `country=`, true data set the capital share, population growth, productivity, and the first capital.", 'korea = pm.ramsey(country="South Korea", start=1970)\nkorea.plot("data")'),
            ("Where the numbers come from", "No statistical office measures the discount rate or the intertemporal elasticity. They keep the usual values of the library, and you can move them.", "korea.sources()"),
            ("Type the model yourself", "The same model in normal mathematics. The numbers and the graphs are the same.", 'islandia = pm.learn.ramsey("""\n    α = 2/3, ρ = 0.04, n = 0.01, σ = 1, A = 1, k0 = 8\n    y = A k^(1 - α)            # output per person\n    r = (1 - α) A k^(-α)       # interest rate\n    dk/dt = y - n k - c        # capital per person\n    dc/dt = σ c (r - ρ)        # the Euler equation\n""")\nislandia.steps()'),
            ("Are your equations right?", "`.check()` compares each line with the library, also with other numbers.", "islandia.check()"),
            ("The numbers of each year", "", "pm.ramsey(k0=8).table(years=10)"),
        ],
        "end": "## Limits of this version\n\n- Without `productivity_growth`, no line of the model grows in the long run, as in the source book. With it, k, c, and y count per effective worker\n- Without `depreciation_rate`, capital does not wear out, as in the source book. With a country, depreciation is 5 percent, the rate with which its capital is estimated\n- Years are whole numbers in the tables and the sliders. Between them, time is continuous\n\n## Source\n\nThe model and its notation follow Chapter 3 of [Advanced Macroeconomics: An Easy Guide](https://doi.org/10.31389/lsepress.ame), by Filipe Campante, Federico Sturzenegger, and Andrés Velasco (LSE Press, 2021, CC BY-NC 4.0). The code and the words are new.",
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

# The other functions: a title, a question, and the idea. Their graphs and examples come from the help of the function.
WORDS = {
    "solow": ("The Solow model", "Can more machines alone make a country rich?", "People save a fixed part of their income, and savings become machines. Each new machine adds less than the one before, so growth ends in a steady state. Only better technology keeps it alive.\n\nTime is continuous here. In [pymacro102](https://quarcs-lab.github.io/pymacro102/), capital changes once a year. Both have the same steady state."),
    "small_open_economy": ("The small open economy", "When should a country borrow?", "A small country takes the interest rate of the world as given. So investment does not wait for the saving of the country, and consumption depends on all future income. A bad time that ends is a reason to borrow. A bad time that stays is not."),
    "human_capital": ("Human capital", "How much do schools add?", "People save in two forms: machines, and knowledge. Both together have a large share in income, so differences in saving explain larger differences in income, and the way to the steady state is longer. With `human_capital_share=None`, both shares add up to 1, and growth never ends."),
    "ak": ("The AK model", "Can growth go on forever?", "Here, capital never becomes less useful. So a change of saving is a change of growth, forever, and there is no transition."),
    "learning_by_doing": ("Learning by doing", "Why does the market save too little?", "Each firm learns from the machines of all others, and nobody is paid for that. So the market grows more slowly than it could, and a subsidy can repair this."),
    "poverty_trap": ("A poverty trap", "Can two equal countries end in two places?", "Modern production pays only above a threshold. So this economy has two steady states that attract it, and a border between them. A program for some years can change the future forever, when it lasts long enough."),
    "expanding_varieties": ("More kinds of goods", "Who pays for new ideas?", "Researchers invent new goods, and a patent lets them sell above their cost. Each idea helps all later researchers for free, so the market always has too little research in this model. Larger economies grow faster, and this is the scale effect."),
    "quality_ladder": ("Better goods", "When is there too much innovation?", "Each new version of a good replaces the old one, and the old firm loses its market. A new firm is not paid for what later firms build on its idea, and it also takes the profits of the old firm. So the market can have too little research, or too much."),
    "semi_endogenous_growth": ("Ideas that become harder to find", "Does growth need more people?", "When new ideas become harder to find, more research raises growth only for some time. In the long run, growth depends on how fast the number of researchers grows."),
    "growth_accounting": ("Growth accounting", "Where did growth come from?", "Output grows with capital, with labor, and with something that nobody sees directly: total factor productivity. It is what is left when all other parts are counted."),
    "development_accounting": ("Development accounting", "Why is one country richer than another?", "The same method compares two countries in one year. Output per worker is a product of three parts: capital relative to output, human capital, and productivity."),
    "augmented_solow": ("The Solow model with human capital in the data", "Does the Solow model fit the data?", "In the steady state, income depends on investment, population growth, and schooling. This function estimates the equation with open data, and puts the published estimates beside the new ones."),
    "institutions_and_income": ("Institutions and income", "Do institutions make countries rich?", "Good institutions and high income go together. The mortality of European settlers, long ago, serves as an instrument to find what causes what.\n\nThe data of the paper have no clear license. So the library has no copy, this page shows only pictures, and the function loads the data when you run it."),
    "income_since_1820": ("Income since 1820", "When did growth begin, and who grew?", "Two centuries of income per person on a ratio scale, on which a straight line is constant growth."),
    "convergence": ("Convergence", "Do poor countries catch up?", "The model says that a country grows fast when it is far below its **own** steady state. It does not say that all poor countries grow faster."),
    "current_account": ("The current account", "Which countries save more than they invest?", "The difference between saving and investment is the current account. This page puts all three side by side."),
    "long_run_growth": ("Growth in the long run", "Does growth last?", "Models of lasting growth want to explain why some countries grew at almost the same rate for more than a century."),
    "research_spending": ("Spending on research", "Does more research bring faster growth?", "Research spending rose in many countries, and productivity did not grow faster. Models of ideas have to explain this."),
    "world_population": ("World population", "Did more people mean more ideas?", "For thousands of years, population grew faster when there were more people. After about 1960, this ended."),
}
CHAPTERS = [  # the lesson of each chapter, and its functions
    ("ch02-the-solow-model", "2. The Solow model", ["solow", "income_since_1820", "convergence"]),
    ("ch03-the-ramsey-model", "3. The Ramsey model", ["ramsey", "consumption_growth_and_interest_rate"]),
    ("ch04-the-small-open-economy", "4. The small open economy", ["small_open_economy", "current_account"]),
    ("ch05-lasting-growth", "5. Lasting growth", ["human_capital", "ak", "learning_by_doing", "poverty_trap", "long_run_growth"]),
    ("ch06-growth-from-ideas", "6. Growth from ideas", ["expanding_varieties", "quality_ladder", "semi_endogenous_growth", "research_spending", "world_population"]),
    ("ch07-why-some-countries-are-rich", "7. Why some countries are rich", ["growth_accounting", "development_accounting", "augmented_solow"]),
    ("ch08-institutions-and-income", "8. Institutions and income", ["institutions_and_income"]),
]
