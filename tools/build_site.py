"""Writes the pages of the website that come from the library, with live graphs.

    uv run python tools/build_site.py
    quarto render docs

It runs all the code of the pages, so a page always shows what the library does today. An error stops the build. The
written files are not in git (.gitignore lists them). docs/index.qmd, docs/equations.qmd, and docs/data.qmd use {{code}}
blocks, and this script fills them.
"""

import ast
import contextlib
import hashlib
import html
import inspect
import io
import json
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import notebook_content
import plotly.graph_objects as go
import site_content

import pymacro103 as pm
from pymacro103._live import Graph
from pymacro103._model import Check, Code, Maths

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
GRAPHS = DOCS / "graphs"
COLAB = "https://colab.research.google.com/github/quarcs-lab/pymacro103/blob/main/notebooks"
FOLDERS = ["chapters", "models", "graphs", "_live"]
QUARTO_MD = "markdown-superscript-subscript-citations+lists_without_preceding_blankline"


# Run the code of a page ----------------------------------------------------------------------------


def raw(text: str) -> str:
    return f"```{{=html}}\n{text}\n```\n"


def code(text: str, kind: str = "python") -> str:
    return f"```{kind}\n{text.strip()}\n```\n"


def frame(page: str, title: str, height: int, root: str) -> str:
    """A graph becomes a page of its own. A browser loads it only when the reader comes near it."""
    name = hashlib.sha1(page.encode()).hexdigest()[:14]
    (GRAPHS / f"{name}.html").write_text(page, encoding="utf-8")
    return raw(
        f'<div class="pm-sheet"><iframe class="pm-graph" src="{root}graphs/{name}.html" title="{html.escape(title)}" '
        f'loading="lazy" style="height:{height}px"></iframe></div>'
    )


PICTURES = DOCS / "images" / "institutions"  # tools/build_pictures.py makes them


def closed(value: Graph) -> str:
    """The data of the paper on institutions have no clear license, so the website shows a picture and no file with the numbers."""
    return hashlib.sha1((value.title + value.text).encode()).hexdigest()[:10]


def graph(value: Graph, root: str) -> str:
    if "Acemoglu" in value._picture.source:
        name = closed(value)
        if not (PICTURES / f"{name}.png").exists():
            raise RuntimeError(f"There is no picture {name}.png of {value.title!r} yet. Run tools/build_pictures.py.")
        alt = value.text.replace('"', "'")
        return f'![A picture. In Colab, this graph is live, with a list of all countries.]({root}images/institutions/{name}.png){{fig-alt="{alt}"}}\n'
    height = re.search(r"height:(\d+)px", value._repr_html_()[-200:]).group(1)
    return frame(value.page(), value.title, int(height), root)


def picture(value: go.Figure, root: str) -> str:
    """A normal figure of Plotly, without sliders."""
    height = int(value.layout.height or 450)
    page = value.to_html(
        include_plotlyjs="cdn", div_id="figure", default_height=f"{height}px", config={"responsive": True}
    )
    return frame(page, value.layout.title.text or "Graph", height + 20, root)


def shown(value: object, root: str) -> str:
    """What a notebook would show for the last line of a cell."""
    if value is None:
        return ""
    if isinstance(value, Graph):
        return graph(value, root)
    if isinstance(value, go.Figure):
        return picture(value, root)
    if isinstance(value, Check):
        words = "".join(f"<p>{html.escape(row)}</p>" for row in value.text.splitlines())
        return raw(f'<div class="pm-reading">{words}</div>') + (graph(value._graph, root) if value._graph else "")
    if isinstance(value, Maths):
        return "$$\n" + value._repr_latex_().removeprefix(r"$\displaystyle").removesuffix("$").strip() + "\n$$\n"
    if isinstance(value, Code):
        return "::: {.pm-no-colab}\n" + code(value.text) + ":::\n"
    if hasattr(value, "_repr_html_"):
        return raw(f'<div class="pm-table">{value._repr_html_()}</div>')
    return raw(f'<pre class="pm-printed">{html.escape(repr(value))}</pre>')


LAST: list = [None]  # the last value that a cell has shown


def run(source: str, names: dict, root: str) -> str:
    """Run one cell, and return what it shows."""
    source = "\n".join(line for line in source.splitlines() if not line.startswith("%"))
    tree = ast.parse(source)
    last = ast.Expression(tree.body.pop().value) if tree.body and isinstance(tree.body[-1], ast.Expr) else None
    printed = io.StringIO()
    with contextlib.redirect_stdout(printed):
        exec(compile(tree, "cell", "exec"), names)
        value = LAST[0] = eval(compile(last, "cell", "eval"), names) if last else None
        if value is not None and not hasattr(value, "_repr_html_") and not isinstance(value, (Maths, Code)):
            print(value if isinstance(value, str) else repr(value))
            value = None
    text = printed.getvalue().rstrip()
    words = "" if re.search(r"\S {2,}\S", text) else " pm-printed--words"  # a sentence can go to the next line, and a table cannot
    return (raw(f'<pre class="pm-printed{words}">{html.escape(text)}</pre>') if text else "") + shown(value, root)


