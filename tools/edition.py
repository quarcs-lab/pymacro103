"""The version of the library that every notebook installs.

The notebooks do not follow the newest version, so that a graph shows the same numbers next year. To move them to another
version: commit and push the library, write the full name of that commit here, and run
tools/build_notebook.py.
"""

import subprocess
from pathlib import Path

VERSION = "0.2.0"
COMMIT = "1e0064b781532c7b8863bf6ae8dde8b5e46d2f73"  # the full name of the commit with this version: it cannot change, but a tag can

HOME = "git+https://github.com/quarcs-lab/pymacro103@"
SOURCE = HOME + COMMIT
ROOT = Path(__file__).resolve().parents[1]


def git(*words: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *words], cwd=ROOT, capture_output=True, text=True)


def check() -> None:
    """Stops when the commit does not hold this version, or when the library has changed since then."""
    found = git("show", f"{COMMIT}:pyproject.toml")
    if found.returncode:
        raise SystemExit(f"This folder does not know the commit {COMMIT}. Run git fetch, and write its full name.")
    if f'\nversion = "{VERSION}"\n' not in found.stdout:
        raise SystemExit(f"The commit {COMMIT} does not have version {VERSION}. Correct tools/edition.py.")


def changed() -> list[str]:
    """The files of the library that differ from the commit that the notebooks load."""
    return git("diff", "--name-only", COMMIT, "--", "src").stdout.split()
