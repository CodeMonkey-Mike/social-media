"""The short's extra sounds: a whoosh on each real seam, and the longform's hits taken over from assets/short/hits.json."""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mix_short as M  # noqa: E402

SPANS = [{"out_start": 0.0}, {"out_start": 6.9}, {"out_start": 9.0, "silent": True}, {"out_start": 9.4}]


def test_every_seam_gets_a_whoosh_but_not_a_held_picture(monkeypatch: pytest.MonkeyPatch, tmp_path: Path):
    (tmp_path / "w.wav").write_bytes(b"")
    monkeypatch.setattr(M, "WHOOSH", tmp_path / "w.wav")
    assert [round(w["at"], 2) for w in M.seam_whooshes(SPANS, -14.0)] == [6.82, 9.32]


def test_the_layers_take_their_own_input_numbers_gain_and_window():
    inputs, chains, labels = M.sound_layers([{"file": "a.wav", "at": 15.47, "gain_db": -20}, {"file": "b.wav", "at": -1, "gain_db": 0, "play_s": 0.75}], 7)
    assert inputs == ["-i", "a.wav", "-i", "b.wav"] and labels == ["[w7]", "[w8]"]
    assert chains[0] == "[7:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=0.1000,adelay=15470|15470[w7]"
    assert chains[1].startswith("[8:a]atrim=end=0.750,") and "adelay=0|0" in chains[1]


def test_hits_come_from_the_project_and_no_sfx_drops_them(monkeypatch: pytest.MonkeyPatch, tmp_path: Path):
    monkeypatch.setattr(M, "REPO", tmp_path)
    (tmp_path / "boom.wav").write_bytes(b"")
    short = tmp_path / "p" / "assets" / "short"
    short.mkdir(parents=True)
    assert M.extra_hits(tmp_path / "p", {}) == []
    (short / "hits.json").write_text(json.dumps([{"file": "boom.wav", "at": 15.5, "gain_db": -8}]), encoding="utf-8")
    assert [h["file"] for h in M.extra_hits(tmp_path / "p", {})] == [tmp_path / "boom.wav"]
    assert M.extra_hits(tmp_path / "p", {"no_sfx": True}) == []


def test_a_hit_that_is_not_on_disk_stops_the_mix(monkeypatch: pytest.MonkeyPatch, tmp_path: Path):
    monkeypatch.setattr(M, "REPO", tmp_path)
    (tmp_path / "assets" / "short").mkdir(parents=True)
    (tmp_path / "assets" / "short" / "hits.json").write_text(json.dumps([{"file": "gone.wav", "at": 1, "gain_db": 0}]), encoding="utf-8")
    with pytest.raises(SystemExit, match="gone.wav"):
        M.extra_hits(tmp_path, {})