def cell(source: str, names: dict, root: str) -> str:
    try:
        return code(source) + "\n" + run(source, names, root) + "\n"
    except Exception as problem:
        raise RuntimeError(f"This code of the website does not run:\n{source}\n{problem}") from problem


# Read the help of a function -----------------------------------------------------------------------


def find(name: str):
    return getattr(pm.learn, name.removeprefix("learn.")) if name.startswith("learn.") else getattr(pm, name)


def help_of(name: str) -> dict:
    """The help of a function in parts: the first sentence, examples, numbers, and other words."""
    first, _, rest = inspect.getdoc(find(name)).partition("\n")
    examples: list[tuple[str, str]] = []
    if ": pm." in first:
        first, _, start = first.partition(": pm.")
        examples.append(("pm." + start, ""))
    numbers: list[list[str]] = []
    other: list[str] = []
    lines = rest.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("pm.learn.") and line.endswith("('''"):
            end = next(j for j in range(i, len(lines)) if lines[j].startswith("''')"))
            examples.append(("\n".join(lines[i : end + 1]).replace("'''", '"""'), ""))
            i = end
        elif re.match(r"(\w+ = )?pm\.[\w.]+\(", line):  # and not a sentence that has the name of a function
            parts = re.split(r"\s{2,}", line.strip(), maxsplit=1)
            examples.append((parts[0], parts[1] if len(parts) > 1 else ""))
        elif line.startswith("  ") and numbers and lines[i - 1].strip():
            before, more = numbers[-1][1], line.strip()
            stop = "." if before[-1] not in ".,;:?!" and (more[0].isupper() or more[0] == ".") else ""
            numbers[-1][1] = f"{before}{stop} {more}"
        elif found := re.match(r"([\w, ]+?): (.+)", line):
            numbers.append([found[1], found[2]])
        else:
            other.append(line)
        i += 1
    if first[-1] not in ".?!":
        first += "."
    return {"first": first, "examples": examples, "numbers": numbers, "other": "\n".join(other).strip()}


def signature(name: str) -> str:
    text = f"pm.{name}" + re.sub(r"(: |-> )'([^']*)'", r"\1\2", str(inspect.signature(find(name))))
    if len(text) < 90:
        return text
    inside, _, back = text.partition("(")[2].rpartition(")")
    parts = re.split(r", (?=\w+:|\w+[,)]|\*)", inside)
    return f"pm.{name}(\n" + "".join(f"    {p},\n" for p in parts) + ")" + back


def numbers_table(numbers: list[list[str]]) -> str:
    if not numbers:
        return ""
    rows = "".join(
        "| " + ", ".join(f"`{n.strip()}`" for n in names.split(",")) + f" | {words.replace('|', chr(92) + '|')} |\n"
        for names, words in numbers
    )
    return "| Parameter | What it means |\n|:---|:---|\n" + rows + '\n: {tbl-colwidths="[25,75]"}\n\n'


# Pieces of pages -----------------------------------------------------------------------------------


def front(title: str, **more: object) -> str:
    if "description" in more:  # for search engines, and not on the page
        more["description-meta"] = more.pop("description")
    rows = {"title": title, "from": QUARTO_MD, **more}
    return "---\n" + "".join(f"{k}: {json.dumps(v, ensure_ascii=False)}\n" for k, v in rows.items()) + "---\n\n"


def button(words: str, address: str, kind: str = "ghost", more: str = "") -> str:
    out = ' target="_blank" rel="noopener"' if address.startswith("http") else ""
    return f"[{words}]({address}){{.pm-btn .pm-btn--{kind} .pm-btn--sm{more}{out}}}"


def colab(notebook: str) -> str:
    return button("Open in Colab", f"{COLAB}/{notebook}.ipynb", "colab", f' data-pm-notebook="{notebook}"')


def boxes(text: str) -> str:
    """The closed answers of a notebook, as raw parts of the page."""
    text = text.replace("<details>\n<summary>", '<details class="pm-answer"><summary>')
    return re.sub(r'^<details class="pm-answer"><summary>.*?</summary>$|^</details>$', lambda m: raw(m[0]).strip(), text, flags=re.M)


def ink(text: str) -> str:
    """The dark theme shows black lines in white. So the word "black" in the words of a page follows the theme too.

    The code of the page, its front matter, and the notebooks keep their "black".
    """
    parts = re.split(r"(\A---\n.*?\n---\n|^```.*?^```$|`[^`\n]+`)", text, flags=re.M | re.S)
    parts[::2] = [re.sub(r"\bblack\b", "[[black]{.pm-ink__word}]{.pm-ink}", words) for words in parts[::2]]
    return "".join(parts)


