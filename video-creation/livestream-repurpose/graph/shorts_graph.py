# shorts_graph.py — livestream-repurpose Lane 2 (shorts) segments as LangGraph StateGraphs.
#
# Wave 2 (2026-08-04): the CUT segment (Phase 4 exec). Same doctrine as
# intake_graph.py (the template — read its header): blessed scripts wrapped as
# subprocesses, disk is the contract, zero retries, verify nodes HALT, SQLite
# checkpoints, stub + sandbox modes, runs feed the :8766 dashboard.
#
# ONE graph = ONE mechanical segment. The cut segment starts AFTER the
# clip-strategist's judgment lands on disk (clip-plan.json) and ENDS at Mike's
# Phase 4b dashboard review — the HITL gate stays outside the graph; no interrupts.
#
#   START -> cut -> verify_cut -> finalize -> verify_finalize -> END
#   any node:    -> (failed) -> END                  <- HALT route
#
# Wave 3 (2026-08-05): the TIGHTEN segment (Phase 5 exec + 5B desilence),
# wrapping the canonical scripts/tighten_clips.py (de-forks the
# tighten_clips_<batch>.py hand-forks, deleted 2026-12-10). Starts AFTER Mike's 4b verdicts have
# been applied to clip-plan.json AND the tighten-strategists' judgment lands
# on disk (tighten-plan.json); the min-sil 5B knob travels IN the invocation
# (Mike's per-batch call). ENDS at Mike's 2nd review of the tightened clips.
#
#   START -> tighten -> verify_tighten -> finalize -> verify_finalize -> END
#   (same halt route on every node)
#
# Plan validation is fail-fast in run.py (like validate_meta for intake), and
# again inside cut_topics.py / tighten_clips.py themselves; the verify nodes
# trust only the disk.
#
# Wave 4 (2026-08-07): the FINISH segment (Phase 5C fillers + Phase 6 caption
# source + render-assets staging), wrapping the canonical scripts/finish_batch.py.
# Starts AFTER Mike's 2nd review of the tightened clips (the invocation IS the
# record of his approval — the human decision travels IN the invocation) and an
# OPTIONAL filler-plan.json (5C span adjudication is judgment; no plan = all
# passthrough). ENDS at the builder frontier: Phase 7 (remotion-builder agents,
# ChatGPT b-roll, comps, SFX, renders) stays agent territory.
#
#   START -> fillers -> verify_fillers -> transcribe -> verify_transcribe
#         -> assets -> verify_assets -> finalize -> verify_finalize -> END
#   (same halt route on every node)
#
# Wave 5 (2026-08-07): the PUBLISH segment (Phase 8 exec), wrapping the
# already-Python scripts/publish-shorts.py + scripts/persona-lint.py. Starts
# AS SOON AS every clip is 7-built with a PASS gate — STAGING IS MIKE'S REVIEW
# HANDOFF (his 2026-08-07 eliza correction: "if you completed the shorts, they
# should be in the queue, ready for my review"); a publish-authorization note
# gates POSTING only, never staging. The judgment fields (hook/caption/tags/
# title) are authored BEFORE the run in publish-meta.json (the
# longform-meta.json contract). verify_publish mechanizes the standing manual
# sweeps: staged-copy md5 vs the FINAL render (the 2026-07-23 stale-stage
# hazard), complete entries, all 7 platforms pending. POSTING stays Mike-gated
# and sequential — this segment stages the queue, it never posts.
#
#   START -> publish -> verify_publish -> lint -> verify_lint -> END
#   (same halt route on every node)
#
# Where each graph is: a module each, cut_graph.py, tighten_graph.py, finish_graph.py
# and publish_graph.py. This file is the door to all four: run.py's segments take
# their builders and state classes from here.

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cut_graph import CutState as CutState, build_cut_graph as build_cut_graph
from finish_graph import FinishState as FinishState, build_finish_graph as build_finish_graph
from publish_graph import PublishState as PublishState, build_publish_graph as build_publish_graph
from tighten_graph import TightenState as TightenState, build_tighten_graph as build_tighten_graph
