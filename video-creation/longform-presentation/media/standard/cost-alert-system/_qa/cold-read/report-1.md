# cost-alert-system: cold read, round 1 (2026-12-05)

_Read on the first draft (1,468 spoken words, a CloudWatch alarm in layer 1, anomaly detection still in). The reader
could not write its own file, so this is its answer saved as returned. Line numbers are the first draft's._

## A. LOST

**Line 124**: "Its first node runs the fixed queries from layer 3."
- Unclear: lines 109-110 said a Lambda function runs the 3 queries when the alarm fires, so the listener can't tell if this node is that function, a second run of the same queries, or what starts the graph at all. This node was also not in the count given one line earlier (122).
- Cause: SETUP
- Rewrite: "The graph starts with a node that runs the 3 fixed queries from layer 3. Then it starts the 3 agents, and they run at the same time."
- Still missing after the rewrite, and I can't add it: what starts the graph, and how its first node relates to the Lambda function.

**Lines 130 and 135**: "It works out which team owns the thing that's costing money." / "The owner agent says it's the search team."
- Unclear: line 60 said there is one account per team, and the alert at line 93 already says "the search team's dev account", so the listener doesn't know what is left to work out. The agent's answer is the team that was already named.
- Cause: SETUP
- Rewrite: none possible without a new fact. The script needs one sentence before this line saying why the account's name doesn't already settle the owner.

**Line 130**: "It reads the resource's tags, which are labels a team puts on what it creates. And it looks the service up in the internal portal."
- Unclear: one item gets 3 names in 3 sentences ("the thing that's costing money", "the resource", "the service"). And the portal was only ever a budget form and a page of alarms (81, 88), never a place that knows who owns what.
- Cause: VAGUE
- Rewrite: "It reads the tags on that thing. Tags are labels a team puts on what it creates. And it looks the same thing up in the internal portal."
- If the portal holds a list of who owns what, line 81 or this line has to say so.

**Line 135**: "So the verdict is unexpected."
- Unclear: "So" hangs the verdict on the owner being the search team, which is not a reason. A pull request that switched models on purpose sounds expected, so the listener has to guess that the load test is what makes it unexpected.
- Cause: SETUP
- Rewrite: "The owner agent says it's the search team. So the verdict node has 2 pieces of evidence: the pull request from 2 days ago that switched to the large model, and a load test that's still running. Its verdict is unexpected."
- If the load test is the reason, the script should say that in so many words. I can't add it.

**Lines 152-153**: "Then it stops at the second gate and waits for that team's answer." / "the graph picks up right where it stopped."
- Unclear: the listener never hears what the team is asked to decide, or what the graph does with the answer. The next line (158) saves the agents' verdict and the reviewer's verdict, and the team's answer is in neither.
- Cause: SETUP
- Rewrite: "Then it stops at the second gate. It waits for that team to answer the ticket." The rest of 152 and 153 can stay as they are.
- Still missing: one sentence on what the graph does with the team's answer.

## B. STUMBLES

