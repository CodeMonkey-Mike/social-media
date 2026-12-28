"""fake_imports.py: makes every import of a script under test a new one, with made-up libraries in place of the real ones.
"""
from __future__ import annotations

import os
import sys
from collections.abc import Container, Generator, Mapping
from contextlib import contextmanager
from pathlib import Path
from types import ModuleType

from fake_patch import in_place, must_be_ours


def of_this_test(name: str, module: ModuleType, scripts: Path, made_up: Container[str]) -> bool:
    """A module that must not be another test's: a made-up one, and a posting script or a helper of one, which holds the
    stand-ins of the test it was imported in."""
    file = os.path.normcase(getattr(module, "__file__", None) or "")
    return name.partition(".")[0] in made_up or (
        file.startswith(os.path.normcase(scripts)) and not name.startswith(("test_", "fake_")))


@contextmanager
def imported_anew(scripts: Path, made_up: Mapping[str, ModuleType]) -> Generator[None]:
    """For the length of a `with`: a script in the folder `scripts` can be imported by its name."""
    before = dict(sys.modules)

    def forget() -> None:
        for name in [name for name, module in sys.modules.items() if of_this_test(name, module, scripts, made_up)]:
            del sys.modules[name]
    with in_place((sys, "path", [str(scripts), *sys.path]), (sys, "dont_write_bytecode", True)):
        forget()
        sys.modules.update(made_up)
        try:
            yield
            for name, module in made_up.items():
                must_be_ours(f"sys.modules[{name!r}]", sys.modules.get(name), module)
        finally:
            forget()
            sys.modules.update(before)
