"""broll_budget.py: how many Envato clips and ChatGPT images a video may use, by its length or by Mike's own number."""
import math
from typing import NamedTuple, Optional

# B-roll / image budgets scale with RUNTIME (Mike, 2026-10-07: "a default of 5 for a 5-minute video, much more for a
# 20-minute one"). Rates calibrated on golden-kitty (7:50, approved with 30 Envato + 15 ChatGPT, about 3.8 + 1.9 a
# minute, after Mike tripled the old flat 10 + 5); Mike then set the image default to a flat 1 a minute (2026-10-07),
# to be raised video by video with --chatgpt-max; the old flat numbers stay as FLOORS so a
# short video keeps what it had. `--envato-max` / `--chatgpt-max` override both.
ENVATO_PER_MIN, CHATGPT_PER_MIN = 3.0, 1.0   # Mike, 2026-10-07: images 1 a minute by default, raised per video
ENVATO_FLOOR, CHATGPT_FLOOR = 10, 5


class BrollBudget(NamedTuple):
    """The most a video may use, and what its length alone would give it."""
    envato_max: int
    chatgpt_max: int
    envato_default: int
    chatgpt_default: int


def _default_budgets(duration_s: float) -> tuple[int, int]:
    minutes = max(0.0, float(duration_s or 0.0)) / 60.0
    return (max(ENVATO_FLOOR, math.ceil(minutes * ENVATO_PER_MIN)),
            max(CHATGPT_FLOOR, math.ceil(minutes * CHATGPT_PER_MIN)))


def broll_budget(duration_s: float, envato_cap: Optional[int], chatgpt_cap: Optional[int]) -> BrollBudget:
    """The budget of a video this long. A cap is Mike's own number for it (run.py --envato-max / --chatgpt-max), or None."""
    env_default, gpt_default = _default_budgets(duration_s)
    # an explicit 0 is a real value (quant, 2026-11-04: NO Envato, NO ChatGPT); only None falls back to the default
    envato_max = env_default if envato_cap is None else int(envato_cap)
    chatgpt_max = gpt_default if chatgpt_cap is None else int(chatgpt_cap)
    return BrollBudget(envato_max, chatgpt_max, env_default, gpt_default)
