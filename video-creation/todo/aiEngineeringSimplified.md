# AI Engineering Simplified: to-do and topic backlog

_Last reviewed 2026-11-06. Repo facts are as of that date, so re-check them before filming. Each concept is meant to be
taught through how this repo really uses it. On-screen rule: present with authority, so a gap is framed as "here's when
you need this", never as a confession (`video-creation/ai-engineering/CLAUDE.md`)._

## Already covered on the channel

Don't pitch these as new topics: **evals, guardrails, inference, LangGraph** (including durable execution and
human-in-the-loop gates).

The evals video also explained that the repo's Python lints are code graders, `visual-qa` is an LLM judge, and the HITL
gates are human graders. It named the eval tools as well (LangSmith, Langfuse, Phoenix, Braintrust, DeepEval, Ragas,
promptfoo).

Possible overlap to check before scripting:
- `video-creation/ai-engineering/covered-topics/need-lang-graph.SCRIPT.md`
- `video-creation/ai-engineering/covered-topics/save-tokens-by-using-sub-agents.SCRIPT.md` (context engineering)
  (the voiced scripts; `covered-topics/README.md` lists the chapters; the project folders were deleted 2026-11-27)
- The guardrails video: no script was found in the repo, so check whether it covered prompt injection.

## Said on camera: the eval score layer (BUILT 2026-11-13)

From the evals video, CH4 Beat 2, about 10:16 to 10:47 on the final spine (a little later in the published cut, because
of the title-card pauses):

> "The next layer is a dataset and the score. Every clip the strategist proposes and I keep or kill gets recorded at the
> gate. Keep those records and that's a labeled dataset. Replay old transcripts. Score the proposals against my verdicts.
> And I get a precision number for every prompt change."
>
> "But here's the thing, it only gives me precision. The gate records what I killed, not what I wish it had found. So
> recall needs one more field in the gate record."
>
> "The pipeline already runs three grader families in production. The score layer is what I'm building next."

The scripted line "Next video, I build the whole harness live" was NOT said, so no build video was promised. Filming the
build is still the natural follow-up.

**Built 2026-11-13** on branch `feat/clip-evals`. Doc: `video-creation/livestream-repurpose/skills/clip-evals/clip-evals.md`.
Mike chose not to film the build, and is fine with the record being in the public repo.

| Step | State on 2026-11-13 |
|---|---|
| Record verdicts at the gate | **Yes.** `_record_gate` in `batch_graph.py` appends one line per clip per gate to `video-creation/livestream-repurpose/evals/clip-verdicts.jsonl`, with the prompt version |
| Keep the records | **Yes.** The file is append-only, committed, and `cleanup/cleanup.py` refuses to recycle the `evals/` folder |
| Keep what was rejected | **Yes.** A killed clip keeps its whole proposal, in `clip-plan.json` and in the record |
| Replay old transcripts through `clip-strategist` | **Yes.** `clip_evals.py replay --batch <b>`. Transcripts are now copied to `evals/transcripts/` when a plan validates. Only 4 old batches can be replayed (`30x-tao`, `best-time`, `kaspa-cocktails`, `stock-market`) |
| Score proposals against verdicts (precision per prompt change) | **Yes.** `clip_evals.py score`, per prompt version and model |
| Recall field ("what I wish it had found") | **Yes, when Mike says it.** `--missed "..."` or `--missed none` on the gate approval. No batch has one yet |

**The backfill:** 168 lines from 20 batches. 91 clips judged in 18 batches, 17 killed at gate 4b: 82.7% precision on
Fable (16 batches) and 75.0% on the Opus fallback (2 batches). `perpspad` and `silver` are left out because their old
logs have no clip numbers. The old prompt versions could not be recovered, so all of it is one mixed bucket.

**Still open:**
- Replay the same prompt twice on a batch to learn how much the strategist varies between runs. A prompt edit only
  counts when it moves the score by more than that.
- Name misses at the gate, or recall stays "not reviewed".
- Kill reasons: `clip_evals.py why --batch <b> "2: duplicate of clip 1"` records why a clip was killed (built
  2026-11-15, optional). Still to add: a `--why` option on the gate approval in `run.py` / `batch_graph.py`, held
  back because a livestream batch was running when the command was built.
