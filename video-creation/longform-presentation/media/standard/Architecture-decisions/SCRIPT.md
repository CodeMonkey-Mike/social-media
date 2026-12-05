# Architecture-decisions: SCRIPT

_The scripted standard video (`video-creation/longform-presentation/skills/script/script.md`) built on the doc
`livestream-batch-graph-ai-concepts.docx` (`C:\Users\mnede\Documents\Claude\system-design\livestream-batch-graph\`).
AI Engineering Simplified. Mike goes down the line through every concept in the livestream batch graph, in the doc's
order, and for each one says the decision, the alternative he considered and why he didn't pick it (Mike,
2026-12-03): "This is the architecture, and this is why I chose it." The point of the video: to be a good AI
engineer you have to be good at architecture, and you have to be able to explain your decisions. Every number and
every reason comes from `RESEARCH.md` in this folder (section 3 holds the reasons and where each was written down;
the 4 reasons no source states are listed under NOTES for Mike to confirm)._

| Setting | Value |
|---|---|
| project | Architecture-decisions |
| channel | AI Engineering Simplified |
| silence | 800 ms min-silence, 300 ms left between sentences (the track preset) |
| enhance speech | on |

_Silence and Enhance Speech confirmed by Mike on 2026-12-03, when the video was started. No extras named (no
vertical, short or YT post rows); he can ask for any of them later._

## PRODUCTION CONVENTIONS

The same tags as a long-form edited screenplay. This track uses 5 of them.

| Tag | Means |
|---|---|
| 🖥️ `[SCREENSHARE]` | spoken, on the screen share as filmed: the deck slide named in the note above it, with your webcam. Say it to the camera |
| 🗣️ `[COVER]` | spoken, while a card fills the whole frame. Your webcam is hidden, so you can read the line |
| 👤 `[FACE]` | spoken to the lens, on your full-camera OBS scene: switch to it before the line, back after it. The video centres your face. 3 face scenes in this video: the open, CH11 and the close |
| 🎬 `[SHOW]` | what is on screen for the `[COVER]` lines above it. It starts with the card's name from the CARDS table; a dot and a second word, as in `orchestrator.chose`, is the same card with a different part lit. Not spoken |
| 💬 `[NOTE]` | a note to you. Not spoken |

## CARDS

Decision cards share one layout: 3 rows, CHOSE, INSTEAD OF and BECAUSE, one row lit per state (NOTES, "The decision
card"). Every other card is a titled list, one row lit per state.

| id | kind | shows | states | numbers |
|---|---|---|---|---|
| system | chart-still | System-design chart, the whole system: ONE LIVESTREAM -> INTAKE (RE-ENCODE, VERTICALIZE, TRANSCRIBE) -> 3 LANES side by side: LONG-FORM, SHORTS (UP TO 8), POSTS -> THE QUEUE -> 7 PLATFORMS, and a small ONE PC, ONE COMMAND label under it; a dashed border around intake and the 3 lanes, labeled ONE BATCH, RUN BY THE BATCH GRAPH | | 3, 8, 7 |
| concepts | card | THE CONCEPTS: the doc's 17 rows in 2 columns, each with its tag as a colored chip: USED, PARTLY, BUILD-TIME, FUTURE, NOT USED | | 17 |
| orchestrator | card | THE DECISION: WHAT RUNS THE ORDER. INSTEAD OF: A CLAUDE CODE SESSION RUNNING EACH STEP BY HAND. BECAUSE: BATCHES ALMOST EVERY DAY · GATES SHEPHERDED BY HAND · WORK REDONE AFTER CRASHES · A LANE FORGOTTEN. CHOSE: LANGGRAPH, ONE STATEGRAPH, 16 NODES, ONE SHARED STATE, SAVED TO ONE SQLITE FILE | instead, because, chose | 16 |
| two-libraries | card | LANGCHAIN AND LANGGRAPH, 2 columns. LANGCHAIN: A TOOLBOX FOR CALLING A MODEL: MODEL WRAPPERS · PROMPT TEMPLATES · OUTPUT PARSERS · RETRIEVERS · CHAINS, ONE DIRECTION; under it NOT AN ORCHESTRATOR: NO LOOPING BACK · NO WAITING FOR A PERSON · NO CHECKPOINTS. LANGGRAPH: AN ORCHESTRATOR: SHARED STATE · ROUTING · FAN-OUT AND FAN-IN · GATES · CHECKPOINTS; under it NOT A MODEL LIBRARY: NO MODEL WRAPPERS OF ITS OWN · A NODE IS ANY PYTHON FUNCTION. Footer: SAME COMPANY · A CHAIN CAN RUN INSIDE A NODE · LANGCHAIN'S AGENTS RUN ON LANGGRAPH. `summary`: everything dimmed but a line across the bottom: LANGGRAPH = THE ORCHESTRATOR · A NODE = A STEP · LANGCHAIN = OPTIONAL, FOR STEPS THAT CALL A MODEL | langchain, not-langchain, langgraph, not-langgraph, summary | 2 |
| api-vs-agent | chart-still | System-design chart, 2 panels. CLAUDE API: NODE -> PROMPT -> MODEL -> ONE ANSWER, and NOTHING ELSE RUNS UNLESS YOU CODE IT. CLAUDE CODE, AN AGENT: NODE -> starts the agent -> a loop around the same API: READ FILES · RUN COMMANDS · PICK THE NEXT STEP -> RESULT. One panel lit per state | api, agent | 2 |
| langchain | card | 2 DECISIONS, 2 rows. `chain`: 1. WHAT RUNS THE ORDER: A CHAIN: STEP -> STEP -> STEP, ONE DIRECTION, beside MY PIPELINE: BRANCHES · FANS OUT · JOINS BACK · WAITS AT GATES -> A GRAPH. `nodes`: 2. WHAT RUNS INSIDE A NODE: THE PLAN: A LANGCHAIN CHAIN INSIDE THE POSTS LANE'S NODE -> THE LANE BECAME AN AGENT -> NOTHING TO WRAP. Under it, in code type: `import langgraph` lit, `import langchain` struck through | chain, nodes | 2 |
| topology | chart-still | System-design chart, 2 panels. SUPERVISOR: the graph in the middle, arrows out to the nodes, NODES NEVER CALL EACH OTHER. SWARM: agents in a ring passing control peer to peer. `supervisor`: the left panel lit, CHOSE. `swarm`: the right panel lit, NOT CHOSEN: THE ORDER IS KNOWN AND FIXED | supervisor, swarm | |
| one-pc | card | ONE PC, NO SERVER: PYTHON · ONE SQLITE FILE · WHISPER ON THE GPU · REMOTION · THE CHATGPT BROWSER. WHY: A SERVER WOULDN'T MAKE THE RENDERS FASTER · I REVIEW EVERY BATCH AT MY DESK | | |
| migration | card | THE DECISION: HOW TO MOVE TO IT. INSTEAD OF: A REWRITE. BECAUSE: EACH WAVE IS SMALL · EVERY LANE KEEPS WORKING · LIVE TESTING WAS THE BOTTLENECK. CHOSE: STRANGLER FIG, WRAP A PROVEN SCRIPT -> TEST IT ON A LIVE STREAM -> NEXT WAVE, THE OLD SCRIPT KEPT AS THE ROLLBACK | | |
| shape | chart-still | System-design chart of the batch graph's 16 nodes in a row. `segments`: one wrapper node opened up below it, its smaller segment graph cut -> verify_cut -> finalize -> verify_finalize, labeled ITS OWN PROCESS, RUNNABLE ALONE FOR A REPAIR and 2 LEVELS OF CHECKPOINTS. `lane3`: the posts lane as its own box off to the side, ITS OWN PROCESS, still running while the batch run stops at a GATE (EXIT CODE 2); join_lane3 and verify_batch lit. `posting`: past THE QUEUE at the end, a separate POSTING box, SEQUENTIAL · ONE ATTEMPT · NEVER RETRIED, outside the graph's border | segments, lane3, posting | 16, 2 |
| fanout | chart-still | System-design chart. `send`: lane2_build sends one Send per short, 4 copies of the subgraph clip_build (plan, images, image_check, build) run side by side at their own pace, meeting at lane2_build_join. `limits`: 4 SLOTS around the first 3 steps, 2 SLOTS around build, each a SEMAPHORE, and max_concurrency off to the side: ONE NUMBER PER RUN | send, limits | 4, 2 |
| state-context | chart-still | System-design chart, 2 boxes with a gap between them. GRAPH STATE: A PYTHON DICT, CHECKPOINTED TO SQLITE: PROGRESS, SETTINGS, RESULTS. MODEL CONTEXT: PER AGENT RUN, STARTS EMPTY: ITS DEFINITION · A PROMPT WITH FILE PATHS · THE FILES IT READS. In the gap: FILES ON DISK, the only thing that passes between agents. One part lit per state | state, context, files | |
| gates | chart-still | `terms`: 3 rows, IN THE LOOP (IT STOPS AND WAITS FOR ME), ON THE LOOP (IT ACTS, I WATCH AND CAN STEP IN), OUT OF THE LOOP (NO PERSON). `mine`: the shorts lane as a line of steps with the 2 GATES as stop signs (KEEP OR KILL EACH CLIP · APPROVE BEFORE RENDERING), everything after the second gate tagged ON THE LOOP, and POSTING tagged I START IT | terms, mine | 2 |
| interrupt | chart-still | System-design chart of a gate: gate_4b calls interrupt() -> THE RUN EXITS, CODE 2 -> I REVIEW -> --resume --approve 4b -> Command(resume=...) -> THE SAME THREAD CONTINUES AT THE GATE. Beside it, dimmed, BEFORE (AUGUST): THE SEGMENT ENDED, MY NEXT COMMAND WAS THE DECISION | | 4, 2 |
| earned | card | EARNED AUTONOMY: 43 OF 43 CLIPS KEPT AT GATE 1, THE LAST 2 PROMPT VERSIONS · 0 KILLED AT GATE 2 SINCE PROMPT VERSIONING · NEXT: GATE 2 BECOMES A REVIEW OF THE QUEUE | | 43, 2, 0 |
| evals | card | THE EVALS. `setup`: THE CLIP PICKER PROPOSES CLIPS -> 2 GATES: KEEP OR KILL -> EACH ONE A LABEL, ONE PER GATE (ALL THE LABELS = THE GROUND TRUTH). `metrics`: PRECISION = THE SHARE I KEPT OF ALL THE CLIPS IT PROPOSED · RECALL = THE SHARE IT FOUND OF ALL THE GOOD MOMENTS (MEASURED FROM MY NOTES ON WHAT IT MISSED). `record`: A TIMELINE SPLIT AT NOVEMBER 13: BEFORE, 168 LABELS, 20 BATCHES, REBUILT FROM THE GATE HISTORY + THE AGENT'S LOGS, NO PROMPT VERSION; AFTER, SAVED AT EACH GATE WITH THE MODEL + THE PROMPT VERSION; UNDER BOTH: 254 LABELS, 28 BATCHES. `numbers`: ONLINE EVAL (REAL BATCHES), 3 rows on the timeline, SAME MODEL, GATE 1: BEFORE EVALS 62 OF 75 (82.7%) · PROMPT V1 28 OF 28, RECALL 93.3% · CURRENT PROMPT 15 OF 15. `replay`: OFFLINE EVAL (A REPLAY): OLD TRANSCRIPT -> THE CLIP PICKER, NEW PROMPT -> THE CLIPS IT PROPOSES -> CHECKED AGAINST MY OLD LABELS. `noise`: THE DECISION card layout, INSTEAD OF: JUDGING A PROMPT BY HOW IT FEELS; BECAUSE: SAME PROMPT, SAME LIVESTREAM, 2 RUNS: 100% AND 83.3%, ONE CLIP I HAD KILLED. `others`: ONE EVAL · 1 OF 7 AGENTS · 2 SCORES · 2 WAYS (ONLINE, OFFLINE); under it THE OTHER 6 AGENTS: NO EVAL YET | setup, metrics, record, numbers, replay, noise, others | 2, 13, 168, 20, 254, 28, 62, 75, 82.7, 1, 93.3, 15, 100, 83.3 |
| guardrails | card | GUARDRAILS: 10, in 3 groups: 6 ON OUTPUTS · 4 ON ACTIONS · 0 ON INPUTS. `outputs`: ON OUTPUTS, 6 rows: A VALIDATOR PER FILE · 15% TIGHTEN CAP · THE IMAGE JUDGE · THE WRITING RULES (PERSONA LINT) · THE RENDER CHECKSUM (A QUEUED SHORT = THE LATEST RENDER) · THE FACT CHECK (A CLAIM IS VERIFIED, OR DROPPED). `actions`: ON ACTIONS, 4 rows: TOOL ALLOWLISTS · RETRY CAPS · ONE ATTEMPT PER POST · NO FALSE "DONE". `plain-code`: THE DECISION layout, INSTEAD OF: A GUARDRAIL FRAMEWORK; BECAUSE: MY RULES ARE SPECIFIC; CHOSE: PLAIN CODE, 8 OF 10 (THE OTHER 2 BY AN AGENT). `inputs`: ON INPUTS, 0: THE GAP, PROMPT INJECTION: THE POSTS AGENT READS THE WEB, RUNS SHELL COMMANDS, NO PERMISSION PROMPTS; FIX: TAKE AWAY ITS SHELL | outputs, actions, plain-code, inputs | 15, 10 |
| tests | card | TESTS (BUILD-TIME). `fakes`: THE REAL GRAPH, FAKE AGENTS, A FAKE IMAGE GENERATOR, A FAKE LOCK: 69 CHECKS, AROUND 15 S. `characterization`: RUN ON THE OLD CODE FIRST. `mutation`: 6 BREAKAGES, 6 CAUGHT. `crash`: KILLED MID-BUILD, RESUMED, FINISHED SHORTS NOT RUN AGAIN. `why`: THE DECISION layout, INSTEAD OF: UNIT TESTS + A COVERAGE NUMBER; BECAUSE: THE BUGS LIVE BETWEEN NODES. `ci`: MISSING: CI, EVERY TEST RUN BY HAND | fakes, characterization, mutation, crash, why, ci | 69, 15, 6 |
| harness | chart-still | System-design chart: a graph node -> `claude -p --agent clip-strategist` (CLAUDE CODE, HEADLESS) -> the agent reads the transcript and the skill docs -> returns a JSON PLAN -> CODE WRITES THE FILE -> THE VALIDATOR the next step uses. `spawn`: the whole chain lit. `why`: THE DECISION layout beside it, INSTEAD OF: A MODEL API CALL IN EACH NODE; BECAUSE: THE STEPS NEED TOOLS · ONE DEFINITION, 2 USES · CODE CHECKS THE RESULT | spawn, why | |
| agent-file | card | The Markdown file of an agent definition, clip-strategist.md, its header lines: model: fable · effort: max · tools: Read, Grep, Glob, Bash, and a line of its instructions under them. `definition`: the 4 parts labeled INSTRUCTIONS, MODEL, EFFORT, TOOLS. `boundary`: the tools line lit, NO WRITE TOOL: IT RETURNS JSON, CODE WRITES THE FILE | definition, boundary | 4 |
| harness-limits | card | THE HARNESS SHAPES THE DESIGN. `cutoff`: A TOOL CALL IS CUT OFF AT 10 MINUTES -> 146 MINUTES FOR ONE CLIP'S IMAGES -> IMAGE GENERATION MOVED INTO CODE. `fallback`: FABLE LIMIT HIT -> RESPAWN ONCE ON OPUS · API OVERLOADED -> WAIT 60 S, RESPAWN ONCE · NO SANDBOX YET | cutoff, fallback | 10, 146, 60 |
| routing | card | INFERENCE: A MODEL FOR EACH KIND OF WORK, 5 rows: JUDGMENT (CLIPS, TIGHTEN, POSTS) FABLE, MAX · VIDEO CODE OPUS, EXTRA-HIGH · IMAGE JUDGE OPUS, HIGH · TITLES AND CAPTIONS OPUS, MEDIUM · IMAGE PROMPT REWRITE SONNET, EXTRA-HIGH. `kinds`: all 5 rows. `one-model`: THE DECISION layout, INSTEAD OF: ONE MODEL FOR EVERYTHING; BECAUSE: IT WOULD USE UP THE WEEKLY LIMIT ON WORK THAT NEEDS NO JUDGMENT. `no-model`: the 5 rows dimmed, a 6th row lit under them: NO MODEL: CUTTING · RENDERING · QUEUEING | kinds, one-model, no-model | 5, 6 |
| workflow | chart-still | System-design chart, 2 panels. WORKFLOW: the graph's fixed line of nodes, an agent inside one node, THE ORDER IS IN CODE. AGENT LOOP: a model in a circle picking THE NEXT STEP?, one lane falling off with a red X, FORGOTTEN. `workflow`: the left panel lit. `agent-loop`: the right panel lit | workflow, agent-loop | |
| patterns | card | THE PATTERNS, ANTHROPIC'S "BUILDING EFFECTIVE AGENTS", 5 rows: PROMPT CHAINING (PICK -> CUT -> TIGHTEN -> BUILD, A CHECK BETWEEN EACH) · ROUTING (EACH KIND OF WORK TO ITS MODEL) · PARALLELIZATION (2 LANES SIDE BY SIDE, A RUN PER SHORT) · ORCHESTRATOR-WORKERS (THE GRAPH ROUTES) · EVALUATOR-OPTIMIZER (MAKE -> JUDGE -> REWRITE -> REMAKE, 2 ROUNDS MAX). One row lit per state | chaining, routing, parallel, orchestrator, evaluator | 5, 2 |
| one-agent | chart-still | System-design chart, ONE AGENT PER DECISION. `before`: one BUILDER box doing PLAN, MAKE IMAGES, JUDGE IMAGES, BUILD, with QUIT WHILE WAITING and NOBODY ELSE LOOKED under it. `after`: the 4 split up: BUILDER plans, CODE makes the images, THE IMAGE JUDGE checks them, BUILDER builds; a note NO REFLECTION: A SEPARATE JUDGE | before, after | 4 |
| more-patterns | card | 4 MORE CONCEPTS IN USE, 4 rows: STRUCTURED OUTPUT (A JSON PLAN, CODE VALIDATES IT) · DURABLE EXECUTION (CHECKPOINTS + EVERY NODE READS THE DISK FIRST) · MULTIMODAL (SPEECH IN, IMAGES OUT, THE IMAGE JUDGE READS THE PIXELS) · GROUNDING (CLAIM -> WEB CHECK -> VERDICT -> SOURCE). One row lit per state | structured, durable, multimodal, grounding | 4 |
| tracing | card | TRACING: NOT USED YET. `today`: A RUN LOG, EVERY NODE'S STATUS AND TIME · A LOG PER AGENT · CLAUDE CODE'S SESSION TRANSCRIPTS · THE DASHBOARD. `why-not`: LANGSMITH SEES THE GRAPH'S NODES; MY AGENTS ARE SEPARATE PROCESSES. `gap`: NO TOKENS, LATENCY OR COST PER CALL · NO ONE ID FROM A RUN TO ITS AGENTS; FIX: ONE RUN ID | today, why-not, gap | |
| memory | card | MEMORY: PARTLY. `today`: SHORT-TERM: THE THREAD'S STATE, CHECKPOINTED · LONG-TERM: FILES, THE EVALS RECORD AND THE BATCH REGISTRY. `next`: MISSING: WHAT EARLIER BATCHES COVERED, TOPICS ALREADY CLIPPED OR POSTED; LANGGRAPH'S STORE OR A PLAIN FILE | today, next | |
| rag | card | RAG: NOT USED. `why`: MY INPUTS ARE SMALL AND KNOWN: ONE TRANSCRIPT · ONE PERSONA FILE · THE SKILL DOCS -> EACH AGENT GETS EXACT PATHS. `retrieval`: RETRIEVAL THAT DOES HAPPEN: WEB SEARCH · AGENTS SEARCH FILES · 90-SECOND WINDOWS, READ WHOLE. `next`: WHERE IT WOULD FIT: MY PAST STREAMS AND POSTS, "HAVE I ALREADY SAID THIS?" | why, retrieval, next | 90 |
| mcp | card | MCP: NOT USED. `today`: TOOLS BUILT INTO CLAUDE CODE: READ · WRITE · EDIT · SEARCH · SHELL · WEB; FFMPEG, WHISPER, REMOTION, THE BROWSER CALLED FROM PYTHON. `next`: WHERE IT WOULD FIT: AN MCP SERVER, BATCH STATUS AND THE POSTING QUEUE AS TOOLS | today, next | |
| ontology | card | ONTOLOGY: NOT USED. `today`: CONTROLLED VOCABULARIES: ONE PERSONA FILE · A MISHEAR GLOSSARY ("CASPER" -> "KASPA") · FIXED PHASE NAMES · THE EVALS SCHEMA. `next`: WHERE IT WOULD FIT: COINS, PEOPLE AND TOPICS ACROSS STREAMS | today, next | |
| not-needed | card | NOT NEEDED HERE, 5 rows: STREAMING (IT RUNS IN THE BACKGROUND, NOBODY WATCHES) · A SERVER (ONE PC) · AGENT-TO-AGENT PROTOCOLS (AGENTS NEVER TALK) · BATCH API, SEMANTIC CACHING (A SUBSCRIPTION, NO REPEATED QUERIES) · LOAD TESTING (ONE BATCH AT A TIME) | | 5 |
| next | card | WHAT'S NEXT, IN ORDER OF PAYOFF, 12 rows. `top`: rows 1 to 3 lit: CLOSE THE PROMPT-INJECTION GAP · TRACING, ONE RUN ID · CI. `then`: rows 4 to 6: FEW-SHOT FROM THE EVALS RECORD · EARNED AUTONOMY AT GATE 2 · EVALS FOR THE OTHER AGENTS. `later`: rows 7 to 12: MEMORY ACROSS BATCHES · RAG OVER PAST STREAMS · SELF-CONSISTENCY, 2 OR 3 RUNS · PROPERTY AND GOLDEN-FRAME TESTS · A KNOWLEDGE GRAPH · AN MCP SERVER | top, then, later | 12, 3, 2 |

## CH1 - THE OPEN

💬 `[NOTE]` Start the recording on the full-camera scene. Switch to the screen share right after this line.
👤 `[FACE]` Claude can build you a LangGraph graph in an afternoon. It can't tell you why it should look that way. That's the engineer's job.
💬 `[NOTE]` On screen: the deck slide Architecture Decisions.
🖥️ `[SCREENSHARE]` So I'm going through every AI concept in a system I built, and for each one: what I chose, what I turned down, and why.
🖥️ `[SCREENSHARE]` Nowadays, a software engineer's job isn't about writing code. That's why the title "software engineer" is quickly becoming "AI engineer," and an AI engineer's role is architecture. It's about system design and knowing how to make the right decisions.
🗣️ `[COVER]` The system takes one of my livestreams and turns it into everything I publish from it: the long-form video, up to 8 vertical shorts, and the text and image posts.
🗣️ `[COVER]` One command runs it on one PC, and everything lands in a queue that I review before anything posts.
🗣️ `[COVER]` Everything I make from one livestream is a batch, and the graph that runs a batch is the batch graph.
🎬 `[SHOW]` system: a system-design chart of the whole system. One livestream, intake, the 3 lanes side by side, the queue, 7 platforms, with a dashed border around intake and the lanes: ONE BATCH, RUN BY THE BATCH GRAPH. It holds for all 3 lines.
🗣️ `[COVER]` Here's every concept, and whether this system uses it today, partly, or not yet. Let's go down the list.
🎬 `[SHOW]` concepts: the card THE CONCEPTS, the doc's 17 rows, each with its tag as a colored chip.

## CH2 - THE ORCHESTRATOR

🗣️ `[COVER]` The first decision is what runs the order. Before, I used Claude Code, Anthropic's coding agent, and a session ran each step by hand while I told it which one was next.
🎬 `[SHOW]` orchestrator.instead: the card THE DECISION, 3 rows: CHOSE, INSTEAD OF, BECAUSE. INSTEAD OF is lit: a Claude Code session running each step by hand.
🗣️ `[COVER]` I run this almost every day. Walking every batch through its gates by hand, and redoing work after a crash, was costing me hours.
🗣️ `[COVER]` Then, one day, a lane got forgotten. The intake step printed a reminder to start the posts lane, and the posts lane never started. I found an empty posts tab hours later.
🗣️ `[COVER]` A reminder in text can't keep a step from being forgotten. Only a program that owns the whole order can.
🎬 `[SHOW]` orchestrator.because: BECAUSE lights: batches almost every day, gates shepherded by hand, work redone after crashes, a lane forgotten.
🗣️ `[COVER]` So I chose LangGraph, a Python library for building a workflow as a graph: nodes are steps, edges decide what runs next, and the state is saved after every step.
🗣️ `[COVER]` It gave me state management: one shared state that every node reads and updates. And on top of that, checkpoints, human gates and conditional routing, all in plain Python, in one process, saved to one SQLite file, a database that's just a file on disk.
🎬 `[SHOW]` orchestrator.chose: CHOSE lights: LangGraph, one StateGraph, 16 nodes, one shared state, saved to one SQLite file.
🗣️ `[COVER]` Why not LangChain, its sister library? People mix these two up all the time, so here's what each one does, and what each one isn't.
🗣️ `[COVER]` LangChain is a toolbox of parts for calling a model: a wrapper for each model's API, prompt templates, parsers that turn the model's answer into data, and retrievers that pull in documents.
🗣️ `[COVER]` It also lets you join those parts into a chain. Data flows one way, from one step to the next, and then the chain ends.
🎬 `[SHOW]` two-libraries.langchain: the card LANGCHAIN AND LANGGRAPH, 2 columns. The LangChain column is lit: A TOOLBOX FOR CALLING A MODEL, its 4 parts, and CHAINS, ONE DIRECTION.
🗣️ `[COVER]` What LangChain isn't is an orchestrator. A chain can run steps side by side and pick a branch. But it can't loop back, it can't stop and wait for a person, and it doesn't save its progress, so a crash means starting over.
🎬 `[SHOW]` two-libraries.not-langchain: NOT AN ORCHESTRATOR lights under the LangChain column: no looping back, no waiting for a person, no checkpoints.
🗣️ `[COVER]` LangGraph comes from the same company, and it adds exactly those things: the shared state, the routing, the gates that wait for me, and the checkpoints, so a crash picks up from the last finished step.
🎬 `[SHOW]` two-libraries.langgraph: The LangGraph column lights: AN ORCHESTRATOR, shared state, routing, fan-out and fan-in, gates, checkpoints.
🗣️ `[COVER]` And what LangGraph isn't is a model library. It has no model wrappers of its own. A node is just a Python function, and the graph doesn't care what's inside it.
🗣️ `[COVER]` So they aren't rivals, they're layers. A LangChain chain can run inside a LangGraph node: the graph decides when that step runs, and the chain makes the model calls inside it.
🗣️ `[COVER]` And it works the other way too. LangChain has agents, and since its version 1, those agents run on LangGraph underneath.
🎬 `[SHOW]` two-libraries.not-langgraph: NOT A MODEL LIBRARY lights under the LangGraph column: no model wrappers of its own, a node is any Python function. The footer lights: SAME COMPANY · A CHAIN CAN RUN INSIDE A NODE · LANGCHAIN'S AGENTS RUN ON LANGGRAPH.
🗣️ `[COVER]` For me, that was 2 decisions. The first is what runs the order. My pipeline doesn't run one way. It branches, fans out into lanes that run side by side, joins back up, and stops at gates to wait for me. That takes a graph, not a chain.
🎬 `[SHOW]` langchain.chain: the card 2 DECISIONS. Decision 1 is lit, WHAT RUNS THE ORDER: a chain, step to step in one direction, beside my pipeline: branches, fans out, joins back, waits at gates, so A GRAPH.
🗣️ `[COVER]` The second is what runs inside a node. A node can call the Claude API, Anthropic's model service: you send a prompt, and you get one answer back. Nothing else happens unless you write the code for it.
🎬 `[SHOW]` api-vs-agent.api: a system-design chart, 2 panels. CLAUDE API is lit: a node, a prompt, the model, one answer, NOTHING ELSE RUNS UNLESS YOU CODE IT.
🗣️ `[COVER]` Or a node can start Claude Code, which is a whole agent. It calls that same API over and over, reading files, running commands and choosing its own next step.
🎬 `[SHOW]` api-vs-agent.agent: The CLAUDE CODE panel lights: a node starts the agent, a loop around the same API: read files, run commands, pick the next step, and around again until it returns a result.
🗣️ `[COVER]` LangChain is for the first kind of node. That was my plan for the posts lane: a LangChain chain inside its node, for the model calls. Then that lane became an agent too.
🗣️ `[COVER]` My nodes don't call the API, they start agents, so there's nothing for a model wrapper to wrap. More on that when I get to the harness.
🎬 `[SHOW]` langchain.nodes: Decision 2 lights, WHAT RUNS INSIDE A NODE: the plan, a LangChain chain inside the posts lane's node, then the lane became an agent, nothing to wrap. Under it, import langgraph lit and import langchain struck through.
🗣️ `[COVER]` So, in one line: LangGraph is the orchestrator, a node is a step, and LangChain is an optional toolbox for the steps that call a model.
🎬 `[SHOW]` two-libraries.summary: the card LANGCHAIN AND LANGGRAPH again, everything dimmed but the line across the bottom: LANGGRAPH = THE ORCHESTRATOR · A NODE = A STEP · LANGCHAIN = OPTIONAL, FOR STEPS THAT CALL A MODEL.
🗣️ `[COVER]` The graph is a supervisor: the nodes never call each other, the graph routes.
🎬 `[SHOW]` topology.supervisor: a system-design chart, 2 panels, SUPERVISOR and SWARM. The supervisor panel is lit, CHOSE.
🗣️ `[COVER]` The alternative is a swarm, where agents hand control to each other. My order is known and fixed, so nothing needs to negotiate who goes next.
🎬 `[SHOW]` topology.swarm: The swarm panel lights, NOT CHOSEN: THE ORDER IS KNOWN AND FIXED.
🗣️ `[COVER]` And it runs on one PC, with no server. A server wouldn't make my renders any faster, and I review every batch at my desk anyway.
🎬 `[SHOW]` one-pc: the card ONE PC, NO SERVER, the 5 things on it and the 2 reasons.
🗣️ `[COVER]` I didn't rewrite everything to get here. I wrapped one proven script at a time, tested it on a live stream, and kept the old script as the rollback.
🗣️ `[COVER]` That's the strangler fig pattern. Each step stays small, every lane keeps working in the middle of the move, and testing on real streams was the bottleneck anyway, not writing the code.
🎬 `[SHOW]` migration: the card THE DECISION, HOW TO MOVE TO IT: a rewrite turned down, the strangler fig chosen, and the 3 steps of a wave.

## CH3 - THE SHAPE OF THE GRAPH

💬 `[NOTE]` On screen: the deck slide The Shape Of The Graph.
🖥️ `[SCREENSHARE]` The next few decisions are about the shape of the graph itself.
🗣️ `[COVER]` Each mechanical stretch, like cutting the clips, is its own smaller graph, and a node in the batch graph runs it as a separate process. The alternative is one giant graph.
🗣️ `[COVER]` I went with small ones, because each can run alone to repair one batch. The cost is 2 levels of checkpoints to keep in my head.
🎬 `[SHOW]` shape.segments: a system-design chart of the batch graph's 16 nodes in a row. One wrapper node is opened up below it, its smaller segment graph, ITS OWN PROCESS, RUNNABLE ALONE FOR A REPAIR.
🗣️ `[COVER]` The posts lane runs as its own process, not as a branch of the graph. At a human gate, the batch run stops and exits. A branch inside it would stop too, and the posts would sit waiting on my review for no reason.
🎬 `[SHOW]` shape.lane3: The posts lane lights as its own box, still running while the batch run stops at a gate; join_lane3 and verify_batch light at the end.
🗣️ `[COVER]` Posting is outside the graph entirely. It has its own hard rules: one platform at a time, one attempt per post, and never an automatic retry, because a retry can post twice.
🎬 `[SHOW]` shape.posting: Past the queue, the separate POSTING box lights, outside the graph's border.
🗣️ `[COVER]` Each short gets its own run of a subgraph, fanned out with Send, LangGraph's way of running one node once per item.
🗣️ `[COVER]` Not 4 nodes in the main graph, because LangGraph runs in super-steps: parallel nodes share a step, and the next step waits for all of them. Every short would wait for the slowest one.
🎬 `[SHOW]` fanout.send: a system-design chart, lane2_build sending one Send per short, 4 copies of clip_build running at their own pace, meeting at lane2_build_join.
🗣️ `[COVER]` And I have 2 limits: 4 shorts preparing and 2 rendering. Those are semaphores in my code, counters that let only so many through, because LangGraph's max concurrency is one number per run.
🎬 `[SHOW]` fanout.limits: 4 SLOTS around the first 3 steps, 2 SLOTS around build, each a semaphore, and max_concurrency, ONE NUMBER PER RUN, off to the side.

## CH4 - STATE IS NOT CONTEXT

🗣️ `[COVER]` State and context aren't the same thing. The graph's state never goes into a model's context.
🗣️ `[COVER]` The state is a Python dictionary, checkpointed to SQLite: progress, settings and results.
🎬 `[SHOW]` state-context.state: a system-design chart, 2 boxes with a gap between them, GRAPH STATE and MODEL CONTEXT. The graph state box is lit.
🗣️ `[COVER]` Every agent starts with an empty context: its own definition, a prompt with file paths, and the files it reads.
🎬 `[SHOW]` state-context.context: The model context box lights.
🗣️ `[COVER]` Nothing carries over between agents. Every hand-off is a file on disk.
🗣️ `[COVER]` The alternative is passing the conversation from one agent to the next. I didn't, because I can open the file an agent wrote, like the clip plan with every short's start and end times, read it and fix it. And a lane that's only partly automated still works: a step that isn't automated yet is done by hand and writes the same file.
🗣️ `[COVER]` For the same reason, the checkpoint is only for resuming. The record I actually read is a plain JSON file.
🎬 `[SHOW]` state-context.files: FILES ON DISK lights in the gap, the only thing that passes between agents.

## CH5 - IN THE LOOP, ON THE LOOP

🗣️ `[COVER]` Human in the loop means the system stops and waits for my decision. On the loop means it acts on its own, and I watch and can step in. Out of the loop means no person at all.
🎬 `[SHOW]` gates.terms: 3 rows, IN THE LOOP, ON THE LOOP, OUT OF THE LOOP, each with its one-line meaning.
🗣️ `[COVER]` I'm in the loop at exactly 2 gates: keep or kill each raw clip, and approve the tightened clips before anything renders. Those are the 2 points where taste matters.
🗣️ `[COVER]` There's no gate between finishing, building and queueing, because the queue is already a review: every short waits there as pending.
🗣️ `[COVER]` So everything after the second gate is on the loop. A failed step is retried once, then I get a desktop notification. And nothing is out of the loop: nothing posts until I start a posting run.
🎬 `[SHOW]` gates.mine: the shorts lane as a line of steps, the 2 gates as stop signs, everything after the second gate tagged ON THE LOOP, and posting tagged I START IT.
🗣️ `[COVER]` The gates are real LangGraph interrupts. Before that, each segment just ended where I had to decide, and my next command was the decision.
🗣️ `[COVER]` Once one graph owned the whole batch, an interrupt fit better: the run stops at the gate, and later it resumes exactly there.
🎬 `[SHOW]` interrupt: a system-design chart of a gate: interrupt(), the run exits with code 2, I review, the resume command, and the same thread continues at the gate. BEFORE, AUGUST, dimmed beside it.
🗣️ `[COVER]` Moving a gate onto the loop has to be earned, and evals are the evidence. On the last 2 versions of the clip picker's prompt, I kept 43 of 43 clips at the first gate.
🗣️ `[COVER]` And since I started versioning that prompt, I haven't killed a single clip at the second gate. If that holds, and the gate isn't catching fixes the record doesn't show, the second gate becomes a review of the queue.
🎬 `[SHOW]` earned: the card EARNED AUTONOMY: 43 of 43 kept at gate 1, 0 killed at gate 2 since prompt versioning, and the next step.

## CH6 - EVALS

💬 `[NOTE]` On screen: the deck slide Evals. Rewritten 2026-12-04 after Mike recorded the first version ("overloaded with data and lacking an explanation"), then reworded for the ear and cold-read the same day. Re-record the whole chapter.
🖥️ `[SCREENSHARE]` Which brings me to evals. An eval measures how good the AI's decisions are, with numbers and not with a feeling. I have one eval in this system, and it's on one of my 7 agents.
🗣️ `[COVER]` Here's how it works in my system. One of my agents reads the livestream's transcript and proposes the clips that should become shorts. I call that agent the clip picker.
🗣️ `[COVER]` A clip is the raw cut from the livestream, and a short is the finished video made from it.
🗣️ `[COVER]` Then I review those clips at my 2 gates, and I keep or kill each one.
🗣️ `[COVER]` Every keep or kill is called a label. A label is my answer to one question. Should this clip be a short?
🗣️ `[COVER]` A clip gets one label at each gate it reaches. All of my labels together are called the ground truth, and an eval scores the clip picker against it.
🎬 `[SHOW]` evals.setup: the clip picker proposes clips, the 2 gates, KEEP or KILL on each clip, and each one becomes A LABEL.
🗣️ `[COVER]` The main score is precision, which is the share I kept of all the clips it proposed.
🗣️ `[COVER]` The other score is recall, which is the share it found of all the good moments in the livestream. When it misses a good moment, I write that down, and those notes are how I measure recall.
🎬 `[SHOW]` evals.metrics: PRECISION and RECALL light, one line each.
🗣️ `[COVER]` I added evals on November 13th. But I already had data from before that date.
🗣️ `[COVER]` The graph had been saving which clips I killed at each gate, and the clip picker's logs had every clip it proposed. I joined those 2 records and got 168 labels from 20 batches.
🗣️ `[COVER]` The clip picker works from a prompt. When I say the prompt, I mean everything that tells the clip picker what to do. That's its definition file, the 2 guides it reads, and the message the graph sends it. If I change any of those, it counts as a new version.
🗣️ `[COVER]` Those older labels are missing one thing. They don't say which version of the prompt was used.
🗣️ `[COVER]` So since November 13th, every label is saved the moment I make it, along with the model and the prompt version.
🗣️ `[COVER]` Today, with the older labels counted in, I have 254 labels over 28 batches.
🎬 `[SHOW]` evals.record: a timeline split at NOVEMBER 13. Before it: 168 LABELS, 20 BATCHES, REBUILT FROM THE GATE HISTORY AND THE AGENT'S LOGS, NO PROMPT VERSION. After it: SAVED AT EACH GATE, WITH THE MODEL AND THE PROMPT VERSION. Under both: 254 LABELS, 28 BATCHES.
🗣️ `[COVER]` So now I can compare the clip picker before November 13th with the clip picker since then. To keep it fair, I only count clips proposed by the same model, and I only count the first gate, because that's where I judge its choices.
🗣️ `[COVER]` Counted that way, before November 13th, the clip picker proposed 75 clips, and I kept 62 of them. That's a precision of 82.7%.
🗣️ `[COVER]` Since then, the prompt has had 2 versions. Between versions, I edit the prompt based on what it got wrong, like the reasons I killed clips and the moments it missed.
🗣️ `[COVER]` On the first version, I kept every clip it proposed, 28 out of 28. And it found 93.3% of the good moments, which is its recall.
🗣️ `[COVER]` On the current version, I've kept 15 out of 15.
🗣️ `[COVER]` Those are small numbers, so I treat them as a good sign and not as proof.
🗣️ `[COVER]` All of those scores come from real batches. Scoring real runs this way is called an online eval.
🎬 `[SHOW]` evals.numbers: ONLINE EVAL, REAL BATCHES, 3 rows on the same timeline: before November 13, 62 of 75, 82.7%; prompt version 1, 28 of 28, recall 93.3%; the current prompt, 15 of 15.
🗣️ `[COVER]` The other way to measure is called an offline eval. That means I test on saved data and not on a live batch. I do it with what I call a replay.
🗣️ `[COVER]` A replay works like this. I take the transcript of an old livestream, and I run the clip picker on it again with a new prompt.
🗣️ `[COVER]` Then I score the clips it proposes against the ground truth, which is the labels I already gave that livestream.
🎬 `[SHOW]` evals.replay: OFFLINE EVAL, A REPLAY: an old transcript, the clip picker with the new prompt, the clips it proposes, each checked against MY OLD LABELS.
🗣️ `[COVER]` Before I trusted a replay score, I wanted to know how much it moves by pure chance. So I ran the same prompt twice on the same livestream, and I checked the precision each time.
🗣️ `[COVER]` The first run scored 100%, because every clip it proposed was one I'd kept.
🗣️ `[COVER]` The second run scored 83.3%, because one of the clips it proposed was one I'd killed.
🗣️ `[COVER]` Nothing changed between those 2 runs. It was the same prompt and the same livestream, and the score still went from 100% down to 83.3%.
🗣️ `[COVER]` So on one livestream, if a new prompt moves the score by less than the gap between those 2 runs, I can't say it's better. It could just be luck.
🗣️ `[COVER]` That's why I measure. The alternative is judging a prompt change by how it feels, and a feeling would never catch that.
🎬 `[SHOW]` evals.noise: the decision layout: INSTEAD OF judging a prompt by how it feels, BECAUSE same prompt, same livestream, 2 runs: 100% and 83.3%.
🗣️ `[COVER]` So that's my one eval. It's on the clip picker, it has 2 main scores, and I run it 2 ways, online and offline.
🗣️ `[COVER]` My other 6 agents don't have an eval yet.
🎬 `[SHOW]` evals.others: the count lights: ONE EVAL, 1 OF 7 AGENTS, 2 SCORES, 2 WAYS. Under it: THE OTHER 6 AGENTS: NO EVAL YET.

## CH7 - GUARDRAILS

💬 `[NOTE]` Reworded for the ear on 2026-12-04, after the first take of this chapter. The facts are the same. Re-record it, or keep the first take and say so (then this chapter goes back to the wording you read).
🗣️ `[COVER]` Next is guardrails. A guardrail is a check or a limit that applies every single time the system runs. It blocks a bad result before it goes any further.
🗣️ `[COVER]` I have 10 guardrails. 6 of them check what the AI outputs, and 4 of them limit what an agent is allowed to do. None of them check what goes into a model, and I'll come back to that gap.
🗣️ `[COVER]` Here are the 6 on outputs. The first one is that every agent's answer ends up in a file, and the code that uses that file checks it first. If the file is wrong, the run stops right there.
🗣️ `[COVER]` The second one is a hard limit. One agent tightens each clip by cutting words, and my code only lets it cut 15% of the words at most.
🗣️ `[COVER]` The third one is an agent that I call the image judge. It looks at every generated image and fails the bad ones.
🗣️ `[COVER]` The fourth one checks every post against my writing rules before it goes into the queue.
🗣️ `[COVER]` The fifth one makes sure every short in the queue matches the latest render of that short, so an old file can't get posted.
🗣️ `[COVER]` And the sixth one is a fact check. A claim in a post has to be verified on the web. If it can't be, it gets dropped, made more general, or confirmed by me.
🎬 `[SHOW]` guardrails.outputs: the card GUARDRAILS: 10, in 3 groups: 6 ON OUTPUTS, 4 ON ACTIONS, 0 ON INPUTS. ON OUTPUTS is lit, its 6 rows lighting one by one: a validator per file, the 15% tighten cap, the image judge, the writing rules, the render checksum, the fact check.
🗣️ `[COVER]` Now the 4 on actions. A tool is one thing an agent can do, like reading a file or running a command. Each agent has its own short list of tools, and it can't use anything outside that list.
🗣️ `[COVER]` Every retry has a limit. And a post is never retried at all, because a retry could post it twice.
🗣️ `[COVER]` And the graph refuses to say a batch is done while any lane is still unfinished.
🎬 `[SHOW]` guardrails.actions: ON ACTIONS lights: tool allowlists, retry caps, one attempt per post, no false done.
🗣️ `[COVER]` 8 of those 10 guardrails are plain code that I wrote. The other 2, the image judge and the fact check, are done by an agent.
🗣️ `[COVER]` The alternative is a guardrail framework, which is a library of ready-made checks that you wrap around a model.
🗣️ `[COVER]` I didn't use one, because my rules are very specific. A rule like "cut 15% at most" or "no em dashes" is easy to write exactly in plain code.
🗣️ `[COVER]` I also don't run a toxicity filter, or a filter for personal data. This is my own public commentary, and I review it myself.
🎬 `[SHOW]` guardrails.plain-code: the decision layout: INSTEAD OF a guardrail framework, BECAUSE my rules are specific, CHOSE plain code, 8 OF 10.
🗣️ `[COVER]` Now the gap. I have 0 guardrails on inputs, which means nothing checks what goes into a model.
🗣️ `[COVER]` That matters most for the agent that writes my posts, which I'll call the posts agent. It reads web pages, it can run commands on my PC, and it runs without asking me for permission.
🗣️ `[COVER]` So a web page could hide an instruction in its text, and the posts agent might follow it. That attack is called prompt injection.
🗣️ `[COVER]` The cheapest fix is to take away the posts agent's ability to run commands.
🎬 `[SHOW]` guardrails.inputs: ON INPUTS lights: the gap, prompt injection, and the fix.

## CH8 - TESTS

💬 `[NOTE]` On screen: the deck slide Tests Are Not Evals. Reworded for the ear on 2026-12-04, after the first take of this chapter: re-record it, or keep the first take and say so.
🖥️ `[SCREENSHARE]` Tests are a different thing again. Evals measure the AI's judgment, and tests check that my own code works.
🗣️ `[COVER]` I have one main test. It runs the real graph from start to finish, but everything slow or expensive is swapped for a fake. So it uses fake agents and a fake image generator.
🗣️ `[COVER]` That's how it gets through 69 checks in around 15 seconds.
🎬 `[SHOW]` tests.fakes: the card TESTS, BUILD-TIME. The first row is lit: the real graph, the fakes, 69 CHECKS, AROUND 15 S.
🗣️ `[COVER]` At one point, I changed the step that builds the shorts. Before I changed it, I ran this test on the old code. That's called a characterization test. It records what the code already does, so I can tell if my change breaks it.
🎬 `[SHOW]` tests.characterization: RUN ON THE OLD CODE FIRST lights.
🗣️ `[COVER]` Then I broke the new code on purpose, in 6 different ways, to see if the test would notice. It caught all 6. That's called mutation testing, and I did it by hand.
🎬 `[SHOW]` tests.mutation: 6 BREAKAGES, 6 CAUGHT lights.
🗣️ `[COVER]` The test also kills a run in the middle of a build, and then resumes it. It checks that the shorts that were already finished don't get built a second time.
🎬 `[SHOW]` tests.crash: KILLED MID-BUILD, RESUMED lights.
🗣️ `[COVER]` The alternative is the usual approach, which is a unit test for every function, plus a coverage number that says how much of the code the tests reach.
🗣️ `[COVER]` I didn't do that, because the bugs I worry about aren't inside one function. They happen between the steps.
🗣️ `[COVER]` I mean things like the order the steps run in, the limits on what runs at the same time, and resuming after a crash. Only a run of the real graph shows me those.
🎬 `[SHOW]` tests.why: the decision layout: INSTEAD OF unit tests and a coverage number, BECAUSE the bugs live between nodes.
🗣️ `[COVER]` What's missing is CI, which stands for continuous integration. That means the tests run automatically every time I commit code. Right now, I run each test by hand.
🎬 `[SHOW]` tests.ci: MISSING: CI lights.

## CH9 - THE HARNESS

💬 `[NOTE]` Reworded for the ear on 2026-12-04, after the first take of this chapter: re-record it, or keep the first take and say so.
🗣️ `[COVER]` Next is the harness. A harness is the program that runs an agent. It calls the model over and over, it gives the agent its tools, and it controls what the agent is allowed to do.
🗣️ `[COVER]` I have one harness, Claude Code, and it runs all 7 of my agents. Earlier I called Claude Code an agent. To be exact, Claude Code is the program, and each of my agents is a definition that it runs.
🗣️ `[COVER]` The graph starts Claude Code from a command, with no window, and that's called running it headless. It's the same way the graph starts any other program, like ffmpeg, which is a command-line tool for editing video.
🎬 `[SHOW]` harness.spawn: a system-design chart: a graph node, the command claude -p --agent clip-strategist, the agent reading files, a JSON plan, code writing the file, and the validator the next step uses. The whole chain is lit.
🗣️ `[COVER]` A definition is just a Markdown file with 4 parts. It has the agent's instructions, its model and the list of tools it can use. The fourth part is its effort level, which sets how hard the model thinks.
🎬 `[SHOW]` agent-file.definition: the agent definition file clip-strategist.md, its header lines, the 4 parts labeled.
🗣️ `[COVER]` When the graph runs an agent headless, nobody is there to approve what it does. So that list of tools is the only limit on the agent.
🗣️ `[COVER]` That's why the clip picker isn't given the tool for writing files. It returns its answer as JSON, and my code writes the file.
🎬 `[SHOW]` agent-file.boundary: The tools line lights: NO WRITE TOOL.
🗣️ `[COVER]` The alternative to a harness is to call the model's API directly inside each node.
🗣️ `[COVER]` I didn't do that, because these steps need tools. They read files, they run ffmpeg, and they write the code that renders a video. One answer from an API can't do any of that.
🗣️ `[COVER]` There's a second reason too. Each agent is defined once, and that same definition works when I use the agent myself and when the graph runs it.
🎬 `[SHOW]` harness.why: the decision layout beside the chart: INSTEAD OF a model API call in each node, BECAUSE the steps need tools, one definition with 2 uses, and code checks the result.
🗣️ `[COVER]` The harness also shaped my design. Claude Code stops any single use of a tool after 10 minutes.
🗣️ `[COVER]` Each short has its own generated images. They're made with ChatGPT, in a browser, one at a time, and a short's images take longer than 10 minutes.
🗣️ `[COVER]` An agent used to run that step, so it kept getting cut off and restarted. One time, one short's images took 146 minutes.
🗣️ `[COVER]` So I moved image generation out of the agent and into plain code, where nothing cuts it off.
🎬 `[SHOW]` harness-limits.cutoff: the card THE HARNESS SHAPES THE DESIGN. The cutoff row is lit: 10 MINUTES, 146 MINUTES, MOVED INTO CODE.
🗣️ `[COVER]` There are usage limits too. I have a weekly limit on Fable, which is Anthropic's strongest model. When I hit that limit, the agent restarts once on Opus, which is the next model down.
🗣️ `[COVER]` And when Anthropic's API is overloaded, the agent waits 60 seconds and restarts once.
🗣️ `[COVER]` There's one more gap here. My agents run directly on my PC and not in a sandbox, which is a sealed-off environment that limits what a program can touch. I haven't closed that gap yet.
🎬 `[SHOW]` harness-limits.fallback: The fallback row lights: the Fable limit, the overload wait, no sandbox yet.

## CH10 - INFERENCE

🗣️ `[COVER]` Next is inference, which just means running a model. I don't use one model for everything.
🗣️ `[COVER]` Work that needs judgment, like proposing clips, runs on Fable, the strongest model. Work that's mostly writing code, like the code that renders a video, runs on Opus.
🎬 `[SHOW]` routing.kinds: the card INFERENCE: A MODEL FOR EACH KIND OF WORK, 5 rows, each kind of work with its model and effort.
🗣️ `[COVER]` If I ran the strongest model on everything, I'd use up my weekly limit on work that doesn't need judgment.
🎬 `[SHOW]` routing.one-model: the decision layout: INSTEAD OF one model for everything, BECAUSE it would use up the weekly limit on work that needs no judgment.
🗣️ `[COVER]` And work like cutting and rendering doesn't use a model at all. It's plain code.
🎬 `[SHOW]` routing.no-model: a 6th row lights under the 5: NO MODEL, cutting, rendering, queueing.

## CH11 - A WORKFLOW, NOT AN AGENT

💬 `[NOTE]` Switch OBS to the full-camera scene for the next line, then back to the screen share.
👤 `[FACE]` My system is a workflow, not an autonomous agent. The order is fixed in code, and each agent only decides inside its own step.
🗣️ `[COVER]` The alternative is an autonomous agent, which is a loop where a model decides what the next step is.
🗣️ `[COVER]` I didn't build it that way, because I already lost a lane when nothing in code fixed the order. Back then, a Claude Code session ran the steps, and one lane never got started.
🎬 `[SHOW]` workflow.agent-loop: a system-design chart, 2 panels, WORKFLOW and AGENT LOOP. The agent loop panel is lit, one lane falling off with a red X.
🗣️ `[COVER]` So in my system, the order lives in the graph, and no model can skip a step.
🎬 `[SHOW]` workflow.workflow: The workflow panel lights: the fixed line of nodes, an agent inside one node, THE ORDER IS IN CODE.
🗣️ `[COVER]` Inside that workflow, I use 5 patterns. They come from a guide by Anthropic called Building Effective Agents.
🗣️ `[COVER]` The first pattern is prompt chaining, where each step's output feeds the next step. Mine goes pick, cut, tighten, build, and there's a check between each step. That's a pattern inside my graph, not a LangChain chain.
🎬 `[SHOW]` patterns.chaining: the card THE PATTERNS, 5 rows. PROMPT CHAINING is lit.
🗣️ `[COVER]` The second pattern is routing. Here, that doesn't mean the graph choosing the next node. It means sending each kind of work to the model that fits it, which I just covered under inference.
🎬 `[SHOW]` patterns.routing: ROUTING lights.
🗣️ `[COVER]` The third pattern is parallelization, which means running things side by side. The shorts and the posts run at the same time, and each short gets its own run.
🎬 `[SHOW]` patterns.parallel: PARALLELIZATION lights.
🗣️ `[COVER]` The fourth pattern is orchestrator-workers. One orchestrator hands out the work, and the workers never talk to each other. In my system, the graph is the orchestrator and the agents are the workers. It's the same idea as the supervisor I described earlier.
🎬 `[SHOW]` patterns.orchestrator: ORCHESTRATOR-WORKERS lights.
🗣️ `[COVER]` The fifth pattern is evaluator-optimizer, where one step makes something and another step judges it. My images work that way.
🗣️ `[COVER]` The images are generated, and then the image judge checks them. Each failed image gets a rewritten prompt and gets made again. That check-and-remake loop runs 2 times at most.
🎬 `[SHOW]` patterns.evaluator: EVALUATOR-OPTIMIZER lights.
🗣️ `[COVER]` I also follow one rule, which is one agent per decision. Here's where that rule came from.
🗣️ `[COVER]` My builder agent used to do 4 jobs by itself. It planned the short, made the images, judged those images, and built the video.
🗣️ `[COVER]` One time, it quit while it was waiting on the browser that makes the images. And nobody else ever looked at its images, because it was judging its own work.
🎬 `[SHOW]` one-agent.before: a system-design chart, ONE AGENT PER DECISION. BEFORE is lit: one builder box doing all 4 jobs.
🗣️ `[COVER]` Now each job is its own step. The builder plans in one step and builds in another. My code runs the image browser, and the image judge checks the images.
🗣️ `[COVER]` That's also why I don't use reflection, which is when an agent critiques its own draft. I'd rather have a separate judge do that job.
🎬 `[SHOW]` one-agent.after: AFTER lights: the 4 jobs split up, and NO REFLECTION: A SEPARATE JUDGE.
🗣️ `[COVER]` There are 4 more concepts on my list that this system already uses, so I'll go through them quickly.
🗣️ `[COVER]` The first is structured output. Every agent's answer is JSON in a fixed shape, and my code validates that JSON before the next step uses it.
🎬 `[SHOW]` more-patterns.structured: the card 4 MORE CONCEPTS IN USE, 4 rows. STRUCTURED OUTPUT is lit.
🗣️ `[COVER]` The second is durable execution, which means a run can survive a crash. The checkpoints are one half of that. The other half is that every node checks what's already on disk before it does any work. So after a crash, I just run the batch again, and the finished work gets skipped.
🎬 `[SHOW]` more-patterns.durable: DURABLE EXECUTION lights.
🗣️ `[COVER]` The third is multimodal, which means the system works with more than text. Speech comes in through Whisper, which is OpenAI's speech-to-text model, and it runs on my own GPU.
🗣️ `[COVER]` The images are made with ChatGPT, in a browser that my code drives. And the image judge looks at the actual pixels of every image.
🎬 `[SHOW]` more-patterns.multimodal: MULTIMODAL lights.
🗣️ `[COVER]` The fourth is grounding, which means checking claims against a real source. That's the fact check from my guardrails, where the posts agent looks up every claim on the web before it writes it.
🎬 `[SHOW]` more-patterns.grounding: GROUNDING lights.

## CH12 - TRACING

💬 `[NOTE]` On screen: the deck slide Not Yet.
🖥️ `[SCREENSHARE]` Now the things I don't use yet, or only partly, and why.
🗣️ `[COVER]` The first one is tracing. Tracing means recording every step of a run, so you can see what happened, how long it took and what it cost.
🗣️ `[COVER]` I don't use a tracing tool. I don't use LangSmith, which is LangChain's tracing service. And I don't use OpenTelemetry, which is the open standard for traces.
🗣️ `[COVER]` What I have is logs. Every run of the graph writes a row with each node's status and time. Every agent has its own log. And Claude Code saves each agent's full session.
🎬 `[SHOW]` tracing.today: the card TRACING: NOT USED YET. TODAY is lit: the run log, a log per agent, the session transcripts, the dashboard.
🗣️ `[COVER]` So why not LangSmith? It would trace the nodes of my graph. But my agents run as separate processes, so the steps inside an agent wouldn't show up there anyway.
🎬 `[SHOW]` tracing.why-not: WHY NOT LANGSMITH lights.
🗣️ `[COVER]` This is a real gap, though. A model's text is counted in tokens. For each model call, I can't see how many tokens it used, how long it took, or what it cost.
🗣️ `[COVER]` And there's no single ID that connects a run to its nodes and its agent sessions. For tracing, adding that one ID is where I'd start.
🎬 `[SHOW]` tracing.gap: THE GAP lights, and the fix, ONE RUN ID.

## CH13 - MEMORY

🗣️ `[COVER]` Next is memory. There are 2 kinds, and I have a basic version of both.
🗣️ `[COVER]` Short-term memory is what the system remembers while it works on one batch. For me, that's the graph's state, which is saved after every step.
🗣️ `[COVER]` Long-term memory is what it keeps after a batch is done. For me, that's files on disk, like the record of my labels and the list of every batch.
🎬 `[SHOW]` memory.today: the card MEMORY: PARTLY. TODAY is lit: short-term and long-term.
🗣️ `[COVER]` What's missing is any memory of what my earlier batches covered. The system doesn't know which topics I've already clipped or posted, so a new livestream can repeat them.
🗣️ `[COVER]` LangGraph has a feature for this called the Store, which keeps data across runs. Or I could just use a plain file.
🎬 `[SHOW]` memory.next: MISSING lights: what earlier batches covered.

## CH14 - RAG

🗣️ `[COVER]` Next is RAG, and I don't use it. RAG stands for retrieval-augmented generation. It means you search a collection of documents, and you hand the best matches to the model along with the question.
🗣️ `[COVER]` That collection is usually a database of embeddings, which are numbers that capture the meaning of a piece of text.
🗣️ `[COVER]` I don't need RAG, because my inputs are small and I know exactly what they are. It's one transcript, one file that describes my voice, and a few guides. So each agent just gets the exact file paths.
🎬 `[SHOW]` rag.why: the card RAG: NOT USED. WHY is lit: small, known inputs, exact paths.
🗣️ `[COVER]` Some retrieval still happens. The posts agent searches the web, and the agents search and read files on their own.
🗣️ `[COVER]` One more thing can look like RAG. The transcript is split into 90-second windows, which is called chunking, and RAG systems split their documents the same way. But my agents read every window in full, and nothing gets searched, so it isn't RAG.
🎬 `[SHOW]` rag.retrieval: RETRIEVAL THAT DOES HAPPEN lights.
🗣️ `[COVER]` Where RAG would help me is across my past livestreams and posts. I could ask it, "have I already said this?" That's the same gap I described under memory, and RAG is a second way to close it.
🗣️ `[COVER]` And every batch's transcript is already saved, so the data is there.
🎬 `[SHOW]` rag.next: WHERE IT WOULD FIT lights.

## CH15 - MCP

🗣️ `[COVER]` Next is MCP, which I also don't use. MCP stands for Model Context Protocol. It's a standard way to plug a tool or a data source into a model.
🗣️ `[COVER]` My agents don't need it, because their tools are built into Claude Code. They can read, write and edit files, search, run commands and use the web.
🗣️ `[COVER]` Everything else is a program that my Python code calls directly. That's ffmpeg, Whisper, the browser that makes the images, and Remotion, which renders video from React code.
🎬 `[SHOW]` mcp.today: the card MCP: NOT USED. TODAY is lit: the built-in tools, and the outside systems called from Python.
🗣️ `[COVER]` Where MCP would fit is checking on the system. I could build an MCP server that offers the batch status and the posting queue as tools. Then I could ask Claude about them in a normal chat session.
🎬 `[SHOW]` mcp.next: WHERE IT WOULD FIT lights.

## CH16 - ONTOLOGY

🗣️ `[COVER]` Next is ontologies and knowledge graphs. Both are a formal map of the things in your field and how they relate to each other. I don't have one.
🗣️ `[COVER]` The closest thing I have is controlled vocabularies, which are fixed lists of approved terms. One file is the single source for my voice, my brand terms, my topics and my writing rules.
🗣️ `[COVER]` A glossary fixes the words that transcription gets wrong, before any agent reads them. For example, my livestreams are about crypto, and transcription keeps writing the coin Kaspa as Casper, like the ghost. The glossary changes it back.
🗣️ `[COVER]` And every clip moves through a fixed list of stage names, so all my tools agree on what stage a clip is in.
🎬 `[SHOW]` ontology.today: the card ONTOLOGY: NOT USED. TODAY is lit: the controlled vocabularies.
🗣️ `[COVER]` A real knowledge graph would connect the coins, the people and the topics I talk about, across all my livestreams. I could use it to pick clips and to link related posts.
🎬 `[SHOW]` ontology.next: WHERE IT WOULD FIT lights.

## CH17 - NOT NEEDED

🗣️ `[COVER]` And there are some things my system doesn't need at all.
🗣️ `[COVER]` I don't use streaming, which is showing a model's answer word by word as it's written. Nobody is watching the answers arrive, because the whole thing runs in the background.
🗣️ `[COVER]` I don't run a server, because it all fits on one PC. And I don't use agent-to-agent protocols, because my agents never talk to each other.
🗣️ `[COVER]` I don't use what model providers call a batch API. That's where you send many requests at once and get the answers later, at a lower price.
🗣️ `[COVER]` And I don't use semantic caching, where a question that's close to an old one gets the saved answer.
🗣️ `[COVER]` Both of those cut the cost of model calls. But I'm on a subscription, and nothing in my system asks the same question twice.
🗣️ `[COVER]` And I don't load test, because the system only runs one batch at a time.
🎬 `[SHOW]` not-needed: the card NOT NEEDED HERE, 5 rows, each with its reason. It holds for all 7 lines.

## CH18 - WHAT'S NEXT

💬 `[NOTE]` On screen: the deck slide What's Next.
🖥️ `[SCREENSHARE]` So here's what I'd do next, in order of payoff.
🗣️ `[COVER]` First, I'd close the prompt-injection gap, by taking command access away from the posts agent.
🗣️ `[COVER]` Second, I'd add tracing, with one run ID that follows a batch from the graph into every agent.
🗣️ `[COVER]` Third, I'd set up CI, so the tests run on every commit.
🎬 `[SHOW]` next.top: the card WHAT'S NEXT, 12 rows. Rows 1 to 3 are lit.
🗣️ `[COVER]` After those, I'd put my past labels into the clip picker's prompt as examples. That technique is called few-shot prompting.
🗣️ `[COVER]` Then there's the second gate, where I approve the tightened clips. I'd turn it into a quick review of the queue, as long as the evals keep backing that up. And I'd build evals for my other agents.
🎬 `[SHOW]` next.then: Rows 4 to 6 light.
🗣️ `[COVER]` Further out, I'd add memory across batches, and RAG over my past livestreams.
🗣️ `[COVER]` I'd also try running the clip picker 2 or 3 times and only keeping the clips that those runs agree on.
🗣️ `[COVER]` And at the end of the list are more kinds of tests, a knowledge graph and an MCP server.
🎬 `[SHOW]` next.later: Rows 7 to 12 light.

## CH19 - THE CLOSE

💬 `[NOTE]` Switch OBS to the full-camera scene for the next line, then back to the screen share for the last one.
👤 `[FACE]` Every concept here was a decision. Anyone can show you an architecture. A good AI engineer can tell you why, and what they turned down.
💬 `[NOTE]` On screen: a plain end screen, the deck background with the channel name only (as additional-nodes).
🖥️ `[SCREENSHARE]` If you want to see more of this system, check out this playlist right here. This is AI Engineering Simplified, everything you need to know to become a better AI engineer.

## NOTES

- **ON HOLD (Mike, 2026-12-04, end of day): "i think i am going to abandon this video. it is too long. i will probably
  break it down into smaller videos per chapter. but i will decide that tomorrow."** Nothing more is built or recorded
  from this script until he decides. If it is split: every smaller video needs its own foundation first (what the
  system is, then what he has and how many, then the detail), and the CH1 + CH2 recording is already a cut spine
  (`spine/Architecture-decisions part1 EDIT.mp4`, 6:03).

- **Reasons to confirm at the script gate.** The video is about YOUR reasons, so these 3 lines say a reason that no
  source wrote down before today (`RESEARCH.md` section 3, rows marked CONFIRM). Keep, reword or replace each:
  1. CH2, LangChain, the second half only. The first half, a chain runs one way and the pipeline doesn't, is YOUR
     reason, from the July LangGraph conversation ("it's not linear"). Still inferred: "My nodes don't call a model
     API, they start agents, so there's nothing for a model wrapper to wrap." (Recorded: the July plan put LangChain's
     `ChatAnthropic` in the posts lane; that lane became the lane3-drafter agent, and only `langgraph` is imported.)
  2. CH7, guardrails as plain code: "I didn't use one, because my rules are very specific. A rule like 'cut 15% at
     most' or 'no em dashes' is easy to write exactly in plain code."
  3. CH8, no unit tests or coverage number: "the bugs I worry about aren't inside one function. They happen between
     the steps ... Only a run of the real graph shows me those."
  (The 4th, CH10's local Whisper, went with CH10's cut to 3 lines, Mike 2026-12-04: "maybe Chapter 10 inference might be
  unnecessary... decrease the size of it, maybe by 75%". Whisper is now introduced in CH11.)
  Partly inferred, flagged for a look: CH10's "I'd use up my weekly limit on work that doesn't need
  judgment" (recorded: the builder's image work "ran at its expensive tier", and the weekly Fable limit is
  the constraint).
- **The order is the doc's.** Sections 1 to 16 of the concepts doc, in order: LangGraph (CH2, CH3), state vs context
  (CH4), in / on the loop (CH5), evals (CH6), guardrails (CH7), testing (CH8), harness (CH9), inference (CH10),
  workflow patterns with multimodal and grounding (CH11), tracing (CH12), memory (CH13), RAG (CH14), MCP (CH15),
  ontology (CH16), not needed (CH17), worth considering next (CH18). Four decisions from the architecture doc ride
  along because they are the clearest "I chose X over Y": the strangler fig and Python (CH2), the segment graphs,
  Lane 3 as its own process and posting outside the graph (CH3).
- **The decision card.** One shared layout for every "this or that" moment: 3 rows, CHOSE, INSTEAD OF, BECAUSE, the
  lit row full bright and the others dim. Used whole by `orchestrator` and `migration`, and as one state of `evals`,
  `guardrails`, `tests`, `harness` and `routing`. It is the video's visual signature: the thesis, drawn.
- **Numbers re-pulled 2026-12-03** (`RESEARCH.md` section 4). The doc said 251 eval rows and 40 of 40 on 2026-12-01;
  batch 70x has added rows since: 254 labels (the record's verdicts) over 28 batches, 43 of 43 on the last 2 prompt versions. Re-pull on
  the recording day (`clip_evals.py score`) and rebuild `evals` and `earned` if a batch lands in between.
- **The 2nd gate:** one clip WAS killed there once (`silver`, 2026-09-11, before prompt versions were recorded), so
  the line says "since I started versioning that prompt", never "ever".
- **No crypto-channel detail.** "Casper" to "Kaspa" (CH16) is the one crypto word, as an example of a mishear fix;
  no channel names, no coins as content.
- **Scenes:** 3 face scenes (CH1 open, CH11, CH19 close), 8 screen-share lines (2 in CH1, then CH3, CH6, CH8, CH12, CH18, CH19),
  everything else a card: 11 system-design chart stills and 22 cards (33 in all; the `inference` card went with CH10's cut). No animated charts and no whiteboard (none named
  at the start).
- **The deck slides for the screen-share lines** (built with the cards; painted into the deck area after the cue if
  recorded over an empty one, the additional-nodes way): Architecture Decisions (CH1), The Shape Of The Graph (CH3),
  Evals (CH6), Tests Are Not Evals (CH8), Not Yet (CH12), What's Next (CH18), and a plain end screen, the deck
  background with the channel name only (CH19).
- **The look:** dark mode, as the last LangGraph videos (additional-nodes: "We seem to be doing a lot of these
  LangGraph videos in dark mode"). Confirm at the card build.
- **Runtime:** around 5,420 spoken words (`skills/script/spoken_text.py`, 2026-12-04, after the rewording, the cold
  read's fixes and the count-first openers). At around 3 words a second that's around 30 minutes; at livestream-aws's
  pace (935 words in 6:28, around 2.4) around 38. This length is why the video is on hold (top of NOTES). It was around 3,600
  words (20 to 25 minutes) before CH6 to CH19 were reworded for the ear: those chapters went from 2,040 to around 3,580
  words, because every term now gets its own sentence and every number its setup. The longest: CH2 around 760 (Mike
  asked for the full LangChain and LangGraph explanation, 2026-12-03: "even if we make this chapter an extra minute or
  two long, I think it's worth it"), CH6 around 730 (he asked for the date, what was recorded before it and the
  before / after), CH11 around 580. CH10 is around 70 (he cut it by 75%, 2026-12-04). Every concept stays in (Mike: "go
  down the line through every concept"); if it reads long, the clean split is 2 videos at CH12 ("Now the things I
  don't use yet"). Over LinkedIn's 10 minutes, so the LinkedIn version is a cut at a real ending
  (`video-creation/skills/linkedin-cut/linkedin-cut.md`), standard for this channel's FINALs.
- **Spoken names:** lane2_build is "lane 2 build", clip_build is "clip build", join_lane3 is "join lane 3",
  max_concurrency is "max concurrency", ffmpeg is "F F mpeg", SQLite is "sequel lite" (say it your way; the cue
  matches by words).
- **Terms introduced on first mention** (`RESEARCH.md` section 5): a batch and the batch graph (CH1, Mike's ask: "even
  I needed some clarity about that word"), Claude Code, LangGraph, SQLite, LangChain (prompt
  templates, output parsers, retrievers, chains), the Claude API, Send,
  super-steps, semaphores, interrupts (by what they do), precision and recall, guardrail framework, prompt
  injection, characterization test, mutation testing, CI, the harness, ffmpeg, Fable and Opus, Whisper, reflection,
  an eval, a label, the ground truth, online and offline evals, a clip against a short, the clip picker, the image
  judge, the posts agent, a guardrail, effort level, a sandbox, tokens, chunking, controlled vocabularies, streaming,
  a batch API, few-shot prompting,
  LangSmith, OpenTelemetry, RAG and embeddings, MCP, Remotion, ontology and knowledge graph, semantic caching.
- **What is recorded, and from which wording (2026-12-04).** CH1 to CH5: recorded, the script is as you read it.
  CH6: recorded once, rewritten at your ask, to RE-RECORD. CH7, CH8, CH9: recorded, then reworded for the ear with the
  rest ("from Chapter 6 onward"): re-record them, or keep your takes and say so, and those 3 chapters go back to the
  wording in `SCRIPT.before-readability-rewrite.md` (the script as it stood before the rewording; kept until the spine
  is cued). CH10 to CH19: not recorded yet. Still owed from part 1: the CH1 line "One command runs it on one PC ..."
  (no take), and "Anthropic's coding agent" in CH2's first line (left out of the take).
- **Written for the ear, and the cold read (2026-12-04; `skills/script/script.md`, "Written for the ear").** CH6 to CH19
  were reworded so each line can be said and followed cold: the subject first, one idea per sentence, the setup before
  the number, every term in its own sentence, one name for one thing (the clip picker PROPOSES clips; a clip is the raw
  cut, a short the finished video; labels and the ground truth, never verdicts; the image judge; the posts agent;
  "livestream", never "stream"). Round 1 of the cold read (`_qa/cold-read/report-1.md`): 3 lines lost (the 75 clips
  against the 168 labels, "on the same model", "Casper" to "Kaspa" said aloud) and 19 stumbles, all fixed; it also
  caught 2 lines that contradicted each other ("every agent writes its answer to a file" against "my code writes the
  file") and a sandbox promised as "on my to-do list" that CH18's list does not carry. Round 2 (`report-2a.md`, `report-2b.md`): CH11 to CH19 nothing lost; CH6 to CH10
  one line lost (CH9 used "definition" before explaining it; the chapter was reordered) and the stumbles, all fixed. A
  third read of CH6 to CH10 was started and stopped when the video went on hold: run it before any of them is recorded. The lint's 5 "written for the eye" WARNs are all lines of CH2 to CH4, recorded.
- **The point first (Mike, 2026-12-04: "it seems we like to beat around the bush without getting straight to the point
  ever").** Each chapter about something you HAVE opens with what you have and how many: CH6 "I have one eval in this
  system, and it's on one of my 7 agents"; CH7 "I have 10 guardrails" (6 on outputs, 4 on actions, 0 on inputs; 8 plain
  code, 2 done by an agent), now listing all 10 (the render checksum and the fact check were not spoken before; CH11's
  grounding line points back to the fact check); CH8 "I have one main test"; CH9 "I have one harness, Claude Code, and it
  runs all 7 of my agents". The chapters about what you don't use already opened that way. Counts: `RESEARCH.md` section 4.
- **Recording:** a hotkey for each OBS scene (full camera, screen share). Switch in the pause between lines, never
  mid-word: the cue step fails a `[FACE]` line that is not on the full-camera scene.
