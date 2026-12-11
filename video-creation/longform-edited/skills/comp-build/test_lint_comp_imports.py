"""Tests for lint_comp_imports.py: the grader seen going red once, on a stub comp built in a temp folder.

The rule it covers, in the grader's own words: "a longform-edited composition depends ONLY on shared Remotion
infrastructure and its own files, never on another project's React files", and it "FAILS on any relative import
outside that set (e.g. `./Kaspa40Charts`, `./EthereumRwa`, `./SmkFull`)." Why it matters: "project folders and their
comps are recycled after publish, so a cross-project import is a time bomb AND a copy-drift risk."

The inputs are one-line TypeScript stubs the grader only regex-reads (no Remotion, no node). The bad comp imports
another project's file (`./EthereumRwa`); the good one imports a shared `./transitions/` file instead, and nothing
else differs. Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/skills/comp-build/test_lint_comp_imports.py"""

import subprocess
import sys
from pathlib import Path

GRADER = Path(__file__).resolve().parent / "lint_comp_imports.py"


def build_comp(tmp_path, cross_project):
    """A tmp `src/` with the comp DemoVideo.tsx, another project's EthereumRwa.tsx and a shared transitions/Fade.tsx.
    The comp imports EthereumRwa when cross_project is True, else the shared Fade. Returns the comp's path."""
    src = tmp_path / "src"
    (src / "transitions").mkdir(parents=True)
    (src / "EthereumRwa.tsx").write_text("export const Thing = 1;\n", encoding="utf-8")
    (src / "transitions" / "Fade.tsx").write_text("export const Fade = 1;\n", encoding="utf-8")
    line = "import { Thing } from './EthereumRwa';" if cross_project else "import { Fade } from './transitions/Fade';"
    comp = src / "DemoVideo.tsx"
    comp.write_text(f"import React from 'react';\n{line}\nexport const DemoVideo = () => null;\n", encoding="utf-8")
    return comp


def run_grader(comp):
    return subprocess.run([sys.executable, str(GRADER), str(comp)], capture_output=True,
                          text=True, encoding="utf-8", errors="replace")


def test_a_comp_importing_another_projects_file_fails(tmp_path):
    r = run_grader(build_comp(tmp_path, cross_project=True))
    out = r.stdout + r.stderr
    assert r.returncode == 1, out  # 1 = FAIL; 2 would be a usage error (comp not found), never a red
    assert "imports another project's file" in out
    assert "./EthereumRwa" in out
    assert "COMP-IMPORTS-LINT FAIL" in out


def test_the_same_comp_importing_a_shared_transition_passes(tmp_path):
    r = run_grader(build_comp(tmp_path, cross_project=False))
    out = r.stdout + r.stderr
    assert r.returncode == 0, out
    assert "COMP-IMPORTS-LINT PASS" in out
