"""Paths over the years that several growth models draw: numbers per person on a ratio scale, and a model beside the income in the data."""

from __future__ import annotations

from collections.abc import Callable

from pymacro103._draw import Drawing
from pymacro103._live import THE_NAME, Graph, calc, if_positive, level, pick, when, words
from pymacro103._look import ALONG, BLUE, INK, QUIET, axis
from pymacro103._say import counted, goes
from pymacro103._steps import Steps, change, differ, instead, moves, one_or_more
from pymacro103._words import clean


def in_other_words(made: Graph, old: str, new: str) -> Graph:
    """The same graph with other words for one thing, such as per effective worker."""

    def said(x: object) -> object:
        if isinstance(x, str):
            return x.replace(old, new)
        if isinstance(x, dict):
            return {i: v if i in ("letter", "of", "$") else said(v) for i, v in x.items()}
        return [said(v) for v in x] if isinstance(x, list) else x

    p = made._picture
    for i in ("title", "data", "layout", "story", "sliders", "equations", "legend", "steps", "moves", "subtitle"):
        setattr(p, i, said(getattr(p, i)))
    return made


def growing(d: Drawing, years: int, letter: str, rate: str = "g", **more) -> dict:
    """A letter per person over the years, when the model measures it per effective worker."""
    return calc("*", d.years(years, letter, **more), d.at("time", list(range(years + 1)), f"exp({rate} time)", **more))


def lines_over_time(model, d: Drawing, lines: list[tuple], years: int, rest: tuple | None = None, ratio: str = "on", label: str = "Per person (ratio scale)") -> None:
    """Some lines over the years, before and now. A line is (now, before, color, name), and `rest` is one more dotted line (now, name)."""
    time = list(range(years + 1))
    with d.part("was"):
        for now, old, color, name in lines:
            d.old(time, old, now, color, f"year %{{x}}<br>{name}: %{{y:.3~g}}", visible=when(d.shift, True, False))
    if rest is not None:
        d.line(time, rest[0], INK, f"year %{{x}}<br>{rest[1]}: %{{y:.3~g}}", width=1.6, dash="dot")
    for now, _, color, name in lines:
        d.line(time, now, color, f"year %{{x}}<br>{name}: %{{y:.3~g}}")
    d.legend = [
        *({"mark": "line", "text": name, "color": color, "show": True} for _, _, color, name in lines),
        *([{"mark": "dots", "text": rest[1], "color": INK, "show": True}] if rest is not None else []),
        {"mark": "dash", "text": "without the change", "color": QUIET, "traces": d.parts["was"][0]},
    ]  # fmt: skip
    d.layout["xaxis"] = axis("Year", range=[0, years])
    d.layout["yaxis"] = axis(label, range=d.range([i[1] for i in lines], [v for i in lines for v in i[:2]]))
    d.layout["margin"] |= {"r": 24}


def per_person_graph(model, *sources: str, said: str, why: str, still: str, equations: tuple[str, ...]) -> Graph:
    """Output and consumption of a person when technology grows. On a ratio scale, constant growth is a straight line."""
    d = model._drawn()
    letters = model._letters_of(d, *sources, "g")
    d.shift, d.timed = [*letters, "equation"], True
    n = min(model.years, 80)
    old, new = ({i: growing(d, n, i, **more) for i in "yc"} for more in ({"start": True}, {}))
    rest = None if model._switch else (calc("*", d.now("y*"), d.at("time", list(range(n + 1)), "exp(g time)")), "output on the balanced growth path")
    lines_over_time(model, d, [(new["y"], old["y"], BLUE, "output per person"), (new["c"], old["c"], ALONG, "consumption per person")], n, rest)
    first = words(said, calc("*", d.now("g"), 100), why)
    c0, c1 = d.start("c", year=0), d.now("c", year=0)
    tell = [words(goes(d, "consumption per person in year 0", c1, c0), ", and ", instead(f"output per person after {n} years", pick(n, old["y"]), pick(n, new["y"])))]
    return d.finish(
        words("Output and consumption per person in ", d.place()), d.story([], letters, still, [], first, tell), d.sliders(letters), [row for i in equations for row in d.equation(i)],
        "a number per person is the number per effective worker times e<sup>g t</sup>", ratio="on", height=430,
    )  # fmt: skip


