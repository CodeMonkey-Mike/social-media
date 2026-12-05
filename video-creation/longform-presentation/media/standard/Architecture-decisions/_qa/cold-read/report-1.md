## A. LOST

### CH6 - EVALS

**Line 196.** "So now I can compare before and after, on the same model."
- Unclear: "before and after" is not tied to any change yet, and "on the same model" comes with no reason, because the script never said the model changed or that the comparison leaves any clips out.
- Cause: SETUP
- Rewrite: "So now I can compare the clip picker before November 13th with the clip picker after it. And I only compare picks that the same model made."

**Line 197.** "Before evals, the clip picker proposed 75 clips and I kept 62. That's a precision of 82.7%."
- Unclear: line 190 gave the older data as "168 labels from 20 batches" and line 183 defined a label as one answer per clip, so the listener can't tell what the 75 counts or where the rest went (the total has the same hole: 254 labels, but only 75 + 28 + 15 clips are ever named).
- Cause: NUMBER
- Rewrite: "Before evals, on that same model, the clip picker proposed 75 clips. I kept 62 of them. That's a precision of 82.7%."
- Still missing after the rewrite: one sentence that says why it is 75 clips and not 168. The script does not give that fact, so I can't write it. If a clip gets one label at each gate, say that where "label" is defined (line 183).

### CH16 - ONTOLOGY

**Line 381.** "For example, it changes "Casper" to "Kaspa"."
- Unclear: said aloud, the two words sound almost the same, so the listener hears "it changes Casper to Casper", and the script never says what Kaspa is.
- Cause: SHAPE
- Rewrite: "For example, transcription hears the word Kaspa, K-A-S-P-A, and writes Casper, C-A-S-P-E-R. The glossary changes it back."
- Still missing after the rewrite: two or three words on what Kaspa is.

Nothing lost in: CH7, CH8, CH9, CH10, CH11, CH12, CH13, CH14, CH15, CH17, CH18, CH19.

## B. STUMBLES

### CH6 - EVALS

- **Line 187** (SETUP). "I measure recall from my notes on what it missed." The notes have not been mentioned, so the listener has to work out that he writes down the good moments the clip picker did not propose. Rewrite: "When it misses a good moment, I write that down. Those notes are how I measure recall."
- **Line 198** (NUMBER). "On the first version, I kept all 28 of its picks, and its recall was 93.3%." Recall was defined at line 187 and this is the only figure it ever gets: no counts behind it, no "before" figure next to it, none for the current version. "28 picks" also comes right after "28 batches" (line 194). Rewrite: "On the first version, I kept every one of its picks, 28 out of 28. And it found 93.3% of the good moments. That's its recall."
- **Line 210** (VAGUE). "So if a new prompt moves the score by less than that on one batch, I can't say it's better." "That" is a gap the script never names, so the listener is subtracting 83.3 from 100 while the next sentence plays. Rewrite: "So on one batch, if a new prompt moves the score by less than the gap between those 2 runs, I can't say it's better."

### CH7 - GUARDRAILS

- **Line 228** (VAGUE). "All of these guardrails are plain code that I wrote." "All of these" takes in the image check from line 222, which was "another agent", not code. Rewrite: "Apart from the agent that checks the images, these guardrails are plain code that I wrote."

### CH8 - TESTS

- **Line 245** (SETUP). "Before I changed the build step, I ran this test on the old code first." The listener was never told the build step was changed, and "building" has only been a word in a list (line 167). Rewrite: "At one point I changed the step that builds the shorts. Before I changed it, I ran this test on the old code."

### CH9 - THE HARNESS

- **Line 262** (TERM: agent). "My harness is Claude Code." CH2 called Claude Code itself "a whole agent" (lines 91, 116). Now it is the program that runs an agent, and the listener has to rebuild what "an agent" is until line 269 spells it out. Rewrite: "My harness is Claude Code. Claude Code is the program, and each of my agents is a definition that it runs."
- **Line 266** (SETUP). "They read files, they run ffmpeg, and they write video code." Nobody has said that a video here is rendered from code (that arrives at line 372), so "video code", and "work that's mostly writing code" at line 286, have nothing to attach to. Rewrite: "They read files, they run ffmpeg, and they write the code that a video is rendered from."
- **Line 269** (TERM: effort level). "It has the agent's instructions, its model, its effort level, and the list of tools it can use." "Effort level" is never explained. Rewrite: "It has the agent's instructions, its model and the list of tools it can use. The fourth part is its effort level, which sets how hard the model thinks." (The definition is mine. The script has none.)
- **Line 272** (SETUP). "It returns its answer as JSON, and my code writes the file." Line 220 said "Every agent writes its answer to a file" (and line 158, "the file an agent wrote"), so the listener believed agents write their own files. Line 321 then says "My code saves that JSON" for every agent. Fix it at line 220: "Every agent's answer ends up in a file, and the code that uses that file checks it first."

