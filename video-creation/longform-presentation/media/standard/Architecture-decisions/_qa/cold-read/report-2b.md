## A. LOST

None. No line in CH11 to CH19 left the listener unable to follow. Everything found is a stumble (B) or a naming problem (D).

## B. STUMBLES

**300 to 301** "My system is a workflow, not an autonomous agent." then "The alternative is an agent loop."
- Unclear: the listener has heard "my agents" since CH2, so "not an agent" jars, and the thing he turned down gets two names in two lines, of which only "agent loop" is explained.
- Cause: TERM ("autonomous agent")
- Rewrite: "My system is a workflow, not an agent loop. The order is fixed in code, and each agent only decides inside its own step. An agent loop is where a model decides what the next step is."

**302** "I didn't build it that way, because that's how a lane got forgotten before."
- Unclear: "that's how" points at "a model decides what the next step is", but line 91 said "I told it which one was next", so the listener can't tell whether the model or he dropped the lane.
- Cause: VAGUE
- Rewrite: "I didn't build it that way, because I already lost a lane when nothing in code fixed the order. Back then, a Claude Code session ran the steps, and one lane never got started."

**307** "The first pattern is prompt chaining, where each step's output feeds the next step. Mine goes pick, cut, tighten, build"
- Unclear: CH2 spent lines 100 to 112 on why this pipeline "takes a graph, not a chain", and now the first pattern he uses is chaining, with nothing said about how the two differ.
- Cause: TERM ("chaining")
- Rewrite: "The first pattern is prompt chaining, where each step's output feeds the next step. Mine goes pick, cut, tighten, build, and there's a check between each step. That's a pattern inside my graph, not a LangChain chain."
- Note: the added sentence only restates lines 118 to 119 and 306.

**309** "The second pattern is routing. Here, that means sending each kind of work to the model that fits it. I just covered that one."
- Unclear: "routing" already meant the graph choosing the next node (lines 98, 106, 123), so this is a second meaning, and "that one" points back to a chapter that never used the word.
- Cause: TERM ("routing")
- Rewrite: "The second pattern is routing. Here, that doesn't mean the graph choosing the next node. It means sending each kind of work to the model that fits it. I just covered that, under inference."

**328** "Every node checks what's already on disk before it does any work. So after a crash, I just run the batch again, and the finished work gets skipped."
- Unclear: line 106 said the checkpoints make a crash pick up from the last finished step, so this is a second mechanism for the same thing and the listener has to guess which one handles a crash.
- Cause: SETUP
- Rewrite: "The second is durable execution, which means a run can survive a crash. I said the checkpoints let a crash pick up from the last finished step. On top of that, every node checks what's already on disk before it does any work. So after a crash, I just run the batch again, and the finished work gets skipped."
- Note: if the checkpoints are not what recovers a crash, the script has to say so here. The listener can't tell, and the rewrite adds nothing.

**340 and 353** "Now the things I don't use yet, and why." then "I have a basic version of both."
- Unclear: the list is announced as things he doesn't use, and its second item is something he has, so the listener wonders whether the list is over.
- Cause: SETUP
- Rewrite (340): "Now the things I don't use yet, or only partly, and why."

**347** "I can't see how many tokens it used, how long it took, or what it cost. Tokens are how a model's text is counted."
- Unclear: "tokens" is used first and explained two clauses later, after the listener has moved on to time and cost.
- Cause: TERM ("tokens")
- Rewrite: "This is a real gap, though. A model's text is counted in tokens. For each model call, I can't see how many tokens it used, how long it took, or what it cost."

**348** "Adding that one ID is the first fix."
- Unclear: first of what, because in CH18 the first thing he'd do is close the prompt-injection gap and this ID comes second (lines 408 to 409).
- Cause: VAGUE
- Rewrite: "And there's no single ID that connects a run to its nodes and its agent sessions. For tracing, adding that one ID is where I'd start."

**363 to 364** "you search a store of documents" then "That store is usually a database of embeddings"
- Unclear: the line just before (358) introduced "the Store" as a LangGraph feature, so by ear "that store" is the same thing.
- Cause: VAGUE
- Rewrite: "It means you search a collection of documents, and you hand the best matches to the model along with the question. That collection is usually a database of embeddings, which are numbers that capture the meaning of a piece of text."

**368** "The transcript is also split into 90-second windows, which is called chunking. But the agent reads every window in full, and nothing gets searched, so it isn't RAG."
- Unclear: the script never said RAG splits its documents into pieces, so the listener doesn't know why chunking comes up here, or why anyone would take it for RAG.
- Cause: SETUP
- Rewrite: "One more thing can look like RAG. The transcript is split into 90-second windows, which is called chunking. But the agent reading it goes through every window in full, and nothing gets searched, so it isn't RAG."
- Note: still missing is one clause saying RAG also splits its documents. That fact isn't in the script, so the rewrite leaves it out.

**368** "But the agent reads every window in full"
- Unclear: "the agent" names no agent, and the last one named was the posts agent, one line earlier.
- Cause: VAGUE
- Rewrite: covered above ("the agent reading it"), or name the agent.

