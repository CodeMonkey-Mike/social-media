# cost-alert-system: SCRIPT

_A scripted standard video (`video-creation/longform-presentation/skills/script/script.md`) for AI Engineering
Simplified: how I'd design a cloud cost alert system for a company from beginning to end, and where LangGraph agents
and a person fit into it. A design, said as one: every line is "I'd" or "would", nothing is said as already built
(Mike, 2026-12-05). Every fact and every number comes from `RESEARCH.md` in this folder. Every service and every
LangGraph term is introduced in one plain sentence the first time it is said. The company, the account, the budget
and the alert are made up. Target: 7 minutes, 8 at most (Mike, 2026-12-05)._

| Setting | Value |
|---|---|
| project | cost-alert-system |
| channel | AI Engineering Simplified |
| silence | 800 ms min-silence, 300 ms left between sentences (the track preset) |
| enhance speech | on |
| vertical | on |
| short | on |
| yt post | on |

## PRODUCTION CONVENTIONS

The same tags as a long-form edited screenplay. This track uses 5 of them.

| Tag | Means |
|---|---|
| 🖥️ `[SCREENSHARE]` | spoken, on the screen share as filmed: the deck slide named in the note above it, with your webcam. Say it to the camera |
| 🗣️ `[COVER]` | spoken, while a card fills the whole frame. Your webcam is hidden, so you can read the line |
| 👤 `[FACE]` | spoken to the lens, on your full-camera OBS scene: switch to it before the line, back after it. The video centres your face. 2 face scenes in this video, the open (2 lines) and the takeaway |
| 🎬 `[SHOW]` | what is on screen for the `[COVER]` lines above it. It starts with the card's name from the CARDS table; a dot and a second word, as in `graph.review`, is the same card with a different part lit. Not spoken |
| 💬 `[NOTE]` | a note to you. Not spoken |

## CARDS

Every AWS box on a chart carries its plain one-line description under its name (AWS Budgets: TRACKS SPEND AGAINST A
BUDGET, SNS: NOTIFICATIONS, Lambda: CODE THAT RUNS WHEN CALLED). The example account, its budget and the alert are
made up.

