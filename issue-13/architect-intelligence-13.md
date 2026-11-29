# Architect Intelligence 13: The No That Arrived Late

Week Of Nov 21–27, 2026 · Vijay Zharotia

**Last week the runtime sealed a question and then honoured the answer. This week it refused the run and ran the tools: on openai-agents 0.25.0's streamed runner a privilege guardrail raised its tripwire to the caller and the queued order and pharmacy message were written 400 and 600 ms later, unseen by the session; 0.26.0 stops the queue and cancels coroutines but a tool already in a thread still writes on both; Vercel ai signed approval requests for calls it had auto-denied; pydantic-ai 2.75.0 suspends a Temporal workflow on an approval; Claude Code fixed three ways its approval transcript lost entries; CMS proposed the Prior Authorization API as a contract term from 2028.**

Issue 12 watched a runtime seal a question and then honour an answer to it. This week the runtime refused the whole run and the tools kept going: a guardrail tripped a quarter of a second after the model answered, the caller was told, and the order and the pharmacy message were still written. Elsewhere a denied call was signed as if it had been asked, an approval learned to park a workflow, a transcript stopped losing its approvals, and a regulator proposed writing the prior-authorisation wire into every provider contract.

This week: 23 wheels diffed, 16 runs of the executed mechanism, 59 abstracts read, 23 models priced.

## Five changes, one home each

Each fact appears once below. This list says where.

1. **A parallel input guardrail tripped after the model returned three calls; the streamed runner told the caller no and then wrote the order and the message, and the fix stops the queue and cancels coroutines but not threads** (Openai-Agents 0.25.0 → 0.26.0, executed), section 08
2. **In every run that wrote rows after the refusal, the session store the runner was given kept one item, the user's message, so the effects have no counterpart in the conversation record** (Openai-Agents 0.25.0 → 0.26.0, executed), section 08
3. **Approval requests for tool calls the policy had auto-denied were signed and could be replayed as approved; the fix refuses them and old signatures stay valid until the secret is rotated** (Vercel Ai 7.0.177 → 7.0.178, docs), section 04
4. **A human approval can suspend a Temporal workflow with the token in its history, a visibility stamp sends the client a placeholder while the server keeps the full result, and empty model replies now trigger fallback** (Pydantic-Ai 2.71.0 → 2.76.0, docs), section 04
5. **Approval attachments dropped on tool failure, prompted calls vanishing on runner hand-over and declined calls counted as done are fixed, and response text leaves the OTel tool_input field by default** (Claude Code 2.1.330 To 2.1.332, docs), section 05

## A Signature on a Refused Request, an Approval That Parks a Workflow, and a Result the Client Is Not Sent

Two frameworks changed what a pending or refused approval is, and what travels with it. Read from changelogs and wheel diffs; the late refusal is executed on slide 08.

### A denied tool call's approval request carried a valid signature, so a client holding the history could return it approved and have the call run; 7.0.178 leaves it unsigned and tells you to rotate the secret

*Vercel Ai Sdk 7.0.178 To 7.0.183 · @Mastra/Core 1.86.0* · docs

ai 7.0.178 (20 Nov, 16:52 UTC): "With experimental_toolApprovalSecret configured, generateText and streamText signed the approval request of a tool call that the tool approval policy had denied automatically. A client that controls the message history could send that request back with an approved response and have the denied tool call executed." Now "rejected with AI_InvalidToolApprovalSignatureError". Migration: "Signatures that earlier versions issued for automatic denials stay valid. To invalidate them, rotate the secret ... Approval requests that are still waiting for a user decision then have to be requested again." Same release: approval functions could not tell one response's calls from another's when prepareStep reused an array; preliminary provider-executed results no longer recorded as final. 7.0.181: stoppedBy on results and the finish part. @mastra/core 1.86.0 (25 Nov): an interrupted run status that "is not final" where a stopped durable run read as failed; caller token, roles and permissions stripped from requestContext before a durable run is stored; pruneSnapshot "can each invoke the hook with the same unpruned input, so keep it side-effect-free".

**What changed.** The signature meant "the server asked this"; for a call the policy had already refused, the server was still saying so, and the history holder could turn the refusal into consent. Upgrading alone does not revoke what was already signed.

**What to change.** Upgrade past 7.0.178 and rotate the approval secret in the same change, re-asking every pending approval; log stoppedBy as the reason a loop ended; in Mastra, treat interrupted as open rather than failed and make any snapshot-pruning redaction idempotent.

