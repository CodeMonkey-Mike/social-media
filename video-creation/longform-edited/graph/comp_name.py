"""comp_name.py: the name a project's Remotion composition has: `kaspa-vprogs` is KaspaVprogs.

It is below the stages, because more than one needs it: the plan names the whiteboard beats' compositions by it, and the build,
the vertical cut and the short name their own.
"""
import re


def pascal(slug: str) -> str:
    return "".join(p[:1].upper() + p[1:] for p in re.split(r"[^A-Za-z0-9]+", slug) if p)
