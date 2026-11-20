#!/usr/bin/env python3
"""AI Velocity Weekly 12, mechanism of the week.

A ward agent asks for a pharmacist's confirmation before it writes a medication order.
The client that was streaming the run disconnects while the question is open. What does
the session keep about the question, and can the pharmacist still answer it on the next
turn?

Google ADK 2.14.1 against 2.15.0. No model key: the agent runs on a scripted BaseLlm.
Synthetic data only; the "record" is an in-memory list; the "client" is an asyncio task
that is cancelled while it is still reading the stream.

LAB_CASE=cancel   the client disconnects after the confirmation request (the finding)
LAB_CASE=abort    the client sets abort_signal instead (the explicit stop, the control)
"""
from __future__ import annotations

import asyncio
import json
import os
from typing import AsyncGenerator

from google.adk import __version__ as ADK_VERSION
from google.adk.agents import LlmAgent, ParallelAgent
from google.adk.models.base_llm import BaseLlm
from google.adk.models.llm_request import LlmRequest
from google.adk.models.llm_response import LlmResponse
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.adk.tools import FunctionTool
from google.genai import types

CASE = os.environ.get("LAB_CASE", "cancel")
RECORD: list[tuple[str, str, str]] = []          # the system of record


def place_order(patient_id: str, drug: str, dose: str) -> dict:
  """Writes one medication order to the record."""
  RECORD.append((patient_id, drug, dose))
  return {"status": f"ORDER PLACED order-{len(RECORD)} {drug} {dose} for {patient_id}"}


async def check_interactions(patient_id: str, drug: str) -> dict:
  """Looks up drug interactions; the pharmacy knowledge service is slow."""
  await asyncio.sleep(float(os.environ.get("LAB_LOOKUP_SECONDS", "3.0")))
  return {"interactions": "none found", "patient_id": patient_id, "drug": drug}


def _text(s: str) -> LlmResponse:
  return LlmResponse(content=types.Content(role="model", parts=[types.Part(text=s)]))


def _call(name: str, args: dict, cid: str) -> LlmResponse:
  return LlmResponse(content=types.Content(
      role="model",
      parts=[types.Part(function_call=types.FunctionCall(name=name, args=args, id=cid))]))


def _calls(*calls: tuple[str, dict, str]) -> LlmResponse:
  return LlmResponse(content=types.Content(
      role="model",
      parts=[types.Part(function_call=types.FunctionCall(name=n, args=a, id=c)) for n, a, c in calls]))


def _last_function_responses(req: LlmRequest) -> list[types.FunctionResponse]:
  for c in reversed(req.contents):
    frs = [p.function_response for p in (c.parts or []) if p.function_response]
    if frs:
      return frs
    if any(p.text for p in (c.parts or [])):
      break
  return []


class ScriptedWard(BaseLlm):
  """Turn 1: call place_order. Later: say what the tool said."""
  model: str = "scripted-ward"

  async def generate_content_async(self, llm_request: LlmRequest, stream: bool = False
                                   ) -> AsyncGenerator[LlmResponse, None]:
    frs = _last_function_responses(llm_request)
    if not frs:
      yield _call("place_order",
                  {"patient_id": "pt-123", "drug": "apixaban", "dose": "5 mg BID"},
                  "call-order-1")
      return
    yield _text("Ward: " + json.dumps(frs[-1].response))


class ScriptedLookup(BaseLlm):
  """The sibling. Turn 1: call the slow lookup. Later: report it."""
  model: str = "scripted-lookup"

  async def generate_content_async(self, llm_request: LlmRequest, stream: bool = False
                                   ) -> AsyncGenerator[LlmResponse, None]:
    frs = _last_function_responses(llm_request)
    if not frs:
      yield _call("check_interactions", {"patient_id": "pt-123", "drug": "apixaban"}, "call-lookup-1")
      return
    yield _text("Lookup: " + json.dumps(frs[-1].response))


def sealed_codes(events) -> str:
  return ",".join(sorted({ev.error_code for ev in events if ev.error_code}))


def _mask(cid: str | None) -> str | None:
  # The confirmation request id is a fresh UUID per run; mask it so two runs compare equal.
  return "adk-<uuid>" if cid and cid.startswith("adk-") else cid