def path_beside_data(model, *sources: str, still: str = "", still_growing: str = "Which g brings the model close to the data?") -> Graph:
    """The income that the model predicts from the first year on, beside the income of the data."""
    real = model.true.real
    t = real.values("gdp_per_person", least=2).gdp_per_person / 1000
    first = int(real.values("gdp_per_person", "capital_per_person", least=2).index[0])
    t = t[t.index >= first]
    last = int(t.index[-1])
    years = last - first
    d = model._drawn()
    letters = model._letters_of(d, *sources)
    d.shift, d.timed = [*letters, "equation"], True
    actual = [clean(float(f"{v:.5g}")) for v in t]
    when_ = [int(i) for i in t.index]
    x = list(range(first, last + 1))
    hover = "%{x}<br>the model: %{y:.3~g} thousand dollars"
    grows = "g" in d.now_numbers  # the model counts effective workers, and the data count people
    before, now = (growing(d, years, "y", start=True), growing(d, years, "y")) if grows else (d.years(years, "y", start=True), d.years(years, "y"))
    if grows:
        letters = [i for i in d.now_numbers if i in {*letters, "g"}]
        d.shift = [*letters, "equation"]
    d.old(x, before, now, ALONG, hover)
    d.line(when_, actual, INK, "%{x}<br>the data: %{y:.3~g} thousand dollars", width=2.8)
    d.line(x, now, ALONG, hover, width=3.2)
    top = level(1.15 * max(max(actual), d.value_of(calc("max", before))), calc("*", calc("max", now), 1.05))
    d.layout["xaxis"] = axis("Year", range=[first, last])
    d.layout["yaxis"] = axis("Output per person (thousand US dollars)", range=[0, top])
    d.layout["margin"] |= {"r": 24}
    d.legend = [
        {"mark": "line", "text": "GDP per person in the data", "color": INK, "show": True}, {"mark": "line", "text": "the model", "color": ALONG, "show": True},
        {"mark": "dash", "text": "the model without the change", "color": ALONG, "traces": [0]},
    ]
    end, said = actual[-1], calc("last", now)
    part = calc("/", end, said)
    first_words = words(
        "In ", str(first), ", the model starts with the capital and the output of ", THE_NAME, ". In ", str(last), ", it predicts ", said, " thousand dollars for each person, and the data say ", clean(float(f"{end:.3g}")), ". ",
        if_positive(
            calc("-", part, 1.05), "Productivity grew faster than the g of the model." if grows else "The model leaves something out: better technology. In the model, A is the same number in every year, so growth ends when capital is near its steady state.",
            if_positive(calc("-", 0.95, part), "The country grew less than the model says. What could have gone wrong? Lost productivity, crises, and high risk for investors are not in this model.", "The two are close."),
        ),
    )  # fmt: skip
    return d.finish(
        words("The model and the data: ", d.place()), d.story([], letters, still_growing if grows else still, [], first_words, []),
        d.sliders(letters), [], "output per person of the model, beside GDP per person", height=430,
    )  # fmt: skip


def path_steps(d: Drawing, at: Callable, years: int, what: str, rounds: list[tuple], unit: str = "", begin: object = "", jumps: bool = True) -> None:
    """The steps of a path over the years. The dashed line is the same year without the change, so nothing here "rises" when it is only
    higher than the dashed line.

    `at(year, start)` is the height of the line. A round is (letter, words for a rise, words for a fall, what happens over the years).
    """
    s = Steps(d)
    name = what[:1].upper() + what[1:]
    s.start("Start", words(f"{name} is ", at(0, True), unit, " in year 0.", words(" ", begin) if begin else ""))

    def arrow(t: int) -> None:
        with s.drawn():
            s.arrow([t, t], [at(t, True), at(t, False)], "shift", width=3)

    rounds = [r for r in rounds if r[0] in d.now_numbers]
    for letter, up, down, later in rounds:
        s.round([letter])
        reason = moves(d, letter, words(up, ": ", change(d, letter), ". "), words(down, ": ", change(d, letter), ". "))
        jump = differ(at(0, False), at(0, True), 1e-6)
        arrow(0)
        s.step("jump" if jumps else "plain", "At once", words(reason, if_positive(jump, words(instead(f"In year 0, {what}", at(0, True), at(0, False), unit), "."), f"In year 0, {what} does not change.")), again="Now the next change.")
        arrow(years)
        s.step("end", f"After {counted(years, 'year')}", words(instead(f"After {counted(years, 'year')}, {what}", at(years, True), at(years, False), unit), ". ", later))
    if len(rounds) > 1:
        s.round([], whole=True)
        s.step("end", "All changes together", words(instead(f"After {counted(years, 'year')}, {what}", at(years, True), at(years, False), unit), ". The dashed line shows the path without the changes."), one_or_more(d, [r[0] for r in rounds], -1, 1))
    s.finish()


