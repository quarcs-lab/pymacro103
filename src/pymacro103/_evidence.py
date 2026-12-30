"""The answer of a function about data: a graph that also has other graphs, tables, and its numbers."""

from __future__ import annotations

from collections.abc import Callable

import pandas as pd

from pymacro103._live import Graph
from pymacro103._table import Table
from pymacro103._words import suggest


class Evidence(Graph):
    """An interactive graph of true data. A notebook shows it when it stands on the last line of a cell.

    .plot("name")     another graph about the same question. `.graphs` has the names.
    .table()          the numbers behind the graph, and .table("name") for another table. `.tables` has the names.
    .data             all numbers for pandas
    .show()           opens the graph in a browser, and pm.save(graph, "page.html") keeps it as a web page
    """

    def __init__(self, graphs: dict[str, Callable[[], Graph]], tables: dict[str, Callable[[], Table]], data: pd.DataFrame, first: str | None = None):
        self._makes, self._tables, self.data = graphs, tables, data
        self._first = first or next(iter(graphs))
        one = graphs[self._first]()
        super().__init__(one._engine, one._before, one._state, one._picture)

    @property
    def graphs(self) -> list[str]:
        return list(self._makes)

    @property
    def tables(self) -> list[str]:
        return list(self._tables)

    def plot(self, graph: str | None = None) -> Evidence:
        """Another graph about the same question. Without a name, it is the first one."""
        return type(self)(self._makes, self._tables, self.data, _name(graph, self._makes, "graph"))

    def table(self, name: str | None = None) -> Table:
        """The numbers as a table. Without a name, it is the first one."""
        return self._tables[_name(name, self._tables, "table")]()

    def __repr__(self) -> str:
        more = f" .plot() also has {', '.join(repr(i) for i in self._makes if i != self._first)}." if len(self._makes) > 1 else ""
        return f"{self.title}\n{self.text}\n(A graph with sliders. Run it in a notebook, or add .show(). .table() has its numbers.{more})"


def _name(name: str | None, known: dict, kind: str) -> str:
    if name is None:
        return next(iter(known))
    word = name.replace("_", " ").replace("-", " ").lower() if isinstance(name, str) else name
    if word not in known:
        hint = suggest(word, list(known)) if isinstance(word, str) else ""
        raise ValueError(f"There is no {kind} {name!r} here.{hint} It has: {', '.join(known)}.")
    return word


__all__ = ["Evidence"]
