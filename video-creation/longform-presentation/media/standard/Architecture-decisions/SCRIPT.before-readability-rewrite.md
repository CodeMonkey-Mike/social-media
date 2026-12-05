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
| evals | card | THE EVALS. `setup`: THE CLIP PICKER PROPOSES CLIPS -> 2 GATES: KEEP OR KILL -> EACH ONE A LABEL (THE GROUND TRUTH). `metrics`: PRECISION = THE SHARE OF ITS PICKS I KEPT · RECALL = THE GOOD MOMENTS IT MISSED, FROM MY NOTES. `record`: A TIMELINE SPLIT AT NOVEMBER 13: BEFORE, 168 LABELS, 20 BATCHES, REBUILT FROM THE GATE HISTORY + THE AGENT'S LOGS, NO PROMPT VERSION; AFTER, SAVED AT EACH GATE WITH THE MODEL + THE PROMPT VERSION; UNDER BOTH: 254 LABELS, 28 BATCHES. `numbers`: 3 rows on the timeline, SAME MODEL: BEFORE EVALS 62 OF 75 (82.7%) · PROMPT V1 28 OF 28, RECALL 93.3% · CURRENT PROMPT 15 OF 15. `replay`: OLD TRANSCRIPT -> THE CLIP PICKER, NEW PROMPT -> NEW PICKS -> CHECKED AGAINST MY OLD LABELS. `noise`: THE DECISION card layout, INSTEAD OF: JUDGING A PROMPT BY HOW IT FEELS; BECAUSE: SAME PROMPT, SAME STREAM, 2 RUNS: 100% AND 83.3%, ONE PICK I HAD KILLED. `others`: THE OTHER JUDGMENT AGENTS: NO EVALS YET | setup, metrics, record, numbers, replay, noise, others | 2, 13, 168, 20, 254, 28, 62, 75, 82.7, 1, 93.3, 15, 100, 83.3 |
| guardrails | card | GUARDRAILS, 3 groups. `outputs`: ON OUTPUTS: A VALIDATOR PER FILE · 15% TIGHTEN CAP · A VISION JUDGE · PERSONA LINT · CHECKSUM VS THE RENDER. `actions`: ON ACTIONS: TOOL ALLOWLISTS · RETRY CAPS · ONE ATTEMPT PER POST · NO FALSE "DONE". `plain-code`: THE DECISION layout, INSTEAD OF: A GUARDRAIL FRAMEWORK; BECAUSE: MY RULES ARE SPECIFIC; CHOSE: PLAIN CODE. `inputs`: ON INPUTS: THE GAP, PROMPT INJECTION: THE POSTS AGENT READS THE WEB, RUNS SHELL COMMANDS, NO PERMISSION PROMPTS; FIX: TAKE AWAY ITS SHELL | outputs, actions, plain-code, inputs | 15 |
| tests | card | TESTS (BUILD-TIME). `fakes`: THE REAL GRAPH, FAKE AGENTS, A FAKE IMAGE GENERATOR, A FAKE LOCK: 69 CHECKS, AROUND 15 S. `characterization`: RUN ON THE OLD CODE FIRST. `mutation`: 6 BREAKAGES, 6 CAUGHT. `crash`: KILLED MID-BUILD, RESUMED, FINISHED SHORTS NOT RUN AGAIN. `why`: THE DECISION layout, INSTEAD OF: UNIT TESTS + A COVERAGE NUMBER; BECAUSE: THE BUGS LIVE BETWEEN NODES. `ci`: MISSING: CI, EVERY TEST RUN BY HAND | fakes, characterization, mutation, crash, why, ci | 69, 15, 6 |
| harness | chart-still | System-design chart: a graph node -> `claude -p --agent clip-strategist` (CLAUDE CODE, HEADLESS) -> the agent reads the transcript and the skill docs -> returns a JSON PLAN -> CODE WRITES THE FILE -> THE VALIDATOR the next step uses. `spawn`: the whole chain lit. `why`: THE DECISION layout beside it, INSTEAD OF: A MODEL API CALL IN EACH NODE; BECAUSE: THE STEPS NEED TOOLS · ONE DEFINITION, 2 USES · CODE CHECKS THE RESULT | spawn, why | |
| agent-file | card | The Markdown file of an agent definition, clip-strategist.md, its header lines: model: fable · effort: max · tools: Read, Grep, Glob, Bash, and a line of its instructions under them. `definition`: the 4 parts labeled INSTRUCTIONS, MODEL, EFFORT, TOOLS. `boundary`: the tools line lit, NO WRITE TOOL: IT RETURNS JSON, CODE WRITES THE FILE | definition, boundary | 4 |
| harness-limits | card | THE HARNESS SHAPES THE DESIGN. `cutoff`: A TOOL CALL IS CUT OFF AT 10 MINUTES -> 146 MINUTES FOR ONE CLIP'S IMAGES -> IMAGE GENERATION MOVED INTO CODE. `fallback`: FABLE LIMIT HIT -> RESPAWN ONCE ON OPUS · API OVERLOADED -> WAIT 60 S, RESPAWN ONCE · NO SANDBOX YET | cutoff, fallback | 10, 146, 60 |
| routing | card | INFERENCE, ROUTED BY SLICE, 5 rows: JUDGMENT (CLIPS, TIGHTEN, POSTS) FABLE, MAX · VIDEO CODE OPUS, EXTRA-HIGH · IMAGE JUDGE OPUS, HIGH · TITLES AND CAPTIONS OPUS, MEDIUM · IMAGE PROMPT REWRITE SONNET, EXTRA-HIGH. `slices`: all 5 rows. `one-model`: THE DECISION layout, INSTEAD OF: ONE MODEL FOR EVERYTHING; BECAUSE: IT WOULD BURN THE WEEKLY LIMIT ON WORK WITH NOTHING TO DECIDE. `no-model`: the 5 rows dimmed, a 6th row lit under them: NO MODEL: CUTTING · RENDERING · QUEUEING | slices, one-model, no-model | 5, 6 |
| workflow | chart-still | System-design chart, 2 panels. WORKFLOW: the graph's fixed line of nodes, an agent inside one node, THE ORDER IS IN CODE. AGENT LOOP: a model in a circle picking THE NEXT STEP?, one lane falling off with a red X, FORGOTTEN. `workflow`: the left panel lit. `agent-loop`: the right panel lit | workflow, agent-loop | |
| patterns | card | THE PATTERNS, ANTHROPIC'S "BUILDING EFFECTIVE AGENTS", 5 rows: PROMPT CHAINING (PICK -> CUT -> TIGHTEN -> BUILD, A CHECK BETWEEN EACH) · ROUTING (EACH SLICE TO ITS MODEL) · PARALLELIZATION (2 LANES SIDE BY SIDE, A RUN PER SHORT) · ORCHESTRATOR-WORKERS (THE GRAPH ROUTES) · EVALUATOR-OPTIMIZER (MAKE -> JUDGE -> REWRITE -> REMAKE, 2 ROUNDS MAX). One row lit per state | chaining, routing, parallel, orchestrator, evaluator | 5, 2 |
| one-agent | chart-still | System-design chart, ONE AGENT PER DECISION. `before`: one BUILDER box doing PLAN, MAKE IMAGES, JUDGE IMAGES, BUILD, with QUIT WHILE WAITING and NOBODY ELSE LOOKED under it. `after`: the 4 split up: BUILDER plans, CODE makes the images, VISUAL-QA judges, BUILDER builds; a note NO REFLECTION: A SEPARATE JUDGE | before, after | 4 |
| more-patterns | card | MORE PATTERNS, 4 rows: STRUCTURED OUTPUT (A JSON PLAN, CODE VALIDATES IT) · DURABLE EXECUTION (CHECKPOINTS + EVERY NODE READS THE DISK FIRST) · MULTIMODAL (SPEECH IN, IMAGES OUT, A VISION JUDGE) · GROUNDING (CLAIM -> WEB CHECK -> VERDICT -> SOURCE). One row lit per state | structured, durable, multimodal, grounding | 4 |
| tracing | card | TRACING: NOT USED YET. `today`: A RUN LOG, EVERY NODE'S STATUS AND TIME · A LOG PER AGENT · CLAUDE CODE'S SESSION TRANSCRIPTS · THE DASHBOARD. `why-not`: LANGSMITH SEES THE GRAPH'S NODES; MY AGENTS ARE SEPARATE PROCESSES. `gap`: NO TOKENS, LATENCY OR COST PER CALL · NO ONE ID FROM A RUN TO ITS AGENTS; FIX: ONE RUN ID | today, why-not, gap | |
| memory | card | MEMORY: PARTLY. `today`: SHORT-TERM: THE THREAD'S STATE, CHECKPOINTED · LONG-TERM: FILES, THE EVALS RECORD AND THE BATCH REGISTRY. `next`: MISSING: MEMORY ACROSS BATCHES, TOPICS ALREADY CLIPPED OR POSTED; LANGGRAPH'S STORE OR A PLAIN FILE | today, next | |
| rag | card | RAG: NOT USED. `why`: MY INPUTS ARE SMALL AND KNOWN: ONE TRANSCRIPT · ONE PERSONA FILE · THE SKILL DOCS -> EACH AGENT GETS EXACT PATHS. `retrieval`: RETRIEVAL THAT DOES HAPPEN: WEB SEARCH · AGENTS SEARCH FILES · 90-SECOND WINDOWS, READ WHOLE. `next`: WHERE IT WOULD FIT: MY PAST STREAMS AND POSTS, "HAVE I ALREADY SAID THIS?" | why, retrieval, next | 90 |
| mcp | card | MCP: NOT USED. `today`: TOOLS BUILT INTO CLAUDE CODE: READ · WRITE · EDIT · SEARCH · SHELL · WEB; FFMPEG, WHISPER, REMOTION, THE BROWSER CALLED FROM PYTHON. `next`: WHERE IT WOULD FIT: BATCH STATUS AND THE QUEUES AS MCP TOOLS | today, next | |
| ontology | card | ONTOLOGY: NOT USED. `today`: CONTROLLED VOCABULARIES: ONE PERSONA FILE · A MISHEAR GLOSSARY ("CASPER" -> "KASPA") · FIXED PHASE NAMES · THE EVALS SCHEMA. `next`: WHERE IT WOULD FIT: COINS, PEOPLE AND TOPICS ACROSS STREAMS | today, next | |
| not-needed | card | NOT NEEDED HERE, 5 rows: STREAMING OUTPUT (A BATCH JOB) · A SERVER (ONE PC) · AGENT-TO-AGENT PROTOCOLS (AGENTS NEVER TALK) · BATCH API, SEMANTIC CACHING (A SUBSCRIPTION, NO REPEATED QUERIES) · LOAD TESTING (ONE BATCH AT A TIME) | | 5 |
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