def panel_steps(d: Drawing, reasons: dict[str, tuple[str, str]], years: int, jumps: list[tuple[str, str, str]], once: object, late: object, start: object, title: str = "Year 0: what can jump, and what cannot") -> None:
    """The steps of a picture with several panels over the years: first the jumps of year 0, and then the years after it.

    `jumps` has (panel, letter, name) for the lines that can jump, `once` the words about the others, and `late` the ones about the long run.
    """
    letters = [i for i in reasons if i in d.now_numbers]
    s = Steps(d)
    s.start("Start", start)
    s.round(letters)
    with s.drawn():
        for panel, y, _ in jumps:
            s.panel = panel
            s.arrow([0, 0], [d.start(y, year=0), d.now(y, year=0)], "jump")
        s.panel = None
    why = [moves(d, i, words(reasons[i][0], ": ", change(d, i), ". "), words(reasons[i][1], ": ", change(d, i), ". ")) for i in letters]
    told: list[object] = []
    for n, (_, y, name) in enumerate(jumps):
        told += [", and " if n and n == len(jumps) - 1 else ", " if n else "", goes(d, name if n else name[:1].upper() + name[1:], d.now(y, year=0), d.start(y, year=0))]
    s.step("jump", title, words(*why, once, " ", *told, "."))
    s.step("end", f"After {years} years", late)
    s.finish()


def several(d: Drawing, x: str, lines: list[tuple[str, str, str]], ends: tuple, titles: tuple[str, str], top: object, point: bool = True, bottom: object = 0) -> None:
    """Several curves over one letter, before and now, with a point at the number of now. A line is (its height, its name, its color)."""
    low, high = ends
    xs = d.sweep(x, low, high, x)
    for source, name, color in lines:
        old, now = d.sweep(x, low, high, source, start=True), d.sweep(x, low, high, source)
        d.old(xs, old, now, color, f"{name}: %{{y:.3~g}}", visible=when(d.shift, True, False))
        d.line(xs, now, color, f"{titles[0].split(', ')[-1]} = %{{x:.3~g}}<br>{name}: %{{y:.3~g}}")
    dashes = [i for i, t in enumerate(d.data) if t.get("line", {}).get("dash") == "dash"]
    if point:
        for source, name, color in lines:
            d.old_dot(d.start(x), d.start(source), (d.now(x), d.now(source)), color, words(f"{name}: ", d.start(source)))
        for source, name, color in lines:
            d.dot(d.now(x), d.now(source), color=color, hover=words(f"{name}: ", d.now(source)))
    d.layout["xaxis"], d.layout["yaxis"] = axis(titles[0], range=[low, high]), axis(titles[1], range=[bottom, top])
    d.layout["margin"] |= {"r": 24}
    rings = [i for i, t in enumerate(d.data) if t.get("key") == "ring"]
    d.legend = [
        *({"mark": "line", "text": name, "color": color, "show": True} for _, name, color in lines), {"mark": "dash", "text": "dashed: before the change", "color": QUIET, "traces": dashes},
        *([{"mark": "ring", "text": "open point: before the change", "color": QUIET, "traces": rings}] if rings else []),
    ]  # fmt: skip


def one_letter_steps(d: Drawing, begin: object, rounds: dict[str, tuple[str, str, object]], result: object, x: str = "", what: str = "curves") -> None:
    """The steps of curves that move at once: what each change does, and the result. A round is (words for a rise, words for a fall, why)."""
    from pymacro103._steps import one_by_one

    told = []
    for i, (up, down, why) in rounds.items():
        if i in d.now_numbers:
            reason = moves(d, i, words(up, ": ", change(d, i), ". "), words(down, ": ", change(d, i), ". "))
            on = i == x
            title = f"Another place on the same {what}" if on else f"The {what} move" if what.endswith("s") else f"The {what} moves"
            told.append(([i], [("plain" if on else "shift", title, words(reason, why, " ", result))]))
    one_by_one(d, begin, told, words("Together: ", result), free=(x,) if x else ())
