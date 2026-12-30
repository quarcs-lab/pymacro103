"""The lessons of Chapters 2 and 4 to 8. The library calculates every number in the words when the notebooks are written, so no number can be old."""

import inspect
import re
import textwrap

import pymacro103 as pm
from pymacro103._words import show

REPOSITORY = "https://github.com/quarcs-lab/pymacro103"
SOURCE_BOOK = "https://doi.org/10.31389/lsepress.ame"
BOOK = "*A companion to Chapter {} of the book Advanced Macroeconomics: An Interactive Python Approach, by Carlos Mendez.*"
HOW = (
    "**How to use this notebook.** Press the ▶ button at the left of each gray cell, from top to bottom. Read the question first, write down your prediction, "
    "and only then run the cell and move a slider. After that, open **What happened?**"
)
AGAIN = "The first cell takes about half a minute. If you see an error, choose **Runtime** and then **Restart session and run all**."
PENN = "Country data: Penn World Table 11.0 (Feenstra, Inklaar, and Timmer 2015), CC BY 4.0."
MADDISON = "Income since 1820: Maddison Project Database 2023 (Bolt and van Zanden 2024), CC BY 4.0."
BANK = "World Development Indicators, World Bank, CC BY 4.0."


def badge(name: str) -> str:
    return f"[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/quarcs-lab/pymacro103/blob/main/notebooks/{name}.ipynb)"


def told(words: str, title: str = "What happened?") -> str:
    """An explanation that stays closed until a student opens it."""
    return f"<details>\n<summary><b>{title}</b></summary>\n\n{words.strip()}\n\n</details>"


def code(source: str) -> tuple[str, str]:
    return ("python", source)


def typed(name: str) -> str:
    """The example of the learning group, as its help shows it."""
    text = inspect.getdoc(getattr(pm.learn, name))
    found = re.search(r"(?m)(^ *islandia = pm\.learn.*?'''\))", text, re.S)[1]
    return textwrap.dedent(found).replace("'''", '"""')


def opening(chapter: int, name: str, title: str, words: str) -> list:
    return [f"# {title}\n\n{badge(name)}\n\n{BOOK.format(chapter)}\n\n{words}\n\n{HOW}", code("INSTALL"), AGAIN]


def sources(chapter: int, *more: str, own: str = "The model and its notation follow") -> str:
    credit = (
        f"{own} Chapter {chapter} of [Advanced Macroeconomics: An Easy Guide]({SOURCE_BOOK}), by Filipe Campante, Federico Sturzenegger, "
        "and Andrés Velasco (LSE Press, 2021, CC BY-NC 4.0). The words and the code of this notebook are new."
    )
    return "## Sources\n\n" + "\n".join(f"- {i}" for i in (credit, *more, f"The library: [pymacro103]({REPOSITORY}), MIT license."))


def pc(x: float, digits: int = 1) -> str:
    """A part as percent, without a zero at the end."""
    return f"{100 * x:.{digits}f}".removesuffix(".0")


def at(model, letter: str, year: int) -> str:
    return show(float(model.table(years=year).data[letter].iloc[-1]))


# Chapter 2 -----------------------------------------------------------------------------------------------------------------

CH2 = "ch02-the-solow-model"


