"""The steps of the graphs of the Solow model: first what a change does to the lines, and then the way to the steady state.

What is on the horizontal axis of the diagram: k, capital per person. What moves a line:
  investment             s y = s A k^α    s, A, and α move the curve
  the capital that is needed   (n + δ) k    n, δ, and g turn the straight line around zero
The two lines do not decide where the economy is: k is given in year 0, and the distance between the lines at this k is k̇, the change
of k. A shift is a jump straight up or down at this k, and no movement along a line. After it the lines stay, and k changes with
time: that is the movement along both lines, which fades near the steady state.
"""

from __future__ import annotations

from pymacro103._live import CLOCK, calc, if_positive, words
from pymacro103._look import GAP, INK
from pymacro103._steps import (
    Steps,
    both,
    change,
    differ,
    goes,
    moves,
    neither,
    one_by_one,
    one_or_more,
    size,
)


def why(d, letter: str, up: str, down: str) -> object:
    return moves(d, letter, words(up, ": ", change(d, letter), ". "), words(down, ": ", change(d, letter), ". "))


REASONS = {
    "k": ("Each person suddenly has more capital", "Each person suddenly has less capital, for example after an earthquake"),
    "s": ("People save and invest a larger share of output", "People save and invest a smaller share of output"),
    "α": ("Capital becomes more important in production", "Capital becomes less important in production"),
    "g": ("Productivity grows faster, so each effective worker needs more new capital", "Productivity grows more slowly, so each effective worker needs less new capital"),
    "A": ("The same capital produces more output", "The same capital produces less output"),
    "δ": ("Capital wears out faster", "Capital wears out more slowly"),
    "n": ("The population grows faster, so capital is shared among more people every year", "The population grows more slowly, so capital is shared among fewer new people every year"),
}  # fmt: skip


def because(d, letter: str) -> object:
    return why(d, letter, *REASONS[letter])


def _up(d, letter: str) -> dict:
    return calc("-", d.now(letter), d.start(letter))


# The Solow diagram ---------------------------------------------------------------------------------------


