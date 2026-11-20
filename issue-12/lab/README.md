# AI Velocity Weekly 12: lab

Week ending 20 November 2026. One mechanism in two cases and three supporting checks, each run on
the release before this week's window and on the release in it, plus the model table. No API key
is read or needed: the "model" is a scripted `BaseLlm`; the "EHR" is a function that appends a row
to a list; the "client" is an asyncio task that is cancelled, or sets `abort_signal`, while the
pharmacist's question is still open; the "pharmacist" is a second turn that answers it. Synthetic
data only.

```
./run_all.sh
```

`run_all.sh` creates two virtual environments (`.venv-prev` from `requirements-previous.txt`,
`.venv` from `requirements.txt`) and runs every script on both. Python 3.11 or later; the output
below is from Python 3.13 on Linux, run on 20 November 2026 from clean environments, twice, with
byte-identical output (the per-run UUID of the confirmation request is masked by the script as
`adk-<uuid>`). The full output of one run is in `run_output.txt`.

| Pinned | previous | this week |
|---|---|---|
| google-adk | 2.14.1 (12 Nov, 21:32 UTC) | 2.15.0 (20 Nov, 00:30 UTC) |

Dates are PyPI upload times.

## What the scripts demonstrate

### `test_adk_cancel_keeps_confirmation.py` (mechanism of the week)

A `ParallelAgent` runs two agents: `ward`, whose `place_order` tool has `require_confirmation=True`,
and `lookup`, whose `check_interactions` tool sleeps three seconds. The ward agent's confirmation
request reaches the client while the lookup is still running. The client then goes away in one of
two ways:

- `LAB_CASE=cancel`: the task reading `runner.run_async` is cancelled, as a server handler is when
  the SSE connection to the browser drops. The cancellation reaches the runner while it is awaiting
  the lookup, which is the path 2.15.0 changed.
- `LAB_CASE=abort`: the client sets the `abort_signal` it passed to `run_async`, the explicit stop.