def chapter_2() -> list:
    base, low = pm.solow(), pm.solow(k0=2)
    more, short = base.change(saving_rate=0.3), base.change(saving_rate=0.3, lasts=10)
    tech, korea, world = pm.solow(technology_growth=0.02), pm.solow(country="South Korea", start=1970), pm.solow(country="Bolivia")
    yearly = 2.0
    for _ in range(10):
        yearly += 0.2 * yearly ** (1 / 3) - 0.06 * yearly
    data = pm.data("countries").set_index(["country", "year"]).gdp_per_person
    return [
        *opening(2, CH2, "The Solow model: can capital alone explain growth?", "Some countries became rich in a lifetime, and others did not. The first idea is simple: people save, savings become machines, and machines make people more productive. In this notebook you type this idea as three equations, follow the economy through time, and ask how far it goes with true data."),
        r"""## 1. Two centuries of growth

First the facts. The next graph shows the income per person of six countries since 1820. The scale is a ratio scale, so a straight line means constant growth.

**Predict:** in which century does the line of your country become steep?""",
        code("pm.income_since_1820()"),
        told("Growth is young. The lines of most countries are almost flat for a long time, and then they turn up, some in the nineteenth century and some after 1950. A few countries closed the gap in one or two generations, and others did not. A model of growth has to explain both."),
        r"""## 2. The model

Output per person is $y = A k^{\alpha}$, with capital per person $k$. People save the part $s$ of it. Capital wears out at the rate $\delta$, and new people need capital too:

$$\dot{k} = s\,A\,k^{\alpha} - (n + \delta)\,k$$

The dot means the change at each moment, so time is continuous here. In the library pymacro102, the capital of the Solow model changes once a year. Both have the same steady state, and the paths between are close to each other.

Type the model. A space means "times", and ^ means "to the power of".""",
        code(typed("solow") + "\n\nislandia.steps()"),
        told(f"Capital per person is 2. Investment adds {show(0.2 * low['y'])} a year, and new people and depreciation need {show(0.12)}. So capital grows by {show(low['k_dot'])} a year. After ten years, it is {at(low, 'k', 10)}. With one step for each year, as in pymacro102, it would be {show(yearly)}."),
        r"""## 3. The diagram

One line is what people save. The other one is what the economy needs to keep $k$ as it is.

**Predict:** where does capital stop growing?

**Try this:** press **Play**. Then start with a large **k₀**, and press **Play** again.""",
        code("islandia.plot()"),
        told(f"Capital grows as long as saving is larger than the need. The two lines meet at k* = {show(low['k*'])}. There, growth ends. From the left, capital grows, and from the right it falls. Growth is fast when capital is scarce, because then a machine adds much to output."),
        """## 4. People save more

The saving rate rises from 20 to 30 percent, forever.

**Predict:** does output jump? Does it grow faster forever?

**Try this:** press **Next** below the graph, and read each step.""",
        code("pm.solow().change(saving_rate=0.3).plot(steps=True)"),
        told(f"The line of saving shifts up. Capital cannot jump, so output does not jump either. Then the economy moves along the lines, from k = {show(base['k*'])} to {show(more['k*'])}. Output per person rises from {show(base['y*'])} to {show(more['y*'])}, and then growth is over. More saving gives a higher level of income, and no lasting growth."),
        """The same change over the years, and then a change that lasts only ten years.

**Predict:** which variable jumps in year 0? And in year 10 of the second graph?""",
        code('pm.solow().change(saving_rate=0.3).plot("over time")'),
        code('pm.solow().change(saving_rate=0.3, lasts=10).plot("over time")'),
        told(f"Consumption jumps down, from {show(base['c'])} to {show(more['c'])}, because people save more of the same output. Later it is higher than before. In the second graph, consumption jumps up again in year 10. Capital is {at(short, 'k', 10)} then, and it falls back slowly. People in this model do not look ahead. In the Ramsey model of Chapter 3 they do."),
        r"""## 5. How fast?

The growth rate of capital is $\dot{k}/k = s A k^{\alpha - 1} - (n + \delta)$. It is high when $k$ is small.

**Predict:** how many years does the economy need for half of the way?""",
        code('pm.solow(k0=2).plot("growth rates")'),
        told(rf"Near the steady state, a part $\beta = (1-\alpha)(n+\delta)$ = {pc(base['β'])} percent of the gap closes each year, so half of the way needs {base['half_life']:.1f} years. The saving rate is not in this formula. It decides where the economy goes, and not how fast."),
        """## 6. The golden rule

A higher saving rate means more output, and a smaller part of it is left for consumption.

**Predict:** which saving rate gives the highest consumption in the steady state?""",
        code('pm.solow().plot("golden rule")'),
        told(f"It is s = α, one third here. Then consumption is {show(base['c_G'])}, and not {show(base['c*'])}. This does not mean that people should save more. On the way there, they would have to consume less for many years. An economy with s above α is different: it could consume more today and also later."),
        """## 7. Better technology

Growth ends in this model, and in the data it does not. So let technology grow by 2 percent a year.

**Predict:** at which rate does output per person grow in the long run?""",
        code('pm.solow(technology_growth=0.02, k0=2).plot("per person")'),
        told(f"At 2 percent, the rate of technology. The number k now means capital per effective worker, and its steady state is {show(tech['k*'])}. The model can describe lasting growth, but it does not explain it: technology comes from outside. Chapters 5 and 6 look for the reason."),
        """## 8. A real country

With `country=`, true data set the saving rate, population growth, the capital share, depreciation, productivity, and the first capital.

South Korea was poor in 1970. It invested much, and it is rich today.

**Predict:** which part of its growth comes from more capital alone?""",
        code('korea = pm.solow(country="South Korea", start=1970)\nkorea.plot("data")'),
        code("korea.sources()"),
        told(f"The model starts with {show(korea['y'])} thousand dollars for each person, as the data do. For 2023 it predicts {at(korea, 'y', 53)}, and the data say {data[('South Korea', 2023)] / 1000:.1f}. More capital explains only a small part. Try `technology_growth=0.02`, and then a higher rate."),
        """Now all countries at once. Each point is a country. The horizontal axis is what the model predicts from saving and population growth, and the vertical axis is the truth. The United States is 1 on both.

**Predict:** are poor countries above or below the dotted line?""",
        code('pm.solow(country="Bolivia").plot("countries")'),
        told(f"Poor countries are far below the line. For Bolivia, the model predicts {show(_world(world)[0])} times the output of the United States, and the data say {show(_world(world)[1])} times. Differences in saving are too small for such large differences in income. With a capital share of 2/3, the model does much better. Chapter 7 asks what this could mean."),
        """## 9. Do poor countries catch up?

Capital grows fast where it is scarce. So poor countries should grow faster, if everything else is equal.

**Predict:** does the line through all countries fall?

**Try this:** press **Play** for later first years.""",
        code("pm.convergence()"),
        code('pm.convergence("OECD")'),
        code("pm.convergence(conditional=True)"),
        told("Since 1960, the line for all countries is flat: poor countries did not grow faster. Among the members of the OECD it falls. And it falls in the third graph, which compares countries with the same investment, population growth, and human capital. This is what the model says: a country grows fast when it is far below **its own** steady state. Be careful with the second graph. The OECD is a club of countries that became rich, so it is no fair sample."),
        """## 10. Your turn

1. Copy the cell with your equations, and leave out `n`. Then run `.check()`. What does the library say?
2. Start with a saving rate of 50 percent: `pm.solow(saving_rate=0.5).plot("golden rule")`. Who would lose if people saved less?
3. Population growth rises: `pm.solow().change(population_growth=0.03).plot(steps=True)`. What happens to output per person, and what to total output?
4. Choose your own country, and compare the model with the data.""",
        code("islandia.check()"),
        "`.python()` writes the whole calculation as a program with SciPy, without this library.",
        code("islandia.python()"),
        sources(2, PENN, MADDISON),
    ]


