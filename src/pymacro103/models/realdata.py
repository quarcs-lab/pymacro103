"""Shared parts of the graphs with real data: a cloud of countries, and a graph of any table."""

from __future__ import annotations

import pandas as pd

from pymacro103._draw import Drawing
from pymacro103._live import NAME, Graph, calc, if_positive, pick, words
from pymacro103._look import ALONG, BLUE, GAP, GRAY, GUESS, INK, SHIFT, axis
from pymacro103._model import Model
from pymacro103._say import tenth
from pymacro103._table import column_words
from pymacro103._words import capital, clean, show, the
from pymacro103.models._make import bar


class World(Model):
    """A cloud of countries. `me` is the number of the country with a name, and it has no slider."""

    speak = "level"
    meaning = {
        "me": "the country with a name", "d": "depreciation rate", "α": "share of capital in income", "g_Y": "growth of real GDP (percent)",
        "ν": "sensitivity of inflation to short-run output", "slope": "rise of unemployment for each percent of lost output",
        "r_bar": "real interest rate in the long run (percent)", "π_bar": "inflation target (percent)", "m": "response to inflation", "x": "response to short-run output",
    }  # fmt: skip
    symbols = {"capital_share": "capital share", "human_capital_share": "human capital share"}
    arguments = {"α": "capital_share", "ν": "nu", "π_bar": "pi_bar"}
    shown = {"g_Y": bar("g", "Y"), "ν": bar("ν"), "slope": (r"\text{slope}", "slope"), "r_bar": bar("r"), "π_bar": bar("π"), "m": bar("m"), "x": bar("x")}
    reach = {"d": (0.02, 0.2), "α": (0.2, 0.5), "g_Y": (0.0, 10.0), "ν": (0.0, 1.0), "slope": (0.0, 1.0), "r_bar": (-1.0, 5.0), "π_bar": (0.0, 6.0), "m": (0.0, 2.0), "x": (0.0, 2.0)}
    parts = ("d", "α")
    positive = ("d", "α")


def cloud(me: str, countries: list[str], numbers: dict[str, float], year: int | None, kind: type[World] = World) -> tuple[Drawing, dict]:
    here = {i: float(n) for n, i in enumerate(countries)}
    rows = [f"{i} = {v}" for i, v in ({"me": here[me]} | numbers).items()]
    model = kind("\n".join([*rows, "zero = 0 × me"]), me)
    places = {
        "label": "Find a country",
        "stays": True,  # the other sliders do not change the country
        "list": [{"name": i, "the": the(i), "numbers": {"me": here[i]}} for i in sorted(countries)],
    }
    return Drawing(model, year=year), places


def named_points(d: Drawing, xs: object, ys: object, names: list[str], told: object, hover: str, mine: dict, colors: object = GRAY) -> None:
    """A point for each country, and a large blue one for the country with a name."""
    dots = {"color": colors, "size": 8, "opacity": 0.75, "line": {"color": "white", "width": 1}}
    d.data.append(
        {"type": "scatter", "mode": "markers", "x": xs, "y": ys, "text": names, "marker": dots}
        | ({} if told is None else {"customdata": told})
        | {"hovertemplate": f"<b>%{{text}}</b><br>{hover}<extra></extra>"}
    )
    x, y = pick(d.now("me"), xs), pick(d.now("me"), ys)
    d.dot(x, y, "", "top center", BLUE, mine, cliponaxis=True)
    d.data[-1]["marker"]["size"] = 13
    d.note(x, y, words("<b>", NAME, "</b>"), BLUE, yanchor="bottom", yshift=9)


def moves_by(rate: object, up: str = "grew by ", down: str = "fell by ", still: str = "hardly changed", unit: str = " percent") -> dict:
    """grew by 1.7 percent, fell by 0.3 percent, or hardly changed"""
    size = tenth(calc("size", rate))
    return if_positive(calc("-", size, 0.04), words(if_positive(rate, up, down), size, unit), still)


LINES = (BLUE, INK, ALONG, SHIFT, GUESS, GAP, GRAY)


