"""final_spine.py: says what is wrong with the length of a clip's final spine, measured against the plan that took its
fillers out (cut from shorts_graph.py, order D3-1).
"""
from __future__ import annotations


def final_length_fault(slug: str, d: float, *, n_spans: int, base_s: float, removed_s: float) -> str | None:
    """`d`: how many seconds it is long. `base_s`: how long it was before, `removed_s`: what the plan's `n_spans` spans
    take out of it."""
    # cut_fillers may snap each boundary +/-0.10s to the RMS minimum
    tol = 0.15 if n_spans == 0 else 0.3 + 0.2 * n_spans
    want = base_s - removed_s
    if abs(d - want) > tol:
        return (f"{slug}: final {d:.2f}s != expected {want:.2f}s "
                f"(±{tol:.2f}s — wrong spans cut?)")
    if d < base_s * 0.92 - 0.1:
        return (f"{slug}: final {d:.2f}s is under 92% of the base "
                f"{base_s:.2f}s — the 5C ceiling was breached")
    return None
