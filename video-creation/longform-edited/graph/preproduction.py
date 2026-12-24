"""preproduction.py: the longform graph's first stage, from a new project to Mike's recording.

init_project -> research -> screenplay -> gate_screenplay -> await_recording, with the prompts of its two agents and the
screenplay's format lint. longform_graph.py takes each node from here by its name.

What comes from `common` is read off the module when a node runs (`C.spawn_agent(...)`), never copied into a name here:
the checks and the tests put their stand-ins on `common`, and a copy would miss them (test_common_faked_names.py).
"""
import re
import sys
from pathlib import Path

import common as C
from clips_to_watch import with_clips
from longform_state import LongformState, project_dir as _proj, redo_requested as _redo


def init_project(state: LongformState) -> C.NodeUpdate:
    node = "init_project"
    proj = _proj(state)
    args = [sys.executable, "-u", str(C.SCRIPTS / "init_project.py"), "--project", str(proj)]
    for k in ("brief", "constraints", "title"):
        if v := state.get(k):
            args += [f"--{k}", v]
    cmd = C.stub_cmd(node, state["stub"], ["INIT ok stub"]) if state.get("stub") else args
    rc, out = C.run_streaming(cmd, state, node)
    if rc != 0:
        return C.fail_node(state, node, "init_project.py failed", out)
    if state.get("stub"):
        return {"steps": C.record_step(state, node, "stub")}
    missing = [d for d in ("raw", "spine", "assets", "_previews") if not (proj / d).is_dir()]
    if missing or not C.doc(proj, "project_log").is_file():
        return C.fail_node(state, node, f"skeleton incomplete: missing {missing or 'PROJECT-LOG.md'}")
    return {"steps": C.record_step(state, node, "ran", f"{proj.name}: folder + PROJECT-LOG ready")}


RESEARCH_PROMPT = """Project: {project}
Project folder: {project_dir}
Concept brief + hard constraints: read `{log}` ("Concept brief" and "Hard constraints" sections). The brief is LOCKED for this run; research it, do not change its angle.

Write the research dump for this longform-edited video to EXACTLY this file: `{dest}`
SHAPE: copy video-creation/longform-edited/skills/doc-reference/DATA.reference.md exactly (sections, columns). Format owner: video-creation/longform-edited/skills/charts/charts.md section 1 (DATA.md + the CHART-SOURCE INDEX). Read both first, plus persona/persona.json (verified_claims_only; no em dashes anywhere) and the brief.

Requirements (the graph verifies these FROM DISK and halts otherwise):
- every number, date, name and claim carries a source URL and the date you read it
- a `## Do-not-air numbers` section: claims that are wrong, unverifiable, or too stale to air, each with why
- a `## CHART-SOURCE INDEX` table: ID | chart / graphic | seen in / source | build mode (code | screencap | restyle)
- a `## Market snapshot` block, timestamped, for every live-drift number ([VERIFY] items)
- a `## 6. Clip candidates` table (clip inserts are CONSIDERED on every video, Mike 2026-10-09; rule video-creation/longform-edited/skills/clip-inserts/clip-inserts.md): every real VIDEO clip of someone saying a thing this video could splice in with their own voice, words quoted VERBATIM from the audio, URL + exact window, length, the full-context check; or "none found" + what was searched
- primary sources first (official docs, GitHub, KIPs, the founders' and core devs' own posts and talks, reputable coverage second); anything you could not confirm from a primary source is tagged [VERIFY]
When the file is written, print exactly one line: DATA-OK path={dest}
"""


def research(state: LongformState) -> C.NodeUpdate:
    node = "research"
    proj = _proj(state)
    dest = C.doc(proj, "data")
    checks = [r"chart-source index", r"do-?not-?air", r"https?://"]
    if not state.get("stub") and not _redo(state, node):
        ok, _ = C.doc_check(dest, 1500, checks)
        if ok:
            return {"steps": C.record_step(state, node, "skipped", "DATA.md present")}
    prompt = RESEARCH_PROMPT.format(project=proj.name, project_dir=proj,
                                    log=C.doc(proj, "project_log"), dest=dest)
    rc, out = C.spawn_agent(state, node, "data-researcher", prompt, f"agent-research-{proj.name}.log")
    if state.get("stub"):
        return ({"steps": C.record_step(state, node, "stub")} if rc == 0
                else C.fail_node(state, node, "stub agent failure", out))
    ok, missing = C.doc_check(dest, 1500, checks + [r"clip candidates"])   # a fresh DATA.md must carry the clip-candidates section
    if not ok:
        return C.fail_node(state, node, f"DATA.md not acceptable ({', '.join(missing)}); agent rc {rc}", out)
    n_links = len(re.findall(r"https?://", dest.read_text(encoding="utf-8", errors="replace")))
    return {"steps": C.record_step(state, node, "ran", f"DATA.md written ({n_links} source links)")}


