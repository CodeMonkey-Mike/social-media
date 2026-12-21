"""usage_ledger_types.py: the shapes usage_ledger.py reads and writes (order D1-8, ticket T5, 2026-12-21).

Types only: importing this module runs nothing but definitions. usage_ledger.py imports it for real; it is run as a
script from this folder, so this folder is first on sys.path when it loads. The ledger's keys are documented in
usage-ledger.md; the catalogs' rows and the plan files are parsed JSON the code only reads, so they stay Any.
"""
from collections import defaultdict
from typing import Any, NotRequired, TypedDict

CatalogTrack = dict[str, Any]  # one track of assets/music/library.json (parsed JSON)
TransLib = dict[str, dict[str, Any]]  # assets/transitions/library.json's rows by id (parsed JSON)
Waivers = dict[str, str]  # a plan's "usage_waivers": {track id | card name | CATEGORY/Variant: "who, when, why"}
MusicUses = defaultdict[str, list[tuple[str, str, list[str]]]]  # track id -> [(date, project, pools)], newest last
KeyUses = defaultdict[str, list[tuple[str, str]]]  # look (or light-leak id) -> [(date, project)], newest last


class MusicAgg(TypedDict):
    """One track while music_of gathers a MUSIC-PLAN's beds: its pools as a set, its chapters in order."""
    id: str
    pools: set[str]
    chapters: list[str]


class MusicRow(TypedDict):
    """One track a video used: a ledger entry's "music" row."""
    id: str
    pools: list[str]
    chapters: list[str]


class TransRow(TypedDict):
    """One transition a video used, with how many times: a ledger entry's "transitions" row."""
    slot: str
    id: str
    key: str
    count: int


class VideoEntry(TypedDict):
    """One video in the ledger, as `record` writes it."""
    project: str
    track: str
    date: str
    source: str
    transitions_from: str | None
    music: list[MusicRow]
    transitions: list[TransRow]


Ledger = TypedDict("Ledger", {"$doc": str, "videos": list[VideoEntry]})  # assets/usage-ledger.json


class Candidate(TypedDict):
    """One catalog track `report` offers for a music pool."""
    id: str
    status: str
    times_used: int
    last_used: str | None
    last_project: str | None
    legacy_use: str | None  # the first note of the catalog's frozen `used_in` list
    aggression: int | None
    bpm: int | None
    duration_sec: int | None
    opening: str | None
    ending: str | None
    mood: list[str]
    has_license_code: bool


class MusicPool(TypedDict):
    """`report`'s view of one music pool."""
    catalog_role: str
    previous_video: list[str]
    counts: dict[str, int]
    candidates: list[Candidate]


class MusicReport(TypedDict):
    """`report`'s music section."""
    previous_video: str | None
    previous_date: str | None
    blocked_tracks: list[str]
    recent_tracks: list[str]
    pools: dict[str, MusicPool]


class TransOption(TypedDict):
    """One look (or card move, or light-leak id) `report` offers for a transition slot."""
    key: str
    status: str
    times_used: int
    last_used: str | None
    last_project: str | None
    library_ids: int


class TransSlot(TypedDict):
    """`report`'s view of one transition slot."""
    gated: bool
    previous_video: list[str]
    options: list[TransOption]


class Coverage(TypedDict):
    """How much of one transitions-library category the videos on record have used."""
    rows: int
    rows_used: int
    looks: int
    looks_used: int


class TransReport(TypedDict):
    """`report`'s transitions section."""
    previous_video: str | None
    slots: dict[str, TransSlot]
    constant_house_style: list[str]
    library_coverage: dict[str, Coverage]


class Report(TypedDict):
    """`report`'s whole answer (what --json prints): music and transitions are there when --what asks for them."""
    ledger: str
    track: str
    videos_on_record: list[str]
    music: NotRequired[MusicReport]
    transitions: NotRequired[TransReport]
