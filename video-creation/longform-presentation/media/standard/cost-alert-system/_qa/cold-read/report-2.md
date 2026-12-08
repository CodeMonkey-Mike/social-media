# cost-alert-system: cold read, round 2 (2026-12-05)

_Read on the second draft (1,229 spoken words: AWS Budgets in layer 1, a shared dev account, the 9-node graph). The
reader's answer saved as returned. Line numbers are the second draft's._

## A. LOST

**Line 66**: "…and SNS emails the team. That email is the alert."
- Unclear: which team gets the email. Line 62 just said several teams share the account, line 90 has the FinOps team doing the investigation, and line 144 says the ticket is what tells the owning team it overspent. The listener guesses who reads the alert for the rest of the video.
- Cause: VAGUE ("the team").
- Rewrite (the bracket is a fact only the author has): "When the spend passes the budget, AWS Budgets notifies SNS. SNS is Amazon's notification service. SNS sends an email to [who: the teams on the account / the team that watches the cloud bill]. That email is the alert."
- If the answer is the FinOps team, that name is not introduced until line 75.

**Lines 104, 106, 136**: "The function runs the 3 queries and adds the answers to the alert." / "So now the alert says more." / "the graph adds it to the alert"
- Unclear: line 66 said the alert is an email, and line 103 said SNS sends it at the same moment it starts the function. The listener can't picture adding to an email that already went out. Is it a second email, or does the first one wait?
- Cause: VAGUE ("the alert").
- Rewrite (pick one and use the same words at line 136): "The function runs the 3 queries and sends the answers [as a follow-up to the alert / inside the alert email]."