SCREENPLAY_PROMPT = """Author the pre-production SCREENPLAY.md for the longform-edited project `{project}` (folder `{project_dir}`).
Read first, all of them: video-creation/longform-edited/skills/doc-reference/SCREENPLAY.reference.md (the canonical SHAPE: copy it exactly), `{log}` (the LOCKED concept brief + Mike's hard constraints), `{data}` (the fact source: every on-screen number, date and name comes from here, never invented), video-creation/longform-edited/screenplay.md (the canonical format, Convention 5 tagged lines), persona/persona.json.
Mike's hard constraints for THIS video, obey them exactly: {constraints}
{face_mode_clause}VARIETY (the MUSIC-MOOD-PLAN track shortlist): before you shortlist, run `python video-creation/skills/usage-ledger/usage_ledger.py report --what music --exclude-project "{project}"`. Never shortlist a track it marks BLOCKED (the previous video used it); avoid the last three videos' tracks; among tracks that fit the mood prefer `fresh`, then the least recently used.
CLIP INSERTS are CONSIDERED on every video (Mike, 2026-10-09; rule video-creation/longform-edited/skills/clip-inserts/clip-inserts.md, screenplay.md Convention 6): read DATA.md's `## 6. Clip candidates`; a clip that earns its seconds becomes a 🎞️ `[INSERT]` line (CLIP-<n>, who, seconds, the burned context caption) between a SET-UP line that names the speaker and ENDS THE SENTENCE and a RESUME line with Mike's own answer (he never reads the words the clip says); write the `## CLIP-INSERTS` table (one CLIP-<n> row per candidate with a status: PROPOSED / REJECTED / HELD) or the single line `NONE: <why none earns its seconds>`. A clip insert plays with its OWN voice while the spine pauses, never as a muted cover.
Output: return the COMPLETE SCREENPLAY.md per your definition AND save it to EXACTLY `{dest}` using Bash with a quoted heredoc (cat > "{dest}" <<'EOF' ... EOF). FORMAT: Convention 5 exactly as the exemplars write it. Every tagged line starts with its emoji and a BACKTICKED tag (the gray chip in the VS Code preview): 👤 `[FACE]` · 🗣️ `[COVER]` · 🔒 `[SAY-EXACT]` · 🎬 `[SHOW]` · 💬 `[NOTE]` · 🔍 `[VERIFY]` · 🎞️ `[INSERT]`; a locked line is 🔒 `[SAY-EXACT]` 👤 `[FACE]` (or 🗣️ `[COVER]`); the legend table cells are backticked too; one job per line; a spoken line (👤 `[FACE]` / 🗣️ `[COVER]` / 🔒 `[SAY-EXACT]`) is ONLY the words Mike says, never a parenthesis and never a placeholder line: a direction, aside or pronunciation goes on its own 💬 `[NOTE]` / 🎬 `[SHOW]` line (Mike, 2026-10-15); no em dashes. The graph runs video-creation/longform-edited/skills/doc-reference/lint_screenplay.py on the file and HALTS on a format failure.
The graph also verifies the file from disk and halts if it is missing its sections (the chapter map, the tagged beats, per-chapter sections, ## CLIP-INSERTS, ## MUSIC-MOOD-PLAN, ## VISUAL-PLAN, ## OPEN QUESTIONS).
"""


