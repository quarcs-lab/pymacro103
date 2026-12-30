"""Continuous time: a stock that moves slowly, a choice that can jump, and the saddle path between them.

A model has a flow when its text says how two letters change over time:

    dk/dt = A k^(1 - α) - n k - c        # k is a stock, so it has a start: k0 = 8
    dc/dt = σ c (r - ρ)                  # c can jump, so the model has to find it: c = ?

This file finds the steady state, the two eigenvalues, the saddle path c(k), and the path over the years. It needs no
closed form, so every later model with one stock and one jump can use it: Tobin's q, perpetual youth, or money demand.
web/live.js holds the same steps in the browser, and tests/test_flow.py compares both, also with SciPy.

How the saddle path is found. At the steady state, the path leaves in the direction of the eigenvector that belongs to
the negative eigenvalue. From a point very close to it, the two equations are followed backward in time. Backward, the
saddle path attracts all paths near it, so a small error at the start disappears.

A model in which nothing jumps, such as the Solow model, has only stocks. `onward` follows them year by year, and it can follow
several stocks together.
"""

from __future__ import annotations

import math
from collections.abc import Callable

NAN = float("nan")
CLOSE = 1e-4  # so close to the steady state, the saddle path is a straight line
STEP = 0.1  # of z, the distance from the steady state on a logarithmic scale
FAR = 40.0  # the last z: capital is almost zero there, or astronomically high
QUARTER = 0.25  # of a year: one step of the path over time
SHORT = 0.01  # and the shortest one
CALM = 1e-10  # the economy is in its steady state


class Flow:
    """One stock, one jump, and their two equations as trees.

    `now` holds the lines behind the two equations in the order in which they are used, and `rest` the lines for the steady
    state. Without them, Newton's method finds it, first near `near`. `needs` has to be positive, or the model has no answer.
    `fill` names the letters that ask for a result of this file, such as k* = ? for the steady state.
    """

    def __init__(self, stock: str, jump: str, now: list[dict], rest: list[dict] | None, near: list[float] | None = None, needs: object = None, fill: dict[str, str] | None = None):
        self.stock, self.jump, self.now, self.rest, self.near, self.needs, self.fill = stock, jump, now, rest, near, needs, fill or {}
        self._known: dict[tuple, Arms] = {}

    def data(self) -> dict:
        return {"stock": self.stock, "jump": self.jump, "now": self.now, "rest": self.rest, "near": self.near, "needs": self.needs, "fill": self.fill}

    def rates(self, numbers: dict[str, float]) -> Callable[[float, float], tuple[float, float]]:
        """The two equations as a function of the stock and the jump."""
        from pymacro103._live import value

        steps, stock, jump = [(s["set"], s["to"]) for s in self.now], self.stock, self.jump
        a, b = stock + "_dot", jump + "_dot"

        def at(k: float, c: float) -> tuple[float, float]:
            v = {**numbers, stock: k, jump: c}
            for name, tree in steps:
                v[name] = value(tree, v)
            return v[a], v[b]

        return at

    def arms(self, numbers: dict[str, float]) -> Arms:
        """The saddle path for these parameters. The stock of today does not matter for it."""
        key = tuple((i, v) for i, v in numbers.items() if i not in (self.stock, self.jump))
        if key not in self._known:
            if len(self._known) > 200:
                self._known.clear()
            self._known[key] = Arms(self, numbers)
        return self._known[key]

    def answer(self, numbers: dict[str, float]) -> float:
        """The jump that puts the economy on its saddle path."""
        return self.arms(numbers).at(numbers[self.stock])

    def filled(self, numbers: dict[str, float]) -> dict[str, float]:
        arms = self.arms(numbers) if self.fill else None
        return {i: getattr(arms, what) for i, what in self.fill.items()}