**Line 116**: "3 are plain code."
- Unclear: the listener never hears which 3. The agents get names, the verdict node gets a name, the 2 gates get names. Adding to the alert (136), opening the ticket (145) and the record (153) might be the 3, but nothing says so, and only the record is called a node. Line 159 ("most of this system is plain code") leans on this count.
- Cause: NUMBER.
- Rewrite (the bracket is the author's): "This graph would have 9 nodes. 3 are agents. One writes a verdict. 2 wait for a person. And 3 are plain code: [name the 3]." Then say "that's one of the plain code nodes" when each one comes up.

## B. STUMBLES

- **Line 53**: "layer 4 is AI agents". TERM: "agents" is not explained until line 113. Rewrite: "And layer 4 is AI agents, which I'll explain when we get there, with a person approving what they find."
- **Line 83**: "a tool that creates in the cloud whatever a config file describes". SHAPE: the word order is for the eye. Rewrite: "Then a pipeline runs Terraform. Terraform is a tool that takes a config file and creates whatever it describes in the cloud. Here, that's one budget per account."
- **Line 103**: "When SNS sends out the alert". TERM: SNS was explained once, three chapters back, and the listener has to dig for it. The Lambda definition is also packed into the same sentence. Rewrite: "When SNS, the notification service, sends out the alert, it also starts a Lambda function. A Lambda function is a small piece of code that AWS runs only when something calls it."
- **Line 106**: "Almost all of that increase is the account's spending on AI models." SHAPE. Rewrite: "Almost all of that increase is going to AI models."
- **Line 120**: "it finds one large model behind most of the increase". VAGUE: line 113 just said an agent is an AI model, so the listener first hears "model" as one of the agents. "Large" is not explained either. Rewrite: "Here, it finds that one large AI model is behind most of the increase. That's a model the account is paying for, not one of the agents."
- **Line 123**: "switched the search application to that model". SETUP: "the search application" is a first mention said as if already introduced, inside a sentence carrying two findings. Rewrite: "Here, it finds 2 things. One is a pull request from 2 days ago. It switched an application, the search application, to that model. The other is a load test that's still running."
- **Line 125**: "It looks up the search application in the internal portal". SETUP: line 118 said the 3 agents run at the same time, and the change agent only found the search application one line ago. The listener can't tell how the owner agent knows which application to look up. This needs one fact from the author, so no rewrite.
- **Line 137**: "That fork is a conditional edge". SETUP: only one branch has been heard; the other arrives at line 139. Rewrite, moved after the first sentence of 139: "Any other verdict goes to the first gate. That split is a conditional edge. It's an edge that picks the next node based on what the last node returned."
- **Line 140**: "a checkpointer keeps everything…". TERM: the name comes first, as if known. Rewrite: "While it's paused, everything the graph has found is kept in a database, so nothing has to stay running. The piece that saves it is called a checkpointer."
- **Line 141**: "They approve the verdict, edit it, or overrule it." VAGUE: the verdict is one of 3 answers (line 127), so the listener can't tell "edit" from "overrule". Line 145 only says what happens on approve. This needs the author to say what an edit changes, so no rewrite.
- **Line 155**: "which measures how good the AI's decisions are with numbers, and not with a feeling". SHAPE: it is heard as "decisions are with numbers". Rewrite: "That record would give me an eval. An eval puts a number on how good the AI's decisions are, so I'm not going by a feeling."

## C. PER CHAPTER

- **CH1**: Cloud bills blow up, so he'd design a 4-layer system: an alert, budgets each team sets itself, code that does a first investigation, then AI agents with a person signing off.
- **CH2**: Every cloud account gets a monthly budget, and when spend passes it the cloud sends an email. I can't say who gets that email.
- **CH3**: Teams set their own budget in a form. The form changes a config file through a pull request, the FinOps team approves it, and a pipeline creates the budgets.
- **CH4**: The alert only says the account passed 5,000 dollars, so a FinOps person answers 4 questions by hand. That is the work he'd automate.
- **CH5**: The first 3 questions are fixed SQL queries on the exported bill, run by a small function when the alert fires. How the answers reach an alert that was already sent, I can't say.
- **CH6**: The 4th question, "is it expected", goes to a 9-node graph. Three agents look at the cost, what changed and who owns it, then an AI writes a verdict: expected, unexpected or unclear. I can't name the 3 plain-code nodes.
- **CH7**: The graph stops twice for people. A FinOps reviewer checks the verdict before a ticket goes to the owning team, then the graph waits, maybe days, for that team's answer.
- **CH8**: It saves the AI's verdict next to the reviewer's. The share where they agree is the score, and if it stays high more alerts skip the reviewer. Most of the system is plain code.

## D. SAME THING, TWO NAMES

- **The stops for a person**: "a person approving what they find" (53), "2 wait for a person" (116), "human gates" (134), "gate", "human in the loop", "interrupt" (139).
- **The person at the first gate**: "someone on the FinOps team" (81, 90), "a reviewer on the FinOps team" (141), "the reviewer", "a person".
- **The team that owns the spend**: "the team" (66), "another team" (144), "the team that owns the application" (145), "that team" (147), "the search team" (125, 148).
- **Layer 3**: "the first investigation", "plain code", "3 fixed queries", "a Lambda function", "the function".
- **The bill data**: "the full bill", "a table", "the Cost and Usage Report", "stored files" (all in line 101), "the bill" (120).
- **The verdict writer**: "one writes a verdict" (116), "the verdict node, which is also an AI model" (127), "the AI" (144, 153, 155, 156). Nothing says why it is counted apart from the 3 agents when it is also an AI model.
- **"Model", one word for two things**: what the agents and the verdict node are (113, 127, 159), and the thing costing money (106, 120, 123, 129).
- **"The record", one word for two things**: the last node (153) and the data it saves (155).
- **"The alert", one word for two things**: the email that says the account passed 5,000 dollars (66, 88) and the fuller message with answers and a verdict (104, 106, 136).
- **The application**: "the search application" (123, 125), "the application" (145).

## E. THE POINT

No chapter says he has or uses any of this. Every line is "I'd", and line 52 says straight out that it is a design. These are the lines that give the design's counts.

- **CH1**: "I'd build it in 4 layers." Second line, on time.
- **CH2**: "I'd give every account a budget" is the second line, and "I'd create one budget for each account" is the third. On time.
- **CH3**: "So I'd make it self-service, in 4 parts: a form, a config file, a pull request and a pipeline." Third line, before the explanation. On time.
- **CH4**: "someone on the FinOps team has to answer 4 questions by hand." Second line. On time.
- **CH5**: "I'd write them as 3 fixed queries." Second line. On time. The other pieces of the layer (the bill export, Athena, the Lambda function) are never counted up front the way CH3 does.
- **CH6**: "This graph would have 9 nodes. 3 are agents, one writes a verdict, 2 wait for a person, and 3 are plain code." Fourth line, after agent and LangGraph are defined and before the walk-through. On time, but the 3 plain-code nodes are never named (see A).
- **CH7**: "The graph would have 2 human gates." First line.
- **CH8**: "it saves 2 verdicts side by side" is the first line, and "That record would give me an eval" is the second. It never says "one eval" or "one score" as a count, though only one is described.
