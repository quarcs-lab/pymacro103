"""One notebook for each function, written from the help of the function: every argument, every graph, and every example."""

import inspect
import re

import lessons
from lessons import LESSONS, REPOSITORY, SOURCE_BOOK, badge, code

import pymacro103 as pm
from pymacro103._evidence import Evidence
from pymacro103._model import Model

CHAPTER_OF = {
    "solow": lessons.CH2, "income_since_1820": lessons.CH2, "convergence": lessons.CH2, "small_open_economy": lessons.CH4, "current_account": lessons.CH4, "human_capital": lessons.CH5, "ak": lessons.CH5, "learning_by_doing": lessons.CH5,
    "poverty_trap": lessons.CH5, "long_run_growth": lessons.CH5, "expanding_varieties": lessons.CH6, "quality_ladder": lessons.CH6, "semi_endogenous_growth": lessons.CH6, "research_spending": lessons.CH6, "world_population": lessons.CH6,
    "growth_accounting": lessons.CH7, "development_accounting": lessons.CH7, "augmented_solow": lessons.CH7, "institutions_and_income": lessons.CH8,
}  # fmt: skip


def parts_of(name: str) -> dict:
    """The help of a function in pieces: what it does, examples, arguments, and other words."""
    blocks = [b for b in re.split(r"\n\s*\n", inspect.getdoc(getattr(pm, name))) if b.strip()]
    found: dict = {"first": blocks[0].replace("\n", " "), "examples": [], "arguments": [], "words": []}
    known = set(inspect.signature(getattr(pm, name)).parameters)
    for b in blocks[1:]:
        rows = b.split("\n")
        if re.match(r"\s*(islandia|pm\.|\w+ = pm\.)", rows[0]):
            for row in rows:
                source, said = re.fullmatch(r"\s*(.*?)(?:\s{2,}(\S.*))?", row).groups()
                if "…" not in source:
                    found["examples"].append((source.strip(), (said or "").strip()))
        elif re.split(r"[:,]", rows[0])[0].strip() in known:
            for row in rows:
                if re.match(r"\S", row) and row.split(":")[0].split(",")[0].strip() in known:
                    found["arguments"].append(row.strip())
                else:
                    found["arguments"][-1] += " " + row.strip()
        elif not b.startswith("The graphs are"):
            found["words"].append(" ".join(r.strip() for r in rows))
    return found


def arguments(rows: list[str]) -> str:
    made = []
    for row in rows:
        names, _, words = row.partition(":")
        made.append("- " + ", ".join(f"`{n.strip()}`" for n in names.split(",")) + ": " + words.strip().replace("$", r"\$"))
    return "## The arguments\n\n" + "\n".join(made)


def notebook(name: str) -> list:
    help_of, chapter = parts_of(name), CHAPTER_OF[name]
    number = int(chapter[2:4])
    lesson = f"https://colab.research.google.com/github/quarcs-lab/pymacro103/blob/main/notebooks/{chapter}.ipynb"
    cells: list = [
        f"# pm.{name}()\n\n{badge('reference/' + name)}\n\n{help_of['first']}\n\nHere is every argument and every graph. For a lesson with questions, open [the notebook of Chapter {number}]({lesson}).",
        code("INSTALL"),
        *help_of["words"],
        arguments(help_of["arguments"]),
    ]
    if name == "institutions_and_income":
        cells.append(lessons.MORTALITY)
        return [*cells, *_examples(help_of["examples"]), _source(name, number)]
    made = getattr(pm, name)()
    if isinstance(made, Model):
        cells += _model(name, made, help_of)
    else:
        cells += _examples(help_of["examples"])
        if not isinstance(made, Evidence):
            raise TypeError(name)
    return [*cells, _source(name, number)]


def _examples(rows: list[tuple[str, str]], title: str = "## Examples") -> list:
    cells: list = [title]
    for n, (source, said) in enumerate(rows):
        said = said[:1].upper() + said[1:] + ("" if not said or said[-1] in ".?!" else ".")
        if said:
            cells[-1:] = [cells[-1] + "\n\n" + said] if n == 0 else [cells[-1], said]
        cells.append(code(source))
    return cells