💬 `[NOTE]` On screen: the deck slide Evals. Rewritten 2026-12-04 after Mike recorded the first version ("overloaded with data and lacking an explanation"): the setup first, then the date the evals started and what came before it, then before and after, then the replay. Re-record the whole chapter.
🖥️ `[SCREENSHARE]` Which brings me to evals, because a feeling isn't evidence.
🗣️ `[COVER]` Here's the setup. An agent I call the clip picker reads the livestream's transcript and proposes the moments that should become shorts. At my 2 gates, I keep or kill each one.
🗣️ `[COVER]` Each keep or kill is a human label: my answer to "should this clip be a short?" All those labels together are the ground truth, and an eval scores the clip picker against them.
🎬 `[SHOW]` evals.setup: the clip picker proposes clips, the 2 gates, KEEP or KILL on each clip, and each one becomes A LABEL.
🗣️ `[COVER]` The main score is precision: of all the clips it proposed, the share I kept. The other side is recall: the good moments it missed, which I write down as notes.
🎬 `[SHOW]` evals.metrics: PRECISION and RECALL light, one line each.
🗣️ `[COVER]` I added evals on November 13th. Before that, the graph was already saving which clips I deleted at each gate, and the clip picker's logs had what it proposed. I joined the two and got 168 labels from 20 batches.
🗣️ `[COVER]` What those older labels can't tell me is which version of the prompt made the picks. Since November 13th, every keep and kill is saved the moment I make it, with the model and the prompt version.
🗣️ `[COVER]` The prompt is everything that tells the clip picker what to do: its agent definition, the 2 skill files it reads, and the message the graph sends it. Change any of them, and it's a new version.
🗣️ `[COVER]` That's 254 labels over 28 batches so far.
🎬 `[SHOW]` evals.record: a timeline split at NOVEMBER 13. Before it: 168 LABELS, 20 BATCHES, REBUILT FROM THE GATE HISTORY AND THE AGENT'S LOGS, NO PROMPT VERSION. After it: SAVED AT EACH GATE, WITH THE MODEL AND THE PROMPT VERSION. Under both: 254 LABELS, 28 BATCHES.
🗣️ `[COVER]` So here's before and after, on the same model. Before evals, I kept 62 of its 75 picks, 82.7%. Since then, the prompt has had 2 versions. On the first, I kept 28 of 28, with recall at 93.3%. On the current one, 15 of 15.
🗣️ `[COVER]` Those are small samples, so I read them with care. A perfect score on 15 clips is a good sign, not proof.
🎬 `[SHOW]` evals.numbers: 3 rows on the same timeline: before evals 62 of 75, 82.7%; prompt version 1, 28 of 28, recall 93.3%; the current prompt, 15 of 15.
🗣️ `[COVER]` That's also why I don't judge a prompt change by how it feels. To test one, I run a replay: I take an old livestream's transcript, run the clip picker on it again with the new prompt, and score its picks against the labels I gave that stream back then.
🎬 `[SHOW]` evals.replay: an old transcript, the clip picker with the new prompt, its new picks, each checked against MY OLD LABELS.
🗣️ `[COVER]` But first, I needed to know how much a score moves by pure chance. So I replayed the exact same prompt twice on the same livestream. One run scored 100%: every pick was a clip I'd kept. The other scored 83.3%: one pick was a clip I'd killed.
🗣️ `[COVER]` Nothing changed between those 2 runs, and the score still dropped from 100% to 83.3%. So if a new prompt moves the score by less than that on one batch, I can't call it better. A feeling would never catch that.
🎬 `[SHOW]` evals.noise: the decision layout: INSTEAD OF judging a prompt by how it feels, BECAUSE same prompt, same stream, 2 runs: 100% and 83.3%.
🗣️ `[COVER]` And the other judgment agents don't have evals yet.
🎬 `[SHOW]` evals.others: the noise card dims, and one line lights under it: THE OTHER JUDGMENT AGENTS: NO EVALS YET.

