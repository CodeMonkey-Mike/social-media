"""container_look.py: says, for a prompt, what the drawn containers of one video look like.

The house look is the dark container-canonical.css, and then there is nothing to say. For one video Mike can rule the light theme,
an accent palette, or both (GRAPH-PROGRESS.json `settings`). The prompts of the asset builders, of visual-qa and of the
comp-builder all carry the same clause, so that a container is judged by the look it was built in.
"""
from pathlib import Path
from typing import Optional

import common as C

LIGHT_CLAUSE = ("CONTAINER THEME = LIGHT (Mike's per-video ruling, GRAPH-PROGRESS.json settings.container_theme; README section "
                "'LIGHT THEME'): every CSS container, system-design diagram and animated-chart state is built on the locked "
                "stylesheet PLUS `video-creation/longform-edited/skills/container-reference/container-canonical-light.css` loaded "
                "right after it (warm off-white page, white cards with a hairline border, near-black text, the darkened accents, "
                "glows become tinted rings, SVG glow filters dropped, grid/axis/wire tokens from that file). Same anatomy, type, "
                "sizes and rules; only the palette. A white / off-white frame is the INTENDED look for this video, not a failed "
                "capture; palette drift is judged against the LIGHT tokens. Receipts and real marks keep their real pixels.\n")


def _accent_clause(accent: Optional[str], css: Path, theme: str) -> str:
    """The per-video ACCENT stylesheet clause (GRAPH-PROGRESS.json settings.container_accent): a third file loaded after the
    theme file that re-maps only the accent / text / page tokens to a brand palette (Mike 2026-11-04, quant)."""
    return (f"CONTAINER ACCENT = `{accent}` (Mike's per-video ruling, GRAPH-PROGRESS.json settings.container_accent): "
            f"load `{css}` right after {'the light file' if theme == 'light' else 'container-canonical.css (dark)'}. It re-maps ONLY the page / card / text / accent tokens "
            "(read the file: the page and the accent colours, the --acc-rgb ring tint, the chart accent); every other rule, the "
            "anatomy, the type and the sizes stay the locked stylesheet's. Palette drift is judged against THAT file's tokens.\n")


def container_theme_prompt(proj: Path) -> str:
    """The per-video CONTAINER THEME clause for the builders and visual-qa (GRAPH-PROGRESS.json settings.container_theme)."""
    theme, css = C.container_theme(proj), C.container_accent_css(proj)
    accent = _accent_clause(C.container_accent(proj), css, theme) if css else ""
    if theme != "light":
        return accent   # a DARK video's accent (canton, solana) reaches the builders too (2026-12-13)
    return LIGHT_CLAUSE + accent
