"""Groups of countries: the regions and income levels of the World Bank, and the OECD, the G7, the G20, and the euro area.

A group has its members of today, also when the data are about earlier years.
"""

from __future__ import annotations

from functools import lru_cache

import pandas as pd

from pymacro103 import _data

CLUBS = {"oecd": "members of the OECD", "g7": "members of the G7", "g20": "members of the G20", "euro area": "members of the euro area"}
INCOMES = ("high income", "upper middle income", "lower middle income", "low income")
SOURCE = "World Bank, list of economies with their regions and income levels, CC BY 4.0"


@lru_cache
def groups() -> pd.DataFrame:
    """One row for each country: its region, its income level, and True for the clubs that it belongs to."""
    return _data._file("groups.csv")


def group_names() -> list[str]:
    """The names that a student can type, such as "OECD", "South Asia", or "low income"."""
    return ["all", "OECD", "G7", "G20", "euro area", *sorted(groups().region.dropna().unique()), *INCOMES]


def members(name: object) -> tuple[list[str], str] | None:
    """The countries of a group, and how a sentence names them. None when it is no group."""
    if not isinstance(name, str):
        return None
    g, word = groups(), " ".join(name.lower().replace("&", "and").replace("_", " ").replace("-", " ").split())
    if word in ("all", "all countries", "world"):
        return list(g.country), "countries"
    word = {"eurozone": "euro area", "the euro area": "euro area", "latin america": "latin america and caribbean", "latin america and the caribbean": "latin america and caribbean", "subsaharan africa": "sub saharan africa"}.get(word, word)
    if word in CLUBS:
        return list(g[g["euro" if word == "euro area" else word]].country), CLUBS[word]
    word = word.removesuffix(" countries")
    if word in INCOMES:
        return list(g[g.income == word.removesuffix(" income")].country), f"{word} countries"
    rows = g[g.region.str.lower().str.replace("-", " ") == word]
    return (list(rows.country), f"countries in {rows.region.iloc[0]}") if len(rows) else None


__all__ = ["CLUBS", "SOURCE", "group_names", "groups", "members"]
