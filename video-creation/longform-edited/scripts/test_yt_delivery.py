"""Tests for yt_delivery.py's channel keywords (Mike, 2026-12-14, cost-alert-system: "make a habit of a keyword of the
channel name, plus maybe a single keyword or perhaps two").

Each rule is seen once passing and once failing; the last tests run the real script on a throwaway project.
Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/scripts/test_yt_delivery.py"""
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
import yt_delivery as Y  # noqa: E402

SCRIPT = Path(__file__).resolve().parent / "yt_delivery.py"
NAME = "AI Engineering Simplified"
GOOD = ["ai engineering simplified", "ai engineering simplified langgraph", "ai engineering simplified finops"]


def test_the_name_and_two_drill_downs_pass() -> None:
    assert Y.channel_kw_fails(NAME, GOOD) == []


def test_the_name_and_one_drill_down_pass() -> None:
    assert Y.channel_kw_fails(NAME, GOOD[:2]) == []


def test_the_name_alone_is_not_enough() -> None:
    assert any("1 or 2 drill-down" in f for f in Y.channel_kw_fails(NAME, GOOD[:1]))


def test_three_drill_downs_are_too_many() -> None:
    assert any("1 or 2 drill-down" in f for f in Y.channel_kw_fails(NAME, GOOD + ["ai engineering simplified aws"]))


def test_the_name_must_come_first() -> None:
    assert any("start with the channel's name" in f for f in Y.channel_kw_fails(NAME, [GOOD[1], GOOD[0]]))


def test_a_drill_down_must_carry_the_name() -> None:
    assert any("name + a topic word" in f for f in Y.channel_kw_fails(NAME, [GOOD[0], "langgraph finops"]))


def test_no_channel_fails() -> None:
    assert any("no channel" in f for f in Y.channel_kw_fails("", GOOD))


def test_the_channel_comes_from_the_json_first(tmp_path: Path) -> None:
    (tmp_path / "SCRIPT.md").write_text("| channel | CryptoRich |\n", encoding="utf-8")
    assert Y.channel_of(tmp_path, {"channel": NAME}) == NAME


def test_the_channel_falls_back_to_the_script_header(tmp_path: Path) -> None:
    (tmp_path / "SCRIPT.md").write_text("| Setting | Value |\n|---|---|\n| channel | AI Engineering Simplified |\n",
                                        encoding="utf-8")
    assert Y.channel_of(tmp_path, {}) == NAME


def project(tmp_path: Path, **over: Any) -> Path:
    d: dict[str, Any] = {"title": "Using LangGraph for Budget Alerts in a FinOps Team",
         "description": ["A budget alert can say an account blew its budget, but not why.", "I walk through 4 layers."],
         "hashtags": ["#LangGraph", "#FinOps"], "channel": NAME, "channel_keywords": GOOD,
         "keywords": ["langgraph", "finops", "cloud cost alerts", "aws budgets", "langgraph agents", "ai agents for finops",
                      "cloud cost management", "human in the loop ai", "langgraph interrupt", "ai system design"],
         "misspellings": ["lang graph", "langraph", "fin ops"]}
    d.update(over)
    (tmp_path / "yt-delivery.json").write_text(json.dumps(d), encoding="utf-8")
    return tmp_path


def run(p: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, str(SCRIPT), str(p)], capture_output=True, text=True, encoding="utf-8")


def test_the_tags_field_leads_with_the_channel_keywords(tmp_path: Path) -> None:
    r = run(project(tmp_path))
    assert r.returncode == 0, r.stdout
    tags = r.stdout.split("tag characters)\n", 1)[1].splitlines()[0]
    assert tags.startswith("ai engineering simplified, ai engineering simplified langgraph, ai engineering simplified finops, langgraph")
    assert "channel_keywords=3 keywords=10" in r.stdout


def test_a_block_without_channel_keywords_fails(tmp_path: Path) -> None:
    r = run(project(tmp_path, channel_keywords=[]))
    assert r.returncode == 1
    assert "YT-DELIVERY FAIL" in r.stdout