## CH7 - GUARDRAILS

🗣️ `[COVER]` Guardrails aren't tests. They run on every live run, on real model output, and they block a bad result.
🗣️ `[COVER]` On outputs: every agent's file is checked by the code that uses it, tightening can remove 15% of the words at most, a vision judge fails a bad image, and every post is linted for my copy rules.
🎬 `[SHOW]` guardrails.outputs: the card GUARDRAILS, 3 groups. ON OUTPUTS is lit: a validator per file, the 15% tighten cap, a vision judge, persona lint, a checksum against the render.
🗣️ `[COVER]` On actions: each agent gets only the tools it needs, every retry has a cap, a post is never retried, and the batch refuses to report done while any lane is still pending.
🎬 `[SHOW]` guardrails.actions: ON ACTIONS lights: tool allowlists, retry caps, one attempt per post, no false done.
🗣️ `[COVER]` It's all plain code, not a guardrail framework, a library of ready-made checks that wraps a model. My rules are specific, like a 15% cap and no em dashes, and plain code says them exactly.
🗣️ `[COVER]` I don't run a toxicity classifier or a filter for personal data either. It's my own public commentary, and I review it.
🎬 `[SHOW]` guardrails.plain-code: the decision layout: INSTEAD OF a guardrail framework, BECAUSE my rules are specific, CHOSE plain code.
🗣️ `[COVER]` On inputs, nothing screens what goes into a model, and that's the gap. The posts agent reads web pages, can run shell commands, and runs with no permission prompts.
🗣️ `[COVER]` A planted instruction on a page is prompt injection, and the cheapest fix is taking the shell away from that agent.
🎬 `[SHOW]` guardrails.inputs: ON INPUTS lights: the gap, prompt injection, and the fix.

