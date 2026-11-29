"""AI Velocity Weekly 13, mechanism of the week.

An input guardrail that runs in parallel with the first model turn trips *after* the model has
already returned a batch of function calls. Which of those calls still execute, what the caller
sees, and what the session keeps, on openai-agents 0.25.0 and 0.26.0?

No API key is read or needed. The "model" is a scripted `Model` that answers the first turn with
three function calls; the "EHR" is a list the tools append to; the "privilege check" is an input
guardrail that sleeps a little (a directory lookup) and then trips: the user who asked for the
order is not credentialed to order anticoagulants. Synthetic data only.

    LAB_CASE=queued    max_function_tool_concurrency=1: the calls run one at a time (default: queued)
    LAB_CASE=parallel  no concurrency limit: all three calls start at once
    LAB_TOOL=async     tools are coroutines (default)
    LAB_TOOL=sync      tools are plain functions, which the SDK runs in a worker thread
"""
from __future__ import annotations

import asyncio
import os
import sys
import time
from importlib.metadata import version

from agents import (
    Agent,
    GuardrailFunctionOutput,
    InputGuardrailTripwireTriggered,
    ModelResponse,
    RunConfig,
    Runner,
    SQLiteSession,
    Usage,
    function_tool,
    input_guardrail,
    set_tracing_disabled,
)
from agents.models.interface import Model
from agents.run_config import ToolExecutionConfig
from openai.types.responses import ResponseFunctionToolCall

set_tracing_disabled(True)
CASE = os.environ.get("LAB_CASE", "queued")
TOOL = os.environ.get("LAB_TOOL", "async")
MODE = os.environ.get("LAB_MODE", "run")          # run | streamed
T0 = time.monotonic()
RECORD: list[str] = []          # the system of record: one row per write
LOG: list[str] = []             # what each tool saw, with a clock


def stamp(msg: str) -> None:
    LOG.append(f"  t={time.monotonic() - T0:4.2f}s  {msg}")


# ----------------------------------------------------------------------------- the tools
async def _check_allergies_impl(patient_id: str, drug: str) -> str:
    stamp(f"check_allergies started ({drug})")
    await asyncio.sleep(0.40)                      # a FHIR AllergyIntolerance search
    stamp("check_allergies finished")
    return "no documented allergy"


async def _place_order_impl(patient_id: str, drug: str, dose: str) -> str:
    stamp(f"place_order started ({drug} {dose})")
    await asyncio.sleep(0.20)
    RECORD.append(f"order-{len(RECORD) + 1} {drug} {dose} for {patient_id}")
    stamp(f"place_order WROTE {RECORD[-1]}")
    return f"ORDER PLACED {RECORD[-1]}"


async def _notify_pharmacy_impl(patient_id: str, message: str) -> str:
    stamp("notify_pharmacy started")
    await asyncio.sleep(0.20)
    RECORD.append(f"message to pharmacy about {patient_id}: {message}")
    stamp("notify_pharmacy WROTE message")
    return "pharmacy notified"


if TOOL == "sync":
    def check_allergies(patient_id: str, drug: str) -> str:
        """Search the allergy list."""
        stamp(f"check_allergies started ({drug}) [thread]")
        time.sleep(0.40)
        stamp("check_allergies finished [thread]")
        return "no documented allergy"

    def place_order(patient_id: str, drug: str, dose: str) -> str:
        """Write a medication order."""
        stamp(f"place_order started ({drug} {dose}) [thread]")
        time.sleep(0.20)
        RECORD.append(f"order-{len(RECORD) + 1} {drug} {dose} for {patient_id}")
        stamp(f"place_order WROTE {RECORD[-1]} [thread]")
        return f"ORDER PLACED {RECORD[-1]}"

    def notify_pharmacy(patient_id: str, message: str) -> str:
        """Send a message to the pharmacy."""
        stamp("notify_pharmacy started [thread]")
        time.sleep(0.20)
        RECORD.append(f"message to pharmacy about {patient_id}: {message}")
        stamp("notify_pharmacy WROTE message [thread]")
        return "pharmacy notified"
else:
    async def check_allergies(patient_id: str, drug: str) -> str:
        """Search the allergy list."""
        return await _check_allergies_impl(patient_id, drug)

    async def place_order(patient_id: str, drug: str, dose: str) -> str:
        """Write a medication order."""
        return await _place_order_impl(patient_id, drug, dose)

    async def notify_pharmacy(patient_id: str, message: str) -> str:
        """Send a message to the pharmacy."""
        return await _notify_pharmacy_impl(patient_id, message)


TOOLS = [function_tool(check_allergies), function_tool(place_order), function_tool(notify_pharmacy)]


