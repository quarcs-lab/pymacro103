"""Regressions across countries: least squares with several causes, and two-stage least squares. No other package is needed.

The standard errors are robust (HC1): they stay right when some countries lie much farther from the line than others. Old papers use the
errors of a textbook, so `plain` has those too.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np


@dataclass
class Fit:
    """What one regression says. The first name is always "constant"."""

    names: tuple[str, ...]
    slopes: np.ndarray
    covariance: np.ndarray  # robust
    plain_covariance: np.ndarray  # when every country has the same spread
    miss: np.ndarray
    r2: float
    count: int

    def __getitem__(self, name: str) -> float:
        return float(self.slopes[self.names.index(name)])

    def error(self, name: str, plain: bool = False) -> float:
        n = self.names.index(name)
        return math.sqrt((self.plain_covariance if plain else self.covariance)[n, n])

    def t(self, name: str) -> float:
        return self[name] / self.error(name)

    @property
    def free(self) -> int:
        """The degrees of freedom."""
        return self.count - len(self.names)

    @property
    def adjusted(self) -> float:
        return 1 - (1 - self.r2) * (self.count - 1) / self.free

    def p(self, name: str) -> float:
        return two_sided(self.t(name), self.free)


def least_squares(y: object, **causes: object) -> Fit:
    """y = constant + slope × cause + … for every cause."""
    y = np.asarray(y, dtype=float)
    X = np.column_stack([np.ones(len(y)), *(np.asarray(x, dtype=float) for x in causes.values())])
    return _fit(("constant", *causes), X, X, y)


def two_stages(y: object, cause: tuple[str, object], instrument: object, **controls: object) -> Fit:
    """The effect of one cause on y, found only from the part of the cause that moves with the instrument."""
    y = np.asarray(y, dtype=float)
    rest = [np.asarray(x, dtype=float) for x in controls.values()]
    X = np.column_stack([np.ones(len(y)), np.asarray(cause[1], dtype=float), *rest])
    Z = np.column_stack([np.ones(len(y)), np.asarray(instrument, dtype=float), *rest])
    return _fit(("constant", cause[0], *controls), X, Z @ np.linalg.lstsq(Z, X, rcond=None)[0], y)


def _fit(names: tuple[str, ...], X: np.ndarray, moved: np.ndarray, y: np.ndarray) -> Fit:
    """`moved` is X itself in a simple regression, and the part of X that the instrument explains in the second stage."""
    n, k = X.shape
    if n <= k:
        raise ValueError(f"A regression with {k} numbers to find needs more than {k} countries, and there are only {n}.")
    if np.linalg.matrix_rank(moved) < k:
        raise ValueError("One cause in this regression is the same for all countries, or it follows from the others. Leave it out.")
    bread = np.linalg.inv(moved.T @ moved)
    slopes = bread @ moved.T @ y
    miss = y - X @ slopes
    meat = (moved.T * miss**2) @ moved * n / (n - k)
    whole = float(((y - y.mean()) ** 2).sum())
    return Fit(names, slopes, bread @ meat @ bread, bread * float(miss @ miss) / (n - k), miss, 1 - float(miss @ miss) / whole, n)


def _between(t: float, free: int) -> float:
    """The chance that a number from the t distribution lies between −t and t. An exact sum, because `free` is a whole number."""
    angle = math.atan(t / math.sqrt(free))
    c, s = math.cos(angle), math.sin(angle)
    if free % 2:
        term, total = c, 0.0
        for k in range(1, (free - 1) // 2 + 1):
            total += term
            term *= c * c * 2 * k / (2 * k + 1)
        return 2 / math.pi * (angle + s * total)
    term, total = 1.0, 0.0
    for k in range(1, free // 2 + 1):
        total += term
        term *= c * c * (2 * k - 1) / (2 * k)
    return s * total


def two_sided(t: float, free: int) -> float:
    """The p value: how often a t statistic at least this large comes by chance alone."""
    return max(0.0, 1 - _between(abs(t), free))


def critical(free: int, share: float = 0.95) -> float:
    """How many standard errors an interval needs on each side: 2.05 for 28 degrees of freedom, and 1.96 for very many."""
    low, high = 0.0, 1e4
    for _ in range(200):
        middle = (low + high) / 2
        low, high = (middle, high) if _between(middle, free) < share else (low, middle)
    return (low + high) / 2


def stars(p: float) -> str:
    return "***" if p < 0.01 else "**" if p < 0.05 else "*" if p < 0.1 else ""


__all__ = ["Fit", "critical", "least_squares", "stars", "two_sided", "two_stages"]
