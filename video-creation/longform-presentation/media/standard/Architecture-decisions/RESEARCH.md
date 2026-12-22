# Architecture-decisions: RESEARCH

_The only source of facts and numbers for the video "every AI concept in the livestream batch graph: what I chose,
what I didn't, and why" (AI Engineering Simplified, longform-presentation format 4, SCRIPTED). Written 2026-12-03.
Every figure a card prints or Mike says comes from here. The base document is
`C:\Users\mnede\Documents\Claude\system-design\livestream-batch-graph\livestream-batch-graph-ai-concepts.docx`
(checked against the code on 2026-12-01; called "CONCEPTS" below). The reasons come from its sister
`livestream-batch-graph-architecture.docx` ("ARCH", section 11 is the decision list), `ORCHESTRATOR-PLAN.md` (the
dated design record, "PLAN") and `linkedin-automation/langgraph-conversation-transcript.md` (the 2026-07-23 strategy
conversation, "CONV"). The live numbers were re-pulled from the code and the evals record on 2026-12-03._

## 1. What the video is

- **The thesis (Mike, 2026-12-03):** "in order to be a good AI engineer, you need to be good at architecture, and you
  need to explain why you make those certain decisions." Every concept is said as: this is the decision, the
  alternative was this, I didn't choose it because of X, Y and Z.
- **The hook's source (CONV, "Aside, what does the engineer do if Claude writes the code?"):** "Claude can write
  LangGraph boilerplate. But whether the graph structure actually matches your constraints ... that's design."
- **The order:** the concepts doc's own order, sections 1 to 16 (Mike: "go down the line through every concept").
- **Channel rules:** present with authority, never as a co-beginner (`video-creation/ai-engineering/ai_channel_plan.md`);
  every product or service term introduced on first mention (`script.md`, Rules); no em dashes; numbers as digits.
- **The series on this system** (live): clip-evals (U26NDilqCDo), langgraph-updates (qYn6c4tOLiw), livestream-aws
  (joUlFD5Xe3A), additional-nodes (W0tmEWRnqr0). This video names none of them by title.

## 2. The system (ARCH sections 1 to 3, the code)

| Fact | Value | Source |
|---|---|---|
| What goes in | one livestream recording, often around an hour | ARCH 2.1 |
| What comes out | the long-form video with its silences removed; up to 8 vertical shorts (captions, sound effects, b-roll images); text and image posts (tweets, threads, X polls, YouTube posts and polls, Instagram images) | ARCH 1 |
| Lanes | 3: long-form, shorts, posts. Shorts and posts are siblings off one transcript and run in parallel | ARCH 3.1 |
| Platforms | 7: X, Instagram, Facebook, TikTok, Rumble, BitChute, YouTube | ARCH 2.1 |
| Where it ends | the posting queue (`schedule-tweets/data/*.json`); posting is a separate process with its own human approval | ARCH 1, 11.12 |
| Where it runs | one Windows PC: Python, a SQLite checkpointer, Whisper on the GPU, Remotion, a Playwright-driven ChatGPT browser | ARCH 1 |
| One command | `run.py batch --source "<recording>"` | ARCH 3.4 |
| Nodes in the batch graph | 16 (`build_batch_graph`, `batch_graph.py` line 1739: intake, register, launch_lane3, lane2_select, lane2_cut, gate_4b, lane2_tighten_plan, lane2_tighten, gate_2nd, lane2_finish, lane2_build, clip_build, lane2_build_join, lane2_publish, join_lane3, verify_batch) | code, read 2026-12-03 |
| Lane 3 graph | 3 nodes: draft, repurpose, visual_qa, its own process | `batch_graph.py` line 1882 |
| Agents in the graph | 7: clip-strategist, tighten-strategist, lane3-drafter, remotion-builder, image-gen, visual-qa, publish-meta-author | `batch_graph.py` `spawn_agent` calls, 2026-12-03 |
| The concept list | 17 concepts "at a glance", each with its tag (below); state vs context (CONCEPTS section 2) is not a row there, it is said in its own chapter | CONCEPTS "At a glance" |

