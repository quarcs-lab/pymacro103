"""A real browser opens a graph, moves a slider, and presses the button. Without a browser, this file is skipped.

PYMACRO_CHROMIUM can name a browser on this computer, and PYMACRO_PLOTLY a copy of Plotly for a computer without internet.
"""

import os
from pathlib import Path

import pytest

import pymacro103 as pm

sync = pytest.importorskip("playwright.sync_api")


@pytest.fixture(scope="module")
def page():
    with sync.sync_playwright() as p:
        try:
            browser = p.chromium.launch(executable_path=os.environ.get("PYMACRO_CHROMIUM"), args=["--no-sandbox"])
        except sync.Error as problem:
            pytest.skip(f"no browser: {str(problem)[:80]}")
        page = browser.new_page()
        if plotly := os.environ.get("PYMACRO_PLOTLY"):
            allow = {"access-control-allow-origin": "*"}
            page.route("**/*plotly*", lambda r: r.fulfill(body=Path(plotly).read_text(), content_type="application/javascript", headers=allow))
        yield page
        browser.close()


@pytest.mark.parametrize("name", ["phase diagram", "other paths", "over time", "prices", "euler equation", "golden rule"])
def test_a_slider_moves_the_graph(page, tmp_path, name):
    problems = []
    page.on("pageerror", lambda e: problems.append(str(e)))
    file = tmp_path / "graph.html"
    pm.save(pm.ramsey(k0=8).plot(name), str(file))
    page.goto(file.as_uri())
    page.wait_for_selector(".main-svg", timeout=20_000)
    before = page.inner_text("body")
    slider = page.locator("input[type=range]").nth(1)  # the discount rate
    slider.focus()
    for _ in range(4):
        slider.press("ArrowRight")
    page.wait_for_timeout(300)
    assert page.inner_text("body") != before
    assert not problems


OTHERS = ["solow", "small_open_economy", "human_capital", "ak", "learning_by_doing", "poverty_trap", "expanding_varieties", "quality_ladder", "semi_endogenous_growth", "growth_accounting", "development_accounting"]


@pytest.mark.parametrize("name", OTHERS)
def test_every_graph_of_the_other_models_works_in_a_browser(page, tmp_path, name):
    problems = []
    page.on("pageerror", lambda e: problems.append(str(e)))
    model = getattr(pm, name)()
    for graph in model.graphs:
        file = tmp_path / "graph.html"
        pm.save(model.plot(graph), str(file))
        page.goto(file.as_uri())
        page.wait_for_selector(".main-svg", timeout=20_000)
        before = page.inner_text("body")
        slider = page.locator("input[type=range]:visible").first
        slider.focus()
        for _ in range(3):
            slider.press("ArrowRight")
        page.wait_for_timeout(200)
        assert page.inner_text("body") != before, graph
        assert not problems, graph
