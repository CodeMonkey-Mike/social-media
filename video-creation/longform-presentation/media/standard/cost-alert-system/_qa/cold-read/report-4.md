# cost-alert-system: cold read, round 4 (2026-12-05)

_Read on the fourth draft (1,227 spoken words: 8 nodes, one human gate). The reader's answer saved as returned. Line
numbers are the fourth draft's. Nothing lost; the 11 stumbles below were fixed afterwards (see `SCRIPT.md`, NOTES,
"Cold read") and the fixed lines were not read again by a fresh reader._

## A. LOST

Nothing lost in any chapter (CH1 to CH8). Every term the persona would not already know (SNS, FinOps, Terraform, Athena, Lambda function, CloudTrail, agent, LangGraph, node, edge, verdict, human gate, conditional edge, interrupt, checkpointer, eval) is explained at or before its use. The one exception is "agents" in line 53, listed under B.

## B. STUMBLES

Heaviest first: 112, 121, 130.

- **Line 112**: "3 of them are agents. One writes a verdict, which is the answer to that 4th question. One stops and waits for a person." "One" can be heard as one of the 3 agents, and the count only works if the listener adds it up; the definition in the middle breaks the count. Cause: VAGUE.
  - Rewrite: "This graph would have 8 nodes. 3 nodes are agents. 1 node writes a verdict, and the verdict is the answer to that 4th question. 1 node stops and waits for a person. And the last 3 nodes are plain code."

- **Line 121**: "It looks up the search application in the internal portal, which lists who owns each application, and it finds the search team." The app name "search" sits next to "looks up" and "finds", so it can be heard as a search feature of the portal; the portal's new role is packed between commas. Cause: SHAPE.
  - Rewrite: "Several teams share this account, so the owner agent runs next, to find whose spend this is. The internal portal lists who owns each application. The owner agent looks up the application called search there, and the owner is the search team."

- **Line 130** (runs through 136): "waits for a person's decision". What the person decides is not said until line 137, and what is at stake (the ticket) not until line 140. In between, the listener gets three new named parts in a row (conditional edge, interrupt, checkpointer) without knowing what the gate is for. Cause: SETUP.
  - Rewrite: "The graph would have one human gate. A human gate is a point where the graph stops and waits for a person's decision. Here, a reviewer on the FinOps team keeps the verdict or changes it. That's what people mean by human in the loop." Line 140 (why a person) would land better right after this, before the mechanics.

- **Line 53**: "And layer 4 is AI agents". "Agents" is not explained until line 109, four chapters later. Cause: TERM (agents).
  - Rewrite: "And layer 4 is where the AI comes in: AI agents, with a person approving what they find. I'll say what an agent is when we get there."

- **Line 80**: "Then a pipeline runs Terraform." "Pipeline" is never explained (also in line 73). The listener also can't tell whether Terraform's "a config file" is the budget file from line 77. Cause: JARGON (pipeline).
  - Rewrite: "Then a pipeline, which is an automated job, runs Terraform. Terraform is a tool that reads a config file and creates whatever that file describes in the cloud. Here, that's one budget per account." If it is the same file as line 77, say "that file".

- **Line 95**: "so I'd write them as 3 fixed queries". Queries against what? The table arrives one line later. Cause: SETUP.
  - Rewrite (swap the order of 95 and 97): "AWS can export the full bill as a table, called the Cost and Usage Report. The first 3 questions are how big, which cloud service, and when it started. Those get answered the same way every time, so I'd write them as 3 fixed queries on that table. I'd run them with Athena, Amazon's service for running SQL on stored files."

- **Line 100**: "sends the answers as a follow-up to the alert". A follow-up in what form, to whom? The listener guesses, and line 102 only half confirms it. Cause: VAGUE.
  - Rewrite: "The function runs the 3 queries. Then it sends the answers to the FinOps team, as a follow-up to the alert."

- **Line 114** (with 116 and 118): "Then the first 2 agents run at the same time." Then "The cost agent" and "The change agent" arrive with "the", as if already introduced. That these are the first 2 is only confirmed at line 121. Cause: SETUP.
  - Rewrite: "The Lambda function starts the graph and hands over its 3 answers. Then the first 2 agents run at the same time: a cost agent and a change agent."

- **Line 119**: "which moved an application called search to that server type". The link between the two agents' findings, which is the point of the example, rides on the single word "that", pointing back two lines. Cause: VAGUE.
  - Rewrite: "Here, it finds 2 things. One is a code change from 2 days ago. It moved an application called search onto that same large server type, the one the cost agent found. The other is a load test that's still running."

- **Line 123**: "its verdict is one of 3 answers". "3 answers" was just used in line 114 for the Lambda's query results, and "the 3 agents" is in the same line. Cause: NUMBER.
  - Rewrite: "Then the verdict node reads what the 3 agents found. It's an AI model with no tools. Its verdict is one of 3 choices: expected, unexpected, or unclear."

