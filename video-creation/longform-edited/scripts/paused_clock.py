"""paused_clock.py: the clock of the paused spine: where a second of Mike's recording is heard once the pauses are baked in,
and which cards, beats and clips those pauses are. A listening copy of the music has the same clock with nothing in it."""
from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass, field
from typing import Any, NamedTuple

NEAR = 0.35                          # how far off a card or a beat a time may be and still mean it, in seconds


class Pause(NamedTuple):
    """One pause that is baked into the spine, at a source second."""
    at: float
    dur: float
    card: bool                       # a title card
    clip: bool                       # somebody else's clip, with its own voice


class Insert(NamedTuple):
    """The paused-time window of one CLIP INSERT."""
    start: float
    end: float
    at: float
    dur: float
    clip: bool


def _near(times: Iterable[float], t: float) -> float | None:
    return next((x for x in times if abs(x - t) < NEAR), None)


@dataclass(frozen=True)
class PausedClock:
    """Source seconds in, paused seconds out. `card_pause` is a title card's length."""
    card_pause: float = 1.0
    pauses: tuple[Pause, ...] = ()
    beats: dict[float, float] = field(default_factory=dict[float, float])     # a beat's source second -> its length

    @property
    def cards(self) -> list[float]:
        return [p.at for p in self.pauses if p.card]

    def sh(self, t: float) -> float:
        return t + sum(p.dur for p in self.pauses if p.at <= t + 1e-6)

    def card_start(self, t: float) -> float:
        """Paused-spine time where the card at source t begins."""
        return self.sh(t) - self.card_pause

    def pause_start(self, at: float) -> float:
        """The first frame of the pause at source `at`: only the pauses before it count."""
        return at + sum(p.dur for p in self.pauses if p.at < at - 1e-6)

    def card_near(self, t: float) -> float | None:
        return _near(self.cards, t)

    def beat_near(self, t: float) -> float | None:
        return _near(self.beats, t)

    def beat_or_card_near(self, t: float) -> float | None:
        # a card pause is a pause too (bullish-on-kaspa 2026-11-05: the text wall's sounds sit inside its card pause)
        return _near([*self.beats, *self.cards], t)

    def inserts(self) -> list[Insert]:
        """The paused-time window of every CLIP INSERT, in play order. An insert begins after every pause at an earlier source time
        AND after every pause listed before it at its OWN source time (several clips spliced back to back at one point play in list
        order)."""
        out: list[Insert] = []
        for i, (at, dur, is_card, is_clip) in enumerate(self.pauses):
            if is_card or round(at, 3) in self.beats:
                continue
            ps = at + sum(p.dur for j, p in enumerate(self.pauses) if p.at < at - 1e-6 or (abs(p.at - at) <= 1e-6 and j < i))
            out.append(Insert(ps, ps + dur, at, dur, is_clip))
        return out

    def clip_windows(self) -> list[tuple[float, float]]:
        # one window per clip insert, tiled when several share a splice point (the same windows the bed duck is built from)
        return [(round(i.start, 3), round(i.end, 3)) for i in self.inserts() if i.clip]


def clock_of(sidecar: dict[str, Any]) -> PausedClock:
    """The clock a paused sidecar (spine/<scope>.<x>.paused.json) describes."""
    card_pause = float(sidecar.get("pause_s") or 1.0)
    rows: list[dict[str, Any]] = sidecar.get("pauses") or []
    # every baked pause: title cards (dur = pause_s, a bed breathes at them) AND clip inserts (their own dur, e.g. a 10 s
    # spliced clip whose audio sits in the VO track; no card breath, the plan's automation ducks the bed). 2026-10-08.
    pauses = tuple(Pause(float(p["at"]), float(p.get("dur") or card_pause), bool(p.get("card")), bool(p.get("clip"))) for p in rows)
    # BEAT pauses (a braam between sentences, Mike 2026-10-17): silence in the VO for the braam, the bed plays on, no duck
    beats = {round(float(p["at"]), 3): float(p["dur"]) for p in rows if p.get("beat")}
    return PausedClock(card_pause, pauses, beats)
