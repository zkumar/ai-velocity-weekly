# Architect Intelligence 12: The Seal That Was Not A Gate

Week Of Nov 14–20, 2026 · Vijay Zharotia

**Last week the question left the run on a token and came back with a name nobody checked. This week the client left the question: Google ADK 2.15.0 keeps a pharmacist's confirmation open when the streaming client drops, where 2.14.1 sealed it as aborted, and on both releases a confirmation the session has sealed as aborted is still accepted and still writes the order; openai-agents binds a sticky approval to the agent that asked; langchain marks a clinician's rejection on the message; Claude Code stops its post-tool hook firing for refused calls.**

Issue 11 followed the approval out of the run on a token. This week the client left while the question was open. One runtime now keeps the question alive through a dropped connection, yet on both of its releases a question it has stamped as aborted can still be answered and the order written; elsewhere an approval acquired an owner, a rejection acquired a mark, and a refused call quietly left a log.

This week: 52 wheels and tarballs diffed, 12 runs of the executed mechanism, 153 abstracts read, 23 models priced.

## Five changes, one home each

Each fact appears once below. This list says where.

1. **A confirmation request that the session sealed as aborted was answered on the next turn and the order was written, on the release that seals a dropped client's question and on the one that keeps it open** (Google Adk 2.14.1 → 2.15.0, executed), section 08
2. **A stored session event changed when the caller edited its own copy, a timestamp filter dropped events that arrived out of order, and a bearer token inside a credential was exported to telemetry; all three are closed** (Google Adk 2.14.1 → 2.15.0, executed), section 08
3. **Sticky function-tool approvals are scoped to the agent that asked, the checkpoint schema moves to 1.22, and a restore whose approval owner is gone now says so instead of redacting the error** (Openai-Agents 0.24.0 → 0.25.0, docs), section 04
4. **A human's rejection is stamped on the tool message it produces, and a clear-all sentinel that three releases silently ignored on a delta-backed messages channel now clears it** (Langchain 1.5.2 · Langgraph 1.2.24, docs), section 05
5. **Managed post-tool hooks no longer fire for calls refused before they ran, hooks default to fail-open unless told to block, and HIPAA-configured organisations now start in auto mode** (Claude Code 2.1.325 To 2.1.329, docs), section 05

## An Owner on Every Sticky Approval, a Restore That Names the Missing Agent, and an Approver Who Sees the Validated Arguments

Two frameworks changed what an approval is attached to and what the person approving is shown. Read from changelogs, documentation diffs and wheel diffs; the sealed confirmation is executed on slide 08.

### A "don't ask again" is now keyed by tool and asking agent, and a checkpoint whose approval owner is absent fails with a named UserError where 0.24.0 said "Error details are redacted"

*Openai-Agents 0.25.0 · Openai Python 3.51.0 To 3.57.0* · docs

