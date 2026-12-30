"""True data for the models: one table of countries and years, the numbers that a model takes from it, and their story.

A model asks for its numbers, such as the average investment rate of Bolivia. Each number comes back as a `Fact`: a
normal number that also knows its years and its source. So a graph can say where it comes from, and `.sources()` lists it.
"""

from __future__ import annotations

import difflib
import inspect
from collections.abc import Callable
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

from pymacro103 import _data
from pymacro103._table import Table
from pymacro103._words import capital, clean, show, the, with_article

OWN = "your table"
YOURS = "your number"
KEYS = ["country", "code", "year"]
LARGE = 1.0  # a country with fewer people, in millions, is not a point in the graphs of many countries
ABOVE_ZERO = ("population", "gdp_per_person", "real_gdp", "real_capital", "capital_per_person", "workers", "human_capital", "labor_share", "productivity", "productivity_level", "price_level", "exchange_rate")
NOT_BELOW_ZERO: tuple[str, ...] = ()
OF_ALL = ("labor_share",)  # parts of a whole, so never above 100 percent
IN_DOLLARS = ("gdp_per_person", "capital_per_person", "price_level", "productivity_level")  # levels that need the prices of a country in dollars


class Usual(float):
    """The value of the book for a parameter. A number that the student types is a normal number, so the two differ.

    pm.ramsey(country="Bolivia", capital_share=0.4) names two capital shares, and pm.ramsey(country="Bolivia") names one.
    """

    def __repr__(self) -> str:
        return repr(int(self) if self.is_integer() else float(self))  # 5, as in the book, and not 5.0


def given(**numbers: object) -> list[str]:
    """The names of the numbers that the student typed."""
    return [i for i, v in numbers.items() if v is not None and not isinstance(v, Usual)]


def yours(**letters: object) -> dict[str, str]:
    """The same, for .sources(): a number that the student typed beside a country is not the value of the book."""
    return dict.fromkeys(given(**letters), YOURS)


def typed_beside(model) -> dict[str, str]:
    """The numbers of this model that are not the usual ones of its function, so the student typed them beside the country."""
    import pymacro103

    if not model.function:
        return {}
    usual = {i: p.default for i, p in inspect.signature(getattr(pymacro103, model.function)).parameters.items()}
    values = {i: model.book_for_real.get(i, usual.get(model.arguments.get(i, i), v)) for i, v in model._numbers.items()}
    return {i: YOURS for i, v in model._numbers.items() if values[i] is None or not same(v, float(values[i]))}


# The table ------------------------------------------------------------------------------------------------


@lru_cache
def world() -> pd.DataFrame:
    """Every variable of every country and year. `source` in the attributes says from where each column comes."""
    return _data.countries()


def fits(t: pd.DataFrame) -> bool:
    """True for the table of the library, also a newer one: pm.data("countries", latest=True). A part of it is the table of a student."""
    return bool(t.attrs.get("countries")) and {*KEYS, *_data.VARIABLES} <= set(t.columns) and t.country.nunique() > 100


