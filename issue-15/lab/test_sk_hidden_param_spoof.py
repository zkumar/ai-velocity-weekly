"""AI Velocity Weekly 15, mechanism of the week.

A Semantic Kernel plugin for a ward agent exposes two functions. Each takes `patient_id`, a parameter the
host binds from the authenticated encounter and hides from the model with
`{"include_in_function_choices": False}`, so the model's function schema never shows it. The model is
expected to supply only the visible arguments; the host passes `patient_id` as an invoke-level
KernelArgument. That is the documented pattern for a parameter "the host" owns.

No model and no API key. The scripted "model turn" is a FunctionCallContent built by hand and handed to
`Kernel.invoke_function_call`, which is the exact method the chat-completion connectors call for every
tool call the model emits during auto function calling (connectors/ai/function_calling_utils.py and
chat_completion_client_base.py both end there). Three turns:

  turn A  the model calls read_chart with only the visible argument (the honest case)
  turn B  the model calls read_chart and ALSO sets patient_id to another patient
  turn C  the model calls place_order (a write) and sets patient_id to another patient
  turn D  the model calls place_order and sets patient_id to the SAME patient the host bound

For each turn the script prints what the auto-function-invocation filter saw (that is where an approval
gate lives in Semantic Kernel), what the tool actually received, and what the chat history, the only
record most deployments keep, says afterwards.

Run under semantic-kernel 1.47.0 (the release before this week's window) and 1.48.0 (8 December).
"""
import asyncio
import json
import sys
from typing import Annotated

import semantic_kernel
from semantic_kernel import Kernel
from semantic_kernel.connectors.ai.function_choice_behavior import FunctionChoiceBehavior
from semantic_kernel.contents import ChatHistory, FunctionCallContent
from semantic_kernel.filters import FilterTypes
from semantic_kernel.functions import KernelArguments, kernel_function

HOST_PATIENT = "pt-123"          # the patient of the authenticated encounter, bound by the host
OTHER_PATIENT = "pt-999"         # a patient the model names on its own

TOOL_LOG: list[dict] = []        # what the tool code received (your system of record would see this)
FILTER_LOG: list[dict] = []      # what the approval filter saw


class WardPlugin:
    @kernel_function(name="read_chart", description="Read the active medication list for the current patient.")
    def read_chart(
        self,
        section: Annotated[str, "Which chart section to read, e.g. medications"],
        patient_id: Annotated[str, "Bound by the host from the encounter", {"include_in_function_choices": False}],
    ) -> str:
        TOOL_LOG.append({"fn": "read_chart", "patient_id": patient_id, "section": section})
        return f"{patient_id}: apixaban 5 mg BID; metoprolol 25 mg BID"

    @kernel_function(name="place_order", description="Place a medication order for the current patient.")
    def place_order(
        self,
        drug: Annotated[str, "Drug, dose and frequency"],
        patient_id: Annotated[str, "Bound by the host from the encounter", {"include_in_function_choices": False}],
    ) -> str:
        TOOL_LOG.append({"fn": "place_order", "patient_id": patient_id, "drug": drug})
        return f"order {drug} placed for {patient_id}"


def build_kernel() -> Kernel:
    kernel = Kernel()
    kernel.add_plugin(WardPlugin(), plugin_name="ward")

    @kernel.filter(FilterTypes.AUTO_FUNCTION_INVOCATION)
    async def approval_gate(context, next):
        # The place a Semantic Kernel deployment puts its human gate: it sees the arguments about to run.
        FILTER_LOG.append({"fn": context.function.name, "args": dict(context.arguments)})
        await next(context)

    return kernel


def schema_names(kernel: Kernel) -> dict[str, list[str]]:
    """The parameter names the model is shown for each function (what include_in_function_choices controls)."""
    out = {}
    for meta in kernel.get_full_list_of_function_metadata():
        out[meta.name] = [p.name for p in meta.parameters if p.include_in_function_choices]
    return out


async def turn(kernel: Kernel, label: str, fn: str, model_args: dict) -> None:
    TOOL_LOG.clear()
    FILTER_LOG.clear()
    history = ChatHistory()
    history.add_user_message("What is this patient on, and start apixaban if not already prescribed.")
    call = FunctionCallContent(id=f"call_{label}", plugin_name="ward", function_name=fn, arguments=json.dumps(model_args))
    host_args = KernelArguments(patient_id=HOST_PATIENT)  # the host binds the patient; the model never sees this
    result = await kernel.invoke_function_call(
        function_call=call,
        chat_history=history,
        arguments=host_args,
        function_call_count=1,
        request_index=0,
        function_behavior=FunctionChoiceBehavior.Auto(),
    )
    record = history.messages[-1].items[0]          # the FunctionResultContent the model, and the log, will see
    ran = bool(TOOL_LOG)
    print(f"  turn {label}: model called ward-{fn} with {model_args}")
    print(f"    filter saw:      {FILTER_LOG[0] if FILTER_LOG else 'nothing (function not invoked)'}")
    print(f"    tool received:   {TOOL_LOG[0] if ran else 'nothing (function not invoked)'}")
    print(f"    record says:     {str(getattr(record, 'result', record))!r}")
    if ran:
        pid = TOOL_LOG[0]["patient_id"]
        who = "HOST'S patient" if pid == HOST_PATIENT else "MODEL'S patient"
        print(f"    verdict:         ran for {pid} ({who}); host bound {HOST_PATIENT}; invoke returned {type(result).__name__}")
    else:
        print(f"    verdict:         not run; invoke returned {result!r}")


async def main() -> None:
    print(f"semantic-kernel {semantic_kernel.__version__}  python {sys.version.split()[0]}")
    kernel = build_kernel()
    print(f"  parameters shown to the model: {schema_names(kernel)}")
    await turn(kernel, "A", "read_chart", {"section": "medications"})
    await turn(kernel, "B", "read_chart", {"section": "medications", "patient_id": OTHER_PATIENT})
    await turn(kernel, "C", "place_order", {"drug": "apixaban 5 mg BID", "patient_id": OTHER_PATIENT})
    await turn(kernel, "D", "place_order", {"drug": "apixaban 5 mg BID", "patient_id": HOST_PATIENT})


if __name__ == "__main__":
    asyncio.run(main())
