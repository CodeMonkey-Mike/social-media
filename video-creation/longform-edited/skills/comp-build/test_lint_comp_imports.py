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


def build_comp(tmp_path: Path, cross_project: bool) -> Path:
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


def run_grader(comp: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, str(GRADER), str(comp)], capture_output=True,
                          text=True, encoding="utf-8", errors="replace")


def test_a_comp_importing_another_projects_file_fails(tmp_path: Path) -> None:
    r = run_grader(build_comp(tmp_path, cross_project=True))
    out = r.stdout + r.stderr
    assert r.returncode == 1, out  # 1 = FAIL; 2 would be a usage error (comp not found), never a red
    assert "imports another project's file" in out
    assert "./EthereumRwa" in out
    assert "COMP-IMPORTS-LINT FAIL" in out


def test_the_same_comp_importing_a_shared_transition_passes(tmp_path: Path) -> None:
    r = run_grader(build_comp(tmp_path, cross_project=False))
    out = r.stdout + r.stderr
    assert r.returncode == 0, out
    assert "COMP-IMPORTS-LINT PASS" in out


def test_a_project_file_may_import_the_shared_board_camera(tmp_path: Path) -> None:
    """The comp imports its OWN world file, and that file imports the shared camera `./board/camera` (board-camera.md):
    both are allowed. The walk follows the own file, so the shared import inside it is the one being judged."""
    comp = build_comp(tmp_path, cross_project=False)
    src = comp.parent
    (src / "board").mkdir()
    (src / "board" / "camera.tsx").write_text("export const BoardCamera = 1;\n", encoding="utf-8")
    (src / "DemoVideoWorld.tsx").write_text("import { BoardCamera } from './board/camera';\nexport const World = BoardCamera;\n", encoding="utf-8")
    comp.write_text(comp.read_text(encoding="utf-8") + "import { World } from './DemoVideoWorld';\n", encoding="utf-8")
    r = run_grader(comp)
    out = r.stdout + r.stderr
    assert r.returncode == 0, out
    assert "COMP-IMPORTS-LINT PASS files=2" in out


def test_a_world_file_importing_another_projects_file_still_fails(tmp_path: Path) -> None:
    """The same own world file, importing another project's file instead of the shared camera: red."""
    comp = build_comp(tmp_path, cross_project=False)
    src = comp.parent
    (src / "DemoVideoWorld.tsx").write_text("import { Thing } from './EthereumRwa';\nexport const World = Thing;\n", encoding="utf-8")
    comp.write_text(comp.read_text(encoding="utf-8") + "import { World } from './DemoVideoWorld';\n", encoding="utf-8")
    r = run_grader(comp)
    out = r.stdout + r.stderr
    assert r.returncode == 1, out
    assert "DemoVideoWorld.tsx: imports another project's file" in out