def own_table(data: object, country: str | None) -> pd.DataFrame:
    """The table of a student, with the names and the units of the library."""
    if isinstance(data, (str, Path)):
        try:
            data = pd.read_csv(data)
        except (OSError, pd.errors.ParserError, UnicodeDecodeError) as wrong:
            raise ValueError(f"The file {str(data)!r} could not be read as a table: {wrong}. data= takes a table of pandas, or the name of a CSV file.") from None
    try:
        t = pd.DataFrame(data).copy()
    except (ValueError, TypeError):
        raise ValueError('data= needs a table with one row for each year, such as data={"year": [2021, 2022], "investment_rate": [17, 16]}.') from None
    if t.index.name:
        t = t.reset_index()
    t.columns = [str(c).strip().lower().replace(" ", "_") for c in t.columns]
    if "year" not in t:
        raise ValueError(f"Your table needs a column year. It has: {', '.join(t.columns)}.")
    known = [c for c in t.columns if c in _data.VARIABLES]
    if not known:
        close = {c: difflib.get_close_matches(c, _data.VARIABLES, 1) for c in t.columns if c not in KEYS}
        hint = "".join(f" Did you mean {v[0]} with {c!r}?" for c, v in close.items() if v)
        raise ValueError(f'The library knows no column of your table: {", ".join(c for c in t.columns if c != "year")}.{hint} pm.data("variables") lists the names and the units.')
    if len(t) == 0:
        raise ValueError("Your table has no rows. It needs one row for each year.")
    free = [c for c in _data.VARIABLES if c not in known]
    for c in t.columns:  # a typing mistake would leave out a column without a word
        if c not in known and c not in KEYS and (near := difflib.get_close_matches(c, free, 1, 0.83)):
            raise ValueError(f"The library does not know the column {c!r} of your table. Did you mean {near[0]!r}? Change its name, or leave the column out.")
    for c in ("year", *known):
        try:
            t[c] = pd.to_numeric(t[c])
        except (ValueError, TypeError):
            raise ValueError(f"The column {c} of your table has something that is not a number.") from None
    if t.year.isna().any() or (t.year % 1 != 0).any():
        raise ValueError("The column year of your table needs whole numbers, such as 2023.")
    t["year"] = t.year.astype(int)
    if endless := [c for c in known if np.isinf(t[c]).any()]:
        raise ValueError(f"The column {endless[0]} of your table has a number without an end (infinity). Leave the cell empty when there is no number.")
    if t[known].isna().all(axis=None):
        raise ValueError(f"Your table has no number in {listed(known)}.")
    if "country" not in t:
        t["country"] = country or "My data"
    if (t.country.isna() | (t.country.astype(str).str.strip() == "")).any():
        raise ValueError("The column country of your table has an empty cell. Write the name of the country in each row, or leave out the column when the table has one country.")
    t["country"] = t.country.map(lambda i: match(i, world()) or str(i).strip())
    if t.duplicated(["country", "year"]).any():
        one = t[t.duplicated(["country", "year"])].iloc[0]
        raise ValueError(f"Your table has the year {one.year} of {the(one.country)} more than once.")
    for c in known:
        _check_numbers(t, c)
    return t[["country", "year", *known]].sort_values(["country", "year"], ignore_index=True)


def _as_in_the_library(t: pd.DataFrame, column: str) -> pd.Series:
    """The numbers of the library for the rows of this table. A part of its own table, or a series close to it, has the right unit."""
    return t[["country", "year"]].merge(world()[["country", "year", column]], how="left", on=["country", "year"])[column].set_axis(t.index)


def _check_numbers(t: pd.DataFrame, c: str) -> None:
    """Numbers that a column cannot have: below zero, or in another unit."""
    v, known = t[c].dropna(), _data.VARIABLES[c]
    if v.empty:
        return
    low = v[v <= 0] if c in ABOVE_ZERO else v[v < 0] if c in NOT_BELOW_ZERO else v[:0]
    if len(low):
        raise ValueError(f"The column {c} has {show(float(low.iloc[0]))} in {t.year[low.index[0]]}, and {known.what if known.what.startswith(('real GDP', 'GDP')) else with_article(known.what)} is {'always above zero' if c in ABOVE_ZERO else 'never below zero'}.")
    if c in OF_ALL and v.max() > 100:
        raise ValueError(f"The column {c} has {show(float(v.max()))} in {t.year[v.idxmax()]}, and it is in {known.unit.split(',')[0]}, so it cannot be above 100.")
    theirs = _as_in_the_library(t, c).loc[v.index]
    ratio = float((v / theirs).replace([np.inf, -np.inf], np.nan).abs().median()) if (theirs.notna() & (theirs != 0)).any() else float("nan")
    if 0.5 < ratio < 2:
        return
    unit = known.unit.split(",")[0]
    if known.never_small and v.max() <= 1:
        raise ValueError(f"The column {c} is in {unit}, so write 25 for a quarter, and not 0.25.")
    if c == "population" and (v.max() > 10_000 or ratio > 100):
        raise ValueError("The column population is in millions of people, so write 12 for 12 million, and not 12000 or 12000000.")
    if c in ("gdp_per_person", "capital_per_person") and (v.max() < 150 or ratio < 0.01):
        raise ValueError(f"The column {c} is in US dollars, and not in thousands, so write 9800, and not 9.8.")
    if c in ("price_level", "productivity_level") and (v.max() > 10 or ratio > 20):
        raise ValueError(f"The column {c} compares a country with the United States, so write 0.4 for 40 percent of the United States, and not 40.")