- Commit `evals/` with each batch: a new line is on this machine only until it is pushed.
- Not built, possible next: feed kept and killed examples into the strategist's prompt, and use the record to test
  whether a cheaper model picks as well as Fable (engineering gap 5).

## Engineering gaps

1. **Prompt injection defense.** Nothing in the repo's code or docs mentions it. `data-researcher` and `lane3-drafter`
   read the open web, have Bash and Write, and are spawned with `--dangerously-skip-permissions`
   (`spawn_agent` in `video-creation/longform-edited/graph/common.py`, and `batch_graph.py`). `reply-opportunity-strategist`
   reads scraped X posts and has Bash and Write; how it gets launched wasn't checked. This comes from reading the config;
   no attack was tested. **Fix before filming.**
2. **Token and cost tracking.** The three headless spawners (`common.py`, `batch_graph.py`, `find_jobs.py`) all use
   `--output-format text`, so the usage data never reaches the graph. It is not lost, though (corrected 2026-11-24):
   every headless run also saves its session file under `~/.claude/projects/<repo slug>/<session id>.jsonl`, with the
   tokens of every model call (input, output, cache reads and writes, thinking), every tool call and the timestamps.
   What's missing is the link: nothing records which session file belongs to which agent, node and batch, so we still
   can't say which agent burns the Fable allowance or what a video costs in tokens.
3. **Tracing inside an agent.** No LangSmith, Langfuse or OpenTelemetry. The dashboard shows the current node, but a
   headless agent prints nothing until it finishes. Today there's one log file per agent run
   (`graph/data/agent-<name>-<batch>.log`) and a run log per batch, so we can see what happened, not what each agent
   did inside its run or what it cost.

   Steps to close gaps 2 and 3 (added 2026-11-24, from the livestream-aws video's CloudWatch chapter):
   - **a. Link each run to its session file.** Each spawner passes its own `--session-id <uuid>` and writes that id
     into the run record next to the agent, node and batch. Then one script reads the session files and reports
     tokens per agent, cost per video, the cache hit rate (video idea 7) and a timeline of each agent's tool calls.
     This one step covers most of both gaps, with no LangSmith account and no change to how the agents run. The
     Fable-limit respawn (`check-fable-fallback.py`) must keep working: a respawn is a second session, so it gets its
     own id.
   - **b. Live progress from a running agent.** `--output-format stream-json` prints each step as it happens, so the
     dashboard could show "remotion-builder, tool call 14, rendering" instead of nothing until the end. The spawners
     still need the final text, so they'd read the last result event instead of plain stdout (and
     `persist_agent_json`, gap 4, reads from there).
   - **c. Node timings across runs.** `graph/data/lane_runs.json` keeps the last 500 runs with a start, an end and a
     duration for each run, but each step only has a status and a finish time (`at`), no start. Record each step's
     start and duration too, so we can compare step times across batches (like the 4 h 38 min build) and see whether
     a change made a run faster.
   - **d. Keep traces private.** The session files hold the full prompts and outputs, and the repo is public. A
     tracing tool writes its reports to the project folder or `video-creation/cache/<tool>/`, and never commits a raw
     session file or a prompt excerpt.
4. **Native structured outputs.** Agents return text and `persist_agent_json` regexes the JSON out of it.
5. **Cost-based model routing.** No agent uses Haiku. `job-fit-reviewer` runs classification on Opus. An eval could show
   whether a cheaper model holds up.

## Video ideas, in recommended order

1. **The eval score layer, built.** Built off camera on 2026-11-13 (Mike chose not to film the build). A video is
   still possible as a results piece: what the score said about a real prompt change.
2. **Prompt injection.** After the fix: show the before and after, without airing the exposure while it's open.
3. **Token and cost tracking.** A small-looking change that gives the video real numbers.
4. **Retrieval without RAG.** No embeddings or vector databases in the code; agents use a routing table, grep and
   precomputed catalogs like `video-creation/assets/music/library.json`. Contrarian angle: "30 agents, zero vector
   databases". It also sets up the RAG build in `video-creation/ai-engineering/ai_channel_plan.md`.
5. **Retries and idempotency.** Nodes check the disk for finished work, so a failed run can be re-driven safely. The best
   story is the opposite case: a "failed" reply-guy post has usually already gone out, so retrying creates a duplicate.
