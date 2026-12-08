# cost-alert-system: cold read, round 3 (2026-12-05)

_Read on the third draft (1,236 spoken words: the alert goes to the FinOps team, the answers go out as a follow-up, the
example is servers, 9 nodes and 2 human gates). The reader's answer saved as returned. Line numbers are the third
draft's._

## A. LOST

**Line 113 (CH6)**: "This graph would have 9 nodes. 3 are agents, one writes a verdict, and 2 wait for a person. The other 3 are plain code: one sends a follow-up, one opens a ticket, and one saves a record."
- Unclear: six kinds of node and five counts arrive in two sentences. The listener has not yet been told what the verdict, the ticket or the record are, so only "9 nodes, 3 agents" sticks.
- Cause: SHAPE
- Rewrite: "This graph would have 9 nodes. 3 of them are agents. One writes a verdict, which is the answer to that 4th question. And 2 stop and wait for a person. The other 3 are plain code. One sends a follow-up, one opens a ticket for the team that overspent, and one saves a record of the verdicts."

CH1, CH2, CH3, CH4, CH5, CH7, CH8: nothing lost.

## B. STUMBLES

**Line 52 (CH1)**: "catches it early, and then explains why."
- "Why" has no object in the first line of the video. VAGUE.
- Rewrite: "Here's how I'd design a system that catches it early, and then explains why it happened."

**Line 53 (CH1)**: "And layer 4 is AI agents, which I'll get to, with a person approving what they find."
- "Agents" is the one word here the listener doesn't know, and "which I'll get to" sounds like filler because he will get to every layer. TERM (agents).
- Rewrite: "And layer 4 is AI agents, with a person approving what they find. I'll explain what an agent is when we get there."

**Line 77 (CH3)**: "The form edits a config file in a Git repo that lists every account and its budget, and it opens a pull request."
- The description of the file is packed into the middle, so by ear it is the repo that lists the accounts. SHAPE.
- Rewrite: "There's a config file in a Git repo, and it lists every account and its budget. The form edits that file and opens a pull request."

**Line 119 (CH6)**: "It reads the recent pull requests"
- The only pull requests heard so far are the budget changes from CH3, so the listener thinks of those until line 120 corrects it. VAGUE.
- Rewrite: "It reads the recent pull requests on the company's code, and it reads CloudTrail, Amazon's log of who created or changed what." ("On the company's code" is my guess at which ones; confirm it.)

**Line 122 (CH6)**: "The owner agent runs next, because several teams share this account."
- "Because" sounds like the reason it runs next, when it is the reason the agent exists. SHAPE.
- Rewrite: "Several teams share this account, so the graph still has to find out whose spend this is. That's the owner agent, and it runs next. It looks up the search application in the internal portal, which lists who owns each application, and it finds the search team."

**Line 133 (CH7)**: "the graph sends it as a follow-up, and nobody gets pulled in."
- "Follow-up" already meant the function's 3 answers in line 101; this is a second one, and the line doesn't say who gets it. VAGUE.
- Rewrite: "If the verdict is expected, the graph sends that verdict as one more follow-up to the alert, and nobody gets pulled in. Any other verdict goes to the first gate."

**Line 137 (CH7)**: "a piece called a checkpointer keeps everything the graph has found in a database, so nothing has to stay running."
- By ear this parses as "everything the graph found in a database", and "a piece" of what is not said. SHAPE.
- Rewrite: "While it's paused, a piece of LangGraph called a checkpointer saves everything the graph has found so far. It saves it to a database, so nothing has to stay running."

**Line 142 (CH7)**: "Once the reviewer approves, the graph opens that ticket"
- Line 138 said the reviewer approves the verdict or changes it; the listener is never told what happens if they change it to expected. SETUP.
- Rewrite: "Once the reviewer signs off, the graph opens that ticket for the team that owns the application." (The missing branch needs a fact from the creator.)

**Line 144 (CH7)**: "waits for that team's answer, which can take days. When the search team says it was their load test, the graph picks up where it stopped."
- A gate was defined as waiting for "a person's decision", but the team only answers. The listener can't say what the answer changes, and the record in line 149 doesn't hold it. SETUP.
- Rewrite: "Then it stops at the second gate and waits for that team to answer the ticket. That can take days. When the search team answers that it was their load test, the graph picks up where it stopped." (What the answer is used for still needs a line from the creator.)

**Line 149 (CH8)**: "the one the AI wrote, and the one the reviewer approved."
- In line 138 "approve" meant leaving the AI's verdict unchanged, so this sounds like the same verdict twice. Line 152 clears it up two lines late. VAGUE.
- Rewrite: "For every alert a person reviewed, the record holds 2 verdicts side by side: the one the AI wrote, and the one the reviewer ended up with."