def small_numbers(t: pd.DataFrame, columns: list[str]) -> str:
    """A question for a table of the student: all numbers of a rate are below 1, so perhaps 5 percent stands there as 0.05."""
    found = []
    for c in columns:
        v = t[c].dropna().abs()
        if not _data.VARIABLES[c].unit.startswith("percent") or v.empty or not (v.max() < 0.2 or v.max() < 1 and len(v) >= 3):
            continue
        theirs = _as_in_the_library(t, c).abs().loc[v.index].dropna()
        if theirs.empty or theirs.max() >= 1 and not 0.5 < v.mean() / theirs.mean() < 2:
            found.append(c)
    return f"Check the unit: all your numbers of {listed(found)} are below 1. The library counts in percent, so 5 percent is 5, and not 0.05." if found else ""


def match(name: object, table: pd.DataFrame) -> str | None:
    """The name of a country in this table, from a name or from a code such as JPN."""
    return _data.match(name, table)


def find(name: object, table: pd.DataFrame, names: list[str] | None = None, why: str = "") -> str:
    """The same, with an explanation when there is none."""
    from pymacro103._words import suggest

    if not isinstance(name, str):
        raise ValueError(f'country needs one name in quotation marks, such as country="Bolivia", and not {name!r}.')
    one = match(name, table) or match(name, world())
    if one is None:
        raise ValueError(f'There is no country {name!r} in the data.{suggest(name.strip(), list(table.country.unique()))} pm.data("country list") lists all of them.')
    if names is not None and one not in names:
        if one in _data.LEFT_OUT:
            raise ValueError(f"{capital(the(one))} is left out of this graph, because {_data.LEFT_OUT[one]}.")
        raise ValueError(f"The data are not complete for {the(one)}{why}, so this graph leaves it out.")
    return one


# The numbers ----------------------------------------------------------------------------------------------


class Fact(float):
    """A number from the data. `what` completes the sentence "s = 0.141 is …"."""

    what: str
    years: tuple[int, int]
    count: int
    columns: tuple[str, ...]
    source: str

    def __new__(cls, value: float, what: str, years: tuple[int, int], count: int, columns: tuple[str, ...], source: str):
        made = super().__new__(cls, clean(float(f"{float(value):.4g}")))
        made.what, made.years, made.count, made.columns, made.source = what, years, count, columns, source
        return made

    def __repr__(self) -> str:
        return repr(float(self))

    def __deepcopy__(self, memo: dict) -> Fact:
        return self


def listed(parts: list[str]) -> str:
    """one, two, and three"""
    return " and ".join(parts) if len(parts) < 3 else f"{', '.join(parts[:-1])}, and {parts[-1]}"


def span(years: tuple[int, int]) -> str:
    return str(years[0]) if years[0] == years[1] else f"{years[0]} to {years[1]}"


Note = str | dict  # one text, or {letters: text}, such as {"k": "The economy starts in its steady state."}


def keyed(note: Note) -> list[tuple[tuple[str, ...], str]]:
    """A note in parts: the letters that a text is about, and the text. A text is told only while its letters keep the number of the data or of the book."""
    if isinstance(note, str):
        return [((), note)]
    return [((i,) if isinstance(i, str) and i else tuple(i), text) for i, text in note.items()]


def notes(*parts: Note) -> Note:
    """Several notes as one: notes("A text.", {"k": "Another one."}). It stays one text when no part is about a letter."""
    found: dict = {}
    for letters, text in (pair for part in parts for pair in keyed(part)):
        if text:
            found[letters] = f"{found[letters]} {text}" if letters in found else text
    return found if any(found) else found.get((), "")


