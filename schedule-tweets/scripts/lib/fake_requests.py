"""fake_requests.py: everything a poster gets from the `requests` library, as stand-ins."""
from __future__ import annotations

from dataclasses import dataclass, field
from functools import partial
from types import ModuleType
from typing import Any, NoReturn

from fake_scenario import Scenario


@dataclass(frozen=True)
class HttpResponse:
    """What requests.get, post and put give back."""
    status_code: int = 200
    text: str = ""
    data: Any = None
    headers: dict[str, str] = field(default_factory=dict[str, str])

    def json(self) -> Any:
        return self.data


def requests_modules(scenario: Scenario) -> dict[str, ModuleType]:
    """`requests`. It is no package, so nothing else of the real one can be imported either."""
    def missing(name: str) -> NoReturn:
        """Python asks a module for a name it doesn't have here. A plain AttributeError would be swallowed."""
        if name.startswith("__"):
            raise AttributeError(name)
        scenario.refuse(f"the stand-in has no such call: requests.{name}")
    fakes = {"requests": ModuleType("requests")}
    vars(fakes["requests"]).update({name: partial(scenario.question, f"requests.{name}")
                                    for name in ("get", "post", "put", "head")}, __getattr__=missing)
    return fakes
