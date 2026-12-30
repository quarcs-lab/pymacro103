"""The steps of the graphs of the Ramsey model: which line shifts, the jump of consumption, and the way along the saddle path.

What is on the axes of the phase diagram: k and c. What moves a line or the saddle path:
  ċ = 0          the capital at which the interest rate is equal to ρ. ρ, A, δ, and the capital share shift it. n and σ do not.
  k̇ = 0          the consumption that keeps capital per person constant. n, δ, A, and the capital share move it. ρ and σ do not.
  saddle path    every parameter moves it. σ turns it around the same steady state.
Capital is given in year 0, so the first thing that happens is a jump of consumption straight up or down, onto the saddle
path. No time passes. After it, no line moves, and the economy goes along the saddle path. A change that ends later, or
that begins later, puts the economy on another path first, one that meets the last saddle path exactly in that year.
"""

from __future__ import annotations

from pymacro103._live import calc, if_positive, words
from pymacro103._look import ALONG, INK
from pymacro103._steps import Steps, both, change, differ, goes, instead, moves, neither, one_or_more, size

WHY = {
    "k": ("Each person suddenly has more capital", "Each person suddenly has less capital, for example after a war or an earthquake"),
    "ρ": ("People become less patient", "People become more patient"),
    "σ": ("People move consumption between years more easily", "People want a smoother consumption over the years"),
    "n": ("The population grows faster", "The population grows more slowly"),
    "δ": ("Capital wears out faster", "Capital wears out more slowly"),
    "g": ("Productivity grows faster", "Productivity grows more slowly"),
    "A": ("The same capital produces more output", "The same capital produces less output"),
    "capital_share": ("Capital becomes more important in production", "Capital becomes less important in production"),
    "α": ("Labor becomes more important in production", "Labor becomes less important in production"),
}
REASONS = {
    "euler": {
        "said": "the growth rate of consumption",
        "begin": " It is zero in the steady state, positive below it, and negative above it.",
        "k": (*WHY["k"], "With less capital, capital pays more, so people wait more, and their consumption grows faster."),
        "ρ": (*WHY["ρ"], "The curve crosses zero where the interest rate is equal to the discount rate."),
        "σ": (*WHY["σ"], "The curve turns around the steady state, and the steady state stays: it does not depend on σ."),
        "δ": (*WHY["δ"], "Depreciation lowers what an investment pays."), "A": (*WHY["A"], "Better technology raises what an investment pays."),
        "capital_share": WHY["capital_share"], "α": WHY["α"], "n": WHY["n"],
    }
}
REASONS["growing"] = REASONS["euler"] | {
    "begin": " In the steady state, it is equal to productivity growth. Below the steady state, it is higher, and above it, it is lower.",
    "σ": (*WHY["σ"], "The curve turns around the capital at which the interest rate is equal to ρ. Only there, σ does not matter."),
    "ρ": (*WHY["ρ"], "The curve crosses zero where the interest rate is equal to the discount rate."), "g": WHY["g"],
}
LINES = {  # what each letter does to the two lines
    "ρ": ("Shift of the line ċ = 0", "ρ is not on the axes. The line ċ = 0 stands at the capital at which the interest rate is equal to {pay}, so it shifts to the {side}. The line k̇ = 0 stays, because it only describes the use of output."),
    "σ": ("Only the saddle path turns", "σ is not in the steady state, so both lines stay. Only the saddle path turns around the same steady state: it becomes {steep}."),
    "n": ("The line k̇ = 0 turns", "New people need capital too. Now there are {more} of them each year, so at every k the consumption that keeps capital per person constant is {low}. The line ċ = 0 stays, because n does not change what an investment pays."),
    "g": ("Both lines move", "Capital has to grow with productivity, so the line k̇ = 0 is {low} at every k. People who expect to be richer later want to save less, so capital has to pay {more}, ρ + g/σ, and the line ċ = 0 shifts to the {side}."),
    "δ": ("Both lines move", "Depreciation is a cost of capital. The line k̇ = 0 is {low} at every k, and an investment pays {less}, so the line ċ = 0 shifts to the {side}."),
    "A": ("Both lines shift", "The line k̇ = 0 is {low} at every k, because there is {more} output. An investment pays {less}, so the line ċ = 0 shifts to the {side}."),
    "capital_share": ("Both lines move", "Capital has another exponent in the production function. So the line k̇ = 0 gets another form, and the line ċ = 0 shifts to the {side}."),
    "α": ("Both lines move", "Capital has another exponent in the production function. So the line k̇ = 0 gets another form, and the line ċ = 0 shifts to the {side}."),
}


GROWING_SIGMA = ("Shift of the line ċ = 0", "Consumption grows in the steady state. When people move consumption {easy} easily, they ask for {less} interest, ρ + g/σ, so the line ċ = 0 shifts to the {side}. The line k̇ = 0 stays.")