0.25.0 (18 Nov), five weeks of changes. Human-in-the-loop page: "For function tools, sticky decisions are scoped to the agent that requested approval. A different agent's function tool does not inherit a decision merely because the tool has the same name." Warning box: shell and apply-patch decisions "match the tool type and name, not the owning agent", so after a handoff "an always_approve=True decision can apply to another agent's tool of the same type and name". RunState schema 1.21 → 1.22, "Records current-response ownership for approvals propagated from nested agent tools"; 0.24.0 rejects 1.22 snapshots. run_state.py adds "Function approval owner is absent from the restored graph." to the trusted error set (#5630), so the caller gets UserError with that text; the restore failed on both releases. Tool-guardrail results from a turn that ended in NextStepRunAgain are no longer dropped (#5643); a tripwire reports already-completed sibling guardrails (#5634, #6040). New docs section, "Recovering after a crash": "Approval permits a tool call to execute; it does not guarantee exactly-once execution ... record it as unknown and avoid automatic replay." openai 3.51.0: Managed Agents sessions gain an mcp_approval_request action with approve, deny or cancel; 3.52.0 makes compaction blocking by default; 3.53.0 adds 2h and 8h background windows; mcp floor raised to 1.30.0 with 2.0.x and 2.1.x excluded.

**What changed.** The unit of a standing approval is now the asking agent and the tool, except on the shell and file-edit tools, where the documentation says it is not; a restore that cannot find the owner tells you so; and the guardrail record of an approved tool call survives the approval.

**What to change.** Grant no sticky approvals on ShellTool or ApplyPatchTool where a handoff can land; keep 0.24.0 readers off 1.22 snapshots; treat the owner-absent UserError as an audit event, since it means the graph changed under a standing approval; copy the crash section into your design review.

[Read the mechanism](https://zkumar.github.io/ai-velocity-weekly/issue-12/details.html)

### The approval card can now show the arguments the tool will actually receive, a replayed pause pauses again instead of closing the gate, and last week's RequestInput is deprecated after one release

*Pydantic-Ai 2.69.0 To 2.71.0* · docs

2.71.0 (19 Nov): DeferredToolRequests.validated_args, "The arguments each deferred tool call's tool will receive ... values coerced, keys the schema doesn't accept dropped, and any rewrite by a hook such as after_tool_validate applied"; a field with Field(exclude=True) "isn't shown even though the tool receives it"; a run_stream() pause carries none; the instrumented model omits them from spans. A reserved deferred_pause mark on the history: a run resumed with no answer "runs only those calls, so deferred ones pause it again", and a new prompt on a pause raises, "answering it would record a response after the paused calls, so their results could never be given." answered_by docstring unchanged from 2.68.0: "not yet recorded in the message history ... Pydantic AI doesn't check it." 2.69.0 (17 Nov): RequestInput deprecated for HandleDeferredToolCalls(handler, timeout=..., name=...); on timeout "every pending approval is denied and every pending external call fails"; the wait is durable only on AWS Lambda durable functions. 2.70.0: CapabilityPart with a source and authority, "a tool's output is data, whoever wrote the tool"; sanitize_messages drops any such part a client sends back; AgentRunError.conversation keeps a crashed run's messages and pending requests. Release bodies unreadable; all from docstrings.

**What changed.** The approver sees the post-validation payload rather than the model's JSON, with two documented blind spots; a stored pause is a pause on replay rather than a closed gate; the out-of-process wait moved API one week after it arrived.

**What to change.** Make validation hooks pure and never exclude a field that decides whom a write affects; persist DeferredToolRequests itself for the audit, since spans will not carry validated_args; re-test any resume path that pushed a new prompt onto a paused history; migrate RequestInput before v3.

[Read the mechanism](https://zkumar.github.io/ai-velocity-weekly/issue-12/details.html)

### A background session writer that returns before the store has the event, an MCP prompt provider that stops leaking session state, and a retry that assumes the server rejected the session before running the tool

*Google Adk 2.15.0 · The Non-Executed Part* · docs

2.15.0 (20 Nov, 00:30 UTC), changelog on the release tag only. BufferedSessionService, experimental: "append_event updates the session and returns at once ... When a write fails, the session's next append_event, flush_session or delete_session raises SessionPersistenceError"; retries off by default "since a retry can store an event twice if its first attempt committed." DatabaseSessionService locks app: and user: state rows FOR UPDATE on Postgres, MySQL and MariaDB: "unordered writers drop each other's keys." Breaking: McpInstructionProvider "no longer auto-fills prompt arguments from session.state"; "the server's declared argument names are not consulted, so it cannot pick which session values it receives." MCP tool calls retry once when the server reports the session terminated, "so no side effect happened and one retry on a fresh session is safe." Uncaught exception text no longer reaches A2A peers or trigger callers. LLM spans gain gen_ai.response.model. DYNAMIC_INSTRUCTION_ROUTING on by default moves tool-contributed instructions out of system_instruction. Live mode: "# TODO: support request confirmation in live." @google/adk has nothing after 2.5.0.

**What changed.** The record of a write can now arrive after the write or not at all if you opt into buffering; an MCP server can no longer name a state key and receive it; a retry rule rests on an assumption about the server; and the "system prompt" you log no longer contains what the tools contributed.

**What to change.** Keep audit-critical sessions off the buffered service or flush before every irreversible call; pass MCP prompt arguments explicitly and audit what was sent; confirm your EHR-facing MCP server rejects an unknown session id before dispatch; log the user-role instruction message as part of the prompt record.

[Read the mechanism](https://zkumar.github.io/ai-velocity-weekly/issue-12/details.html)

> **Architect signal.** Three frameworks attached a name to something that used to float, an approval to its agent, an argument set to its approval, an instruction to its origin. Each name is only as good as the code that checks it on the way back in.

## A Rejection With a Mark, a Purge That Finally Purges, a Hook That Stops Firing, and an Advisory for the Client Side

Four changes to what a refused or abandoned action leaves in the record. Read from changelogs, wheel and tarball diffs and advisories.

### The tool message a human's rejection produces now carries lc_source hitl_interrupt_decision, and REMOVE_ALL_MESSAGES on a DeltaChannel, a silent no-op for three releases, now clears the history

*Langchain 1.5.2 · Langgraph 1.2.22 To 1.2.24 · Deepagents 0.7.38 To 0.7.41* · docs

langchain 1.5.2 (18 Nov), one file: _answer_message, "The message the model gets in place of the tool's result", now passes through add_notification_metadata(source="hitl_interrupt_decision", data={"decision": ...}); langchain-core 1.8.4 admits a ToolMessage to that helper; the JS langchain 1.6.7 mirrors it, "marked with the decision so clients can tell it apart from real tool output." Caveat in the helper: "Anyone who can send input to a thread can set these keys. Don't use them to decide whether to trust a message." approve and edit are not tagged. langgraph 1.2.24 (20 Nov): _messages_delta_reducer handles RemoveMessage(id=REMOVE_ALL_MESSAGES), which 1.2.21 to 1.2.23 dropped because the sentinel was not in the index, and treats a stored None blob as empty; deepagents 0.7.41 deletes its private reducer, which had handled the sentinel, and pins langgraph>=1.2.24. 1.2.23: CONFIG_KEY_READ_STATE "so a graph running inside a Send task never reads its parent's state"; prebuilt 1.1.3 makes a middleware's state override reach runtime.state. 1.2.22: subgraphs=True message handlers now see a child invoked on its own thread. langchain-core 1.8.1: langsmith_gateway(), "a model cannot send the gateway key to another host." deepagents 0.7.38 drops ls, glob and grep results that resolve through a symlink outside an approved scope. JS 1.6.7, breaking: configurable.model can no longer swap the model at invoke time by default.

**What changed.** A checkpoint store can be queried for writes a human refused without parsing text, though the tag is not a trust boundary; a retention step that was meant to clear PHI from a delta-backed thread did nothing on three releases; and a redaction applied before a write tool now covers both views of state.

**What to change.** Join on lc_source but keep your own approval table as the authority; if you adopted DeltaChannel this autumn, check which threads your purge step never cleared on 1.2.21 to 1.2.23; pin 1.2.24 under deepagents; re-test any per-request model selection in JS.

[Read the mechanism](https://zkumar.github.io/ai-velocity-weekly/issue-12/details.html)

### Sandboxed commands follow the permission flow, managed hook denials reach OpenTelemetry, PostToolUse stops firing for refused calls, and a hook that errors is fail-open unless onFailure is block

*Claude Code 2.1.325 To 2.1.329 · Claude Agent Sdk 0.2.182 To 0.2.186* · docs

2.1.325 (13 Nov): "Changed sandboxed Bash commands to follow the normal permission flow by default; set sandbox.autoAllowBashIfSandboxed: true to keep running them without prompts"; scheduled tasks "ask before running a skill that declares allowed-tools or hooks". 2.1.326 (16 Nov): "Changed some tool calls in bypass permissions mode to ask for approval, or be denied where no one can be asked"; HIPAA-configured organisations "start in auto mode by default; disableAutoMode turns it off", with "the server-side classifier now checks actions"; "Fixed PreToolUse hooks in managed settings leaving no OpenTelemetry tool_decision event or permission_denials entry when they refused a direct tool call". 2.1.328 (18 Nov): "Changed managed PostToolUse hooks to no longer fire for calls refused before they ran: no log entry, rewrite, block or stop there"; onFailure: block for mcp_tool hooks; CLAUDE_CODE_DISABLE_DEFERRED_TOOL_RESUME. 2.1.329 (19 Nov): a PreToolUse hook that errors "no longer refuses a script's tool call ... set "onFailure": "block" on a command, HTTP or MCP tool hook that must refuse"; TS SDK warnings hook_no_verdict and managed_hooks_not_loaded. SDK 0.2.184: PermissionUpdate omitted ruleContent when None, because Claude Code "rejects an update ... whose ruleContent is null, and then ignores every update in the same response"; before it, every rule an approver echoed from a whole-tool suggestion was silently unsaved. Retention page: "Claude Code is not covered under HIPAA readiness."

**What changed.** Two assumptions unattended runs made are gone, a sandboxed command needing no approval and bypass mode being absolute; a refusal that reached your PostToolUse log no longer does and now lives in the tool_decision OTel event; and the hook default is stated as fail-open.

**What to change.** Move the log of record for refusals from PostToolUse to the OTel tool_decision stream; set onFailure block on every hook that guards a write and alert on hook_no_verdict; set defaultMode deliberately in managed settings for HIPAA-configured organisations; treat every "rule saved" by an approver on SDK 0.2.183 or earlier as unsaved.

[Read the mechanism](https://zkumar.github.io/ai-velocity-weekly/issue-12/details.html)

### The MCP Python SDK's OAuth client could send its credentials to an authorization server the MCP server chose, published 19 November and fixed in September, and the fix is incomplete without issuer=

*Mcp Python Sdk Advisory · Fastmcp 4.2.0 To 4.2.3 · Nemo Guardrails 0.25.0 · A2A 1.3.1* · docs

GHSA-qx49-fqc8-xw99, CVE-2026-115563, published 19 Nov 22:45 UTC for PyPI mcp: "OAuth client could send credentials to an authorization server chosen by the MCP server"; affected 1.9.1 to 1.30.0 and 2.0.0a1 to 2.2.0, both fixed 7 Sep; "the authorization server metadata issuer was not validated on every discovery path, and stored or pre-provisioned client credentials were not bound to the authorization server they belong to"; "If you use ClientCredentialsOAuthProvider or PrivateKeyJWTOAuthProvider, upgrading changes nothing until you also pass issuer=". fastmcp 4.2.1 (17 Nov), a security patch: JWTs rejected before nbf, "Keep provider required_scopes when a custom token_verifier is passed", "Add issuer binding to OAuth pre-registered clients", consent per redirect URI and scope set; 4.2.0 requires Python 3.11; 4.2.3 adds opt-in parent_task_spans. No MCP specification or SDK release; next specification 30 March 2027. nemoguardrails 0.25.0 (19 Nov): "a hooks server for pre-tool-use checks", "tool and argument allowlists and blocklists, with model-free policy", CEL per-argument checks, and "Refuse hooks-server allowlists without an explicit allow_unlisted_tools choice". a2a-sdk 1.3.1: "prevent failed cancel from overwriting terminal task state", "record FAILED when a task's terminal save fails".

**What changed.** The agent as an MCP client, which is its role against every EHR-side server you did not write, had a credential-routing hole for fourteen months with a fix that needs a parameter; a proxy that silently dropped required scopes under a custom verifier no longer does; and a deterministic allowlist can now sit in front of a tool without a judge model.

**What to change.** Pin mcp at or above 1.30.0 or 2.2.0 in every lock, pass issuer= on machine-credential providers, clear stored registrations once and rotate anything that touched an untrusted server; re-test scope enforcement on fastmcp proxies with custom verifiers; put the NeMo hooks server in front of write tools with allow_unlisted_tools false.

[Read the mechanism](https://zkumar.github.io/ai-velocity-weekly/issue-12/details.html)

> **Architect signal.** A refusal is only evidence if it lands somewhere that outlives the run. This week one framework added a landing place, one fixed a purge that never ran, and one removed a hook from the path. Audit the path, not the policy.

## Three Launches Into Existing Price Points, a Second-Place Medical Score at $195, and a Promotion That Ends in Ten Days

4,000 input and 500 output tokens per document, list prices read 20 November. Artificial Analysis is still at Intelligence Index v5.0.1; scores do not compare with Issues 01 to 08.

### GPT-6.2 Astra enters at 62 and Gemini 4 Neon at 61 behind Fable 5.2's 65, and Neon takes second place on the medical index at 60 while Astra's medical score is 57

*Artificial Analysis · Intelligence Index V5.0.1 · Healthcare & Medical Index, 20 November*

No methodology entry 13 to 20 Nov; every page prints v5.0.1. Readable scores: Fable 5.2 65, GPT-6.2 Astra 62 (max and xhigh; high 60, medium 57, low 46), Neon 61 (xhigh; high 60), Carbon 60, Opus 5.5 59, GPT-6.2 Sol 57 (max; xhigh 56), Astra 57, Sonnet 5.5 55, GPT-6.1 Sol 55, Hydrogen 54, Terra 51, Argon 50, Fable 5.1 49, Kimi K3.1 Pro 46, Qwen4 Max 43, Haiku 5.5 36, Grok 4.7 35, DeepSeek V4.1 Flash 33, Gemini 3.8 Flash 31, Luna 28, Mistral Large 4 26, Kimi K3 17. Healthcare & Medical, 28 of 122 models in the default view: Fable 5.2 65, Neon 60, Opus 5.5 58, Carbon 57, GPT-6.2 Astra 57, Sonnet 5.5 54, Astra 54, Hydrogen 53, GPT-6.2 Sol 53, Kimi K3.1 Pro 52, GPT-6.1 Sol 52, Argon 51, Fable 5.1 51. Deprecated on their AA pages and hidden from the default leaderboard: GPT-6 Astra, GPT-6.1 Sol, Fable 5.1, Gemini 3.8 Flash, Kimi K3. HealthBench Professional: Fable 5.2 67.7%, GPT-6 Astra 66.0%, GPT-6.1 Sol 65.1%; no score yet for the GPT-6.2 pair or Neon.

**What changed.** The top of both indexes did not move, the second place on the medical index did, and five rows in this table are now models their scorer calls deprecated.

**What to change.** Put Neon into any extraction shortlist beside Carbon before 1 December, when Carbon's price doubles; do not read GPT-6.2 Astra's index parity with Fable 5.2 as medical parity, since the medical index puts eight points between them; re-check any pinned id against the deprecated list.

[Read the mechanism](https://zkumar.github.io/ai-velocity-weekly/issue-12/details.html)

### GPT-6.2 Astra and Sol land at exactly the Fable 5.2 and $130-tier prices, Gemini 4 Neon at 3/15 with no promotional clock, Qwen4 Max at 1.50/4.50 with no cached price, and the Nebius page now returns 404

*23 Rows, Read 20 Nov · Openai, Google And Alibaba Price Pages*

GPT-6.2 Astra 8 / 40 / 0.40, $520.00, the same list price as Claude Fable 5.2 with twice the cache-read rate; GPT-6 Astra stays on the page at 10 / 50 / 1.00, $650.00. GPT-6.2 Sol 2 / 10 / 0.10, $130.00, the seventh model in that tier. Gemini 4 Neon 3 / 15 / 0.15, $195.00, GA 18 Nov in the Gemini API changelog, no scheduled change; Carbon and Argon remain 2 / 10 / 0.10 "through November 30, 2026" and 4 / 20 / 0.20 from 1 Dec, $260.00. Qwen4 Max 1.50 / 4.50 on the Singapore deployment, $82.50 uncached, cache cell blank. OpenAI's two-hour and eight-hour background windows are 30% and 40% below Standard on four models, a different workload from this table. gpt-oss-120b on Nebius unverified for a second week: the price page returns 404, the catalogue 403. Deprecated rows kept at their printed prices. All other rows unchanged.

**What changed.** Four new rows and no price cut, two of the new rows priced to the cent against incumbents; the cheapest open row has now lost both of its source pages; and a ten-day promotional window sits between this table and the December budget.

**What to change.** Re-price on 1 December before any budget conversation, with Neon at $195 against a $260 Carbon; keep the Nebius row out of validation files until a vendor page is readable; price background-window work as its own line, not a discount on this table.

[Read the mechanism](https://zkumar.github.io/ai-velocity-weekly/issue-12/details.html)

> **Architect signal.** Two vendors priced their launches to match a rival to the cent and let the medical index tell them apart. The index is now doing the work the price list used to, so record the index version beside every price you file.

## Gates That Leak Both Ways, Idempotency That Is Not Recovery, and a Warning That Left 70% of Answers Wrong

A measurement of approval gates across frameworks and workflow tools, a fault-injection study of crash recovery, a reversibility registry over MCP tools, and an enforcement-versus-warning result for silent API failures. Numbers are the authors' own, from the abstracts.

### Four of 59 workflows executed after Reject and 336 of 672 CrewAI approvals were lost on restore, while a prior-authorisation sandbox saw deficient profiles withheld correctly in 0% to 17% of first runs

*Auditable Authorization · 2611.19237 · Hard To Halt · Medrxiv 2026.06.16.26355782*

Auditable Authorization: three models, five prompt arms, four runtime approval designs, two framework replays, 100 public workflow sources, scored on "exact traces, and native business-state witnesses". "The paired model panel leaves seven of 300 approvals unfinished despite zero denied effects; parallel confirmation loses an approved branch in three tasks per model, restoration omits 336/672 CrewAI approvals, and four of 59 comparable n8n workflows execute after Reject." Engineered tasks. Hard to Halt, a June preprint revised 16 Nov: a simulated payer portal and a synthetic EHR of 836 profiles; task completion 95.5%, 93.7% and 56.1% across three older models; correct withholding of deficient profiles 0%, 17.3% and 5.2% in the first run; "only 18.0-48.0% of tasks yielded identical outcomes across all three runs"; without scaffolding one model flagged 91.3% of deficient profiles "but also halted on all compliant profiles."

**What changed.** Approval gates fail in both directions and the failures are framework-specific; a submission agent given a submit button submits, and single-run evaluations of it sit inside run-to-run noise.

**What to change.** Test every gate both ways, rejected writes that executed and approved writes that did not, against the native side effect; split eligibility from submission into a step that cannot submit; require run-to-run agreement before trusting an evaluation.

[Read the mechanism](https://zkumar.github.io/ai-velocity-weekly/issue-12/details.html)

### Disabling reconciliation left 100 of 100 post-effect crash outcomes ambiguous despite no duplicates, and a read-versus-write proxy caught 18 of 29 attack-positive actions against 29 for a reversibility class

*Idempotency Is Not Recovery · 2611.23353 · Reversibility Classes · 2611.22075*

Idempotency Is Not Recovery: 7,513 trials from 96 captured model responses over 24 cases, with a target-side oracle. "In 200 known original crash and replay pairs, the full configuration recorded 0/200 repeated effects versus 117/200 for each simpler baseline. A ledger-related ablation had 170/170 orphaned effects versus 0/170 ... Disabling reconciliation left 100/100 known post-effect crash outcomes ambiguous despite no observed duplicates." About one-seventh of fail-open throughput. Reversibility Classes: a registry over "536 tools across 20 MCP servers"; "native annotation mapping differs from draft registry labels for 118 of 481 comparable tools"; "the implemented session guard gates the associated action in all 29 attributable attack-positive runs, compared with 18 for a read/write proxy, while adding nine approval points across 1,209 benign runs." One AI-assisted reviewer. Both synthetic.

**What changed.** An idempotency key without a pre-dispatch ledger and post-crash reconciliation leaves the outcome unknowable, which is the condition the lab's sealed confirmation leaves you in; and an MCP server's own reversibility annotation disagreed with an independent registry on a quarter of comparable tools.

**What to change.** For every consequential tool require authorisation, a ledger write before dispatch, a destination-enforced idempotency key and reconciliation after a crash; gate on a declared, argument-sensitive reversibility class with prior-state capture, not on read-versus-write, and do not take the server's annotation as the class.

[Read the mechanism](https://zkumar.github.io/ai-velocity-weekly/issue-12/details.html)

### Harness enforcement cut wrong answers on silent API failures from 74.0% to 1.7% where the same check as a warning left 70.1% wrong, and submission-time filtering removed over 96% of unauthorised disclosures

*Silentguard · 2611.20595 · Gapleak · 2611.22223 · State-Transfer Auditing · 2611.23346*

SilentGuard: "silent failures in 11 of 15 public research APIs, with counts inflated up to 691 times ... Across 7 open models, SilentGuard cuts wrong answers on its target faults from 74.0% to 1.7%, with no loss on fault-free tasks. On three frontier models they fall from 70.2% to 0.5%. A warning from the same check leaves 70.1% wrong, so enforcement is the key." Real public APIs, non-clinical. GapLeak: three web-agent frameworks and six models including a healthcare scenario, no injection; "an average unauthorized disclosure of approximately 37%"; "eliminating [the information gap] reduces disclosure by more than 50%"; "submission-time verification ... eliminating over 96% of unauthorized disclosures while preserving task success." State-Transfer Auditing: a reference middleware on "240 multi-step fault-injection trajectories" whose transfer records "catch cross-transfer violations missed by lifecycle and tool-only logs"; failure classes named include "context compaction dropping user constraints" and "memory consolidation stripping source authority"; no rates in the abstract.

**What changed.** A check the model is told about does not work and a check that withholds the value does; an agent closing a gap in a form reaches for data it was not given; and the events that break an audit trail, compactions, memory writes and rollbacks, are invisible to a tool-only log.

**What to change.** Enforce cardinality, filter-echo and date-range invariants in the harness and withhold failing results; add a deterministic submission-time filter over every outbound field against the authorised scope; log each state transfer as its own hash-chained audit point.

[Read the mechanism](https://zkumar.github.io/ai-velocity-weekly/issue-12/details.html)

> **Architect signal.** Four measurements agree that the model is not where the control goes. A warning to the model, a tool's own annotation and a prompt-level policy all lost to a check in the harness, which is where this week's framework changes moved too.

## Mechanism of the week: The confirmation the client walked away from, sealed as aborted, and answered anyway

*Google Adk 2.15.0 · Scripted Basellm, 2.14.1 Against 2.15.0, No Model Key*

A ward agent asks a pharmacist to confirm an order while a sibling agent's lookup is still running. The client streaming the run is cancelled, as a server handler is when the browser drops, or sets abort_signal. On 2.14.1 the cancel seals the lookup, the order and the confirmation with "Invocation was aborted by client."; on 2.15.0 the lookup alone is sealed and the confirmation stays open. Then the pharmacist answers on the next turn: in every case the response is accepted and the order is written, sealed or not. Second check: three session and telemetry defects closed in 2.15.0.

**3 → 1** calls sealed when the client dropped, 2.14.1 against 2.15.0 · **4 / 4** sealed or open confirmations accepted next turn, order written · **3 → 0** session and telemetry defects, 2.14.1 against 2.15.0

**What changed.** In utils/_runner_utils.py the lifecycle now reads "calls an open interrupt still waits on stay unsealed so the invocation can resume", with a _guarded_call_ids() that names the confirmation, the call it was raised for and its branch, passed to synthesize_abort_events as keep_open. The new index in events/_interrupts.py treats a synthetic error response as a seal, but it serves workflow resume, not the function-call matcher that runs the tool: a response carrying the sealed request's id is accepted on both releases. Also closed in 2.15.0: a stored event aliased the caller's object (apixaban 5 mg became 50 mg in the record after the caller edited its copy), after_timestamp dropped events that arrived out of order (1 of 2 returned), and safe_json_serialize exported a bearer token held in an AuthCredential.

**Move.** Take 2.15.0 for the dropped-client fix and the three defects. Then write the line the runtime lacks: before forwarding a confirmation response, look up its request id in the session and refuse it when a synthetic error response with that id is already there, logging the refusal. Treat INVOCATION_ABORTED on a confirmation as a revocation in your own approval table. Keep approval-gated tools off Live agents. Do not wrap audit-critical sessions in BufferedSessionService without an explicit flush before each irreversible call.

[Open the lab package](https://github.com/zkumar/ai-velocity-weekly/tree/main/issue-12/lab)

> **Architect signal.** The runtime now knows a dropped client from a client that stopped. It still does not know that a question it stamped as aborted should stay unanswered. The record says one thing, the next turn does another, and the system of record follows the next turn.

## What the architects shipped

- **Hhs And Cms.** The HIPAA Privacy Rule final rule (19 Nov), 91 FR 74848, slide 10. CRUSH, CMS-6098-P (19 Nov), 91 FR 74680, comments to 19 January: states should apply "automated prepayment claims edits that take into consideration EVV data", addressing fraud "using technology, data analytics, and automated systems"; no AI or agent language. A 20 November correction fixes an OMB control number in a 13 November collection notice. No correction to CMS-1848-F.
- **Openai.** GPT-6.2 Astra and Sol (17 Nov), slide 06, with "Tool calling requires the Responses API" and a changed rule for "how the Responses API preserves reasoning when you edit a conversation's prefix"; 2h and 8h background windows at 30% and 40% below Standard. openai-agents 0.25.0 and openai-python 3.51.0 to 3.57.0, slide 04. From the news feed, article pages unreadable: ChatGPT for Healthcare with "computer-use agents, improved clinical answers, and new healthcare plugins" (16 Nov), "Inside the Codex sandbox" (18 Nov), ChatGPT Wallet with purchases "with user approval" (13 Nov).
- **Google.** google-adk 2.15.0 (20 Nov), slides 04 and 08, and google-genai 3.4.0 to 3.6.1. Gemini 4 Neon general availability (18 Nov), slide 06, this time in the Gemini API changelog, whose newest entry is 19 November. The Gemini Enterprise Agent Platform adds a Deferred tier for ADK agents at a 50% discount and Neon's durable implicit caching with cache writes "billed at 1.25x ... starting January 12, 2027"; no Agent Gateway, Memory Bank, MCP or A2A entry. No health post on research.google or blog.google in the window.
- **Anthropic.** Claude Code 2.1.325 to 2.1.329 and claude-agent-sdk 0.2.182 to 0.2.186, slide 05; the Python changelog still ends at 0.2.178. anthropic 2.9.0 to 2.11.0 add an Admin API for Claude Code managed settings scoped by RBAC group with version tokens and a billing_policy parameter. The retention page states that Claude Code and hosted Managed Agents are outside HIPAA readiness and that self-hosted Managed Agents is the only ZDR-eligible variant. The newsroom's items in the window are corporate announcements, not technical output. No model or price change.
- **Microsoft, Nvidia And Hugging Face.** Microsoft shipped no package: agent-framework-core 1.26.0, Microsoft.Agents.AI 1.28.0, semantic-kernel 1.47.0 and Microsoft.SemanticKernel 1.82.0 all predate the window, and every raw path under microsoft/agent-framework returned 404 to the build machine; Ignite announcements were not read from a primary page. nemoguardrails 0.25.0 (19 Nov), slide 05; no NeMo Agent Toolkit release. transformers 5.23.0 (13 Nov) with release notes on GitHub only; smolagents unchanged since May; the Hub was not swept for medical models this run.
- **Hl7, Fda And Epic.** HL7's package feed: hl7.fhir.uv.rwi-pharma 1.0.0-ballot (13 Nov), hl7.fhir.us.ndh 2.0.0-ballot (17 Nov), hl7.fhir.us.demographic-collect 1.0.0-ballot and hl7.fhir.uv.emedicinal-product-info 2.0.0-ballot (19 Nov); no Da Vinci, SMART or CDS Hooks release. FDA's AI-enabled device list still reads "Content current as of 09/04/2026"; the FDA-2026-N-13135 workshop is 2 to 3 December with comments to 5 January; nothing new from FDA in the Federal Register for the window. open.epic carries nothing dated November.

Nothing in window from the MCP specification or SDKs, Semantic Kernel, LlamaIndex workflows, smolagents, Oracle Health. Anaconda (19 Nov): "Two LiteLLM Attacks and the Checkpoint Your Pipelines Need", title only. Nebius: MLPerf posts and a fine-tuning guide; price pages unreadable. Matt Pocock and Moonshot: nothing dated in the window. Public pages read; no mail connector for the inbox.

> **Architect signal.** The vendors shipped controls this week and the standards bodies shipped ballots; the regulator shipped a deadline. Of the three, only the deadline will still be in force when the next release moves the control again.

## A Published Privacy Rule With a Fifteen-Day Clock and a Sentence About Super Intelligence, a Program-Integrity Proposal, and an Advisory That Names the Agent as the Victim

### Access requests must be answered in no more than 15 calendar days from 19 July 2027, a "personal health application" is defined, and the rule names super intelligence as a permissible way to triage privacy-notice questions provided a person remains reachable

*Hhs · Hipaa Privacy Rule Final Rule, 91 Fr 74848, Published 19 Nov · Rin 0945-Aa00*

Published 19 November at 91 FR 74848 to 74968, effective 19 January 2027, "Persons subject to this regulation must comply with the applicable requirements of this final rule by July 19, 2027." Major provisions: definitions of "electronic health record" and "personal health application", the latter "an electronic application used by an individual to access health information about that individual, which can be drawn from multiple sources" and "not managed, shared, or controlled ... by or primarily for a covered entity"; access "no more than 15 calendar days after receipt of the request (reduced from the current 30 days), with the opportunity for an extension of no more than 30 calendar days"; a right to direct electronic copies of PHI in an EHR to a designated person; posted fee schedules; and a right to discuss the notice of privacy practices, which an entity may meet by implementing "technology, such as super intelligence (SI), in a manner that is compliant with the Privacy and Security Rules, to receive and triage questions from individuals on its NPP, provided that individuals have the option to discuss the NPP with a workforce member". The rule recites the Interoperability and Prior Authorization API deadlines "generally beginning January 1, 2027". No further AI, algorithm or agentic provision. Read from the govinfo text; the Federal Register full-text endpoint refused the build machine.

**Move.** An access-fulfilment agent now has a federal clock: fifteen calendar days, with the request receipt time as the audit anchor, so log receipt as an event with a timestamp you can produce. A "personal health app" is a defined API consumer; if your agent hands PHI to one, record that the app met the definition at the time. The SI sentence is the first in a HIPAA rule to contemplate an AI intermediary for a patient-facing obligation, and its condition is the design: a human path that the triage cannot close.

### CMS proposes that states run automated prepayment claim edits against visit-verification data, and the first advisory for the MCP client side puts the agent on the receiving end of a credential theft

*Cms · Crush, Cms-6098-P, 91 Fr 74680, 19 Nov · Osv · Ghsa-Qx49-Fqc8-Xw99, 19 Nov*

CRUSH, comments to 19 January 2027 at CMS-2026-0826, revises provider enrollment, medical review and investigation provisions across Medicare, Medicaid, CHIP and the Marketplace; on Medicaid electronic visit verification: states should "begin applying automated prepayment claims edits that take into consideration EVV data to stop inappropriate payments on the front-end", "using technology, data analytics, and automated systems"; no AI or agent language, 166 pages. GHSA-qx49-fqc8-xw99 for the MCP Python SDK: "the authorization server metadata issuer was not validated on every discovery path, and stored or pre-provisioned client credentials were not bound to the authorization server they belong to"; a malicious server "would then receive the client_secret, authorization code and PKCE code_verifier meant for that real server"; fixed in 1.30.0 and 2.2.0 on 7 September; "Not affected: MCP servers built with the SDK; stdio clients; clients that attach their own tokens or headers."; machine-credential providers need issuer= passed to benefit. The FDA-2026-N-13135 docket is unchanged; the AI-enabled device list is unchanged since 4 September.

**Move.** If your agent touches Medicaid claims or EVV data, the edit CMS wants is a deterministic prepayment rule, which is also the kind of check this issue's papers found to work; comment if you have measurements of false positives. For the advisory, inventory every place your agent is an MCP client with machine credentials to a hospital system, pin the SDK, pass issuer=, clear stored registrations and rotate, and add "which authorization server did we send the secret to" to the questions your MCP client logs can answer.

Every dated source for this week is in the long-form edition. The cumulative Radar was not refreshed this week. [Open the Radar](https://zkumar.github.io/ai-velocity-weekly/index.html)

> **Architect signal.** A rule gave the agent a clock, a proposal gave it a deterministic edit to run, and an advisory made it the party whose credentials were taken. This week's constraint is on the agent as an actor in someone else's system, where most clinical agents run.

---

Full mechanism, code and sources for every card are in the long-form edition. The architect's position on this week's decision is in My Take. The code runs from a clean virtual environment with no API key. Everything is at https://github.com/zkumar/ai-velocity-weekly .
