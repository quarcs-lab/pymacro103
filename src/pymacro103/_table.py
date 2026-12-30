"""One look for every table: on the screen, and in print. Great Tables draws the table for the screen."""

from __future__ import annotations

import html
import re
import textwrap
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import numpy as np
import pandas as pd

from pymacro103 import _data
from pymacro103._equations import LATIN
from pymacro103._look import BLUE, FONT, INK, QUIET
from pymacro103._words import HUGE, capital, clean, show

RULE, LINE, TINT = "#191919", "#e8e8e8", "#eef4fc"
ROWS = 12  # a longer table shows only some of its years
TIMES = ("year", "month", "quarter", "week")
STEPS = (1, 2, 5, 10, 20, 50, 100, 200, 500)
IN_A_YEAR = {"month": 12, "quarter": 4}  # a table of many months has the same month of every year


class Table:
    """A table for people. A notebook shows it, and `print()` writes it as text.

    pm.save(table, "table.tex")    the table for a printed book
    table.data                     the numbers for pandas, with all decimals
    table.gt                       the table of the package Great Tables, for your own colors
    """

    def __init__(
        self,
        title: str,
        data: pd.DataFrame,
        text: str = "",
        *,
        meaning: dict[str, str] | None = None,
        main: str | None = None,
        every: int | None = None,
        note: str = "",
        decimals: int | None = None,
    ):
        self._decimals = decimals
        self.title, self.text, self.data = title, text, data
        self._meaning, self._main = meaning or {}, main
        self._rows, self._note = _some(data, every)
        self._note = self._note or note
        self._in_rows = "meaning" in data  # one row for each letter, and not one column

    # The parts that every form of the table shares --------------------------------------------------------

    def _numbers(self) -> pd.DataFrame:
        """Every number as a person writes it, with the same decimals below each other."""
        t = self._rows
        if not self._in_rows:
            return pd.DataFrame({c: _aligned(t[c], self._decimals) for c in t}, index=t.index)
        letters = [c for c in t if c != "meaning"]
        found = pd.DataFrame(
            [_aligned(row) for row in t[letters].itertuples(index=False)], index=t.index, columns=letters
        )
        found.insert(0, "meaning", t["meaning"])
        return found

    def _changed(self) -> list[bool]:
        """The rows whose number is not the same as at the start."""
        t = self._rows
        if not {"start", "now"} <= set(t):
            return [False] * len(t)
        return [show(a) != show(b) for a, b in zip(t["start"], t["now"])]

    def _first(self) -> str:
        """The name of the first column."""
        return "" if self._in_rows or self._rows.index.name is None else str(self._rows.index.name)

    # The table as text ------------------------------------------------------------------------------------

    def __repr__(self) -> str:
        t = self._numbers()
        t.index = [_name(i) for i in t.index]
        t.index.name = None
        return "\n".join(x for x in (self.title, t.to_string(max_colwidth=None), self.text, self._note) if x)

    # The table on the screen ------------------------------------------------------------------------------

    @property
    def gt(self):
        """The same table as an object of Great Tables."""
        from great_tables import GT, loc, style
        from great_tables import html as raw

        t, first = self._numbers(), self._first()
        changed, letters = self._changed(), [c for c in t if c != "meaning"]
        rows = pd.DataFrame(
            {"row": [_letter(i, head=False) if self._in_rows else html.escape(_name(i)) for i in t.index]}
        )
        for n, c in enumerate(t):
            rows[f"c{n}"] = [html.escape(v) for v in t[c]]
        heads = {"row": raw(self._head(first))}
        heads |= {f"c{n}": raw("" if c == "meaning" else self._head(c)) for n, c in enumerate(t)}
        numbers = [f"c{n}" for n, c in enumerate(t) if c in letters and not _is_text(self._rows[c])]
        made = (
            GT(rows)
            .fmt(lambda x: x, columns=list(rows))
            .cols_label(cases=heads)
            .cols_align("left")
            .cols_align("right", columns=numbers)
            .tab_options(**OPTIONS)
            .opt_css(CSS)
        )
        if self.title:
            made = made.tab_header(title=raw(html.escape(capital(self.title))))
        for note, kind in ((self.text, "said"), (self._note, "small")):
            if note:
                made = made.tab_source_note(raw(f'<span class="{kind}">{html.escape(note)}</span>'))
        quiet = ["row"] if not self._in_rows and not _is_name(self._rows.index) else []
        quiet += [f"c{n}" for n, c in enumerate(t) if c in ("meaning", "start")]
        if quiet:
            made = made.tab_style(style.text(color=QUIET), loc.body(columns=quiet))
        if self._main in letters:
            here = f"c{list(t).index(self._main)}"
            made = made.tab_style([style.text(weight="600"), style.fill(TINT)], loc.body(columns=here))
        if any(changed):
            which = [n for n, c in enumerate(changed) if c]
            made = made.tab_style(style.fill(TINT), loc.body(rows=which))
            made = made.tab_style(
                style.text(weight="700", color=BLUE), loc.body(columns=f"c{list(t).index('now')}", rows=which)
            )
        return made

    def _head(self, name: str) -> str:
        """The name of a column, and below it what the letter means."""
        small = self._meaning.get(name, "")
        return _letter(name) + (f'<br><span class="small">{html.escape(small)}</span>' if small else "")

    def _repr_html_(self) -> str:
        return self.gt.as_raw_html()

    def page(self) -> str:
        """The table as a web page."""
        return f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{html.escape(self.title)}</title></head><body style="margin:12px">{self._repr_html_()}</body></html>'  # fmt: skip

    # The table in a printed book --------------------------------------------------------------------------

    def latex(self) -> str:
        """The table for LaTeX, with the package booktabs. It has no title, because the caption of the book holds it."""
        t, changed = self._numbers(), self._changed()
        words = {c for c in t if c == "meaning" or _is_text(self._rows[c])}
        head = [[_latex(self._first()), *("" if c == "meaning" else _latex(c) for c in t)]]
        if any(self._meaning.get(c) for c in (self._first(), *t)):
            head.append([_small(self._meaning.get(c, "")) for c in (self._first(), *t)])
        rows = []
        for (i, row), new in zip(t.iterrows(), changed):
            cells = [_latex(i, head=False) if self._in_rows else _safe(_name(i))]
            cells += [_safe(v) if c in words else _number(v) for c, v in row.items()]
            rows.append([_bold(c) for c in cells] if new else cells)
        long = max((len(v) for v in t["meaning"]), default=0) > 44 if self._in_rows else False
        columns = "l" + "".join(("p{7cm}" if long else "l") if c in words else "r" for c in t)
        head, rows = ([" & ".join(r) + r" \\" for r in part] for part in (head, rows))
        return "\n".join([
            rf"\begin{{tabular}}{{@{{}}{columns}@{{}}}}", r"\toprule", *head, r"\midrule", *rows, r"\bottomrule", r"\end{tabular}", ""
        ])  # fmt: skip

    def _repr_latex_(self) -> None:
        return None  # a notebook shows the table of the screen