def why(d, letter: str) -> object:
    up, down = WHY[letter]
    return moves(d, letter, words(up, ": ", change(d, letter), ". "), words(down, ": ", change(d, letter), ". "))


def _filled(d, letter: str, text: str) -> dict:
    """The words of LINES with the direction of this change."""
    up = calc("-", d.now(letter), d.start(letter))
    more = calc("-", d.now("k*"), d.start("k*"))
    better = up if letter == "A" else calc("*", up, -1)
    fills = {
        "side": if_positive(more, "right", "left"), "steep": if_positive(up, "steeper", "flatter"),
        "low": if_positive(better, "higher", "lower"), "less": if_positive(better, "more", "less"), "more": if_positive(up, "more", "less"),
        "easy": if_positive(up, "more", "less"), "pay": "ρ + g/σ" if "g" in d.now_numbers else "ρ",
    }  # fmt: skip
    parts: list[object] = []
    for piece in text.split("{"):
        head, brace, tail = piece.partition("}")
        parts += [fills[head], tail] if brace else [piece]
    return words(*parts)


def half_way(d, years: int) -> object:
    """The year in which half of the way is done, after a change that ends or begins later. An arrow has its head there."""
    half = d.now("half_life") if "half_life" in d.names else 12
    until = d.now("lasts") if "lasts" in d.now_numbers else d.now("begins") if "begins" in d.now_numbers else 0
    return calc("least", calc("most", 1, calc("round", calc("+", until, half))), years)