- **53** "The third is a first investigation in plain code." SETUP: investigation of what, and "plain code" only makes sense once "AI agents" is heard a sentence later. Rewrite: "The third is plain code that does a first investigation of the alert."
- **53** "And the fourth is AI agents" TERM (agents, not defined until 119, in chapter 6). Rewrite: "And the fourth is AI agents, with a person approving what they find. I'll say what an agent is when we get there."
- **56** "I'll show you what the same pieces are called on Azure and Google Cloud." SETUP: the promise is kept once (71). The Cost and Usage Report, Athena, Lambda and CloudTrail never get an Azure or Google name out loud, so the listener keeps waiting. Rewrite: "I'll use the AWS names as I go. For the alert, I'll also tell you what the same pieces are called on Azure and Google Cloud." The other fix is to keep the line and say the other names in chapters 5 and 6.
- **67** "SNS sends the team an email and a chat message, and that message is the alert." VAGUE: "message" names 2 things in one line (what the alarm sends SNS, what SNS sends the team). Rewrite: "The alarm notifies SNS, Amazon's notification service. SNS sends the team an email and a chat message. What the team gets is the alert."
- **96** "Which service is it coming from?" VAGUE: to an engineer "service" first means one of the team's own services. It turns out to mean a line on the cloud bill (112), and at 130 it flips back. Rewrite: "Which cloud service is the money going to?"
- **104** "The first 3 questions get answered the same way every time." VAGUE: the listener has to recall the order of a list heard once. Rewrite: "The first 3 questions, how big, which service, and when it started, get answered the same way every time."
- **107** "Amazon's service for running SQL on files." VAGUE: one line earlier the bill was "a table". Now it is "files". Rewrite: "I'd query that table with Athena, Amazon's service for running SQL on exported files."
- **109** "the same SNS message also starts a Lambda function." VAGUE: SNS was named once, 2 chapters back, and "the same message" points at it. Rewrite: "When the alarm fires, SNS, the notification service, gets the alarm's message. That same message also starts a Lambda function."
- **112** "almost all of the increase comes from AI models." VAGUE: in a video about an AI system, the listener needs a beat to work out these are AI models the account is paying for, not the AI in layer 4. Rewrite: "It says almost all of the increase comes from what the account spends on AI models."
- **126** "it picks each query from the last answer. If AI models are up, it asks which model. If servers are up, it asks which type." SHAPE: by ear, "servers are up" means the servers are running, and "picks each query from the last answer" sounds like the query is taken out of the answer. Rewrite: "It keeps digging into the bill, and it chooses each new query based on the last answer. If the spend on AI models is up, it asks which model. If the spend on servers is up, it asks which type."
- **132** "Then one more node reads what the 3 agents found and writes a verdict." VAGUE: the script never says if this node is an AI model or plain code. Line 149 ("an AI's word") and line 158 ("the one the agents wrote") only make sense if it is AI. Rewrite, if that is the case: "Then one more node, also an AI model, reads what the 3 agents found and writes a verdict."
- **142-143** "Before the first gate, there's a conditional edge, which is an edge that picks the next node based on what the last node returned." SHAPE: the name and its definition come first and the point comes a line later. Line 121 also already said edges decide what runs next, so the listener wonders what is new. Rewrite: "Not every verdict needs a person. If the verdict is expected, the graph adds it to the alert and ends. Nobody gets pulled in. In the graph, that fork is a conditional edge, which is an edge that picks the next node based on what the last node returned."
- **143, 146** "adds its summary to the alert" / "They read the summary and the evidence, and they approve it, edit it, or overrule it." VAGUE: no node ever wrote a summary (132 wrote a verdict and listed evidence), and "it" could be the summary or the verdict. Rewrite 146: "They read the verdict and the evidence, and they approve the verdict, edit it, or overrule it." If the summary is a separate thing, line 132 has to say the node writes it.
- **149** "A ticket that tells another team it overspent shouldn't go out on an AI's word alone." SETUP: the ticket is the reason for the gate, but the listener only learns a ticket exists at line 150. Rewrite: "I'd put a person there for one reason. The next step is a ticket that tells another team it overspent, and that shouldn't go out on an AI's word alone."
- **162** "I'd let more alerts close on their own." VAGUE: "close" is a new word (143 said the graph "ends"), and it isn't said which alerts. Rewrite: "And if that score stays high, I'd let more alerts end the way the expected ones do, with nobody pulled in."

Not flagged, on the assumption a working engineer knows them, though the script explains none of them: AWS, Git repo, pull request, merged, pipeline, SQL, dev account, load test, ticket, read access.

## C. PER CHAPTER