class Data(pd.DataFrame):
    """A table of real data. It is a table of pandas that also has `.table()` and a `.plot()` of this library."""

    @property
    def _constructor(self):
        return Data

    def table(self, every: int | None = None) -> Table:
        """The rows as a table for people. A long table shows only its first 12 rows.

        every: every=1 shows all rows, and every=10 every tenth one. `.head(20).table(every=1)` shows the first 20.
        """
        if every is not None and (int(every) != every or every < 1):
            raise ValueError(f"every= needs a number of rows, such as every=10, not {every!r}.")
        t = self.reset_index() if self.index.name else self
        t = t.drop(columns=["code"]) if {"country", "code"} <= set(t) else t
        some = pd.DataFrame(t.head(ROWS) if every is None else t.iloc[:: int(every)])
        some.index = [""] * len(some)
        note = f"{'The first ' if every is None else ''}{len(some):,} of {len(t):,} rows." if len(some) < len(t) else ""
        source = f"Data: {self.attrs['source']}" if self.attrs.get("source") else ""
        return _Rows(
            self.attrs.get("title", ""),
            some,
            note=" ".join(x for x in (note, source) if x),
            meaning=self.attrs.get("columns"),
        )

    def plot(self, *columns: str):
        """The rows as an interactive graph: bars for countries, or lines over the years.

        pm.data("capital output").head(10).plot("capital_output")
        d = pm.data("growth")
        d[d.country.isin(["Japan", "Bolivia"])].plot("gdp_per_person")

        Point at a bar or a line to read its number.
        """
        from pymacro103.models.realdata import data_graph

        return data_graph(self, columns)

    def _repr_html_(self) -> str:
        return self.table()._repr_html_()


class _Rows(Table):
    """Rows of real data. The names of the columns stay as you type them in Python."""

    @property
    def gt(self):
        return super().gt.cols_hide("row")


