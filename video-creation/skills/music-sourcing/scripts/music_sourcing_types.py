"""music_sourcing_types.py: the shapes the music-sourcing scripts build (order D1-8, ticket T5, 2026-12-21).

Types only: importing this module runs nothing but definitions. soundstripe.py, _license_capture.py,
download_ss_sfx.py, analyze-music.py and music_segments.py import it for real; each is run as a script from this
folder or imported by one that is (music_segments.py, the soundstripe.py helpers), so this folder is first on
sys.path when it loads.
A value read from an API answer or a JSON file is typed Any: it has no known type until the code looks at it.
"""
from pathlib import Path
from typing import Any, NotRequired, Protocol, TypedDict


class CacheFn(Protocol):
    """cache_dir and cache_path of ../../cache_path.py: (tool, *parts) -> a Path under video-creation/cache/<tool>/.
    soundstripe.py imports them from that folder, which the type checker can't follow (each skill folder is its own
    environment), so soundstripe.py declares the two names with this type, the signature both have there."""

    def __call__(self, tool: str, *parts: str) -> Path: ...


class DownloadState(TypedDict):
    """What soundstripe.py's `download` sniffs off the browser's traffic while it runs."""
    license: str | None  # the Content-ID code, once an answer carries it
    token: str | None    # the x-soundstripe-auth-token header, from the first API request that has it
    posts: int           # the download / license POSTs seen


class LibraryEntry(TypedDict):
    """One track soundstripe.py's `download` upserts into ../library.json."""
    objectID: str
    title: str | None
    file: str
    license_code: str | None
    source: str
    downloaded_at: str
    meta: dict[str, Any] | None  # hit_to_record's record of the track, or None when Algolia didn't answer


class CaptureEvent(TypedDict):
    """One watched API request _license_capture.py records, and the answer it got once it comes back."""
    t: str
    method: str
    url: str
    headers: dict[str, str]
    postData: str | None
    resourceType: str
    _status: NotRequired[int]
    _response: NotRequired[str | None]


class LicenseCapture(TypedDict):
    """The license code _license_capture.py found and the request that produced it."""
    code: Any  # from the content_id_licenses answer
    request: CaptureEvent | None


class Capture(TypedDict):
    """Everything _license_capture.py writes to recon/license-capture.json."""
    started: str
    bearer: str | None
    events: list[CaptureEvent]
    license: LicenseCapture | None
    captured_at: NotRequired[str]
    ended: NotRequired[str]


class SfxApi(TypedDict):
    """The /app/sound_effects answer download_ss_sfx.py keeps for the sound effect it downloads."""
    data: Any      # the sound effect's JSON:API resource
    included: Any  # the answer's `included` list, or None


class SfxState(TypedDict):
    """What download_ss_sfx.py sniffs off the browser's traffic while it runs."""
    api: SfxApi | None


class Segment(TypedDict):
    """One run of analyze-music.py's envelope: its span in seconds, its level and its kind."""
    t: list[int]
    level: str
    kind: str


class FileAnalysis(TypedDict):
    """analyze-music.py's `analysis` block for one audio file."""
    duration_sec: int
    mean_db: float
    max_db: float
    aggression: int
    env: str
    env_win_sec: int
    segments: list[Segment]
    opening: str
    ending: str


class Section(TypedDict):
    """One section cut in the `sections` analyze-music.py writes for a track."""
    file: str
    mix: str | None
    role: str | None
    len_sec: int
    analysis: FileAnalysis