def _world(model) -> tuple[float, float]:
    """What the graph of all countries says about this one: the model, and the data."""
    found = re.search(r"predicts ([\d.]+) times .* it is ([\d.]+) times", model.plot("countries").text)
    return float(found[1]), float(found[2])


# Chapter 4 -----------------------------------------------------------------------------------------------------------------

CH4 = "ch04-the-small-open-economy"


def chapter_4() -> list:
    base, bad, short = (m := pm.small_open_economy()), m.change(productivity=0.9), m.change(productivity=0.9, lasts=5)
    news, cheap = m.change(productivity=1.2, begins=10), m.change(world_interest_rate=0.03, discount_rate=0.03)
    return [
        *opening(4, CH4, "The small open economy: when should a country borrow?", "In Chapter 3, an economy lived alone. It could only consume later what it saved today. Now the country can borrow and lend at the interest rate of the world. This changes what investment does, what consumption does, and how a country lives through a bad time."),
        r"""## 1. The model

A person owns the wealth $a = k + b$: capital at home, and foreign assets $b$. When $b$ is below zero, the country has a foreign debt. The interest rate $r$ comes from the world, and the country is too small to change it.

- **Investment:** capital comes until it earns the same at home as abroad, $\alpha A k^{\alpha-1} = r$.
- **Consumption:** the Euler equation is $\dot{c}/c = \sigma (r - \rho)$. With $r = \rho$, people want the same consumption in every year.
- **The budget:** $\dot{a} = r a + w - c$. This is saving, and it is also the **current account** when capital at home stands still.

All together, people consume what their wealth and all their future wages pay forever: $c = r\,(a + w/r)$ when $r = \rho$.""",
        code(typed("small_open_economy") + "\n\nislandia.steps()"),
        told("The discount rate is 3 percent and the world pays 4 percent. So people are patient, consumption grows by 1 percent a year, and the country lends to the world. Look at two lines: k does not depend on ρ. And c depends on the wealth of the people, and not on where this wealth works. In an open economy, the plans for investment and for saving are separate."),
        """## 2. Who owns the capital?

**Predict:** the world interest rate falls from 4 to 3 percent. What happens to capital at home, and who pays for it?

**Try this:** move **a**, the wealth of the people. Does capital at home change?""",
        code('pm.small_open_economy().change(world_interest_rate=0.03, discount_rate=0.03).plot("capital", steps=True)'),
        told(f"Capital rises from {show(base['k'])} to {show(cheap['k'])} at once, because the world brings the machines. The people of the country still own {show(base['a'])}, so foreigners own the rest, {show(-cheap['b'])}. In the model of Chapter 3, the same change would need decades of saving. In truth, new machines need time too. The model leaves out these costs."),
        """## 3. A bad time that stays

Productivity falls by 10 percent, forever.

**Predict:** will the country borrow, so that people can consume as before?""",
        code("pm.small_open_economy().change(productivity=0.9).plot(steps=True)"),
        told(f"No. Output falls from {show(base['y'])} to {show(bad['y'])}. It falls by more than 10 percent, because some capital leaves the country. Consumption falls at once from {show(base['c'])} to {show(bad['c'])}, and the current account is zero. A debt would not help, because no better year comes in which people could pay it back. Consumption falls by less than output, because people still own the capital that is abroad now."),
        """## 4. A bad time that ends

Now the same fall lasts five years, and everybody knows this.

**Predict:** does consumption fall more or less? What happens to foreign assets?""",
        code("pm.small_open_economy().change(productivity=0.9, lasts=5).plot(steps=True)"),
        told(f"Output falls as before, to {show(short['y'])}, but consumption falls only to {show(short['c'])}. People spread the loss over all years to come. So the country borrows: the current account is −{show(-short['CA'])} percent of output. In year 5, output is back. Consumption does not jump, and it stays a little lower forever, because the debt costs interest. Such a deficit is no mistake."),
        """How long is a short time? The next graph shows the first jump of consumption, and the first current account, for bad times of every length.""",
        code('pm.small_open_economy().change(productivity=0.9, lasts=5).plot("how long")'),
        told("When the bad time is short, the country borrows much and consumption hardly moves. When it is long, consumption adjusts and there is little borrowing. A government has to know which of the two it faces, and in the middle of a crisis nobody knows."),
        """## 5. Good news about the future

Someone finds gas. In ten years, productivity will be 20 percent higher.

**Predict:** what happens today, while nothing has changed yet?""",
        code("pm.small_open_economy().change(productivity=1.2, begins=10).plot(steps=True)"),
        told(f"Consumption rises today, from {show(base['c'])} to {show(news['c'])}, and output is the same. So the country borrows {show(-news['CA'])} percent of its output, and its debt grows until the good years come. If the news is wrong, the debt is still there."),
        """## 6. Real countries

A current account surplus means that a country saves more than it invests at home. Norway has oil that will not last forever.

**Predict:** does Norway have a surplus or a deficit? And Bolivia, with much less capital?""",
        code("pm.current_account()"),
        code('pm.current_account("Bolivia")'),
        told("Norway had deficits first, when it borrowed to build the oil platforms, and large surpluses later, when it saved the income from the oil. This is close to the model: first good news, and then good years that end. Bolivia borrowed in most years. But many poor countries receive much less capital than this model predicts, and saving and investment move together more than they should. Risk, and rules about debt, are not in the model."),
        """## 7. Your turn

1. Copy the cell with your equations, and write `c = r a + w` in the place of the line for c. Then run `.check()`. For which discount rate are both the same?
2. A country has a debt: `pm.small_open_economy(foreign_assets=-10).change(world_interest_rate=0.05, discount_rate=0.05).plot()`. Compare with a country without a debt.
3. People are impatient: `pm.small_open_economy(discount_rate=0.045).plot()`. Where does this end? Why is this strange?
4. Choose a country and look for its largest deficit. Was it a bad time that ended, good news, or a mistake?""",
        code("islandia.check()"),
        code("islandia.python()"),
        sources(4, f"Saving, investment, and the current account: {BANK}"),
    ]


