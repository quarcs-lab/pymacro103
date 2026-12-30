"""Institutions and income, Chapter 7: the regressions of D. Acemoglu, S. Johnson, and J. A. Robinson (2001) with their own data.

The data have no clear license, so the library has no copy. A function reads them from the public data folder of the book Intermediate Macroeconomics (Macro 102) when a
student needs them, and keeps them until Python stops.
"""

from __future__ import annotations

import os
from functools import cache
from io import BytesIO
from urllib.error import URLError
from urllib.request import urlopen

import numpy as np
import pandas as pd

from pymacro103 import _data
from pymacro103._evidence import Evidence
from pymacro103._live import NAME, THE_NAME, Graph, calc, digits, if_positive, pick, words
from pymacro103._look import ALONG, BLUE, GRAY, INK, SHIFT, axis
from pymacro103._regression import Fit, critical, least_squares, two_stages
from pymacro103._table import Table
from pymacro103._words import suggest
from pymacro103.models.realdata import World, cloud, named_points

FOLDER = "https://raw.githubusercontent.com/quarcs-lab/macro102-site/main/data/"
FILE = "appG/ajr2001.csv"
AJR = "D. Acemoglu, S. Johnson, and J. A. Robinson (2001), American Economic Review 91(5)"
NEO_EUROPES = ("AUS", "CAN", "NZL", "USA")
CONTROLS = {"latitude": ["lat_abst"], "continents": ["africa", "asia", "other"], "european settlers": ["euro1900"]}
SAMPLES = {"all": "64 former colonies", "without neo-europes": "former colonies without Australia, Canada, New Zealand, and the United States", "without africa": "former colonies outside of Africa"}
PUBLISHED = ["0.52 (0.06)", "−0.61 (0.13)", "", "0.94 (0.16)", "", "64"]  # Tables 2 and 4 of the paper
WEAK = 10  # the rule of thumb of Staiger and Stock (1997) for the F statistic of the first stage


class Direct(World):
    meaning = World.meaning | {"γ": "direct effect of settler mortality on log income today"}
    arguments = World.arguments | {"γ": "direct_effect"}
    reach = World.reach | {"γ": (-0.6, 0.1)}


@cache
def _colonies() -> pd.DataFrame:
    """The 64 countries of the paper. PYMACRO103_DATA can name a copy of the folder, such as file:///home/me/data/, for a class without internet."""
    folder = os.environ.get("PYMACRO103_DATA", FOLDER)
    try:
        with urlopen(folder.rstrip("/") + "/" + FILE, timeout=30) as answer:  # noqa: S310
            t = pd.read_csv(BytesIO(answer.read()))
    except (URLError, TimeoutError, OSError) as wrong:
        raise ConnectionError(
            f"The numbers of Acemoglu, Johnson, and Robinson (2001) are not part of pymacro103, because their license is not clear. The library reads them from the internet, and that did not work now ({wrong}). "
            "Check your internet connection, and run the line again."
        ) from None
    names = dict(zip((g := _data._file("groups.csv")).code, g.country, strict=True))
    t = t[t.base == 1].assign(country=lambda t: [names.get(c, n) for c, n in zip(t.iso3, t.country, strict=True)])
    return t.reset_index(drop=True)


def _choose(sample: str, controls: tuple[str, ...]) -> pd.DataFrame:
    t = _colonies()
    if sample == "without neo-europes":
        t = t[~t.iso3.isin(NEO_EUROPES)]
    elif sample == "without africa":
        t = t[t.africa == 0]
    return t.dropna(subset=["logpgp95", "avexpr", "logem4", *_columns(sample, controls)]).set_index("country")


def _columns(sample: str, controls: tuple[str, ...]) -> list[str]:
    return [c for i in controls for c in CONTROLS[i] if not (sample == "without africa" and c == "africa")]


def _four(t: pd.DataFrame, columns: list[str]) -> tuple[Fit, Fit, Fit, Fit]:
    """The simple regression, the first stage, the reduced form, and the estimate with the instrument."""
    others = {c: t[c] for c in columns}
    return (
        least_squares(t.logpgp95, institutions=t.avexpr, **others), least_squares(t.avexpr, mortality=t.logem4, **others),
        least_squares(t.logpgp95, mortality=t.logem4, **others), two_stages(t.logpgp95, ("institutions", t.avexpr), t.logem4, **others),
    )  # fmt: skip