## CH8 - TESTS

💬 `[NOTE]` On screen: the deck slide Tests Are Not Evals.
🖥️ `[SCREENSHARE]` Tests are different again. Tests prove the code works, on fakes. Evals measure the model's judgment, against my real labels.
🗣️ `[COVER]` My main test runs the real batch graph with fake agents, a fake image generator and a fake lock: 69 checks in around 15 seconds.
🎬 `[SHOW]` tests.fakes: the card TESTS, BUILD-TIME. The first row is lit: the real graph, the fakes, 69 CHECKS, AROUND 15 S.
🗣️ `[COVER]` Before I changed the build step, I ran it on the old code first. That's a characterization test: it pins down what the code already does.
🎬 `[SHOW]` tests.characterization: RUN ON THE OLD CODE FIRST lights.
🗣️ `[COVER]` Then I broke the new code on purpose, 6 ways, and it caught every one. That's mutation testing, done by hand.
🎬 `[SHOW]` tests.mutation: 6 BREAKAGES, 6 CAUGHT lights.
🗣️ `[COVER]` It also kills a run in the middle of a build, resumes it, and checks that the finished shorts don't run again.
🎬 `[SHOW]` tests.crash: KILLED MID-BUILD, RESUMED lights.
🗣️ `[COVER]` The alternative is a unit test for every function, with a coverage number. The bugs I care about live between the nodes: the order, the locks, the resume. Only running the real graph shows those.
🎬 `[SHOW]` tests.why: the decision layout: INSTEAD OF unit tests and a coverage number, BECAUSE the bugs live between nodes.
🗣️ `[COVER]` What's missing is CI, continuous integration. Nothing runs these on every commit yet. I run each one by hand.
🎬 `[SHOW]` tests.ci: MISSING: CI lights.