### CH11 - A WORKFLOW, NOT AN AGENT

- **Line 298** (SETUP). "A model was choosing the next step, and one step never got started." CH2 told this story another way (line 91: "I told it which one was next"; line 94: a printed reminder was missed), so the listener can't tell whether he or a model was choosing. The two tellings have to match. If this one is right: "Back then, a Claude Code session ran the steps. So a model was choosing the next step, and one step never got started." (Line 91 then needs to agree.)
- **Line 312** (NUMBER). "Each failed image gets a rewritten prompt and one more try, and it stops after 2 rounds." "One more try" and "2 rounds" sound like two different limits, so the listener can't tell if a failed image gets 1 retry or 2. Rewrite: "Each failed image gets a rewritten prompt and another try. That loop stops after 2 rounds." Then say in a few words what one round is.
- **Line 316** (TERM: the image browser). "One time, it quit while it was waiting on the image browser." No browser has been mentioned, so the listener doesn't know what the agent was waiting on. Rewrite: "One time, it quit while it was waiting on the browser that makes the images."
- **Line 326** (SHAPE). "Images go out through ChatGPT." Written to mirror "Speech comes in through Whisper". By ear it could mean made by, sent to, or posted through ChatGPT. Rewrite, if I guessed the meaning right: "And the images are made with ChatGPT."

### CH12 - TRACING

- **Line 342** (TERM: tokens). "I can't see the tokens, the time or the cost of each model call." "Tokens" is never explained. Rewrite: "For each model call, I can't see how many tokens it used, which is how the text going in and out is counted. I can't see how long it took, or what it cost." (The definition is mine.)

### CH13 - MEMORY

- **Line 352** (VAGUE). "What's missing is memory across batches." One line earlier, long-term memory was "what it keeps between runs", and he has it, so this sounds like the thing he just said he has. Line 348 ("I only have part of it. There are 2 kinds") also sets up "one kind I have, one I don't", and that is not what follows. Rewrite: "What's missing is any memory of what my earlier batches covered."

### CH15 - MCP

- **Line 372** (VAGUE). "That's ffmpeg, Whisper, the browser, and Remotion, which renders video from React code." "The browser" has no job the listener knows of. Lines 316, 326 and 372 each give one piece of how the images get made, and no line puts the pieces together. Rewrite, if it is the same browser as line 316: "That's ffmpeg, Whisper, the browser that makes the images, and Remotion, which renders video from React code."

### CH16 - ONTOLOGY

- **Line 384** (SETUP). "A real knowledge graph would connect coins, people and topics across all my streams." "Coins" is the first hint of what the livestreams are about, and the script never says. Rewrite: "A real knowledge graph would connect the coins, the people and the topics I talk about, across all my streams." It still needs one earlier line that says what the streams are about. That line would also carry the Kaspa example (line 381).

### CH17 - NOT NEEDED

- **Line 392** (TERM: batch APIs, semantic caching). "I don't use batch APIs or semantic caching either. Both are ways to cut the cost of model calls." Neither is explained past "ways to cut the cost", so the listener can't match the two reasons that follow to the two terms. "Batch" is also this script's word for one livestream's output. Rewrite: "I don't use batch APIs, where you send many requests at once and get the answers later at a lower price. And I don't use semantic caching, where a question close to an old one gets the saved answer. Both cut the cost of model calls. But I'm on a subscription, and nothing in my system asks the same question twice." (The 2 definitions are mine.)

No stumbles in: CH10, CH14, CH18, CH19.

## C. PER CHAPTER