The 17 at-a-glance rows and their tags, as CONCEPTS prints them: LangGraph (used), human in the loop (used: 2 gates),
human on the loop (used), evals (used), guardrails (used; inputs future), testing (build-time), harness (used),
inference (used), workflow patterns (used), multimodal (used), grounding (used), memory (partly), tracing (future),
RAG (future), MCP (future), ontology / knowledge graph (future), fine-tuning (not used).

## 3. The decisions, the alternatives and the reasons

Each row: what was chosen, what was not, and the reason AS RECORDED. "Recorded" = written in a source before this
video. Rows marked **CONFIRM** carry a reason this script supplies that no source states; they are listed again in
`SCRIPT.md` NOTES for Mike to confirm or replace at the script gate.

| # | Decision | Alternative | Reason | Source |
|---|---|---|---|---|
| 1 | LangGraph StateGraph as the orchestrator (2026-07-23) | a Claude Code session driving each step by hand (the status quo) | daily batches (Mike: "I do this almost every day, multiple times a day"), gates shepherded by hand, crash re-renders. LangGraph gives a supervisor topology, checkpointing, interrupts and conditional edges in plain Python, in-process, with a SQLite file | ARCH 11.1; PLAN "Phase 2 direction chosen"; CONV "Do I actually need this?" |
| 2 | one graph owns all 3 lanes (the batch graph, 2026-09-10) | lanes started by hand from the reminder an intake step printed | batch `kaspa`, 2026-09-09/10: the intake step printed a reminder to start Lane 3; Lane 3 never started; the posts tab sat empty for hours. "Advisory text cannot keep a lane from being forgotten; only a graph that owns the whole DAG can." Also 2026-08-12: a finished build sat an hour, the next command lived only in a report | ARCH 2.2; PLAN "Batch orchestrator BUILT" |
| 3 | no LangChain | (a) LangChain chains (LCEL) as the orchestrator; (b) LangChain's chat-model and tool wrappers inside the nodes (CONV suggested `ChatAnthropic` for the drafting lane) | (a) Mike's own reason (CONV Topic 1, his words: "I'd use LangGraph because there's so much going on and it's not linear"): LCEL runs one direction; the pipeline fans out, rejoins, routes and pauses at gates. (b) only `langgraph` is imported; the drafting lane became the lane3-drafter agent, and the nodes spawn Claude Code agents as subprocesses, so there is no model call in a node for a wrapper to wrap. **CONFIRM (b) only** (the fact is recorded; the "nothing to wrap" reason is inferred from it) | CONCEPTS 1 "Not used"; CONV Topic 1 |
| 4 | supervisor topology (nodes never call each other) | a swarm (peers hand control to each other) or hierarchical teams | "Your pipeline order is known and fixed, there's no dynamic reasoning about should we do shorts or repurpose first"; "peers never spawn peers" | CONV Topic 3; ARCH 4.3; PLAN "Execution model" |
| 5 | one PC, one process per batch, no server | a server / LangGraph Platform | "Your bottlenecks aren't CPU or memory ... A beefy server doesn't speed any of that up"; "you're not trying to be fully headless" (he hand-approves); the trade-off recorded: "no server and no cluster" | CONV "Local vs server"; ARCH 11.1; CONCEPTS 15 |
| 6 | strangler-fig migration (2026-08-02): wrap each proven script, port to Python, bless on a live stream, old script frozen as the rollback | a rewrite | each wave is small, each lane keeps working mid-migration because files on disk are the contract, and live verification, not translation, was the bottleneck | ARCH 11.2; PLAN |
| 7 | Python everywhere except Remotion (2026-07-23) | the old JavaScript scripts | one language for the graph, the tools and the browser automation; Remotion stays TypeScript because Remotion has no alternative | ARCH 11.13 |
| 8 | a supervisor over small segment graphs | one giant graph | each segment can be run alone for a repair, with its own checkpoint and resume; trade-off: 2 levels of checkpoints to reason about | ARCH 11.3 |
| 9 | Lane 3 (posts) as a concurrent, detached process | a branch of the batch graph | at a Lane 2 gate the batch run exits (interrupt, exit code 2), and a branch inside it would stop too; as its own process Lane 3 keeps going while the person reviews; `join_lane3` + `verify_batch` make it impossible to forget | ARCH 11.7 |
| 10 | posting outside the graph | posting nodes | posting has its own hard rules (sequential, one attempt, never an automatic retry, since a retry can post twice) and its own human approval; the graph ends at the queue | ARCH 11.12 |
| 11 | a subgraph per short, fanned out with `Send` (2026-11-27) | 4 nodes in the batch graph / thread pools inside one node | LangGraph runs in super-steps; with 4 fanned-out nodes every short would wait for the slowest one at every step | ARCH 7.3 |
| 12 | 2 semaphores in code | `max_concurrency` | 2 different limits (4 shorts in plan / images / image check, 2 builds); `max_concurrency` is one number per run | ARCH 7.4 |
| 13 | files on disk as the hand-off; graph state never in a model's context; each agent starts empty | graph state / a conversation carried from agent to agent | people and agents read files, a half-automated lane still works, recovery by hand is possible; the checkpoint is only for resuming; `batches.json` stays the human-readable truth | ARCH 9.1, 11.4; CONCEPTS 2; CONV "Two sources of truth" |
| 14 | exactly 2 human gates (keep or kill each raw clip; approve the tightened clips before any rendering) | more gates / no gates | "Keep a person in charge of taste, at the two points where taste matters"; no gate between finish, build and publish because "staging to the queue is the hand-off for review, and posting is approved separately" | ARCH 2.3, 8.1; PLAN 2026-08-12 |
| 15 | literal LangGraph interrupts at the gates (2026-09-10) | August 2026: each segment ended where a person had to decide, and the next command was the decision | once one graph owned the whole batch, an interrupt fit better: one thread per batch, the run stops at the gate and resumes exactly there | ARCH 8.3 |
| 16 | evals on the clip picks: every keep and kill a label, with the prompt version and the model | judging a prompt change by impression | "a prompt change is judged against human verdicts, not against an impression"; two runs of one prompt differ by up to around 17 points on one batch | ARCH 10; `clip-evals.md` "First noise runs" |
| 17 | guardrails as plain code | a guardrail framework (NeMo Guardrails, Guardrails AI, Llama Guard) | the fact: "checks are plain code". **CONFIRM** the reason the script gives: the rules are specific to this pipeline (a 15% cap, no em dashes, a checksum against the current render), and plain code states them exactly | CONCEPTS 5 "Not used" |
| 18 | no moderation classifier, no PII filter | either | "the persona rules and Mike's review instead"; "the content is public commentary" | CONCEPTS 5 |
| 19 | the main test runs the real graph with fakes; characterization first; mutation by hand | unit tests per function, a test runner and a coverage number | the fact: "plain scripts, exit 0 = pass; no pytest, no coverage number". **CONFIRM** the reason the script gives: the failures that matter are between the nodes (order, locks, resume), which only a run of the real graph shows | CONCEPTS 6; ARCH 7.7 |
| 20 | Claude Code headless as the harness, agents as nodes | a model API call inside each node | the steps need tools (reading files, running ffmpeg, writing Remotion code); the same agent definitions work in an interactive session and in the graph; the consumer's validator checks the result | ARCH 11.5 |
| 21 | image generation in code, not in an agent (2026-11-23) | the agent running the generator | the agent ran it in a tool call the CLI cuts off at 10 minutes, so Chrome restarted every few images: 146 minutes for one clip | ARCH 6.5; CONCEPTS 7 |
| 22 | one agent per decision (2026-11-17); a separate judge, no reflection | the builder planning, making, judging and building alone | it once quit while waiting for the image browser, nobody else ever looked at its images, and the image work ran at its expensive tier | ARCH 6.5; CONCEPTS 9 "Reflection" |
| 23 | routing by slice: judgment Fable/max, Remotion code Opus/extra-high, image judge Opus/high, titles Opus/medium, prompt rewrite Sonnet/extra-high | one model for everything | "Judgment gets the strongest model; execution gets the effort the code needs; anything with nothing to decide is plain code"; the weekly Fable limit is the constraint (a subscription) | ARCH 11.6; CONCEPTS 8 |
| 24 | images from the ChatGPT browser on the subscription | an image API (GPT Image 2 through Higgsfield) | the browser runs on the existing subscription at no extra cost; the API spends credits on every image. Trade-off: one browser is the bottleneck | ARCH 11.11 |
| 25 | Whisper medium, local, on the GPU | a cloud transcription API | the fact is recorded; no reason is. **CONFIRM** the reason the script gives: nothing to pay per hour of audio, and the recording never leaves the PC | CONCEPTS 8 |
| 26 | no fine-tuning | fine-tuning | "prompts plus evals do the job; too few labels; a subscription model" | CONCEPTS 8 |
| 27 | a workflow (order fixed in code), not an autonomous agent | an agent loop where a model chooses the next step | "a model choosing the next step is how a lane got forgotten before" | CONCEPTS 9 |
| 28 | no tracing tool (run logs, agent logs, Claude Code transcripts instead) | LangSmith / OpenTelemetry | "LangSmith would trace the graph's nodes; the agents are subprocesses, so their inner steps need Claude Code's own telemetry or its transcripts"; the gaps are recorded as gaps | CONCEPTS 10 |
| 29 | no cross-batch memory yet | LangGraph's Store or a plain file | recorded as future only, no reason given. The script states it as the next step, with no "why not yet" | CONCEPTS 11 |
| 30 | no RAG | embeddings + a vector store | "the inputs are small and known (one transcript, the persona file, the skill docs), so each agent gets exact paths" | CONCEPTS 12 |
| 31 | no MCP | MCP servers | "Tools are built in: Read, Write, Edit, Bash, Grep, Glob, WebSearch, WebFetch"; "Outside systems are called from Python: ffmpeg, Whisper, Remotion, Playwright" | CONCEPTS 13 |
| 32 | controlled vocabularies, no ontology | a formal ontology / a graph database | recorded as fact; the script gives none beyond what each vocabulary does | CONCEPTS 14 |
| 33 | not needed: streaming, a server, A2A, batch API / semantic caching, load testing | each | "a batch job; nobody watches tokens arrive"; "one PC, one process per batch"; "agents never talk to each other"; "subscription inference; no repeated queries"; "one batch at a time" | CONCEPTS 15 |