## CH9 - THE HARNESS

🗣️ `[COVER]` The harness is what runs an agent: the loop, the tools and the permissions. Mine is Claude Code, headless, with no window, started from the graph the same way it starts ffmpeg, the command-line video tool.
🎬 `[SHOW]` harness.spawn: a system-design chart: a graph node, the command claude -p --agent clip-strategist, the agent reading files, a JSON plan, code writing the file, and the validator the next step uses. The whole chain is lit.
🗣️ `[COVER]` The alternative is a model API call inside each node. I didn't, because these steps need tools: reading files, running ffmpeg, writing video code. And one agent definition works in my own sessions and in the graph.
🎬 `[SHOW]` harness.why: the decision layout beside the chart: INSTEAD OF a model API call in each node, BECAUSE the steps need tools, one definition with 2 uses, and code checks the result.
🗣️ `[COVER]` An agent's definition is a Markdown file: its instructions, its model, its effort and its tools.
🎬 `[SHOW]` agent-file.definition: the agent definition file clip-strategist.md, its header lines, the 4 parts labeled.
🗣️ `[COVER]` A headless run skips the permission prompts, so that tool list is the permission boundary. The judges have no write tool. They return JSON, and code writes the file.
🎬 `[SHOW]` agent-file.boundary: The tools line lights: NO WRITE TOOL.
🗣️ `[COVER]` The harness shapes the design too. Claude Code cuts a tool call off at 10 minutes, and image generation kept getting cut off: 146 minutes for one clip. So I moved it out of the agent and into code.
🎬 `[SHOW]` harness-limits.cutoff: the card THE HARNESS SHAPES THE DESIGN. The cutoff row is lit: 10 MINUTES, 146 MINUTES, MOVED INTO CODE.
🗣️ `[COVER]` When my weekly limit on Fable, Anthropic's strongest model, runs out, the agent respawns once on Opus, the next one down. When the API is overloaded, it waits 60 seconds and respawns once.
🗣️ `[COVER]` And the agents run on the PC itself, not in a sandbox. That's on the list.
🎬 `[SHOW]` harness-limits.fallback: The fallback row lights: the Fable limit, the overload wait, no sandbox yet.

## CH10 - INFERENCE

🗣️ `[COVER]` Inference is routed by slice. Judgment, like picking clips or writing posts, runs on Fable at max effort, and the code runs on Opus.
🎬 `[SHOW]` routing.slices: the card INFERENCE, ROUTED BY SLICE, 5 rows, each slice with its model and effort.
🗣️ `[COVER]` The alternative is one model for everything. I didn't, because that would burn my weekly limit on work with nothing to decide.
🎬 `[SHOW]` routing.one-model: the decision layout: INSTEAD OF one model for everything, BECAUSE it would burn the weekly limit on work with nothing to decide.
🗣️ `[COVER]` And anything with nothing to decide, like cutting, rendering and queueing, is plain code, with no model at all.
🎬 `[SHOW]` routing.no-model: a 6th row lights under the 5: NO MODEL, cutting, rendering, queueing.

## CH11 - A WORKFLOW, NOT AN AGENT

