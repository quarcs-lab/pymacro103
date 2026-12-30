"""True data, ready to use with one command."""

from __future__ import annotations

import unicodedata
from collections.abc import Callable
from dataclasses import dataclass
from functools import lru_cache
from importlib.resources import files

import pandas as pd

PENN = "Penn World Table 11.0 (Feenstra, Inklaar, and Timmer 2015), CC BY 4.0"
UNITED_STATES = "U.S. Bureau of Economic Analysis (consumption, GDP, and prices) and Board of Governors of the Federal Reserve System (interest rate), via FRED, October 15, 2026, public domain"
MADDISON = "Maddison Project Database 2023 (Bolt and van Zanden 2024), CC BY 4.0"
WORLD_BANK = "World Bank, World Development Indicators, December 2026, CC BY 4.0"
RESEARCH = "World Bank, World Development Indicators (from the UNESCO Institute for Statistics), December 16, 2026, CC BY 4.0"
POPULATION = "until 1950, McEvedy and Jones (1978) and United Nations (1999), from the U.S. Census Bureau, Historical Estimates of World Population; since 1960, World Bank, World Development Indicators, CC BY 4.0"
SCHOOLING = "World Bank, World Development Indicators (secondary school and population by age), CC BY 4.0"
LEFT_OUT = {"Venezuela": "hyperinflation broke its price data in 2023"}
SHORT = {  # other names of a country, without accents and without "the"
    "usa": "united states",
    "us": "united states",
    "united states of america": "united states",
    "uk": "united kingdom",
    "britain": "united kingdom",
    "great britain": "united kingdom",
    "korea": "south korea",
    "republic of korea": "south korea",
    "turkey": "turkiye",
    "czech republic": "czechia",
    "ivory coast": "cote d'ivoire",
    "burma": "myanmar",
    "holland": "netherlands",
    "swaziland": "eswatini",
    "cape verde": "cabo verde",
    "macedonia": "north macedonia",
    "east timor": "timor-leste",
    "macau": "macao",
    "naoero": "nauru",
    "eurozone": "euro area",
    "west bank and gaza": "state of palestine",
    "drc": "democratic republic of the congo",
    "uae": "united arab emirates",
    "palestine": "state of palestine",
    "russian federation": "russia",
    "viet nam": "vietnam",
    "dr congo": "democratic republic of the congo",
    "democratic republic of congo": "democratic republic of the congo",
    "republic of the congo": "congo",
}


@lru_cache
def _file(name: str) -> pd.DataFrame:
    with (files("pymacro103") / "datasets" / name).open(encoding="utf-8") as file:
        return pd.read_csv(file)


def _united_states() -> pd.DataFrame:
    return _file("united_states_quarterly.csv").assign(country="United States")


# One table for all countries and years ----------------------------------------------------------------------


@dataclass(frozen=True)
class Variable:
    """A column of the table of countries: its name in a sentence, its unit, and its source."""

    what: str
    unit: str
    source: str
    never_small: bool = False  # a share in percent that is never below one, so 0.25 is a mistake in the unit


VARIABLES = {
    "population": Variable("population", "millions of people", PENN),
    "gdp_per_person": Variable("GDP per person", "US dollars of 2021, international prices (PPPs), to compare countries", PENN),
    "real_gdp": Variable("real GDP", "millions of US dollars of 2021, national prices, for growth over the years", PENN),
    "real_capital": Variable("capital stock", "millions of US dollars of 2021, national prices", PENN),
    "capital_per_person": Variable("capital per person", "US dollars of 2021, international prices (PPPs), estimate of the book with 5 percent depreciation", PENN),
    "workers": Variable("number of workers", "millions of people", PENN),
    "investment_rate": Variable("investment rate", "percent of GDP, international prices", PENN, True),
    "human_capital": Variable("human capital of a worker", "index, from years of schooling and their returns", PENN),
    "labor_share": Variable("labor share", "percent of GDP", PENN, True),
    "productivity": Variable("total factor productivity", "index, 2021 = 1, national prices, for growth over the years", PENN),
    "productivity_level": Variable("total factor productivity", "United States = 1 in the same year, to compare countries", PENN),
    "price_level": Variable("price level of GDP", "United States = 1 in the same year", PENN),
    "exchange_rate": Variable("exchange rate", "national currency for one US dollar, average of the year", PENN),
}  # fmt: skip
def source_of(column: str, country: str = "", table: pd.DataFrame | None = None) -> str:
    return VARIABLES[column].source


def countries() -> pd.DataFrame:
    """The table of all countries."""
    t = _file("penn.csv")[["country", "code", "year", *VARIABLES]].sort_values(["country", "year"], ignore_index=True)
    t.attrs["countries"] = True
    return t


def _current_account() -> pd.DataFrame:
    t = _file("current_account.csv")
    return t.assign(saving=(t.investment + t.current_account).round(3))


def _variables() -> pd.DataFrame:
    t, rows = countries(), []
    for i, v in VARIABLES.items():
        one = t.dropna(subset=[i])
        rows.append({"variable": i, "what it is": v.what, "unit": v.unit, "countries": one.country.nunique(), "first_year": int(one.year.min()), "last_year": int(one.year.max()), "source": v.source})
    return pd.DataFrame(rows)