def table(numbers: object, title: str = "", decimals: int | None = None) -> Table:
    """A table of your own numbers, in the look of the library.

    pm.table({"Islandia": 2, "Mainland": 5.7}, title="Output per person")
    pm.table({"year": [1, 2, 3], "output": [100, 103, 107]})
    pm.table({"gap": {1: -2, 2: 0.7}, "inflation": {1: 1, 2: 1.3}})

    numbers: names with one number each, names with a list each, names with a dictionary each, or a table of pandas
    decimals: how many places after the decimal point. Without it, the table chooses.
    """
    if hasattr(numbers, "table") and not isinstance(numbers, pd.DataFrame):
        return numbers.table()
    if isinstance(numbers, pd.Series):
        numbers = numbers.to_dict()
    if isinstance(numbers, dict) and numbers and all(isinstance(v, (dict, pd.Series)) for v in numbers.values()):
        numbers = pd.DataFrame({i: pd.Series(v) for i, v in numbers.items()})
        numbers.index = numbers.index.map(str)
    if (
        isinstance(numbers, dict)
        and numbers
        and not any(isinstance(v, (list, tuple, np.ndarray, pd.Series)) for v in numbers.values())
    ):
        numbers = pd.DataFrame({"value": list(numbers.values())}, index=pd.Index([str(i) for i in numbers]))
    try:
        rows = pd.DataFrame(numbers)
    except (ValueError, TypeError):
        raise ValueError('Write names and numbers, for example pm.table({"Islandia": 2, "Mainland": 5.7}).') from None
    if "year" in rows:
        rows = rows.set_index("year")
    elif isinstance(rows.index, pd.RangeIndex) and len(rows.columns):
        first = rows.columns[0]
        rows = rows.set_index(first)
        rows.index = rows.index.map(str) if _is_text(pd.Series(rows.index)) else rows.index
    if isinstance(rows.index, pd.DatetimeIndex):  # months are 2008-06, and days stay days
        rows.index = pd.Index(rows.index.strftime("%Y-%m" if (rows.index.day == 1).all() else "%Y-%m-%d"), name=rows.index.name)
    return Table(title, rows, decimals=decimals)


def data(name: str | None = None) -> Data:
    found = _data.data(name)
    made = Data(found)
    made.attrs = {"title": "Tables of real data"} | found.attrs
    return made


data.__doc__ = _data.data.__doc__


# Numbers and letters ------------------------------------------------------------------------------------------


def _some(t: pd.DataFrame, every: int | None) -> tuple[pd.DataFrame, str]:
    """All rows of a short table. Of many years, only some, with the first one and the last one."""
    if every is not None and (int(every) != every or every < 1):
        raise ValueError(f"every= needs a number of rows, such as every=10, not {every!r}.")
    unit = t.index.name if t.index.name in TIMES else None
    if every is None:
        if unit is None or len(t) <= ROWS + 1:
            return t, ""
        whole = IN_A_YEAR.get(unit, 1)
        every = next(s for s in ((1, *(whole * i for i in STEPS)) if whole > 1 else STEPS) if len(t) / s <= ROWS)
    if every == 1 or len(t) <= every:
        return t, ""
    try:
        count = [int(i) for i in t.index]
    except (ValueError, TypeError):  # months and quarters
        count = _calendar(t.index, IN_A_YEAR.get(unit)) or list(range(len(t)))
    here = [n for n, i in enumerate(count) if i % every == 0 or n in (0, len(t) - 1)]
    if len(here) > 2 and count[here[1]] - count[here[0]] < every / 2:  # 1995 and then 2000, but not 1999 and 2000
        here.pop(1) if len(here) > 3 else None
    ordinal = {2: "second", 5: "fifth", 10: "tenth", 20: "twentieth"}
    each = f"every {ordinal[every]} {unit or 'row'}" if every in ordinal else f"one {unit or 'row'} of {every}"
    if unit in IN_A_YEAR and every % IN_A_YEAR[unit] == 0:
        years = every // IN_A_YEAR[unit]
        each = f"one {unit} of {'each year' if years == 1 else f'every {ordinal[years]} year' if years in ordinal else f'{years} years'}, and the last {unit}"
    return t.iloc[here], f"The table shows {each}. With every=1, it shows all of them."


def _calendar(index: pd.Index, parts: int | None) -> list[int] | None:
    """The number of months or quarters since the first row, so that a missing month does not move the others: 2025-09 and 2025-11."""
    found = [re.fullmatch(r"(\d{4})(?:-| Q)(\d{1,2})", str(i)) for i in index]
    if parts is None or not all(found):
        return None
    count = [parts * int(i[1]) + int(i[2]) for i in found]
    return [i - count[0] for i in count]


def _is_text(column: pd.Series) -> bool:
    return not pd.api.types.is_numeric_dtype(column)


