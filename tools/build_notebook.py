"""Writes the notebooks, and runs them.

    uv run python tools/build_notebook.py            write them
    uv run python tools/build_notebook.py --check    fail when one of them is old
    uv run python tools/build_notebook.py --run      write them, and run each one with the library of this folder

Change this script, tools/lessons.py, tools/reference.py, or tools/notebook_content.py, and not the notebooks. A saved notebook has no output, so that it stays
small. The library calculates the numbers in the words, and the ones of Chapter 3 have a test in
tests/test_notebooks.py.
"""

import sys
from pathlib import Path

import edition
import nbformat
import notebook_content
from nbformat.v4 import new_code_cell, new_markdown_cell, new_notebook

FOLDER = Path(__file__).resolve().parents[1] / "notebooks"
INSTALL = f"# Version {edition.VERSION} of the library, always the same one\n%pip install -q {edition.SOURCE}\n\nimport pymacro103 as pm"


def written(name: str) -> str:
    cells = []
    for n, part in enumerate(notebook_content.NOTEBOOKS[name]()):
        kind, text = part if isinstance(part, tuple) else ("words", part)
        text = INSTALL if text == "INSTALL" else text.strip("\n")
        cell = new_code_cell(text) if kind == "python" else new_markdown_cell(text)
        cell["id"] = f"cell-{n:02d}"
        cells.append(cell)
    book = new_notebook(cells=cells, metadata={"colab": {"provenance": [], "toc_visible": True}, "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}, "language_info": {"name": "python"}})
    return nbformat.writes(book) + "\n"


def run(name: str) -> None:
    """Every cell with the library of this folder, in the place of the installed one."""
    from nbclient import NotebookClient

    book = nbformat.reads(written(name), as_version=4)
    for cell in book.cells:
        if cell.cell_type == "code":
            cell.source = "\n".join(row for row in cell.source.splitlines() if not row.startswith("%pip"))
    NotebookClient(book, timeout=120, kernel_name="python3").execute()


def main() -> None:
    for name in notebook_content.NOTEBOOKS:
        file, text = FOLDER / f"{name}.ipynb", written(name)
        if "--check" in sys.argv:
            if not file.exists() or file.read_text(encoding="utf-8") != text:
                raise SystemExit(f"{file.name} is old. Run tools/build_notebook.py.")
            continue
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text, encoding="utf-8")
        if "--run" in sys.argv:
            run(name)
        print(file.relative_to(FOLDER.parent))


if __name__ == "__main__":
    main()