def _face_mode_prompt(proj: Path) -> str:
    """The per-video FACE MODE clause for the screenplay strategist (GRAPH-PROGRESS.json settings.face_mode)."""
    if C.face_mode(proj) == "mixed":
        return ("FACE MODE = MIXED (Mike's per-video ruling, 2026-11-09; GRAPH-PROGRESS.json settings.face_mode): this video has TWO "
                "kinds of on-screen beat and the screenplay tags them apart. (1) \U0001F464 `[FACE]` = the NORMAL gated face scene, "
                "Mike full-screen on camera, exactly as in every longform-edited video (Convention 3: ONE sentence, a tight pair "
                "allowed; captions follow the caption scope). (2) \U0001F5A5️ `[SCREENSHARE]` = a SCREEN-SHARE face scene: "
                "Mike sharing his screen, his webcam bottom-right, the CTA box top-right, and the BODY of the shared screen (the "
                "deck area, left of the webcam column) shows content WE put there: a deck card, a system-design chart, an animated "
                "chart or a whiteboard beat, cued to his words. EVERY `[SCREENSHARE]` beat carries a \U0001F3AC `[SHOW]` line "
                "right next to it starting `BODY:` + the content (e.g. `BODY: card ...`, `BODY: chart C2 ...`, `BODY: whiteboard "
                "WBn ...`); the lint FAILS one without it. A screen-share beat has the SAME length as a face beat (one sentence, a "
                "tight pair allowed; Mike 2026-11-04) and the next spoken line is an explicit [COVER]. A locked line is written "
                "\U0001F512 `[SAY-EXACT]` then its gate (`[FACE]`, `[SCREENSHARE]` or `[COVER]`). Use screen shares where Mike "
                "REACTS to something on his screen (a chart, the price, a card he walks through); use normal faces for the "
                "personal, direct-to-camera lines (the open's promise, the thesis, the close). Both kinds count toward the face "
                "cap and are spread through the video, never clustered. Add a `| \U0001F5A5️ `[SCREENSHARE]` | ... |` row to "
                "the tag legend, and write the RECORDING NOTE in the header: Mike switches OBS scenes, the camera scene for "
                "`[FACE]` beats, the screen-share layout (webcam bottom-right, CTA top-right; the deck area may show anything, it "
                "is painted over) for `[SCREENSHARE]` beats.\n")
    if C.face_mode(proj) != "screenshare":
        return ""
    return ("FACE MODE = SCREEN SHARE (Mike's per-video ruling, GRAPH-PROGRESS.json settings.face_mode; longform-edited.md house rule "
            "#1b): in this video a \U0001F464 `[FACE]` beat is NOT a full-screen face. It is Mike SHARING HIS SCREEN with his webcam in the "
            "bottom-right corner, and the BODY of the shared screen (the deck area, left of the webcam column) shows content WE put "
            "there: a deck card, a system-design chart, an animated chart or a whiteboard beat, cued to his words. So EVERY `[FACE]` "
            "beat MUST carry a \U0001F3AC `[SHOW]` line that names what fills the deck area for that beat (start it with `BODY:` + the "
            "content, e.g. `BODY: card ...`, `BODY: chart C2 ...`, `BODY: whiteboard WBn ...`). The LENGTH of a FACE beat does NOT "
            "change: Convention 3 holds, ONE sentence (a tight pair allowed) per screen-share beat, the body content landing on "
            "that sentence, and the next spoken line is an explicit [COVER] (typically the same card or chart full-frame, "
            "continuing under the read). Only a locked [SAY-EXACT] line in Mike's own words may run longer. The face cap in the "
            "constraints still holds. \U0001F5E3\uFE0F `[COVER]` beats are unchanged: full-frame visuals, no face. No captions on a "
            "screen-share beat.\n")


LINT_SCREENPLAY = C.SKILLS / "doc-reference" / "lint_screenplay.py"
LINT_RE = re.compile(r"^SCREENPLAY-LINT (PASS|FAIL) faces=(\d+) fails=(\d+) warns=(\d+)", re.M)


def lint_screenplay(state: LongformState, node: str, dest: Path):
    """The Convention-5 format gate IN CODE (2026-09-17, after the first graph screenplay shipped
    bare [FACE] tags to Mike's gate). --fix repairs the safe mechanical class (backticks, locked-line
    order, em dashes) so a strategist's formatting slip never costs a re-run; anything else FAILS
    the node. Returns (ok, faces, output)."""
    args = [sys.executable, "-u", str(LINT_SCREENPLAY), str(dest), "--fix"]
    if (face_max := state.get("face_max")) is not None:
        args += ["--face-max", str(face_max)]
    rc, out = C.run_streaming(args, state, node)
    m = LINT_RE.search(out or "")
    faces = int(m.group(2)) if m else -1
    return (rc == 0 and bool(m) and m.group(1) == "PASS"), faces, out