def _minus(x: float) -> str:
    return f"{x:.2f}".replace("-", "−")


def _in_words(controls: tuple[str, ...]) -> str:
    return {0: "", 1: controls[0] if controls else ""}.get(len(controls), " and ".join([", ".join(controls[:-1]), controls[-1]]))


def _estimates(t: pd.DataFrame, sample: str, controls: tuple[str, ...]) -> Table:
    columns = _columns(sample, controls)
    fits, names = _four(t, columns), ("institutions", "mortality", "mortality", "institutions")
    rows = ["simple regression (OLS)", "first stage", "reduced form", "with the instrument (IV)", "F of the first stage", "countries"]

    def column(plain: bool) -> list[str]:
        numbers = [f"{_minus(f[i])} ({f.error(i, plain):.2f})" for f, i in zip(fits, names, strict=True)]
        return [*numbers, f"{(fits[1]['mortality'] / fits[1].error('mortality', plain)) ** 2:.1f}", str(fits[0].count)]

    out = pd.DataFrame({"robust errors": column(False), "errors of the paper": column(True), "published": PUBLISHED if sample == "all" and not controls else [""] * 6}, index=rows)
    if sample != "all" or controls:
        out = out.drop(columns="published")
    out.index.name = "slope"
    held = f" The regressions hold constant: {_in_words(controls)}." if controls else ""
    return Table("Institutions and income", out, f"The effect of one more point of protection against expropriation (0 to 10) on log income, and the effect of log settler mortality. Standard errors are in parentheses.{held} An F below {WEAK} is a sign of a weak instrument. Data: {AJR}.")


def _robustness() -> Table:
    rows = {}
    for sample, controls in [("all", ()), ("all", ("latitude",)), ("all", ("continents",)), ("all", ("latitude", "continents")), ("all", ("european settlers",)), ("without neo-europes", ()), ("without neo-europes", ("latitude",)), ("without africa", ())]:
        t = _choose(sample, controls)
        ols, first, _, iv = _four(t, _columns(sample, controls))
        name = {"all": "all", "without neo-europes": "without neo-Europes", "without africa": "without Africa"}[sample]
        rows[f"{name}{', with ' + _in_words(controls) if controls else ''}"] = [f"{_minus(ols['institutions'])} ({ols.error('institutions'):.2f})", f"{_minus(first['mortality'])} ({first.error('mortality'):.2f})", f"{first.t('mortality') ** 2:.1f}", f"{_minus(iv['institutions'])} ({iv.error('institutions'):.2f})", str(iv.count)]
    out = pd.DataFrame(rows, index=["OLS", "first stage", "F", "IV", "countries"]).T
    out.index.name = "sample"
    return Table("The same estimates in other samples", out, f"Robust standard errors are in parentheses. An F below {WEAK} is a sign of a weak instrument. The neo-Europes are Australia, Canada, New Zealand, and the United States. Data: {AJR}.")


def _without(v: pd.Series, t: pd.DataFrame, columns: list[str]) -> pd.Series:
    """The part that the controls do not explain, around the average of the variable."""
    return v if not columns else v.mean() + least_squares(v, **{c: t[c] for c in columns}).miss


def _source(t: pd.DataFrame, sample: str, controls: tuple[str, ...]) -> str:
    held = f"Both axes show what is left after a regression on {_in_words(controls)}. " if controls else ""
    return f"{held}Protection against expropriation is the average of 1985 to 1995, from 0 to 10. Income is GDP per person in 1995. Settler mortality is the number of deaths for each 1,000 European soldiers, bishops, and sailors a year, mostly in the 19th century. D. Y. Albouy (2012) doubts some of these numbers. The sample: {SAMPLES[sample] if sample != 'all' else f'{len(t)} former colonies'}. Data: {AJR}"


