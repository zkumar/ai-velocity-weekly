"""AI Velocity Weekly 14, mechanism of the week.

The id a message carries in the `updates` stream, in the checkpoint that saved it, in the
state read back afterwards, and in a fork from that checkpoint. No model, no API key: the
"ward agent" is three plain nodes on a `MessagesState` graph with an in-memory checkpointer.

  triage      scripted: returns an AIMessage carrying one tool call (an allergy lookup)
  lookup      a hand-written tool node: returns a ToolMessage with the lookup result
  pharmacist  returns the pharmacist's AIMessage that the order may proceed

Nothing in this script sets a message id. That is the normal case: the clinician's
instruction arrives as `HumanMessage("...")`, a tool node builds `ToolMessage(content, tool_call_id)`,
and the framework is expected to give each message its identity. The script records, for every
message, the id seen at each of four points, then says whether they agree.

Environment variables:
  LAB_FORK=update|replay   how the fork is made (default update: update_state on an earlier checkpoint;
                           replay: invoke again with that checkpoint_id)
"""
from __future__ import annotations

import importlib.metadata as md
import os
import sys
import time
from typing import Any

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, ToolMessage
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, MessagesState, StateGraph

LG = md.version("langgraph")
LC = md.version("langchain-core")


def short(i: Any) -> str:
    if i is None:
        return "None"
    s = str(i)
    return s if len(s) <= 14 else s[:8] + "…" + s[-4:]


# ---- the ward agent, scripted ---------------------------------------------------------------
def triage(state: MessagesState):
    return {"messages": [AIMessage(content="", tool_calls=[{"name": "allergy_lookup",
                                                               "args": {"patient": "pt-123", "drug": "apixaban"},
                                                               "id": "call_allergy_1"}])]}


def lookup(state: MessagesState):
    # A hand-written tool node, as many ward agents have: it builds the ToolMessage itself.
    return {"messages": [ToolMessage(content="no documented allergy to apixaban", tool_call_id="call_allergy_1")]}


def pharmacist(state: MessagesState):
    return {"messages": [AIMessage(content="pharmacist: proceed with apixaban 5 mg BID")]}


CRASHED = {"vitals": False}


def vitals(state: MessagesState):
    # Runs beside `triage` in the same step. The first time it is asked, the worker dies.
    if not CRASHED["vitals"]:
        CRASHED["vitals"] = True
        time.sleep(0.3)                      # triage has finished and its write is saved by now
        raise RuntimeError("worker lost")
    return {"messages": [ToolMessage(content="BP 128/80, HR 72", tool_call_id="call_vitals_1")]}


def build(crash: bool = False):
    g = StateGraph(MessagesState)
    g.add_node("triage", triage)
    g.add_node("lookup", lookup)
    g.add_node("pharmacist", pharmacist)
    g.add_edge(START, "triage")
    if crash:
        g.add_node("vitals", vitals)
        g.add_edge(START, "vitals")
        g.add_edge(["triage", "vitals"], "lookup")
    else:
        g.add_edge("triage", "lookup")
    g.add_edge("lookup", "pharmacist")
    g.add_edge("pharmacist", END)
    return g.compile(checkpointer=InMemorySaver())


def label(m: BaseMessage) -> str:
    return {"human": "clinician", "ai": "ai", "tool": "tool"}.get(m.type, m.type)