@dataclass
class Told:
    """What a model with true data knows about its numbers."""

    country: str
    facts: dict[str, Fact]  # by the letter of the model
    book: list[str]  # the letters that keep the value of the book
    derived: dict[str, str]  # numbers that follow from the others, and how
    note: Note = ""
    real: Real | None = None

    def said(self, model) -> str:
        """The note without the texts that are not true any more, because the student moved or typed one of their numbers. "=d" lets a typed d pass."""
        return " ".join(text for letters, text in keyed(self.note) if text and all(self._untouched(model, i) for i in letters))

    def _untouched(self, model, letter: str) -> bool:
        at, typed_too = model.of_data_all | model.of_data, letter.startswith("=")
        letter = letter.removeprefix("=")
        letter = letter if letter in model._numbers else next((i for i, v in model.arguments.items() if v == letter), letter)  # k, or its name k0
        return letter in model._numbers and letter in at and same(model._numbers[letter], at[letter]) and (typed_too or self.derived.get(letter) != YOURS)

    def parts(self, model) -> tuple[str, str, str, list[str]]:
        """What the data set, what the book sets and what the student typed, the note, and the sources. A number that .change() moved is not the one of the data or of the book any more."""
        now = {i: v for i, v in model._numbers.items() if i in model.of_data_all or i in self.facts}
        moved = [i for i, v in now.items() if i in (at := model.of_data_all | model.of_data) and not same(v, at[i])]
        facts = "; ".join(f"{model._symbol(i)} = {show(v)} is {v.what}" + (f", and it is {show(now[i])} here" if i in moved else "") for i, v in self.facts.items())
        book = [f"{model._symbol(i)} = {show(now[i])}" for i in self.book if i in now and i not in moved]
        typed = [f"{model._symbol(i)} = {show(v)}" for i, v in now.items() if i not in self.facts and i not in model.quiet and (i in moved or self.derived.get(i) == YOURS)]
        words = [f"Usual values, and not from the data: {listed(book)}."] if book else []
        words += [f"Your number{'s' if len(typed) > 1 else ''}: {listed(typed)}."] if typed else []
        return f"{capital(the(self.country))}: {facts}.", " ".join(words), self.said(model), [v.source for v in self.facts.values()]


def same(a: float, b: float) -> bool:
    return abs(a - b) < 1e-9 * max(1, abs(a))


def sentence(models: list) -> str:
    """The last line of a graph: where each number comes from. Two economies share what is the same for both."""
    told = [m.true.parts(m) for m in models if m.true is not None]
    if not told:
        return ""
    once = [" ".join(dict.fromkeys(i for i in column if i)) for column in list(zip(*told, strict=True))[:3]]
    sources = "; ".join(dict.fromkeys(s for *_, all_ in told for text in all_ for s in text.split("; ") if s))
    return " ".join(i for i in (*once, f"Data: {sources}") if i)