def _income_graph(t: pd.DataFrame, me: str, sample: str, controls: tuple[str, ...]) -> Graph:
    """The points, the line of the simple regression, and the line with the slope of the instrument."""
    columns, names = _columns(sample, controls), list(t.index)
    ols, first, _, iv = _four(t, columns)
    x, y = _without(t.avexpr, t, columns), _without(t.logpgp95, t, columns)
    d, places = cloud(me, names, {}, None)
    xs, ys = d.table("x", [round(float(v), 3) for v in x]), d.table("y", [round(float(v), 3) for v in y])
    ends = [np.floor(x.min()) - 0.2, np.ceil(x.max()) + 0.2]
    for fit, color, name in ((ols, ALONG, "the simple regression"), (iv, BLUE, "with the instrument")):
        slope = fit["institutions"]
        d.line(ends, [round(float(y.mean() + slope * (e - x.mean())), 3) for e in ends], color, f"{name}: slope {_minus(slope)}", width=3)
    dollars = d.table("dollars", [round(float(np.exp(v))) for v in t.logpgp95])
    points = d.table("points", [round(float(v), 1) for v in t.avexpr])
    mine = [pick(d.now("me"), i) for i in (points, dollars)]
    named_points(d, xs, ys, names, dollars, "protection: %{x:.1f}<br>income: %{customdata:,} dollars", words("<b>", NAME, "</b><br>protection: ", mine[0], "<br>income: ", mine[1], " dollars"))
    for one in d.data[-2:]:
        one.setdefault("marker", {})["color"] = one["marker"]["color"] if one["marker"]["color"] == GRAY else INK
    d.layout["annotations"][-1]["font"]["color"] = INK
    d.legend = [{"mark": "line", "text": f"simple regression, slope {_minus(ols['institutions'])}", "color": ALONG, "show": True}, {"mark": "line", "text": f"with the instrument, slope {_minus(iv['institutions'])}", "color": BLUE, "show": True}, {"mark": "point", "text": THE_NAME, "color": INK, "show": True}]
    after = " (after the controls)" if controls else ""
    d.layout["xaxis"] = axis(f"Protection against expropriation, 1985 to 1995{after}", range=ends)
    d.layout["yaxis"] = axis(f"Log GDP per person in 1995{after}", range=[float(np.floor(y.min())), float(np.ceil(y.max())) + 0.2])
    d.layout["margin"] |= {"r": 24}
    f = first.t("mortality") ** 2
    weak = f" But the instrument is weak here: the F statistic of the first stage is only {f:.1f}, so the estimate is not reliable." if f < WEAK else f" The F statistic of the first stage is {f:.1f}."
    first_ = words(THE_NAME, " had ", mine[0], " points of protection and an income of ", mine[1], " dollars. One more point goes with ", _minus(ols["institutions"]), " more log income in the simple regression. The instrument, the mortality of European settlers, gives ", _minus(iv["institutions"]), f", {'a larger' if iv['institutions'] > ols['institutions'] else 'a smaller'} number.{weak}")
    d.source = _source(t, sample, controls)
    return d.finish(f"Do better institutions make a country richer? {len(t)} former colonies", d.story([], [], "Rich countries can pay for better institutions, so the simple regression can be too high. Why is it lower here? Think of errors in the measure.", [], first_), [], [], places=places, height=480)