| id | kind | shows | states | numbers |
|---|---|---|---|---|
| trajectory | card | THE TRAJECTORY, 3 rows, each with one arrow. REVENUE, arrow up: GROWING. EXPENSES, arrow down: SHRINKING. PROFIT, arrow up: MORE OF IT. Under the rows: A COST ALERT SYSTEM WORKS ON THE EXPENSES SIDE. No figures and no chart axis: it shows a direction, not data | | |
| whole-system | chart-still | System-design chart, THE COST ALERT SYSTEM, 4 layers left to right: 1 THE ALERT, 2 SELF-SERVICE, 3 THE FIRST INVESTIGATION (PLAIN CODE), 4 AGENTS AND A PERSON. `all` lights every layer; each other state lights one layer and dims the rest | alert, self-service, first-pass | 4, 1, 2, 3 |
| alert-flow | animated-chart | System-design chart of one alert, left to right: the account `shared-dev` (A DEV ACCOUNT SEVERAL TEAMS SHARE) -> its BUDGET, 5,000 DOLLARS A MONTH -> AWS Budgets (TRACKS SPEND AGAINST A BUDGET), with ONE BUDGET PER ACCOUNT and UPDATED UP TO 3 TIMES A DAY under it -> SNS (NOTIFICATIONS) -> an email to THE FINOPS TEAM (THE TEAM THAT WATCHES THE CLOUD BILL), labelled THE ALERT. Animated: each part lights as he names it, ending with all of it lit | | 5,000, 3 |
| three-clouds | card | THE SAME ALERT ON 3 CLOUDS, a row per cloud. AWS: AWS BUDGETS (the older way: a CloudWatch billing alarm). AZURE: BUDGETS IN MICROSOFT COST MANAGEMENT. GOOGLE CLOUD: CLOUD BILLING BUDGETS. Under the rows: ON ALL 3, AN ALERT DOESN'T STOP THE SPENDING | | 3 |
| self-service | animated-chart | System-design chart, SELF-SERVICE IN 3 STEPS, left to right: an engineer -> 1 a FORM in THE INTERNAL PORTAL (pick your account, type a budget) -> 2 AN APPROVAL by THE FINOPS TEAM -> 3 CODE CREATES THE BUDGET in AWS Budgets -> ONE BUDGET PER ACCOUNT. Animated: each part lights as he names it, ending with all of it lit | | 3, 1, 2 |
| alert-message | card | THE ALERT, AS IT ARRIVES, drawn as an email. `before`: one line, "shared-dev passed its 5,000 dollar budget". `after`: the same email, and under it A FOLLOW-UP with 3 answers: SPEND IS UP 38% FROM LAST WEEK. ALMOST ALL OF IT: SERVERS. IT STARTED 2 DAYS AGO | before, after | 5,000, 38, 2, 3 |
| four-questions | card | 4 QUESTIONS AFTER EVERY ALERT: HOW BIG IS THE INCREASE? WHICH CLOUD SERVICE? WHEN DID IT START? IS IT EXPECTED? `all`: the 4 rows lit. `three`: the first 3 rows lit and bracketed FIXED QUERIES, the 4th dimmed | all, three | 4, 3 |
| first-pass | chart-still | System-design chart, left to right: SNS -> a Lambda function (CODE THAT RUNS WHEN CALLED) -> 3 FIXED QUERIES -> Athena (SQL ON STORED FILES) -> the Cost and Usage Report 2.0 (THE FULL BILL AS A TABLE) -> THE ANSWERS, SENT AS A FOLLOW-UP. A second arrow out of the function: STARTS THE GRAPH. `report` lights the report; `athena` lights Athena and the 3 queries; `function` lights SNS, the Lambda function and the answers | report, athena | 3 |
| graph | chart-still | System-design chart of the LangGraph graph, 8 NODES: the COST and CHANGE agents side by side -> the OWNER agent -> VERDICT -> a CONDITIONAL EDGE with 2 ways out: EXPECTED goes to SEND A FOLLOW-UP; anything else goes to REVIEW (THE HUMAN GATE, THE FINOPS TEAM) -> OPEN A TICKET (skipped when the reviewer says it's expected). Every way ends at SAVE A RECORD. A database under the gate, labelled CHECKPOINTER and DynamoDB (AN AMAZON DATABASE). The whole graph sits inside a frame labelled Amazon Bedrock AgentCore Runtime (HOSTS AI AGENTS). The 3 plain-code nodes (SEND A FOLLOW-UP, OPEN A TICKET, SAVE A RECORD) are drawn in one style, the 4 AI nodes in another. `all` lights the whole graph; each other state lights one part and dims the rest. In the `verdict` state the node shows its 3 choices (EXPECTED, UNEXPECTED, UNCLEAR) and the words STRUCTURED OUTPUT: A FIXED FORMAT CODE CAN USE | all, verdict, gate, ticket, record | 8, 3, 2 |
| three-agents | chart-still | System-design chart of the 3 agents, each with its job, its tools and what it found in the example; one lit per state. COST: KEEPS DIGGING INTO THE BILL, its tool READ-ONLY QUERIES, FOUND: ONE LARGE SERVER TYPE IS MOST OF THE INCREASE. CHANGE: WHAT CHANGED WHEN THE SPEND STARTED, its tools RECENT CODE CHANGES and CloudTrail (THE LOG OF WHO CHANGED WHAT), FOUND: A MOVE TO THAT SERVER TYPE 2 DAYS AGO, A LOAD TEST STILL RUNNING. OWNER (RUNS AFTER THE OTHER 2): WHOSE SPEND IS IT, its tool THE INTERNAL PORTAL (WHO OWNS EACH APPLICATION), FOUND: THE SEARCH TEAM | cost, change, owner | 3, 2 |
| verdict-example | card | THE VERDICT: UNEXPECTED, with its evidence in 3 rows. COST: ONE LARGE SERVER TYPE IS MOST OF THE INCREASE. CHANGE: A CODE CHANGE 2 DAYS AGO MOVED THE SEARCH APPLICATION TO IT, AND A LOAD TEST IS STILL RUNNING. OWNER: THE SEARCH TEAM | | 3, 2 |
| score | card | 2 VERDICTS PER ALERT: a small table of made-up alerts with a column THE VERDICT NODE and a column THE REVIEWER, a tick where they match. `agreement`: the table, and under it THE SCORE: HOW OFTEN THEY AGREE. `trace`: one row where the 2 differ is lit, and under it THE TRACE OF THAT RUN: EVERY MODEL CALL AND EVERY TOOL CALL, IN ORDER | trace | 2 |
| guardrails | card | 3 GUARDRAILS ON THE AGENTS. Above the rows: A CHECK AROUND THE MODEL, BEFORE A BAD ACTION OR A BAD ANSWER DOES DAMAGE. A row each: READ-ONLY TOOLS (AN AGENT CAN LOOK, IT CAN'T CHANGE ANYTHING). EVERY NUMBER IS CHECKED AGAINST THE QUERY RESULTS. A CAP ON MODEL CALLS (THE INVESTIGATION CAN'T RUN UP THE BILL). `all`: the 3 rows lit. `tools`, `numbers`, `cap`: the row he is on lit, the other 2 dimmed | all, tools, numbers, cap | 3 |
| agent-loop | whiteboard | Hand-drawn, neon-ink pen, full frame, about 21 s: an AI model calls a tool, reads the result, chooses its next step (a loop); then the steps become nodes joined by edges (a graph). Labels: MODEL, TOOL, RESULT, NEXT STEP, NODE, EDGE | | |
| interrupt-checkpointer | whiteboard | Hand-drawn, neon-ink pen, full frame, about 17 s: the graph runs node to node, hits the gate and pauses (INTERRUPT), everything found so far goes into a database (CHECKPOINTER, DYNAMODB), nothing stays running, a person answers later | | |
| eval-score | whiteboard | Hand-drawn, neon-ink pen, full frame, about 18 s: 2 columns of verdicts (THE VERDICT NODE, THE REVIEWER) with ticks where they agree, a gauge THE SCORE rising; when high, more alerts skip the reviewer. No percentage | | 2 |
| four-layers | animated-chart | Animated system-design chart, THE COST ALERT SYSTEM: the same 4 layers as `whole-system` (1 THE ALERT, 2 SELF-SERVICE, 3 THE FIRST INVESTIGATION (PLAIN CODE), 4 AGENTS AND A PERSON) drawing in left to right, each on the word that names it, the arrows joining them, ending on the `whole-system` layout with all 4 lit | | 4, 1, 2, 3 |
| first-pass-run | animated-chart | Animated version of `first-pass` (same layout): SNS fires and starts the Lambda function (CODE THAT RUNS WHEN CALLED); 3 FIXED QUERIES travel to Athena (SQL ON STORED FILES) over the Cost and Usage Report 2.0 (THE FULL BILL AS A TABLE); the answers travel back and out as THE ANSWERS, SENT AS A FOLLOW-UP | | 3 |
| graph-parallel | animated-chart | Animated version of `graph` (same layout): the Lambda function hands 3 ANSWERS into the graph inside the Amazon Bedrock AgentCore Runtime frame; the run splits on 2 plain parallel edges and the COST and CHANGE agents light and work at the same time | | 3, 2 |
| conditional-edge | animated-chart | Animated version of `graph` (same layout): a verdict token leaves VERDICT, reaches the CONDITIONAL EDGE, the EXPECTED path to SEND A FOLLOW-UP lights (NOBODY PULLED IN), then the other path, ANY OTHER VERDICT, to REVIEW, the human gate | | 2 |

## CH1 - THE OPEN

💬 `[NOTE]` Start the recording on the full-camera scene. Say the next 2 lines to the camera, then switch to the screen share.
👤 `[FACE]` A cloud bill can get out of hand fast. Here's how I'd design a system that catches it early, and then explains what happened.
👤 `[FACE]` Welcome to AI Engineering Simplified. On this channel, I explore ways to pretty much automate anything. And I help you become a better AI engineer, regardless of your track, whether it be growth, product, or in this case, platform. Click that subscribe button.
🗣️ `[COVER]` We automate almost everything with AI now, and that can help us find more savings too. So the trajectory of the company is growing revenue and, at the same time, shrinking expenses. Overall, that means more profit. A cost alert system works on the expenses side.
🎬 `[SHOW]` trajectory: the card THE TRAJECTORY, 3 rows: REVENUE with an arrow up, EXPENSES with an arrow down, PROFIT with an arrow up.
🗣️ `[COVER]` I'd build this system in 4 layers. Layer 1 is the alert. Layer 2 lets each team set its own budget. Layer 3 is plain code that does a first investigation. And layer 4 is where AI comes in, with a person approving what it finds.
🎬 `[SHOW]` four-layers: an animated system-design chart, THE COST ALERT SYSTEM. The 4 layers draw in left to right, each as he names it, then the arrows join them.

## CH2 - THE ALERT

🗣️ `[COVER]` Layer 1 is the alert. Let's say a company has a lot of cloud accounts, usually one for each team, or one for each environment, or one for each application, etc.
🎬 `[SHOW]` whole-system.alert: The ALERT layer lights, the rest dims.
🗣️ `[COVER]` I'd give every account a budget, which is the amount it's allowed to spend in a month. Say a dev account that several teams share gets 5,000 dollars.
🗣️ `[COVER]` On AWS, the service for this is AWS Budgets. I'd create one budget for each account, which is what AWS recommends.
🗣️ `[COVER]` When the spend passes the budget, AWS Budgets notifies SNS, Amazon's notification service. SNS emails the FinOps team, which is the team that watches the cloud bill. That email is the alert.
🎬 `[SHOW]` alert-flow: an animated system-design chart of one alert. The account shared-dev and its 5,000 DOLLARS A MONTH budget, spend filling up and passing it; AWS Budgets lights with ONE BUDGET PER ACCOUNT; a signal runs to SNS; an email flies to THE FINOPS TEAM, labelled THE ALERT.
🗣️ `[COVER]` Every big cloud has this. On Azure, it's a budget in Cost Management. On Google Cloud, it's a budget in Cloud Billing.
🎬 `[SHOW]` three-clouds: the card THE SAME ALERT ON 3 CLOUDS, a row each for AWS, Azure and Google Cloud.

## CH3 - SELF-SERVICE

💬 `[NOTE]` On screen: the deck slide Who Sets The Budgets?
🖥️ `[SCREENSHARE]` Layer 2 answers one question. Who sets all those budgets? The FinOps team can't type in every one by hand.
🗣️ `[COVER]` So I'd make it self-service, in 3 steps: a form, an approval, and code that creates the budget.
🎬 `[SHOW]` whole-system.self-service: The SELF-SERVICE layer lights, the rest dims.
🗣️ `[COVER]` The form lives in the company's internal portal, the website where engineers go for internal tools. You pick your account and type in a budget.
🗣️ `[COVER]` The FinOps team approves each one, so every budget gets a second look.
🗣️ `[COVER]` Once it's approved, code creates that budget in AWS Budgets. Nobody types it in by hand.
🎬 `[SHOW]` self-service: an animated system-design chart, SELF-SERVICE IN 3 STEPS. An engineer fills the FORM in THE INTERNAL PORTAL, it travels to THE FINOPS TEAM for AN APPROVAL (a tick), then CODE CREATES THE BUDGET in AWS Budgets: ONE BUDGET PER ACCOUNT.

## CH4 - THE GAP

🗣️ `[COVER]` So one day, the shared dev account passes its budget, and the alert goes out. All it says is that the account passed 5,000 dollars.
🎬 `[SHOW]` alert-message.before: the card THE ALERT, AS IT ARRIVES, drawn as an email. One line: shared-dev passed its 5,000 dollar budget.
🗣️ `[COVER]` An alert doesn't stop the spending, and it doesn't say why. And because several teams share this account, nobody knows yet whose spend this is. So someone on the FinOps team has to answer 4 questions by hand.
🗣️ `[COVER]` How big is the increase? Which cloud service is the money going to? When did it start? And is it expected, or is something wrong? That's the work I'd automate.
🎬 `[SHOW]` four-questions.all: the card 4 QUESTIONS AFTER EVERY ALERT, its 4 rows lit.

## CH5 - THE FIRST INVESTIGATION

🗣️ `[COVER]` Layer 3 is the first investigation, and it's plain code, with no AI yet.
🎬 `[SHOW]` whole-system.first-pass: The FIRST INVESTIGATION layer lights, the rest dims.
🗣️ `[COVER]` AWS can export the full bill as a table, called the Cost and Usage Report.
🎬 `[SHOW]` first-pass.report: a system-design chart, from SNS to a follow-up on the alert. The Cost and Usage Report is lit.
🗣️ `[COVER]` The first 3 questions are how big, which cloud service, and when it started. Those get answered the same way every time, so I'd write them as 3 fixed queries on that table.
🎬 `[SHOW]` four-questions.three: The first 3 rows stay lit, bracketed FIXED QUERIES. The 4th row dims.
🗣️ `[COVER]` I'd run them with Athena, Amazon's service for running SQL on stored files.
🎬 `[SHOW]` first-pass.athena: Athena and 3 FIXED QUERIES light, beside the report.
🗣️ `[COVER]` When SNS sends out the alert, it also starts a Lambda function. A Lambda function is a small piece of code that AWS runs only when something calls it.
🗣️ `[COVER]` The function runs the 3 queries and sends the answers to the FinOps team, as a follow-up to the alert.
🎬 `[SHOW]` first-pass-run: an animated system-design chart. SNS fires the alert and starts the Lambda function; the function sends 3 FIXED QUERIES to Athena over the Cost and Usage Report; the answers come back and go out as a follow-up to THE FINOPS TEAM.
🗣️ `[COVER]` So now the FinOps team knows that spend is up 38 percent from last week. Almost all of that increase is going to servers. And it started 2 days ago.
🎬 `[SHOW]` alert-message.after: A follow-up appears under the alert, with the 3 answers.

## CH6 - THE AGENTS

💬 `[NOTE]` On screen: the deck slide Is It Expected?
🖥️ `[SCREENSHARE]` That leaves the 4th question. Is it expected? A fixed query can't answer that, because what you check next depends on what you just found.
🗣️ `[COVER]` So in layer 4, I'd bring in agents. An agent is an AI model running in a loop. It calls a tool, like a query, reads the result, and chooses its own next step.
🗣️ `[COVER]` I'd run the agents in LangGraph, a Python library for building a workflow as a graph. Each step is a node, and the edges between the nodes decide what runs next.
🎬 `[SHOW]` agent-loop: a hand-drawn whiteboard beat. An AI model, an arrow to a tool, the result coming back, the model choosing its next step: a loop. Then the steps become boxes joined by arrows: nodes and edges, a small graph.
🗣️ `[COVER]` This graph would have 8 nodes. 3 nodes are agents. One node writes a verdict, and the verdict is the answer to that 4th question. One node stops and waits for a person. And the last 3 nodes are plain code.
🗣️ `[COVER]` I'd host the graph on Amazon Bedrock AgentCore Runtime, Amazon's service for running AI agents.
🎬 `[SHOW]` graph.all: a system-design chart of the LangGraph graph, 8 NODES, all lit: 3 agents, the verdict, a conditional edge, the human gate and 3 nodes of plain code, inside a frame labelled Amazon Bedrock AgentCore Runtime.
🗣️ `[COVER]` The Lambda function starts the graph there and hands over its 3 answers. Then the first 2 agents run at the same time: a cost agent and a change agent.
🎬 `[SHOW]` graph-parallel: an animated system-design chart. The Lambda function starts the graph inside AgentCore Runtime and hands over its 3 answers; the run splits and the COST and CHANGE agents work at the same time, side by side.
🗣️ `[COVER]` The cost agent keeps digging into the bill with read-only queries, and it chooses each new query based on the last answer. Here, it finds that one large server type is behind most of the increase.
🎬 `[SHOW]` three-agents.cost: a system-design chart of the 3 agents, each with its job, its tools and what it found. The COST agent is lit: READ-ONLY QUERIES, and FOUND: ONE LARGE SERVER TYPE.
🗣️ `[COVER]` The change agent looks for what changed when the spend started climbing. It reads the recent code changes, and it reads CloudTrail, Amazon's log of who created or changed what.
🗣️ `[COVER]` Here, it finds 2 things. One is a code change from 2 days ago. It moved an application called search onto the same large server type the cost agent found. The other is a load test that's still running.
🎬 `[SHOW]` three-agents.change: The CHANGE agent lights: RECENT CODE CHANGES and CloudTrail, and FOUND: A MOVE TO THAT SERVER TYPE 2 DAYS AGO, A LOAD TEST STILL RUNNING.
🗣️ `[COVER]` Several teams share this account, so the owner agent runs next, to find whose spend this is. The internal portal lists who owns each application. The owner agent looks up the application called search there, and the owner is the search team.
🎬 `[SHOW]` three-agents.owner: The OWNER agent lights: THE INTERNAL PORTAL, and FOUND: THE SEARCH TEAM.
🗣️ `[COVER]` I'd put 3 guardrails on these agents. A guardrail is a check around the model that stops a bad action or a bad answer before it does damage.
🎬 `[SHOW]` guardrails.all: the card 3 GUARDRAILS ON THE AGENTS, a row each: READ-ONLY TOOLS, EVERY NUMBER IS CHECKED, A CAP ON MODEL CALLS.
🗣️ `[COVER]` Every tool is read-only.
🎬 `[SHOW]` guardrails.tools: Row 1, READ-ONLY TOOLS, lights; the other 2 dim.
🗣️ `[COVER]` Code checks every number an agent reports against the query results.
🎬 `[SHOW]` guardrails.numbers: Row 2, EVERY NUMBER IS CHECKED, lights; the other 2 dim.
🗣️ `[COVER]` And each agent gets a cap on how many times it can call the model, so investigating the bill can't run up the bill.
🎬 `[SHOW]` guardrails.cap: Row 3, A CAP ON MODEL CALLS, lights; the other 2 dim.
🗣️ `[COVER]` Then the verdict node reads what the 3 agents found, and it answers the 4th question: is this expected? It's an AI model with no tools, because its only job is to decide.
🗣️ `[COVER]` Its verdict is one of 3 choices: expected, unexpected, or unclear. That's structured output, which means the model has to answer in a fixed format that code can use directly, instead of free text.
🎬 `[SHOW]` graph.verdict: The VERDICT node lights, with its 3 choices under it and the words STRUCTURED OUTPUT.
🗣️ `[COVER]` A move to a bigger server type could be planned, but a load test that never stopped isn't. So here, the verdict is unexpected.
🎬 `[SHOW]` verdict-example: the card THE VERDICT: UNEXPECTED, with what each of the 3 agents found under it.

## CH7 - THE HUMAN GATE

🗣️ `[COVER]` The graph would have one human gate. A human gate is a point where the graph stops and waits for a person's decision. Here, a reviewer on the FinOps team keeps the verdict or changes it. That's what people mean by human in the loop.
🎬 `[SHOW]` graph.gate: The human gate lights: REVIEW, THE FINOPS TEAM.
💬 `[NOTE]` On screen: the deck slide A Person Before It Goes Out.
🖥️ `[SCREENSHARE]` I'd put a person there because the next step is a ticket telling another team it overspent. That shouldn't go out on an AI's word alone.
🗣️ `[COVER]` If the verdict is expected, a plain code node sends that verdict as one more follow-up to the alert, and nobody gets pulled in. Any other verdict goes to the gate.
🗣️ `[COVER]` That split is a conditional edge, which is an edge that picks the next node based on what the last node returned.
🎬 `[SHOW]` conditional-edge: an animated system-design chart. A verdict leaves the VERDICT node and reaches the CONDITIONAL EDGE: EXPECTED takes the path to SEND A FOLLOW-UP (nobody pulled in); any other verdict takes the path to REVIEW, the human gate.
🗣️ `[COVER]` In LangGraph, a gate is built with an interrupt, which pauses the graph until someone answers.
🗣️ `[COVER]` While the graph is paused, a part of LangGraph called a checkpointer saves everything the graph has found so far. That goes into DynamoDB, one of Amazon's databases, so nothing has to stay running.
🎬 `[SHOW]` interrupt-checkpointer: a hand-drawn whiteboard beat. The graph running node to node, a pause sign at the gate (INTERRUPT), everything found so far poured into a database labelled DynamoDB (CHECKPOINTER), the graph going dark (nothing running), a person waiting to answer.
🗣️ `[COVER]` If the reviewer says it's expected, the graph skips the ticket. Otherwise, a plain code node opens that ticket for the team that owns the application.
🎬 `[SHOW]` graph.ticket: The OPEN A TICKET node lights.

## CH8 - THE RECORD

🗣️ `[COVER]` The last node is plain code too, and it saves a record. For every alert a person reviewed, the record holds 2 verdicts side by side: the one the verdict node wrote, and the one the reviewer ended up with.
🎬 `[SHOW]` graph.record: The SAVE A RECORD node lights.
🗣️ `[COVER]` That record would give me one eval, and it's on the verdict node. An eval measures how good an AI's decisions are, with numbers instead of a gut feeling.
🗣️ `[COVER]` The score is the share of alerts where the verdict node and the reviewer agreed. If that score stays high, I'd let more alerts skip the reviewer.
🎬 `[SHOW]` eval-score: a hand-drawn whiteboard beat. Two columns of verdicts, THE VERDICT NODE and THE REVIEWER, ticks drawn where they match, a gauge labelled THE SCORE rising; at its high end, arrows that skip the reviewer.
🗣️ `[COVER]` And when the 2 verdicts disagree, I'd turn to tracing. A trace records every step of one run, each model call and each tool call, so I can find the step that went wrong.
🎬 `[SHOW]` score.trace: One row where the 2 verdicts differ lights, and under it THE TRACE OF THAT RUN: EVERY MODEL CALL AND EVERY TOOL CALL, IN ORDER.
💬 `[NOTE]` Switch to the full-camera scene for the next line, then back to the screen share for the last one.
👤 `[FACE]` So plain code handles the steps that never change. The agents handle the ones that do, and that's what turns an alert into an explanation.
💬 `[NOTE]` On screen: the deck's last slide, or your end screen.
🖥️ `[SCREENSHARE]` If you'd design it differently, let me know in the comments.

## Whisper mishears

One line per correction, wrong -> right, no timecode (applies everywhere). The word JSON stays as Whisper wrote it; the
short's captions apply these at caption build (`video-creation/longform-edited/skills/longform-to-short/longform-to-short.md`,
"A presentation project").