💬 `[NOTE]` Switch OBS to the full-camera scene for the next line, then back to the screen share.
👤 `[FACE]` This is a workflow, not an autonomous agent. The order is fixed in code, and an agent only decides inside its own node.
🗣️ `[COVER]` The alternative is an agent loop, where a model picks the next step. I didn't build that, because a model picking the next step is exactly how a lane got forgotten before.
🎬 `[SHOW]` workflow.agent-loop: a system-design chart, 2 panels, WORKFLOW and AGENT LOOP. The agent loop panel is lit, one lane falling off with a red X.
🗣️ `[COVER]` So the order lives in the graph.
🎬 `[SHOW]` workflow.workflow: The workflow panel lights: the fixed line of nodes, an agent inside one node, THE ORDER IS IN CODE.
🗣️ `[COVER]` Inside the workflow, I use the patterns from Anthropic's guide, Building Effective Agents. Prompt chaining: pick, cut, tighten and build, with a check between each.
🎬 `[SHOW]` patterns.chaining: the card THE PATTERNS, 5 rows. PROMPT CHAINING is lit.
🗣️ `[COVER]` Routing: each slice goes to its own model and effort.
🎬 `[SHOW]` patterns.routing: ROUTING lights.
🗣️ `[COVER]` Parallelization: the shorts and the posts run side by side, and each short gets its own run.
🎬 `[SHOW]` patterns.parallel: PARALLELIZATION lights.
🗣️ `[COVER]` Orchestrator-workers: the graph routes, and the agents never call each other.
🎬 `[SHOW]` patterns.orchestrator: ORCHESTRATOR-WORKERS lights.
🗣️ `[COVER]` And evaluator-optimizer: images are made, a judge checks them, the failed prompts are rewritten and remade, 2 rounds at most.
🎬 `[SHOW]` patterns.evaluator: EVALUATOR-OPTIMIZER lights.
🗣️ `[COVER]` One agent per decision. The builder used to plan, make its images, judge them and build, all alone. It once quit while waiting for the browser, and nobody else ever looked at its images.
🎬 `[SHOW]` one-agent.before: a system-design chart, ONE AGENT PER DECISION. BEFORE is lit: one builder box doing all 4 jobs.
🗣️ `[COVER]` Now the builder plans and builds, code makes the images, and a separate judge checks them. That's also why I don't use reflection, an agent critiquing its own draft. A separate judge does that job.
🎬 `[SHOW]` one-agent.after: AFTER lights: the 4 jobs split up, and NO REFLECTION: A SEPARATE JUDGE.
🗣️ `[COVER]` Every agent returns structured output, a JSON plan, and code saves it and validates it.
🎬 `[SHOW]` more-patterns.structured: the card MORE PATTERNS, 4 rows. STRUCTURED OUTPUT is lit.
🗣️ `[COVER]` Every node checks the disk before it works, so after a crash I just rerun the batch and the finished work skips. That's durable execution.
🎬 `[SHOW]` more-patterns.durable: DURABLE EXECUTION lights.
🗣️ `[COVER]` It's multimodal: speech in through Whisper, OpenAI's speech-to-text model, running on my own GPU, images out through ChatGPT, and a vision judge that reads the pixels.
🎬 `[SHOW]` more-patterns.multimodal: MULTIMODAL lights.
🗣️ `[COVER]` And it's grounded: before the posts agent writes a claim, it checks it on the web. A claim it can't verify gets dropped, made general, or confirmed by me.
🎬 `[SHOW]` more-patterns.grounding: GROUNDING lights.

## CH12 - TRACING

💬 `[NOTE]` On screen: the deck slide Not Yet.
🖥️ `[SCREENSHARE]` Now the things I don't use yet, and why.
🗣️ `[COVER]` There's no tracing tool. No LangSmith, LangChain's tracing service, and no OpenTelemetry, the open standard for traces.
🗣️ `[COVER]` Instead, every graph run writes a row to a run log with every node's status and time, every agent has its own log, and Claude Code saves each agent's whole session.
🎬 `[SHOW]` tracing.today: the card TRACING: NOT USED YET. TODAY is lit: the run log, a log per agent, the session transcripts, the dashboard.
🗣️ `[COVER]` LangSmith would trace my graph's nodes, but my agents run as separate processes, so their inner steps wouldn't show up there anyway.
🎬 `[SHOW]` tracing.why-not: WHY NOT LANGSMITH lights.
🗣️ `[COVER]` The gap is real: no tokens, latency or cost per call, and no single id that links a run to its nodes and its agent sessions. That id is the fix.
🎬 `[SHOW]` tracing.gap: THE GAP lights, and the fix, ONE RUN ID.