- **Line 136**: "It goes into a database, so nothing has to stay running." "It" and "nothing" both need a guess. Cause: VAGUE.
  - Rewrite: "While the graph is paused, a part of LangGraph called a checkpointer saves everything the graph has found so far. That goes into a database, so nothing has to stay running while the graph waits."

## C. PER CHAPTER

- **CH1**: A cloud bill can blow up fast, so he'd build a system in 4 layers: an alert, budgets each team sets itself, a code-only first investigation, then AI agents with a person approving what they find.
- **CH2**: Every cloud account gets a monthly budget; when spend passes it, AWS emails the team that watches the bill, and Azure and Google Cloud have the same thing.
- **CH3**: Teams set their own budget in a form that edits a file in Git; FinOps approves the change and an automated step creates the budgets in the cloud.
- **CH4**: The alert only says the account passed 5,000 dollars, so someone still has to work out by hand how big, which service, since when and whether it's expected. That is what he'd automate.
- **CH5**: The first 3 questions are always answered the same way, so a small function set off by the alert runs 3 fixed SQL queries on the exported bill and sends the answers: up 38 percent from last week, almost all servers, started 2 days ago.
- **CH6**: "Is it expected?" needs open-ended digging, so 3 AI agents (cost, change, owner) investigate inside an 8-node graph and a fourth AI step gives a verdict; here it is unexpected, because a load test never stopped.
- **CH7**: Any verdict other than "expected" pauses the graph for a FinOps reviewer, who keeps or changes it before a ticket goes to the owning team, because that ticket shouldn't go out on an AI's word alone.
- **CH8**: The system saves the AI's verdict next to the reviewer's; how often they agree is the score, and if it stays high more alerts skip the reviewer. Overall it is mostly plain code, with a model only where the next step can't be known ahead.

## D. SAME THING, TWO NAMES

- **The person at the gate**: "a person" (53, 112, 130), "someone" (135), "a reviewer on the FinOps team" (137), "the reviewer" (141, 146, 149). "Reviewer" first appears at 137.
- **The gate node**: "One stops and waits for a person" (112), "human gate" (130), "the gate" (132, 135, 137), "human in the loop" (130).
- **The bill data**: "the full bill", "a table", "the Cost and Usage Report", "that table" (97), "the bill" (116).
- **The server finding**: "servers" (102), "one large server type" (116), "that server type" (119), "a bigger server type" (125).
- **The team that gets the ticket**: "the search team" (121), "another team" (140), "the team that owns the application" (141).
- **The AI**: "AI agents" (53), "an AI model" (109, 123), "AI" (93, 140), "the AI's decisions" (148, meaning only the verdict node's verdicts), "a model" (152).
- **The bad outcome**: "something wrong" (88) becomes "unexpected" (123, 125).
- **One name, two things**:
  - "budget" is the dollar amount (60, 75) and the object created in AWS Budgets (62, 80).
  - "answers" is the Lambda's 3 query results (100, 114), the verdict's 3 possible values (123), and "the answer to that 4th question" (112).
  - "config file" is the budget list in Git (73, 77) and Terraform's input (80), never said to be the same file.

## E. THE POINT

The script never claims he has this system. It is a design, said straight in line 52 ("Here's how I'd design a system") and held with "I'd" throughout, so the lines below are the count line of each part of the design.

- **CH1**: "I'd build it in 4 layers." Line 2 of 2 (line 53). Says it early.
- **CH2**: "Layer 1 is the alert." Line 1 (58). The count, "I'd create one budget for each account", is line 3 of 5 (62). Fine.
- **CH3**: "So I'd make it self-service, in 4 parts: a form, a config file, a pull request and a pipeline." Line 2 of 6 (73). Says it early.
- **CH4**: "So someone on the FinOps team has to answer 4 questions by hand." Line 2 of 3 (87). Says it early.
- **CH5**: "Layer 3 is the first investigation, and it's plain code, with no AI yet." Line 1 (93). The count, "3 fixed queries", is line 2 of 6 (95). Says it early.
- **CH6**: "This graph would have 8 nodes. 3 of them are agents. One writes a verdict... One stops and waits for a person. And the last 3 are plain code." Line 4 of 11 (112), after the agent and LangGraph definitions and before the walk-through. Says it in time, but the wording is the top stumble in B.
- **CH7**: "The graph would have one human gate." Line 1 of 8 (130). Says it first.
- **CH8**: "That record would give me an eval." Line 2 of 5 (148). Says it late and soft: it never says how many evals or on what. Line 148 says "the AI's decisions", and only line 149 shows the score covers the verdict node alone, 1 of the 4 AI nodes. If that is the design, a straight line is missing, such as: "That record would give me one eval, and it's on the verdict node."