class Real:
    """One country in the data, over some years."""

    def __init__(
        self, country: str | None, start: int | None = None, end: int | None = None, data: object = None, *,
        since: int = 1990, together: tuple[str, ...] = (), least: int = 5,
    ):  # fmt: skip
        """since: the first year when the student names none. together: columns whose numbers have to come from the same years.
        least: the number of years that an average needs, or all of them when the student chooses a shorter time."""
        base = world()
        self.own: list[str] = []  # the columns of the student
        self.mine: list[str] = []  # and the countries
        self.given = data
        if data is not None and isinstance(data, pd.DataFrame) and fits(data):
            base = data
        elif data is not None:
            mine = own_table(data, country)
            self.own = [c for c in mine if c in _data.VARIABLES]
            names = list(dict.fromkeys(mine.country))
            if country is None:
                if len(names) > 1:
                    raise ValueError(f"Your table has {len(names)} countries. Choose one of them, such as country={names[0]!r}.")
                country = names[0]
            elif (match(country, base) or country) not in names:
                raise ValueError(f"Your table has no country {country!r}. It has: {', '.join(names[:12])}.")
            attrs = base.attrs
            base = pd.concat([base[~base.country.isin(names)], mine], ignore_index=True)
            base.attrs = attrs
            self.mine = names
        if country is None:
            raise ValueError('start, end, and year choose years of the data, so they need a country too, such as country="Bolivia", or your own table with data=.')
        self.table = base
        self.country = country if self.own and country in self.mine else find(country, base)
        for name, year in (("start", start), ("end", end)):
            if year is not None and (isinstance(year, bool) or not isinstance(year, (int, np.integer))):
                raise ValueError(f"{name} is a year, such as {name}=2000, and not {year!r}.")
        if start is not None and end is not None and start > end:
            raise ValueError(f"start={start} is later than end={end}.")
        if start is None and end is not None and end < since and not self.own:
            raise ValueError(f"Without start=, the years begin in {since}, and end={end} is before that. Choose the first year too, such as start={end - 20}.")
        self.all = base[base.country == self.country].sort_values("year")
        self.start, self.end, self.since, self.least = start, end, since, least
        rows = self.all
        if start is not None or not self.own:
            rows = rows[rows.year >= (since if start is None else start)]
        if end is not None:
            rows = rows[rows.year <= end]
        if both := [c for c in together if not self.own or c in self.own]:
            rows = rows.dropna(subset=both)
        self.rows, self.together = rows, both
        self.ask = small_numbers(base[base.country == self.country], self.own) if self.own and self.country in self.mine else ""

    def has(self, *columns: str) -> bool:
        """False when the table of the student lacks a column: then the model keeps the value of the book."""
        return not self.own or all(c in self.own for c in columns)

    def need(self, *columns: str) -> None:
        """Some models need all of their columns from the same table."""
        if not self.has(*columns):
            lost = [c for c in columns if c not in self.own]
            raise ValueError(f"This model needs {len(columns)} columns of your table: {listed(list(columns))}. It has no {listed(lost)}.")

    def source(self, *columns: str) -> str:
        return "; ".join(dict.fromkeys(self.source_of(c) for c in columns))

    def source_of(self, column: str) -> str:
        if column in self.own and self.country in self.mine:
            return OWN
        return _data.source_of(column, self.country, self.table)

    def values(self, *columns: str, least: int | None = None) -> pd.DataFrame:
        """The years with data for all of these columns, with the year as the index."""
        self.comparable(*columns)
        t = self.rows.dropna(subset=list(columns)).set_index("year")[list(columns)]
        least = self.least if least is None else least
        if self.start is not None and self.end is not None:
            least = min(least, self.end - self.start + 1)
        if self.own:
            least = min(least, 1)
        if len(t) < least:
            raise ValueError(self._why(columns, len(t), least))
        return t

    def comparable(self, *columns: str) -> None:
        """One rule for all models: a country whose prices in dollars are broken has no level in dollars. Its growth rates and its percentages stay."""
        if self.country in _data.LEFT_OUT and any(c in IN_DOLLARS and not (c in self.own and self.country in self.mine) for c in columns):
            raise ValueError(f"{capital(the(self.country))} is left out here, because {_data.LEFT_OUT[self.country]}. So its income in dollars says nothing. ")

    def years_with(self, column: str) -> list[int]:
        """The years of this country that have the column, of those that the student chose."""
        t = self.all[(self.all.year >= (self.start if self.start is not None else -9999 if self.own else self.since)) & (self.all.year <= (9999 if self.end is None else self.end))]
        return [int(y) for y in t.dropna(subset=[column]).year]

    def _why(self, columns: tuple[str, ...], count: int, least: int) -> str:
        every = list(dict.fromkeys([*columns, *self.together]))
        lost = [c for c in every if len(self.years_with(c)) < least] or every  # the column that is missing, also when the model needs it only for the same years
        words = listed([with_article(_data.VARIABLES[c].what) for c in lost])
        where = the(self.country)
        have = self.all.dropna(subset=[c for c in every if c in self.all])
        if have.empty:
            nothing = [c for c in every if self.all[c].isna().all()]
            if nothing:
                return f"The data have nothing about {listed([with_article(_data.VARIABLES[c].what) for c in nothing])} of {where}{', and this model needs it' if not set(nothing) & set(columns) else ''}."
            return f"The data have no year in which {where} has all of these: {words}."
        years = [int(y) for y in have.year]
        first = self.start if self.start is not None else self.since
        when = f"in {first}" if self.end == first else f"from {first} to {self.end}" if self.end is not None else f"since {first}"
        have_ = f"in {years[0]}" if len(years) == 1 else f"for {len(years)} years between {years[0]} and {years[-1]}"
        all_ = " all of them" if len(every) > 1 else ""
        return (
            f"The data have too few years for {words} of {where}: {count} {when}, and this needs at least {least}. "
            f"They have{all_ or ' data'} {have_}. Choose other years with start= and end=."
        )

    def gaps(self, columns: tuple[str, ...], count: int, least: int) -> ValueError:
        """The last years without a gap are too few: which column has the gaps, and how many years a model needs."""
        def holes(c: str) -> bool:
            years = self.years_with(c)
            return not years or years[-1] - years[0] + 1 > len(years)

        found = [c for c in columns if holes(c)]
        words = listed([with_article(_data.VARIABLES[c].what) for c in found or columns])
        if not found:
            years = sorted(set.intersection(*(set(self.years_with(c)) for c in columns)))
            these = f"{years[0]} to {years[-1]} are only {len(years)}" if len(years) > 1 else "there is only one" if years else "there is none"
            return ValueError(f"This needs at least {least} years of {the(self.country)} with {words}, and {these}. Choose more years with start= and end=.")
        return ValueError(
            f"The data of {the(self.country)} have gaps for {words} in these years. This needs at least {least} years without a gap, and the last ones are {count}. Choose other years with start= and end=."
        )

    def window(self, *columns: str, first: int, last: int) -> tuple[int, int]:
        """The years for a graph of many countries: the ones that the student chose, or the ones of the own table, or the usual ones."""
        start, end = self.start, self.end
        if self.own and self.country in self.mine and self.has(*columns):
            years = self.all.dropna(subset=list(columns)).year
            start, end = (int(years.min()) if start is None else start), (int(years.max()) if end is None else end)
        return (first if start is None else start), min(last, last if end is None else end)

    # Each of these gives one number of a model, or None when the table of the student lacks the column ------------

    def fact(self, value: float, what: str, years: object, *columns: str) -> Fact:
        """Any other number: the value, what it is, and the years behind it."""
        years = [int(y) for y in years]
        return Fact(value, what, (years[0], years[-1]), len(years), columns, self.source(*columns))

    def mean(self, column: str, scale: float = 1, least: int | None = None) -> Fact | None:
        """The simple average over the years."""
        if not self.has(column):
            return None
        t = self.values(column, least=least)[column]
        what = _data.VARIABLES[column].what
        if len(t) == 1:
            return self.fact(scale * t.iloc[0], f"the {what} of {t.index[0]}", t.index, column)
        return self.fact(scale * t.mean(), f"the average {what}, {span((t.index[0], t.index[-1]))}{self._gaps(t.index)}", t.index, column)

    def growth(self, column: str, scale: float = 1) -> Fact | None:
        """The constant (compound) growth rate between the first year and the last one."""
        if not self.has(column):
            return None
        t = self.values(column, least=2)[column]
        if len(t) < 2:
            raise ValueError(f"A growth rate of {_data.VARIABLES[column].what} needs two years with data.")
        n = int(t.index[-1] - t.index[0])
        rate = 100 * ((t.iloc[-1] / t.iloc[0]) ** (1 / n) - 1)
        return self.fact(scale * rate, f"the average (compound) growth rate of {with_article(_data.VARIABLES[column].what)}, {t.index[0]} to {t.index[-1]}", (t.index[0], t.index[-1]), column)

    def last(self, column: str, scale: float = 1, first: bool = False) -> Fact | None:
        """The value of the last year with data, or of the first one."""
        if not self.has(column):
            return None
        t = self.values(column, least=1)[column]
        n = 0 if first else -1
        return self.fact(scale * t.iloc[n], f"the {_data.VARIABLES[column].what} of {t.index[n]}", [t.index[n]], column)

    def _gaps(self, years: object) -> str:
        years = list(years)
        holes = years[-1] - years[0] + 1 - len(years)
        return f" ({len(years)} years with data)" if holes else ""

    # The model ------------------------------------------------------------------------------------------------

    def fits(self, kind: type, facts: dict[str, Fact | None]) -> None:
        """A few countries have numbers that a model cannot take, such as a government that earns more interest than it pays."""
        for i, v in facts.items():
            low, high = kind.limits.get(i, (0, 1) if i in kind.parts else (None, None))[:2]
            if v is None or ((low is None or v >= low) and (high is None or v <= high)):
                continue
            word = kind.arguments.get(i, i)
            raise ValueError(
                f"The model does not fit {the(self.country)} in these years. The data say {word} = {show(v)}, {v.what}, and the model takes only numbers from {show(low)} to {show(high)} for {word}. "
                "Choose other years with start= and end=, or another country."
            )

    def tell(self, model, facts: dict[str, Fact | None], note: Note = "", derived: dict[str, str] | None = None):
        """Give the model its story. `facts` has the letters of the model that the data could set, and `derived` the ones that follow from others.

        note: a text for the source line, or {letters: text}. {"k": "…", ("s", "n"): "…"} shows each text only while its letters keep the numbers of
        this moment, and not after .change() or beside a number that the student typed. Use it for every text that names the value of a letter.
        "=d" in the place of "d" is for a text that is also true with a typed d, and only a later change makes it false.
        """
        found = {i: v for i, v in facts.items() if isinstance(v, Fact)}
        if not found:
            needs = sorted({c for c in _data.VARIABLES if c in self.own})
            raise ValueError(f"This model uses no column of your table ({', '.join(needs)}). Look at the arguments of the function for the columns that it needs.")
        model.of_data_all = {i: model._numbers[i] for i in model._numbers}
        model.of_data = {i: model._numbers[i] for i in found if i in model._numbers}
        derived = {i: v for i, v in typed_beside(model).items() if i not in found} | (derived or {})
        model.true = Told(self.country, found, [i for i in model._numbers if i not in found and i not in model.quiet and i not in derived], derived, notes(note, self.ask), self)
        return with_data_graph(model)