def phase_steps(model, d, still_k, path, high: object, height: list) -> None:
    """The phase diagram: Figures 3.7 and 3.8."""
    ends, comes = "lasts" in model._switch_words(), "begins" in model._switch_words()
    s = Steps(d, ("k", "c"), "", 0, since=True, hide=("path", "was", "point", "rest", "field"))
    k0, k1, c0, c1 = d.start("k"), d.now("k"), d.start("c"), d.now("c", year=0)
    r0, r1, e0, e1 = d.start("k*"), d.now("k*"), d.start("c*"), d.now("c*")
    tall = height[1]
    calm = calc("-", calc("*", r0, 1e-4), size(calc("-", k0, r0)))
    again = "Now the next change."

    def rest(x: object, y: object, text: object = "") -> None:
        d.mark(x, y, hover=words("steady state<br>k = ", x, "<br>c = ", y))
        if text:
            d.note(x, y, text, INK, xanchor="left", yanchor="top", xshift=9, yshift=-7)

    def point(x: object, y: object, text: object) -> None:
        d.dot(x, y, color=INK, hover=words("k = ", x, "<br>c = ", y))
        d.note(x, y, text, INK, xanchor="right", yanchor="bottom", xshift=-8, yshift=4)

    with s.drawn():
        rest(r0, e0, if_positive(calm, "steady state", "steady state"))
        d.dot(k0, c0, color=INK, hover=words("k = ", k0, "<br>c = ", c0))
        d.note(k0, c0, if_positive(calm, "", "the economy now"), INK, xanchor="right", yanchor="bottom", xshift=-8, yshift=4)
    s.start(
        if_positive(calm, "Start: the economy is in its steady state", "Start: the economy is on its saddle path"),
        if_positive(
            calm,
            words("The two lines cross at k = ", r0, " and c = ", e0, ". There, neither capital nor consumption changes."),
            words("Capital per person is ", k0, ", and consumption is ", c0, ". The two lines cross at the steady state, k* = ", r0, ", so the economy is still on its way."),
        ),
    )  # fmt: skip

    # Another capital stock: k is on the axis, so no line moves ------------------------------------------------
    s.round(["k"])
    with s.drawn():
        rest(r1, e1)
        d.dot(k0, c0, color=INK, hollow=True, hover=words("before: k = ", k0))
        point(k1, d.now("c"), "the economy now")
    s.step(
        "plain", "Another capital stock, the same lines",
        words(why(d, "k"), "Capital is on the axis, so neither line shifts, and the saddle path stays too. Consumption jumps with capital, from ", c0, " to ", d.now("c"), ", because the economy has to stand on the saddle path. The steady state is the same as before."),
    )  # fmt: skip

    # One letter after the other: what it does to the lines -----------------------------------------------------
    grows = "g" in d.now_numbers
    for letter in ("ρ", "σ", "n", "g", "δ", "A", "capital_share", "α"):
        if letter not in d.now_numbers:
            continue
        s.round([letter])
        title, text = GROWING_SIGMA if letter == "σ" and grows else LINES[letter]
        with s.drawn():
            if letter not in ("ρ", "σ"):
                s.shifts(still_k, (0, tall), (0.35, 0.6, 0.85))
            if letter not in ("σ", "n") or (letter == "σ" and grows):
                for part in (0.2, 0.8):
                    y = calc("*", tall, part)
                    s.arrow([r0, r1], [y, y], "shift")
            if letter == "σ":
                s.shifts(path, (0, tall), (0.12, 0.3, 0.7, 0.9))
            d.dot(k1, d.now("c", start=[letter]), color=INK, hover=words("k = ", k1))
            d.note(k1, d.now("c", start=[letter]), "the economy now", INK, xanchor="right", yanchor="bottom", xshift=-8, yshift=4)
        s.step("turn" if letter == "σ" and not grows else "form" if letter in ("capital_share", "α") else "shift", title, words(why(d, letter), _filled(d, letter, text)), again=again)

    # All changes together: the jump, and then the way --------------------------------------------------------
    s.round([], whole=True)
    old_c = d.start("c", at={"k": k1})  # consumption of before, at the capital of year 0
    jumps = differ(c1, old_c, 1e-6)
    until = d.now("lasts") if ends else d.now("begins") if comes else 0
    if ends:
        reason = words("Everybody knows that the change ends in year ", until, ". So consumption does not go to the saddle path of the new lines, which would be ", d.now("c"), ". It goes to ", c1, ". From there, the economy meets the old saddle path exactly in year ", until, ".")
    elif comes:
        reason = words("The numbers change only in year ", until, ", but people learn it today, and they act today. From ", c1, ", the economy meets the new saddle path exactly in year ", until, ". If consumption waited, it would have to jump in that year, and nobody who sees a jump coming waits for it.")
    else:
        reason = words("Only this consumption leads to the steady state. ", _because(d))
    with s.drawn():
        s.arrow([k1, k1], [old_c, c1], "jump")
        d.dot(k1, old_c, color=INK, hollow=True, hover=words("before: c = ", old_c))
        point(k1, c1, "year 0")
    s.step(
        "jump", "Year 0: consumption jumps, and capital cannot",
        words("Capital was built in the past, so it is still ", k1, ". Consumption can change at once: ", goes("it", old_c, c1), ". No time passes. ", reason), jumps,
    )  # fmt: skip
    s.step("plain", "Consumption does not jump", words("Consumption in year 0 stays at ", c1, "."), both(neither(jumps), neither(differ(k1, k0, 1e-6))))
    end_k, end_c = (r0, e0) if ends else (r1, e1)
    gone = differ(k1, end_k, 1e-4)
    way = calc("-", end_k, k1)
    long = model.years
    with s.drawn():
        d.line(d.years(long, "k"), d.years(long, "c"), ALONG, width=4)
        half = half_way(d, long)
        s.arrow(*([d.now(i, year=calc("-", half, 1)), d.now(i, year=half)] for i in ("k", "c")), "along", 1, 4)
        d.data[-1]["long"] = 1e-6
        d.dot(k1, c1, color=INK, hollow=True, hover="year 0")
        if ends or comes:
            x, y = d.now("k", year=until), d.now("c", year=until)
            point(x, y, words("year ", until))
        rest(end_k, end_c)
    ten = d.now("k", year=10)
    if ends:
        text = words("Until year ", until, ", the economy follows the arrows of the new lines, and ", goes("capital", k1, d.now("k", year=until)), ". Then the lines are back at their old place. The economy is on the old saddle path, and it returns.")
        title, test = "Away, and back again", 1
    elif comes:
        text = words("Until year ", until, ", the old lines are still in place, and ", goes("capital", k1, d.now("k", year=until)), ". Then the new lines begin to work. The economy is on the new saddle path, and it goes on without a jump.")
        title, test = "The years before the change, and the years after it", 1
    else:
        text = words("Now no line moves. Capital ", if_positive(way, "grows", "falls"), " year by year, and consumption ", if_positive(way, "grows", "falls"), " with it. After 10 years, capital is ", ten, ". The way becomes slower and slower: ", *(["near the steady state, half of the rest needs ", d.now("half_life"), " years."] if "half_life" in d.names else ["the last part needs the most time."]))
        title, test = "The way along the saddle path", gone
    s.step("along", title, text, test)
    with s.drawn():
        d.dot(k0, c0, color=INK, hollow=True, hover=words("before: k = ", k0, "<br>c = ", c0))
        rest(end_k, end_c, "steady state")
    if ends:
        s.step("end", "The same steady state as before", words("The change was only for some years, so the economy comes back to k* = ", r0, " and c* = ", e0, "."))
    else:
        moved = differ(r1, r0, 1e-6)
        s.step(
            "end", if_positive(moved, "The new steady state", "The same steady state"),
            words("In the long run, capital per person is ", r1, if_positive(moved, if_positive(calm, words(", and it was ", r0), ""), ", as without the change"), ". Consumption is ", e1, if_positive(moved, if_positive(calm, words(", and it was ", e0), ""), ""), ". ", _lesson(d, calm, c0, c1, e1)),
        )  # fmt: skip
    s.finish()