def title_of(function: str) -> str:
    return site_content.MODELS[function]["title"] if function in site_content.MODELS else site_content.WORDS[function][0]


def chapter_page(name: str) -> str:
    """A notebook as a page: the words, the code, and what the code shows."""
    cells = notebook_content.NOTEBOOKS[name]()
    title, _, first = cells[0].partition("\n")
    names: dict = {"pm": pm}
    functions = next(f for n, _, f in site_content.CHAPTERS if n == name)
    pages = " ".join(button(title_of(f), f"../models/{f}.qmd") for f in functions)
    out = [front(title.removeprefix("# "), description=site_content.CHAPTER_WORDS[name]), f"::: {{.pm-actions}}\n{colab(name)} {pages}\n:::\n\n"]
    out.append(first.split("*A companion")[1].partition("\n\n")[2].partition("**How to use")[0] + "\n")
    for part in cells[1:]:
        if isinstance(part, tuple):
            if part[1] != "INSTALL":
                out.append(cell(part[1], names, "../"))
        elif part != notebook_content.AGAIN:
            out.append(boxes(part) + "\n\n")
    return "".join(out)


def short_page(name: str) -> str:
    """The notebook of a function as a page, with the idea of the function in front of it."""
    (title, question, idea), names = site_content.WORDS[name], {"pm": pm}
    lesson = next(n for n, _, f in site_content.CHAPTERS if name in f)
    out = [
        front(title, subtitle=question, description=f"{question} The function pm.{name}() of pymacro103."),
        f"::: {{.pm-actions}}\n[`pm.{name}()`]{{.pm-call}} {colab('reference/' + name)} {button('The lesson', '../chapters/' + lesson + '.qmd')}\n:::\n\n{idea}\n\n",
    ]
    last = ""
    for part in notebook_content.NOTEBOOKS[f"reference/{name}"]()[1:]:
        if isinstance(part, tuple):
            out.append(cell(part[1], names, "../") if part[1] != "INSTALL" else "")
        elif part.startswith("## The arguments"):
            last = part  # the numbers of a function stand at the end of its page
        elif part.startswith("## Sources"):
            out.append(f"{last}\n\n{part}\n")
        else:
            out.append(part + "\n\n")
    return "".join(out)


def model_page(name: str) -> str:
    page, told, names = site_content.MODELS[name], help_of(name), {"pm": pm}
    out = [
        front(page["title"], subtitle=page["question"], description=f"{page['question']} The function pm.{name}() of pymacro103."),
        f"::: {{.pm-actions}}\n[`pm.{name}()`]{{.pm-call}} {colab('reference/' + name)} {button('The lesson', '../chapters/' + notebook_content.CHAPTER + '.qmd')}\n:::\n\n",
        page["idea"] + "\n\n",
    ]
    for head, words, source in page["parts"]:
        out.append(f"## {head}\n\n{words}\n\n" + (cell(source, names, "../") if source else ""))
    out.append("## The arguments\n\n" + "".join(f"- {', '.join(f'`{n.strip()}`' for n in names_.split(','))}: {words}\n" for names_, words in told["numbers"]) + f"\n`help(pm.{name})` shows the same list in a notebook.\n\n")
    out.append(page["end"] + "\n")
    return "".join(out)


def filled(text: str) -> str:
    """The pages that are written by hand: ```{run} blocks become code with its result, and ```{show} blocks only the result."""

    def one(found: re.Match) -> str:
        names = NAMES
        return cell(found[2], names, "") if found[1] == "run" else run(found[2], names, "")

    return re.sub(r"^```\{(run|show)\}\n(.*?)^```$", one, text, flags=re.M | re.S)


NAMES: dict = {"pm": pm}


def main() -> None:
    for folder in FOLDERS if len(sys.argv) == 1 else []:
        shutil.rmtree(DOCS / folder, ignore_errors=True)
        (DOCS / folder).mkdir()
    wanted = [i for i in sys.argv[1:] if not i.startswith("-")]  # some pages only, while you write them
    pages = {f"chapters/{n}": lambda n=n: chapter_page(n) for n, *_ in site_content.CHAPTERS}
    pages |= {f"models/{i}": lambda i=i: model_page(i) for i in site_content.MODELS} | {f"models/{i}": lambda i=i: short_page(i) for i in site_content.WORDS}
    pages |= {f.stem.removeprefix("_"): lambda f=f: filled(f.read_text(encoding="utf-8")) for f in (DOCS / "pages").glob("_*.qmd")}
    for name, text in pages.items():
        if wanted and not any(i in name for i in wanted):
            continue
        (DOCS / f"{name}.qmd").write_text(ink(text()), encoding="utf-8")
        print(name)


if __name__ == "__main__":
    main()