def screenplay(state: LongformState) -> C.NodeUpdate:
    node = "screenplay"
    proj = _proj(state)
    dest = C.doc(proj, "screenplay")
    checks = [r"chapter map", r"\[FACE\]", r"\[COVER\]", r"MUSIC-MOOD-PLAN", r"^#+.*\bCH\s*1\b"]
    if not state.get("stub") and not _redo(state, node):
        ok, _ = C.doc_check(dest, 2000, checks)
        if ok:
            lint_ok, faces, lint_out = lint_screenplay(state, node, dest)
            if not lint_ok:
                return C.fail_node(state, node, "SCREENPLAY.md on disk fails the Convention-5 format lint", lint_out)
            return {"steps": C.record_step(state, node, "skipped", f"SCREENPLAY.md present, lint PASS ({faces} FACE beat(s))")}
    prompt = SCREENPLAY_PROMPT.format(
        project=proj.name, project_dir=proj, log=C.doc(proj, "project_log"),
        data=C.doc(proj, "data"), dest=dest,
        constraints=state.get("constraints") or "(none beyond the brief)",
        face_mode_clause=_face_mode_prompt(proj))
    rc, out = C.spawn_agent(state, node, "screenplay-strategist", prompt,
                            f"agent-screenplay-{proj.name}.log")
    if state.get("stub"):
        return ({"steps": C.record_step(state, node, "stub")} if rc == 0
                else C.fail_node(state, node, "stub agent failure", out))
    if not C.persist_agent_markdown(out, dest, head_re=r"^#\s.*SCREENPLAY", min_bytes=2000):
        C.persist_agent_markdown(out, dest, head_re=r"^#\s", min_bytes=2000)
    ok, missing = C.doc_check(dest, 2000, checks)
    if not ok:
        return C.fail_node(state, node, f"SCREENPLAY.md not acceptable ({', '.join(missing)}); agent rc {rc}", out)
    # The FORMAT gate (Convention 5 + the FACE budget), in code, every video: lint_screenplay.py.
    lint_ok, faces, lint_out = lint_screenplay(state, node, dest)
    if not lint_ok:
        return C.fail_node(state, node, "SCREENPLAY.md failed the Convention-5 format lint (see the FAIL "
                                    "lines above; fix the file, then --redo screenplay or resume)", lint_out)
    return {"steps": C.record_step(state, node, "ran", f"SCREENPLAY.md written, lint PASS ({faces} FACE beat(s))")}


def gate_screenplay(state: LongformState) -> C.NodeUpdate:
    proj = _proj(state)
    out = C.gate(state, "screenplay", "the concept brief, DATA.md and SCREENPLAY.md",
                 with_clips(proj, [C.doc(proj, "project_log"), C.doc(proj, "data"), C.doc(proj, "screenplay")]))
    if not state.get("stub") and C.gate_done(proj, "screenplay"):
        _record_handoff(proj)
    return out


def _record_handoff(proj: Path):
    """GATE 1 approved: the scripted CH1 handoff line goes to the top of persona.json dive_in_variants.recent_use
    (Mike 2026-10-01 rotation rule; automated 2026-11-01 after the hand-kept list went stale and "So, let's dive
    into all this." came back video after video). Idempotent: one entry per project, re-recorded on a re-approve."""
    try:
        sys.path.insert(0, str(C.SKILLS / "doc-reference"))
        import handoff_rotation as HR
        sp = C.doc(proj, "screenplay")
        line = HR.find_handoff(sp.read_text(encoding="utf-8")) if sp.is_file() else None
        if not line:
            return
        cur = HR._variants(HR._load()[0]).get("recent_use", [])
        if cur and HR._entry_project(cur[0]) == proj.name and HR.norm(HR._entry_line(cur[0])) == HR.norm(line):
            return
        print(f"[longform] handoff rotation: recorded {HR.record(proj.name, line)}")
    except Exception as e:   # bookkeeping never blocks the gate
        print(f"[longform] handoff rotation: not recorded ({e})")


def await_recording(state: LongformState) -> C.NodeUpdate:
    proj = _proj(state)
    return C.placeholder(
        state, "await_recording",
        how=f"Record the take(s) off SCREENPLAY.md into `{proj / 'raw'}` (the OBS master, "
            f"named `{state.get('scope', 'ALL')}.mkv` for a single take, or by chapter range; several takes are joined "
            "in name order into one proxy by the compress node). Never edit or delete a master.",
        artifact=lambda: bool(C.raw_takes(proj)), artifact_desc="a master in raw/")
