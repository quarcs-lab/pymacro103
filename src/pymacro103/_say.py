"""Sentences about results. A number alone teaches little, so each sentence says what it means for the economy."""

from __future__ import annotations

from pymacro103._live import EXACT, THE_NAME, THE_START_NAME, calc, if_positive, same, two, words
from pymacro103._words import many

SMALL = 0.0005


def minus(x: object) -> dict:
    return calc("*", x, -1)


def percent(x: object) -> dict:
    """0.6 becomes 60."""
    return calc("*", x, 100)


def tenth(x: object) -> dict:
    """One decimal place is enough inside a sentence: 5.3 and not 5.26."""
    return calc("/", calc("round", calc("*", x, 10)), 10)


def hundredth(x: object) -> dict:
    return calc("/", calc("round", calc("*", x, 100)), 100)


def several(x: object, one: str, more: str = "") -> dict:
    """A number and its noun: 1 year, 2 years, 1 person finds, 3 people find. The number decides as a reader sees it."""
    return words(x, if_positive(same(x, 1), f" {one}", f" {more or one + 's'}"))


def counted(n: int, unit: str) -> str:
    """The same for a whole number that is known: 1 year, 75 years."""
    return f"{n} {unit}{'' if n == 1 else 's'}"


def about(now: object, start: object) -> object:
    """The word before a number that a reader sees twice, although it moved a little."""
    dust = calc("*", calc("most", 1, calc("size", start)), EXACT)
    return if_positive(calc("-", calc("size", calc("-", now, start)), dust), "about ", "")


def goes(d, what: str, now: object, start: object, unit: str = "") -> dict:
    """the wage falls from 6 to 5, or for two economies: the wage is 5 in Islandia and 6 in Mainland

    The next result of the same graph leaves the names out, so that each name stands once in a sentence with two results."""
    s, are = ("", "are") if many(what) else ("s", "is")
    alike = same(now, start)
    one = if_positive(
        alike,
        words(f"{what} stay{s} at ", about(now, start), now, unit),
        words(what, if_positive(calc("-", now, start), f" rise{s}", f" fall{s}"), " from ", start, " to ", now, unit),
    )
    unnamed = getattr(d, "unnamed", 1)  # positive as long as no result gave the names
    d.unnamed = calc("least", unnamed, alike)
    here, there = (if_positive(unnamed, words(" in ", name), "") for name in (THE_NAME, THE_START_NAME))
    other = if_positive(
        alike,
        words(f"{what} {are} ", about(now, start), now, unit, " in both economies"),
        words(f"{what} {are} ", now, unit, here, " and ", start, unit, there),
    )
    return two(other, one)


def output(d, x: object) -> dict:
    """The output gap in words. 0.01 percent is only the dust of a rounded number, such as R = 2.33."""
    dust = calc("-", 0.015, calc("size", x))
    near = calc("-", calc("size", x), SMALL)
    almost = if_positive(near, words(d.place(), " produces almost exactly its normal output"), "")
    told = if_positive(
        calc("-", x, SMALL),
        words(d.place(), " produces ", x, " percent more than normal"),
        if_positive(
            calc("-", minus(x), SMALL),
            words(d.place(), " produces ", minus(x), " percent less than normal"),
            words(d.place(), " produces its normal output"),
        ),
    )
    return if_positive(dust, if_positive(near, almost, told), told)


def total(d, gaps: object, years: int) -> dict:
    """All output gaps together, as a part of the output of one normal year."""
    add, size = calc("sum", gaps), calc("sum", calc("size", gaps))
    when_ = f"In {years} years together, " if years > 1 else "In this year, "
    rest = " percent of the output of one normal year."
    return if_positive(
        calc("-", size, 0.0005),
        if_positive(
            calc("-", add, 0.05),
            words(when_, d.place(), " gains ", tenth(add), rest),
            if_positive(
                calc("-", minus(add), 0.05),
                words(when_, d.place(), " loses ", tenth(minus(add)), rest),
                f"{when_}the good years and the bad years cancel out." if years > 1 else "",
            ),
        ),
        "",
    )


def compared(what: str, now: object, start: object) -> dict:
    """income is 11 percent higher"""
    change = calc("*", calc("-", calc("/", now, start), 1), 100)
    return if_positive(
        calc("-", change, 0.05),
        words(f"{what} is ", tenth(change), " percent higher"),
        if_positive(
            calc("-", minus(change), 0.05),
            words(f"{what} is ", tenth(minus(change)), " percent lower"),
            words(f"{what} is ", if_positive(calc("-", calc("size", change), EXACT), "almost ", ""), "the same"),
        ),
    )


def is_at(x: object, number: float) -> dict:
    """Positive when x stands exactly at this number. A question such as "move o to 2" needs an o that is not 2 yet."""
    return calc("-", 1e-9, calc("size", calc("-", x, number)))


def first_of(*cases: tuple[object, object], otherwise: object = "") -> object:
    """The text of the first case whose test is positive. So a question fits the numbers with which an economy starts."""
    text = otherwise
    for test, words_ in reversed(cases):
        text = if_positive(test, words_, text)
    return text