# Chapter 5 -----------------------------------------------------------------------------------------------------------------

CH5 = "ch05-lasting-growth"


def chapter_5() -> list:
    base, patient, short = (a := pm.ak()), a.change(discount_rate=0.03), a.change(discount_rate=0.05, lasts=10)
    two, learn, trap = pm.human_capital(), pm.learning_by_doing(), pm.poverty_trap()
    school, ramsey = two.change(schooling_rate=0.15), pm.solow()
    push = {n: trap.change(saving_rate=0.3, lasts=n) for n in (15, 25)}
    return [
        *opening(5, CH5, "Lasting growth: what if capital never becomes less useful?", "In the models of Chapters 2 and 3, growth ends, because each new machine adds less than the one before. This notebook changes one thing at a time. First capital includes knowledge in the heads of people. Then the returns to capital do not fall at all. At the end, one country is stuck, and another one with the same laws is rich."),
        """## 1. Growth that lasts

**Predict:** did the growth rate of the United States rise or fall over the last 150 years? And the one of Japan?""",
        code("pm.long_run_growth()"),
        code('pm.long_run_growth().plot("trend")'),
        told("The United States grew by about 2 percent a year for more than a century, and the line from old years still fits quite well. Models without lasting growth cannot say why. In Japan and many other countries, growth was fast for some decades and then slower, and this looks like the way to a steady state."),
        r"""## 2. Human capital

People learn, and this is an investment too. Let $h$ be human capital per person:

$$y = A\,k^{\alpha} h^{\beta}, \qquad \dot{k} = s_K\,y - (n+\delta)\,k, \qquad \dot{h} = s_H\,y - (n+\delta)\,h$$

Here, $\alpha$ and $\beta$ are one third each, so both kinds of capital together have a share of two thirds.""",
        code(typed("human_capital") + "\n\nislandia.steps()"),
        """**Predict:** both stocks begin below their steady state. Do both of them grow all the time?

**Try this:** press **Play**. Then start with much **k₀** and little **h₀**.""",
        code("islandia.plot()"),
        told("Each stock has a line on which it stands still. Both lines cross in the steady state, and all paths lead there. When one stock is large and the other one small, the large one can fall for some years. A country that lost its factories, and kept its engineers, comes back fast."),
        """More schooling: the part of income for human capital rises from 10 to 15 percent.

**Predict:** is this a level effect or a growth effect?""",
        code('pm.human_capital().change(schooling_rate=0.15).plot("over time")'),
        told(f"It is a level effect. Output per person goes from {show(two['y*'])} to {show(school['y*'])}, and then it stops. But the way is long: half of it needs {two['half_life']:.0f} years, and only {ramsey['half_life']:.0f} years in the Solow model with the same depreciation. When capital in all its forms has a large share, its return falls slowly. The next graph shows this for every share."),
        code('pm.human_capital().plot("slower convergence")'),
        r"""## 3. The AK model

What happens at the end of this road, when all capital together has the share 1? Then $y = A k$, and the return of capital is always $A$. People choose their consumption as in Chapter 3, so it grows at the rate

$$g = \sigma\,(A - \rho)$$""",
        code(typed("ak") + '\n\nislandia.plot("returns")'),
        told(f"The return never falls to the discount rate, so people never stop saving. Output grows by {pc(base['g'])} percent a year, forever. There is no steady state and no transition."),
        """Now people become more patient: the discount rate falls from 4 to 3 percent.

**Predict:** is this a level effect or a growth effect here?""",
        code("pm.ak().change(discount_rate=0.03).plot(steps=True)"),
        told(f"It is a growth effect. Consumption jumps down from {show(base['c'])} to {show(patient['c'])}, and from then on everything grows by {pc(patient['g'])} percent a year and not by {pc(base['g'])}. After 60 years, output is almost twice as high as it would be. In this model, a tax or a habit that changes saving changes growth forever. This is its strength, and also the reason why many people doubt it."),
        """And if people are impatient for ten years only?""",
        code('pm.ak().change(discount_rate=0.05, lasts=10).plot("over time")'),
        told(f"Consumption jumps up to {show(short['c'])} and grows more slowly. In year 10, nothing jumps, because everybody knew that the change ends. After that, growth is again {pc(base['g'])} percent. But the capital that is lost never comes back. In the Ramsey model it would."),
        r"""## 4. Learning by doing

Why should the return of capital not fall? One answer is that firms learn from each other. Each firm has $y = A\,k^{\alpha}\,\bar{k}^{\eta}$, where $\bar{k}$ is the capital of everybody. When $\alpha + \eta = 1$, growth lasts.

**Predict:** does the market save enough?""",
        code(typed("learning_by_doing") + "\n\nislandia.plot()"),
        told(f"No. The market grows by {pc(learn['g'])} percent a year, and the best plan by {pc(learn['g_S'])} percent. The owner of a new machine gets the return {pc(learn['r'], 0)} percent. The whole economy gets {pc(learn['r_S'], 0)} percent, because others learn too. Nobody is paid for that."),
        """A subsidy can repair this.

**Predict:** what happens to the subsidy when nobody learns from others, η = 0?""",
        code('pm.learning_by_doing().plot("subsidy")'),
        told(f"The subsidy is the part of the return that goes to others, η/(α + η) = {pc(learn['s_I'], 0)} percent of the price of a machine here. Without spillovers, it is zero. The hard part is to know η. No statistical office measures what firms learn from each other."),
        r"""## 5. A poverty trap

Now modern production becomes possible only when there is enough capital. Below the threshold $k_T$, a country works as before. Above it, each machine adds more.

**Predict:** how many steady states can this economy have?""",
        code(typed("poverty_trap") + "\n\nislandia.plot()"),
        told(f"There are three. The poor one is k = {show(trap['k_L'])}, and the rich one is k = {show(trap['k_H'])}. Between them is a border at k = {show(trap['k_M'])}. A country that starts below the border becomes poor, and one that starts above it becomes rich, although both save the same part of their income."),
        code('pm.poverty_trap().plot("different starts")'),
        """Can help from outside, or a big effort, bring a country over the border? The saving rate rises from 20 to 30 percent, first for 15 years, and then for 25.

**Predict:** which of the two programs has a lasting effect?""",
        code('pm.poverty_trap().change(saving_rate=0.3, lasts=15).plot("over time")'),
        code('pm.poverty_trap().change(saving_rate=0.3, lasts=25).plot("over time")'),
        told(f"After 15 years, capital is {at(push[15], 'k', 15)}. This is still below the border, and the country falls back. After 25 years, it is {at(push[25], 'k', 25)}, and the country goes on alone. The effect of the longer program never ends. Is this true for real countries? The evidence for such traps is weak: many poor countries grow, only slowly. But the model says what to look for."),
        """## 6. Your turn

1. In the AK model, make people care more about a smooth consumption: `pm.ak(intertemporal_elasticity=0.5).plot("growth")`. For which discount rate is growth zero?
2. Set `spillover=0.3` in `pm.learning_by_doing()`. Why does growth end?
3. Give the two kinds of capital the share 1: `pm.human_capital(human_capital_share=None).plot("over time")`. What is the growth rate now?
4. In the poverty trap, raise productivity with `.change(productivity=1.5)`. What happens to the poor steady state?
5. A true country: `pm.human_capital(country="South Korea", human_capital_share=0.3).plot("data")`.""",
        code("pm.ak().python()"),
        sources(5, PENN, MADDISON),
    ]


