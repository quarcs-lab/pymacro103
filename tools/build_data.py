"""Make the data files for growth and income from their public sources.

    python tools/build_data.py path/to/macro102-site/data                                    maddison, accounting, and schooling
    python tools/build_data.py path/to/macro102-site/data path/to/pymacro102/datasets        also the current account
    python tools/build_data.py path/to/macro102-site/data path/to/pymacro102/datasets --online   also research and population, from the World Bank

The folder is https://github.com/quarcs-lab/macro102-site/tree/main/data . It holds the Penn World Table 11.0, the Maddison Project Database 2023,
and the World Development Indicators of the World Bank in simple files, and its README files say how each one was made. This script takes only the
columns that the library uses, and gives each country the name that it has in all tables of the library.
"""

import csv
import json
import sys
from pathlib import Path
from urllib.request import urlopen

import pandas as pd

HERE = Path(__file__).resolve().parents[1] / "src" / "pymacro103" / "datasets"
DOLLARS_OF_2022 = 1.2902  # the data folder has the income of Maddison in dollars of 2022, and this factor brings back the ones of 2011
OLD = {"SUN": "Soviet Union", "CSK": "Czechoslovakia", "YUG": "Yugoslavia", "PRK": "North Korea", "TWN": "Taiwan", "PRI": "Puerto Rico"}  # not in the list of countries of the World Bank
API = "https://api.worldbank.org/v2/country/{}/indicator/{}?format=json&per_page=500{}"
LONG = ("USA", "JPN", "KOR", "CHN", "DEU", "FRA", "GBR", "ITA", "ISR", "SWE", "BRA", "BOL")  # research spending over the years
WRONG = {  # two numbers of the World Bank of December 16, 2026 that cannot be right, and the ones of its version of July 13, 2026
    "BGR": (2023, 0.7922),  # 1.5525 is this number times 1.96, the leva in one euro
    "VEN": (2014, 0.3371),  # the version of December has 7,851,616,267 percent for 2016
}
CENSUS = """
-10000 4, -5000 5, -4000 7, -3000 14, -2000 27, -1000 50, -500 100, -200 150, 1 170, 200 190, 400 190, 500 190, 600 200, 700 210, 800 220, 900 240, 1000 265,
1100 320, 1200 360, 1300 360, 1400 350, 1500 425, 1600 545, 1650 545, 1700 610, 1750 720, 1800 900, 1850 1200, 1900 1625
"""  # McEvedy and Jones (1978), in the table "Historical Estimates of World Population" of the U.S. Census Bureau, millions of people
UNITED_NATIONS = "1910 1750, 1920 1860, 1930 2070, 1940 2300, 1950 2520"  # United Nations (1999), The World at Six Billion, in the same table


def names() -> dict[str, str]:
    t = pd.read_csv(HERE / "groups.csv")
    return dict(zip(t.code, t.country, strict=True)) | OLD


def short(x: object, digits: int = 5) -> str:
    return "" if pd.isna(x) else f"{float(x):.{digits}g}"


def write(name: str, t: pd.DataFrame, digits: dict[str, int]) -> None:
    for c, n in digits.items():
        t[c] = [short(v, n) for v in t[c]]
    t.to_csv(HERE / name, index=False, quoting=csv.QUOTE_MINIMAL, lineterminator="\n")
    print(f"{name}: {len(t)} rows, {(HERE / name).stat().st_size // 1000} KB")


def maddison(data: Path) -> None:
    """GDP per person since 1820. The years before 1870 come from the file of the long run, which has 1820 only."""
    every, long = pd.read_csv(data / "ch03" / "maddison_world.csv"), pd.read_csv(data / "ch03" / "maddison_longrun.csv")
    first = long[long.year == 1820].assign(gdp_per_person=lambda t: 500 * t.gdppc_x500)
    every = every.assign(gdp_per_person=every.gdppc / DOLLARS_OF_2022)
    t = pd.concat([first, every])[["iso3", "country", "year", "gdp_per_person"]].dropna()
    known = names()
    t["country"] = [known.get(c, n) for c, n in zip(t.iso3, t.country, strict=True)]
    write("maddison.csv", t.rename(columns={"iso3": "code"})[["country", "code", "year", "gdp_per_person"]].sort_values(["country", "year"]), {"gdp_per_person": 4})