## 4. Numbers (every one a card prints or Mike says)

| Figure | Value | Source / how to re-pull |
|---|---|---|
| Shorts per livestream | up to 8 | ARCH 1 |
| Platforms | 7 | ARCH 2.1 |
| Lanes | 3 | ARCH 3.1 |
| Batch graph nodes | 16 | `batch_graph.py` `build_batch_graph`, 2026-12-03 |
| Agents | 7 | `batch_graph.py`, 2026-12-03 |
| Concepts on the at-a-glance card | 17 | section 2 |
| Human gates | 2 | ARCH 8.1 |
| Kaspa incident | 2026-09-09/10 (September) | ARCH 2.2 |
| LangGraph chosen | 2026-07-23 (July) | PLAN |
| Build that sat unrun | 1 hour, 2026-08-12 | ARCH 2.2 |
| Shorts in prep at once | 4 (`PREP_WORKERS_DEFAULT = 4`) | `batch_graph.py` line 920 |
| Builds at once | 2 (`--max-builders` default 2) | `batch_graph.py` line 908 |
| Image-check rounds | 2 at most (`BROLL_QA_ROUNDS = 2`) | `batch_graph.py` line 916 |
| Tighten target / ceiling | around 10% / 15% hard of the words | ARCH 5; `validate_tighten_plan` |
| Retry caps | 2 image rounds, 1 respawn, 1 re-drive | CONCEPTS 5 |
| Overload wait | 60 s then respawn once (`API_OVERLOAD_WAIT_S = 60`) | claude-toolkit `plugins/headless-agent/scripts/headless_agent.py` line 59 |
| Tool-call cutoff | 10 minutes | ARCH 6.5 |
| One clip's images before the move to code | 146 minutes | ARCH 6.5 |
| Image time | around 5 minutes an image | ARCH 11.11 |
| Browser busy | 3.9 hours of a 4 hour 38 minute build (one batch) | ARCH 11.11 |
| Evals record | 257 rows = 254 verdicts + 3 "missed" notes, 28 batches | `video-creation/livestream-repurpose/evals/clip-verdicts.jsonl`, counted 2026-12-03 (CONCEPTS said 251 rows on 2026-12-01; batch 70x added rows since) |
| Evals added, before / after | built 2026-11-13 (commit 3e5adff8 "Add the eval score layer for the clip-strategist"; `clip-evals.md` "Built 2026-11-13"). BEFORE: 168 labels from 20 batches (2026-09-11 to 2026-11-09), `"source":"seed"`, rebuilt once by `seed_verdicts.py` from the strategist logs (what it proposed) + the checkpoint database (which clip numbers were deleted at each gate); no prompt version, no recall. SINCE: 86 labels from 8 batches (81 recorded at the gates + 5 repair rows), first live batch `peach` 2026-11-16, every row with the model and the prompt version. 168 + 86 = 254. "62 of 75" = the seeded Fable picks (the same model as everything since; the 16 Opus-fallback picks are a different model and left out). Replay "every pick was a clip I'd kept" = every JUDGED pick (a pick matching no labeled clip is not scored) | `clip-verdicts.jsonl` counted 2026-12-04; `clip-evals.md` "The backfill (2026-11-13)" |
| How many evals | ONE: one agent is evaluated (the clip-strategist), against one set of labels. 3 scores from the gate record (selection precision at gate 4b, final precision after the 2nd gate, recall) and 2 ways to run it: ONLINE (scored on real batches, from the labels at the gates) and OFFLINE (a replay on a saved transcript). 8 replay runs so far (2 on each of 4 batches). The other 6 agents have none | `clip-evals.md` "The score"; `evals/scores.jsonl` (`replays: 8`), 2026-12-04 |
| How many guardrails | 10, as CONCEPTS section 5 groups them: 6 ON OUTPUTS (a validator on every agent's file; the 15% tighten cap; the image judge, an LLM as judge; the persona lint on every post; the md5 match of a queued short against the current render; grounding, an unverified claim dropped / made general / confirmed) + 4 ON ACTIONS (tool allowlists; retry caps; one attempt per post; no false "done") + 0 ON INPUTS. 8 are plain code; 2 are done by an agent (the image judge, and the fact check in the posts agent's instructions). The doc lists them and never adds them up. "A validator on every agent's file" is one kind with several validators in code (`validate_plan` cut_topics.py:69, `validate_tighten_plan` tighten_clips.py:163, `validate_lane3_plan` queue_writer.py:148, ...); the md5 check is `shorts_graph.py` verify_publish; the fact-check rule is `.claude/agents/lane3-drafter.md` "Fact-check FIRST" | CONCEPTS 5; the code, read 2026-12-04 |
| How many agents, tests, harnesses | 7 agents, 1 of them with an eval; ONE main test (`scripts/check-lane2-build.py`, the real graph on fakes, 69 checks; CONCEPTS 6 lists the other kinds); ONE harness (Claude Code, headless) running all 7 agents | section 2; CONCEPTS 6, 7 |
| A label per gate | a clip gets one label at each gate it reaches: the 168 seeded labels are 93 at gate 4b + 75 at the 2nd gate, so "168 labels" and "75 clips" count different things. The before / after figures (62 of 75, 28 of 28, 15 of 15) are gate 4b only, Fable only | `clip-verdicts.jsonl` (`source: seed`, by `gate`), counted 2026-12-04 |
| Newest prompt (`6d47dd516fd7`) | 15 of 15 kept at gate 4b, 3 batches (evaa-again, evaa-ath, 70x) | `clip_evals.py score`, 2026-12-03 |
| Prior prompt (`57ecbf267a8c`) | 28 of 28 kept, 5 batches; recall 93.3% (2 batches with notes) | same |
| Last 2 prompt versions together | 43 of 43 kept at gate 4b | 28 + 15 |
| Before prompt versions were recorded | 62 of 75 kept, 82.7% (16 batches, Fable) | same |
| Opus as the Fable fallback | 12 of 16 kept, 75% (2 batches) | same |
| 2nd-gate kills | 1 ever: batch `silver`, clip 6, 2026-09-11, before prompt versions were recorded. 0 since prompt versioning (8 batches, 43 clips). CONCEPTS' "no clip has ever been killed at the 2nd gate" is slightly off; the script says "since I started versioning that prompt" | `clip-verdicts.jsonl`, 2026-12-03 |
| Noise between 2 runs of one prompt | 0 to 16.7 points of precision on one batch: "treat a difference smaller than about 17 points on one batch as noise". The 2 runs that differed most: 100% and 83.3% on `kaspa-cocktails` and on `stock-market` (prompt `57ecbf267a8c`, fable/max); the 83.3% run picked a clip Mike had killed. The script says the 2 scores, not "points" | `clip-evals.md`, "First noise runs" (2026-11-13); `clip_evals.py` `noise_table` over `evals/replays/*--r1.json` / `--r2.json`, run 2026-12-03 |
| The build check | 69 checks, around 15 s | ARCH 7.7 |
| Deliberate breakages | 6, all caught | ARCH 7.7 |
| Transcript windows | 90 seconds | CONCEPTS 2, 12 |
| Fallback eval era | Opus 75% vs Fable 82.7% "in the same era" | CONCEPTS 8 |
| Build time (not said; context) | evaa-pieverse around 9 hours for 5 shorts with one pool; nvidia 3 h 28 min for 4 shorts after prep and builds were split | ARCH 12 |

