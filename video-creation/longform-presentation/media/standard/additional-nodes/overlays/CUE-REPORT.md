# CUE-REPORT

_Written by `cue_script.py` from `SCRIPT.md` and `additional-nodes EDIT.enhanced.medium-words.json`. Regenerated on every run: fix the script or pass a flag, never edit this file. Times are FINAL-spine seconds._

`SCRIPT-CUE PASS lines=27 kept=23 changed=4 missing=0 adlibs=0 number_mismatches=0 runs=3 faces=1`

Extras named in the script header: vertical cut ON, short ON (30 s), YT post off.

## 1. Numbers he said differently from the script (read these first)

None: no number was said differently from the script.

Numbers only left out or only added (not counted in the machine line; usually harmless, a dropped year or an extra figure):

| script line | at | in the script only | said only | the line as heard |
|---|---|---|---|---|
| 69 | 0:31.24 |  | 4 | runs in four super steps. Nodes that run in parallel share one super step, and the next starts when they've all finished. |

## 2. Script lines he did not say

None.

## 3. Lines he reworded

| script line | at | match | as scripted | as heard |
|---|---|---|---|---|
| 56 | 0:00.00 | 0.59 | My last LangGraph video ended with a promise: the 4 steps that build each short would become real nodes. Now they are. | My last LandGraph video ended with a promise that the four steps that build shorts will become actual nodes. |
| 68 | 0:24.56 | 0.50 | The obvious fix is 4 nodes in the main graph, and that's the part that trips people up. | The obvious fix was four nodes in the main graph, but that is actually the gotcha. LandGraph |
| 104 | 2:35.44 | 0.42 | The browser lock and the resume from disk stay in code too. | The browser lock and the |
| 109 | 2:43.00 | 0.38 | Before touching the code, I wrote a check: the real batch graph with fake agents, 69 checks in around 15 seconds. | fake agents, 69 checks in around 15 seconds. |

## 4. Ad-libs (said, in no script line)

None.

## 5. Flags

None.

## 5b. Face scenes (the full-camera OBS scene, found in the picture)

- full-camera window 0:00.00 to 0:24.53 (24.53 s)
- script line 56 `[FACE]`, said 0:00.00 to 0:07.48: on the full-camera scene

## 6. Cover runs (one clip each, built by `cover_runs.py`)

| run | from | to | length | cards in order |
|---|---|---|---|---|
| run-01 | 0:07.56 | 0:24.86 | 17.3 s | before.steps (9.9 s) > before.loop (7.4 s) |
| run-02 | 0:30.60 | 2:12.40 | 101.8 s | supersteps (14.6 s) > subgraph-node.add-node (9.9 s) > subgraph-node.clip-build (8.1 s) > subgraph.nodes (6.0 s) > send-code.class (10.9 s) > send-code.list (8.5 s) > fanout (19.3 s) > routing-code (9.6 s) > subgraph.loop (14.9 s) |
| run-03 | 2:16.26 | 3:10.72 | 54.5 s | limits.slots (18.9 s) > limits.more (3.9 s) > check.setup (7.6 s) > check.old (7.1 s) > check.new (1.6 s) > check.mutants (7.2 s) > crash (8.1 s) |

## 7. Every line