def _is_name(index: pd.Index) -> bool:
    return index.name not in TIMES and not pd.api.types.is_numeric_dtype(index)


def _aligned(values, decimals: int | None = None) -> list[str]:
    """Numbers below each other, with the same decimals: 1.00, 1.30, 1.61."""
    if str(getattr(values, "name", None)).endswith("year"):
        return [str(v) for v in values]
    values = list(values)
    if any(isinstance(v, str) for v in values):
        return [v if isinstance(v, str) else show(v) for v in values]
    numbers = [clean(v) for v in values if v == v]
    needed = max((len(show(v).partition(".")[2]) for v in numbers), default=0)
    largest = max((abs(v) for v in numbers), default=0)
    room = 2 if largest == 0 else max(0, min(6, 2 - int(np.floor(np.log10(largest)) if largest < 1 else 0)))
    if largest >= HUGE:
        return ["" if v != v else show(v) for v in values]
    if largest >= 1000:  # no decimals, unless a small number of the same column needs them: 1.36 above 3,351.20
        smallest = min(abs(v) for v in numbers if v)
        room = max(0, min(2, 2 - int(np.floor(np.log10(smallest)))))
    places = min(needed, room) if decimals is None else decimals
    return ["" if v != v else f"{_round(v, places):,}".replace("-", "−") for v in values]


def _round(value: float, places: int) -> Decimal:
    """The same rounding as in every sentence and graph: 1.125 becomes 1.13."""
    found = Decimal(repr(clean(value))).quantize(Decimal(1).scaleb(-places), ROUND_HALF_UP)
    return found if found else abs(found)


def _name(i: object) -> str:
    """The name of a row: a year, a value, or a country."""
    if isinstance(i, pd.Timestamp):
        return f"{i:%Y-%m-%d}"
    return i if isinstance(i, str) else show(i).replace(",", "").replace("-", "−")


LETTER = re.compile(r"(Δ?)([A-Za-zα-ωℓ]|[A-Z]{2})(?:_?(\d+)|_(\w+))?(\*?)")  # k, Δk, k*, KY*, g_k, r_bar, Y_tilde, and y_today
SMALL = re.compile(r"([A-Za-z]{2,})_([A-Za-z]|[A-Z]\w*)(\*?)")  # apples_n and share_TFP
MARKS = {"bar": "\u0304", "tilde": "\u0303"}


def _letter(name: str, head: bool = True) -> str:
    """Δk becomes Δ and an italic k, as in a book, and y_today gets a small word. A word stays as it is."""

    def one(word: str) -> str:
        if word.endswith("_dot"):  # the change over time: a letter with a dot
            return f'<span class="letter"><i>{word[:-4]}\u0307</i></span>'
        if found := SMALL.fullmatch(word):
            return f'<span class="letter">{found[1]}<sub>{found[2]}</sub>{found[3]}</span>'
        found = LETTER.fullmatch(word)
        if not found or word in ("a",) and " " in name:
            return html.escape(word)
        change, letter, digit, small, star = found.groups()
        letter += MARKS.get(small, "")
        small = digit or ("" if small in MARKS else small)
        return f'<span class="letter">{change}<i>{letter}</i>{f"<sub>{small}</sub>" if small else ""}{star}</span>'

    return one(name) if _is_letter(name) else " ".join(one(w) for w in capital_word(name, head).split(" "))


def _is_letter(word: str) -> bool:
    return bool(LETTER.fullmatch(word) or SMALL.fullmatch(word))


def capital_word(name: str, head: bool = True) -> str:
    """The name of a column starts with a capital letter. In a row, a name looks as students type it: half_life."""
    if any(_is_letter(w) for w in name.split(" ")):  # change of π
        return capital(name) if head and not _is_letter(name.split(" ")[0]) else name
    return capital(column_words(name)) if head else name


def column_words(name: str) -> str:
    """The name of a column as words: GDP per person"""
    return " ".join("GDP" if w == "gdp" else w for w in name.replace("_", " ").split(" "))


def _latex(name: str, head: bool = True) -> str:
    def one(word: str) -> str:
        if word.endswith("_dot"):
            return rf"$\dot{{{word[:-4]}}}$"
        if found := SMALL.fullmatch(word):
            return rf"$\mathrm{{{found[1]}}}_{{\mathrm{{{found[2]}}}}}{'^*' if found[3] else ''}$"
        found = LETTER.fullmatch(word)
        if not found or word in ("a",) and " " in name:
            return _safe(word)
        change, letter, digit, small, star = found.groups()
        change = r"\Delta " if change else ""
        letter = rf"\mathit{{{letter}}}" if len(letter) > 1 else "\\" + LATIN[letter] if letter in LATIN else letter
        if small in MARKS:
            letter, small = rf"\{small}{{{letter}}}", ""
        small = digit or small or ""
        small = f"_{{{small}}}" if len(small) == 1 or small.isdigit() else rf"_{{\mathrm{{{small}}}}}" if small else ""
        return f"${change}{letter}{small}{'^*' if star else ''}$"

    if _is_letter(name):
        return one(name)
    return " ".join(one(w) for w in capital_word(name, head).split(" "))