def _instrument_graph(t: pd.DataFrame, me: str, sample: str, controls: tuple[str, ...]) -> Graph:
    """The first stage and the reduced form. The estimate is the ratio of the two slopes."""
    columns, names = _columns(sample, controls), list(t.index)
    _, first, reduced, iv = _four(t, columns)
    x = _without(t.logem4, t, columns)
    d, places = cloud(me, names, {}, None)
    xs = d.table("x", [round(float(v), 3) for v in x])
    ends = [float(np.floor(2 * x.min()) / 2) - 0.1, float(np.ceil(2 * x.max()) / 2) + 0.2]
    deaths = d.table("deaths", [round(float(v), 1) for v in t.extmort4])
    after = "<br>after the controls" if controls else ""
    for panel, v, fit, color, title in (("", t.avexpr, first, ALONG, f"Protection (0 to 10){after}"), ("2", t.logpgp95, reduced, BLUE, f"Log income{after}")):
        y = _without(v, t, columns)
        ys, slope, at = d.table(f"y{panel}", [round(float(i), 3) for i in y]), fit["mortality"], {"xaxis": f"x{panel}", "yaxis": f"y{panel}"} if panel else {}
        d.data.append({"type": "scatter", "mode": "markers", "x": xs, "y": ys, "text": names, "customdata": deaths, "marker": {"color": GRAY, "size": 7, "opacity": 0.8, "line": {"color": "white", "width": 1}}, "hovertemplate": "<b>%{text}</b><br>deaths: %{customdata} of 1,000 a year<br>%{y:.1f}<extra></extra>"} | at)
        d.line(ends, [round(float(y.mean() + slope * (e - x.mean())), 3) for e in ends], color, f"slope {_minus(slope)}", panel=panel, width=3)
        d.dot(pick(d.now("me"), xs), pick(d.now("me"), ys), "", "top center", INK, words("<b>", NAME, "</b>"), panel)
        d.note(pick(d.now("me"), xs), pick(d.now("me"), ys), words("<b>", NAME, "</b>"), INK, panel=panel, yanchor="bottom", yshift=8)
        d.layout["xaxis" + panel] = axis("Log settler mortality", range=ends, zeroline=False, anchor="y" + panel)
        d.layout["yaxis" + panel] = axis(title, range=[float(np.floor(y.min())), float(np.ceil(y.max())) + 0.3], anchor="x" + panel)
    d.two_panels()
    d.legend = [{"mark": "line", "text": f"first stage, slope {_minus(first['mortality'])}", "color": ALONG, "show": True}, {"mark": "line", "text": f"reduced form, slope {_minus(reduced['mortality'])}", "color": BLUE, "show": True}]
    told = words("In ", THE_NAME, ", ", pick(d.now("me"), deaths), " of 1,000 settlers died each year. Where more settlers died, institutions are worse today, and income is lower. ",
                 f"The ratio of the two slopes, {_minus(reduced['mortality'])} / {_minus(first['mortality'])} = {_minus(iv['institutions'])}, is the effect of institutions on log income, if old mortality changes income only through institutions.")  # fmt: skip
    d.source = _source(t, sample, controls)
    return d.finish("An instrument: old mortality, institutions, and income", d.story([], [], "Find the four neo-Europes at the left. How would the slopes change without them?" if sample == "all" else "Which countries had many deaths, and good institutions today?", [], told), [], [], "effect of institutions = slope of the reduced form / slope of the first stage", places=places, height=430)


def _exclusion_graph(t: pd.DataFrame, sample: str, controls: tuple[str, ...]) -> Graph:
    """The estimate when old mortality also changes income directly, for example through the diseases of today. Conley, Hansen, and Rossi (2012) had this idea."""
    columns = _columns(sample, controls)
    _, first, reduced, iv = _four(t, columns)
    a, b = first["mortality"], reduced["mortality"]
    need = critical(iv.free)
    low, high = -0.6, 0.1
    grid = [round(low + 0.05 * k, 2) for k in range(15)]
    fits = [two_stages(t.logpgp95 - g * t.logem4, ("institutions", t.avexpr), t.logem4, **{c: t[c] for c in columns}) for g in grid]
    band = [[round(f["institutions"] + s * need * f.error("institutions"), 4) for f in fits] for s in (1, -1)]
    d, _ = cloud(t.index[0], list(t.index), {"γ": 0.0}, None, Direct)
    now, before = calc("/", calc("-", round(b, 5), d.now("γ")), round(a, 5)), round(b / a, 4)
    d.data.append({"type": "scatter", "mode": "lines", "x": [*grid, *grid[::-1]], "y": [*band[0], *band[1][::-1]], "fill": "toself", "fillcolor": "rgba(21,101,192,0.13)", "line": {"width": 0}, "hoverinfo": "skip"})
    d.line([low, high], [round((b - low) / a, 4), round((b - high) / a, 4)], BLUE, "direct effect: %{x:.2f}<br>effect of institutions: %{y:.2f}", width=3)
    d.line([low, high], [0, 0], INK, width=1.2)
    seen = low < b < high
    if seen:
        d.line([round(b, 4)] * 2, [min(band[1]), 0], SHIFT, "the slope of the reduced form", width=1.6, dash="dot")
    d.old_dot(0, before, (d.now("γ"), now), INK, words("no direct effect: ", digits(before)))
    d.dot(d.now("γ"), now, words("<b>", digits(now), "</b>"), "top right", INK, words("effect of institutions: ", digits(now)))
    ys = [*band[0], *band[1]]
    d.layout["xaxis"] = axis("Direct effect of log settler mortality on log income, γ", range=[low, high], zeroline=False)
    d.layout["yaxis"] = axis("Effect of institutions on log income", range=[min(ys) - 0.1, max(ys) + 0.1])
    d.layout["margin"] |= {"r": 24}
    d.legend = [{"mark": "line", "text": "effect of institutions, with a 95 percent interval", "color": BLUE, "show": True}, *([{"mark": "dots", "text": "here the direct effect is the whole reduced form", "color": SHIFT, "show": True}] if seen else [])]
    told = words("With γ = ", d.now("γ"), ", the effect of institutions is ", digits(now), if_positive(calc("-", calc("size", d.now("γ")), 1e-9), words(", and not ", digits(before), "."), f". This is the estimate {'of the paper' if sample == 'all' and not controls else 'with the instrument'}, without a direct effect."),
                 f" The instrument needs γ = 0: settlers who died long ago change income today only through institutions. If old mortality also stands for the malaria of today, γ is below zero, and the effect is smaller. At γ = {_minus(b)}, nothing is left for institutions.")  # fmt: skip
    d.source = f"The interval uses robust standard errors. The idea is from T. G. Conley, C. B. Hansen, and P. E. Rossi (2012). The sample: {SAMPLES[sample] if sample != 'all' else f'{len(t)} former colonies'}{', with ' + _in_words(controls) + ' held constant' if controls else ''}. Data: {AJR}"
    return d.finish("What if the instrument has its own effect on income?", d.story([], [], "Move γ below zero. How large must the direct effect be before zero is inside the interval?", [], told), d.sliders(["γ"]), [], "effect of institutions = (slope of the reduced form − γ) / slope of the first stage", height=460)