## CH13 - MEMORY

🗣️ `[COVER]` Memory is partly there. Short-term memory is the thread's state, checkpointed. Long-term memory is files: the evals record and the batch registry.
🎬 `[SHOW]` memory.today: the card MEMORY: PARTLY. TODAY is lit: short-term and long-term.
🗣️ `[COVER]` What's missing is memory across batches: which topics I already clipped or posted, so a new stream doesn't repeat them. LangGraph's Store, its long-term memory, or a plain file would do it.
🎬 `[SHOW]` memory.next: MISSING lights: memory across batches.

## CH14 - RAG

🗣️ `[COVER]` No RAG. Retrieval-augmented generation means searching a store, usually a database of embeddings, and handing the best passages to the model.
🗣️ `[COVER]` I don't need it, because my inputs are small and known: one transcript, one persona file and the skill docs. Each agent gets the exact paths.
🎬 `[SHOW]` rag.why: the card RAG: NOT USED. WHY is lit: small, known inputs, exact paths.
🗣️ `[COVER]` Retrieval still happens. The posts agent searches the web, and the agents search and read files themselves.
🗣️ `[COVER]` The transcript is split into 90-second windows, but every window is read whole. That's chunking, with no retrieval.
🎬 `[SHOW]` rag.retrieval: RETRIEVAL THAT DOES HAPPEN lights.
🗣️ `[COVER]` Where RAG would earn its place is my past streams and posts, to ask "have I already said this?" Every batch's transcript is already saved.
🎬 `[SHOW]` rag.next: WHERE IT WOULD FIT lights.

## CH15 - MCP

🗣️ `[COVER]` No MCP. The Model Context Protocol is a standard way to plug a tool or a data source into a model.
🗣️ `[COVER]` My agents' tools are built into Claude Code: read, write, edit, search, shell and the web. Everything outside, like ffmpeg, Whisper, Remotion, which renders video from React code, and the browser, is called from Python.
🎬 `[SHOW]` mcp.today: the card MCP: NOT USED. TODAY is lit: the built-in tools, and the outside systems called from Python.
🗣️ `[COVER]` Where it would fit: batch status and the posting queues as MCP tools, so I could ask an interactive session about them.
🎬 `[SHOW]` mcp.next: WHERE IT WOULD FIT lights.

## CH16 - ONTOLOGY

🗣️ `[COVER]` No ontology and no knowledge graph, meaning no formal map of the things in my domain and how they relate.
🗣️ `[COVER]` The closest thing is controlled vocabularies. One persona file is the single source for my voice, my brand terms and my topics. A glossary fixes known mishears before any agent reads, like "Casper" to "Kaspa".
🗣️ `[COVER]` And a clip moves through a fixed set of phase names, so every tool agrees on what stage it's in.
🎬 `[SHOW]` ontology.today: the card ONTOLOGY: NOT USED. TODAY is lit: the controlled vocabularies.
🗣️ `[COVER]` A real one would map coins, people and topics across streams, to pick clips and link posts.
🎬 `[SHOW]` ontology.next: WHERE IT WOULD FIT lights.

## CH17 - NOT NEEDED

🗣️ `[COVER]` And some things this system doesn't need at all. Streaming output: it's a batch job, and nobody watches the tokens arrive. A server: it's one PC. Agent-to-agent protocols: my agents never talk to each other.
🗣️ `[COVER]` Batch APIs and semantic caching: my inference is a subscription, and nothing asks the same question twice. And load testing: it's one batch at a time.
🎬 `[SHOW]` not-needed: the card NOT NEEDED HERE, 5 rows, each with its reason. It holds for both lines.

## CH18 - WHAT'S NEXT

