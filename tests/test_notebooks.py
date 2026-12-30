"""The notebooks are the ones that the tool writes, they run, and the numbers in their words are the ones of the model."""

import re
import sys
from pathlib import Path

import pytest

import pymacro103 as pm
from pymacro103._words import show

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import build_notebook  # noqa: E402
import notebook_content  # noqa: E402


@pytest.mark.parametrize("name", notebook_content.NOTEBOOKS)
def test_the_notebook_is_new_and_runs(name):
    assert (ROOT / "notebooks" / f"{name}.ipynb").read_text(encoding="utf-8") == build_notebook.written(name), "run tools/build_notebook.py"
    build_notebook.run(name)


def test_every_function_has_a_notebook_of_its_own():
    for name in pm.__all__:
        if name not in ("data", "table", "save", "learn"):
            assert f"reference/{name}" in notebook_content.NOTEBOOKS


def test_the_numbers_in_the_words():
    words = " ".join(p for p in notebook_content.RAMSEY if isinstance(p, str))
    base, low, patient = pm.ramsey(), pm.ramsey(k0=8), pm.ramsey().change(discount_rate=0.03)
    short, news = pm.ramsey().change(discount_rate=0.06, lasts=10), pm.ramsey().change(productivity=1.2, begins=10)
    war, korea = pm.ramsey().change(k0=12), pm.ramsey(country="South Korea", start=1970)
    path = patient.table(years=100).data
    data = pm.data("countries").set_index(["country", "year"]).gdp_per_person
    said = {
        "k*": base["k*"], "c*": base["c*"], "c0": low["c"], "k̇": low["k_dot"], "r": 100 * low["r"], "λ_2": low["λ_2"], "patient c": patient["c"], "patient k*": patient["k*"], "patient c*": patient["c*"],
        "short": short["c"], "for ever": pm.ramsey().change(discount_rate=0.06)["c"], "short k": short.table(years=10).data.k[10], "news": news["c"], "news k": news.table(years=10).data.k[10], "news k*": news["k*"],
        "war r": 100 * war["r"], "war w": war["w"], "w": base["w"], "korea": korea["y"], "korea 2023": korea.table(years=53).data.y[53], "korea data": round(data[("South Korea", 2023)] / 1000, 1),
    }  # fmt: skip
    for what, number in said.items():
        assert re.search(rf"(?<![\d.]){re.escape(show(number))}(?![\d]|\.\d)", words), (what, show(number))
    assert f"for {int((path.c > base['c']).idxmax())} years" in words and f"needs {low['half_life']:.1f} years" in words
    assert f"{100 * (base['c_G'] / base['c*'] - 1):.0f} percent higher" in words
    told = pm.consumption_growth_and_interest_rate().text
    assert "by 0.08 points more" in told and "explains 1 percent" in told and "slope of 0.08" in words