def accounting(data: Path) -> None:
    """The columns for the two kinds of accounting that penn.csv does not have."""
    t = pd.read_csv(data / "appD" / "pwt_accounting.csv")
    known = names()
    out = pd.DataFrame({
        "country": [known.get(c, n) for c, n in zip(t.iso3, t.country, strict=True)], "code": t.iso3, "year": t.year, "hours": t.avh,
        "output_per_worker": t.rgdpo / t.emp, "capital_output_ratio": t.cn / t.cgdpo,
    })  # fmt: skip
    write("accounting.csv", out.dropna(subset=["output_per_worker", "capital_output_ratio"], how="all").sort_values(["country", "year"]), {"hours": 5, "output_per_worker": 5, "capital_output_ratio": 4})


def schooling(data: Path) -> None:
    t = pd.read_csv(data / "appF" / "pwt_mrw.csv")
    known = names()
    out = pd.DataFrame({"country": [known.get(c, n) for c, n in zip(t.iso3, t.country, strict=True)], "code": t.iso3, "first_year": t.start, "last_year": t.end, "schooling": t.school, "schooling_years": t.school_years.fillna(0).astype(int), "oil": t.oil})
    write("schooling.csv", out, {"schooling": 5})


def current_account(data: Path, library: Path) -> None:
    """Percent of GDP. The two series are the ones of the library pymacro102, from the World Development Indicators."""
    a = pd.read_csv(library / "external.csv")[["country", "code", "year", "current_account_gdp"]].rename(columns={"current_account_gdp": "current_account"})
    b = pd.read_csv(library / "world_bank.csv")[["country", "year", "investment"]]
    write("current_account.csv", a.merge(b, on=["country", "year"]).dropna(), {"current_account": 4, "investment": 4})


def world_bank(country: str, series: str, more: str = "") -> list[tuple[str, int, float]]:
    with urlopen(API.format(country, series, more), timeout=60) as answer:
        _, rows = json.load(answer)
    return [(r["countryiso3code"], int(r["date"]), r["value"]) for r in rows if r["value"] is not None]


def research() -> None:
    rows = [r for c in LONG for r in world_bank(c, "GB.XPD.RSDV.GD.ZS")]
    rows += [(c, *WRONG.get(c, (year, v))) for c, year, v in world_bank("all", "GB.XPD.RSDV.GD.ZS", "&mrnev=1") if c not in LONG]
    save_research(pd.DataFrame(rows, columns=["code", "year", "value"]))


def save_research(t: pd.DataFrame) -> None:
    known = names()
    t = t[t.code.isin(known)]
    out = pd.DataFrame({"country": t.code.map(known), "code": t.code, "year": t.year, "research_spending": t.value})
    write("research_spending.csv", out.sort_values(["country", "year"]), {"research_spending": 4})


def population(recent: list[tuple[int, float]] | None = None) -> None:
    """World population in millions: old estimates, and the World Bank from 1960 on."""
    recent = recent or sorted((year, v / 1e6) for _, year, v in world_bank("WLD", "SP.POP.TOTL"))
    old = [(int(i.split()[0]), float(i.split()[1]), who) for text, who in ((CENSUS, "McEvedy and Jones (1978)"), (UNITED_NATIONS, "United Nations (1999)")) for i in text.replace("\n", " ").split(",")]
    write("world_population.csv", pd.DataFrame([*old, *((y, v, "World Bank") for y, v in recent)], columns=["year", "population", "source"]), {"population": 6})


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    maddison(folder)
    accounting(folder)
    schooling(folder)
    if len(sys.argv) > 2 and sys.argv[2] != "--online":
        current_account(folder, Path(sys.argv[2]))
    if "--online" in sys.argv:
        research()
        population()