**413** "Then I'd turn the second gate into a quick review of the queue"
- Unclear: the two gates were described by what happens at them back in CH5, so by CH18 "the second gate" is only a number and the listener has to recall which decision it is.
- Cause: VAGUE
- Rewrite: "Then there's the second gate, where I approve the tightened clips. I'd turn it into a quick review of the queue, as long as the evals keep backing that up. And I'd build evals for my other agents."

## C. PER CHAPTER

- **CH11 A WORKFLOW, NOT AN AGENT**: "He hard-coded the order of the steps so no model can skip one, because a session-run order once lost him a lane." That retells lines 300 to 304 only. From 306 on, the chapter is eleven named items in a row (5 patterns, one rule, reflection, 4 more concepts). The listener would retell that part as "then he lists the patterns he uses" and could not name most of them. Nothing lost.
- **CH12 TRACING**: "He has logs but no tracing tool, so he can't see tokens, time or cost per model call, and the first fix is one ID that ties a run to its nodes and agent sessions." Nothing lost.
- **CH13 MEMORY**: "Within a batch the memory is the graph's saved state, across batches it's files on disk, and the hole is that the system doesn't know which topics he already covered." Nothing lost.
- **CH14 RAG**: "He skips RAG because every agent is handed the few exact files it needs, and it would only pay off for asking 'have I already said this?' across old livestreams." Nothing lost.
- **CH15 MCP**: "He skips MCP because his agents' tools are built into Claude Code and his Python calls everything else directly, though it could later let him ask Claude about the batch status and the queue." Nothing lost.
- **CH16 ONTOLOGY**: "He has no knowledge graph, just fixed word lists: a file for his voice and brand terms, a glossary that fixes transcription mistakes, and fixed stage names for clips." Nothing lost.
- **CH17 NOT NEEDED**: "Streaming, a server, agent-to-agent protocols, a batch API, semantic caching and load testing don't apply to one PC running one batch at a time, in the background, on a subscription." Nothing lost.
- **CH18 WHAT'S NEXT**: "Next, in order: close the prompt-injection hole, add a run ID for tracing, set up CI, then few-shot examples, a lighter second gate and evals for the other agents, and later memory and RAG." Nothing lost.
- **CH19 THE CLOSE**: "Every concept was a decision, and a good AI engineer can say why and what they turned down." Nothing lost.

## D. SAME THING, TWO NAMES

- The thing he turned down: "autonomous agent" (300), "agent loop" (301). In CH2 the alternative to a fixed order was "a swarm" (125). The listener can't tell whether that is one alternative or three.
- The graph's role: "orchestrator" (313, also 121) and "supervisor" (123). "Orchestrator-workers" (313) is described in almost the same words as the supervisor: one thing hands out the work, the others never talk to each other. The listener can't tell whether it is a new idea.
- The units of work: "step" (300, 304, 307), "node" (328, 343, 348), "job" (319, 322), "decision" (318), and for the agents, "workers" (313). The rule says "one agent per decision", the story counts "4 jobs", and after the fix the builder still "plans and builds". The listener can't tell whether a job is a decision.
- The image judge: "the image judge" (316, 322, 331), the step that "judges" in evaluator-optimizer (315), "a separate judge" (323). CH7 filed the same agent under guardrails (232). "Evaluator" also sounds like "eval" (CH6), which the script treats as a different thing.
- What makes the images: "plain code makes the images" (322), "made with ChatGPT, in a browser that my code drives" (331), "the browser that makes the images" (320, 378). Three makers for one step.
- The check on an agent's answer: "my code validates that JSON" under "structured output" (326) is the check CH7 called a guardrail on outputs (223 to 224). "A check between each step" (307) may be that again or the two gates. The listener can't tell.
- Surviving a crash: "durable execution" (328), earlier "checkpoints" (106) and "resuming" (159, 253).
- One execution: "a run" (328, 341, 343, 348, 358) and "a batch" ("I just run the batch again" 328, "one run ID that follows a batch" 409), used as if they were the same.
- One model call: "model call" (347, 400), "request" (398), "question" (399, 400).
- "Ontologies" and "knowledge graphs" (385): introduced as one thing with two names. Only "knowledge graph" is used after that (390, 417).
- The voice file: "one file that describes my voice" (365), "One file is the single source for my voice, my brand terms and my topics" (386), and earlier "my writing rules" (226). The script never says whether these are one file.
- The pieces of the transcript: "windows" (368), while the act is "chunking".
- The queue: "the posting queue" (380), "the queue" (413).

One name, two things (the reverse problem, same cost to the listener):

- "routing": the graph choosing the next node (98, 106, 123), then choosing a model (309).
- "chain": the LangChain chain he turned down (CH2), then the "chaining" pattern he uses (307).
- "store": LangGraph's "Store" (358), then "a store of documents" (363, 364).
- "server": the server he doesn't run (397, also 127), then the "MCP server" he would build (380, 417).
- "first": "the first fix" (348), then "First, I'd close the prompt-injection gap" (408).
