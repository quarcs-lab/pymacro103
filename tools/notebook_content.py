"""The words and the code of the notebooks. The explanations are written for this library, and they credit the book on which the course builds."""

import re

import pymacro103 as pm

REPOSITORY = "https://github.com/quarcs-lab/pymacro103"
SOURCE_BOOK = "https://doi.org/10.31389/lsepress.ame"
CREDIT = (
    f"The model and its notation follow Chapter 3 of [Advanced Macroeconomics: An Easy Guide]({SOURCE_BOOK}), by Filipe Campante, Federico Sturzenegger, "
    "and Andrés Velasco (LSE Press, 2021, CC BY-NC 4.0). The words and the code of this notebook are new."
)
HOW = (
    "**How to use this notebook.** Press the ▶ button at the left of each gray cell, from top to bottom. Read the question first, write down your prediction, "
    "and only then run the cell and move a slider. After that, open **What happened?**"
)
AGAIN = "The first cell takes about half a minute. If you see an error, choose **Runtime** and then **Restart session and run all**."


def badge(name: str) -> str:
    return f"[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/quarcs-lab/pymacro103/blob/main/notebooks/{name}.ipynb)"


def told(words: str, title: str = "What happened?") -> str:
    """An explanation that stays closed until a student opens it."""
    return f"<details>\n<summary><b>{title}</b></summary>\n\n{words.strip()}\n\n</details>"


def code(source: str) -> tuple[str, str]:
    return ("python", source)


TYPED = '''islandia = pm.learn.ramsey("""
    α = 2/3                      # labor share, so capital earns 1 - α
    ρ = 0.04                     # discount rate
    n = 0.01                     # population growth
    σ = 1                        # intertemporal elasticity
    A = 1                        # productivity
    k0 = 8                       # capital per person in year 0

    y = A k^(1 - α)              # output per person
    r = (1 - α) A k^(-α)         # interest rate
    dk/dt = y - n k - c          # capital per person
    dc/dt = σ c (r - ρ)          # the Euler equation
""")'''

def _korea() -> str:
    text = pm.ramsey(country="South Korea", start=1970, productivity_growth=0.04).plot("data").text
    return re.search(r"In 2023, it predicts ([\d.]+) thousand", text)[1]