class Arms:
    """The steady state of one economy, its eigenvalues, and both arms of its saddle path."""

    def __init__(self, flow: Flow, numbers: dict[str, float]):
        from pymacro103._live import value

        self.flow, self.f = flow, flow.rates(numbers)
        self.k, self.c = self.stable, self.unstable = NAN, NAN
        self.slope, self.good = NAN, False
        self.knots: dict[int, list[tuple[float, float, float]]] = {}
        if flow.needs is not None and not value(flow.needs, numbers) > 0:
            return
        if flow.rest is not None:
            v = dict(numbers)
            for s in flow.rest:
                v[s["set"]] = value(s["to"], v)
            self.k, self.c = v[flow.stock + "*"], v[flow.jump + "*"]
            if not self._rests():  # another equation of the student moved the steady state
                self._search([(self.k, self.c), *self._starts(numbers)])
        else:
            self._search(self._starts(numbers))
        self._linear()

    # The steady state -----------------------------------------------------------------------------

    def _rests(self) -> bool:
        if not (self.k > 0 and self.c > 0 and math.isfinite(self.k) and math.isfinite(self.c)):
            return False
        a, b = self.f(self.k, self.c)
        return abs(a) <= 1e-8 * self.c and abs(b) <= 1e-8 * self.c

    def _starts(self, numbers: dict[str, float]) -> list[tuple[float, float]]:
        k = abs(numbers[self.flow.stock]) or 1.0
        found = [tuple(self.flow.near)] if self.flow.near else []
        return found + [(k * a, k * a * b) for a in (1, 4, 0.25, 20, 0.05, 100, 0.01, 1000) for b in (0.1, 0.4, 0.02, 1.5)]

    def _search(self, starts: list[tuple[float, float]]) -> None:
        for k, c in starts:
            if not (k > 0 and c > 0 and math.isfinite(k) and math.isfinite(c)):
                continue
            found = self._newton(math.log(k), math.log(c))
            if found is None:
                continue
            self.k, self.c = found
            self._linear()
            if self.good:
                return
        self.k = self.c = NAN

    def _newton(self, x: float, y: float) -> tuple[float, float] | None:
        """Newton's method for the logarithms, so that both numbers stay above zero."""

        def miss(x: float, y: float) -> tuple[float, float]:
            k, c = math.exp(x), math.exp(y)
            a, b = self.f(k, c)
            return a / c, b / c

        for _ in range(80):
            if abs(x) > 60 or abs(y) > 60:
                return None
            a, b = miss(x, y)
            if not (math.isfinite(a) and math.isfinite(b)):
                return None
            if abs(a) < 1e-13 and abs(b) < 1e-13:
                break
            h = 1e-6
            (a1, b1), (a0, b0) = miss(x + h, y), miss(x - h, y)
            (a3, b3), (a2, b2) = miss(x, y + h), miss(x, y - h)
            p, q, r, s = (a1 - a0) / (2 * h), (a3 - a2) / (2 * h), (b1 - b0) / (2 * h), (b3 - b2) / (2 * h)
            det = p * s - q * r
            if det == 0 or not math.isfinite(det):
                return None
            dx, dy = (a * s - q * b) / det, (p * b - r * a) / det
            far = max(1.0, abs(dx), abs(dy))
            x, y = x - dx / far, y - dy / far
        a, b = miss(x, y)
        return (math.exp(x), math.exp(y)) if abs(a) < 1e-9 and abs(b) < 1e-9 else None

    def _linear(self) -> None:
        """The two equations as straight lines around the steady state, and the eigenvalues of this system."""
        k, c = self.k, self.c
        self.good = False
        if not (k > 0 and c > 0 and math.isfinite(k) and math.isfinite(c)):
            return
        h, j = 1e-5 * k, 1e-5 * c
        (a1, b1), (a0, b0) = self.f(k + h, c), self.f(k - h, c)
        (a3, b3), (a2, b2) = self.f(k, c + j), self.f(k, c - j)
        p, q, r, s = (a1 - a0) / (2 * h), (a3 - a2) / (2 * j), (b1 - b0) / (2 * h), (b3 - b2) / (2 * j)
        self.matrix = [[p, q], [r, s]]
        trace, det = p + s, p * s - q * r
        if not det < 0 or q == 0:  # both eigenvalues have the same sign, so there is no saddle path
            return
        root = math.sqrt(trace * trace - 4 * det)
        self.stable, self.unstable = (trace - root) / 2, (trace + root) / 2
        self.slope = (self.stable - p) / q
        self.good = True

    # The saddle path --------------------------------------------------------------------------------

    def _place(self, side: int, z: float) -> tuple[float, float]:
        """The stock at the distance z, and how fast it changes with z. Below the steady state, z grows until the stock is zero."""
        if side > 0:
            far = self.k * math.exp(z)
            return self.k + far, far
        k = self.k / (1 + math.exp(z))
        return k, -k * (self.k - k) / self.k

    def _climb(self, side: int, z: float, y: float) -> float:
        """How fast the logarithm of the jump changes with z, along the path."""
        k, dk = self._place(side, z)
        c = math.exp(y)
        a, b = self.f(k, c)
        return b / a * dk / c if a else NAN

    def _until(self, side: int, z: float) -> list[tuple[float, float, float]]:
        """The points of one arm, at least until z. Each one has z, the logarithm of the jump, and its slope."""
        knots = self.knots.setdefault(side, [])
        if not knots:
            first = math.log(CLOSE)
            k, _ = self._place(side, first)
            y = math.log(self.c + self.slope * (k - self.k))
            knots.append((first, y, self._climb(side, first, y)))
        while knots[-1][0] < min(z, FAR) and math.isfinite(knots[-1][1]):
            at, y, s1 = knots[-1]
            s2 = self._climb(side, at + STEP / 2, y + STEP / 2 * s1)
            s3 = self._climb(side, at + STEP / 2, y + STEP / 2 * s2)
            s4 = self._climb(side, at + STEP, y + STEP * s3)
            y += STEP / 6 * (s1 + 2 * s2 + 2 * s3 + s4)
            knots.append((at + STEP, y, self._climb(side, at + STEP, y)))
        return knots

    def at(self, k: float) -> float:
        """The jump that belongs to this stock on the saddle path."""
        if not self.good or not k >= 0 or not math.isfinite(k):
            return NAN
        if k == 0:
            return 0.0
        far = abs(k - self.k) / self.k
        if far < CLOSE:
            return self.c + self.slope * (k - self.k)
        side = 1 if k > self.k else -1
        z = math.log(k / self.k - 1) if side > 0 else math.log(self.k / k - 1)
        if z > FAR:
            return 0.0 if side < 0 else NAN
        z = max(z, math.log(CLOSE))
        knots = self._until(side, z)
        n = min(max(int((z - knots[0][0]) / STEP), 0), len(knots) - 2) if len(knots) > 1 else 0
        if len(knots) < 2:
            return math.exp(knots[0][1])
        (z0, y0, s0), (_, y1, s1) = knots[n], knots[n + 1]
        t = (z - z0) / STEP
        u = 1 - t
        return math.exp(y0 * (1 + 2 * t) * u * u + STEP * s0 * t * u * u + y1 * t * t * (3 - 2 * t) - STEP * s1 * t * t * u)

    # Over the years -----------------------------------------------------------------------------------

    def path(self, k: float, years: int) -> list[tuple[float, float]]:
        """The stock and the jump of year 0, 1, 2, and so on, along the saddle path."""
        found = [(k, self.at(k))]
        if not self.good or not k > 0:
            return found + [(NAN, NAN)] * years

        def speed(x: float) -> float:
            return self.f(x, self.at(x))[0]

        for t in range(years):
            if abs(k / self.k - 1) < CALM:
                k = self.k
            else:
                left, most = 1.0, QUARTER if t < 100 else 1.0
                while left > 1e-12:
                    s1 = speed(k)
                    h = min(left, most, 0.1 * k / abs(s1) if s1 else 1.0)
                    s2 = speed(k + h / 2 * s1)
                    s3 = speed(k + h / 2 * s2)
                    s4 = speed(k + h * s3)
                    k += h / 6 * (s1 + 2 * s2 + 2 * s3 + s4)
                    left -= h
            found.append((k, self.at(k)))
        return found