## C. PER CHAPTER

- **CH1**: Cloud bills can blow up, so he'd design a 4-layer system: an alert, budgets each team sets itself, plain code that does a first investigation, then AI agents with a person approving.
- **CH2**: Every cloud account gets a monthly budget, and when spend passes it, Amazon emails the team that watches the bill; the other big clouds have the same thing.
- **CH3**: Teams set their own budgets through a form that changes a config file by pull request, the bill-watching team approves it, and a pipeline creates the budgets in the cloud.
- **CH4**: The alert only says the budget was passed, so someone answers 4 questions by hand every time, and that is the work he'd automate.
- **CH5**: The first 3 questions are always answered the same way, so the alert triggers a small function that runs 3 fixed SQL queries on the bill and sends the answers as a follow-up.
- **CH6**: "Is it expected?" needs AI because each check depends on the last finding. Three agents find what is costing money, what changed and who owns it, and a model then rules expected, unexpected or unclear.
- **CH7**: The graph stops twice for people: a reviewer signs off on the verdict before a ticket goes to the owning team, then it waits days for that team's reply, with its state saved in a database. I can't retell what the team's reply is for.
- **CH8**: The system saves the AI's verdict next to the reviewer's, the score is how often they agree, and a high score lets more alerts skip the reviewer; most of the system is plain code, with AI only where the next step can't be known ahead.

## D. SAME THING, TWO NAMES

- **The stop points**: "2 wait for a person" (113), "human gates" (131), "gate" (133 onward); "interrupt" (136) is how one is built. Harmless once 131 lands.
- **The AI that writes the verdict**: "the verdict node" and "an AI model with no tools" (124), "an AI" (141), "the AI" (149, 152), "a model" (155). At 149 and 152 "the AI" could be heard as the agents.
- **Layer 3**: "plain code that does a first investigation" (53), "the first investigation" (94), "3 fixed queries" (96), "a Lambda function" and "the function" (100, 101, 115).
- **The reviewer**: "a person" (53, 141), "someone on the FinOps team" (87), "a reviewer on the FinOps team" (138), "the reviewer" (142, 149, 152). Harmless.
- **The owning team**: "another team" (141), "the team that owns the application" (142), "that team" (144), "the search team" (122, 144). Harmless.
- **Who the budget belongs to**: "each team set its own budget" (53) against "one budget for each account" (62) and "pick your account" (75). The example account is shared by several teams, so team and account are not the same thing.
- **The server**: "one large server type" (117), "that server type" (120), "a bigger server type" (126).
- **The load test**: "still running" (120), "never stopped" (126). Harmless.
- **The bill data**: "the full bill", "the Cost and Usage Report", "that table" (98), "the bill" (117). Harmless.

One name used for two things:
- **"follow-up"**: the function's 3 answers (101) and the graph's expected verdict (113, 133).
- **"approve"**: FinOps approves the pull request (78); the reviewer leaves the verdict unchanged (138); the reviewer signs off (142); the reviewer's final verdict even if changed (149).
- **"budget"**: the dollar amount (60) and the thing created in AWS (62, 80). Harmless.
- **"service"**: what the money is going to (88, 96, answered "servers" in 103) and Amazon's tools (62, 64, 98). Mild.

## E. THE POINT

No chapter is about something he has or uses. The whole script is a design, and it says so in line 52, the first line ("Here's how I'd design a system"), then holds to "I'd" and "would" throughout. The lines that say what the design has and how many:

| Chapter | Line | Quote | Position |
|---|---|---|---|
| CH1 | 53 | "I'd build it in 4 layers." | 2nd line |
| CH2 | 58, 62 | "Layer 1 is the alert." / "I'd create one budget for each account" | 1st and 3rd lines |
| CH3 | 73 | "I'd make it self-service, in 4 parts: a form, a config file, a pull request and a pipeline." | 2nd line |
| CH4 | 87 | "someone on the FinOps team has to answer 4 questions by hand." | 2nd line |
| CH5 | 94, 96 | "it's plain code. There's no AI in it yet." / "I'd write them as 3 fixed queries." | 1st and 2nd lines |
| CH6 | 113 | "This graph would have 9 nodes. 3 are agents, one writes a verdict, and 2 wait for a person. The other 3 are plain code" | 4th of 11 lines |
| CH7 | 131 | "The graph would have 2 human gates." | 1st line |
| CH8 | 149, 151 | "the record holds 2 verdicts side by side" / "That record would give me an eval." | 1st and 2nd lines |

None is "never says it" or "says it late". CH6's line comes before the walkthrough and after only the two definitions it needs, but it is the line flagged in A, so the count is said in a form the listener can't hold. The counts all add up across the script (9 nodes = 3 agents + 1 verdict + 2 gates + 3 plain code).
