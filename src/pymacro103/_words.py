"""Numbers and names, written for a person."""

from __future__ import annotations

import difflib
import math
import re
import unicodedata
from collections.abc import Iterable
from decimal import ROUND_HALF_UP, Context, Decimal
from fractions import Fraction

HUGE = 1e15  # from here on, a person reads 2.5 × 10^15 and not the zeros


def clean(value: float) -> float:
    """Take away the dust of computer arithmetic: 400.00000000000006 becomes 400.0."""
    number = float(f"{float(value):.12g}")
    return 0.0 if abs(number) < 1e-14 else number


def nice(value: float) -> float:
    """The round number just below: 12 becomes 10, and 7 becomes 5."""
    if not value > 0:
        return 1.0
    ten = 10.0 ** math.floor(math.log10(value) + 1e-9)
    return clean(next(f * ten for f in (5, 2, 1) if f * ten <= value * (1 + 1e-9)))


def typed(value: float) -> str:
    """A number as a student types it: 1/3 and not 0.333333333333, and 20000000000000 and not 2e+13."""
    part = Fraction(value).limit_denominator(12)
    if part.denominator in (3, 6, 7, 9, 11, 12) and abs(float(part) - value) < 1e-9:
        return f"{part.numerator}/{part.denominator}"
    return f"{Decimal(repr(clean(value))).normalize():f}"


def show(value: object, places: int | None = None) -> str:
    """Write a number for a person: 400, 2.67, or 0.167. With places=2, it is 400.00."""
    if isinstance(value, str):
        return value
    number = clean(value)  # type: ignore[arg-type]
    if number != number:
        return ""
    if number in (float("inf"), float("-inf")):
        return "∞" if number > 0 else "−∞"
    exact = Decimal(repr(number))  # 1.125 becomes 1.13, and 2.025 becomes 2.03, as students learn it
    if abs(number) >= HUGE:
        size = exact.adjusted()
        text = f"{show(float(exact.scaleb(-size)))} × 10^{size}"
        return text if places is None else text.replace("-", "−")
    if places is not None:
        return f"{exact.quantize(Decimal(1).scaleb(-places), ROUND_HALF_UP):,}".replace("-", "−")
    if abs(number) >= 1:
        text = f"{exact.quantize(Decimal('0.01'), ROUND_HALF_UP):,}"
    else:
        small = Context(prec=3, rounding=ROUND_HALF_UP).plus(exact) if abs(number) >= 1e-6 else Decimal(0)
        text = f"{small:f}"
    return text.rstrip("0").rstrip(".") if "." in text else text


PLACES = {"england": "United Kingdom", "scotland": "United Kingdom", "wales": "United Kingdom", "northern ireland": "United Kingdom"}
REGIONS = {  # what people type for a region, and the groups of the library
    "africa": ("Sub-Saharan Africa", "Middle East and North Africa"), "asia": ("East Asia and Pacific", "South Asia"), "europe": ("Europe and Central Asia", "euro area"), "america": ("Latin America and Caribbean", "North America"),
    "latin america": ("Latin America and Caribbean",), "south america": ("Latin America and Caribbean",), "central america": ("Latin America and Caribbean",), "caribbean": ("Latin America and Caribbean",), "middle east": ("Middle East and North Africa",),
    "north africa": ("Middle East and North Africa",), "east asia": ("East Asia and Pacific",), "southeast asia": ("East Asia and Pacific",), "south east asia": ("East Asia and Pacific",), "pacific": ("East Asia and Pacific",), "central asia": ("Europe and Central Asia",),
    "rich countries": ("high income", "OECD"), "poor countries": ("low income", "lower middle income"), "developed countries": ("high income", "OECD"), "developing countries": ("low income", "lower middle income"),
}  # fmt: skip


