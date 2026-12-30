"""One change, step by step: the words agree with the numbers, the picture keeps its size, and the browser tells the same."""

import json
import math
import re
import shutil
import subprocess

import pytest
from helpers import HERE, all_graphs, moved, page_of, positions_of, same

import pymacro103 as pm

STEPS = {name: g for name, g in all_graphs().items() if g.has_steps}
NUMBER = r"(−?\d[\d,]*(?:\.\d+)?)"


def number(text: str) -> float:
    return float(text.replace("−", "-").replace(",", ""))


@pytest.mark.parametrize("name", STEPS)
def test_the_words_have_no_hole_and_agree_with_their_own_numbers(name):
    graph = STEPS[name]
    for now in positions_of(graph, 6):
        here = moved(graph, now)
        walk, axes = here._walk(), set()
        for one in walk:
            text, where = one["text"], (now, one["name"], one["text"])
            assert text.endswith(".") and not re.search(r"\?|  | \.|\.\.|None|\bnan\b|: \.|, \.", text), where
            for way, a, b in re.findall(rf"(rises|falls) from {NUMBER} to {NUMBER}", text):
                assert (number(b) > number(a)) if way == "rises" else (number(b) < number(a)), where
            for a, b in re.findall(rf"goes from {NUMBER} to {NUMBER}", text):
                assert a != b, where
            data, layout, _ = here._step_picture(one)
            axes.add(json.dumps([v["range"] for k, v in sorted(layout.items()) if k[1:5] == "axis" and "range" in v]))
            for t in data[len(graph._picture.data) :]:  # what the step adds
                if t.get("visible") is not False and t.get("type", "scatter") == "scatter":
                    assert all(math.isfinite(v) for v in [*t["x"], *t["y"]] if isinstance(v, (int, float))), where
        assert len(axes) < 2, f"{now}: the picture changes its size"


@pytest.mark.skipif(not shutil.which("node"), reason="needs Node")
def test_the_browser_tells_the_same_steps():
    pages, jobs, mine = [], [], []
    for n, graph in enumerate(STEPS.values()):
        pages.append(page_of(graph))
        for now in positions_of(graph, 1)[-2:]:
            jobs.append({"page": n, "now": now})
            here = moved(graph, now)
            mine.append([(one, here._step_picture(one)) for one in here._walk()])
    run = subprocess.run(["node", HERE / "steps.js"], input=json.dumps({"pages": pages, "jobs": jobs}), capture_output=True, text=True, check=True)
    for job, python, browser in zip(jobs, mine, json.loads(run.stdout), strict=True):
        where = f"{list(STEPS)[job['page']]} {job['now']}"
        assert [(one["name"], one["text"]) for one, _ in python] == [(b["name"], b["text"]) for b in browser], where
        for (_, (data, layout, _)), b in zip(python, browser, strict=True):
            same(data, b["data"], where)
            same(layout, b["layout"], where)


def names(model, graph=None) -> list[str]:
    return [s["name"] for s in model.plot(graph).steps]


def test_the_order_of_a_fall_in_the_discount_rate():
    """Figure 3.7: the line shifts, consumption jumps, and then the economy moves along the saddle path."""
    assert names(pm.ramsey().change(discount_rate=0.03)) == [
        "Start: the economy is in its steady state", "Shift of the line ċ = 0", "Year 0: consumption jumps, and capital cannot", "The way along the saddle path", "The new steady state",
    ]  # fmt: skip


def test_a_change_for_some_years_comes_back():
    """Figure 3.8."""
    assert names(pm.ramsey().change(discount_rate=0.06, lasts=10))[-2:] == ["Away, and back again", "The same steady state as before"]


def test_a_war_shifts_no_line():
    assert not any("Shift" in i or "Turn" in i for i in names(pm.ramsey().change(k0=12)))


def test_sigma_moves_no_line():
    assert "Only the saddle path turns" in names(pm.ramsey(k0=8).change(intertemporal_elasticity=0.5))