# Chapter 6 -----------------------------------------------------------------------------------------------------------------

CH6 = "ch06-growth-from-ideas"


def chapter_6() -> list:
    base, large = (v := pm.expanding_varieties()), v.change(population=1.5)
    step, small, big = (q := pm.quality_ladder()), pm.quality_ladder(research_productivity=0.05, step_size=1.5), q.change(step_size=1.7)
    semi, research, people = (s := pm.semi_endogenous_growth()), s.change(research_share=0.1), s.change(population_growth=0.02)
    return [
        *opening(6, CH6, "Growth from ideas: who pays for something that everybody can use?", "An idea is a strange good. When one person uses it, all others can use it too. So who pays the person who finds it? In this notebook, firms do research because a patent lets them ask for a price above their cost. You compare what the market does with the best plan, and you meet growth that ends the old firm."),
        r"""## 1. More and more kinds of goods

Researchers invent new goods. Let $M$ be the number of goods, and $Z$ the number of people in research. Each idea makes the next one easier:

$$\dot{M} = B\,Z\,M$$

A patent gives the inventor the profit of the good forever. The price is $1/\alpha$ times the cost, so a **markup** of 2 means that the price is twice the cost. In equilibrium, a new good is worth exactly what the research costs. With a logarithmic utility, this gives

$$Z = (1-\alpha)\,L - \frac{\alpha\,\rho}{B}, \qquad g = \frac{1-\alpha}{\alpha}\,B\,Z$$""",
        code(typed("expanding_varieties") + "\n\nislandia.steps()"),
        """**Predict:** does the market have enough research?

**Try this:** move **L**, the size of the population.""",
        code("pm.expanding_varieties().plot()"),
        told(f"The market has {pc(base['Z'], 0)} percent of the people in research, and the best plan has {pc(base['Z_S'], 0)} percent. There are two reasons. Buyers pay the inventor less than the new good is worth to them. And each idea helps all later researchers, who pay nothing for it."),
        """The country becomes larger by one half.

**Predict:** is this a level effect or a growth effect?""",
        code('pm.expanding_varieties().change(population=1.5).plot("over time")'),
        told(f"It is a growth effect: growth rises from {pc(base['g'])} to {pc(large['g'], 2)} percent a year, forever. A larger market pays more for each idea, and there are more people who can look for one. This is the **scale effect**. Section 5 asks if it is true. The best plan begins with less consumption, because more people do research, and it wins later."),
        """## 2. Is competition good for growth?

**Predict:** the government makes firms sell close to their cost. What happens to research?""",
        code('pm.expanding_varieties().plot("markup")'),
        told("With a price near the cost, there is no profit, and without a profit nobody pays for research. So growth stops. But be careful with the words. In this model, the only competition is the one between goods that already exist. In the next model, new firms attack old ones, and competition can mean something else."),
        r"""## 3. Better goods, and creative destruction

Now the number of goods stays, and their quality grows. Each new version is $\lambda$ times as good as the old one, and it takes the whole market. The old firm loses everything. New versions come at the rate $i$ for each good, by chance. In equilibrium

$$i = \left(1 - \frac{1}{\lambda}\right) B\,L - \frac{\rho}{\lambda}, \qquad g = i\,\ln\lambda$$""",
        code(typed("quality_ladder") + '\n\nislandia.plot("ladder")'),
        told(f"Each good jumps at other moments, and nobody knows when. A firm is the leader for {show(1 / step['i'])} years on average. The average of all goods grows by {pc(step['g'], 2)} percent every year, without any jump. With larger steps, λ = 1.7, growth would be {pc(big['g'], 2)} percent."),
        """**Predict:** can a market have too much research?""",
        code("pm.quality_ladder().plot()"),
        code("pm.quality_ladder(research_productivity=0.05, step_size=1.5).plot()"),
        told(f"Yes, and this is new. In the first graph, the market has too little research: later firms build on each idea for free. In the second one, it has too much: growth is {show(100 * small['g'])} percent, and the best plan has {show(100 * small['g_S'])} percent. A new firm adds only its step, but it takes all the profit of the old firm. This profit is no gain for the economy. It only moves from one firm to another. Which effect is larger depends on the numbers."),
        """## 4. Research in the data

**Predict:** countries spend more and more on research. Did their growth become faster?""",
        code("pm.research_spending()"),
        code('pm.research_spending().plot("growth")'),
        told("Research spending rose in many countries, and productivity did not grow faster. This is a problem for both models above, because in them more research means more growth forever. The points of the second graph do not show a clear line either. Of course, many other things differ between countries."),
        r"""## 5. Ideas become harder to find

One small change repairs this. Now a new idea is harder to find when many ideas exist already:

$$\dot{M} = B\,Z\,M^{1-\beta}, \qquad g^* = \frac{n}{\beta}$$

In the long run, growth depends on how fast the number of researchers grows, and on β. It does not depend on how many researchers there are.

**Predict:** the part of the people who do research doubles, from 5 to 10 percent. What happens to growth?""",
        code("pm.semi_endogenous_growth().change(research_share=0.1).plot(steps=True)"),
        told(f"The growth rate jumps from {pc(semi['g_M'])} to {pc(research['g_M'])} percent. Then it falls back to {pc(semi['g*'])} percent, but this takes many decades. After 150 years, output is {at(research, 'y', 150)} and not {at(semi, 'y', 150)}. So more research has a level effect. For the people who live now, a level effect that needs a century is hard to tell from a growth effect."),
        """**Predict:** and what if the population grows faster?""",
        code("pm.semi_endogenous_growth().change(population_growth=0.02).plot(steps=True)"),
        code('pm.semi_endogenous_growth().plot("long run")'),
        told(f"Growth rises slowly from {pc(semi['g*'])} to {pc(people['g*'])} percent, and it stays there. The last graph shows the other side. When the number of people stops growing, growth ends in this model. In many countries the population falls already. A larger part of the people in research, or machines that find ideas, could help for some time."),
        """## 6. Twelve thousand years

If more people have more ideas, then population itself should grow faster when there are more people. For most of history, better technology meant more people, and not richer people.

**Predict:** is the growth rate of the world population higher when there are more people?""",
        code("pm.world_population()"),
        code('pm.world_population().plot("over time")'),
        told("For thousands of years, the data are near a line that rises, as M. Kremer (1993) showed. After about 1960, they leave it. When people became richer, they had fewer children. So a rule that was right for so long ended within one lifetime."),
        """## 7. Your turn

1. In the model with varieties, make people more patient: `.change(discount_rate=0.01)`. What happens to the interest rate `r`?
2. Find a step size for which the market has just the right amount of research: `pm.quality_ladder(research_productivity=0.05).plot()`.
3. Research doubles for 30 years only: `pm.semi_endogenous_growth().change(research_share=0.1, lasts=30).plot("over time")`. Does anything stay?
4. Look at your own country with `pm.research_spending("Mexico")`.""",
        code("pm.semi_endogenous_growth().python()"),
        sources(6, f"Research and development: {BANK}", PENN, "World population: U.S. Census Bureau (public domain), and United Nations via the World Bank, CC BY 4.0. The idea for the graph: M. Kremer (1993), Quarterly Journal of Economics 108."),
    ]