KOREA_GROWS = (
    f"Now the model predicts {_korea()} thousand dollars for each person in 2023, and the data say 56.3. In the long run, consumption, output, and capital of a person all grow by 4 percent a year. This is a description, and no explanation: "
    "the model does not say where the 4 percent come from. Chapters 5 and 6 ask this question."
)
CHAPTER = "ch03-the-ramsey-model"
RAMSEY = [
    f"""# The Ramsey model: how much should an economy save?

{badge(CHAPTER)}

*A companion to Chapter 3 of the book Advanced Macroeconomics: An Interactive Python Approach, by Carlos Mendez.*

In the Solow model, people save a fixed part of their income. In the Ramsey model, they choose. They compare consumption today with consumption tomorrow, and this choice decides how fast an economy grows. In this notebook you type the two equations of the model, watch the economy jump to its saddle path, and compare the model with a real country.

{HOW}""",
    code("INSTALL"),
    AGAIN,
    r"""## 1. The model in two equations

The derivation stands in the book. Here, we begin with its result. Two equations of motion hold the whole model:

$$\dot{k} = A\,k^{1-\alpha} - n\,k - c$$

$$\dot{c} = \sigma\,c\,\left[(1-\alpha)\,A\,k^{-\alpha} - \rho\right]$$

- The first one is the **budget of the economy**. Output per person that is not consumed becomes capital, and new people need capital too.
- The second one is the **Euler equation**. Consumption grows when an investment pays more than the discount rate $\rho$.

Be careful with $\alpha$: in this chapter it is the share of **labor** in income, so the share of capital is $1-\alpha$. There is no depreciation, as in the source book.

Now type the model. A space means "times", ^ means "to the power of", and dk/dt is the change of k over time. The words after # say what a letter means.""",
    code(TYPED + "\n\nislandia.equations()"),
    r"""You typed no equation for the level of consumption. The computer finds it. It searches for the only first consumption that leads to the steady state, and this is what the **transversality condition** demands.

**Predict:** capital per person is 8 in year 0. Does it grow or fall?""",
    code("islandia.steps()"),
    told(
        "Output per person is 2, and people consume 1.34 of it. So capital grows by 0.583 a year. An investment pays 8.33 percent, which is more than the discount rate of 4 percent. "
        "So consumption grows too. In the steady state, capital per person is 24.06, and consumption is 2.65."
    ),
    r"""## 2. The phase diagram

This is the graph of your equations. On the blue curve, capital stands still ($\dot{k} = 0$). On the black line, consumption stands still ($\dot{c} = 0$). The gray arrows say where the economy goes in each part of the picture.

**Predict:** where on the picture is the steady state?

**Try this:** press **Play** and follow the point. Then move **k₀** to the right of the black line, and press **Play** again.""",
    code("islandia.plot()"),
    told(
        "The two lines cross in the steady state. Below it, the economy moves up along the purple saddle path: capital and consumption grow together. Above it, people have more capital than they want, so they "
        "consume a part of it, and both fall. The economy comes close quickly at first and slowly later. Near the steady state, half of the rest needs 16.8 years."
    ),
    r"""## 3. Why only one path is right

Every path in the next graph obeys both of your equations. Only one of them is possible for ever and also wastes nothing.

**Predict:** what happens when people consume a little more than the saddle path says? And a little less?

**Try this:** move **c(0)**, your first consumption. Try to hit the steady state exactly.""",
    code('islandia.plot("other paths")'),
    told(
        r"""With too much consumption, the path turns to the left. Capital runs out, and then nobody can consume. With too little, the path goes to the right. People collect more and more capital and enjoy less and less of it.

It is almost impossible to stay on the saddle path by hand, because one eigenvalue of the model is above zero ($\lambda_2 = 0.0712$). It makes every small mistake larger from year to year. The other one is below zero ($\lambda_1 = -0.0412$), and it says how fast the economy comes closer along the saddle path."""
    ),
    r"""## 4. People become more patient

The second form of the library writes the same model in one line. `pm.ramsey()` begins in the steady state, and `.change()` makes a second economy. The dashed lines show the economy before the change.

The discount rate falls from 4 to 3 percent, for ever.

**Predict:** which of the two lines shifts? Does consumption rise or fall in the first year?

**Try this:** press **Next** below the graph, and read each step.""",
    code("pm.ramsey().change(discount_rate=0.03).plot(steps=True)"),
    told(
        r"""The line $\dot{c} = 0$ shifts to the right, because patient people accept a lower interest rate. The line $\dot{k} = 0$ stays.

Capital cannot jump. So the only thing that can happen at once is a jump of consumption, from 2.65 down to 2.26, onto the new saddle path. This jump is no movement along a line, and no time passes. After it, no line shifts any more. The economy moves along the saddle path to the new steady state, with a capital of 37.04 and a consumption of 2.96."""
    ),
    """The next graph shows the same change over the years.

**Predict:** which of the four lines jumps in year 0?""",
    code('pm.ramsey().change(discount_rate=0.03).plot("over time")'),
    told(
        "Consumption and the saving rate jump. Capital and output do not. People consume less than before for 26 years, and more than before in all the years after that. "
        "Being patient has a price at the beginning."
    ),
    r"""## 5. A change that ends, and a change that comes later

People look ahead in this model. So it matters if they know that a change ends, or that one is coming.

First, people become impatient for ten years: the discount rate rises to 6 percent, and in year 10 it is back at 4 percent. Everybody knows this from the start.

**Predict:** does consumption jump by more or by less than after a change that stays?""",
    code("pm.ramsey().change(discount_rate=0.06, lasts=10).plot(steps=True)"),
    told(
        "Consumption jumps from 2.65 to 3.04, and not to 3.35, the point on the saddle path of the new lines. Capital falls to 22.41 in year 10. Exactly in this year, the economy arrives at the old saddle path, and it returns to where it began. "
        "There is no second jump in year 10. Everybody sees the end of the change coming, and nobody waits for a jump that can be avoided."
    ),
    """Now the news of the day: a better technology comes in ten years, and productivity rises by 20 percent.

**Predict:** what happens to capital in the ten years before the technology is there?""",
    code('pm.ramsey().change(productivity=1.2, begins=10).plot("over time")'),
    told(
        "People feel richer today, so consumption jumps from 2.65 to 2.77. But the technology is not there yet, so they use up a part of the capital, which falls to 22.48. In year 10, output jumps, and consumption does not. "
        "Only then does capital grow, up to 31.62. A model without foresight, such as the one of Solow, has none of this."
    ),
    r"""## 6. The market does the same

Until now, it looked as if one planner decided for everybody. In a market economy, firms rent capital and pay each factor its marginal product: $r = (1-\alpha) A k^{-\alpha}$ and $w = y - r k$. Households see these prices and choose the same path.

A war destroys half of the capital.

**Predict:** who gains, the owners of the capital that is left or the workers?""",
    code('pm.ramsey().change(k0=12).plot("prices")'),
    told(
        "Capital is scarce after the war, so the interest rate rises from 4 to 6.36 percent. Workers have fewer machines, and the wage falls from 1.92 to 1.53. As capital grows back, both prices return."
    ),
    r"""## 7. The golden rule, and why nobody chooses it

Which capital gives the highest consumption for ever? The **golden rule** says $f'(k_G) = n$. The households of this model stop earlier, at $f'(k^*) = \rho$, the **modified golden rule**.

**Predict:** consumption would be 45 percent higher at the golden rule. Why do people not go there?""",
    code('pm.ramsey().plot("golden rule")'),
    told(
        r"The way there needs many years of low consumption. With $\rho > n$, the gain of later is not worth the loss of today. When you move $\rho$ towards $n$, the two points come together. A Ramsey economy never saves too much, and this is different in the overlapping generations model."
    ),
    """## 8. A real country

With `country=`, true data set the capital share, population growth, productivity, and the first capital. The discount rate and the intertemporal elasticity keep the usual values of the library, because no statistical office measures them.

South Korea was poor in 1970, and it is rich today.

**Predict:** how much of its growth can the model explain with more capital alone?""",
    code('korea = pm.ramsey(country="South Korea", start=1970)\nkorea.plot("data")'),
    told(
        "The model starts at 2.47 thousand dollars for each person in 1970, as the data do. For 2023 it predicts 7.72, and the data say 56.3. So more capital explains a growth by a factor of 3, and the rest needs something that is not in the model: "
        "better technology, better education, and better institutions. The capital share of the data also measures the income of people who work for themselves with an error, so try other values with the slider."
    ),
    r"""So let technology grow too. With `productivity_growth=`, the letter $k$ means capital **per effective worker**, and the Euler equation in this form is $\dot{c}/c = \sigma (r - \rho) - g$. The argument has no effect when you leave it out.

**Predict:** technology grows by 4 percent a year. Is this enough for South Korea?""",
    code('korea = pm.ramsey(country="South Korea", start=1970, productivity_growth=0.04)\nkorea.plot("data")'),
    code('korea.plot("per person")'),
    told(KOREA_GROWS),
    """`.sources()` says where each number comes from. You can use any country, and the years `start` and `end`.""",
    code("korea.sources()"),
    r"""## 9. The Euler equation in the data

The Euler equation says $\dot{c}/c = \sigma\,(r - \rho)$: consumption grows faster when the interest rate is high. Each point of the next graph is one year in the United States.

**Predict:** do the points lie on a line that rises?""",
    code("pm.consumption_growth_and_interest_rate()"),
    told(
        "Almost not. The line of least squares has a slope of 0.08, and the interest rate explains 1 percent of the differences between the years. This does not mean that people never look ahead. The interest rate and consumption react to the same news, "
        "many people cannot borrow, and the future is not certain. The chapters on consumption come back to this."
    ),
    """## 10. Your turn

1. Copy the cell with your equations, and leave out `- n k`. Then run `.check()`. What does the library say?
2. Make people care more about a smooth consumption: `pm.ramsey(k0=8).change(intertemporal_elasticity=0.3).plot()`. Why does consumption jump up, and why does the economy need more time?
3. Add depreciation: `pm.ramsey(depreciation_rate=0.05)`. What happens to the saving rate of the steady state?
4. Choose your own country, and compare the model with the data. Which part of its growth stays without an explanation?

The next two cells help you with the first one. A wrong line is a good way to learn, because the graph shows what it would mean.""",
    code('wrong = pm.learn.ramsey("""\n    α = 2/3, ρ = 0.04, n = 0.01, σ = 1, A = 1, k0 = 8\n    y = A k^(1 - α)\n    r = (1 - α) A k^(-α)\n    dk/dt = y - c\n    dc/dt = σ c (r - ρ)\n""")\nwrong.check()'),
    """`.python()` writes the whole calculation as a program with SciPy, without this library. You can copy it into a new cell and change it.""",
    code("islandia.python()"),
    f"""## Sources

- {CREDIT}
- Country data: Penn World Table 11.0 (Feenstra, Inklaar, and Timmer 2015), CC BY 4.0.
- Data of the United States: U.S. Bureau of Economic Analysis and Board of Governors of the Federal Reserve System, via FRED.
- The library: [pymacro103]({REPOSITORY}), MIT license.""",
]