def institutions_and_income(sample: str = "all", controls: str | list[str] | tuple[str, ...] = (), country: str | None = None) -> Evidence:
    """Do institutions make countries rich? The regressions of Acemoglu, Johnson, and Robinson (2001), Chapter 7.

    pm.institutions_and_income()                                          the simple regression, and the estimate with the instrument
    pm.institutions_and_income().plot("instrument")                       the first stage and the reduced form
    pm.institutions_and_income().plot("exclusion")                        what if old mortality changes income directly?
    pm.institutions_and_income().table()                                  the estimates beside the published ones
    pm.institutions_and_income().table("samples")                         the same estimates in other samples and with other controls
    pm.institutions_and_income("without neo-Europes")
    pm.institutions_and_income(controls=["latitude", "continents"])

    Good institutions and high income go together. But which one is the cause? Where many European settlers died from fevers, the colonizers built institutions
    that only took wealth out of the country, and these institutions often lasted. So the mortality of settlers can serve as an instrument.

    This function needs internet the first time, because the data have no clear license and the library has no copy.

    sample: "all" for the 64 former colonies, "without neo-Europes" (Australia, Canada, New Zealand, and the United States), or "without Africa"
    controls: "latitude", "continents", "european settlers" (their part of the people in 1900), or a list of these
    country: the point with a name. The list below the graph has all others.
    """
    word = sample.replace("_", " ").lower() if isinstance(sample, str) else sample
    if word not in SAMPLES:
        raise ValueError(f'sample is "all", "without neo-Europes", or "without Africa", and not {sample!r}.')
    typed = [controls] if isinstance(controls, str) else list(controls)
    chosen = tuple(str(i).replace("_", " ").lower() for i in typed)
    if wrong := [i for i in chosen if i not in CONTROLS]:
        raise ValueError(f"There is no control {wrong[0]!r}.{suggest(wrong[0], list(CONTROLS))} The controls are {', '.join(CONTROLS)}.")
    t = _choose(word, chosen)
    names = list(t.index)
    me = "Bolivia" if country is None else _data.match(country, pd.DataFrame({"country": names, "code": list(t.iso3)}))
    if me is None:
        raise ValueError(f"{country!r} is not one of the {len(names)} former colonies in this sample.{suggest(str(country), names)}")
    columns = ["iso3", "logpgp95", "avexpr", "logem4", "extmort4", *_columns(word, chosen)]
    kept = t[columns].rename(columns={"iso3": "code", "logpgp95": "log_income", "avexpr": "protection", "logem4": "log_settler_mortality", "extmort4": "settler_mortality", "lat_abst": "latitude", "euro1900": "european_settlers"}).reset_index()
    return Evidence(
        {"income": lambda: _income_graph(t, me, word, chosen), "instrument": lambda: _instrument_graph(t, me, word, chosen), "exclusion": lambda: _exclusion_graph(t, word, chosen)},
        {"estimates": lambda: _estimates(t, word, chosen), "samples": _robustness}, kept,
    )  # fmt: skip


__all__ = ["institutions_and_income"]