def with_data_graph(model):
    """A model with a country can have one more graph: the model beside the data of this country."""
    if model.called:
        model.graphs = model.graphs | {"data": "_draw_data"}
    return model


def same_story(model, first, new: tuple[str, ...] = ()):
    """`model` is `first` in another form, so its numbers come from the same data. `new` are letters that start where they change nothing."""
    if first.true is None:
        return model
    model.true, model.of_data, model.of_data_all = first.true, first.of_data, first.of_data_all | {i: model._numbers[i] for i in new}
    return with_data_graph(model)


def refuse(country: object, data: object, **numbers: object) -> None:
    """With a real country, some numbers come from the data, so the same number in the same call would be a second one."""
    if typed := given(**numbers):
        who = f"country={country!r}" if country is not None else "data="
        one = typed[0]
        it, come = ("it", "comes") if len(typed) == 1 else ("them", "come")
        raise ValueError(f"With {who}, {listed(typed)} {come} from the data. For a what-if, change {it} afterwards: .change({one}={numbers[one]!r}).")


# Many countries -------------------------------------------------------------------------------------------


def across(table: pd.DataFrame, start: int, end: int, make: dict[str, tuple[str, str]], least: float = 0.9, large: float = LARGE, keep: tuple[str, ...] = ()) -> pd.DataFrame:
    """One row for each country: make["s"] = ("investment_rate", "mean"), or "growth", "first", or "last".

    A country needs data for at least 90 percent of the years, and for the first and the last one when a growth rate needs them.
    Countries with fewer than 1 million people at the end, or without data on their population, are left out, but not the ones in `keep`, and so are the ones of LEFT_OUT.
    """
    t = table[(table.year >= start) & (table.year <= end)]
    out = {}
    for name, (column, how) in make.items():
        wide = t.pivot(index="year", columns="country", values=column).reindex(range(start, end + 1))
        enough = wide.notna().sum() >= least * (end - start + 1)
        if how == "mean":
            out[name] = wide.mean().where(enough)
        elif how == "growth":
            out[name] = 100 * ((wide.loc[end] / wide.loc[start]) ** (1 / (end - start)) - 1)
        else:
            out[name] = wide.loc[start if how == "first" else end]
    found = pd.DataFrame(out).replace([np.inf, -np.inf], np.nan).dropna()
    people = t.dropna(subset=["population"]).sort_values("year").groupby("country").population.last()
    small = people.index[people < large]
    unknown = found.index.difference(people.index)  # without its population, nobody knows if a country is small
    return found.drop(index=[i for i in found.index if ((i in small or i in unknown) and i not in keep) or i in _data.LEFT_OUT])


