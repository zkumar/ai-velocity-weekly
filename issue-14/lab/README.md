# AI Velocity Weekly 14: lab

Week ending 4 December 2026. One mechanism in three environments plus the model table. No model
and no API key: the "ward agent" is three plain nodes on a LangGraph `MessagesState` graph with
an in-memory checkpointer. `triage` returns an `AIMessage` carrying one scripted tool call, `lookup`
is a hand-written tool node that returns a `ToolMessage`, `pharmacist` returns an `AIMessage`.
Nothing in the script sets a message id; the framework is left to give each message its
identity, which is how most ward agents are written. Synthetic data only.

```
./run_all.sh
```

`run_all.sh` creates three virtual environments and runs the script in each: `.venv-prev` from
`requirements-previous.txt` (the releases before this week's window), `.venv` from
`requirements.txt` (the releases in it) and `.venv-mixed` from `requirements-mixed.txt`, which
isolates the two changes. Python 3.11 or later; the output below is from Python 3.13 on Linux,
run on 4 December 2026 from clean environments, twice. The full output of the second run is in
`run_output.txt`. Every verdict line (`same:` and `agrees:`) was identical in both runs; the
uuids differ, and on langgraph 1.2.24 *which* saved write lacks an id differed between the two
runs (see below), which is itself the finding.

| Pinned | previous | mixed | this week |
|---|---|---|---|
| langgraph | 1.2.24 (20 Nov, 01:10 UTC) | 1.2.25 (1 Dec, 15:43 UTC) | 1.2.25 |
| langchain-core | 1.8.5 (25 Nov) | 1.8.5 | 1.9.0 (3 Dec, 16:25 UTC) |

Dates are PyPI upload times. All three pull `langgraph-checkpoint` 4.3.2 and `langgraph-prebuilt` 1.1.3.

## What the script demonstrates

### `test_langgraph_message_ids.py` (mechanism of the week)

Four places a message's id can be read: the `updates` stream (what an audit log subscribed to the
run records), the write the checkpointer saved for the task that produced it (`pending_writes`),
the state read back with `get_state`, and a fork from an earlier checkpoint (`update_state`, or a
replay with `LAB_FORK=replay`). The script prints all four for the clinician's instruction, the
triage call and the tool result, then says whether they agree. A second part runs `triage` and a
`vitals` node in the same step; `vitals` sleeps 300 ms and raises, after `triage` has written. The
run is resumed with `invoke(None, cfg)`, which reuses the saved write rather than running `triage`
again, and the script compares the triage message's id on the stream before the crash with its id
in the state after the resume.

| environment | clean run: saved writes with no id | crash then resume: streamed id = id after resume |
|---|---|---|
| langgraph 1.2.24 + langchain-core 1.8.5 | **1 of 4 in run 2, 2 of 4 in run 1** (which ones varied) | **No**: stream `None`, saved write `None`, resume mints a new id |
| langgraph 1.2.25 + langchain-core 1.8.5 | 0 of 4 | Yes |
| langgraph 1.2.25 + langchain-core 1.9.0 | 0 of 4 | Yes |

On 1.2.24 the reducer (`add_messages`) gives a message its id when it reads the write, not when
the write is saved. In a clean run the node, the stream handler and the reducer share one object
in one process, so the stream and the state show the id the reducer stamped, and whether the
serialised write caught the id depends on whether the checkpointer's copy was taken before or
after the reducer ran: in our two runs the triage, the tool and the clinician's own instruction
were each saved without an id at least once. In the crash case the order is fixed: the write is
saved and streamed before the step's reducer runs, both without an id, and the resume mints one
that nothing outside the process has seen. 1.2.25 stamps ids in `ensure_message_ids` for
`add_messages` channels and for the `START` input (`pregel/_messages.py`), so the write carries
the id it will keep. langchain-core 1.9.0 goes one layer down and gives every `BaseMessage` an
`lc_<uuid4>` id at construction, so the id exists before the framework sees the message; the
mixed environment shows the LangGraph change alone is enough for the four readings to agree.