# Chapter 7 -----------------------------------------------------------------------------------------------------------------

CH7 = "ch07-why-some-countries-are-rich"


def chapter_7() -> list:
    korea, bolivia = pm.growth_accounting(country="South Korea"), pm.growth_accounting(country="Bolivia")
    level, chile = pm.development_accounting(country="Bolivia"), pm.development_accounting(country="Bolivia", compared_with="Chile")
    fit = re.search(r"With α = ([\d.]+) and β = ([\d.]+), the model explains (\d+) percent", pm.augmented_solow().plot().text)
    return [
        *opening(7, CH7, "Why are some countries rich? Capital, schooling, and the rest", "This notebook is about measurement. You take the growth of a country apart, and then the distance between two countries. In both cases a large part is left that no one can see directly. Economists call it total factor productivity, and one of them called it a measure of our ignorance."),
        r"""## 1. Growth accounting

Output grows because capital grows, because labor grows, or for another reason:

$$g_Y = \alpha\,g_K + (1-\alpha)\,g_L + g_A$$

We can measure all terms but the last one. So $g_A$ is what is left. Type it. All growth rates are in percent a year.""",
        code(typed("growth_accounting") + "\n\nislandia.steps()"),
        """Now a real country, from 1990 to 2023.

**Predict:** which of the three gave the most to the growth of South Korea?""",
        code('korea = pm.growth_accounting(country="South Korea")\nkorea.plot()'),
        code('korea.plot("data")'),
        told(f"Output grew by {show(korea['g_Y'])} percent a year. Capital gave {show(korea['from capital'])} points, labor {show(korea['from labor'])}, and productivity {show(korea['g_A'])}. In Bolivia, labor gave the most, {show(bolivia['from labor'])} of {show(bolivia['g_Y'])} points, and productivity {show(bolivia['g_A'])}. This is an account, and not an explanation. Capital can grow because productivity grows, and then a part of the first bar belongs to the third one."),
        """**Try this:** count hours and schooling, and not only workers. What happens to productivity?""",
        code('pm.growth_accounting(country="South Korea", labor_input="human capital").plot()'),
        r"""## 2. Development accounting

Now two countries in the same year. With $Y = K^{\alpha}(A H)^{1-\alpha}$, output per worker is a product of three parts:

$$y = \left(\frac{K}{Y}\right)^{\frac{\alpha}{1-\alpha}} \times h \times A$$

This form counts capital relative to output. When a better technology brings more capital, the gain belongs to $A$.""",
        code(typed("development_accounting") + "\n\nislandia.steps()"),
        """**Predict:** a worker in Bolivia produces about one eighth of what a worker in the United States produces. Which part explains the most?""",
        code('pm.development_accounting(country="Bolivia").plot()'),
        code('pm.development_accounting(country="Bolivia").plot("data")'),
        told(f"The part of capital is {show(level['from capital'])}, so Bolivia has almost as much capital for each dollar of output. The part of human capital is {show(level['h'])}. Productivity is {show(level['A'])}, and it explains {level['share_A']:.0f} percent of the gap in logs. Among all countries, productivity is also the largest part. Compared with Chile, output per worker is {show(chile['y'])}, and productivity is {show(chile['A'])}."),
        r"""## 3. Can schooling save the Solow model?

In Chapter 2, the model needed a capital share of two thirds to explain the incomes of the world, and in the national accounts it is about one third. N. G. Mankiw, D. Romer, and D. Weil (1992) had an idea: the other third is human capital. In the steady state,

$$\ln y = a + \frac{\alpha}{1-\alpha-\beta}\ln\frac{s_K}{n+g+\delta} + \frac{\beta}{1-\alpha-\beta}\ln\frac{s_H}{n+g+\delta}$$

**Predict:** how much of the differences in income can this equation explain?

**Try this:** set **β** to zero. Then look for the best α.""",
        code("pm.augmented_solow().plot()"),
        code("pm.augmented_solow().table()"),
        told(f"With the data since 1990, the estimates are α = {fit[1]} and β = {fit[2]}, and the model explains {fit[3]} percent of the differences. This looks like a success. The table shows the estimates of the paper beside the new ones, and they move when the years and the countries change."),
        """The same model says that countries far below their own steady state grow faster.""",
        code('pm.augmented_solow().plot("convergence")'),
        """## 4. Be careful

- The regression assumes that productivity does not depend on investment and schooling. But people invest more, and go to school longer, where productivity is high. Then the estimates give capital what belongs to productivity.
- The part of the people who are in secondary school is a poor measure of what they learn.
- Development accounting takes the value of schooling from wages, and it finds a smaller part for human capital.

So both methods look at the same world, and they do not agree. The next question is why productivity, and also investment and schooling, are so different. Chapter 8 looks for deeper causes.

## 5. Your turn

1. Compare the years before and after 1990 for China: `pm.growth_accounting(country="China", start=1971, end=1990).plot()`.
2. Move the capital share from 1/3 to 1/2. In which countries does productivity still grow?
3. Choose two neighbors, for example `pm.development_accounting(country="Bolivia", compared_with="Peru").plot()`.
4. Use the years of the paper: `pm.augmented_solow(start=1960, end=1985).table()`. Which estimate changes the most?""",
        code("korea.sources()"),
        sources(7, PENN, f"Schooling: {BANK}", "The methods: R. Solow (1957), R. Hall and C. Jones (1999), and N. G. Mankiw, D. Romer, and D. Weil (1992)."),
    ]