💬 `[NOTE]` On screen: the deck slide What's Next.
🖥️ `[SCREENSHARE]` So here's what I'd do next, in order of payoff.
🗣️ `[COVER]` First, close the prompt-injection gap. Second, tracing, with one run id from the graph to every agent. Third, CI, so the tests run on every commit.
🎬 `[SHOW]` next.top: the card WHAT'S NEXT, 12 rows. Rows 1 to 3 are lit.
🗣️ `[COVER]` Then my past keeps and kills as examples in the clip picker's prompt, earned autonomy at the second gate, and evals for the other agents.
🎬 `[SHOW]` next.then: Rows 4 to 6 light.
🗣️ `[COVER]` And further out: memory across batches, RAG over past streams, running the clip picker 2 or 3 times and keeping the picks they agree on, better tests, a knowledge graph and an MCP server.
🎬 `[SHOW]` next.later: Rows 7 to 12 light.

## CH19 - THE CLOSE

💬 `[NOTE]` Switch OBS to the full-camera scene for the next line, then back to the screen share for the last one.
👤 `[FACE]` Every concept here was a decision. Anyone can show you an architecture. A good AI engineer can tell you why, and what they turned down.
💬 `[NOTE]` On screen: a plain end screen, the deck background with the channel name only (as additional-nodes).
🖥️ `[SCREENSHARE]` If you want to see more of this system, check this playlist right here: AI Engineering Simplified, everything you need to know to become a better AI engineer.

## NOTES

- **Reasons to confirm at the script gate.** The video is about YOUR reasons, so these 3 lines say a reason that no
  source wrote down before today (`RESEARCH.md` section 3, rows marked CONFIRM). Keep, reword or replace each:
  1. CH2, LangChain, the second half only. The first half, a chain runs one way and the pipeline doesn't, is YOUR
     reason, from the July LangGraph conversation ("it's not linear"). Still inferred: "My nodes don't call a model
     API, they start agents, so there's nothing for a model wrapper to wrap." (Recorded: the July plan put LangChain's
     `ChatAnthropic` in the posts lane; that lane became the lane3-drafter agent, and only `langgraph` is imported.)
  2. CH7, guardrails as plain code: "My rules are specific, like a 15% cap and no em dashes, and plain code says them
     exactly."
  3. CH8, no unit tests or coverage number: "The bugs I care about live between the nodes: the order, the locks, the
     resume. Only running the real graph shows those."
  (The 4th, CH10's local Whisper, went with CH10's cut to 3 lines, Mike 2026-12-04: "maybe Chapter 10 inference might be
  unnecessary... decrease the size of it, maybe by 75%". Whisper is now introduced in CH11.)
  Partly inferred, flagged for a look: CH10's "that would burn my weekly limit on work with
  nothing to decide" (recorded: the builder's image work "ran at its expensive tier", and the weekly Fable limit is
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
- **Runtime:** around 3,400 spoken words. At pieverse's pace (around 3 words a second) that's around 19 minutes; at
  livestream-aws's (935 words in 6:28, around 2.4) around 23. CH2 alone is around 730 words, 4 to 5 minutes: Mike
  asked for the full LangChain and LangGraph explanation there (2026-12-03, "even if we make this chapter an extra
  minute or two long, I think it's worth it"). Every concept stays in (Mike: "go down the line through
  every concept"); if it reads long at the gate, the clean split is 2 videos at CH12 ("Now the things I don't use
  yet"). Over LinkedIn's 10 minutes, so the LinkedIn version is a cut at a real ending
  (`video-creation/skills/linkedin-cut/linkedin-cut.md`), standard for this channel's FINALs.
- **Spoken names:** lane2_build is "lane 2 build", clip_build is "clip build", join_lane3 is "join lane 3",
  max_concurrency is "max concurrency", ffmpeg is "F F mpeg", SQLite is "sequel lite" (say it your way; the cue
  matches by words).
- **Terms introduced on first mention** (`RESEARCH.md` section 5): a batch and the batch graph (CH1, Mike's ask: "even
  I needed some clarity about that word"), Claude Code, LangGraph, SQLite, LangChain (prompt
  templates, output parsers, retrievers, chains), the Claude API, Send,
  super-steps, semaphores, interrupts (by what they do), precision and recall, guardrail framework, prompt
  injection, characterization test, mutation testing, CI, the harness, ffmpeg, Fable and Opus, Whisper, reflection,
  LangSmith, OpenTelemetry, RAG and embeddings, MCP, Remotion, ontology and knowledge graph, semantic caching.
- **Recording:** a hotkey for each OBS scene (full camera, screen share). Switch in the pause between lines, never
  mid-word: the cue step fails a `[FACE]` line that is not on the full-camera scene.