def describe(events, indent="    ") -> None:
  for ev in events:
    parts = []
    for p in (ev.content.parts if ev.content and ev.content.parts else []):
      if p.function_call:
        parts.append(f"call[{p.function_call.name} id={_mask(p.function_call.id)}]")
      elif p.function_response:
        parts.append(f"response[{p.function_response.name} id={_mask(p.function_response.id)}]="
                     f"{json.dumps(p.function_response.response)[:80]}")
      elif p.text:
        parts.append(f"text={p.text!r}")
    err = f" error_code={ev.error_code}" if ev.error_code else ""
    lr = f" long_running_tool_ids={[_mask(i) for i in sorted(ev.long_running_tool_ids)]}" if ev.long_running_tool_ids else ""
    print(f"{indent}event author={ev.author} {' '.join(parts)}{err}{lr}")


async def main() -> None:
  print(f"google-adk {ADK_VERSION}  case={CASE}")
  svc = InMemorySessionService()
  ward = LlmAgent(name="ward", model=ScriptedWard(),
                  instruction="Place the requested order.",
                  tools=[FunctionTool(place_order, require_confirmation=True)])
  lookup = LlmAgent(name="lookup", model=ScriptedLookup(),
                    instruction="Check interactions.",
                    tools=[FunctionTool(check_interactions)])
  # Two agents in parallel, as a ward round would run them: the gated write pauses for the
  # pharmacist while the interaction lookup is still on the wire.
  agent = ParallelAgent(name="round", sub_agents=[ward, lookup])
  runner = Runner(agent=agent, app_name="lab", session_service=svc)
  s = await svc.create_session(app_name="lab", user_id="u")
  user = types.Content(role="user", parts=[types.Part(text="Start apixaban 5 mg BID for pt-123.")])

  seen: list = []
  got_question = asyncio.Event()
  abort_signal = asyncio.Event()

  async def client():
    # The client reads the stream slowly, as a browser on a hospital network would.
    async for ev in runner.run_async(user_id="u", session_id=s.id, new_message=user,
                                     abort_signal=abort_signal):
      seen.append(ev)
      if any(p.function_call and p.function_call.name == "adk_request_confirmation"
             for p in (ev.content.parts or [])):
        got_question.set()
      # No await here: the client is back inside the runner's generator, waiting on the
      # slow lookup, when the connection drops, which is where a server handler would be.

  task = asyncio.create_task(client())
  try:
    await asyncio.wait_for(got_question.wait(), timeout=2.9)
    print("  confirmation request reached the client while the lookup was still running")
  except asyncio.TimeoutError:
    print("  confirmation request had not reached the client after 2.9 s")
  if CASE == "abort":
    abort_signal.set()                 # the explicit stop
    await task
    print("  client set abort_signal after the confirmation request")
  else:
    task.cancel()                      # the SSE connection dropped
    try:
      await task
    except asyncio.CancelledError:
      pass
    print("  client task cancelled after the confirmation request")
  print("  events the client saw before it went:")
  describe(seen)

  session = await svc.get_session(app_name="lab", user_id="u", session_id=s.id)
  print("  events the session kept:")
  describe(session.events)
  sealed = [p.function_response for ev in session.events for p in (ev.content.parts or [])
            if p.function_response and ev.error_code]
  req = next((p.function_call for ev in session.events for p in (ev.content.parts or [])
              if p.function_call and p.function_call.name == "adk_request_confirmation"), None)
  print(f"  confirmation request in the session: {_mask(req.id) if req else None}; "
        f"calls sealed by a synthetic error response: {[fr.name for fr in sealed]}"
        f"{' (' + sealed_codes(session.events) + ')' if sealed else ''}; rows in the record: {len(RECORD)}")
  if req is None:
    print("  nothing to answer: the question never reached the session")
    await runner.close()
    return

  # Next turn: the pharmacist answers the question the previous client left open.
  answer = types.Content(role="user", parts=[types.Part(function_response=types.FunctionResponse(
      name="adk_request_confirmation", id=req.id, response={"confirmed": True}))])
  events2 = []
  try:
    async for ev in runner.run_async(user_id="u", session_id=s.id, new_message=answer):
      events2.append(ev)
  except Exception as e:  # noqa: BLE001
    print(f"  resume raised {type(e).__name__}: {str(e)[:160]}")
  print("  events on the pharmacist's turn:")
  describe(events2)
  final = events2[-1].content.parts[0].text if events2 and events2[-1].content and events2[-1].content.parts and events2[-1].content.parts[0].text else None
  print(f"  final text: {final!r}")
  print(f"  rows in the record after the pharmacist confirmed: {len(RECORD)}")
  await runner.close()


if __name__ == "__main__":
  asyncio.run(main())