REFERENCE_RAMSEY = [
    f"""# pm.ramsey()

{badge("reference/ramsey")}

The Ramsey model of Chapter 3, with every argument and every graph. For a lesson with questions, open [the notebook of the chapter](https://colab.research.google.com/github/quarcs-lab/pymacro103/blob/main/notebooks/{CHAPTER}.ipynb).""",
    code("INSTALL"),
    """## The arguments

- `capital_share`: the part of income that goes to capital, 1 − α. Without it: 1/3
- `labor_share`: α of this chapter. Write it in the place of `capital_share` if you like
- `discount_rate`: ρ. Without it: 0.04. It has to be higher than population growth
- `population_growth`: n. Without it: 0.01
- `intertemporal_elasticity`: σ. Without it: 1
- `productivity`: A. Without it: 1
- `productivity_growth`: g, the growth of technology a year. Without it, technology stays as it is, as in the source book
- `k0`: capital per person in year 0. Without it, the economy begins in its steady state
- `depreciation_rate`: δ. Without it, there is no depreciation, as in the source book
- `name`: the name of the economy
- `country`, `start`, `end`, `data`: true data for a real country, or your own table""",
    code("islandia = pm.ramsey(capital_share=1/3, discount_rate=0.04, population_growth=0.01, intertemporal_elasticity=1, productivity=1, k0=8)\nislandia"),
    "All equations of the model, in the notation of the book:",
    code("islandia.equations()"),
    "## The graphs\n\nThe phase diagram is the main one. Press **Play**, or move a slider and press **Step by step**.",
    code("islandia.plot()"),
    "Paths with another first consumption, which do not lead to the steady state:",
    code('islandia.plot("other paths")'),
    "Capital, consumption, output, and the saving rate over the years:",
    code('islandia.plot("over time")'),
    "The interest rate and the wage in the market economy:",
    code('islandia.plot("prices")'),
    "The growth rate of consumption at every capital stock:",
    code('islandia.plot("euler equation")'),
    "The steady state beside the golden rule:",
    code('islandia.plot("golden rule")'),
    "Your own graph of two letters of the model:",
    code('islandia.plot(x="ρ", y="k*")'),
    "## Changes\n\nA change that stays, one that ends, and one that begins later. Everybody knows the years from the start.",
    code("pm.ramsey().change(discount_rate=0.03).plot(steps=True)"),
    code("pm.ramsey().change(discount_rate=0.06, lasts=10).plot(steps=True)"),
    code("pm.ramsey().change(productivity=1.2, begins=10).plot(steps=True)"),
    "## Numbers\n\nThe path over the years, several values of one parameter, and two economies side by side:",
    code("islandia.table(years=10)"),
    code("islandia.simulate(discount_rate=[0.03, 0.04, 0.05])"),
    code('pm.ramsey(name="Mainland", discount_rate=0.03).compare(pm.ramsey())'),
    "Write down what you expect, and the library compares it with the result:",
    code('pm.ramsey().predict(discount_rate=0.03, c="up")'),
    "## Depreciation",
    code("pm.ramsey(depreciation_rate=0.05, k0=2).plot()"),
    r"## Growing technology" + "\n\n" + r"With `productivity_growth`, the letters $k$, $c$, and $y$ count per effective worker, and one more graph shows them per person.",
    code('pm.ramsey(productivity_growth=0.02, k0=5).plot()'),
    code('pm.ramsey(productivity_growth=0.02, k0=5).plot("per person")'),
    "## True data",
    code('bolivia = pm.ramsey(country="Bolivia")\nbolivia.plot("data")'),
    code("bolivia.sources()"),
    "## The same model, typed by you",
    code(TYPED + "\n\nislandia.plot()"),
    code("islandia.check()"),
    code("islandia.python()"),
    f"## Source\n\n{CREDIT} Country data: Penn World Table 11.0, CC BY 4.0.",
]