## 5. Terms (first-mention introductions, one plain sentence each)

| Term | The plain sentence the script uses |
|---|---|
| LangGraph | a Python library for building a workflow as a graph: nodes are steps, edges decide what runs next, and the state is saved after every step |
| StateGraph | LangGraph's graph class |
| LangChain | LangGraph's sister library: a toolbox of parts for calling a model (a wrapper for each model's API, prompt templates, parsers that turn the answer into data, retrievers that pull in documents), joined into chains where data flows one way. Not an orchestrator: a chain can run steps side by side and pick a branch (RunnableParallel, RunnableBranch) but can't loop back, wait for a person, or checkpoint. LangGraph has no model wrappers of its own; a node is any Python function. Since v1 (October 2025), LangChain's `create_agent` runs on LangGraph underneath, and LangGraph's prebuilt `create_react_agent` is deprecated in its favor. Sources: https://blog.langchain.com/langchain-langgraph-1dot0 , https://docs.langchain.com/oss/python/releases/langchain-v1 (read 2026-12-03); CONV Topic 1 |
| Claude API | Anthropic's model service: send a prompt, get one answer back; nothing else runs unless you code it. Claude Code is an agent that calls the same API in a loop with tools (read files, run commands, pick its next step) |
| SQLite | a database that's just one file on disk |
| Claude Code | Anthropic's coding agent; headless = run with no window, from a command |
| ffmpeg | the command-line video tool |
| Remotion | a library that renders video from React code |
| Whisper | OpenAI's speech-to-text model |
| Fable, Opus, Sonnet | Anthropic's models; this system treats Fable as the strongest (judgment), Opus next, Sonnet as the fast one |
| super-step | LangGraph's unit of parallel work: nodes running in parallel share one, and the next waits for all of them |
| `Send` | LangGraph's way to run one node once per item, each with its own input (map-reduce) |
| semaphore | a counter that lets only so many through at once |
| interrupt | LangGraph's pause: the run stops at the node and resumes there later |
| precision / recall | precision = the share of its picks kept; recall = the share of the good moments it found (from the "missed" notes) |
| the prompt (CH6) | everything that steers the clip-strategist, versioned together: `.claude/agents/clip-strategist.md`, `skills/topic-finding/SKILL.md`, `skills/clip-selection-dashboard/SKILL.md` and the message template the graph sends; the version = the first 12 characters of a SHA-1 over the 4 hashes (`clip_evals.py` `PROMPT_FILES` + `prompt_info`, read 2026-12-03). `persona.json` is left out on purpose |
| an eval | a measure of how good the AI's decisions are, with numbers |
| a label / the ground truth | a label = Mike's keep or kill on one clip at one gate (his answer to "should this clip be a short?"); the ground truth = all the labels together, what the eval scores against. Never "verdict" in speech |
| online eval / offline eval | online = scored on real (production) runs; offline = tested on saved data with known answers before it goes live. Here: the gate labels on real batches are the online eval, a replay is the offline one. Standard terms: https://docs.langchain.com/langsmith/evaluation-concepts (read 2026-12-04) |
| a clip / a short | a clip = the raw cut from the livestream; a short = the finished video made from it |
| the clip picker / the image judge / the posts agent | the spoken names of the clip-strategist, the image judge (visual-qa on the b-roll images, Opus/high) and the lane3-drafter. One name each, through the whole script |
| effort level | how hard the model thinks (a line of an agent's definition) |
| tokens | how a model's text is counted |
| a sandbox | a sealed-off environment that limits what a program can touch |
| chunking | splitting a text into pieces (here 90-second windows) |
| controlled vocabularies | fixed lists of approved terms |
| streaming | showing a model's answer word by word as it is written (said this way so it is not confused with a livestream) |
| a batch API | sending many requests at once and getting the answers later at a lower price ("what model providers call a batch API": not Mike's batch) |
| few-shot prompting | putting worked examples in the prompt (here: past labels) |
| prompt injection | an instruction planted in content a model reads, which the model then follows |
| guardrail framework | a library of ready-made checks that wraps a model |
| characterization test | a test run on the old code first, to pin down what it already does |
| mutation testing | breaking the code on purpose to prove the test fails each time |
| CI | continuous integration: the tests run on every commit |
| LangSmith | LangChain's tracing service |
| OpenTelemetry | the open standard for traces |
| RAG | retrieval-augmented generation: search a store for the best passages and hand them to the model |
| embeddings / vector store | text turned into numbers so similar passages can be found; the database that holds them |
| MCP | the Model Context Protocol, a standard way to plug a tool or a data source into a model |
| ontology / knowledge graph | a formal map of the things in a domain and how they relate |
| A2A | agent-to-agent protocols, for agents that talk to each other |
| semantic caching | reusing a model's answer to a question that means the same as an earlier one |
| "Building effective agents" | Anthropic's guide to agent and workflow patterns (prompt chaining, routing, parallelization, orchestrator-workers, evaluator-optimizer) |

## 6. Do not air

- No platform names, URLs or channel names of the crypto channel beyond what the system does (the crypto channel's
  details stay off this channel; the pipeline's existence is the content).
- No claim that the build step is faster: the scheduling did not change (additional-nodes rule).
- Not "no clip has ever been killed at the 2nd gate" (one was, 2026-09-11, `silver`).
- No per-call cost or token figures: none are measured (that is the tracing gap).
- CH16 says once that the livestreams "are about crypto" and names "the coin Kaspa" as the mishear example (a listener hears "Casper" and "Kaspa" as one word otherwise). Nothing more about the crypto channel.
- Not "a sandbox is on my to-do list": the CONCEPTS next list (CH18's 12 rows) does not carry it. CH9 says "I haven't closed that gap yet".