- **CH6 - EVALS.** He scores his clip-picking agent against his own keep-or-kill calls: it went from 82.7% of its picks kept to every pick kept, on samples he says are too small to prove anything, and because one prompt scored 100% and then 83.3% on the same stream, he trusts a measurement over a feeling. What I can't retell: which clips the 75 are, and what "on the same model" was for.
- **CH7 - GUARDRAILS.** Checks that he wrote in plain code block bad AI output and limit what each agent can do on every run, but nothing checks what goes into a model, so a web page could hijack the agent that writes his posts.
- **CH8 - TESTS.** Tests are for his own code and not for the AI's judgment: one run of the real graph with fake agents, 69 checks in about 15 seconds, proven by breaking the code 6 ways on purpose, and still started by hand.
- **CH9 - THE HARNESS.** Claude Code is the program that runs his agents with no window. He uses it over plain API calls because the steps need tools, and its limits (the tool list, a 10-minute cap on a tool call, a weekly cap on the strongest model) shaped the design.
- **CH10 - INFERENCE.** The strongest model only gets the judgment work, the next model down writes code, and mechanical work uses no model, so the weekly limit is not wasted.
- **CH11 - A WORKFLOW, NOT AN AGENT.** The graph fixes the order and each agent only decides inside its own step, with 5 named patterns and one rule, one agent per decision. The last 6 lines (321 to 329: structured output, durable execution, multimodal, grounded) are 4 more terms in a row, and I can't retell them as part of that point.
- **CH12 - TRACING.** He has logs but no tracing, so he can't see what each model call used or cost, and nothing ties a run to its agents. One shared ID is the first fix.
- **CH13 - MEMORY.** Inside a run the memory is the graph's saved state, between runs it is files on disk, and what the system lacks is knowing which topics earlier batches already covered.
- **CH14 - RAG.** He doesn't search a store of documents, because every agent is handed the few exact files it needs. It would only help for asking "have I already said this?" across past streams.
- **CH15 - MCP.** He doesn't need the standard plug for tools, because Claude Code's built-in tools and direct program calls cover everything. It would fit for asking Claude about batch status in a chat.
- **CH16 - ONTOLOGY.** He has no formal map of his subject, only fixed word lists: one file for his voice and terms, a glossary that fixes transcription mistakes, and fixed stage names for clips.
- **CH17 - NOT NEEDED.** Streaming, a server, agent-to-agent protocols, cost-cutting tricks and load tests don't apply to a job that runs one batch at a time on one PC.
- **CH18 - WHAT'S NEXT.** In order: take command access away from the posts agent, add one run ID for tracing, set up CI, then feed past keeps and kills to the clip picker as examples and relax the second gate if the evals hold, with memory, RAG and the rest further out. The sandbox that line 280 put "on my to-do list" is not in this list.
- **CH19 - THE CLOSE.** Every concept was a choice, and a good AI engineer can say why and what they turned down.

## D. SAME THING, TWO NAMES

- **keep / kill / delete / approve.** "keep or kill" (182, 183), "which clips I deleted at each gate" (190). CH5 said "approve the tightened clips" (166) for the second gate.
- **clip / short / pick / moment.** "picks the moments" (181), "its picks" (182, 198, 208), "the clips it proposed" (186, 190), "tightens each short" (221) against "the tightened clips" (166), "the shorts that were already finished" (249), "the images for one clip" (275), "planned the short" (315). The script never says where a clip turns into a short.
- **precision / the score.** In the replay part (206 to 210) "the score" is precision by its description, and it is never called that.
- **my labels / the ground truth / the record of my eval labels / my past keeps and kills.** 183, 184, 350, 404. "Ground truth" is introduced at 184 and never used again.
- **livestream / stream / batch / run**, for the one unit of work. "the same livestream" (206), "the same stream" (209), "on one batch" (210). Then "between runs" (350), "across batches" (352), "a new stream" (352).
- **the graph / the batch graph / the batch / the system.** "The graph had been saving" (190), "The batch also refuses to say it's done" (226), "the real batch graph" (242), "The system doesn't know" (352).
- **long-term memory / memory across batches / LangGraph's Store.** 350, 352, 353, 407. He has the first and is missing the second, and the fix for the second is named "long-term memory" again. The same gap also shows up twice: "memory across batches" (352) and RAG to ask "have I already said this?" (365). Line 407 lists them as 2 jobs.
- **How the images get made.** "a fake image generator" (242), "image generation" (275, 276), "the image browser" (316), "plain code makes the images" (318), "Images go out through ChatGPT" (326), "the browser" (372).
- **The image checker.** "another agent looks at every generated image" (222), "a judge" (312), "a separate agent" (318), "a separate judge" (319), "a judge agent" (326).
- **the agent that writes my posts / the posts agent.** 233 against 328, 362, 400.
- **MCP tools / an MCP server.** 374 against 409.
- **supervisor / orchestrator.** "The graph is a supervisor" (CH2, 123) against "the graph is the orchestrator" (309).
- **the queue / the posting queues.** 222 and 405 against 374.

One name, two things (the same problem in reverse):

- **agent.** Claude Code itself, "a whole agent" (CH2, 116), against each defined role that Claude Code runs (261 to 269).
- **routing.** The graph deciding what runs next (CH2: 98, 106, 123) against sending each kind of work to the model that fits it (305).
- **batch.** One livestream's output (CH1, 84) against "a batch job" (390) and "batch APIs" (392).
- **stream.** A livestream (352, 365, 384) against "stream the model's output" (390).