Output, previous and this week, the crash case:

```
--- .venv-prev/bin/python ---
langgraph 1.2.24  langchain-core 1.8.5  fork=update
  ...
  -- crash between a node's write and the step's checkpoint, then resume --
  run 1 raised: RuntimeError('worker lost'); updates streamed before the crash: {'triage': 'None'}
  pending writes held by the checkpointer after the crash: ['ai=None', 'clinician=f79dbaad…41f8']
  ids in get_state after the resume:                  [('clinician', 'f79dbaad…41f8'), ('ai', '0714dd79…0083'), ('tool', 'b5c94115…d2f6'), ('tool', 'c4d39257…cd45'), ('ai', 'cb1e4f7b…0c80')]
  triage message: streamed id None ; id after resume 0714dd79…0083 ; same: False
--- .venv/bin/python ---
langgraph 1.2.25  langchain-core 1.9.0  fork=update
  id on the HumanMessage object before invoke:        lc_3560a…524f
  ...
  -- crash between a node's write and the step's checkpoint, then resume --
  run 1 raised: RuntimeError('worker lost'); updates streamed before the crash: {'triage': 'lc_e601f…2ba3'}
  pending writes held by the checkpointer after the crash: ['ai=lc_e601f…2ba3', 'clinician=lc_b6c06…815a']
  ids in get_state after the resume:                  [('clinician', 'lc_b6c06…815a'), ('ai', 'lc_e601f…2ba3'), ('tool', 'lc_70e27…12c9'), ('tool', 'lc_6dc75…fc37'), ('ai', 'lc_2effd…ffba')]
  triage message: streamed id lc_e601f…2ba3 ; id after resume lc_e601f…2ba3 ; same: True
```

Output, previous, the clean run's saved writes in the two runs:

```
run 1:  ids in the saved writes (checkpointer):  ['clinician=None', 'ai=None', 'tool=6c2b475c…d788', 'ai=22ac3ff3…c7d7']
run 2:  ids in the saved writes (checkpointer):  ['clinician=97bde7d3…f70e', 'ai=d0baa6cc…78b2', 'tool=None', 'ai=850295e7…795d']
```

Note on the fork. `update_state` and a checkpoint replay both read the checkpoint's
`channel_values`, which hold the messages after the reducer stamped them, so the fork agreed with
the state in every environment. The reading that disagrees is the saved write, and the path that
re-reads saved writes is a resume after a crash, or any consumer that reads the checkpointer's
`pending_writes` directly. Note on the stream: on 1.2.24 the clean run's `updates` chunks show ids
because the handler and the reducer mutate the same object; a consumer that serialises the chunk
the moment it arrives, as a log shipper does, sees what the crash case shows.

### `build_models.py`

Regenerates `models.json` from the prices in section 2 of the issue (vendor list prices read on
4 December 2026) and prints the table: 23 rows, `cost_10k_docs_no_cache = 40 × in + 5 × out`,
`cost_10k_docs_80pct_cached = 8 × in + 32 × cached + 5 × out`. Two rows changed: Gemini 4 Carbon
and Gemini 4 Argon went from 2/10/0.10 to 4/20/0.20 on 1 December as their pages had announced,
and Argon was deprecated the same day with routing to Carbon from 15 December. No Artificial
Analysis score moved; the index is still v5.0.2. One row remains unverified, gpt-oss-120b on
Nebius, for a fourth week. Change the workload constants in `cost()` to your own document mix.

## Files

- `test_langgraph_message_ids.py`: the mechanism, two parts, `LAB_FORK=update|replay`.
- `build_models.py`, `models.json`: the model table.
- `requirements-previous.txt`, `requirements-mixed.txt`, `requirements.txt`, `run_all.sh`, `run_output.txt`.

MIT, like every lab in this repository. Synthetic data only; nothing writes to a FHIR server.
There is no model: "the triage call" is an `AIMessage` the node was written to return.