def onward(f: Callable[[list[float]], list[float]], x: list[float]) -> list[float]:
    """Stocks one year later, in a model in which nothing jumps. A stock that grows by more than 10 percent in one step gets shorter steps."""
    left = 1.0
    while left > 1e-12:
        s1 = f(x)
        h = min(left, QUARTER)
        for a, b in zip(x, s1, strict=True):
            if a > 0 and b:
                h = min(h, max(0.1 * a / abs(b), SHORT))
        h = min(h, left)
        s2 = f([a + h / 2 * b for a, b in zip(x, s1, strict=True)])
        s3 = f([a + h / 2 * b for a, b in zip(x, s2, strict=True)])
        s4 = f([a + h * b for a, b in zip(x, s3, strict=True)])
        x = [a + h / 6 * (b + 2 * c + 2 * d + e) for a, b, c, d, e in zip(x, s1, s2, s3, s4, strict=True)]
        left -= h
        if not all(math.isfinite(a) for a in x):
            return [NAN] * len(x)
    return x


def follow(f: Callable, k: float, c: float, years: float, step: float = 0.1, most: float = math.inf) -> list[tuple[float, float]]:
    """The path from any first point, also from one that is not on the saddle path. It stops where the stock is used up, where
    nobody consumes any more, or at `most`."""
    found = [(k, c)]
    for _ in range(round(years / step)):
        a1, b1 = f(k, c)
        a2, b2 = f(k + step / 2 * a1, c + step / 2 * b1)
        a3, b3 = f(k + step / 2 * a2, c + step / 2 * b2)
        a4, b4 = f(k + step * a3, c + step * b3)
        k1, c1 = k + step / 6 * (a1 + 2 * a2 + 2 * a3 + a4), c + step / 6 * (b1 + 2 * b2 + 2 * b3 + b4)
        if not (k1 > 0 and c1 > 0 and math.isfinite(k1) and math.isfinite(c1)):  # the next step would leave the picture
            if a1 < 0:
                found.append((0.0, max(0.0, c + b1 * k / -a1)))
            break
        k, c = k1, c1
        found.append((k, c))
        if k > most:
            break
    return found