DATA_NAME = "reference/consumption_growth_and_interest_rate"
REFERENCE_DATA = [
    f"""# pm.consumption_growth_and_interest_rate()

{badge(DATA_NAME)}

The Euler equation of Chapter 3 beside the data of the United States: does consumption grow faster when the real interest rate is high?""",
    code("INSTALL"),
    """## The arguments

- `start`, `end`: the first and the last year, from 1947 on
- `average`: the number of years behind each point. Without it: 1
- `intertemporal_elasticity`: σ, the slope of the line of the model. Without it: 1
- `discount_rate`: ρ in percent. Without it, the line runs through the average of all points""",
    code("pm.consumption_growth_and_interest_rate()"),
    "Only the years since 1980, in averages over five years:",
    code("pm.consumption_growth_and_interest_rate(start=1980, average=5)"),
    "Your own line, with σ = 0.5 and ρ = 1 percent:",
    code("pm.consumption_growth_and_interest_rate(intertemporal_elasticity=0.5, discount_rate=1)"),
    "The numbers behind the graph, by quarter:",
    code('pm.data("united states").tail(8)'),
    """## How the numbers are made

- Growth compares the average consumption per person of a year with the one of the next year.
- The real interest rate is the rate of Treasury bills with 3 months, without the inflation of consumption prices between the same two years.
- The dotted line is the one of least squares. It describes the data, and it is no estimate of σ.
- Data: U.S. Bureau of Economic Analysis and Board of Governors of the Federal Reserve System, via FRED, October 15, 2026.""",
]

from lessons import LESSONS  # noqa: E402
from reference import REFERENCE  # noqa: E402

NOTEBOOKS = dict(sorted({CHAPTER: lambda: RAMSEY, "reference/ramsey": lambda: REFERENCE_RAMSEY, DATA_NAME: lambda: REFERENCE_DATA, **LESSONS, **REFERENCE}.items()))