- "Langraph" -> "LangGraph"
- "AR model" -> "AI model"
- "Budrock" -> "Bedrock"
- "Agent Core" -> "AgentCore"
- "lambda" -> "Lambda"
- "fin -ops" -> "FinOps"
- "a port of" -> "a part of"
- "check pointer" -> "checkpointer"
- "doesn't say right" -> "doesn't say why"

Timecoded lines (final-video seconds before the pair) touch only the caption group said at that moment (the short's final
visual-qa, 2026-12-13):

- 166.76 "right" -> "why"   (script line 97 ends 'it doesn't say why'; Whisper wrote 'right.' at 0.08 confidence)
- 518.18 "so" -> " "   (a DELETE: Whisper stamped the next sentence's first word at 518.18-518.46, the audio has it at 518.55, after the short's span 4 ends at 518.36, silent from 518.24 on; the blank drops it from the short's last caption)

## NOTES

- **A design, said as one (Mike, 2026-12-05).** Nothing in this video is said as already built: "This is how I would
  do it." Every line about the system is "I'd" or "would". Never "I built", "we run" or "at my company".
- **Generic on purpose.** No company is named. The portal is always "the internal portal" (never a product name). The
  account, the teams, the budget, the alert and its 3 answers are made up for this video (`RESEARCH.md`, section 2).
  AWS names are said first; Azure and Google Cloud get one line and one card, for the alert.
- **AWS Budgets, not a CloudWatch alarm, is layer 1 (a decision for you).** You said CloudWatch could be named. The
  research found that AWS's own best-practice guide (Well-Architected, Cost Optimization) says to use AWS Budgets, one
  cost budget per account, and never mentions a CloudWatch billing alarm. A budget is also what Azure and Google Cloud
  call the same thing, so one word covers all 3 clouds. The CloudWatch billing alarm is on the `three-clouds` card as
  the older way and is not said aloud. If you'd rather say CloudWatch, CH2 changes by 2 lines.
- **Every term is introduced the first time it is said**, in its own plain sentence: the AWS services (AWS Budgets,
  SNS, the Cost and Usage Report, Athena, Lambda, CloudTrail, AgentCore Runtime, DynamoDB), the FinOps team, the internal portal, and the
  LangGraph words (agent, node, edge, human gate, conditional edge, interrupt, checkpointer), and guardrail, structured
  output, trace and eval. The cards print the same description under each name.
- **Scenes:** 4 screen-share lines (CH3, CH6, CH7, CH8) and 2 face scenes (the open and the takeaway).
  Everything else is a card: 13 cards, 6 of them system-design charts.
- **3 more AI engineering ideas, each named and explained once (Mike, 2026-12-06).** Guardrails: a new pair of cover
  lines in CH6 after the 3 agents, and a new card, `guardrails` (card 13). The 3 are read-only tools, a check of every
  number against the query results, and a cap on model calls. The number check is a guardrail in LangChain's own
  sense; calling the other 2 guardrails is the word's wider, everyday use (`RESEARCH.md`, section 8). Structured
  output: one sentence on the verdict node, whose 3 choices are exactly that. Tracing: one line in CH8, tied to the
  alerts where the 2 verdicts disagree; no tracing product is named. All 3 definitions follow the docs quoted in
  `RESEARCH.md`, section 6.
- **The channel welcome in the open (Mike, 2026-12-06).** The second `[FACE]` line of CH1 is your wording: the hook
  first, then the welcome, what the channel is, the 3 tracks and the subscribe ask. One sentence was split in 2 (as one
  it ran 34 words, and the lint stops at 30). The open is now a face scene of 67 words, so the lint prints 1 warning
  (it expects a sentence or two); it stays because you asked for it.
- **The cover line after the welcome (Mike, 2026-12-06).** Your idea, in 4 sentences: we automate almost everything
  with AI now, that helps find savings, the company's trajectory is growing revenue and shrinking expenses, and that
  means more profit. It says "almost everything", to match "pretty much" in the welcome. Its last sentence, "A cost
  alert system works on the expenses side", is mine: it leads back into the design, and the 4 layers line now says
  "this system" for the same reason. Its card, `trajectory`, is new (card 12) and prints no figures: 3 rows with an
  arrow each, a direction and not data.
- **The deck for the screen-share lines** (built with the cards, after this script is approved): Who Sets
  The Budgets? (CH3), Is It Expected? (CH6), A Person Before It Goes Out (CH7), and a last slide (CH8).
- **Left out to stay near 8 minutes** (Mike, 2026-12-05: "7 minutes for this, even 8 minutes if necessary"): anomaly
  detection (the cloud learning what is normal for an account and flagging a jump), forecast alerts (a warning before
  the money is spent), the alert going to the team's chat as well as email, the portal page that shows each team its
  own accounts and which are over budget, a second human gate (the owning team answers the ticket, and the graph waits
  days for it), the rule that the agents never do the math (every number they report comes
  from a query), and the opening numbers (Flexera 2026: 29% of cloud spend wasted, 85% name managing cloud spend a top
  challenge). All of it is in `RESEARCH.md` if one should come back.
- **Your rewording in CH2 (Mike, 2026-12-06).** The first cover line now opens "Let's say a company has a lot of cloud
  accounts" and lists 3 ways they're split. You wrote the third as "one for each account", which would be an account
  for each account, so it says "one for each application" (the word CH6 uses). Change the word if you meant another.
- **"AWS" is said bare (Mike, 2026-12-06).** "On AWS, Amazon's cloud" lost its last 2 words: "Everybody knows what AWS
  is." The services on it keep their one-sentence introductions.
- **Self-service is 3 steps (Mike, 2026-12-06).** CH3 was 4 parts: a form, a config file in a Git repo, a pull request
  and a pipeline running Terraform. You cut the last 3. It is now a form, an approval by the FinOps team, and code that
  creates the budget in AWS Budgets, so nothing in the script says config file, pull request, pipeline or Terraform.
  The approval is mine to keep or drop: without it, a team's typed-in budget goes live with nobody looking at it. CH3
  went from 132 words to 92.
- **Why the FinOps team answers the 4 questions (Mike, 2026-12-06).** You asked whether the responsible team should
  answer them. The FinOps team stays, and CH4 now says why: several teams share the account, so nobody knows yet whose
  spend it is. The other design, an account with one owning team that gets the alert and answers, would take out the
  owner agent and rewrite CH6 to CH8; you chose to keep this one.
- **SNS is introduced once (Mike, 2026-12-06).** CH2 says what it is. CH5 had a reminder, "SNS, the notification
  service", added after a cold reader said CH2 was too far back; it is out again.
- **The verdict node is a step in the graph, not an eval (Mike, 2026-12-06).** You asked what it is and whether it's
  for an eval. It runs on every alert and writes the answer to the 4th question. The eval comes later (CH8) and scores
  this node against the reviewer. Its line in CH6 now says its job where it runs: "it answers the 4th question: is this
  expected?" and "its only job is to decide" (16 words added).
- **The takeaway ends on the agents (Mike, 2026-12-06).** It was "So most of this system is plain code. I'd only
  bring in a model where the next step isn't known ahead of time." You asked whether that implies the agents had no
  point. It didn't say so, but "most" and "only" put the weight on what is not AI, as the last thought of a video about
  agents. The new line keeps the rule (plain code for fixed steps, agents for the rest) and ends on what the agents
  add, in the hook's own words: the system catches it, then explains it.
- **Where the graph runs (Mike, 2026-12-06).** The script never said. You chose Amazon Bedrock AgentCore Runtime, so
  CH6 has a new cover line for it, introduced in the same sentence, and the `graph` card draws the graph inside a frame
  with that name. AgentCore Runtime does not keep state between sessions, so the checkpointer saves outside it: you
  chose DynamoDB, and CH7 names it ("DynamoDB, one of Amazon's databases"). AWS's own DynamoDB guide calls it "an ideal
  checkpoint store for production LangGraph deployments on AWS". The other 2 places it could have gone (Postgres,
  AgentCore Memory) are in `RESEARCH.md` ("Where the graph's state is saved").
- **Runtime: 1,479 spoken words, around 9:50.** Your last 2 scripted videos on this channel ran at 2.39 and 2.59 words
  a second (`RESEARCH.md`, section 9), which puts this script between 9:30 and 10:20. That is close to LinkedIn's
  10-minute limit: a final over 10:00 needs the LinkedIn cut (`video-creation/skills/linkedin-cut/linkedin-cut.md`).
  The guardrails, structured output and tracing lines added 124 words, around 50 seconds. The open grew by 90 words on
  2026-12-06 (the channel welcome and the cover line after it), CH3 shrank by 40 and CH4 grew by 14. Cuts, if you want it shorter,
  each one whole: CH8's 2 eval lines (around 22 seconds); the owner agent (around 16 seconds); the Azure and Google
  Cloud line (around 9 seconds). All 3 together land near 8:00.
- **Cold read** (`_qa/cold-read/`, 4 rounds, a fresh reader each time): lines a first-time listener could not follow
  went 5, 3, 1, 0. Round 4 had nothing lost and 11 stumbles; all 11 were reworded after it, and those rewordings were
  not read again. Added or rewritten after the reads, and not read either: the channel welcome, the cover line after
  it, CH3 as 3 steps, the hosting and DynamoDB lines, the guardrails, structured output, tracing and the takeaway. What changed because of the reads: the alert goes to the FinOps team by name, the 3 answers
  go out as a follow-up (an email can't be added to), the example is servers (so "model" only ever means the AI), the
  owner agent runs after the other 2, the second human gate was cut (3 readers in a row could not say what its answer
  was for), and each count is said where its chapter starts. The one flag that was left open, "pipeline" never being
  explained, went away with the pipeline.
- **A question you may get in the comments:** "why not the cloud's own AI?" AWS, Azure and Google Cloud each ship an
  assistant that can explain a cost change (`RESEARCH.md`, section 5). The script does not compare them with this
  design, because what they can't do was not verified.
- **Careful lines** (from the research): a budget alert never stops spending, on any of the 3 clouds; none of this is
  real time (AWS Budgets is updated up to 3 times a day); the full name on the card is Cost and Usage Report 2.0, and
  "the Cost and Usage Report" is fine to say; an interrupt always needs a checkpointer, so they are introduced together.
- **Recording:** a hotkey for each OBS scene (full camera, screen share). Switch in the pause between lines, never
  mid-word: the cue step fails a `[FACE]` line that is not on the full-camera scene. On this channel the Premium
  Membership panel is off in the OBS scene.