SIGNS = {"−": "$-$", "×": r"$\times$", "Δ": r"$\Delta$", "≥": r"$\geq$", "≤": r"$\leq$", "∞": r"$\infty$", "Ỹ": r"$\tilde{Y}$"} | {
    letter: rf"$\{word}$" for letter, word in LATIN.items()
}


def _safe(text: str) -> str:
    """Words for LaTeX. A Greek letter inside a sentence needs its command, because the usual LaTeX does not know the sign."""
    return "".join(SIGNS.get(c, c) for c in re.sub(r"([%$#&_{}])", r"\\\1", text))


def _small(text: str, wide: int = 15) -> str:
    """The meaning of a letter below its column, in short lines, so that six columns fit on a page."""
    lines = [r"\footnotesize " + _safe(x) for x in textwrap.wrap(text, wide)]
    return r"\begin{tabular}[t]{@{}r@{}}" + r" \\ ".join(lines) + r"\end{tabular}" if lines else ""


def _bold(cell: str) -> str:
    """Print can be gray, so a row that changed is bold."""
    if not cell:
        return ""
    return rf"{{\boldmath\textbf{{{cell}}}}}"


def _number(text: str) -> str:
    if "∞" in text or "×" in text:
        front, _, size = text.replace("−", "-").replace("∞", r"\infty").partition(" × 10^")
        return f"${front} \\times 10^{{{size}}}$" if size else f"${front}$"
    return f"${text.replace('−', '-').replace(',', '{,}')}$" if text.startswith("−") else text


# The look ---------------------------------------------------------------------------------------------------

OPTIONS = {
    "table_font_names": [x.strip() for x in FONT.split(",")],
    "table_font_size": "15px",
    "table_font_color": INK,
    "table_background_color": "white",
    "table_margin_left": "0",
    "table_margin_right": "auto",
    "table_border_top_style": "none",
    "table_border_bottom_style": "none",
    "heading_align": "left",
    "heading_title_font_size": "18px",
    "heading_title_font_weight": "bold",
    "heading_border_bottom_style": "solid",
    "heading_border_bottom_width": "2px",
    "heading_border_bottom_color": RULE,
    "column_labels_border_top_style": "solid",
    "column_labels_border_top_width": "2px",
    "column_labels_border_top_color": RULE,
    "column_labels_border_bottom_style": "solid",
    "column_labels_border_bottom_width": "1px",
    "column_labels_border_bottom_color": RULE,
    "column_labels_font_weight": "bold",
    "table_body_border_top_style": "none",
    "table_body_border_bottom_style": "solid",
    "table_body_border_bottom_width": "2px",
    "table_body_border_bottom_color": RULE,
    "table_body_hlines_color": LINE,
    "data_row_padding": "7px",
    "data_row_padding_horizontal": "12px",
    "column_labels_padding_horizontal": "12px",
    "source_notes_font_size": "15px",
    "source_notes_padding": "6px",
    "source_notes_padding_horizontal": "12px",
    "heading_padding_horizontal": "12px",
    "quarto_disable_processing": True,
}
CSS = """
.gt_table { max-width: 100%; }
.gt_col_heading { vertical-align: bottom !important; }
.gt_row { font-variant-numeric: tabular-nums; vertical-align: top !important; }
.letter { white-space: nowrap; }
.gt_row:first-child { white-space: nowrap; }
.small { font-weight: normal; font-size: 12.5px; line-height: 1.25; color: #595959; max-width: 9.5em; }
th .small { display: inline-block; }
.gt_title { font-weight: 700 !important; padding-top: 10px !important; }
.gt_sourcenote { max-width: 34em; line-height: 1.45; }
"""


def write(table: Table, file: Path) -> Path:
    """Save a table as LaTeX for a book, or as a web page."""
    if file.suffix not in (".tex", ".html"):
        raise ValueError(
            f"Save a table as .tex for a printed book, or as .html, not as {file.suffix or 'a name without an ending'}."
        )
    file.write_text(table.latex() if file.suffix == ".tex" else table.page(), encoding="utf-8")
    return file
