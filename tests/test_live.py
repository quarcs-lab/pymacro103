"""The graph in the browser and the graph in Python are the same picture, wherever the sliders stand."""

import json
import re
import shutil
import subprocess

import pytest
from helpers import HERE, all_graphs, moved, page_of, positions_of, same

import pymacro103 as pm
from pymacro103._live import fit

GRAPHS = all_graphs()


@pytest.mark.skipif(shutil.which("node") is None, reason="needs Node.js")
@pytest.mark.parametrize("part", range(4))
def test_the_browser_draws_the_same_picture(part):
    jobs, mine = [], []
    for name, graph in list(GRAPHS.items())[part::4]:
        page, p = page_of(graph), graph._picture
        for n, now in enumerate(positions_of(graph, 4)[::2]):
            year = [0, 1, 5, 40][n % 4] if p.clock else None
            if p.places:
                now = now | p.places["list"][7 * n % len(p.places["list"])]["numbers"]
            jobs.append({"page": page, "now": now, "year": year})
            scene = moved(graph, now, year)._scene
            data, layout = scene.resolve(p.data), scene.resolve(p.layout)
            legend = fit(data, layout, scene.resolve(p.legend or []))
            mine.append((f"{name} {now}", {"title": scene.resolve(p.title), "story": scene.story(p.story), "data": data, "layout": layout, "legend": legend, "moves": scene.resolve(p.moves or [])}))  # fmt: skip
    done = subprocess.run(["node", HERE / "live.js"], input=json.dumps(jobs), capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
    for (name, a), b in zip(mine, json.loads(done.stdout), strict=True):
        same(a, b, name)


@pytest.mark.parametrize("name", GRAPHS)
def test_every_slider_works_in_every_graph(name):
    graph = GRAPHS[name]
    for now in positions_of(graph, 3):
        here = moved(graph, now)
        figure = here.figure
        assert len(figure.data) > 0
        assert "?" not in here.text.replace("?", "", here.text.count("? ") + here.text.endswith("?")), (now, here.text)
        assert not re.search(r"None|\bnan\b|\binf\b|  |\.\.", here.text), (now, here.text)
        for axis in ("xaxis", "yaxis"):
            low, high = getattr(figure.layout, axis).range or (0, 1)
            assert low < high


def test_the_axis_stays_when_a_slider_moves():
    """Two pictures of the same graph, before and after a move, have the same scale."""
    calm = pm.ramsey().plot()
    ranges = [moved(calm, now).figure.layout.yaxis.range for now in ({}, {"ρ": 0.05}, {"k": 15})]
    assert ranges[0] == ranges[1] == ranges[2]


def test_a_discount_rate_below_population_growth_gets_an_explanation():
    for g in pm.ramsey().graphs:
        here = moved(pm.ramsey().plot(g), {"ρ": 0.015, "n": 0.02})
        assert "higher than population growth" in here.text, g


def test_equations_stand_before_the_sliders():
    page = pm.ramsey().plot().page()
    assert page.index('id="equations"') < page.index('id="sliders"')
    assert "k̇ = " in "".join(pm.ramsey().plot()._picture.equations)


def test_the_sliders_show_the_letters_of_the_book():
    sliders = {s["letter"]: s for s in pm.ramsey().plot()._picture.sliders}
    assert "shown" not in sliders["ρ"] and sliders["k"]["shown"] == "k₀" and sliders["capital_share"]["shown"] == "capital share"
    assert "discount_rate" not in pm.ramsey().change(discount_rate=0.03).plot().text


def test_the_page_is_safe_and_stands_alone(tmp_path):
    bad = "</script><script>alert(1)</script>"
    graph = pm.learn.model(f"A = 2 # {bad}\nk = 8\ny = A k # {bad}", name=bad).plot(x="k", y="y")
    page = graph.page()
    assert "alert(1)</script>" not in page and page.count("<script") == 2
    file = pm.save(graph, tmp_path / "page.html")
    assert file.read_text(encoding="utf-8") == page and "@PAGE@" not in page
