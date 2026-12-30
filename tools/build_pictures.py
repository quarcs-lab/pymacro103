"""Makes the pictures of pm.institutions_and_income() for the website.

    uv run --with playwright python tools/build_pictures.py

The data of the paper have no clear license. So the website shows pictures of these graphs, and no file with the numbers. This tool
needs internet for the data, and a Chromium browser: PYMACRO_CHROMIUM can name its file. Run it when one of these graphs changes.
"""

import os
import re
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import build_site
import notebook_content
from playwright.sync_api import sync_playwright

import pymacro103 as pm
from pymacro103._live import Graph


def graphs() -> dict[str, Graph]:
    """Every graph of the two notebooks about institutions."""
    found = {}
    for name in ("ch08-institutions-and-income", "reference/institutions_and_income"):
        names = {"pm": pm}
        for part in notebook_content.NOTEBOOKS[name]():
            if isinstance(part, tuple) and part[1] != "INSTALL":
                build_site.LAST[0] = None
                *first, last = part[1].splitlines()
                exec("\n".join(first), names)  # noqa: S102
                value = eval(re.sub(r"^\w+ = ", "", last), names)  # noqa: S307
                if re.match(r"\w+ = ", last):
                    names[last.split(" = ")[0]] = value
                value = value.plot() if hasattr(value, "plot") and not isinstance(value, Graph) else value
                if isinstance(value, Graph):
                    found[build_site.closed(value)] = value
    return found


def main() -> None:
    build_site.PICTURES.mkdir(parents=True, exist_ok=True)
    for old in build_site.PICTURES.glob("*.png"):
        old.unlink()
    script = os.environ.get("PYMACRO_PLOTLY")  # a copy of Plotly on this computer
    text = Path(script).read_text(encoding="utf-8") if script else ""
    with sync_playwright() as play, tempfile.TemporaryDirectory() as folder:
        browser = play.chromium.launch(executable_path=os.environ.get("PYMACRO_CHROMIUM"), args=["--no-sandbox"])
        for name, graph in graphs().items():
            page = browser.new_page(viewport={"width": 860, "height": 1000}, device_scale_factor=1.6)
            if script:
                page.route("**/*plotly*", lambda route: route.fulfill(body=text, content_type="application/javascript"))
            file = Path(folder) / "page.html"
            file.write_text(graph.page(), encoding="utf-8")
            page.goto(file.as_uri())
            page.wait_for_timeout(1500)
            box = page.locator("#chart").bounding_box()
            page.screenshot(path=build_site.PICTURES / f"{name}.png", clip={"x": 0, "y": 0, "width": 860, "height": box["y"] + box["height"] + 6})
            print(name, graph.title)
        browser.close()


if __name__ == "__main__":
    main()
