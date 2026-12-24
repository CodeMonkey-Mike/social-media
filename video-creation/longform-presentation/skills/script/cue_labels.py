"""cue_labels.py: how a time and a card are written in the messages and the report (a part of cue_script.py; script.md, step 6)."""


def mmss(t: float) -> str:
    return f"{int(t // 60)}:{t % 60:05.2f}"


def card_label(card: str | None, state: str | None) -> str:
    """price, or price.low for a card in one of its states."""
    return f"{card}" + (f".{state}" if state else "")