def table_of_sources(model) -> Table:
    """Where each number of a model comes from: the data, the book, or the student."""
    told: Told | None = getattr(model, "true", None)
    rows, where, notes = [], [], []
    for i, v in model._numbers.items():
        if i in model.quiet:
            continue
        fact = told.facts.get(i) if told else None
        if fact is not None and same(v, told_value(model, i)):
            text, source = capital(fact.what), fact.source
        elif fact is not None:
            text, source = f"Your number. The data say {show(fact)}, {fact.what}", fact.source
        elif told and i in model.of_data_all and same(v, model.of_data_all[i]):
            text, source = capital(told.derived.get(i, "the usual value of the library")), ""
        else:
            text, source = "Your number" if told else "The usual value of the library, or your number", ""
        rows.append({"meaning": model.meaning.get(i, ""), "value": v, "where it comes from": text})
        where.append(model.arguments.get(i, i) if model.arguments.get(i, i).isascii() else i)
        if source:
            notes += source.split("; ")
    title = f"The numbers of {the(model.place)}"
    note = ("Data: " + "; ".join(dict.fromkeys(notes)) + ". ") if notes else ""
    if told:
        note += told.said(model)
    if not told:
        note = 'With country="Bolivia" in the function, true data set some of these numbers.' if model.real_letters else ""
    return Table(title, pd.DataFrame(rows, index=pd.Index(where)), note=note.strip())


def told_value(model, letter: str) -> float:
    return model.of_data.get(letter, float("nan"))


Loader = Callable[[], pd.DataFrame]
