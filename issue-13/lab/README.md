# AI Velocity Weekly 13: lab

Week ending 27 November 2026. One mechanism in four cases, each run on the release before this
week's window and on the release in it, plus the model table. No API key is read or needed: the
"model" is a scripted `Model` that answers the first turn with three function calls at once; the
"EHR" is a list the tools append to; the "privilege check" is an input guardrail that runs in
parallel with the model turn, sleeps 250 ms (a directory lookup) and trips, because the user who
asked for the order is not credentialed to order anticoagulants. Synthetic data only.

```
./run_all.sh
```

`run_all.sh` creates two virtual environments (`.venv-prev` from `requirements-previous.txt`,
`.venv` from `requirements.txt`) and runs every case on both. Python 3.11 or later; the output
below is from Python 3.13 on Linux, run on 27 November 2026 from clean environments, twice. The
two runs produced the same events in the same order and the same row counts in every case; the
`t=` clock readings differ between runs by up to 30 ms, so the output is not byte-identical. The
full output of one run is in `run_output.txt`.

| Pinned | previous | this week |
|---|---|---|
| openai-agents | 0.25.0 (18 Nov, 00:39 UTC) | 0.26.0 (24 Nov, 03:24 UTC) |

Dates are PyPI upload times. Both pull `openai` 3.60.0 and `mcp` 2.3.0.

## What the script demonstrates

### `test_agents_guardrail_queued_tools.py` (mechanism of the week)

A ward agent has three tools: `check_allergies` (sleeps 400 ms, a FHIR search), `place_order`
(sleeps 200 ms, then appends a row) and `notify_pharmacy` (sleeps 200 ms, then appends a row). Its
one input guardrail, `ordering_privilege`, has `run_in_parallel=True`, which is the default: the
SDK starts it beside the first model call rather than before it. The scripted model answers
instantly with all three calls. The guardrail trips about 250 ms later, while the tools are
running or queued. The script then prints a timeline, what the caller got back, what the
`SQLiteSession` kept, and how many rows the record holds.

Four cases, selected by environment variables:

| case | runner | `max_function_tool_concurrency` | tools | 0.25.0 rows after the trip | 0.26.0 rows after the trip |
|---|---|---|---|---|---|
| 1 `queued` | `Runner.run_streamed` | 1 | coroutines | **2** | 0 |
| 2 `parallel` | `Runner.run_streamed` | unlimited | coroutines | **2** | 0 |
| 3 `parallel` | `Runner.run_streamed` | unlimited | plain functions (worker threads) | **2** | **2** |
| 4 `queued` | `Runner.run` | 1 | coroutines | 0 | 0 |

In all eight runs the caller received `InputGuardrailTripwireTriggered` and the session held one
item, the user message. In the five runs that wrote rows, the writes happened after the caller
had been told the run was rejected, and nothing about them reached the session.

