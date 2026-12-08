# cost-alert-system: RESEARCH

_The only source of facts and numbers for the video "how I'd design a cloud cost alert system, with LangGraph agents"
(AI Engineering Simplified, longform-presentation format 4, SCRIPTED). Written 2026-12-05. Every figure a card prints
or Mike says comes from here. Section 2 is the design and its made-up example: nothing in it is measured, and nothing
in it is real. Sections 3 to 7 are read from the vendors' own pages: the full table, with every source URL, verbatim
quote and read date (all 2026-12-05), is `research/cloud-sources.md` (142 rows, 3 of them NOT VERIFIED, listed in
section 10)._

## 1. What the video is

- **A design, said as one (Mike, 2026-12-05).** "I don't want to frame anything as something already built. It would
  say, 'This is how I would do it.'" Every spoken line about the system is "I'd" or "would". Never "I built", "we
  run", "at my company".
- **Generic on purpose (Mike, 2026-12-05).** No company is named or hinted at. The portal is "the internal portal"
  (or "an intranet"), never a product name. AWS names are said first, and the Azure and Google Cloud names are given
  for the alert, so the design is not tied to one cloud.
- **The brief:** "Design the system from beginning to end": how a company gets cost alerts to keep its cloud spend
  under control, then how to automate what happens after an alert with LangGraph and agents. Specific, no rambling.
- **Length (Mike, 2026-12-05):** "we can go 7 minutes for this, even 8 minutes if necessary." See section 9 for what
  that is in words.
- **The claim, kept accurate:** the system catches overspend early and explains it. It does not cut costs by itself,
  and an alert never stops spending (section 3). The video says "cost control" and never "automated savings".
- **Not re-taught:** the channel already covered human-in-the-loop gates, durable runs (checkpoints), subgraphs and
  `Send`, and evals. Here each term gets one plain sentence. What is new is the system design, and the rule for where
  a model belongs: only where the next step is not known ahead of time.
- **Channel rules:** present with authority, never as a co-beginner (`video-creation/ai-engineering/ai_channel_plan.md`);
  no em dashes on screen; numbers as digits.

## 2. The design, counted, and the made-up example

The design is ours. The counts below are the ones the script says, so they are checked against the script's CARDS
table and chapters, not against any running system.

| What | Count | What they are |
|---|---|---|
| Layers | 4 | 1 the alert; 2 self-service; 3 the first investigation (plain code); 4 agents and a person |
| Budgets | 1 per account | one AWS Budgets cost budget for each cloud account |
| Clouds on the equivalents card | 3 | AWS, Azure, Google Cloud |
| Steps of self-service | 3 | a form in the internal portal; an approval by the FinOps team; code that creates the budget in AWS Budgets. (Until 2026-12-06 it was 4 parts: a form, a config file, a pull request, a pipeline. Mike cut the last 3.) |
| Questions after every alert | 4 | how big is the increase; which cloud service is the money going to; when did it start; is it expected |
| Questions answered by fixed queries | 3 | the first 3 |
| Questions that need judgment | 1 | is it expected, or is something wrong |
| Nodes in the graph | 8 | 3 agents (cost, change, owner); 1 verdict node (an AI model with no tools); 1 human gate (review); 3 of plain code (send a follow-up, open a ticket, save a record) |
| Agents | 3 | cost (keeps querying the bill) and change (what changed when the spend started) run at the same time; owner (whose spend it is) runs after them, because it needs what they found |
| Verdict values | 3 | expected, unexpected, unclear (said as structured output since 2026-12-06) |
| Guardrails on the agents | 3 | every tool is read-only; code checks every number an agent reports against the query results; a cap on how many times each agent can call the model (added 2026-12-06) |
| Conditional edges | 1 | after the verdict: expected goes to "send a follow-up", anything else goes to the gate |
| Human gates | 1 | a reviewer on the FinOps team keeps the verdict or changes it. (A second gate, where the owning team answers the ticket, was cut after 3 cold reads could not say what its answer was for.) |
| Verdicts saved per reviewed alert | 2 | the one the verdict node wrote, and the one the reviewer ended up with |
| Who gets the alert | 1 team | the FinOps team (the account is shared, so no product team is named on it). AWS's own guidance: "Configure an email distribution list as the recipient for notifications, and not an individual's email account." |
| Screen-share lines / face scenes | 4 / 2 | `SCRIPT.md`, NOTES |

