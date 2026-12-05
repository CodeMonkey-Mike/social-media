## A. LOST

**CH6 - EVALS:** nothing lost.

**CH7 - GUARDRAILS:** nothing lost.

**CH8 - TESTS:** nothing lost.

**CH9 - THE HARNESS**

- **Line 266 (and 271):** "My harness is Claude Code. Claude Code is the program, and each of my agents is a definition that it runs."
  - Unclear: line 116 told me Claude Code "is a whole agent" that "calls that same API over and over"; now Claude Code is the thing that runs agents and an agent is "a definition", a word the script does not explain until line 273, so until then I can't say what an agent is.
  - Cause: TERM ("definition"; and "agent" changes meaning with no warning).
  - Rewrite: "My harness is Claude Code. Earlier I called Claude Code an agent. To be exact, Claude Code is the program, and each of my agents is a definition that it runs. A definition is just a Markdown file with 4 parts. It has the agent's instructions, its model and the list of tools it can use. The fourth part is its effort level, which sets how hard the model thinks." This is line 273 moved up. Lines 267 to 271 then follow as written.

**CH10 - INFERENCE:** nothing lost.

## B. STUMBLES

**CH6 - EVALS**

- **192:** "They don't say which version of the prompt was used."
  - Unclear: "the prompt", and the idea that it has versions, is used two lines before line 194 says what it is.
  - Cause: TERM (the prompt).
  - Rewrite: say 194 first. "The clip picker works from a prompt. When I say the prompt, I mean everything that tells the clip picker what to do. That's its instruction file, the 2 guides it reads, and the message the graph sends it. If I change any of those, it counts as a new version. Those older labels are missing one thing. They don't say which version of the prompt was used."
- **195:** "Today that adds up to 254 labels over 28 batches."
  - Unclear: "that" comes right after an aside about what a prompt is, and I can't tell if 254 includes the 168 older labels or counts only the ones since November 13th.
  - Cause: VAGUE.
  - Rewrite: "Today, with the older labels counted in, I have 254 labels over 28 batches." (168 older plus 43 clips at 2 gates makes 254, so it is the total, but nobody works that out by ear.)
- **197:** "So now I can compare the clip picker before November 13th and after it."
  - Unclear: the only thing the script says happened on November 13th is that he started measuring, so I had to guess what is different about the clip picker afterwards. The answer (the prompt now has versions) comes at line 200, and what he changed in the prompt is never said.
  - Cause: SETUP.
  - Rewrite: "So now I can compare the clip picker before November 13th with the clip picker since then, where the prompt has had 2 versions." Line 200 then starts: "On the first of those versions, I kept every clip it proposed, 28 out of 28." The jump from 82.7% to 28 out of 28 still has no stated cause. One clause on what changed in the prompt would give it one.
- **198:** "These scores come from real batches. Scoring real runs this way is called an online eval."
  - Unclear: no score has been given yet, so "These scores" and "this way" point at nothing.
  - Cause: VAGUE.
  - Rewrite: move it after line 202, as "All of those scores come from real batches. Scoring real runs this way is called an online eval." It then runs straight into "The other way to measure" at 204.
- **199:** "Before evals, the clip picker proposed 75 clips, and I kept 62 of them."
  - Unclear: at line 191 the same period was "168 labels"; the 2 filters in line 197 explain the drop, but nothing ties them to the number.
  - Cause: NUMBER.
  - Rewrite, directly after 197: "Counted that way, before evals, the clip picker proposed 75 clips, and I kept 62 of them. That's a precision of 82.7%."

**CH7 - GUARDRAILS**

- **228:** "The second place is on actions, meaning what an agent is allowed to do."
  - Unclear: line 222 said a guardrail "looks at what the AI actually produced". A limit on actions does not, and neither would the input check at line 236, so the definition I was given fits only the first of the 3 places.
  - Cause: TERM (guardrail).
  - Rewrite of 222: "A guardrail is a check or a limit that applies every single time the system runs. It blocks a bad result before it goes any further." And at 223: "The first place is on what the AI outputs. There, the check looks at what the AI actually produced."
- **229:** "Each agent only gets the tools it needs."
  - Unclear: "tools" is new here, and the script never says what an agent's tool is. The first examples come at line 270.
  - Cause: TERM (tools).
  - Rewrite: "Each agent only gets the tools it needs. A tool is one thing an agent can do, like reading a file or running a command."
- **239:** "The cheapest fix is to take away the posts agent's ability to run commands."
  - Unclear: at line 229 I was told "Each agent only gets the tools it needs", so I can't tell if the posts agent needs commands or was given too much.
  - Cause: SETUP.
  - Rewrite: none without a fact only the writer has. Say at 237 why the posts agent has command access today, or stop 229 from claiming every agent is already at the minimum.

