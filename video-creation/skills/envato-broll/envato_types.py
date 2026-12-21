"""envato_types.py: the shapes the envato-broll scripts build (order D1-8, ticket T7, 2026-12-21).

Types only: importing this module runs nothing but definitions. download_envato.py imports it; it runs as a script
from this folder, so this folder is first on sys.path and the import finds this file.
"""
from typing import TypedDict


class DownloadState(TypedDict):
    """What download_envato.py's browser callbacks record while the Download click plays out."""
    url: str | None   # the signed file URL, from the first download event
    name: str | None  # that download's suggested file name, set together with url
    gone: bool        # the browser context closed (Chrome crashed or was closed)