- **CH1**: He is going to design a system that catches a runaway cloud bill early and explains it, in 4 layers: the alert, a way for teams to set it up themselves, a first investigation in code, then AI agents with a person approving.
- **CH2**: Every cloud account gets a monthly budget, Amazon's monitoring fires an alarm when the bill so far passes it and the team gets an email and a chat message, and anomaly detection catches sudden jumps that are still under budget.
- **CH3**: Teams set their own budgets in a form on the internal portal, the form changes a config file through a pull request the FinOps team approves, and Terraform turns that file into one alarm per account.
- **CH4**: The alert only says the account passed its budget, so someone has to work out by hand how big the increase is, where it comes from, when it started and whether it is expected.
- **CH5**: The first 3 questions are answered by 3 fixed SQL queries on the exported bill, run by a small function when the alarm fires, and the answers go into the alert.
- **CH6**: The "is it expected" question goes to 3 AI agents in a graph (cost, change, owner) that run at the same time, and then a node writes a verdict: expected, unexpected or unclear. I can't retell how the graph starts, why the owner needs finding, or why the example comes out "unexpected".
- **CH7**: An expected verdict ends the graph. Any other verdict waits for a FinOps reviewer, then a ticket goes to the owning team, and the graph saves its state to a database while it waits days for that team. I can't retell what the team's answer is used for.
- **CH8**: Saving the agents' verdict next to the reviewer's gives a score, the share of alerts where they agreed, and if it stays high more alerts can end without a person. The alert, the math and any change to the cloud stay in plain code.

## D. SAME THING, TWO NAMES

- What a team sets: "alerts" (53) / "budgets" (77, 79, 81). What gets created from it: "alarm" (86).
- "alarm" and "alert" are defined as 2 different things (65, 67) and sound alike. The script holds the line after 67, except "set alerts" (53).
- "anomaly detection" (69) / "anomaly alerts" (71).
- "AWS" (56, 64, 106, 109) / "Amazon" (64, 67, 107, 128). The script never says AWS is Amazon's cloud.
- The item that costs money: "the thing that's costing money" / "the resource" / "the service" (all in 130), "cloud resources" (86), "resource" (106).
- "service" means 3 things: an Amazon product (64, 67, 107), a line on the bill (96), and something looked up in the portal (130).
- The Cost and Usage Report: "a table" (106) / "files" (107).
- What the verdict node produces: "verdict" (122, 132, 135, 145, 158) / "summary" (143, 146) / "what they find" (53).
- Who writes the verdict: "one node that writes a verdict" (122), "one more node" (132) / "the agents" (158, 161) / "an AI" (149).
- The stops: "2 points where it waits for a person" (122) / "human gates" (140) / "gate" / "interrupt" (145). Each is tied to the last, so this one is followable.
- "AI models" is the thing running up the bill (112, 126, 134) and also what an agent is made of (119, 167).
- How an alert finishes: "the graph ... ends" (143) / "close on their own" (162).
- The first investigation: "a first investigation in plain code" (53, 102) / "3 fixed queries" (104) / "a Lambda function" (109) / the graph's "first node" (124).

## E. THE POINT

No chapter is about something he has or uses. The whole script is a design he would build, and the only signal is the word "I'd", first heard in line 52, the first line: "Here's how I'd design a system that catches it early". It never says straight out that the system is not built. From chapter 6 on the tense slips to the present ("The graph has 2 human gates", "the cost agent finds", "In my example"), so a listener who missed the "I'd" will think it exists.

What the design has, and how many, per chapter:

- **Whole system**: "I'd build it in 4 layers." Line 53, the 2nd line of the script. On time.
- **CH2**: "Layer 1 is the alert." 1st line of the chapter. The count is "Every big cloud has both pieces" (71), the 7th and last line: says it late. No line says one alarm per account until 86, in the next chapter.
- **CH3**: "So layer 2 is self-service, which means each team sets its own budgets." 3rd line. No count of its parts (a form, a config file, a pull request, Terraform, a portal page): never says it.
- **CH4**: "someone on the FinOps team has to answer 4 questions by hand." 2nd line. On time.
- **CH5**: "Layer 3 is the first investigation, and it's plain code." 1st line. "So I'd write them as 3 fixed queries." 2nd line. On time.
- **CH6**: "This graph would have 3 agents, one node that writes a verdict, and 2 points where it waits for a person." 4th line. On time, but the count is short: the next line adds a first node that runs the queries (124), and later come a conditional edge (142), a step that opens a ticket (150) and a last node that saves the record (158).
- **CH7**: "The graph has 2 human gates." 1st line. On time.
- **CH8**: "The last node saves 2 verdicts side by side" 1st line, "That record would give me an eval." 2nd line. One eval, one score. On time.
