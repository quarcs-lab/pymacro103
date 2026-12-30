"""Small tools that several tests share."""

import json
import math
import random
import re
from pathlib import Path

from economies import DATA, ECONOMIES, REAL, TYPED

import pymacro103 as pm
from pymacro103._evidence import Evidence
from pymacro103._live import Graph, State

HERE = Path(__file__).parent
ROOT = HERE.parent
NO_END = 1e15  # where a formula divides by zero, one computer finds 0, and another one 0.00000000000001


def page_of(graph: Graph) -> dict:
    return json.loads(re.search(r'id="page">(.*?)</script>', graph.page(), re.S)[1])


def moved(graph: Graph, now: dict, year: int | None = None) -> Graph:
    """The same graph after a student moved some sliders."""
    year = graph._state.year if year is None else year
    state = State(**{**graph._state.__dict__, "now": graph._state.now | now, "year": year})
    return Graph(graph._engine, graph._before, state, graph._picture)


def positions_of(graph: Graph, some: int = 12) -> list[dict]:
    """Every slider at both ends and in the middle, and some moves at once."""
    chance, sliders = random.Random(7), graph._picture.sliders
    ends = [{s["letter"]: s["values"][i]} for s in sliders for i in (0, len(s["values"]) // 2, -1)]
    return [{}, *ends, *({s["letter"]: chance.choice(s["values"]) for s in sliders} for _ in range(some))]


def same(a, b, where: str = "") -> None:
    """The picture of Python and the picture of the browser."""
    if isinstance(a, dict):
        assert set(a) == set(b), where
        for k in a:
            same(a[k], b[k], f"{where}.{k}")
    elif isinstance(a, (list, tuple)):
        assert len(a) == len(b), where
        for i, (x, y) in enumerate(zip(a, b)):
            same(x, y, f"{where}[{i}]")
    elif isinstance(a, (int, float)) and not isinstance(a, bool):
        if not math.isfinite(a) or abs(a) > NO_END:
            assert b is None or abs(b) > NO_END, where
        else:
            assert b is not None and math.isclose(a, b, rel_tol=1e-7, abs_tol=1e-7), (where, a, b)
    else:
        assert a == b, where


def made(call: str):
    return eval(call, {"pm": pm, "TYPED": TYPED})  # noqa: S307


def left_out(model) -> tuple[str, ...]:
    """Graphs that a changed economy refuses, with a clear message."""
    if getattr(model, "_switch", None):
        return "other paths", "golden rule", "different starts"
    if model.function == "learning_by_doing" and abs(model["α"] + model["η"] - 1) > 1e-9:
        return ("over time",)
    if model.function != "ramsey":
        return ()
    return () if model._as_taught() or model._library() or model._completed() else ("over time", "prices", "euler equation", "golden rule")


def all_graphs() -> dict[str, Graph]:
    graphs = {}
    for calls in ECONOMIES.values():
        for call in calls:
            model = made(call)
            graphs |= {f"{call[3:]}, {g}": model.plot(g) for g in model.graphs if g not in left_out(model)}
    for call in REAL:
        model = made(call)
        graphs |= {f"{call[3:]}, {g}": model.plot(g) for g in (("phase diagram", "over time", "data") if model.function == "ramsey" else model.graphs)}
    for call in DATA:
        found = made(call)
        graphs |= {f"{call[3:]}, {g}": found.plot(g) for g in found.graphs} if isinstance(found, Evidence) else {call[3:]: found}
    base = pm.ramsey()
    graphs |= {
        "two economies": base.compare(pm.ramsey(name="Mainland", discount_rate=0.03)).plot(), "a prediction": base.predict(discount_rate=0.03, c="up"),
        "own axes": base.plot(x="ρ", y="k*"), "own curve": base.plot(x="k", y="c"), "years of capital": pm.ramsey(k0=8).simulate(years=50).plot("k"),
        "many values": base.simulate(discount_rate=[0.03, 0.04, 0.05]).plot("c*"), "own model with a flow": pm.learn.model(TYPED + "c = ?").plot(x="k", y="c"),
    }  # fmt: skip
    return graphs