def switched(pieces: list[tuple[int, Arms]], last: Arms, k: float, years: int) -> list[tuple[float, float]]:
    """The path when everybody knows today that the numbers will change later.

    `pieces` says how many years each set of numbers lasts, and `last` holds from then on. The jump happens today and not
    later, because a jump that everybody expects would be a missed chance. So the economy leaves the last saddle path
    backward, through all pieces, and the right point on this path is the one that arrives at the stock of today.
    """
    if not (last.good and all(a.good for _, a in pieces) and k > 0):
        return [(k, NAN)] + [(NAN, NAN)] * years

    def back(end: float) -> list[tuple[float, float]]:
        """From the stock `end` on the last saddle path back to year 0. The first element is year 0, when the path arrives there."""
        x, y = end, last.at(end)
        found = [(x, y)]
        for n, arms in reversed(pieces):
            for _ in range(n):
                for _ in range(round(1 / QUARTER)):
                    h = -QUARTER
                    a1, b1 = arms.f(x, y)
                    a2, b2 = arms.f(x + h / 2 * a1, y + h / 2 * b1)
                    a3, b3 = arms.f(x + h / 2 * a2, y + h / 2 * b2)
                    a4, b4 = arms.f(x + h * a3, y + h * b3)
                    x, y = x + h / 6 * (a1 + 2 * a2 + 2 * a3 + a4), y + h / 6 * (b1 + 2 * b2 + 2 * b3 + b4)
                    if not (x > 0 and y > 0 and math.isfinite(x) and math.isfinite(y)):
                        return [(0.0, NAN)]  # this path comes from a stock that does not exist, so it began too low
                    if x > 1e6 * k:
                        return [(x, NAN)]
                found.append((x, y))
        return found[::-1]

    def miss(z: float) -> float:
        x = back(math.exp(z))[0][0]
        return math.log(x / k) if x > 0 else -50.0

    low = high = math.log(k)
    first = miss(low)
    if first > 0:
        for _ in range(60):
            low -= 0.25
            if miss(low) <= 0:
                break
        high = low + 0.25
    else:
        for _ in range(60):
            high += 0.25
            if miss(high) >= 0:
                break
        low = high - 0.25
    a, b = miss(low), miss(high)
    for _ in range(100):  # the two ends come closer, first by halves and then along a straight line
        z = (low + high) / 2 if a < -40 or b > 40 or b == a else low - a * (high - low) / (b - a)
        z = min(max(z, low + 0.02 * (high - low)), high - 0.02 * (high - low))
        m = miss(z)
        if m < 0:
            low, a = z, m
        else:
            high, b = z, m
        if abs(m) < 1e-11 or high - low < 1e-14:
            break
    found = back(math.exp(z))
    n = len(found) - 1
    if years > n:
        found += last.path(found[-1][0], years - n)[1:]
    return [(k, found[0][1]), *found[1 : years + 1]]
