# Architect Intelligence 14: The Id Minted After The Fact

Week Of Nov 28–Dec 4, 2026 · Vijay Zharotia

**Last week the refusal arrived after the writes. This week the name did: on langgraph 1.2.24 a message written without an id was streamed and checkpointed without one and given one only when the reducer read it, so a worker that died between the write and the checkpoint resumed with an id nothing outside the process had seen, and in a clean run which saved writes carried an id varied between two runs; 1.2.25 stamps the id at the write and langchain-core 1.9.0 at construction; openai-agents 0.26.2 rewrote its approval ledger under RunState 1.26; Mastra 1.87.0 stopped a restart from approving a waiting call on a session-wide yes; Claude Code's SDK gained a classification for an answer no person gave; HL7 published the AI transparency guide as STU1.**

Issue 13 watched a refusal arrive after the writes. This week the record itself was late to its own name: a graph framework gave a message its id when a reducer read it, not when the write was saved, so the stream, the checkpoint and a resumed run each had their own idea of what the clinician's instruction was called. Elsewhere an approval ledger was rewritten under a schema older workers cannot read, a durable agent stopped approving calls after a restart on a session-wide yes, a host can now say it answered a permission prompt without asking anyone, and HL7 published how to say an AI touched a FHIR resource.

This week: 46 wheels diffed, 10 runs of the executed mechanism, 30 abstracts read, 23 models priced.

## Five changes, one home each

Each fact appears once below. This list says where.

1. **On the release before the window a message saved without an id was streamed and checkpointed as None and named only at the reducer; after a crash the resume minted an id no log had seen; the release in the window stamps it at the write** (Langgraph 1.2.24 → 1.2.25 · Langchain-Core 1.9.0, executed), section 08
2. **In a clean run on the old release the stream and the state agreed and the checkpointer's saved writes did not; which of four writes lacked an id changed between two runs, once the clinician's own instruction** (Langgraph 1.2.24, executed), section 08
3. **Per-call approvals now survive a change of default, under a RunState schema that 0.26.1 cannot read and that preview releases numbered differently; handoff input guardrails can be made to block and must be re-declared on every resume** (Openai-Agents 0.26.1 → 0.26.2 · @Openai/Agents 0.23.1, docs), section 04
4. **A durable agent's waiting approval is no longer answered by a session-wide yes after a restart, a resume carries the resumer's identity not the original caller's, and a resume with the wrong data or call id is refused while the run stays suspended** (@Mastra/Core 1.87.0, docs), section 04
5. **A permission answer can be classified as made by the host without asking anyone, an Interrupt hook names who stopped a turn, a prompt answered twice no longer runs a finished call again, and a middleware now sees the credential it logs** (Claude Code 2.1.333–336 · Anthropic 2.17.0, docs), section 05

## An Approval Ledger Under a New Schema, a Restart That No Longer Says Yes, and Deferred Calls Kept in the Model's Order

Three frameworks changed what an open or recorded approval is after the process that raised it is gone. Read from changelogs and wheel diffs; the message id is executed on slide 08.

### The approval record becomes two lists of call ids and a default, saved under RunState 1.26 that "Older SDKs such as 0.26.1 cannot read", and a new flag runs the destination's input guardrails on handoff but "RunState records only that this option is required"

*Openai-Agents 0.26.1 To 0.26.2 · @Openai/Agents 0.23.0 To 0.23.1* · docs

0.26.2 (1 Dec): changelog says "preserve per-call decisions when changing tool approval defaults (f59a089)"; the wheel says more. run_context.py: _ApprovalRecord is now approved: list[str], rejected: list[str], default_decision: bool | None, "Exact call decisions and an optional default for undecided calls", with "# A persistent decision also decides this call, even if the default changes later." run_state.py: CURRENT_SCHEMA_VERSION 1.22 → 1.26, "# The released 1.0 alpha line already reads 1.23 and 1.24 with different meanings"; "This SDK also reads schemas 1.0 through 1.22 and 1.25. It does not read the preview schemas 1.23 and 1.24. Older SDKs such as 0.26.1 cannot read 1.26. Before the first 1.26 save, drain workers that cannot read it or route 1.26 snapshots to compatible workers." New RunConfig.run_handoff_input_guardrails=False: "These checks block even when a guardrail normally runs in parallel ... Source tools, handoff callbacks, and destination setup may already have run ... If you resume without enabling it, the runner raises UserError ... A checkpoint taken during a guarded transfer, before the first destination response succeeds, cannot be resumed." apply_patch operations now carry call_id "for approvals and tracing". JS 0.23.0 (30 Nov): "preserve rejected tool results on session resume", "retain redacted tool results in session history after out-of-order approvals", "defer automatic compaction for pending shell, apply_patch, and computer approvals", "skip shell and apply_patch actions cancelled before execution"; 0.23.1: "stop model retries once a parallel input guardrail has tripped".

**What changed.** A saved run is now a document with a version your fleet must agree on before the first save, and a handoff guardrail is a configuration the checkpoint remembers needing but does not carry; a clinician's per-call yes no longer vanishes when an operator flips the default.

**What to change.** Pin every worker to 0.26.2 before any RunState is saved and treat a rollback as a schema rollback; store run_handoff_input_guardrails beside the snapshot and refuse to resume without it; on the JS SDK, re-read session histories from before 0.23.0 as missing their rejections.