def _model(name: str, made: Model, help_of: dict) -> list:
    cells: list = ["## The model\n\nAll its equations, with the numbers of the example:", code(f"islandia = pm.{name}()\nislandia"), code("islandia.equations()"), "## The graphs"]
    changed = _with_every_graph(name, made)
    for graph, method in type(made).graphs.items():
        needs = changed.get(graph, "islandia")
        said = (getattr(type(made), method).__doc__ or "").strip().split("\n")[0]
        said += "" if needs == "islandia" else f" It needs {needs.removeprefix('islandia')}."
        first = list(type(made).graphs)[0] == graph
        plays = first and made.plot(graph)._picture.clock is not None
        cells += [f"**{graph[0].upper() + graph[1:]}.** {said}" + (" Press **Play**, or move a slider and press **Step by step**." if plays else " Move a slider, and press **Step by step**." if first else ""), code(f'{needs}.plot("{graph}")')]
    cells += _examples([e for e in help_of["examples"] if not re.fullmatch(rf'islandia = pm\.{name}\(\)|islandia\.plot\((".*")?\)', e[0])], "## Changes and other examples")
    moves = any(x.name and x.name.endswith("_dot") for x in made._lines)
    letter = next(i for i in made.inputs if made.arguments.get(i, "").endswith(("rate", "share", "growth")) or i == made.inputs[-1])
    word, value = made.arguments[letter], made._numbers[letter]
    three = [float(f"{value * f:.3g}") for f in (0.8, 1, 1.2)]
    cells += ["## Numbers", *([code("islandia.table(years=10)")] if moves else [code("islandia.table()")]), f"Several values of `{word}`:", code(f"islandia.simulate({word}={three})")]
    if hasattr(pm.learn, name):
        cells += ["## The same model, typed by you\n\nWrite the equations in normal mathematics. `.check()` compares each line with the library.", code(lessons.typed(name) + "\n\nislandia.check()"), code("islandia.steps()"), "`.python()` writes the calculation as a program without this library:", code("islandia.python()")]
    return cells


def _with_every_graph(name: str, made: Model) -> dict[str, str]:
    """The change that a graph needs, when the first economy does not have it."""
    return {
        "small_open_economy": {"how long": "islandia.change(productivity=0.9, lasts=5)"}, "solow": {"per person": "islandia.change(technology_growth=0.02)"},
    }.get(name, {})  # fmt: skip


def _source(name: str, number: int) -> str:
    of_book = min(number, 7)
    lines = [f"The subject follows Chapter {of_book} of [Advanced Macroeconomics: An Easy Guide]({SOURCE_BOOK}), by Filipe Campante, Federico Sturzenegger, and Andrés Velasco (LSE Press, 2021, CC BY-NC 4.0). The words and the code are new."]
    data = {
        "solow": [lessons.PENN], "human_capital": [lessons.PENN, f"Schooling: {lessons.BANK}"], "income_since_1820": [lessons.MADDISON], "long_run_growth": [lessons.MADDISON], "convergence": [lessons.PENN], "growth_accounting": [lessons.PENN],
        "development_accounting": [lessons.PENN], "augmented_solow": [lessons.PENN, f"Schooling: {lessons.BANK}", "N. G. Mankiw, D. Romer, and D. Weil (1992), Quarterly Journal of Economics 107."], "current_account": [f"Saving, investment, and the current account: {lessons.BANK}"],
        "research_spending": [f"Research and development: {lessons.BANK}", lessons.PENN], "world_population": ["World population: U.S. Census Bureau (public domain), and United Nations via the World Bank, CC BY 4.0.", "M. Kremer (1993), Quarterly Journal of Economics 108."],
        "institutions_and_income": ["D. Acemoglu, S. Johnson, and J. A. Robinson (2001), American Economic Review 91, 1369–1401."],
    }.get(name, [])  # fmt: skip
    return "## Sources\n\n" + "\n".join(f"- {i}" for i in [*lines, *data, f"The library: [pymacro103]({REPOSITORY}), MIT license."])


REFERENCE = {f"reference/{name}": (lambda name=name: notebook(name)) for name in CHAPTER_OF}
__all__ = ["LESSONS", "REFERENCE"]