Design notes that are not said on air:
- **What starts the graph:** the layer 3 Lambda function, after it has sent its 3 answers as a follow-up to the alert.
  It hands the 3 answers to the graph, so the graph never re-runs the fixed queries.
- **An alert is an email that has already gone out,** so nothing is ever "added" to it: the 3 answers, and later an
  expected verdict, are each sent as a follow-up.
- **The agents are 3 different nodes, a fixed number, so the 2 that run together are plain parallel edges, not `Send`.** The LangGraph
  docs keep `Send` for running "the same node once per item" when "the number of items is only known at runtime"
  (section 6).
- **The ticket is its own node, after the gate.** On resume a LangGraph node runs again from its first line
  (section 6), so a side effect like opening a ticket never sits in the same node as the interrupt above it.
- **An expected verdict still reaches the record node** (with only the AI's verdict), so the record covers every alert.
- **2 rules for the agents, only one of them said:** read-only (said, on the cost agent, and on the `three-agents`
  card), and they never do the math, so every number they report comes from a query (left out for length).

**The made-up example (every value invented for this video; none comes from a real account).**

| What | Value |
|---|---|
| The account | `shared-dev`, a development account that several teams share |
| Its budget | 5,000 dollars a month |
| The alert as it arrives | "shared-dev passed its 5,000 dollar budget" |
| Answer 1, how big | spend is up 38 percent from last week |
| Answer 2, which cloud service | almost all of the increase is going to servers |
| Answer 3, when | it started 2 days ago |
| The cost agent finds | one large server type is behind most of the increase |
| The change agent finds | 2 things: a code change from 2 days ago moved an application called search to that server type; a load test is still running |
| The owner agent finds | the search team (it looks up the search application in the internal portal) |
| The verdict | unexpected (a move to a bigger server type could be planned; a load test that never stopped is not) |

## 3. AWS: the alert (cloud-sources.md, section 1)

| Fact | Value | Used |
|---|---|---|
| AWS Budgets, what it is | "You can use AWS Budgets to track and take action on your AWS costs and usage." | said (CH2), card `alert-flow` |
| One budget per account is AWS's own guidance | Well-Architected, Cost Optimization pillar: "create AWS Budgets to notify you when spending is outside of your policies. Configure multiple cost budgets, one for each account, which notify you about overall account spending." The page never mentions a CloudWatch billing alarm | said ("which is what AWS recommends") |
| Who creates a member account's budget | "a management account can create a budget that tracks a specific member account's cost" | not said |
| Where a budget alert goes | "You can have notifications sent to an Amazon SNS topic, to an email address, or to both." Up to 10 email addresses and one SNS topic per alert | said (SNS, then email) |
| Chat | through an SNS topic plus Amazon Q Developer in chat applications (that product kept its name) | not said, not on a card |
| How fresh the data is | "AWS Budgets information is updated up to three times a day." | card `alert-flow`: UPDATED UP TO 3 TIMES A DAY |
| Actual and forecasted alerts | "You can choose to be alerted for both actual (after accruing) and forecasted (before accruing) spends." A forecast needs around 5 weeks of usage data | left out |
| An alert does not stop spending | "You might incur additional costs or usage that exceed your budget notification threshold before AWS Budgets can notify you". Stopping is a separate opt-in (budget actions) | said (CH4), card `three-clouds` |
| Cost | "You can monitor and receive notifications on your budgets free of charge." | not said |
| Amazon SNS, what it is | "a fully managed service that provides message delivery from publishers (producers) to subscribers (consumers)" | said as "Amazon's notification service" |
| SNS can start a Lambda function | "When a message is published to an Amazon SNS topic that has a Lambda function subscribed to it, the Lambda function is invoked with the payload of the published message." | said (CH5) |
| AWS Lambda, what it is | "AWS Lambda is a serverless compute service. With Lambda, you can run code without provisioning or managing servers." | said as "a small piece of code that AWS runs only when something calls it" |
| Code can create a budget | The AWS Budgets API has the action `CreateBudget`: "Creates a budget and, if included, notifications and subscribers." (https://docs.aws.amazon.com/aws-cost-management/latest/APIReference/API_budgets_CreateBudget.html, read 2026-12-06) | said (CH3: "code creates that budget in AWS Budgets"), card `self-service` |
| Terraform, what it is | "Terraform is an infrastructure as code tool that lets you build, change, and version cloud and on-prem resources safely and efficiently." Infrastructure as code: "manage infrastructure with configuration files rather than through a graphical user interface" | not said and not on a card since 2026-12-06 (cut with the config file, the pull request and the pipeline) |
| The older way: a CloudWatch billing alarm | a CloudWatch alarm on the metric `EstimatedCharges` (namespace `AWS/Billing`): actual spend only, US dollars only, data only in US East (N. Virginia), "calculated and sent several times daily", notifies an SNS topic | card `three-clouds` only ("the older way"); not said |
| Cost Anomaly Detection | "uses machine learning models to detect and alert on anomalous spend patterns"; runs around 3 times a day, up to 24 hours to detect; lists root causes by service, account, Region or usage type | left out |

## 4. AWS: finding out why (cloud-sources.md, section 2)

| Fact | Value | Used |
|---|---|---|
| The detailed bill, today's names | The feature is AWS Data Exports; the table is Cost and Usage Report 2.0 (CUR 2.0), "the new and recommended way to receive your detailed AWS cost and usage data". The original is "Legacy CUR" | said as "the Cost and Usage Report"; card: Cost and Usage Report 2.0 |
| What it holds | line items "for each unique combination of AWS products, usage type, and operation"; by the hour, day or month; an option adds "individual line items for each of your resources" | card `first-pass`: THE FULL BILL AS A TABLE |
| Where it lands, how often | Amazon S3, as csv or Parquet files; "For CUR 2.0, this occurs at least once a day." | "stored files" in the Athena line |
| Amazon Athena | "an interactive query service that makes it easy to analyze data directly in Amazon Simple Storage Service (Amazon S3) using standard SQL" | said as "Amazon's service for running SQL on stored files" |
| AWS CloudTrail | "Actions taken by a user, role, or an AWS service are recorded as events in CloudTrail." | said as "Amazon's log of who created or changed what" |
| Amazon Bedrock (in case the example goes back to AI model spend) | "a fully managed service that provides secure, enterprise-grade access to high-performing foundation models" | not used: the example is servers, so "model" only ever means the AI in layer 4 |

## 5. Azure and Google Cloud (cloud-sources.md, sections 3 and 4)

| Piece | Azure | Google Cloud | Used |
|---|---|---|---|
| The budget alert | Budgets in Microsoft Cost Management: "Budget alerts notify you when spending, based on usage or cost, reaches or exceeds the amount defined in the alert condition of the budget." Evaluated "every 24 hours" | Cloud Billing budgets: "Alerts-only budgets let you track your actual Google Cloud costs against your planned costs." Default thresholds 50%, 90%, 100% | said (CH2), card `three-clouds` |
| It does not stop spending | "Resources aren't affected, and your consumption isn't stopped." | "Setting an alerts-only budget doesn't automatically cap Google Cloud or Google Maps Platform usage or spending." (A separate "spend cap" budget, generally available since October 13, 2026, pauses 4 services only) | card `three-clouds` |
| Sending the alert to code | a budget can call an action group (subscription and resource group scope only) | programmatic notifications through Pub/Sub | not said |
| The detailed bill | Exports in Cost Management, to Azure storage | Cloud Billing export to BigQuery | not said |
| The log of who changed what | the Azure activity log | Cloud Audit Logs ("who did what, where, and when?") | not said |

Only the first row is said on air ("Every big cloud has this", CH2). The rest of the table is here in case the video
ever claims the whole design ports to Azure or Google Cloud: a budget alert, a way to send it to code, a detailed cost
export and an activity log exist on all 3. The SQL service and the function service on Azure and Google Cloud were not
researched, so no card names them.

**The clouds' own AI for cost (not said on air; a question Mike may get in the comments).**

| Cloud | Name today | What it does | Status |
|---|---|---|---|
| AWS | AWS assistant ("Amazon Q Developer in the AWS Management Console is now the AWS assistant.") | "When you investigate an anomaly, the AWS assistant analyzes your cost data and CloudTrail events to identify what changed, when, where, who triggered the change, and why it happened." | available, "at no additional charge for customers using AWS Cost Anomaly Detection" |
| Azure | Azure Copilot | "Azure Copilot can help you analyze, estimate and optimize cloud costs." | generally available |
| Google Cloud | Gemini Cloud Assist | "Detected cost anomalies can proactively trigger an analysis to explain the root cause of a cost change." | Preview |

What these assistants cannot do was not researched, so the script makes no comparison with them.

## 6. LangGraph (cloud-sources.md, section 5; docs.langchain.com, `langgraph` 1.2.25 on PyPI, uploaded 2026-12-01)

| Term | The docs' words | Said as |
|---|---|---|
| LangGraph | "LangGraph is a low-level orchestration framework and runtime for long-running, stateful agents." | "a Python library for building a workflow as a graph" (Mike's own line from Architecture-decisions) |
| Node, edge | "In short: nodes do the work; edges decide what runs next." | "Each step is a node, and the edges between the nodes decide what runs next." |
| Conditional edge | "Conditional edges: Call a function to determine the next node(s)" (`add_conditional_edges`) | "an edge that picks the next node based on what the last node returned" |
| Agent | "An agent is a model calling tools in a loop until a given task is complete." Built with `create_agent` (`from langchain.agents import create_agent`); `create_react_agent` is deprecated | "an AI model running in a loop. It calls a tool, like a query, reads the result, and chooses its own next step." |
| Interrupt | "Interrupts allow you to pause graph execution at specific points and wait for external input before continuing." It "waits indefinitely until you resume execution." | "an interrupt, which pauses the graph until someone answers" |
| Checkpointer | "A checkpointer saves a snapshot of graph state at each super-step, organized into threads." An interrupt needs one, plus the same thread ID on resume. `InMemorySaver` forgets on restart; the docs name `PostgresSaver` for production | "a part of LangGraph called a checkpointer saves everything the graph has found so far. That goes into a database" |
| On resume the node starts over | "The node restarts from the beginning of the node where the interrupt was called when resumed" | not said (section 2, the ticket node) |
| Human in the loop | "The Human-in-the-Loop (HITL) middleware lets you add human oversight to agent tool calls." | "that's what people mean by human in the loop" |
| `Send` | "Use Send when you need to run the same node once per item, each with its own input, and the number of items is only known at runtime." | not said, not used (section 2) |
| Guardrail (added 2026-12-06) | LangChain's Guardrails page: "Guardrails help you build safe, compliant AI applications by validating and filtering content at key points in your agent's execution." ; "They can detect sensitive information, enforce content policies, validate outputs, and prevent unsafe behaviors before they cause problems." Deterministic guardrails: "Use rule-based logic like regex patterns, keyword matching, or explicit checks." Its built-in ones are PII detection and human-in-the-loop | "a check around the model that stops a bad action or a bad answer before it does damage". The 3 said: read-only tools, a number check, a cap on model calls. The number check is a guardrail in the page's own sense ("validate outputs", "explicit checks"). Read-only tools and the cap are the wider, everyday use of the word |
| A cap on model calls (added 2026-12-06) | LangChain's built-in middleware `ModelCallLimitMiddleware`: "Limit the number of model calls to prevent infinite loops or excessive costs." Also `ToolCallLimitMiddleware`: "Control agent execution by limiting the number of tool calls, either globally across all tools or for specific tools." These sit on the middleware page, not the guardrails page. LangGraph's own limit is the recursion limit: "The recursion limit caps how many super-steps one run may execute." ; "When the limit is exceeded, LangGraph raises `GraphRecursionError`." ; "Starting in version 1.1.4, the default is 10,007 super-steps." | "each agent gets a cap on how many times it can call the model" |
| Structured output (added 2026-12-06) | "Structured output allows agents to return data in a specific, predictable format. Instead of parsing natural language responses, you get structured data in the form of JSON objects, Pydantic models, or dataclasses that your application can use directly." On a plain model call the method is `with_structured_output`; the docs' own example limits a field to fixed values (`Literal["positive", "negative"]`) | "the model has to answer in a fixed format that code can use directly, instead of free text" (the verdict: one of 3 choices) |
| Trace, tracing (added 2026-12-06) | LangSmith: "A trace is a collection of runs for a single operation." A run is "every unit of work an agent performs, such as a model call, tool invocation, or information retrieval". "LangSmith Observability lets you record, inspect, and analyze every step your AI agent takes." On the host: "With AgentCore, you can trace, debug, and monitor your agents' performance in production." ; "All of the metrics, spans, and logs output by AgentCore are stored in Amazon CloudWatch" | "A trace records every step of one run, each model call and each tool call". No product is named on air |

### Where the graph runs (read 2026-12-06)

**Mike chose Amazon Bedrock AgentCore Runtime (2026-12-06).** It is said in CH6 ("I'd host the graph on Amazon Bedrock
AgentCore Runtime, Amazon's service for running AI agents") and is the frame around the `graph` card. The 4 options
that were weighed, each from the vendor's own docs (`research/cloud-sources.md`, the rows dated 2026-12-06):

| Option | What the docs say | Fit for this design |
|---|---|---|
| A second Lambda function | "Timeout is the maximum amount of time in seconds that a Lambda function can run." The default is 3 seconds, "up to a maximum value of 1,800 seconds (30 minutes)" | no new service to introduce; the function ends at the interrupt and runs again when the reviewer answers, which is what the checkpointer line already says. One run of the graph must finish inside the time limit |
| Amazon Bedrock AgentCore Runtime | "provides a secure, serverless and purpose-built hosting environment for deploying and running AI agents or tools"; "Works seamlessly with popular frameworks like LangGraph, Strands, and CrewAI"; "Sessions run for up to 8 hours on microVMs, or up to 14 days on Instances." | AWS's own host for agents; one more service to introduce |
| A container on AWS Fargate | "AWS Fargate is a technology that you can use with Amazon ECS to run containers without having to manage servers or clusters of Amazon EC2 instances." | no time limit; 2 more terms to introduce (container, Fargate) |
| LangSmith Cloud (LangChain's own hosting) | "provides fully managed infrastructure for stateful, long-running agents with persistent state and background execution"; "Fully managed by LangChain on AWS, Azure, and GCP."; "Requires a Plus plan or above". A standalone Agent Server: "Bring your own PostgreSQL, Redis, and LangSmith license; no control plane." | off AWS and paid; the pages read do not use the older name "LangGraph Platform" |

### Where the graph's state is saved (read 2026-12-06)

**Mike chose DynamoDB (2026-12-06).** Said in CH7 ("That goes into DynamoDB, one of Amazon's databases") and labelled
on the `graph` card's checkpointer database.

The state can't stay inside AgentCore Runtime. Its docs: "By default, the compute (microVM) associated with a session
is ephemeral. Any data stored in memory or written to disk persists only for the compute lifecycle." A session's
compute stops after "inactivity (default 15 minutes)" or at "max compute lifetime (default 8 hours)". So the
checkpointer has to write somewhere outside it. 3 places, all with a LangGraph checkpointer that already exists:

| Where | What the docs say | Fit |
|---|---|---|
| AgentCore Memory | AWS's own pointer from the Runtime docs: "For structured data that needs to be retained beyond the session lifetime (such as user conversation history, learned preferences, or important insights), use AgentCore Memory." It is "a fully managed service that gives your AI agents the ability to remember past interactions". The checkpointer: `AgentCoreMemorySaver` in `langgraph-checkpoint-aws` (repo `langchain-ai/langchain-aws`), "AWS Bedrock-based checkpoint storage" | the same product as the host, and what AWS points to; built around conversations, so a paused investigation is a less usual use |
| Amazon DynamoDB | AWS's DynamoDB Developer Guide has a page for exactly this, "Using DynamoDB as a checkpoint store for LangGraph agents": "LangGraph agents require persistent storage to maintain conversation state, enable human-in-the-loop workflows, support fault tolerance, and provide time-travel debugging capabilities." ; "DynamoDB's serverless architecture, single-digit millisecond latency, and automatic scaling make it an ideal checkpoint store for production LangGraph deployments on AWS." ; "Automatically saves agent state after each step, enabling agents to resume from interruptions and recover from failures." ; old checkpoints can expire on their own ("DynamoDB Time to Live") | a plain database, so the script's "a database" stays word for word true; the one option whose AWS page names human-in-the-loop |
| PostgreSQL | LangGraph's docs on `PostgresSaver`: "Ideal for using in production." That advice is not tied to a cloud. LangChain's own standalone server needs it too: "Bring your own PostgreSQL, Redis, and LangSmith license". On AWS it is the same Postgres, run as Amazon RDS or Aurora | the default everywhere LangGraph runs; a database server to set up and connect |

**What AgentCore Memory is** (Mike asked, 2026-12-06): a managed service an agent calls through an API, not a
database the customer runs and not files. AWS's pages call it "memory resources" and never "database". 2 layers.
Short-term: "Short-term memory stores raw interactions that help the agent maintain context within a single session.",
"Event is the fundamental unit of short-term memory.", "Each event is immutable and timestamped", grouped by an actor
ID and a session ID; events expire (the setup wizard: "Keep the default event retention of 30 days"). Long-term:
"Long-term memory records store structured information extracted from raw agent interactions" (summaries, facts,
preferences), made in the background and found by "a semantic search". With LangGraph: "`AgentCoreMemorySaver` - used
to save and load checkpoint objects that include user and AI messages, graph execution state, and additional metadata".

**What people do on AWS** (Mike asked, 2026-12-06): no usage numbers were found, so "typical" is not a count. 3
patterns are each documented: Postgres on RDS or Aurora (LangGraph's default; AWS sample architectures for LangGraph
use Aurora PostgreSQL for state, per 2 AWS Builder Center articles found by search and not read in full), DynamoDB
(AWS's own Developer Guide page, above), and AgentCore Memory when the agent is hosted on AgentCore (AWS's own page,
"Integrate AgentCore Memory with LangChain or LangGraph").

NOT VERIFIED: that `AgentCoreMemorySaver` was tested with an interrupt (its AWS page never mentions human-in-the-loop,
an interrupt or resuming). For `DynamoDBSaver` the AWS page names human-in-the-loop and resuming outright. Nobody here
has run either one.

## 7. Numbers that are NOT in the script (kept for the title, the description or a later cut)

| Fact | Value |
|---|---|
| Flexera 2026 State of the Cloud (press release, March 18, 2026; more than 750 respondents) | "an increase in wasted cloud spend (29%) for the first time in five years"; "managing cloud spend remains a top challenge (85%)"; "63% having established FinOps teams". That the 29% is an estimate by respondents is NOT VERIFIED: use Flexera's own words |
| State of FinOps 2026 (FinOps Foundation, 1,192 respondents) | "Workload optimization and waste reduction remain the single top current priority for FinOps teams." ; "98% now manage AI spend (up from 31% two years ago)." |
| FinOps, defined by the FinOps Foundation | "an operational framework and cultural practice which maximizes the business value of technology, enables timely data-driven decision making, and creates financial accountability through collaboration between engineering, finance, and business teams" |
| The FinOps Framework's name for this video's subject | Anomaly Management: "detect, identify, clarify, alert on, and manage unexpected cost events in a timely manner". Its maturity ladder goes from "manually investigated by central team" to "automatically routed to responsible teams" |
| FinOps X 2026 | the FinOps Foundation's conference, June 8-11, 2026, San Diego. Its Day 2 keynote was titled "From Alerts to Agents" |

## 8. Terminology check (`video-creation/skills/accuracy-pass/accuracy-pass.md`)

- **Standard** (the vendor's or the field's own word): budget and budget alert (all 3 clouds), AWS Budgets, SNS, Cost
  Management, Cloud Billing, the Cost and Usage Report, Athena, Lambda function, CloudTrail, self-service, FinOps and
  FinOps team (the FinOps Foundation; Flexera counts "FinOps teams"), agent,
  LangGraph, node, edge, conditional edge, interrupt, checkpointer, human in the loop, eval, read-only, load test,
  AgentCore Runtime, DynamoDB, guardrail, structured output, trace and tracing, model call.
- **Real, but informal or shortened:**
  - "internal portal": Mike's chosen wording for this video. The field's name is an "internal developer portal". The
    script explains it in the same line ("the website where engineers go for internal tools").
  - "human gate": plain words for a human-in-the-loop approval step. The script ties it to the standard term once
    ("that's what people mean by human in the loop") and names the LangGraph mechanism (an interrupt).
  - "plain code", "fixed queries": plain English for code with no model in it, and for predefined queries.
  - "guardrail" for read-only tools and for a cap on model calls: the word's everyday, wider use. LangChain's own
    Guardrails page is about checking and filtering content; its call limits are on the middleware page. The number
    check is a guardrail in the page's own sense.
- **Our own** (names for parts of this design, each explained where it is first said): the 4 layers, "the first
  investigation", the cost agent, the change agent, the owner agent, the verdict node, a verdict (expected, unexpected,
  unclear), the record.

## 9. Runtime (measured 2026-12-05)

| Video | Spoken words in `SCRIPT.md` | Final length | Words a second |
|---|---|---|---|
| livestream-aws (scripted, this channel) | 927 | 388.4 s (6:28) | 2.39 |
| additional-nodes (scripted, this channel) | 542 | 208.9 s (3:29) | 2.59 |
| pieverse (crypto channel, 600 ms silence) | 1,104 | 373 s | 2.96 |

So on this channel, at around 2.5 words a second, 7 minutes is around 1,050 spoken words and 8 minutes is around 1,200.
The script as handed to Mike was 1,249 spoken words: around 8:20 at 2.5, 8:02 at 2.59, 8:43 at 2.39. With the channel
welcome and the cover line after it, both added to the open on 2026-12-06, his CH2 rewordings and CH3 cut to 3 steps
the same day, and the reason the FinOps team answers added to CH4, it was 1,355 spoken words. With the hosting
and DynamoDB lines, the 3 guardrails, structured output and tracing (all 2026-12-06) it is 1,479 spoken words: around
9:52 at 2.5, 9:31 at 2.59, 10:19 at 2.39.
(An earlier estimate in this project used the pieverse pace and was wrong by around a minute and a half.)

## 10. Do not air, and what is NOT VERIFIED

- **Never on air, on a card or in this folder:** the name of any company this design could be traced to; the product
  name of any real internal portal; any real account name or number, team or division name, budget amount, spend
  figure, host name, repo name or role name. Every example value is the made-up one in section 2.
- **Never "I built", "we run", "at my company"** (section 1).
- **Never "automated savings"**, and never that an alert stops spending.
- **Never `create_react_agent`** on a card (deprecated), and never `Send` for the 3 agents.
- **Never "Amazon Q"** for the console assistant (renamed to AWS assistant), and never Gemini Cloud Assist as available
  (it is a Preview offering).
- **NOT VERIFIED (3 rows in `research/cloud-sources.md`):** the `LinkedAccount` dimension name on the CloudWatch
  billing metric; that Flexera's 29% is what respondents estimate; a Gartner worldwide cloud spending figure newer
  than its November 2024 forecast for 2025. None of the 3 is used.