def _unit(d: pd.DataFrame, columns: tuple[str, ...]) -> str:
    """The name of the axis: Unemployment (percent of the labor force)."""
    units = [d.attrs.get("columns", {}).get(c, "").split(", ")[0] for c in columns]  # the first words of a long unit fit on the axis
    if len(columns) > 1:
        return "Percent" if all(u.startswith("percent") for u in units) else ""
    return capital(column_words(columns[0])) + (f" ({units[0]})" if units[0] else "")


def data_graph(d: pd.DataFrame, columns: tuple[str, ...]) -> Graph:
    """Bars for countries, or one line for each country over the years."""
    d = d.reset_index() if d.index.name else d
    numbers = [c for c in d if c != "year" and pd.api.types.is_numeric_dtype(d[c])]
    if "country" not in d or not numbers:
        raise ValueError("A graph needs a column with countries and a column with numbers.")
    columns = columns or tuple(numbers[:1])
    for c in columns:
        if c not in numbers:
            raise ValueError(f"The table has no numbers in {c!r}. You can draw: {', '.join(numbers)}.")
    paper = Drawing(Model("one = 1\nsame = one", "the world"))
    said = [column_words(c) for c in columns]
    title = capital(" and ".join(said))
    if "year" in d and d.year.nunique() > 1:
        names = list(dict.fromkeys(d.country))
        if len(columns) > 1 or len(names) > len(LINES):
            raise ValueError(f'A graph over the years shows one column and up to {len(LINES)} countries. Choose them first, for example d[d.country.isin(["Japan", "Bolivia"])].plot("{columns[0]}").')  # fmt: skip
        years = [int(d.year.min()), int(d.year.max())]
        for name, color in zip(names, LINES, strict=False):
            one = d[d.country == name].dropna(subset=[columns[0]]).sort_values("year")
            values = [clean(round(float(v), 3)) for v in one[columns[0]]]
            paper.line([int(y) for y in one.year], values, color, f"<b>{name}</b>, %{{x}}<br>{said[0]}: %{{y:,.4~g}}", name=name, showlegend=True)  # fmt: skip
        every = d[columns[0]].dropna()
        paper.layout["xaxis"] = axis("Year", range=[years[0] - 1, years[1] + 1])
        paper.layout["yaxis"] = axis(_unit(d, columns), range=[min(0, 1.08 * float(every.min())), 1.08 * float(every.max())])  # fmt: skip
        paper.layout["margin"] |= {"r": 24, "t": 40}
        height = 430
        still = "When do the lines move together, and when do they not? Point at a line to read a number, or press a name to hide its line."
    else:
        if len(d) > 40:
            raise ValueError('Bars show up to 40 countries. Choose them first, for example with .head(10), or with .sort_values("' + columns[0] + '").head(10).')  # fmt: skip
        names = [str(i) for i in d.country]
        for c, word, color in zip(columns, said, LINES, strict=False):
            values = [None if pd.isna(v) else clean(round(float(v), 3)) for v in d[c]]
            paper.data.append(
                {
                    "type": "bar",
                    "orientation": "h",
                    "y": names,
                    "x": values,
                    "name": word,
                    "marker": {"color": color},
                    "text": [show(round(v, 1)) if v is not None else "" for v in values],
                    "textposition": "outside",
                    "cliponaxis": False,
                    "hovertemplate": f"<b>%{{y}}</b><br>{word}: %{{x:,.4~g}}<extra></extra>",
                }
            )
        most = float(d[list(columns)].max().max())
        paper.layout["xaxis"] = axis(_unit(d, columns), range=[min(0, 1.15 * float(d[list(columns)].min().min())), 1.12 * most])  # fmt: skip
        paper.layout["yaxis"] = axis("", autorange="reversed", showgrid=False)
        paper.layout |= {"barmode": "group", "bargap": 0.25}
        paper.layout["margin"] |= {"r": 40, "t": 36 if len(columns) > 1 else 12}
        height = max(230, 90 + (22 + 16 * len(columns)) * len(names))
        still = "Which country surprises you? Point at a bar to read its numbers."
    paper.layout |= {"showlegend": len(paper.data) > 1, "legend": {"orientation": "h", "x": 0, "y": 1.02, "yanchor": "bottom", "traceorder": "normal"}}  # fmt: skip
    if d.attrs.get("source"):
        paper.source = f"Data: {d.attrs['source']}"
    return paper.finish(title, paper.story([], [], still, []), [], height=height)