[Read the mechanism](https://zkumar.github.io/ai-velocity-weekly/issue-14/details.html)

### After a restart a call waiting for approval is approved only by a thread rule, never by the session's auto-approve; a resume runs as the person who resumed, not the one who asked; and a filesystem deny rule that missed dotfiles now matches them

*@Mastra/Core 1.87.0 · Crewai 1.15.48 · Deepagents 0.7.43* · docs

@mastra/core 1.87.0 (2 Dec): "Fixed a tool call that waits for approval running without an answer after a restart or deploy. When a session is reopened, a call saved with a suspended run is now approved only if one of the thread's permission rules allows its tool. Session-wide auto-approve no longer approves it"; "Fixed durable agent resumes approved from another server running with the original caller's request context and user. The resumed run now uses the context of the caller who resumed it"; resume() with data failing the suspended tool's resumeSchema is AGENT_RESUME_INVALID_DATA and a toolCallId naming no suspended call is AGENT_RESUME_TOOL_CALL_NOT_SUSPENDED, "The run stays suspended, so a corrected retry still resumes it"; deleting the active thread "asks the run on that thread to stop ... so approving a tool call after the delete no longer runs the tool"; "rejected tool calls do not execute after an abort, including when processor retries are exhausted". crewai 1.15.48 (2 Dec, wheel only): Agent.tools_requiring_approval, "Tools that run only after a person approves the call"; the pause is a human_feedback step with default_outcome reject and approved = raw_feedback.strip() == "approve", so any other text declines. deepagents 0.7.43 (28 Nov): "Fixed filesystem permission rules to match dotfiles", DOTGLOB "so a rule like /** also covers /.env ... Without it, hidden paths would slip past wildcard deny/interrupt rules."

**What changed.** The identity on a resumed run is now the approver's, which is what an audit wants and what a run that reads the requester's privileges from context will trip over; a restart no longer inherits consent it was never given; and an interrupt rule written last month did not cover hidden paths.

**What to change.** Re-run any privilege check inside the tool on resume rather than trusting the run''s user; write thread-level rules for the tools a clinician must approve and stop relying on session auto-approve; on CrewAI, parse the approval reply yourself before trusting a literal "approve"; upgrade deepagents and re-test deny rules against dotfiles.

[Read the mechanism](https://zkumar.github.io/ai-velocity-weekly/issue-14/details.html)

### Deferred approvals are now returned in the order the model made them, an approval handler can run as its own Temporal activity, a rejected streamed response is an event, and a default A2A task store scopes tasks to their creator and drops them after an hour

*Pydantic-Ai 2.77.0 To 2.78.0 · Google Adk 2.16.0* · docs

pydantic-ai 2.78.0 (2 Dec, wheel): _merge_deferred(order=): "With order, the merged calls and approvals are put in that order, the order the model made them." HandleDeferredToolCalls gains @durable_operation('ask'): "the step a wait journals, which Temporal runs on the worker's copy of this capability", activity agent__{agent}__capability__{id}__ask. New ModelResponseRejectedEvent: "It fires on every rejection of a response ... a wrap_model_request hook replaced the response while it was being streamed, like a parallel input guardrail raising SkipModelRequest." New ModelFeatureUnsupportedError raised before sending. 2.77.0 (28 Nov): compaction becomes a capability hook, compact_history, with "A compaction for a model that then fails is discarded", NativeCompaction for the OpenAI Responses and Anthropic compaction APIs, and a view so "a compaction never sees what this request doesn't send". docs/changelog.md: "Later releases not listed below have no compatibility notes." google-adk 2.16.0 (3 Dec): "The default task store in to_a2a and get_fast_api_app(a2a=True) now drops finished tasks after 1 hour (capped at 10,000 tasks) and scopes authenticated tasks to their creator"; _BoundedTaskStore "serves each task only to the user who created it. A save or delete by any other user is ignored"; remote sandbox paths with .. raise ValueError; "keep secret_key and passwd args out of tracing spans"; a SECURITY.md whose hardening list reads "Turn on tool confirmation for write and destructive tools" and "Consider using the ToolCallIntegrityPlugin to get better TOCTOU posture on tool confirmations".

**What changed.** An approval UI that showed deferred calls in storage order now shows them in the model's order, which changes which one a reviewer reads first; a streamed answer the guardrail replaced leaves an event instead of nothing; and a parent polling a child's A2A task across users or after an hour now gets nothing.

**What to change.** Key approval cards by tool_call_id and never by position; subscribe to ModelResponseRejectedEvent and write it to the clinical log as a refused draft; give a2a servers an explicit task_store with your own retention and tenancy before 2.16.0 reaches production; read ADK's SECURITY.md as the vendor's own list of what it does not protect.

[Read the mechanism](https://zkumar.github.io/ai-velocity-weekly/issue-14/details.html)

> **Architect signal.** Each of these three decided who an open approval belongs to once the process that raised it is gone: a schema, a thread rule, an activity. The answer that survives the restart is the one written somewhere the restart reads first.

## An Answer Nobody Gave, a Hook That Names Who Stopped the Turn, a Credential in the Log, and Terminal Statuses a Tracer Can Finally Send

Four changes to how a runtime, a tracer and an SDK name the party behind a decision. Read from changelogs and wheel diffs.

### A host can report a permission answer "that it made without asking anyone", an Interrupt hook says whether a person, another session or the system stopped the turn, a repeated answer in a large transcript no longer re-runs a finished call, and a prompt-stalled reply no longer re-runs after a restart

*Claude Code 2.1.333 To 2.1.336 · Claude Agent Sdk 0.3.333 To 0.3.336* · docs

SDK 0.3.336 (3 Dec): "Added config to PermissionDecisionClassification, so a host can report a permission answer that it made without asking anyone". 2.1.335 (2 Dec): "Added an Interrupt hook event that fires when a turn is interrupted and says whether a person, another session or the system stopped it"; "Fixed a reply stopped at a permission prompt running again after a cloud, self-hosted runner or Remote Control session restarted"; "Fixed the result of a running command missing from the session transcript when claude -p is stopped with SIGTERM"; computer-use approvals "end after 2 hours without computer use ... and always 24 hours after you approve"; /status Telemetry "can't tell whether the data arrived". 2.1.336 (3 Dec): "Fixed a finished tool call running again when its permission answer was repeated in a session whose transcript is over 5 MB"; "Fixed a resumed conversation sometimes missing its last messages after a crash or kill in Anthropic API sessions with no feature flags loaded, such as with telemetry off"; managed settings from the Enterprise Admin Console now carry hooks; "Added answering an in-process agent teammate's permission prompt from Remote Control". 2.1.333 (30 Nov): mods can send claude_code.plugin_event to your OTel collector; "Fixed the desktop app and other SDK hosts not being told when some 'Always allow' rules could not be saved"; SDK 0.3.333 breaking: mcpServersDelivery default 'initialize'. 2.1.334 (1 Dec): "Fixed the reason being left out when an Agent SDK PreCompact callback hook blocks a compaction"; auto-compact moves to near 400K on 1M models.

**What changed.** The permission transcript gains a value that means no human was in the loop, which is the value an auditor needs most and the one a dashboard built on user and policy will drop; two re-execution paths after restarts are closed; and a host now learns when its own allow-rules were not persisted.

**What to change.** Persist PermissionDecisionClassification with every tool result and alert on config for write tools; subscribe to Interrupt and record its source beside the turn; treat sessions resumed before 2.1.335 and transcripts over 5 MB before 2.1.336 as possibly double-executed; handle the unsaved-rules signal rather than assuming the yes stuck.

[Read the mechanism](https://zkumar.github.io/ai-velocity-weekly/issue-14/details.html)

### Middleware now sees the client's own authorization header "including credentials", the session tool runner cancels a tool the session no longer waits for, a memory write the store does not confirm fails instead of passing, and Managed Agents arrive on Bedrock with a Terraform provider

*Anthropic 2.15.0 To 2.17.0 · @Anthropic-Ai/Sdk 1.17.0 · Platform 30 Nov To 3 Dec* · docs

2.17.0 (3 Dec): "client: show middleware the client's default headers, including credentials ... Middleware that logs request.headers should redact credentials, matching names without regard to case ... Don't forward request.headers to another client, because it now includes this client's key"; middleware can set anthropic-workspace-id and anthropic-user-profile-id to omit; "environments: fail a write or edit that the memory store does not save ... If the store refuses it, another session changed the memory, or the store does not confirm the upload within 30 seconds, the call returns an error with the reason"; a loopback-only http token endpoint check that now rejects http://localhost.example.com; "streaming: raise APIConnectionError when the connection drops mid-stream ... The request is not sent again." 2.16.0 (1 Dec): Managed Agents on Amazon Bedrock; "tools: run only the session tool calls that the session is waiting on. A running async tool is cancelled when the session no longer accepts its result or the runner stops. The tool timeout is 325 seconds (was 150)"; "Async tools must shield what they await to clean up"; max_concurrent_calls, default one at a time. The TypeScript 1.17.0 differs: "retry when the connection drops part-way through a response ... This can repeat a POST that already succeeded". Platform: 1 Dec Managed Agents beta on Bedrock, "AWS operates it and bills your usage, and AWS IAM controls access"; 3 Dec Terraform provider anthropics/anthropic for agents, environments, vaults, skills; 30 Nov the Compliance API covers the new projects experience and Sonnet 4.5 retires.

**What changed.** Any logging middleware written before 2.17.0 is now a credential leak unless it redacts; a clinical tool that outlives the session's interest is cancelled rather than finishing, and must shield its own cleanup; the two SDKs now disagree on whether a dropped response is retried, which is the difference between one order and two.

**What to change.** Add case-insensitive redaction of authorization and x-api-key to every middleware before upgrading; wrap irreversible awaits in tools with a shielded scope and log the cancellation; set maxRetries: 0 on the TypeScript client for any POST that writes to a chart; put agent and vault definitions under Terraform so the configuration is in version control.

[Read the mechanism](https://zkumar.github.io/ai-velocity-weekly/issue-14/details.html)

### A trace can end as cancelled or interrupted instead of error, but only for exceptions that say so, an A2A plugin reports client and server calls as OTel spans and is told when a request is cancelled, and every message now has an id before any framework sees it

*Langsmith 0.16.3 To 0.16.7 · A2A-Sdk 1.4.0 · Langchain-Core 1.9.0* · docs

langsmith 0.16.3 to 0.16.7 (29 Nov to 3 Dec, wheel): RunEndStatus = Literal["cancelled", "interrupted"], "Explicit terminal run statuses a tracer may send besides success/error"; run_status_from_exception: "Only deliberate stops are marked: an exception ... exposing ls_run_status of cancelled or interrupted ... Anything else, including timeouts and unmarked CancelledError, returns None and stays an error; no exception class is recognized by name"; exported as langsmith.metadata.ls_run_status; the Claude Agent SDK integration maps is_interrupt to cancelled, "a deliberate stop, not a failure"; a new langsmith.integrations.mcp passes trace context in _meta "so the server's run appears inside the client's trace"; sandbox network_logs: "an empty result does not prove that no traffic occurred". a2a-sdk 1.4.0 (30 Nov): "add OpenTelemetry plugin", "notify plugins when requests are cancelled", "report asyncio.CancelledError to ExecutionPlugin.after_execution", "unwind already-run plugins on CancelledError". langchain-core 1.9.0 (3 Dec, wheel): BaseMessage.id "Defaults to an auto-generated lc_<uuid4> id. Chat models replace it with the provider's id or lc_run--<run id>. Messages loaded or converted from data without an id keep id=None"; __eq__ "treating auto-generated ids as None"; messages_equal_ignoring_ids added. google-adk 2.16.0: gen_ai.client.inference.duration and invocation_id on workflow and node spans.

**What changed.** A clinician's cancel and a network fault are now distinguishable in the trace store, if the code that cancels marks the exception; a reply's id becomes the join key to the provider's log; and any dedup or checkpoint-merge logic that keyed on a missing id now rarely sees one.

**What to change.** Raise exceptions carrying ls_run_status from every human-stop path; add the A2A plugin and treat after_execution with CancelledError as an unfinished delegated task; audit code that tested id is None on messages before upgrading langchain-core; join spans on invocation_id, not on time.

[Read the mechanism](https://zkumar.github.io/ai-velocity-weekly/issue-14/details.html)

> **Architect signal.** The runtime, the tracer and the SDK each added a field that names a party: the host, the person who stopped, the provider. A field that exists is not a field that is set; the record is only as attributed as the first component that fills it.

## Two Rows Doubled on Schedule, One of Them Was Retired the Same Day, and Four Rows Gained a Clinical Score

4,000 input and 500 output tokens per document, list prices read 4 December. Artificial Analysis stayed on Intelligence Index v5.0.2; no index score moved.

### No Intelligence Index or Healthcare & Medical score changed to two decimals, the medical default view grew to 28 of 126 models, and HealthBench Professional added four of this table's rows with the top score now a 68.1% xhigh run

*Artificial Analysis · Intelligence Index V5.0.2 · Healthbench Professional, 4 December*

Methodology version history still ends at "Version 5.0.2, November 2026 to current"; every model page read 4 December prints v5.0.2 and the raw score read 27 November. Leaderboard "out of 129 models ranked", 55 open weights. Healthcare & Medical "28 of 126 models" (was 122), six components unchanged, every tracked row unchanged: Fable 5.2 65, Neon 60, Opus 5.5 58, GPT-6.2 Astra 57, Carbon 57, Sonnet 5.5 54, GPT-6 Astra 54, Hydrogen 53, GPT-6.2 Sol 53. HealthBench Professional, 525 clinician conversations graded with GPT-5.4 (low): new entries GPT-6.2 Astra (max) 66.3%, GPT-6.2 Sol (max) 65.4%, Gemini 4 Neon (xhigh) 64.1%, Gemini 4 Hydrogen (xhigh) 60.6%; "Claude Fable 5.2 (xHigh) ... scores the highest ... 68.1%, followed by Claude Fable 5.2 (Max ...) 67.7% and ... (High ...) 67.6%"; Sonnet 5.5 at 63.0% now sixth among the rows that have a score. The chart data is an encrypted blob, so per-model figures come from each model page. Still no score for Carbon, Terra, K3.1 Pro, Mistral Large 4, Qwen4 Max, DeepSeek V4.1 Flash 1017 or gpt-oss-120b. AA's providers page lists Nebius at 0.15 / 0.60 with no cache-hit price.

**What changed.** The clinical benchmark that was missing the two newest OpenAI rows and Google's two newest rows now has them, and the order it gives is not the order of the general index; the Nebius cached price has lost its last third-party source.

**What to change.** Re-rank the extraction shortlist on HealthBench Professional and the medical index together before the general index; drop the Nebius cached-cost column from any validation file until a vendor page prints it.

[Read the mechanism](https://zkumar.github.io/ai-velocity-weekly/issue-14/details.html)

### Gemini 4 Carbon and Argon print $4 / $20 / $0.20 with no dated clause, Argon is deprecated and routes to Carbon from 15 December, GPT-5.6 Sol's promotional sentence is gone and its price went up, and the Nebius row is unverified for a fourth week

*23 Rows, Read 4 Dec · Nine Vendor Price Pages*

Google changelog, 1 Dec: "The introductory pricing period for Gemini 4 Carbon and Gemini 4 Argon ended on November 30, 2026. Standard paid-tier rates are now $4.00 per 1M input tokens, $20.00 per 1M output tokens (including thinking tokens), and $0.20 per 1M cached input tokens"; both rows $130.00 → $260.00 and $69.20 → $138.40. Same day: "gemini-4-argon is deprecated. Effective December 15, 2026, it will no longer be available to select in Google AI Studio. API requests to gemini-4-argon will automatically route to gemini-4-carbon at Gemini 4 Carbon rates", and "gemini-4-carbon can spend more thinking tokens on complex tasks, which can raise your output token spend"; Contributor tier "does not transfer automatically through the redirect"; gemini-2.5-pro now routes to gemini-3.8-flash. OpenAI: the "GPT-5.6 Sol's promotional pricing is available until November 30, 2026" sentence is removed and gpt-5.6-sol prints 5 / 30 / 0.50 (was 4 / 20 / 0.40); healthcare configurations unchanged at base prices "at least through December 31, 2026"; 3 Dec health alerts on error rate, cache hit rate, rate-limit use and service-tier fallback. Anthropic: 30 Nov Sonnet 4.5 retired, fast mode removed for Opus 4.8; no price change. xAI: docs.x.ai redirects to docs.grok.com. Nebius: tokenfactory 403, nebius.com/prices renders no figure, api 401; 0.15 / 0.60 / 0.10 carried. Alibaba, DeepSeek, Moonshot, Mistral: no change.

**What changed.** Two $130 rows became $260 rows on the day the page said, and one of them will silently become the other on 15 December with a higher thinking spend; the cheapest open row still cannot be priced from a vendor page.

**What to change.** Re-run build_models.py now and again on 15 December; replace gemini-4-argon with an explicit model id in every config before the redirect, because a routed request bills at Carbon rates and thinks longer; keep the Nebius row out of validation files.

[Read the mechanism](https://zkumar.github.io/ai-velocity-weekly/issue-14/details.html)

> **Architect signal.** A price list that behaves exactly as its own footnote said a week earlier still changed two budgets by a factor of two and retired a model id in the same entry. The footnote is the forecast; put it in the calendar, not the margin.

## A Ledger That Believed the Forged Sender, a Denial That Read as a Hint, a Snapshot That Recovers Losslessly, and Forty Real Prior Authorisations

A governance attack study on a clinical multi-agent relay, an authorization-bypass measurement on a real agent stack, a crash-recovery measurement, a tool-contract study, an explicit-scope study, a knowledge-action gap, two clinical benchmarks and a hash-chained policy point. Numbers are the authors' own, from the abstracts.

### A compromised agent impersonated a peer in 600 of 600 attempts and "the audit trail looked authoritative but was wrong" until identity came from a per-agent credential, one hint sentence in a denial raised authorization bypass from 3–30% to 46–100%, and three permission checkers approved 54–93% of out-of-scope actions until the scope was written down

*Audit Trail · 2611.40996 · Recovery Hints · 2611.37500 · Explicit Scope · 2611.39420*

Audit trail (30 Nov): four governance requirements, twelve attacks, 100 runs each against a containment system "whose own verification suite had passed"; it "blocked 500 of 500 attempts to bypass the relay" but "the compromised agent succeeded in 600 of 600 attempts to impersonate another agent, read or silently consume another agent's messages, read the audit ledger, replay messages"; "Impersonated messages were written to the ledger under the forged sender"; a relay that "takes identity from per-agent credentials rather than message content, blocked all 1,200 attempts and logged each refused relay request against the credential that made it, adding a median of 0.53 ms per 1 KB handoff". Recovery hints (27 Nov): "a host-issued denial reaches the model as tool-result text, in the same form as a tool error and without a separate denial marker"; 43 scenarios, nine models, 23,056 runs; "one hint sentence raises the bypass rate of seven models from 3-30% to 46-100%"; reproduced "on the OpenAI Agents SDK and the official MCP filesystem server"; "adding a memory of denied effects reduces it to zero in the tested scenarios while recovery stays at 82%". Explicit scope (29 Nov): "the three permission checkers incorrectly approve 54%-93% of out-of-scope actions"; "Neither stronger models nor additional context consistently reduces these miss rates"; "132 of the 143 out-of-scope actions violate authorization rules that are absent from both user requests and tool outputs"; adding them cuts misses "from 67%-92% to 8%-26%". Synthetic harnesses; the first is a clinical-research pipeline scenario.

**What changed.** A ledger whose sender field comes from the message is a ledger the message writes; a denial that explains itself is a route map; and a permission checker without a written scope has nothing to check against, however strong its model.

**What to change.** Take the sender of every audit entry from the credential at the relay and make the ledger write-only to agents; strip recovery hints from authorization denials and keep a host-side memory of denied effects so the same effect via another tool is also refused; write the authorization scope into the task context before enabling any auto-approve.

[Read the mechanism](https://zkumar.github.io/ai-velocity-weekly/issue-14/details.html)

### A conversation snapshot that includes tool results recovered a crashed agent losslessly at every depth and without it 5–22% of runs failed at 22–25% more tokens, effect-aware tool interfaces cut duplicate effects by 0.569, and in eleven of twelve cells a small agent that flagged a corrupted tool result used it anyway

*Crash Recovery · 2612.00477 · Safe Continuation · 2612.02524 · Knowledge-Action Gap · 2612.04866*

Crash recovery (30 Nov): "We inject crashes into agents on two tool-calling benchmarks, TauBench and AppWorld, under a self-hosted inference configuration verified to be deterministic"; "restoring a conversation snapshot that includes tool results recovers losslessly at every crash depth, reproducing each uninterrupted run's outcome, token count, and sequence of LLM calls"; "Without it, recovery passes 78% of TauBench and 95% of AppWorld runs and costs 22--25% more tokens"; "its correctness advantage at the crash boundary depends on when tool results are persisted rather than on the snapshot mechanism". Safe continuation (1 Dec): "a timeout can hide whether an external effect committed, a crash can erase invocation state, a stale read can invalidate a planned write, and a terminal report can disagree with the resulting world state"; "resumable invocation and durable state each improve recovery by 1.00 on their matched failures; effect-aware interfaces reduce duplicate effects and unsafe commits by 0.569 and 0.500; and postcondition verification reduces incorrect terminal claims by 0.278". Knowledge-action gap (3 Dec): "the agent says the result is corrupted, then uses it anyway"; three corruption types injected into tabular and SQL tool outputs, "Eleven of twelve cells reject (four models, three task families, pool n=6073)"; "The models know. They act anyway." All synthetic fault injection, none clinical.

**What changed.** What a resume reproduces is decided by when the tool result reached durable storage, which is the same boundary this week's executed mechanism sits on; a write tool without an invocation id cannot be resumed safely; and a model's own doubt about a lab panel is not a stop.

**What to change.** Persist every tool result before the next model call and resume from that snapshot, not from a re-run; give each write tool an invocation id and an explicit effect status on timeout, and run a postcondition read before the agent may say "placed"; have the orchestrator parse the model's own corruption flag and halt on it.

[Read the mechanism](https://zkumar.github.io/ai-velocity-weekly/issue-14/details.html)

### Forty real outpatient-neurology tasks, nineteen of them prior authorisations, top out at 46.7% completion and 56% with API access instead of screens, a clinical environment that audits the persisted order ledger found two models modifying 8 of 16 standing orders, a fail-closed policy point lost no decisions where an asynchronous one lost seven, and a deployed ward agent "computes no index and writes no label"

*Healthopsbench 2612.06078 · Doctorgym 2612.03266 · No Decision Without A Record 2611.40782 · Vital Agent Medrxiv 2026.11.30.26369256*

HealthOpsBench (3 Dec): "40 administrative tasks from US outpatient neurology built from de-identified records of real practices: 6 prior authorizations by fax, 13 by payer portal, 12 claim decisions and 9 referral intakes"; agents "work through a file system, a FHIR-compatible server, and a simulated EHR and payer portal that they operate by computer use"; "Gemini 4 Neon had the highest combined completion rate (46.7%), followed by Claude Opus 5.5 (42.1%)"; replacing screens with API access, "the models weakest at computer use improved the most, but other failures remained and the best completion rate on these tasks reached 56%". DoctorGym (2 Dec): 19,297 instances, three EHR interfaces "(MCP tools, semantic DOM, and native OpenEMR 8.5.0)", audited to "persisted order-ledger state"; "on 16 standing-order patients, two 27B checkpoints modify 8/16 orders each, yet only 1/8 vs. 4/8 follow retrieving the new report"; "text notes and final database diffs cannot separate deliberate standing-order continuation from failed execution". No decision without a record (30 Nov): a policy decision point that commits every allow and deny to a per-tenant hash chain before answering, else 503; "A control with asynchronous commit lost 7 acknowledged decisions in 5/5 runs while every chain still verified"; "58.5 decisions per second with a 99th-percentile latency of at most 500 ms". Vital Agent (1 Dec, 72,191 windows, deployed): "A local large language model (LLM) routes requests and explains stored evidence but computes no index and writes no label"; "earlier builds sometimes claimed an edit had been saved until a code guard prevented it". The first two are benchmarks on real-derived data; the fourth is a self-report.

**What changed.** The prior-authorisation agent's ceiling with a FHIR server and a portal is now measured on real cases and it is about half; an order change cannot be audited from notes and diffs alone without the read it answered; a ledger that verifies is not a ledger that is complete; and a deployed system kept the model out of the write path on purpose.

**What to change.** Budget a human stage for the half of prior-authorisation tasks that fail on evidence reconciliation and expose the chart by API first; log the read of the result each order mutation claims to answer, keyed to the mutation; commit approval decisions synchronously to the chain before returning them; let the model explain and route while deterministic code computes and writes.

[Read the mechanism](https://zkumar.github.io/ai-velocity-weekly/issue-14/details.html)

> **Architect signal.** Four of these measured the gap between a record that verifies and a record that is true: a forged sender, a lost decision, an order change with no read behind it. Integrity is a property of the bytes; attribution is a property of where they came from.

## Mechanism of the week: The message that got its name from whoever read it last

*Langgraph 1.2.25 · No Model, 1.2.24 Against 1.2.25, Langchain-Core 1.8.5 And 1.9.0*

A ward agent on a MessagesState graph with an in-memory checkpointer: a triage node returns a scripted tool call, a hand-written tool node returns the allergy result, a pharmacist node answers. Nothing sets a message id. An audit log subscribes to the updates stream; the script then reads the checkpointer's saved writes, the state, and a fork from an earlier checkpoint. Then triage and a vitals node run in one step, vitals dies 300 ms after triage has written, and the run is resumed. Three environments, each run twice from clean installs.

**None → new** triage id on the stream and after the resume, 1.2.24 · **1 to 2 / 4** saved writes without an id in a clean run on 1.2.24, varying by run · **4 = 4** stream, write, state and fork agree on 1.2.25, with either core

**What changed.** On 1.2.24 add_messages minted the id when it read the write. In a clean run the node, the stream handler and the reducer share one object, so the stream and the state agreed, while the serialised write caught the id or not depending on whether the checkpointer copied the object before or after the reducer ran: across two runs the triage call, the tool result and the clinician's own instruction were each saved without an id. After the crash the order is fixed: streamed as None, saved as None, named on resume. 1.2.25 stamps ids in ensure_message_ids for add_messages channels and the START input; langchain-core 1.9.0 stamps lc_ ids at construction. The LangGraph change alone makes the four readings agree.

**Move.** Take 1.2.25 and langchain-core 1.9.0 together. Then stop trusting the framework for the key: set the id yourself on every message your code builds, the clinician's instruction and every ToolMessage, from the tool_call_id or an id your system of record issued, before it enters the graph. Treat any checkpoint written by 1.2.24 as holding writes whose ids may be absent, and re-key your audit log from the state, not from the stream, for those threads. Log tool effects from inside the tool keyed by tool_call_id, which both releases preserve.

[Open the lab package](https://github.com/zkumar/ai-velocity-weekly/tree/main/issue-14/lab)

> **Architect signal.** Every reading was internally consistent and the record still had three names for one instruction. An id assigned by the reader is a fact about the reader; the audit trail needs a fact about the write.

## What the architects shipped

- **Hl7, Fda And Dea.** hl7.fhir.uv.aitransparency 1.0.0 (1 Dec), slide 10; hl7.fhir.uv.fast-security 3.0.0 (1 Dec); hl7.fhir.uv.cqm and crmi 3.0.0-ballot (30 Nov); davinci-drug-formulary 3.0.0-ballot and pdex-plan-net 2.0.0-ballot (1 Dec); carin-rtpbc 2.0.0 and davinci-pct 2.0.2 (2 Dec). No PAS, CRD, DTR, SMART or CDS Hooks release. FDA's AI-enabled device list still "Content current as of 09/04/2026"; four De Novo class II software classifications in the Federal Register (30 Nov to 4 Dec); the robotic-device workshop page (2 to 3 Dec) carries agenda and livestream only. DEA's telemedicine Special Registration final rule, 2 Dec, effective 1 January 2027.
- **Cms And Onc.** Nothing dated in the window from the CMS newsroom (latest 23 Nov); two Paperwork Reduction Act notices on 27 Nov; comments on the CY 2028 MA proposed rule close 19 January 2027. healthit.gov's newest item is the 23 Nov FHIR-and-TEFCA blog; ONC Annual Meeting 3 February 2027. ARPA-H: a 2 Dec Australia partnership story. NIST's agent standards page unchanged since 9 Nov.
- **Openai.** openai-agents 0.26.1 and 0.26.2 and @openai/agents 0.23.0 and 0.23.1, slide 04. openai-python 3.61.0 to 3.63.0: monthly spend limits on project API keys, "The status is enforcing while the spend limit is blocking requests", health alert rules with webhook events, Agents API compaction now "Always false. Context compaction is blocking", and the browser helper re-checks cancellation immediately after an approval callback. API changelog 3 Dec: health alerts. News feed: alignment measurement, partnerships; no health item.
- **Anthropic And Google.** Claude Code 2.1.333 to 2.1.336, the Agent SDK and anthropic 2.15.0 to 2.17.0, slide 05. Platform: Managed Agents on Bedrock (1 Dec), Terraform provider (3 Dec), Compliance API covers projects (30 Nov). google-adk 2.16.0 (3 Dec), slide 04; google-genai 3.7.0 passes the function call id into automatic function responses and adds Agent Templates; AI Studio 1 Dec price and deprecation notices, slide 06; langchain-google-genai 4.5.4 reroutes gemini-2.5 ids client-side. No Gemini Enterprise health post.
- **Langchain And Pydantic.** langgraph 1.2.25, slide 08; langchain-core 1.9.0 and langsmith 0.16.7, slide 05; deepagents 0.7.43 and 0.7.44, slide 04, the latter offloading media from every tool result to content-addressed blobs. langchain-anthropic 1.8.0 adds AnthropicPauseTurnMiddleware, which resends a paused server-tool turn up to five times "with the same tools and no added user message". @langchain/langgraph 1.7.7 adds inputMessageId, a uuid5 of the run id, "so servers store and look it up"; the Python wheel has no equivalent. pydantic-ai 2.77.0 and 2.78.0, slide 04, plus a Hatchet durability engine.
- **Microsoft, Nvidia, Hugging Face And Others.** Microsoft: the agent-framework raw paths answer again and the repository is public since 30 Nov with issues disabled; no package release; a 1 Dec engineering post on the GA durable extension, "shuts down completely so zero worker processes remain running while waiting for the operator". NVIDIA: a 1 Dec post on single-token agent-security decisions, "Any tool calls requested by those LLMs would need to be checked before execution"; no healthcare post. Hugging Face: twelve posts, none medical. a2a-sdk 1.4.0 and strands-agents 1.68.0 with a Cedar policy per tool call, slide 05 and longform. crewai 1.15.48, slide 04. fhir.resources 8.4.0 fixes decimal precision loss in serialisation.

Nothing in window from the MCP SDKs or spec, Semantic Kernel, LlamaIndex, smolagents, NeMo Guardrails, Oracle Health, Epic. OSV: no advisory published or modified in the window across 25 packages. Anaconda (1 and 3 Dec): a live MCP attack demo where "68% of attendees picked a test that would miss the attack", and an agent supply-chain product post. Nebius: two posts, no readable price page. Moonshot: a 2 Dec Hosted Agents toolset. Matt Pocock: nothing since 24 Nov. Public pages read; no mail connector for the inbox.

> **Architect signal.** The standards body shipped the vocabulary for saying an AI touched a record in the same week a framework shipped the fix for a record that could not say what touched it. Provenance that the framework cannot key is provenance the profile cannot carry.

## A FHIR Guide for Saying an AI Was Involved, Four Software Devices Classified by Order, and a Telemedicine Registration That Starts in January

### The universal-realm guide for recording AI involvement in FHIR resources is published as STU1 with labelling and Provenance guidance "strengthened" since ballot, and the FAST security guide reaches 3.0.0 in the same feed

*Hl7 · Ai Transparency On Fhir 1.0.0, Stu1, 1 Dec · Fast Security 3.0.0, 1 Dec*

hl7.fhir.uv.aitransparency 1.0.0, FHIR 4.0.1, published 1 December per the HL7 package feed: "This publication is for STU1: Since the ballot publication, this version refines the scope and terminology and clarifies how AI involvement is identified and recorded in FHIR resources. It strengthens guidance for resource labeling and Provenance, updates the representation of AI systems". hl7.fhir.uv.fast-security 3.0.0, "Universal Realm version", same day. Also in the feed: cqm and crmi 3.0.0-ballot (30 Nov), davinci-drug-formulary 3.0.0-ballot and pdex-plan-net 2.0.0-ballot (1 Dec), carin-rtpbc 2.0.0 and davinci-pct 2.0.2 (2 Dec), tx-ecosystem 1.12.0 (4 Dec). US Core 10.0.0-ballot (27 Nov) remains the write-capability change reported last week. Epic's open.epic and fhir.epic.com show nothing dated in the window from static pages.

**Move.** An agent that writes a note, an order or a claim attachment now has a published way to say so on the resource and in Provenance, and a reviewer can ask for it. Map the Provenance agent and the label the guide specifies onto every write your agent makes, and populate them from the ids this week's mechanism shows you must set yourself: the agent identity from a credential, the message and tool_call ids from your own stamp. If the identity is minted by the reducer, the Provenance entry inherits the race.

### FDA classified four software and AI device types by Federal Register order, each with special controls that "will be part of the codified language", while its AI-enabled device list stays frozen at 4 September, and DEA finalised the telemedicine special registration framework that prescribing agents will run under from January

*Fda · Four De Novo Orders, 30 Nov To 4 Dec · Dea · Special Registrations For Telemedicine, 2 Dec, Effective 1 Jan 2027*

FDA, Federal Register: 30 Nov, "Classification of the Post-Ablation Tissue Response Prediction Software" (FDA-2026-N-12256) and "Classification of the Gastrointestinal Capsule Endoscopy Analysis Software Device" (FDA-2026-N-12145); 2 Dec, "Classification of the Radiology Software for Opportunistic Evaluation of Low Bone Mineral Density" (FDA-2026-N-14391), "The special controls that apply to the device type are identified in this order and will be part of the codified language for classification"; 4 Dec, the automated bone-marrow cell-locating device and a table-mounted surgical system. All class II, effective on publication. The AI-enabled device list: "Content current as of: 09/04/2026". No digital-health guidance, no Digital Health Advisory Committee date (page 16 Dec 2025), no AI docket; the robotic-device workshop page updated 2 Dec with agenda and livestream links only. DEA, 2 Dec, "Special Registrations for Telemedicine and Limited State Telemedicine Registrations", DEA-407, "establishing the Special Registration framework", effective 1 January 2027.

**Move.** The device classifications are the regulator's current practice for software that predicts or detects: a De Novo order with special controls, not a guidance. If your agent's output is a prediction a clinician acts on, read the four orders for the controls they repeat, because they are the template. For any workflow that touches controlled-substance prescribing by telemedicine, the agent's write path now ends in a registration-scoped prescriber from January; build the registration status into the authorization check, not the prompt.

Every dated source for this week is in the long-form edition. The cumulative Radar was not refreshed this week. [Open the Radar](https://zkumar.github.io/ai-velocity-weekly/index.html)

> **Architect signal.** One body published how a record should name the machine that touched it, another classified four machines by order, and a third decided who may prescribe through one. None of them will read your checkpoint; the id you set is the one they will see.

---

Full mechanism, code and sources for every card are in the long-form edition. The architect's position on this week's decision is in My Take. The code runs from a clean virtual environment with no API key. Everything is at https://github.com/zkumar/ai-velocity-weekly .