def solow_steps(d, invest, wear, rest: tuple, outputs: tuple, high: object, tall: object, loss: str, takes: str) -> None:
    """`invest` and `wear` are the two lines, `rest` the steady states before and now, and `outputs` y* in each of them."""
    k0, k1 = d.start("k"), d.now("k")
    r0, r1 = rest
    line, net = f"line {loss}", "The difference"
    s = Steps(d, ("k", "y"), "", 0, since=True, hide=("tags",))
    old = {"hide": ("rest", "gap", "point", "was")}
    g0, w0, g1, w1 = d.start("s y"), d.start(loss), d.now("s y"), d.now(loss)
    up = calc("-", g1, w1)
    calm = calc("-", calc("*", r0, 1e-3), size(calc("-", r0, k0)))  # the economy was in its steady state before the change
    calm_now = calc("-", calc("*", r1, 1e-3), size(calc("-", r1, k1)))
    again = "Now the next change."
    inside = calc("*", tall, 0.1), calc("*", tall, 0.88)

    def name(x: object, y: object, text: object) -> None:
        """The names of the lines, and the name of the point: below it and to its right, both lines leave a free place."""
        s.names(invest, calc("*", high, 0.97), calc("*", high, 0.68), inside, side=-1)
        s.names(wear, calc("*", high, 0.93), calc("*", high, 0.6), inside, side=1, old_low=calc("*", high, 0.78))
        d.note(x, calc("most", y, calc("*", tall, 0.1)), text, INK, xanchor="left", yanchor="top", xshift=8, yshift=-6)

    with s.drawn():
        d.mark(k0, g0, hover=words("k = ", k0))
        name(k0, w0, if_positive(calm, "steady state", "the economy now"))
    s.start(
        if_positive(calm, "Start: the economy is in its steady state", "Start: the economy is in transition"),
        if_positive(
            calm,
            words("Investment and ", f"the {line}", " cross at k = ", k0, ": investment adds ", g0, f" to capital per person each year, and {takes} ", w0, f". {net} is zero, so capital per person does not change."),
            words("Capital per person is k = ", k0, ". Investment adds ", g0, f" each year, and {takes} ", w0, ". The two lines cross at the steady state, k* = ", r0, ", so the economy is still in transition."),
        ),
        hide=("rest", "was", "gap", "point"),
    )  # fmt: skip

    # Another capital stock: k is on the axis, so no line moves -------------------------------------
    s.round(["k"])
    with s.drawn():
        d.dot(k0, w0, color=INK, hollow=True, hover=words("before: k = ", k0))
        d.mark(k1, g1, hover=words("k = ", k1))
        name(k1, w1, "the economy now")
    s.step(
        "plain", "Another capital stock, the same lines",
        words(because(d, "k"), "Capital per person is on the axis, so neither line shifts, and the steady state does not change. This happens at once: the economy only stands at another place on the same two lines, and no year has passed yet."),
        hide=("rest", "gap", "point", "was"),
    )  # fmt: skip

    def dot(gain: object, lost: object) -> None:
        """The economy stands on the investment curve."""
        d.dot(k1, gain, hover=words("k = ", k1))
        name(k1, calc("least", gain, lost), "the economy now")

    # The investment rate or productivity: the investment curve shifts -------------------------------
    s.round(["s", "A", "α"])
    did = invest.did(high, high)
    moved = calc("most", differ(d.now("s A"), d.start("s A"), 1e-9), differ(d.now("α"), d.start("α"), 1e-9))
    earned = d.now("y", start=["A", "α"]), d.now("y")
    output = words("Output ", if_positive(calc("-", earned[1], earned[0]), "rises", "falls"), " at once from ", earned[0], " to ", earned[1], ". ")
    reason = words(because(d, "s"), *(moves(d, i, words(because(d, i), output), words(because(d, i), output)) for i in ("A", "α")))
    with s.drawn():
        s.shifts(invest, (0, tall), (0.3, 0.8))
        s.arrow([k1, k1], [d.now("s y", start=["s", "A", "α"]), d.now("s y")], "jump")
        dot(d.now("s y"), w1)
    s.step(
        "shift", "Shift of the investment curve",
        words(reason, one_or_more(d, ["s", "A", "α"], "At", "All changes together: at"), " this k, investment per person is ", if_positive(calc("-", d.now("s y"), d.now("s y", start=["s", "A", "α"])), "higher", "lower"), ", because the investment curve ", if_positive(did["forms"], "has another form", words("shifts ", did["goes"])), f". The {line} stays. The capital of this year is given, so the economy jumps to the new curve at the same k. This is not yet a movement along a curve."),
        moved, again=again, **old,
    )  # fmt: skip
    s.step("plain", "The investment curve stays", words(reason, "The two changes cancel out, so the investment curve does not move."), neither(moved), hide=("rest", "gap"), again=again)  # fmt: skip

    # Depreciation or population growth: the straight line turns around zero --------------------------
    turning = [i for i in ("δ", "n", "g") if i in d.now_numbers]
    s.round(turning)
    did = wear.did(0, high)
    rate = " + ".join(turning)
    slope = calc("-", d.now(rate), d.start(rate))
    turned = calc("-", size(slope), 1e-9)
    with s.drawn():
        s.shifts(wear, (0, tall), (0.3, 0.55, 0.8))
        dot(g1, d.now(loss, start=turning))
    s.step(
        "turn", f"Turn of the {line}",
        words(*(because(d, i) for i in turning), "The line still starts at zero, so it turns there and ", did["tilts"], ". The investment curve stays. The capital of this year is given, k = ", k1, ", so this is not yet a movement along a line."),
        turned, again=again, **old,
    )  # fmt: skip
    s.step("plain", f"The {line} stays", words(*(because(d, i) for i in turning), f"The changes cancel out, so {rate} is the same, and the line does not move."), neither(turned), hide=("rest", "gap"), again=again)  # fmt: skip

    # All changes together: k needs years ------------------------------------------------------------
    s.round([], whole=True)
    with s.drawn():
        d.line([k1, k1], [w1, g1], GAP, words("the change of capital per person: k̇ = ", d.now("k_dot")), width=6)
        dot(g1, w1)
    moved_rest = calc("-", size(calc("-", r1, r0)), calc("*", r0, 1e-4))
    stood = calc("-", 1e-9, size(calc("-", k1, k0)))
    moving = "Capital per person is not constant"
    s.step(
        "gap", if_positive(both(calm, stood), f"{moving} at the old steady state", moving),
        words("At k = ", k1, ", investment adds ", g1, f" to capital per person, and {takes} ", w1, if_positive(up, words(f". {net} is positive, so k grows at a speed of k̇ = ", up, " a year."), words(f". {net} is negative, so k falls at a speed of ", size(up), " a year."))),
        neither(calm_now), hide=("rest", "gap", "was", "point"),
    )  # fmt: skip
    at, was = d.now("k", year=CLOCK), d.now("k", year=calc("-", CLOCK, 1))
    gain, lost, new_k = (d.now(i, year=CLOCK) for i in ("s y", loss, "k_dot"))
    several = one_or_more(d, ["k", "s", "A", "α", *turning], 1, -1)
    for t in (1, 2):
        with s.drawn():
            for source in ("s y", loss):
                s.arrow(d.sweep("k", was, at, "k", 6, even=True), d.sweep("k", was, at, source, 6, even=True), "along", 6, 4, short=True)
            name(at, calc("least", gain, lost), words("year ", CLOCK))
        s.step(
            "along", words("Year ", CLOCK, ": a movement along both lines"),
            words(goes(words("In year ", CLOCK, ", capital per person"), was, at), ". k is on the axis, so the economy moves along both lines, and neither line shifts. Now investment adds ", gain, f", and {takes} ", lost, ", so k ", if_positive(up, "grows", "falls"), " at a speed of ", size(new_k), " a year."),
            neither(calm_now) if t == 1 else both(neither(calm_now), several), hide=("rest", "was", "point"), year=t,
        )  # fmt: skip
    # far below the steady state, the distance between the lines first becomes larger:
    wider = calc("-", d.now("k_dot", year=1), d.now("k_dot"))
    grows = f"Year after year, capital per person grows, and the economy moves along both lines. At first, investment rises by more than the {line}, so the distance between the two lines becomes larger. Later, diminishing returns bring the two lines closer. The growth rate of capital per person falls from the first year on."
    slows = "Year after year, capital per person grows, and the economy moves along both lines. Because of diminishing returns, each unit of capital adds less output and less investment than the one before. So the two lines come closer, and growth slows down."
    falls = f"Year after year, capital per person falls, and the economy moves along both lines. Because of diminishing returns, investment falls by less than the {line}. So the two lines come closer, and the fall slows down."
    path = d.sweep("k", k1, r1, "k", 40, even=True)
    with s.drawn():
        for source in ("s y", loss):
            s.arrow(path, d.sweep("k", k1, r1, source, 40, even=True), "along", 40, 4)
        name(k1, calc("least", g1, w1), "year 0")
    s.step(
        "along", "The whole transition: along both lines",
        if_positive(up, if_positive(wider, grows, slows), falls),
        neither(calm_now), hide=("rest", "gap", "point", "was"),
    )  # fmt: skip
    y0, y1 = outputs
    there = d.now("k", year=20)
    left = size(calc("-", there, r1))  # the distance that is left after 20 years
    slow = calc("most", calc("-", left, calc("*", size(calc("-", k1, r1)), 0.1)), calc("-", left, calc("*", r1, 0.1)))
    with s.drawn():
        name(r1, d.now(loss, at={"k": r1}), "steady state")
    lines_moved = calc("most", moved, turned)
    other_output = differ(d.now("A"), d.start("A"), 1e-9)
    earns = words("Output per person is ", y1, " there", if_positive(calm, words(", and it was ", y0, " in the old steady state. "), words(". Without the change, it would converge to ", y0, ". ")))
    s.step(
        "end", if_positive(moved_rest, "The new steady state", "The same steady state"),
        words(
            "The economy converges to ", if_positive(moved_rest, "a new steady state, ", "its steady state, "), "k* = ", r1, ". There, capital per person is constant. ",
            if_positive(
                moved_rest,
                words(earns, "The level of output has changed, but in the long run it does not grow, as before. "),
                words(if_positive(lines_moved, "Both lines moved, but they cross at the same capital per person. ", "No line moved, so they cross at the same place. "), if_positive(other_output, earns, "")),
            ),
            if_positive(
                calc("-", left, calc("*", r1, 0.005)),
                words(if_positive(slow, "The transition is long: after", "After"), " 20 years, k is ", there, if_positive(slow, ".", ", close to the steady state.")), "",
            ),
        ),
        neither(calm_now), hide=("point", "gap"),
    )  # fmt: skip
    s.step("plain", "The economy is in its steady state", words("At k = ", k1, ", investment adds ", g1, f" to capital per person, and {takes} as much. The lines cross here, so capital per person does not change."), calm_now, hide=("gap",))  # fmt: skip
    good = calc("least", *(calc("least", calc("least", f("s"), f("δ")), calc("least", f("A"), f("k"))) for f in (d.now, d.start)))  # fmt: skip
    s.finish(good, "The steps need numbers above zero.")