6. **Model routing and fallback.** 30 agents tiered mainly by how much judgment the job needs: 10 Fable, 16 Opus,
   4 Sonnet. An agent that hits the Fable limit respawns once on Opus, and an API overload gets one respawn too.
7. **Prompt caching.** There's no `cache_control` in our code because the CLI handles it, so we benefit but never see the
   hit rate. Pairs with token tracking.
8. **Context engineering.** `CLAUDE.md` points instead of duplicating, skills are read when needed, and each agent gets
   one narrow slice. Check the overlap with the sub-agents video.
9. **Tracing** and **structured outputs:** gaps 3 and 4 above, each best filmed alongside its fix.
10. **Grade my own prompting** (added 2026-11-18, not built yet). A skill that reads Mike's own Claude Code session logs
    and reports the habits that cost him turns, quoted, each with its cost and a fix, plus a trend verdict. The twist
    for the video: each correction is traced to its cause, a missing detail in the prompt or a repo doc that told
    Claude the wrong thing. Working title: "I had AI grade how I prompt it, across 1,000 sessions." Not ranked yet;
    the build plan is idea 18 in `demos/ideas.md` (private). Pairs with token tracking (3): fewer wasted turns is a
    cost number.
11. **The harness updates** (added 2026-12-12, Mike's idea, not ranked yet). What we built around the agents in
    four repos in a week: a trimmed session, a shared toolkit, a second reviewer on every PR, checks an agent can't
    skip, and a lean CLAUDE.md. Detail and counts: `HARNESS-AND-KITCHEN-VIDEOS.md`.
12. **The kitchen** (added 2026-12-12, Mike's idea, not ranked yet). A chef, cooks and a taster that turn one order
    into reviewed, merged PRs while Mike is away: 14 orders, 28 PRs in two days. Same file.
13. **The feature map** (added 2026-12-15, Mike's idea, not ranked yet). A map of every part of the site written from
    the user's side, so an agent knows how to reach a feature, drive it and prove it works. Built for cryptorich-web,
    approved by Mike 2026-12-15. Same file.
14. **Blast radius** (added 2026-12-15, Mike's idea, not ranked yet). "Never do X" turned into hard blocks that hold
    even with permissions skipped, rules that protect themselves, and the hole a taster found. Same file.
15. **The ontology** (added 2026-12-15, Mike's idea, not ranked yet; film after it's built). A machine-checked map of
    what the site's words mean, built with RDF, OWL, SHACL, SPARQL and PROV, and asked by agents over MCP. Same file.
16. **Tests that run themselves** (added 2026-12-16, Mike's idea, not ranked yet). Each pull request runs the browser
    tests for the areas it changed; main runs all of them, so a release has passed them all ("a release is the epic").
    Built in cryptorich-web, PR #78. Same file.
17. **Agents ask the ontology over MCP** (added 2026-12-16, Mike's idea, not ranked yet; film after it's built). An MCP
    server that answers from the certified ontology, and why it gets one when the shared tools didn't: when to use MCP,
    and when not. Same file.
18. **Make it a check** (added 2026-12-18, roadmap K8, built that day; not ranked yet). A correction to an agent
    turned into a check that fails, by a fresh agent that proves it red then green and deletes the prose rule;
    a mistake log counts the checks and flags anything corrected twice. Same file.
19. **Types find bugs** (added 2026-12-22, roadmap D1 and S21, built that day; not ranked yet). Typing 10,698
    errors of old code, types only, turned up real bugs, among them a poster that would have posted the word "None";
    then each was fixed with a test that fails first. Same file.
20. **The scorecard: does the agents' work hold up?** (added 2026-12-28, roadmap K16, built that day; not ranked yet).
    One page a month: how much was right the first time, how much needed a later fix, and what happens when more
    agents run at once. And why a script alone would have blamed the wrong merges. Same file.
21. **One order, one merge into master** (added 2026-12-28, Mike's idea, not ranked yet; film after the first real order).
    The kitchen works like a company team: a feature branch per order, a task branch and a reviewed pull request per
    task, and one pull request into master. Checks run only on that last one, after they ate the month's free minutes.
    Same file.