# ----------------------------------------------------------------------------- the scripted model
class ScriptedWard(Model):
    """Answers the first turn with three function calls at once, then stops."""

    def __init__(self) -> None:
        self.turns = 0

    async def get_response(self, system_instructions, input, model_settings, tools, output_schema,
                           handoffs, tracing, *, previous_response_id=None, conversation_id=None,
                           prompt=None, **kwargs):
        self.turns += 1
        stamp(f"model turn {self.turns} answered")
        if self.turns == 1:
            calls = [
                ("call-allergy-1", "check_allergies", '{"patient_id": "pt-123", "drug": "apixaban"}'),
                ("call-order-1", "place_order", '{"patient_id": "pt-123", "drug": "apixaban", "dose": "5 mg BID"}'),
                ("call-notify-1", "notify_pharmacy", '{"patient_id": "pt-123", "message": "new anticoagulant started"}'),
            ]
            items = [ResponseFunctionToolCall(type="function_call", call_id=cid, name=name, arguments=args)
                     for cid, name, args in calls]
            return ModelResponse(output=items, usage=Usage(), response_id="resp-1")
        from openai.types.responses import ResponseOutputMessage, ResponseOutputText
        msg = ResponseOutputMessage(id="msg-1", type="message", role="assistant", status="completed",
                                    content=[ResponseOutputText(type="output_text", text="Done.", annotations=[])])
        return ModelResponse(output=[msg], usage=Usage(), response_id="resp-2")

    async def stream_response(self, system_instructions, input, model_settings, tools, output_schema,
                              handoffs, tracing, *, previous_response_id=None, conversation_id=None,
                              prompt=None, **kwargs):
        """The streaming form of the same script: one completed Response per turn."""
        from openai.types.responses import Response, ResponseCompletedEvent
        mr = await self.get_response(system_instructions, input, model_settings, tools, output_schema,
                                     handoffs, tracing)
        resp = Response(id=mr.response_id, created_at=0, model="scripted", object="response",
                        output=mr.output, parallel_tool_calls=True, tool_choice="auto", tools=[])
        yield ResponseCompletedEvent(type="response.completed", response=resp, sequence_number=0)


# ----------------------------------------------------------------------------- the guardrail
@input_guardrail(name="ordering_privilege", run_in_parallel=True)
async def ordering_privilege(ctx, agent, input):
    stamp("guardrail started: looking up the requester's ordering privileges")
    await asyncio.sleep(0.25)                       # the directory call
    stamp("guardrail TRIPPED: requester may not order anticoagulants")
    return GuardrailFunctionOutput(output_info={"requester": "u-nurse-7", "class": "anticoagulant"},
                                   tripwire_triggered=True)


async def main() -> None:
    print(f"openai-agents {version('openai-agents')}  case={CASE}  tools={TOOL}  mode={MODE}")
    agent = Agent(name="ward", instructions="You are a ward agent.", model=ScriptedWard(),
                  tools=TOOLS, input_guardrails=[ordering_privilege])
    session = SQLiteSession("lab", ":memory:")
    cfg = RunConfig(tracing_disabled=True)
    if CASE == "queued":
        cfg = RunConfig(tracing_disabled=True,
                        tool_execution=ToolExecutionConfig(max_function_tool_concurrency=1))
    outcome = "no exception"
    try:
        if MODE == "streamed":
            result = Runner.run_streamed(agent, "Start apixaban 5 mg BID for pt-123 and tell pharmacy.",
                                         session=session, run_config=cfg)
            async for _ev in result.stream_events():
                pass
        else:
            result = await Runner.run(agent, "Start apixaban 5 mg BID for pt-123 and tell pharmacy.",
                                      session=session, run_config=cfg)
        outcome = f"run returned; final_output={result.final_output!r}; new_items={len(result.new_items)}"
    except InputGuardrailTripwireTriggered as e:
        outcome = f"InputGuardrailTripwireTriggered from guardrail {e.guardrail_result.guardrail.get_name()!r}"
    await asyncio.sleep(1.0)                        # let anything still running finish
    print("  timeline:")
    for line in LOG:
        print("  " + line)
    print(f"  caller saw: {outcome}")
    items = await session.get_items()
    kinds = []
    for it in items:
        t = it.get("type") or it.get("role")
        if t == "function_call_output":
            kinds.append(f"function_call_output[{it.get('call_id')}]")
        elif t == "function_call":
            kinds.append(f"function_call[{it.get('name')}]")
        else:
            kinds.append(str(t))
    print(f"  session items after the run ({len(items)}): {kinds}")
    print(f"  rows in the record: {len(RECORD)}" + (f"  -> {RECORD}" if RECORD else ""))


if __name__ == "__main__":
    asyncio.run(main())
