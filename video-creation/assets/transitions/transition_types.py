"""transition_types.py: the shapes the transition library's Python builders read and write (order D1-8, ticket T6,
2026-12-21).

Types only: importing this module runs nothing but definitions. _build-scary-rows.py, _build-bearmarkets-rows.py and
_gen_galleries.py import it for real; each is run as a script from this folder, so this folder is first on sys.path
when it loads. A row of library.json as json.loads gives it is parsed JSON, so it stays Any (ParsedRow); a row a
builder makes itself is a BuiltRow, the shape the builders write (CLAUDE.md, "LIBRARY SCHEMA").
"""
from collections.abc import Callable
from pathlib import Path
from typing import Any, NoReturn, NotRequired, Protocol, TypedDict

ParsedRow = dict[str, Any]  # a row of library.json as json.loads gives it (parsed JSON)
Galleries = dict[str, dict[str, list[ParsedRow]]]  # category -> variant -> rows, in the order the pages list them
Luma = tuple[float, float, float, float, float]  # one plate frame's (YMIN, YLOW, YAVG, YHIGH, YMAX), signalstats
Corners = dict[str, list[list[float]]]  # ul / ur / ll / lr -> its keys, [t, x, y] each, x and y in frame fractions
Die = Callable[[str], NoReturn]  # a builder's stop: it prints the message and ends the script


class RunCommand(Protocol):
    """A builder's run: starts a program and returns what it said, as bytes when `binary`, else as text."""
    def __call__(self, cmd: list[str], binary: bool = False) -> str | bytes: ...


class RunText(TypedDict, total=False):
    """subprocess.run's text-mode keywords, as _build-bearmarkets-rows.py's run() passes them (none in binary mode).
    Typed as run itself takes them, so the call is run's general form: its output is str in text mode, bytes in
    binary mode, decided at run time."""
    text: bool | None
    encoding: str | None
    errors: str | None


class Keyframe(TypedDict):
    """One key of a MirrorZoomPunch curve: time, value, and the AE speed / influence on each side when it has them."""
    t: float
    v: float
    iv: NotRequired[float]
    ii: NotRequired[float]
    ov: NotRequired[float]
    oi: NotRequired[float]


class PunchParams(TypedDict):
    """params of the MirrorZoomPunch row (zoom-mirror-punch-in): the Finzar preset's keyframes."""
    cut: float
    innerScale: float
    scale: list[Keyframe]
    skew: list[Keyframe]
    skewAxis: int
    posY: list[Keyframe]
    shutter: int
    shutterPhase: int
    samples: int


class ShakeTrackParams(TypedDict):
    """params of a MotionShake row that runs a whole Corner Pin master (the -long rows)."""
    mode: str
    track: str
    trackStart: int
    trackSeconds: float
    lensK: float


class AlphaPlateParams(TypedDict):
    """params of the AlphaPlate row (scary-pumpkin-fire)."""
    plate: str
    plateFps: int
    cut: float
    fadeIn: float
    fadeOut: float
    opacity: float
    scale: float
    offsetX: int
    offsetY: int


class StingerParams(TypedDict):
    """params of a StingerPlate row (scary-1..15, scary-6-normal75). visible = [first, last] plate frame with content;
    normal75 copies scary-6's with .get, so it is None when that row has none."""
    plate: str
    plateFps: int
    cut: float
    blend: str
    opacity: NotRequired[float]
    visible: list[int] | None


class RowMeta(TypedDict):
    """A row's meta block, what a picker scans to choose a transition."""
    aspectRatios: list[str]
    resolution: str
    family: str
    engineFile: str
    description: str
    energy: str
    durationSeconds: float
    hasSound: bool
    fidelity: str
    tags: list[str]
    useWhen: str


class BuiltRow(TypedDict):
    """A library.json row a builder makes (merged into the file by id)."""
    id: str
    category: str
    variant: str
    intensity: str
    label: str
    engine: str
    kind: str
    fidelity: str
    durationSeconds: float
    params: PunchParams | ShakeTrackParams | AlphaPlateParams | StingerParams
    sfx: str | None
    demoSameScene: NotRequired[bool]
    used_in: list[str]
    meta: RowMeta


class ShakeMeasure(TypedDict):
    """measure_shake's result for one 60 s master. edge_t is None only when no key gave a margin under 1e9 px."""
    n: str
    keys: int
    dur: float
    lensK: float
    kb: float
    tx: float
    ty: float
    rot: float
    scale: float
    edge_margin: float
    edge_t: float | None


class ShakeMotion(TypedDict):
    """How far one 60 s master moves the picture: side to side and up and down in px, roll in degrees, and its mean scale."""
    tx: float
    ty: float
    rot: float
    scale: float


class PumpkinMeasure(TypedDict):
    """measure_pumpkin's result for the pumpkin fire plate. first90 is None when no frame reaches 90 % opaque."""
    frames: int
    mb: float
    win: int
    swap: int
    cut: float
    cov: list[float]
    cov_swap: float
    cov_19: float
    cov_0: float
    first90: int | None
    cov_max: float
    alpha_min: int
    alpha_max: int
    flash_vs_cut_s: float
    start_vs_cut_s: float
    md5: str


class ScaryMeasure(TypedDict):
    """_build-scary-rows.py measure's result for one stinger plate."""
    n: int
    frames: int
    dur: float
    sfx_dur: float
    stats: list[Luma]
    white_runs: list[tuple[int, int]]
    longest: tuple[int, int]
    win: int
    swap: int
    swap_plate: int
    full_swap: bool
    cut: float
    visible: list[int]
    flash_s: float
    flash_vs_cut_s: float


class GalleryCounts(TypedDict):
    """_gen_galleries.py build's result: what it wrote, for the closing line."""
    categories: int
    leaves: int
    clips: int
    browse: Path