def _country_list() -> pd.DataFrame:
    """Each country, and the years for which each group of data has something."""
    t = countries()
    out = t.drop_duplicates("country")[["country", "code"]].set_index("country")
    for name, column in {"income": "gdp_per_person", "capital": "capital_per_person", "labor share": "labor_share"}.items():
        years = t.dropna(subset=[column]).groupby("country").year.agg(["min", "max"])
        out[name] = (years["min"].astype(str) + "–" + years["max"].astype(str)).reindex(out.index).fillna("")
    return out.reset_index()


def _groups() -> pd.DataFrame:
    t = _file("groups.csv").rename(columns={"euro": "euro area", "income": "income level"} | {i: i.upper() for i in ("oecd", "g7", "g20")})
    return t.assign(**{i: t[i].map({True: "yes", False: ""}) for i in ("OECD", "G7", "G20", "euro area")})


TABLES: dict[str, tuple[str, str, Callable[[], pd.DataFrame]]] = {
    "countries": (
        f"the table behind country= in the models: {len(VARIABLES)} variables for 185 countries, by year, 1950 to 2023",
        PENN,
        countries,
    ),
    "variables": ("the columns of the table of countries: what each one is, its unit, its years, and its source", "pymacro103, notes on the data", _variables),
    "country list": ("the names of all countries, and the years for which they have data", "the table of countries", _country_list),
    "groups": (
        "the groups of each country: its region, its income level, and the clubs that it belongs to",
        "World Bank, list of economies with their regions and income levels, CC BY 4.0; member lists of the OECD, the G7, the G20, and the euro area",
        _groups,
    ),
    "united states": (
        "consumption per person, GDP per person, consumption prices, and the interest rate of Treasury bills in the United States, by quarter, 1947 to 2026",
        UNITED_STATES,
        _united_states,
    ),
    "maddison": ("GDP per person of 169 countries, by year, 1820 to 2022, with gaps before 1950", MADDISON, lambda: _file("maddison.csv")),
    "accounting": ("hours of work, output per worker, and the capital-output ratio, one row for each country and year", PENN, lambda: _file("accounting.csv")),
    "schooling": ("secondary school of the people of working age, for 1960 to 1985 and for 1990 to 2023", SCHOOLING, lambda: _file("schooling.csv")),
    "current account": ("saving, investment, and the current account, one row for each country and year, 1970 to 2025", WORLD_BANK, _current_account),
    "research spending": ("spending on research and development: 12 countries by year since 1996, and the last year with data of 144 others", RESEARCH, lambda: _file("research_spending.csv")),
    "world population": ("world population, 10,000 BCE to 2025", POPULATION, lambda: _file("world_population.csv")),
}
COLUMNS: dict[str, dict[str, str]] = {  # what stands in each column
    "countries": {i: v.unit for i, v in VARIABLES.items()},
    "united states": {
        "consumption_per_person": "US dollars of 2017, at the rate of a year", "gdp_per_person": "US dollars of 2017, at the rate of a year",
        "consumption_prices": "index, 2017 = 100", "treasury_bill_rate": "percent a year, 3 months, average of the quarter",
    },
    "maddison": {"gdp_per_person": "US dollars of 2011, international prices (PPPs)"},
    "accounting": {"hours": "hours a year of one worker", "output_per_worker": "US dollars of 2021, international prices (PPPs)", "capital_output_ratio": "years of output, both at the prices of the year (PPPs)"},
    "schooling": {"schooling": "percent of the people from 15 to 64 years who are in secondary school, average of the period", "schooling_years": "number of years with data", "oil": "1 for oil producers"},
    "current account": {"current_account": "percent of GDP", "investment": "percent of GDP", "saving": "percent of GDP, investment plus the current account"},
    "research spending": {"research_spending": "percent of GDP"},
    "world population": {"population": "millions of people"},
}  # fmt: skip


def data(name: str | None = None) -> pd.DataFrame:
    """Load a table of real data.

    pm.data()                   the list of tables
    pm.data("countries")        income, capital, population, and the labor share, one row for each country and year
    pm.data("variables")        what each column is, its unit, and its source
    pm.data("country list")     the names of all countries, and their years
    pm.data("groups")           the region and the income level of each country, and whether it is in the OECD, the G7, the G20, and the euro area
    pm.data("united states")    consumption, prices, and the interest rate, one row for each quarter
    pm.data("maddison")         GDP per person since 1820
    pm.data("current account")  saving, investment, and the current account

    The source of a table is in `.attrs["source"]`.
    """
    if name is None:
        what = [words for words, _, _ in TABLES.values()]
        return pd.DataFrame({"table": TABLES.keys(), "what it holds": what}).set_index("table")
    from pymacro103._words import suggest

    if name not in TABLES:
        raise ValueError(f"There is no table {name!r}.{suggest(name, list(TABLES))} You can load: {', '.join(TABLES)}.")
    words, source, load = TABLES[name]
    table = load().copy()
    table.attrs |= {"title": words, "columns": COLUMNS.get(name, {})}
    table.attrs["source"] = source
    return table


def _plain(name: str) -> str:
    """The Gambia becomes gambia, and Côte d'Ivoire becomes cote d'ivoire."""
    letters = unicodedata.normalize("NFKD", name.strip().lower().replace("\u2019", "'"))
    return "".join(c for c in letters if not unicodedata.combining(c)).removeprefix("the ")


def match(name: object, table: pd.DataFrame) -> str | None:
    every = table.drop_duplicates("country")
    word = _plain(str(name))
    word = SHORT.get(word, word)
    found = every.country[(every.country.map(_plain) == word) | (every.code == str(name).strip().upper())]
    return str(found.iloc[0]) if len(found) else None