# The golden rule -----------------------------------------------------------------------------------------


def _rich(d) -> dict:
    """What the change does to consumption, when it moves in the other direction than output."""
    up, more = _up(d, "s"), calc("-", d.now("c*"), d.start("c*"))
    told = if_positive(
        up,
        if_positive(more, "Output rises by so much that consumption also rises, although people invest a larger share.", "Output rises, but people invest so much of it that less is left to consume."),
        if_positive(more, "Output falls, but people invest so much less of it that they can consume more.", "Output falls by so much that consumption also falls, although people invest a smaller share."),
    )  # fmt: skip
    return if_positive(calc("-", size(more), calc("*", d.start("c*"), 5e-3)), told, "")


def _uses(d) -> tuple[object, object]:
    return goes("output per person", d.start("y*"), d.now("y*")), goes("consumption", d.start("c*"), d.now("c*"))


def golden_rule_steps(d) -> None:
    """Output and consumption in the steady state for every saving rate."""
    y, c = _uses(d)
    result = words("In the steady state, ", y, ", and ", c, ".")

    def shift(letter: str) -> tuple:
        better = calc("-", d.now("y*"), d.start("y*")) if letter == "α" else calc("*", _up(d, letter), 1 if letter == "A" else -1)
        if letter == "α":
            return ([letter], [("form", "Another form of both curves", words(because(d, letter), "Output has another exponent of capital, so both curves have another form, and the golden rule is at another saving rate, s = α. ", result))])
        return ([letter], [("shift", "Shift of both curves", words(because(d, letter), letter, " is not on the axes, so both curves shift ", if_positive(better, "up", "down"), ": at every saving rate, the economy has ", if_positive(better, "more", "less"), " output and ", if_positive(better, "more", "less"), " consumption in its steady state. ", result))])  # fmt: skip

    one_by_one(d, words("With a saving rate of ", d.now("s"), ", output per person in the steady state is ", d.now("y*"), ", and consumption is ", d.now("c*"), ". The saving rate is on the axis, so another s is another place on the same curves. A change of any other parameter shifts both curves."), [  # fmt: skip
        (["s"], [("plain", "Another place on the same curves", words(because(d, "s"), "Both curves stay. ", result, " ", _rich(d), " This compares two steady states. The transition between them takes many years, and it is not on these curves."))]),
        *(shift(i) for i in ("A", "α", "δ", "n", "g") if i in d.now_numbers),
    ], words("Together, ", y, ", and ", c, "."), free=("s",))  # fmt: skip


# The growth rate against capital -------------------------------------------------------------------------


def growth_reasons(d) -> dict:
    """The words for a movement along the curve of the growth rate, and for its shifts."""
    far = "The farther an economy is below its steady state, the faster it grows."
    shift = "Each year of the transition is then a movement along the new curve, until the growth rate is zero."
    return {
        "said": "the growth rate of capital per person, g_k,",
        "begin": " It is zero in the steady state, positive below it, and negative above it.",
    } | {i: (*REASONS[i], far if i == "k" else shift) for i in REASONS}  # fmt: skip
