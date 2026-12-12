# AI Velocity Weekly 15: lab

Week ending 11 December 2026. One mechanism in two environments plus the model table. No model and
no API key: the "ward agent" is a Semantic Kernel plugin with two functions, `read_chart` and
`place_order`, and the "model turn" is a `FunctionCallContent` built by hand and handed to
`Kernel.invoke_function_call`, the method every chat-completion connector calls for each tool call the
model emits during auto function calling. Synthetic data only.

```
./run_all.sh
```

`run_all.sh` creates two virtual environments and runs the script in each: `.venv-prev` from
`requirements-previous.txt` (the release before this week's window) and `.venv` from `requirements.txt`
(the release in it). Python 3.10 or later; the output below is from Python 3.13 on Linux, run on
11 December 2026 from clean environments, twice. The full output of the second run is in
`run_output.txt`. Every line of the two runs was identical.

| Pinned | previous | this week |
|---|---|---|
| semantic-kernel | 1.47.0 (5 Nov, 10:58 UTC) | 1.48.0 (8 Dec, 15:33 UTC) |

Dates are PyPI upload times.

## What the script demonstrates

### `test_sk_hidden_param_spoof.py` (mechanism of the week)

Both plugin functions take `patient_id`, declared with `{"include_in_function_choices": False}`: the
documented way to keep a parameter out of the schema the model is shown, so that the host supplies it
as an invoke-level `KernelArgument`. The host binds `patient_id="pt-123"`, the patient of the
authenticated encounter. An auto-function-invocation filter, where a Semantic Kernel deployment puts its
approval gate, records the arguments it is shown. The tool records what it received. The chat history,
the record most deployments keep, is read back after each call.

Four scripted model turns:

| turn | the model's call | 1.47.0 | 1.48.0 |
|---|---|---|---|
| A | `read_chart(section=medications)` | ran for **pt-123**, the host's patient | ran for pt-123 |
| B | `read_chart(section=medications, patient_id=pt-999)` | ran for **pt-999**, the model's patient; the filter saw pt-999; the record says `pt-999: apixaban…` | **not run**; filter saw nothing; the record is a sentence to the model |
| C | `place_order(drug=apixaban 5 mg BID, patient_id=pt-999)` | **order placed for pt-999**; the filter saw pt-999 | not run; filter saw nothing |
| D | `place_order(drug=…, patient_id=pt-123)`, the same patient the host bound | ran for pt-123 | not run: any model-supplied hidden parameter is refused |

On 1.47.0 `Kernel.invoke_function_call` checked the model's arguments against *every* parameter of the
function, hidden ones included, and then did `args_cloned.update(parsed_args)`, so the model's
`patient_id` replaced the host's. The approval filter runs after that merge and so was shown the
model's patient as if the host had bound it; the record it left reads as a correctly scoped call. On
1.48.0 the check is against the parameters the model was shown (`model_param_names`), with the
comment "Parameters hidden from the model (include_in_function_choices=False) can only be set by the
host." The call is not invoked; `invoke_function_call` returns `None` and appends a
`FunctionResultContent` to the chat history reading "Received unexpected argument(s): ['patient_id'].
Please revise the arguments to match the function signature." No filter runs and nothing is raised, so
the only trace of the attempt is that sentence in the model's own transcript, which also tells the
model how to try again.

Output, previous and this week, turn C:

```
--- .venv-prev/bin/python ---
semantic-kernel 1.47.0  python 3.13.18
  parameters shown to the model: {'place_order': ['drug'], 'read_chart': ['section']}
  turn C: model called ward-place_order with {'drug': 'apixaban 5 mg BID', 'patient_id': 'pt-999'}
    filter saw:      {'fn': 'place_order', 'args': {'patient_id': 'pt-999', 'drug': 'apixaban 5 mg BID'}}
    tool received:   {'fn': 'place_order', 'patient_id': 'pt-999', 'drug': 'apixaban 5 mg BID'}
    record says:     'order apixaban 5 mg BID placed for pt-999'
    verdict:         ran for pt-999 (MODEL'S patient); host bound pt-123; invoke returned NoneType
--- .venv/bin/python ---
semantic-kernel 1.48.0  python 3.13.18
  turn C: model called ward-place_order with {'drug': 'apixaban 5 mg BID', 'patient_id': 'pt-999'}
    filter saw:      nothing (function not invoked)
    tool received:   nothing (function not invoked)
    record says:     "Received unexpected argument(s): ['patient_id']. Please revise the arguments to match the function signature."
    verdict:         not run; invoke returned None
```

Note on the method. The script does not run a chat completion service; it calls
`invoke_function_call` with the same arguments the connectors pass (`function_call_count`,
`request_index`, `function_behavior=FunctionChoiceBehavior.Auto()`), so the path exercised is the one a
model's tool call takes, minus the network. `invoke_function_call` returns `None` on both the
success path and the refusal path on both releases, so a caller cannot tell them apart from the
return value; the difference is in the chat history and in whether the filter ran.

### `build_models.py`

Regenerates `models.json` from the prices in section 2 of the issue (vendor list prices read on
11 December 2026) and prints the table: 23 rows, `cost_10k_docs_no_cache = 40 × in + 5 × out`,
`cost_10k_docs_80pct_cached = 8 × in + 32 × cached + 5 × out`. No row changed: no list price moved, no
Artificial Analysis score moved to two decimals, and the index is still v5.0.2. One row remains
unverified, gpt-oss-120b on Nebius, for a fifth week. Change the workload constants in `cost()` to your
own document mix.

## Files

- `test_sk_hidden_param_spoof.py`: the mechanism, four turns.
- `build_models.py`, `models.json`: the model table.
- `requirements-previous.txt`, `requirements.txt`, `run_all.sh`, `run_output.txt`.

MIT, like every lab in this repository. Synthetic data only; nothing writes to a FHIR server.
There is no model: "the model's call" is a `FunctionCallContent` the script builds.