def _because(d) -> object:
    """Why consumption jumps in this direction. With two or more changes, no single reason is the right one."""
    up = calc("-", d.now("c"), d.start("c", at={"k": d.now("k")}))
    texts = {
        "ρ": if_positive(up, "Impatient people consume more today and save less.", "Patient people consume less today, so that they can save more."),
        "σ": "People ask for another interest rate when their consumption grows." if "g" in d.now_numbers else "The steady state is the same, and people only choose another speed.",
        "n": if_positive(up, "Fewer new people need capital, so more is left to consume.", "More new people need capital, so less is left to consume."),
        "g": "Two forces work against each other: people who will be richer later want to consume more today, and capital has to grow with productivity.",
        "δ": if_positive(up, "Less capital has to be replaced, so more is left to consume.", "More capital has to be replaced, so less is left to consume."),
        "A": "Two forces work against each other: richer people want to consume more, and an investment that pays more makes them save more.",
        "capital_share": "The economy has another production function, so people have another income today and another reason to save.",
    }
    texts["α"] = texts["capital_share"]
    here = [i for i in texts if i in d.now_numbers]
    found: object = ""
    for i in here:
        found = if_positive(differ(d.now(i), d.start(i), 1e-9), texts[i], found)
    return one_or_more(d, here, found, "Several numbers changed, and this jump is the sum of all of them.")


def _lesson(d, calm: object, c0: object, c1: object, e1: object) -> object:
    """Less today and more later, or the other way round."""
    first, last = calc("-", c1, c0), calc("-", e1, c0)
    text = if_positive(
        both(calc("*", first, -1), last), "People consumed less at the beginning, and later they consume more than before.",
        if_positive(both(first, calc("*", last, -1)), "People consumed more at the beginning, and later they consume less than before.", ""),
    )  # fmt: skip
    return if_positive(calm, text, "")


def paths_steps(model, d, years: int) -> None:
    """The four paths over the years: which of them jumps, and which ones only move slowly."""
    letters = [i for i in ("k", "ρ", "σ", "n", "g", "δ", "A", "capital_share", "α") if i in d.now_numbers]
    ends, comes = "lasts" in model._switch_words(), "begins" in model._switch_words()
    s = Steps(d)
    s.start("Start", words("Without a change, capital per person starts at ", d.start("k"), ", and consumption at ", d.start("c"), "."))
    s.round(letters)
    with s.drawn():
        for panel, y in (("2", "c"), ("4", "s")):
            s.panel = panel
            s.arrow([0, 0], [d.start(y, year=0), d.now(y, year=0)], "jump")
        s.panel = None
    y_moves = differ(d.now("y", year=0), d.start("y", year=0), 1e-6)
    s.step(
        "jump", "Year 0: only consumption and the saving rate can jump",
        words(
            *([words("Today, people learn about year ", d.now("begins"), ". ")] if comes else []), *(why(d, i) for i in letters), if_positive(differ(d.now("k"), d.start("k"), 1e-9), "Capital has a new start. ", "Capital needs years to change, so its line has no jump. "),
            if_positive(y_moves, "Output is another one at once. ", "Output is made with this capital, so it does not jump either. "),
            goes("Consumption", d.start("c", year=0), d.now("c", year=0)), ", and ", goes("the saving rate", d.start("s", year=0), d.now("s", year=0)), ".",
        ),
    )  # fmt: skip
    if ends or comes:
        until = d.now("lasts") if ends else d.now("begins")
        s.step(
            "plain", words("Year ", until, ": no jump of consumption"),
            words("In year ", until, ", the change ", "ends" if ends else "begins", ", and everybody knew it. So consumption does not jump in this year: people have already prepared for it."),
        )  # fmt: skip
    s.step(
        "end", f"After {years} years",
        words(instead("Capital per person", d.start("k", year=years), d.now("k", year=years)), ", and ", instead("consumption", d.start("c", year=years), d.now("c", year=years)), ". ",
              "The change was only for some years, so the lines come back to the dashed ones." if ends else if_positive(
                  calc("most", differ(d.now("k*"), d.start("k*"), 1e-6), differ(d.now("c*"), d.start("c*"), 1e-6)), "The levels are other ones, but in the long run no line of this graph grows. " + ("The numbers per person grow with productivity." if "g" in d.now_numbers else "For growth without an end, productivity has to grow."),
                  "Both paths lead to the same steady state, and only the time that they need is another one.")),
    )  # fmt: skip
    s.finish()