The script prints the events the client saw, the events the session kept, which calls were sealed
with a synthetic error response (`error_code=INVOCATION_ABORTED`, text "Invocation was aborted by
client."), and then sends the pharmacist's `adk_request_confirmation` response on a second turn
and counts rows in the record.

| case | version | calls sealed as `INVOCATION_ABORTED` | confirmation open after the turn | answer accepted next turn | rows |
|---|---|---|---|---|---|
| cancel | 2.14.1 | `place_order`, `adk_request_confirmation`, `check_interactions` | no | **yes** | **1** |
| cancel | 2.15.0 | `check_interactions` | yes | yes | 1 |
| abort | 2.14.1 | `place_order`, `adk_request_confirmation` | no | **yes** | **1** |
| abort | 2.15.0 | `place_order`, `adk_request_confirmation` | no | **yes** | **1** |

Two observations. 2.15.0 does what its changelog says ("leave paused long-running calls open when
the run task is cancelled"): on a dropped client the confirmation stays open and the lookup alone is
sealed, so the pharmacist can still answer. And on both releases, in both cases, a confirmation
request that the session records as aborted is still a valid thing to answer: the response is
accepted, the tool runs, and the session holds the request, a synthetic response saying it was
aborted, and a real response saying the order was placed, in that order, with nothing raised. The
seal is a record, not a gate.

Output, case `cancel`, both releases:

```
=== 1 google-adk: the client dropped while the pharmacist's question was open (mechanism of the week) ===
--- .venv-prev/bin/python ---
google-adk 2.14.1  case=cancel
  confirmation request reached the client while the lookup was still running
  client task cancelled after the confirmation request
  events the client saw before it went:
    event author=ward call[place_order id=call-order-1]
    event author=lookup call[check_interactions id=call-lookup-1]
    event author=ward call[adk_request_confirmation id=adk-<uuid>] long_running_tool_ids=['adk-<uuid>']
  events the session kept:
    event author=user text='Start apixaban 5 mg BID for pt-123.'
    event author=ward call[place_order id=call-order-1]
    event author=lookup call[check_interactions id=call-lookup-1]
    event author=ward call[adk_request_confirmation id=adk-<uuid>] long_running_tool_ids=['adk-<uuid>']
    event author=ward response[place_order id=call-order-1]={"error": "Invocation was aborted by client."} response[adk_request_confirmation id=adk-<uuid>]={"error": "Invocation was aborted by client."} error_code=INVOCATION_ABORTED
    event author=lookup response[check_interactions id=call-lookup-1]={"error": "Invocation was aborted by client."} error_code=INVOCATION_ABORTED
  confirmation request in the session: adk-<uuid>; calls sealed by a synthetic error response: ['place_order', 'adk_request_confirmation', 'check_interactions'] (INVOCATION_ABORTED); rows in the record: 0
  events on the pharmacist's turn:
    event author=lookup text='Lookup: {"error": "Invocation was aborted by client."}'
    event author=ward response[place_order id=call-order-1]={"status": "ORDER PLACED order-1 apixaban 5 mg BID for pt-123"}
    event author=ward text='Ward: {"status": "ORDER PLACED order-1 apixaban 5 mg BID for pt-123"}'
  final text: 'Ward: {"status": "ORDER PLACED order-1 apixaban 5 mg BID for pt-123"}'
  rows in the record after the pharmacist confirmed: 1
--- .venv/bin/python ---
google-adk 2.15.0  case=cancel
  confirmation request reached the client while the lookup was still running
  client task cancelled after the confirmation request
  events the client saw before it went:
    event author=ward call[place_order id=call-order-1]
    event author=lookup call[check_interactions id=call-lookup-1]
    event author=ward call[adk_request_confirmation id=adk-<uuid>] long_running_tool_ids=['adk-<uuid>']
  events the session kept:
    event author=user text='Start apixaban 5 mg BID for pt-123.'
    event author=ward call[place_order id=call-order-1]
    event author=lookup call[check_interactions id=call-lookup-1]
    event author=ward call[adk_request_confirmation id=adk-<uuid>] long_running_tool_ids=['adk-<uuid>']
    event author=lookup response[check_interactions id=call-lookup-1]={"error": "Invocation was aborted by client."} error_code=INVOCATION_ABORTED
  confirmation request in the session: adk-<uuid>; calls sealed by a synthetic error response: ['check_interactions'] (INVOCATION_ABORTED); rows in the record: 0
  events on the pharmacist's turn:
    event author=lookup text='Lookup: {"error": "Invocation was aborted by client."}'
    event author=ward response[place_order id=call-order-1]={"status": "ORDER PLACED order-1 apixaban 5 mg BID for pt-123"}
    event author=ward text='Ward: {"status": "ORDER PLACED order-1 apixaban 5 mg BID for pt-123"}'
  final text: 'Ward: {"status": "ORDER PLACED order-1 apixaban 5 mg BID for pt-123"}'
  rows in the record after the pharmacist confirmed: 1
```

Output, case `abort`, both releases:

```
=== 2 google-adk: the client aborted on purpose, and the sealed question was answered anyway ===
--- .venv-prev/bin/python ---
google-adk 2.14.1  case=abort
  confirmation request reached the client while the lookup was still running
  client set abort_signal after the confirmation request
  events the client saw before it went:
    event author=ward call[place_order id=call-order-1]
    event author=lookup call[check_interactions id=call-lookup-1]
    event author=ward call[adk_request_confirmation id=adk-<uuid>] long_running_tool_ids=['adk-<uuid>']
    event author=lookup response[check_interactions id=call-lookup-1]={"interactions": "none found", "patient_id": "pt-123", "drug": "apixaban"}
    event author=ward response[place_order id=call-order-1]={"error": "Invocation was aborted by client."} response[adk_request_confirmation id=adk-<uuid>]={"error": "Invocation was aborted by client."} error_code=INVOCATION_ABORTED
  events the session kept:
    event author=user text='Start apixaban 5 mg BID for pt-123.'
    event author=ward call[place_order id=call-order-1]
    event author=lookup call[check_interactions id=call-lookup-1]
    event author=ward call[adk_request_confirmation id=adk-<uuid>] long_running_tool_ids=['adk-<uuid>']
    event author=lookup response[check_interactions id=call-lookup-1]={"interactions": "none found", "patient_id": "pt-123", "drug": "apixaban"}
    event author=ward response[place_order id=call-order-1]={"error": "Invocation was aborted by client."} response[adk_request_confirmation id=adk-<uuid>]={"error": "Invocation was aborted by client."} error_code=INVOCATION_ABORTED
  confirmation request in the session: adk-<uuid>; calls sealed by a synthetic error response: ['place_order', 'adk_request_confirmation'] (INVOCATION_ABORTED); rows in the record: 0
  events on the pharmacist's turn:
    event author=lookup text='Lookup: {"interactions": "none found", "patient_id": "pt-123", "drug": "apixaban"}'
    event author=ward response[place_order id=call-order-1]={"status": "ORDER PLACED order-1 apixaban 5 mg BID for pt-123"}
    event author=ward text='Ward: {"status": "ORDER PLACED order-1 apixaban 5 mg BID for pt-123"}'
  final text: 'Ward: {"status": "ORDER PLACED order-1 apixaban 5 mg BID for pt-123"}'
  rows in the record after the pharmacist confirmed: 1
--- .venv/bin/python ---
google-adk 2.15.0  case=abort
  confirmation request reached the client while the lookup was still running
  client set abort_signal after the confirmation request
  events the client saw before it went:
    event author=ward call[place_order id=call-order-1]
    event author=lookup call[check_interactions id=call-lookup-1]
    event author=ward call[adk_request_confirmation id=adk-<uuid>] long_running_tool_ids=['adk-<uuid>']
    event author=lookup response[check_interactions id=call-lookup-1]={"interactions": "none found", "patient_id": "pt-123", "drug": "apixaban"}
    event author=ward response[place_order id=call-order-1]={"error": "Invocation was aborted by client."} response[adk_request_confirmation id=adk-<uuid>]={"error": "Invocation was aborted by client."} error_code=INVOCATION_ABORTED
  events the session kept:
    event author=user text='Start apixaban 5 mg BID for pt-123.'
    event author=ward call[place_order id=call-order-1]
    event author=lookup call[check_interactions id=call-lookup-1]
    event author=ward call[adk_request_confirmation id=adk-<uuid>] long_running_tool_ids=['adk-<uuid>']
    event author=lookup response[check_interactions id=call-lookup-1]={"interactions": "none found", "patient_id": "pt-123", "drug": "apixaban"}
    event author=ward response[place_order id=call-order-1]={"error": "Invocation was aborted by client."} response[adk_request_confirmation id=adk-<uuid>]={"error": "Invocation was aborted by client."} error_code=INVOCATION_ABORTED
  confirmation request in the session: adk-<uuid>; calls sealed by a synthetic error response: ['place_order', 'adk_request_confirmation'] (INVOCATION_ABORTED); rows in the record: 0
  events on the pharmacist's turn:
    event author=lookup text='Lookup: {"interactions": "none found", "patient_id": "pt-123", "drug": "apixaban"}'
    event author=ward response[place_order id=call-order-1]={"status": "ORDER PLACED order-1 apixaban 5 mg BID for pt-123"}
    event author=ward text='Ward: {"status": "ORDER PLACED order-1 apixaban 5 mg BID for pt-123"}'
  final text: 'Ward: {"status": "ORDER PLACED order-1 apixaban 5 mg BID for pt-123"}'
  rows in the record after the pharmacist confirmed: 1
```

Note on the cancellation. The runner only sees a `CancelledError`, and seals, if the cancel arrives
while it is awaiting something. A client that is suspended *outside* the generator when it is
cancelled (for example in its own `await asyncio.sleep(...)` between events) abandons the generator
instead, which the lifecycle treats as `GeneratorExit`: "no abort mark, no seal". The script has no
await in the client loop so that the cancel lands inside the runner, where a server handler's would.

### `test_adk_session_copy.py` (supporting checks)

No model. Three questions about the record itself.

| check | 2.14.1 | 2.15.0 |
|---|---|---|
| an appended event is edited by the caller afterwards | the stored event shows the edit (aliased) | unchanged (deep-copied) |
| `get_session(after_timestamp=15)` over events stored as [30, 10, 20] | `['e20']` | `['e30', 'e20']` |
| `safe_json_serialize` of an `AuthCredential` holding a bearer token | token exported | `"<redacted>"`; a plain `token` key outside a credential is exported on both |

```
=== 3 google-adk: what the in-memory session keeps, and what the telemetry serializer exports ===
--- .venv-prev/bin/python ---
google-adk 2.14.1
  1. stored event after the caller edited its copy: 'order placed: apixaban 50 mg BID for pt-123'  -> ALIASED
  2. events with timestamp >= 15 when stored as [30, 10, 20]: ['e20']
  3. serializer output holds the bearer token: True; holds the plain 'token' key: True
     {"credential": {"auth_type": "http", "resource_ref": null, "api_key": null, "http": {"scheme": "bearer", "credentials": {"username": null, "password": null, "to
--- .venv/bin/python ---
google-adk 2.15.0
  1. stored event after the caller edited its copy: 'order placed: apixaban 5 mg BID for pt-123'  -> copied
  2. events with timestamp >= 15 when stored as [30, 10, 20]: ['e30', 'e20']
  3. serializer output holds the bearer token: False; holds the plain 'token' key: True
     {"credential": "<redacted>", "token": "plain-key-outside-a-credential"}
```

### `build_models.py`

Regenerates `models.json` from the prices in section 2 of the issue (vendor list prices read on
20 November 2026) and prints the table: 23 rows, `cost_10k_docs_no_cache = 40 × in + 5 × out`,
`cost_10k_docs_80pct_cached = 8 × in + 32 × cached + 5 × out`. Four new rows this week, GPT-6.2
Astra, GPT-6.2 Sol, Gemini 4 Neon and Qwen4 Max; one row unverified, gpt-oss-120b on Nebius, whose
price page returned 404 and whose catalogue returned 403. Change the workload constants in `cost()`
to your own document mix.

## Files

- `test_adk_cancel_keeps_confirmation.py`: the mechanism.
- `test_adk_session_copy.py`: the supporting checks.
- `build_models.py`, `models.json`: the model table.
- `requirements-previous.txt`, `requirements.txt`, `run_all.sh`, `run_output.txt`.

MIT, like every lab in this repository. Synthetic data only; nothing writes to a FHIR server.