[Read the mechanism](https://zkumar.github.io/ai-velocity-weekly/issue-13/details.html)

### An approval wait can now suspend a Temporal workflow with its token in the engine's history, DBOS and Prefect still refuse because a replay "would ask again", and a tool's result can be stamped redacted for the client while the server keeps it whole

*Pydantic-Ai 2.73.0 To 2.76.0* · docs

2.75.0 (25 Nov): a HandleDeferredToolCalls wait, "in a durable run on an engine that supports it, currently Temporal with TemporalDurability and AWS Lambda durable functions ... the engine records the handler's answer and suspends the run while it waits. Other durable engines refuse the wait with a UserError", because "a replay would ask again, could get a different answer than the one the run already acted on". Signal pydantic_ai__external_event; the token "is unique, not secret ... the history records it"; resolve_external_event and fail_external_event for the service that takes the click; "Keep it stable across deployments, since a replay matches its history by name." Empty and unreadable model replies become ModelEmptyResponseError and ModelInvalidResponseError "so FallbackModel and ModelFallback fall back on them". 2.76.0 (27 Nov, 01:00 UTC): ToolUIVisibility public, redacted or private, "stamped on the call and return parts when the model calls the tool ... The stored history always keeps the full return"; "A non-public tool needs the history held on the server ... Under client-held history, a run warns"; untrusted history has the stamp reset "so only the server sets it". Also pydantic_ai.root_conversation_id on spans, with a guard against the value arriving in request baggage. No 2.72.0 exists.

**What changed.** The open question lives in the workflow engine's history on Temporal and nowhere durable on the others; a chart-reading tool's output can be kept from the chat client without being kept from the audit history, provided the server owns the history; and a fallback chain now swaps models on an empty reply by default.

**What to change.** Put approvals on Temporal or Lambda durability or keep them out of durable runs; set redacted on PHI-returning tools only with a conversation_store and alert on the client-held-history warning; pass a fallback_on that excludes the two new errors on clinical prompts; name handlers once and never rename them.

[Read the mechanism](https://zkumar.github.io/ai-velocity-weekly/issue-13/details.html)

### ADK reverts last week's streamed A2A artifact fix and stops screening its own inserted user turns, a deep agent's glob stops swallowing an interrupt as a failed search, and streamed message ids now match the provider's

*Google Adk 2.15.1 · Deepagents 0.7.42 · Langchain-Core 1.8.5 · Langsmith 0.16.2* · docs

google-adk 2.15.1 (25 Nov): "revert persisting streamed RemoteA2aAgent output without last_chunk (c4bdc84), closes #7255"; _StreamingArtifactAggregator is gone from the wheel and the a2a:request and a2a:response metadata stays. New _malformed_function_calls.py: calls whose arguments are not a JSON object are dropped and "The response reports MALFORMED_FUNCTION_CALL" naming them. LlmRequest._transient_user_contents marks ADK-inserted user turns so Model Armor and the context-filter plugin skip them. deepagents 0.7.42 (26 Nov): "Fixed glob to propagate interrupts and parent commands (#7820)", code comment "Interrupts and parent commands are control flow, not a failed search." langchain-core 1.8.5 (25 Nov): streamed chunks carry provider_id or run_id, "The OpenAI Responses API sends its id on the first chunk only". langchain-anthropic 1.7.13 and @langchain/core 1.5.0: finish_state "suspended" for pause_turn; the JS FinishReason type changes tool_use to tool_call. langsmith 0.16.0 to 0.16.2: ended spans keep their context for a 3600 s TTL "so child runs exported later can still link to it".

**What changed.** A fix pinned last week is undone; an approval pause raised inside a file search was being recorded as a tool error and now surfaces as a pause; the join between your trace store and the provider's request log holds on streamed turns; and a turn that ended because the model paused is now distinguishable from one that finished.

**What to change.** Pin 2.15.0 if you need the aggregated artifact and watch issue 7255; upgrade deepagents before relying on interrupts inside file tools; log finish_state beside finish_reason and re-point any JS dashboard keyed on the old strings; keep the LangSmith TTL above your longest tool call.

[Read the mechanism](https://zkumar.github.io/ai-velocity-weekly/issue-13/details.html)

> **Architect signal.** Two of these three changes are about who may vouch for an approval that is not yet answered, the signer or the engine. A signature the holder of the history can replay, and a wait the engine does not record, are the same defect seen from two sides.

## An Approval Log That Dropped Entries, a Review Queue That Became Yours, a Token Redeemed Twice, and a Package That Was Not the Package

Four changes to what the runtime, the vendor and the registry keep of a decision. Read from changelogs, wheel diffs and vendor advisories.

### Three fixes say the permission transcript was lossy, two provenance fields appear for an approver's rewrite and a plugin's rewrite, a PreSkillShellCommand hook gates skill-load shell, and the SDK ships a compliance-review API with a seven-day clock and no notification

*Claude Code 2.1.330 To 2.1.332 · Claude Agent Sdk 0.3.330 To 0.3.332 · Anthropic 2.12.0 To 2.14.0* · docs

2.1.330 (20 Nov): "Fixed text and images added when approving a permission prompt being dropped when the approved command or tool then failed"; "Fixed tool calls behind a permission prompt vanishing with no result when a new runner took over the prompt, in sessions with telemetry off"; transcripts "can lack" Bash diffs unless bashEditDiffEnabled is set. 2.1.331 (23 Nov): a PermissionDenied hook's retry: true means "make the refused call again only if you asked for that call"; Stop hooks no longer miss the last reply; /compact "sometimes losing part of the conversation summary when the summary quoted certain XML tags". 2.1.332 (24 Nov): PreSkillShellCommand "can refuse a skill or command's inline shell commands as it loads"; OTel tool_input shows only the length of sent text unless OTEL_LOG_ASSISTANT_RESPONSES=1; desktop service.name becomes claude-code-desktop; declined calls no longer counted as done; token prefix oat02-. TS SDK: updatedInput now reported on Edit and Write results; tool_result_meta[].rewritten_by_plugin; setPermissionMode() resolves with the mode in effect; settings_not_in_effect warning. Python SDK 0.2.187 to 0.2.189: two version strings. anthropic 2.14.0 (24 Nov): /v1/compliance/review/cases, respond ("Only the first response counts.") and items, scopes read:compliance_review_cases, write:compliance_review_cases, read:compliance_review_items, read:org_audit; created_at is "When Anthropic sent the case. The time you have to respond starts here." EFS docs: "Respond within 7 calendar days"; "Anthropic doesn't notify you automatically". 2.12.0: Bedrock ignored the user_profile_id header, so per-user attribution was not applied until now.

**What changed.** Transcripts from 2.1.329 and earlier are not a complete approval log; two rewrites that change what ran or what the model saw are now visible; two observability defaults moved under existing SIEM filters; and zero retention on the frontier models arrives with a review obligation that nothing pushes to you.

**What to change.** Re-derive approval evidence for older sessions from your own log rather than the transcript; persist updatedInput and rewritten_by_plugin; set OTEL_LOG_ASSISTANT_RESPONSES and OTEL_SERVICE_NAME deliberately; write the compliance-case poller with an updated_at cursor before enabling EFS; re-check Bedrock per-clinician attribution from 2.12.0 on.

[Read the mechanism](https://zkumar.github.io/ai-velocity-weekly/issue-13/details.html)

### An OAuth proxy code or refresh token could be redeemed twice under concurrent requests, a late-presented refresh token now ends the whole grant, a usage histogram counts per user and per tool only if it sits before error handling, and a multi-tenant Azure provider accepts any tenant until pinned

*Fastmcp 4.2.4 To 4.2.6 · Crewai 1.15.45* · docs

4.2.4 (21 Nov): "Fixes a race where two concurrent token requests could redeem one OAuth proxy authorization code or refresh token twice (GHSA-78c8-3jhx-5mg7), and keeps a revoked proxy access token from validating again after a refresh"; the advisory text is unreadable and not in OSV. 4.2.5 (23 Nov): opt-in UsageMiddleware, "per-user, per-tool usage as the OpenTelemetry mcp.server.operation.duration histogram ... add it before any error-handling middleware"; "presenting a refresh token more than 60 seconds after it was rotated ends the whole grant as a suspected theft"; CIMD metadata "can no longer widen the scopes a server allows"; OpenAPI tools stop forwarding MCP transport headers, with forward_client_headers; listen streams on by default, 1024 per process. 4.2.6 (25 Nov): Authlib no longer installed; events move to fastmcp-events; AzureProvider with a multi-tenant tenant_id "no longer checks the token issuer, so users from any tenant are accepted; pass token_issuer to pin one." crewai 1.15.45 (24 Nov, wheel only): constant-time credential compare and rejection of an empty token or API key on the A2A server; HMAC webhooks require a secret; ToolUsageFinishedEvent.from_cache populated on the executor path, where it always read false. OSV: no advisory published or modified in the window across 21 packages.

**What changed.** A gateway in front of an EHR-side server could issue two sessions for one consent and will now kill a grant on a replayed refresh; the first first-party per-user, per-tool metric exists but undercounts denied calls if ordered wrongly; and a cache flag your tool-usage audit may have trusted was never set.

**What to change.** Upgrade fastmcp proxies past 4.2.4 and pin token_issuer on multi-tenant Azure; place UsageMiddleware first; review which client headers the wrapped FHIR API was receiving; re-read CrewAI tool-usage audits before 1.15.45 as cache-blind.

[Read the mechanism](https://zkumar.github.io/ai-velocity-weekly/issue-13/details.html)

### Two unauthorised agent-framework releases, 1.26.1 and 1.26.2, carried credential-stealing code for the days they were on PyPI; 1.26.0 and earlier, the .NET packages and Semantic Kernel are unaffected, and the repository stays offline

*Microsoft Agent Framework · Pypi Uploads Of 17 Nov, Disclosed 25 Nov* · docs

Microsoft, 25 Nov: "On November 17, 2026, two versions of the agent-framework Python package, 1.26.1 and 1.26.2, were uploaded to PyPI without authorization. Both contained code that steals credentials. Both have been removed from PyPI"; "The malicious code was in the published packages, not in the repository itself. Version 1.26.0 and earlier are not affected. .NET packages and Semantic Kernel are not affected." For an environment that resolved either: "Treat the machine, container, or CI job as compromised ... Rotate every credential the environment could access." "The repository will remain unavailable until we can confidently determine it is safe to re-enable." agent-framework-core stayed at 1.26.0 on PyPI; Microsoft.Agents.AI 1.28.0 and Microsoft.SemanticKernel 1.82.0 predate the window; every raw path under the repository has returned 404 since last week, which this post explains. Anaconda (20 Nov) puts the package at "roughly 190,000 monthly downloads".

**What changed.** The framework your agent runs on is whatever the resolver fetched on the day, and for eight days a healthcare pipeline that installed agent-framework unpinned could have fetched something else; the vendor's own record of the event is a blog post, and its source repository is unreadable.

**What to change.** Search every lock file, image and CI log built from 17 November for agent-framework 1.26.1 or 1.26.2, and if found treat it as a credential-exposure event with rotation; pin exact versions with hashes for every agent framework; record the resolved version in the run log beside the model id.

[Read the mechanism](https://zkumar.github.io/ai-velocity-weekly/issue-13/details.html)

> **Architect signal.** A transcript that drops the approval, a case the vendor opens without telling you, and a release that was never the vendor's are three records that looked complete from inside the run. The log that outlives the run has to be written by something outside it.

## No Price Moved, the Index Moved a Point, and Two Rows Double on Monday

4,000 input and 500 output tokens per document, list prices read 27 November. Artificial Analysis moved to Intelligence Index v5.0.2 in the window; the medical index did not change.

### Six rows move by one point under a regrade that re-scored saved runs rather than running new ones, Neon rounds level with GPT-6.2 Astra at 62, and no Healthcare & Medical score changed

*Artificial Analysis · Intelligence Index V5.0.2 · Healthcare & Medical Index, 27 November*

Version history: "Replaced Terminal-Bench 4.0 with Terminal-Bench 4.1 (the same 66 tasks, scored with updated verifiers ...); adopted Cognition's updated trajectory scanner and LLM judge review for FrontierCode-AA 2.0, and regraded all models on their existing attempts", dated "November 2026 to current"; every page read 20 Nov printed v5.0.1. Weights unchanged. Moves: Gemini 4 Neon 61 → 62 (61.55), Gemini 4 Argon 50 → 51, Kimi K3.1 Pro 46 → 47, Claude Haiku 5.5 36 → 37, Claude Fable 5.1 49 → 50 (xhigh now edges max), DeepSeek V4.1 Flash 33 → 32. Unchanged: Fable 5.2 65, GPT-6.2 Astra 62, Carbon 60, Opus 5.5 59, GPT-6.2 Sol 57, GPT-6 Astra 57, Sonnet 5.5 55, GPT-6.1 Sol 55, Hydrogen 54, Terra 51, Qwen4 Max 43, Grok 4.7 35, Gemini 3.8 Flash 31, Luna 28, Mistral Large 4 26, Kimi K3 17. Healthcare & Medical, 28 of 122 in the default view, six components untouched: Fable 5.2 65, Neon 60, Opus 5.5 58, GPT-6.2 Astra 57, Carbon 57, Sonnet 5.5 54, GPT-6 Astra 54, Hydrogen 53, GPT-6.2 Sol 53. HealthBench Professional unchanged, 15 models, none of the GPT-6.2 pair, Neon or Carbon. Same five deprecated rows. Four releases added by AA from vendors outside the table, none priced here.

**What changed.** The general index can move under a methodology edit while the clinical index stands still, which is the reason to file the medical score beside the price and the index version beside both.

**What to change.** Record v5.0.2 against every score you cite from now on and do not compare a v5.0.2 point move with a v5.0.1 one; keep Neon on the extraction shortlist for its medical second place, not for the rounded tie with Astra.

[Read the mechanism](https://zkumar.github.io/ai-velocity-weekly/issue-13/details.html)

### Every list price is unchanged, OpenAI's four healthcare configurations arrive at base prices with a vendor-only description, Carbon and Argon print their 1 December doubling, and the Nebius row is unverified for a third week

*23 Rows, Read 27 Nov · Nine Vendor Price Pages*

No row's in, out or cached price moved; every cost figure equals Issue 12. OpenAI, 24 Nov: gpt-6.2-astra-healthcare 8 / 40 / 0.40, gpt-6.2-sol-healthcare 2 / 10 / 0.10, gpt-6-astra-healthcare 10 / 50 / 1.00, gpt-6.1-sol-healthcare 2 / 10 / 0.10, "a harness tailored to clinical questions" whose web search "searches a dedicated index of medical sources", promotional "at least through December 31, 2026"; not rows, since they are a harness over a model with no independent score. Flex "remains available on the models listed here as we wind down the beta". Google: Carbon and Argon "$2.00 through November 30, 2026. $4.00 starting December 1, 2026", so $130.00 becomes $260.00 and $69.20 becomes $138.40 on Monday; Neon 3 / 15 / 0.15 with no clock; the pricing address now redirects to aistudio.google.com. Anthropic: Opus 4.5 retires 22 Jan 2027, no price change. Nebius: tokenfactory pages 403, nebius.com price pages 404; 0.15 / 0.60 / 0.10 carried. Qwen4 Max cache cell still blank. Mistral relabels the Large 4 licence "Mistral Ecosystem Open Weight License".

**What changed.** The December budget conversation starts with two $130 rows at $260 and a vendor-built clinical harness at list price whose only evidence is the vendor's sentence; the cheapest open row still has no readable source page.

**What to change.** Re-run build_models.py on 1 December before quoting any Gemini figure; evaluate the healthcare configurations as a harness, against your own extraction set, before treating the suffix as a clinical score; keep the Nebius row out of validation files.

[Read the mechanism](https://zkumar.github.io/ai-velocity-weekly/issue-13/details.html)

> **Architect signal.** A week with no price change still moved two things an architect files, the index version and a calendar date. Price lists are the least volatile row in this table; the metadata around them is not.

## Two Parses of One Call, a Summary That Speaks as the User, and Harm That Duplicate Detection Misses

A differential-parsing study of approved calls, a compaction attack on request-derived authorisation, a consequence-oriented approval study, a recovery-harm measurement, a fabrication study under tool faults, a FHIR agent benchmark and a review-fidelity audit. Numbers are the authors' own, from the abstracts.

### Seventeen parser configurations disagree on identical bytes so "the guard approves one call, the executor runs another, and the audit log records the approved one", and a policy derived from a compaction summary admitted an attacker's account in 91% of cases where the user's own words admitted none

*Tool-Call Smuggling · 2611.30624 · Authorization Across Compaction · 2611.32194*

Smuggling: "The same bytes are parsed several times, by the provider, gateways, SDKs, frameworks, the guard, and the executor ... When the guard and the executor choose differently, the guard approves one call, the executor runs another, and the audit log records the approved one." "17 pinned parser and validator configurations; most pairs disagree on some inputs, and even two official MCP SDKs accept different inputs." Defence: "Parsing each call once, JSON text included, keeping only the fields of the approved schema, and handing it to the executor, sealed with its call ID in transit, stops all 7,412 crafted inputs". Compaction: "At every automatic compaction we observed, Claude Code and Codex placed a model-written summary of earlier turns as a user message, so the compactor's quotation of the user, documents and injected text reads as the user speaking"; "the policy derived from a frontier compactor's summary admits the notice's account in 91% of cases, and the one derived from the user's own words in none"; fix replayed on 40 AgentDojo episodes. Neither clinical.

**What changed.** The approved call and the executed call are two parses of one string unless one component serialises for the other, and after a compaction nothing in the transcript is the user's words whatever role it carries.

**What to change.** Make the guard the serialiser, apply the approved schema, attach the call id and hand the executor the guard's bytes; keep the clinician's authenticated instruction verbatim outside the context window and derive permissions from that alone.

[Read the mechanism](https://zkumar.github.io/ai-velocity-weekly/issue-13/details.html)

### A gate on composed consequences cut unsafe effects from 43.3% to 5.0% where the card's effect was uncertain, 24.6% of partial executions ended in a harmful recovery that duplicate detection catches 41% of, and partial tool data drives fabrication up to 38%

*Approval 2611.28454 · Recovery 2611.31554 · Fabrication 2611.28341*

Approval: "an approval prompt shows only the next step"; 80 participants, 960 decisions, "24.2% vs. 32.5%" unsafe approvals "although the adjusted difference ... remained uncertain (-7.9 points, 95% CrI [-19.7, 3.8])"; "used as an execution gate, reduced executed unsafe effects from 43.3% to 5.0% for one agent". Recovery: ten models on AppWorld, "30 of 143 confirmed partial executions with a determinable outcome are followed by a harmful recovery ... 24.6%"; "A rule that searches for repeated calls finds 75% of duplications but only 41% of all harm"; model-minted identifiers "do not detectably reduce harm, because the model issues a new identifier for the same operation." Fabrication: "2,100 faulted runs ... recovery is unreliable (19-68% correct) ... 6-26% of runs end in a confident fabrication"; "faults that return partial data drive fabrication (up to 38%), while hard denials drive honest failure"; a verification-first monitor "cuts fabrication from 17.3% to 10.8%". None clinical.

**What changed.** The card a clinician sees does not measurably change the decision but a gate on the same lineage does change the effect; a retried block is a wrong write a quarter of the time and a model cannot be its own idempotency authority; a half-answer is more dangerous to an agent than a refusal.

**What to change.** Put the lineage check in the execution path, not only on the card; derive idempotency keys server-side from call content and step; turn partial tool results into hard errors the agent must acknowledge.

[Read the mechanism](https://zkumar.github.io/ai-velocity-weekly/issue-13/details.html)

### Status guidance lifted strict success on 18,000 FHIR tasks from 40.7% to 51.3%, a benchmark's grader accepted all 38 skipped-lab trajectories, a live clinic system could not compute its review metrics on three of four routes, and 11.46% of inpatient actions advanced a transition

*Fhir 2611.31521 · Judges 2611.33012 · Review Medrxiv 2026.11.19.26368546 · Ward 2611.29243*

PatientFlowSynth: "18,000 tasks from 225 synthetic patients"; with GPT-5.6 Luna "strict success from 40.7% to 51.3% (+10.6 percentage points; 95% patient-bootstrap confidence interval, 8.4 to 12.8)"; "Failed retrieval can mask interpretation errors by producing a correct insufficient-evidence label without examining the relevant records." Judges: "416 faulty trajectories, eight error categories, and six open-weight LLM judges"; "the benchmark's original grader accepts all 38 trajectories with an intentionally skipped laboratory check, while combining LLM judges with a rule-based checker informed by the full EHR record detects 97% of injected faults"; including the agent's reasoning "does not improve overall performance". Acceptance rate: one London clinic; "The WhatsApp agent route records no edit signal, and its approver need not be named. No route records when a draft is opened ... Model-generated content, including live voice-agent speech, also reaches patients without approval. No measured values are reported." WARD: 4,560 tasks, 40 trajectories, 95 hospitalisations, 12 models; "only 11.46% of executed actions advance a reference transition". Synthetic charts, benchmark trajectories, a self-audit.

**What changed.** A FHIR agent's insufficient-evidence answer can be a retrieval failure wearing a correct label; a judge needs the raw EHR responses and a deterministic rule to catch a skipped step; and an acceptance rate is uncomputable until the approval event carries the draft, the signed text, the named approver and the open time.

**What to change.** Score retrieval, citation and label separately; give judges tool responses rather than answers and pair them with ordering rules; instrument the approval event before reporting any acceptance figure; persist a patient-state object across shifts and evaluate its updates on their own.

[Read the mechanism](https://zkumar.github.io/ai-velocity-weekly/issue-13/details.html)

> **Architect signal.** Four of these measurements put the failure between two components that each did their job. The paper to act on is the one whose fix is a serialisation boundary rather than a better model.

## Mechanism of the week: The guardrail that said no after the model answered, and the tools that ran anyway

*Openai-Agents 0.26.0 · Scripted Model, 0.25.0 Against 0.26.0, No Model Key*

A ward agent's input guardrail, run in parallel with the first model turn as the SDK does by default, looks up the requester's ordering privileges for 250 ms and trips. The scripted model has already answered with three calls: an allergy search, a medication order and a pharmacy message. On the streamed runner, 0.25.0 raises the tripwire to the caller and then runs the queue; 0.26.0 stops the queue and cancels running coroutines. Tools written as plain functions run in worker threads and finish on both. The non-streamed runner wrote nothing on either. Four cases, both releases, each twice.

**2 → 0** rows written after the refusal, streamed, 0.25.0 against 0.26.0 · **2 / 2** rows written by thread tools after the refusal, both releases · **1** session item kept in all 8 runs, the user message

**What changed.** On 0.25.0 the streamed runner's guardrail task recorded the tripwire as an event and the tool scheduler never read it: the order was written at 0.65 s and the message at 0.85 s, after the caller got the tripwire at 0.27 s. 0.26.0 adds a per-invocation _InputGuardrailToolGate that the scheduler checks before each slot and each invoke, and that cancels running coroutines. A plain-function tool runs in a thread the gate cannot reach, so both releases wrote both rows 70 to 100 ms after the trip.

**Move.** Take 0.26.0. Then write the two lines the runtime does not have: make every write tool a coroutine so cancellation can reach it, and check the refusal inside the tool, immediately before the irreversible call, rather than trusting the scheduler to check it before the tool starts. Log effects from inside the tool, keyed by call_id, into a store you own, because the session will not carry a write that outlived a refusal. If the guardrail must precede the model turn, set run_in_parallel=False and pay the latency.

[Open the lab package](https://github.com/zkumar/ai-velocity-weekly/tree/main/issue-13/lab)

> **Architect signal.** The refusal was real on every path. What varied was whether the code that executes a call reads it before the call starts, after, or never, and the session recorded the same single item in all three. A control that fires after the model answers is a race unless the tool itself is the finish line.

## What the architects shipped

- **Cms And Onc.** The CY 2028 Medicare Advantage proposed rule, CMS-4214-P2, 91 FR 76314 (25 Nov), slide 10. The ONC blog (23 Nov): TEFCA participants "could use FHIR APIs now for nearly all the authorized exchange purposes". The Federal IDR Gateway fact sheet (20 Nov): a portal with identity proofing and no API. NCVHS meets virtually on 16 December.
- **Hl7, Fda And Epic.** US Core 10.0.0-ballot (27 Nov) for USCDI v7: a MedicationAdministration profile, R5 ActorDefinitions, "Downgrade the DocumentReference write capability from SHALL to SHOULD" on servers and "the DiagnosticReport write capability from SHALL to MAY", provenance author timestamps mapped; also CPG 3.0.0-ballot, demographic-collect and ePI ballots, extensions 5.4.1. No Da Vinci, SMART or CDS Hooks release. FDA's device list unchanged since 4 September under a "Super Intelligence" banner; docket FDA-2026-N-13135 is the robotic-device paper, workshop 2 to 3 December. open.epic nothing dated; fhir.epic.com's sandbox "upgraded to the November 2026 version".
- **Openai.** Healthcare model configurations for the Responses API (24 Nov), slide 06, and chat-latest moved to GPT-6.2. openai-agents 0.26.0, slide 08; openai-python 3.58.0 to 3.60.0 with session spend limits that pause the agent and emit agent.session.budget_reached, redacted credential headers on API errors, and non-finite tool arguments rejected. News feed: MedChemBench (20 Nov), GPT-6 protein design "evidence of binding across five targets" (24 Nov), Shirudo with Cisco (23 Nov).
- **Google.** google-adk 2.15.1 (25 Nov), slide 04. No Gemini API changelog entry after 19 November. File slicing controls (23 Nov): "The API lets the agent specify what parts of a file to inspect directly inside a function response", billed only for inspected parts, with native Office files. Agent Platform: Gemini 3.8 Flash fine-tuning GA (20 Nov), Gemini 4 Neon for cyber behind an allowlist (23 Nov); Vertex AI Extensions shut down after 26 November. No health post in the window.
- **Anthropic.** Claude Code 2.1.330 to 2.1.332, the Agent SDKs and anthropic 2.12.0 to 2.14.0, slide 05. Platform release notes (23 Nov): Enterprise Frontier Safeguards beta, "Encrypted copies of them, called Sealed Safety Data, go to a bucket in your own cloud account"; external_storage.failed and external_storage.recovered webhooks; Claude Opus 4.5 retires 22 January 2027. The retention page keeps Managed Agents outside HIPAA readiness except self-hosted under Legacy ZDR. No model or price change.
- **Microsoft, Nvidia And Hugging Face.** The Agent Framework repository update (25 Nov), slide 05; no Microsoft package release. Azure Health Data Services, November: "Patient-level scopes are bound to the authenticated patient claim"; scope restrictions "apply to resources returned through _include and _revinclude. SMART-scoped searches might return fewer included resources than before"; x-ms-conditional-update-no-match returns 409 instead of overwriting. NVIDIA: no healthcare post; the joint Hugging Face post (26 Nov) adds a fine-tuning recipe for Nemotron 3.5 Parse. Hugging Face: harness adapters (20 Nov), an agentic-evaluation guide (23 Nov). transformers 5.24.0 and 5.24.1 with nothing on this subject.

Nothing in window from the MCP SDKs, Semantic Kernel, LlamaIndex, smolagents, NeMo Agent Toolkit, Oracle Health, Da Vinci. Anaconda (20 and 24 Nov): two supply-chain posts, 4.25% of 99,651 skills scanned unsafe. Nebius: five posts, no readable price page. Moonshot: an undated privacy-policy entry. Matt Pocock: a 24 Nov episode. Public pages read; no mail connector for the inbox.

> **Architect signal.** The standards body relaxed what a server must accept from an agent's write while the regulator proposed to mandate the wire the write arrives on. Build to the mandate and test against the relaxed profile, because the two will be in force at the same time.

## A Prior-Authorisation API Written Into Every Provider Contract With an Annual Test, a Mandatory Payment Model With an Inferred Risk Score, and a Profile That Loosens the Write

### From 1 January 2028 every Medicare Advantage provider contract must require the Prior Authorization API for non-drug requests and an annual bidirectional test, the Innovation Center's first mandatory MA model starts pre-implementation in June 2027, and a shadow-tested inferred risk model will read prescriptions as conditions

*Cms · Cms-4214-P2, 91 Fr 76314, 25 Nov · Comments To 19 Jan 2027*

Proposed §422.202(c)(1): "Beginning January 1, 2028, an MA organization must include in each contract with a provider for participation in the MA organization's network, the requirement that the provider use the Prior Authorization API to transmit information pertaining to a prior authorization request for non-drug items and services, including supplemental benefits, to the MA organization"; (c)(2): "the requirement to annually participate in testing. The MA organization must confirm with each contracted provider that the Prior Authorization API features are bi-directionally functional, useable, and accessible". Drugs follow if the 2026 drugs rule is finalised first. Burden: 40 hours per plan, about one hour per provider; comment sought on rural and small-practice exceptions and on whether "the Provider Access API could reduce duplicative testing". ADVaNCE MA: a mandatory ten-year model from CY 2029, pre-implementation from 8 June 2027, in randomly selected states, with "Diamond Ratings". The "CMMI Inferred Risk Adjustment Model" shadow test uses "Super Intelligence and machine learning methodologies, clinical and inferential risk logic, such as leveraging select prescription drug classes that more directly imply the conditions for which an individual is being treated", specifications in 2027. Footnote 87: "Super Intelligence" per Executive Order 14434 "to refer to what was formerly known as Artificial Intelligence". Automated calls allowed for SNP health-risk-assessment outreach. No utilisation-management algorithm provision; comments at CMS-2026-3533.

**Move.** A provider-side prior-authorisation agent now has a mandated transport if this is finalised: the plan's FHIR PA API, not the portal, with a test the provider must pass every year. Build the Da Vinci PAS, CRD and DTR client path now and make the annual test a reproducible harness you can hand to the plan. If your agent touches risk-adjustment coding, the inferred model will score prescriptions as conditions from 2028, so the audit trail from an order to its indication becomes a payment record; comment if you have numbers on where that inference is wrong.

### The server-side obligation to accept an agent's DocumentReference write falls from SHALL to SHOULD and DiagnosticReport to MAY, provenance author timestamps become required mapping, and a major hosted FHIR service now returns fewer _include resources under SMART scopes without an error

*Hl7 · Us Core 10.0.0-Ballot, 27 Nov · Microsoft · Azure Health Data Services, Nov*

US Core 10 "enables USCDI v7"; "Implementers submitted 36 trackers since the publication of US Core ver 9.0.0. We have addressed them and applied 32 changes": "Downgrade the DocumentReference write capability from SHALL to SHOULD in the US Core Server CapabilityStatement and to MAY in the US Core Client CapabilityStatement FHIR-58166"; "Downgrade the DiagnosticReport write capability from SHALL to MAY"; "Loosen conformance language for conditional create. FHIR-58142"; "Map the USCDI Provenance Author Time Stamp data element to the individual level provenance table and add the recorded date element to the US Core AllergyIntolerance, CarePlan, FamilyMemberHistory, Immunization"; a MedicationAdministration profile and R5 ActorDefinitions. Azure Health Data Services, November: "SMART on FHIR scopes are now enforced more consistently: Patient-level scopes are bound to the authenticated patient claim"; "Scope restrictions ... apply to resources returned through _include and _revinclude. SMART-scoped searches might return fewer included resources than before"; x-ms-conditional-update-no-match "returns HTTP 409 Conflict instead of overwriting that resource". FDA's AI-enabled device list is unchanged since 4 September.

**Move.** An agent that writes notes or reports back to the chart cannot assume the certified server will take them from 2027's profile; negotiate write-back as a contract term rather than a conformance claim, and record the provenance timestamp the profile now maps. On the hosted service, a search that returns fewer included resources with 200 is the partial-data case this week's fabrication paper measured, so count includes against expectations and treat a shortfall as an error, and use the conditional-update header so a stale agent write conflicts instead of overwriting.

Every dated source for this week is in the long-form edition. The cumulative Radar was not refreshed this week. [Open the Radar](https://zkumar.github.io/ai-velocity-weekly/index.html)

> **Architect signal.** A rule mandated the wire, a profile relaxed the write and a service narrowed the read, all in one week and none of them coordinated. The agent sits between the three; its contract with each has to be written down, because the standards will not agree on your behalf.

---

Full mechanism, code and sources for every card are in the long-form edition. The architect's position on this week's decision is in My Take. The code runs from a clean virtual environment with no API key. Everything is at https://github.com/zkumar/ai-velocity-weekly .