def main() -> None:
    fork_mode = os.environ.get("LAB_FORK", "update")
    print(f"langgraph {LG}  langchain-core {LC}  fork={fork_mode}")
    graph = build()
    cfg = {"configurable": {"thread_id": "ward-1"}}
    instruction = HumanMessage(content="Start apixaban 5 mg BID for pt-123 after checking allergies.")
    print(f"  id on the HumanMessage object before invoke:        {short(instruction.id)}")

    # 1. the audit log subscribes to the updates stream and records message ids
    streamed: dict[str, list[str]] = {}
    for chunk in graph.stream({"messages": [instruction]}, cfg, stream_mode="updates"):
        for node, upd in chunk.items():
            for m in upd["messages"]:
                streamed.setdefault(label(m), []).append(short(m.id))
    print(f"  ids seen on the updates stream:                     {streamed}")
    print(f"  id on the HumanMessage object after invoke:         {short(instruction.id)}")

    # 2. the checkpointer's record: the write each task saved, per checkpoint
    saver = graph.checkpointer
    saved: list[str] = []
    for t in saver.list(cfg):
        for task_id, ch, val in t.pending_writes:
            if ch == "messages":
                vals = val if isinstance(val, list) else [val]
                saved.append(", ".join(f"{label(m)}={short(m.id)}" for m in vals if isinstance(m, BaseMessage)))
    # list() yields newest first; print oldest first
    saved.reverse()
    print(f"  ids in the saved writes (checkpointer):             {saved}")
    # the input checkpoint: the START write for the clinician's message
    hist = list(graph.get_state_history(cfg))
    input_ckpt = hist[-1]           # oldest: the input checkpoint
    print(f"  input checkpoint channel_values messages:           "
          f"{[short(m.id) for m in input_ckpt.values.get('messages', [])] or 'empty'}  "
          f"(next={input_ckpt.next})")

    # 3. the state read back
    state = graph.get_state(cfg).values["messages"]
    print(f"  ids in get_state after the run:                     {[(label(m), short(m.id)) for m in state]}")
    # read it twice: does a second read mint again?
    state2 = graph.get_state(cfg).values["messages"]
    print(f"  same ids on a second get_state:                     {[m.id for m in state] == [m.id for m in state2]}")

    # 4. a fork from the checkpoint after `lookup` (before the pharmacist spoke)
    after_lookup = next(s for s in hist if s.next == ("pharmacist",))
    if fork_mode == "replay":
        fork_cfg = {"configurable": {"thread_id": "ward-1", "checkpoint_id": after_lookup.config["configurable"]["checkpoint_id"]}}
        graph.invoke(None, fork_cfg)
        forked = graph.get_state(cfg).values["messages"]
    else:
        fork_cfg = graph.update_state(after_lookup.config, None)
        forked = graph.get_state(fork_cfg).values["messages"]
    print(f"  ids in the fork from the post-lookup checkpoint:    {[(label(m), short(m.id)) for m in forked]}")

    # verdict per message
    print("  per message, stream = saved = state = fork ?")
    by_label_state = {}
    for m in state:
        by_label_state.setdefault(label(m), []).append(m.id)
    by_label_fork = {}
    for m in forked:
        by_label_fork.setdefault(label(m), []).append(m.id)
    for lab in ("clinician", "ai", "tool"):
        st = by_label_state.get(lab, [])
        fk = by_label_fork.get(lab, [])
        agree_fork = st and fk and st[0] == fk[0]
        agree_stream = lab == "clinician" or (streamed.get(lab) and streamed[lab][0] == short(st[0]))
        print(f"    {lab:9s} first id: state={short(st[0]) if st else '-'} fork={short(fk[0]) if fk else '-'}"
              f"  stream agrees: {bool(agree_stream)}  fork agrees: {bool(agree_fork)}")


def crash_case() -> None:
    """triage and vitals run in one step; vitals dies after triage has written. The run is resumed."""
    print("  -- crash between a node's write and the step's checkpoint, then resume --")
    graph = build(crash=True)
    cfg = {"configurable": {"thread_id": "ward-2"}}
    streamed = {}
    try:
        for chunk in graph.stream({"messages": [HumanMessage(content="Start apixaban 5 mg BID for pt-123.")]},
                                  cfg, stream_mode="updates"):
            for node, upd in chunk.items():
                for m in upd["messages"]:
                    streamed[node] = short(m.id)
    except RuntimeError as e:
        print(f"  run 1 raised: {e!r}; updates streamed before the crash: {streamed}")
    pending = []
    for t in graph.checkpointer.list(cfg):
        for task_id, ch, val in t.pending_writes:
            if ch == "messages":
                vals = val if isinstance(val, list) else [val]
                pending.append(", ".join(f"{label(m)}={short(m.id)}" for m in vals if isinstance(m, BaseMessage)))
    print(f"  pending writes held by the checkpointer after the crash: {pending}")
    graph.invoke(None, cfg)                       # resume: triage's saved write is reused, vitals runs again
    state = graph.get_state(cfg).values["messages"]
    print(f"  ids in get_state after the resume:                  {[(label(m), short(m.id)) for m in state]}")
    tri = next(m for m in state if m.type == "ai" and m.tool_calls)
    print(f"  triage message: streamed id {streamed.get('triage')} ; id after resume {short(tri.id)} ; "
          f"same: {streamed.get('triage') == short(tri.id)}")


if __name__ == "__main__":
    main()
    crash_case()