def suggest(word: object, options: Iterable[str]) -> str:
    """A hint for a typing mistake, or an empty text."""
    options = list(options)
    plain = " ".join(str(word).lower().replace("-", " ").replace("_", " ").split())
    if PLACES.get(plain) in options:
        return f" Did you mean {PLACES[plain]!r}?"
    if found := REGIONS.get(plain):
        if set(found) <= set(options):
            return f" Did you mean {found[0]!r}?" if len(found) == 1 else f' For a {"group" if "income" in found[0] else "region"}, write "{found[0]}" or "{found[1]}".'
        if "Bolivia" in options:
            return f' It is a region, and not one country. A group goes into countries, such as countries="{found[0]}".'
    if str(word).strip().lower() in ("eu", "european union") and "Euro area" in options:
        return ' The library has the euro area, which is a smaller group than the European Union: "Euro area".'
    by_small = {option.lower(): option for option in options}
    close = difflib.get_close_matches(str(word).lower(), by_small, n=1)
    return f" Did you mean {by_small[close[0]]!r}?" if close else ""


def capital(words: str) -> str:
    """Start with a capital letter and keep the rest. A letter of a model stays: k̇ = 0 is no K̇ = 0."""
    if words[1:3] == " =" or unicodedata.combining(words[1:2] or "a"):
        return words
    return words[:1].upper() + words[1:]


def small_start(words: str) -> str:
    """Start with a small letter inside a sentence, but GDP, M1, and S&P 500 stay as they are."""
    return words if len(words) < 2 or not (words[1].islower() or words[1] == " ") else words[:1].lower() + words[1:]


def many(what: str) -> bool:
    """Exports fall, and the wage falls. The first noun decides: people rise in number, and the number of people rises."""
    first = re.split(r" (?:of|per|for|from|in|on|to|at|that|with|by|after|minus|who|which|as) ", f"{what} ")[0].split()
    return bool(first) and (first[-1] == "people" or first[-1].endswith("s")) and not first[-1].endswith(("ss", "us", "is", "ics", "news"))


PLAIN = ("output", "capital", "consumption", "investment", "depreciation", "employment", "unemployment", "productivity", "net", "labor", "income", "saving")
WITHOUT = ("GDP", "what ", "how ", "short-run output", "nominal GDP", "real GDP", "total GDP", "Tobin's", "net exports", "net investment", "physical capital per", "human capital per",
           "total factor productivity", "research productivity", "total wealth", "financial wealth", "labor income", "labor supply at", "labor demand at", "desired capital", "expected inflation", "new money")  # fmt: skip


def with_article(what: str) -> str:
    """the wage, the output gap, the investment rate, but only output per person, capital per person, and inflation"""
    first, _, after = what.partition(" ")
    return (
        what
        if many(what)
        or re.fullmatch(r"\S{1,2}|Δ\S+|\S*[_*]\S*", what)  # a letter such as y, Δk, k*, or g_k
        or first.lower() in PLAIN and (not after or after.split(" ")[0] in ("per", "in", "of", "after", "today"))
        or what.startswith(WITHOUT)
        or what.startswith("inflation")
        and not what.startswith("inflation target")
        else f"the {what}"
    )


MASS = {"gdp", "spending", "debt", "inflation", "growth", "wealth", "income", "output", "investment", "productivity", "unemployment", "employment", "interest", "money", "consumption", "revenue", "capital", "lending", "saving", "credit", "trade"}


def named(what: str) -> str:
    """A variable inside a sentence: the trade balance, but short-run output, health spending, and exports."""
    if what.startswith(("the ", "all ", "other ")):
        return what
    first = re.split(r" (?:of|per|for|from|in|on|to|at|with|by|after|minus|as) ", f"{what} ")[0].split()
    return what if not first or first[-1].lower() in MASS or many(what) else f"the {what}"


def numbers_of(what: str) -> str:
    """numbers of the trade balance, but entries for the number of jobs"""
    return f"{'entries for' if 'number of' in what else 'numbers of'} {named(what)}"


def the(name: str) -> str:
    """Some countries need an article inside a sentence: the United States."""
    needs = (
        "United ",
        "Netherlands",
        "Philippines",
        "Bahamas",
        "Gambia",
        "Maldives",
        "Dominican Republic",
        "Democratic Republic",
        "Central African",
        "State of",
        "Comoros",
    )
    if name == "Euro area":
        return "the euro area"
    return f"the {name}" if name.startswith(needs) or name.endswith(" Islands") else name