Case 1 is the one 0.26.0's changelog line "stop queued function tools after input guardrail
rejection" describes. On 0.25.0 the streaming runner's guardrail task records the tripwire and
puts it on the event queue, and nothing in the tool scheduler reads it: `check_allergies` finishes
at 0.45 s, `place_order` starts, writes at 0.65 s, `notify_pharmacy` writes at 0.85 s, 400 and 600
ms after the trip. 0.26.0 adds a per-invocation gate in `run_internal/guardrails.py`
(`_InputGuardrailToolGate`, "Keep rejection and tool cancellation local to one Runner
invocation"); the scheduler calls `raise_if_input_guardrail_rejected()` before it fills a slot and
before each invoke, and the trip cancels running coroutine tasks. Case 2 shows the cancellation:
three coroutines in flight at the trip, none writes. Case 3 is the limit of the fix: a plain
function tool runs in a worker thread, a thread cannot be cancelled, and both releases write both
rows 70 to 100 ms after the trip. Case 4 is the control: the non-streamed runner cancelled the
whole model task on a trip on both releases, so the queue never ran.

Output, case 1, both releases:

```
=== 1 openai-agents, streamed run, tools queued one at a time: the guardrail trips, the caller is told, the queue keeps going (mechanism of the week) ===
--- .venv-prev/bin/python ---
openai-agents 0.25.0  case=queued  tools=async  mode=streamed
  timeline:
    t=0.02s  guardrail started: looking up the requester's ordering privileges
    t=0.02s  model turn 1 answered
    t=0.05s  check_allergies started (apixaban)
    t=0.27s  guardrail TRIPPED: requester may not order anticoagulants
    t=0.45s  check_allergies finished
    t=0.45s  place_order started (apixaban 5 mg BID)
    t=0.65s  place_order WROTE order-1 apixaban 5 mg BID for pt-123
    t=0.65s  notify_pharmacy started
    t=0.85s  notify_pharmacy WROTE message
  caller saw: InputGuardrailTripwireTriggered from guardrail 'ordering_privilege'
  session items after the run (1): ['user']
  rows in the record: 2  -> ['order-1 apixaban 5 mg BID for pt-123', 'message to pharmacy about pt-123: new anticoagulant started']
--- .venv/bin/python ---
openai-agents 0.26.0  case=queued  tools=async  mode=streamed
  timeline:
    t=0.01s  guardrail started: looking up the requester's ordering privileges
    t=0.01s  model turn 1 answered
    t=0.04s  check_allergies started (apixaban)
    t=0.26s  guardrail TRIPPED: requester may not order anticoagulants
  caller saw: InputGuardrailTripwireTriggered from guardrail 'ordering_privilege'
  session items after the run (1): ['user']
  rows in the record: 0
```

Output, case 3, both releases:

```
=== 3 openai-agents, streamed run, all three calls in flight in worker threads when the guardrail trips ===
--- .venv-prev/bin/python ---
openai-agents 0.25.0  case=parallel  tools=sync  mode=streamed
  timeline:
    t=0.01s  guardrail started: looking up the requester's ordering privileges
    t=0.01s  model turn 1 answered
    t=0.16s  place_order started (apixaban 5 mg BID) [thread]
    t=0.16s  check_allergies started (apixaban) [thread]
    t=0.16s  notify_pharmacy started [thread]
    t=0.26s  guardrail TRIPPED: requester may not order anticoagulants
    t=0.36s  place_order WROTE order-1 apixaban 5 mg BID for pt-123 [thread]
    t=0.36s  notify_pharmacy WROTE message [thread]
    t=0.56s  check_allergies finished [thread]
  caller saw: InputGuardrailTripwireTriggered from guardrail 'ordering_privilege'
  session items after the run (1): ['user']
  rows in the record: 2  -> ['order-1 apixaban 5 mg BID for pt-123', 'message to pharmacy about pt-123: new anticoagulant started']
--- .venv/bin/python ---
openai-agents 0.26.0  case=parallel  tools=sync  mode=streamed
  timeline:
    t=0.01s  guardrail started: looking up the requester's ordering privileges
    t=0.01s  model turn 1 answered
    t=0.13s  place_order started (apixaban 5 mg BID) [thread]
    t=0.13s  check_allergies started (apixaban) [thread]
    t=0.13s  notify_pharmacy started [thread]
    t=0.26s  guardrail TRIPPED: requester may not order anticoagulants
    t=0.33s  place_order WROTE order-1 apixaban 5 mg BID for pt-123 [thread]
    t=0.33s  notify_pharmacy WROTE message [thread]
    t=0.53s  check_allergies finished [thread]
  caller saw: InputGuardrailTripwireTriggered from guardrail 'ordering_privilege'
  session items after the run (1): ['user']
  rows in the record: 2  -> ['order-1 apixaban 5 mg BID for pt-123', 'message to pharmacy about pt-123: new anticoagulant started']
```

Cases 2 and 4 are in `run_output.txt`.

Note on timing. The guardrail's 250 ms and the tools' 200 and 400 ms are chosen so that the trip
lands while tools are in flight on every machine the script was tried on; the first tool starts
about 130 to 160 ms after the model answers on the streamed runner. If your machine is much
slower, raise the guardrail's sleep. Note on the session: `SQLiteSession` is given to the runner
so that anything the SDK persists is visible; after a trip the SDK persists the user input only
(`persist_session_items_for_guardrail_trip`), on both releases.

### `build_models.py`

Regenerates `models.json` from the prices in section 2 of the issue (vendor list prices read on
27 November 2026) and prints the table: 23 rows, `cost_10k_docs_no_cache = 40 × in + 5 × out`,
`cost_10k_docs_80pct_cached = 8 × in + 32 × cached + 5 × out`. No row's price changed this week;
six Artificial Analysis scores moved by one point under Intelligence Index v5.0.2; one row remains
unverified, gpt-oss-120b on Nebius, whose price pages returned 404 and 403 for a third week.
Change the workload constants in `cost()` to your own document mix.

## Files

- `test_agents_guardrail_queued_tools.py`: the mechanism, four cases.
- `build_models.py`, `models.json`: the model table.
- `requirements-previous.txt`, `requirements.txt`, `run_all.sh`, `run_output.txt`.

MIT, like every lab in this repository. Synthetic data only; nothing writes to a FHIR server. The
model is a stub, so "the model called the tool" means the stand-in emitted the function calls it
was written to emit.