**CH8 - TESTS:** none.

**CH9 - THE HARNESS**

- **278:** "Claude Code stops any single tool call after 10 minutes."
  - Unclear: "tool call" is insider wording for one use of a tool.
  - Cause: JARGON.
  - Rewrite: "Claude Code stops any single use of a tool after 10 minutes."
- **279:** "My images are made in a browser, one at a time, and a short's images take longer than 10 minutes."
  - Unclear: this is the first I hear that a short has images of its own. Nothing says what in a browser makes them, and I only learn at 280 that an agent was the one making them, which is the reason the 10-minute rule applied.
  - Cause: SETUP.
  - Rewrite: "Each short has its own generated images. An agent used to make them, in a browser, one at a time, and a short's images take longer than 10 minutes."
- **279:** "and one short's images once took 146 minutes."
  - Unclear: I can't tell what the 146 minutes shows: the cut-offs piling up, or how long the job really takes.
  - Cause: NUMBER.
  - Rewrite (order only, the reason is the writer's to add): "So the image step kept getting cut off. One time, one short's images took 146 minutes."

**CH10 - INFERENCE**

- **290:** "Work that's mostly writing code runs on Opus."
  - Unclear: I don't know which work in a video pipeline is writing code. The only hint was half a sentence at line 270 ("they write the code that renders a video"), and line 294 then says rendering uses no model at all.
  - Cause: VAGUE.
  - Rewrite: "Work that's mostly writing code, like the code that renders a video, runs on Opus."

## C. PER CHAPTER

- **CH6:** "He scores one agent, the clip picker, against his own keep-or-kill calls: it went from 82.7% of its clips kept to 28 of 28 and 15 of 15 on the 2 prompt versions since he started measuring, and since the same prompt on the same livestream once scored 100% and then 83.3%, he calls that a good sign and not proof." I could not tell my friend why it got better.
- **CH7:** "His guardrails are checks in his own plain code that block bad AI output on every run, like a 15% cap on cut words, and the hole is that nothing checks what goes in, so a web page could trick the posts agent, which can run commands on his PC."
- **CH8:** "He tests his code, not the AI, with one test that runs the whole real graph on fake agents, 69 checks in about 15 seconds, because his bugs happen between the steps and not inside one function, and nothing runs it automatically yet."
- **CH9:** "Claude Code is the program that runs his agents, the graph starts it like any command-line program, an agent is a Markdown file whose tool list is its only limit, and Claude Code's 10-minute cutoff made him move image generation into plain code." I could only retell this from line 273 on.
- **CH10:** "He puts judgment work on the strongest model, code-writing work on the next one down and mechanical work on no model at all, so the weekly limit is not spent where no judgment is needed."

## D. SAME THING, TWO NAMES

- **Claude Code:** "Anthropic's coding agent" (91), "a whole agent" (116), then "my harness" and "the program" (266).
- **An agent's own file:** "its own definition" (155), "its instruction file" (194), "a definition" (266, 271), "a Markdown file with 4 parts" (273). I can't tell if the instruction file at 194 is the definition at 273.
- **What the graph sends an agent:** "a prompt with file paths" (155), "the message the graph sends it" (194).
- **One livestream's worth of work:** "batch" (191, 195, 198, 204), "run" (198), "livestream" (205, 206, 208, 211, 212). "20 batches" and "one livestream" count the same unit.
- **The 2 periods:** "before that date" (190), "older labels" (192), "before November 13th" (197), "Before evals" (199); and "since November 13th" (193), "after it" (197), "Since then" (200).
- **The non-AI side:** "the graph" (191, 194, 230, 267), "the code that uses that file" (224), "my code" (225, 276), "plain code" (232, 233, 280, 294). I can't tell if "my code" is the graph or something beside it.
- **Whatever makes the decisions:** "the AI" (180, 222, 223, 245), "an agent" (181, 224), "a model" (232, 236).
- **Trying again after a failure:** "retried" (168, 229), "restarts" (282, 283).
- **Making the images:** "generated image" (226), "image generator" (246), "the image step" (279), "image generation" (280).
- **The replay number:** "a replay score" (208), "the precision" (208), "the score" (211, 212).

The reverse also happens, one name for two things: "prompt" is the message with file paths at 155 and the whole bundle at 194; "agent" is Claude Code itself at 116 and a definition it runs at 266; "cut" is plain code cutting clips at 137 and 294 and an agent cutting words at 225 and 233; "checks" are guardrails at 222 and 232 and the test's 69 checks at 247.