# Chapter 8 -----------------------------------------------------------------------------------------------------------------

CH8 = "ch08-institutions-and-income"
MORTALITY = (
    "The data of the paper have no clear license, so this library holds no copy of them. The function loads them from the public data folder of the book Data Science and Macroeconomic Models. It needs internet the first time."
)


def chapter_8() -> list:
    return [
        *opening(8, CH8, "Institutions and income: how can we find a cause?", "Rich countries protect property and limit the power of their rulers. Do these institutions make countries rich? Or can rich countries simply pay for better ones? This notebook follows a famous answer. D. Acemoglu, S. Johnson, and J. A. Robinson (2001) looked for an old accident that changed institutions, and nothing else."),
        f"""## 1. Two things that go together

Each point is a former colony. The horizontal axis is the protection of property from the state, from 0 to 10, and the vertical axis is income per person.

{MORTALITY}

**Predict:** how strong is the relation?""",
        code("ajr = pm.institutions_and_income()\najr.plot()"),
        told("Income is much higher where property is safer. In the simple regression, one more point goes with an income that is higher by about 0.5 in logs, which is a factor of 1.7. But this is no proof of a cause. Income can change institutions. Geography or culture can change both. And the measure of institutions has errors, which make the slope too small."),
        """## 2. An old accident

Where many European settlers died of malaria or yellow fever, the colonizers did not stay. They built institutions that took gold and work out of the country. Where settlers lived long, they brought rules that protected their own property. Many of these institutions still exist, in another form.

So the mortality of settlers, 200 years ago, can serve as an **instrument**. It has to fulfill two conditions:

- **Relevance:** it changes the institutions of today. The data can show this.
- **Exclusion:** it changes the income of today only through institutions. No data can prove this.

**Predict:** where more settlers died, is property safer today or less safe?""",
        code('ajr.plot("instrument")'),
        told("High mortality goes with less protection today, and with lower income today. The estimate with the instrument is the ratio of the two slopes: how much income changes, for each point of institutions that the old mortality moved. It is about 0.9, and so it is larger than the simple slope. The authors say that errors in the measure of institutions are the reason."),
        """## 3. The table

The library calculates the estimates from the data, and it puts them beside the ones of the paper.""",
        code("ajr.table()"),
        """## 4. What if the second condition is not true?

Diseases of the past are also diseases of the present, and sick people produce less. Then old mortality changes income directly, and the estimate gives institutions what belongs to health.

**Predict:** how large does such a direct effect have to be until nothing is left for institutions?

**Try this:** move the slider for the direct effect.""",
        code('ajr.plot("exclusion")'),
        """## 5. Other samples

Australia, Canada, New Zealand, and the United States are special. Many settlers stayed there for good. They brought their schooling and their trade, and not only their rules.

**Predict:** what happens to the estimate without them?""",
        code('ajr.table("samples")'),
        told("Without these four countries, the instrument becomes weak: old mortality explains much less of the institutions of today. The estimate is then larger, and much less certain. With latitude or continents in the regression, it moves too. Other people also doubt the old numbers of mortality, because some of them come from soldiers in war, and some from neighbor countries."),
        """## 6. Your turn

1. Use `pm.institutions_and_income("without Africa")`. Is the instrument still strong?
2. Which other instrument could you use? Say for it what the two conditions mean.
3. Singapore and Indonesia are neighbors. Find both points with the list below the first graph. What does history say about them?
4. Institutions changed in some countries within a few years. Which country would you study, and with which data?""",
        sources(7, "D. Acemoglu, S. Johnson, and J. A. Robinson (2001), The Colonial Origins of Comparative Development, American Economic Review 91, 1369–1401.", own="The question follows"),
    ]


LESSONS = {CH2: chapter_2, CH4: chapter_4, CH5: chapter_5, CH6: chapter_6, CH7: chapter_7, CH8: chapter_8}