| script line | scene | window in | window out | status | as heard |
|---|---|---|---|---|---|
| 56 | FACE | 0.000 | 7.560 | CHANGED | My last LandGraph video ended with a promise that the four steps that build shorts will become actual nodes. |
| 60 | COVER before.steps | 7.560 | 17.460 | KEPT | Here's the before. One node, lane2 underscore build, took every short through four steps, plan, images, image check, and build. |
| 62 | COVER before.loop | 17.460 | 24.860 | KEPT | When the image check failed, a for loop sent it back. To LandGraph, all of it was just one step with one checkpoint. |
| 68 | SCREENSHARE | 24.860 | 30.600 | CHANGED (pinned) | The obvious fix was four nodes in the main graph, but that is actually the gotcha. LandGraph |
| 69 | COVER supersteps | 30.600 | 37.960 | KEPT (pinned) | runs in four super steps. Nodes that run in parallel share one super step, and the next starts when they've all finished. |
| 70 | COVER supersteps | 37.960 | 45.220 | KEPT | With four nodes, no short could start its images until every short finished planning. The slowest short holds up the rest. |
| 75 | COVER subgraph-node.add-node | 45.220 | 55.160 | KEPT | The fix is a subgraph. Add underscore node, the state graph method that adds a node, takes a name and what to run, usually a function. |
| 77 | COVER subgraph-node.clip-build | 55.160 | 63.240 | KEPT | Clip underscore build is a node of the batch graph, and what it runs is a whole compiled graph whose four nodes are the four steps. |
| 79 | COVER subgraph.nodes | 63.240 | 69.200 | KEPT | Agents plan, check, and build. Since my last video, the image node is playing code. |
| 81 | COVER send-code.class | 69.200 | 80.140 | KEPT | To run it once per short, I use send, a class from LandGraph.types, a node name plus the node's input. Here, clip underscore build and one short. |
| 83 | COVER send-code.list | 80.140 | 88.640 | KEPT | Conditional edge can return a list of them, and LandGraph runs that node once per send. In parallel, each run only its own input. |
| 85 | COVER fanout | 88.640 | 94.260 | KEPT | So four shorts means four runs at once, and a slow short holds up nobody. |
| 86 | COVER fanout | 94.260 | 107.900 | KEPT | That's map reduce. Each run's row goes back through reducer, the function that merges an update into the state. Then a new node, lane two underscore build underscore join, runs once and checks every short. |
| 91 | COVER routing-code | 107.900 | 117.500 | KEPT | The retry is a conditional edge now. Add underscore conditional edges takes the source node, a routing function, and the nodes it may go to. |
| 93 | COVER subgraph.loop | 117.500 | 127.820 | KEPT | After image underscore check, the routing function reads the state and returns the node's name. Build on a pass, images on a fail, two rounds at most. |
| 94 | COVER subgraph.loop | 127.820 | 132.400 | KEPT | That's the evaluator optimizer loop. One agent checks, another fixes. |
| 100 | SCREENSHARE | 132.400 | 136.260 | KEPT | Not everything moved into the graph. That's on purpose. |
| 101 | COVER limits.slots | 136.260 | 142.700 | KEPT | Up to four shorts work through the first three steps at once, but only two build because rendering is heavy. |
| 102 | COVER limits.slots | 142.700 | 155.180 | KEPT | LandGraph's max concurrency, a key in the run's config, is one number per run. So my two limits are semaphores, Python's boundless semaphore, a counter that lets only so many threads through. |
| 104 | COVER limits.more | 155.180 | 159.100 | CHANGED | The browser lock and the |
| 109 | COVER check.setup | 159.100 | 166.700 | CHANGED (pinned) | fake agents, 69 checks in around 15 seconds. |
| 111 | COVER check.old | 166.700 | 173.820 | KEPT | It passed on the old cold first. That's a characterization test. It pins down what the code does before you change it. |
| 113 | COVER check.new | 173.820 | 175.420 | KEPT | Then it passed on the new graph. |
| 115 | COVER check.mutants | 175.420 | 182.660 | KEPT | When I broke the new graph on purpose six ways, it caught every one of them. That's the idea behind mutation testing. |
| 117 | COVER crash | 182.660 | 190.720 | KEPT | One case kills the run mid build. On the resume, the check pointer's pending writes mean the finished shorts don't run again. |
| 123 | SCREENSHARE | 190.720 | 194.760 | KEPT | And just before recording this, I just ran it on a real live |
| 124 | SCREENSHARE | 194.760 | 208.900 | KEPT | So hey, if you're interested in looking at my other LandGraph videos, you can check this playlist right here or check this other playlist. This is AI Engineering Simplified. All you need to know about how to become a better AI engineer. |
