# LinkedIn post candidate, Issue 15

The host bound the patient. The model named another one. The tool took the model's.

A Semantic Kernel ward plugin, no model, nothing clever. patient_id is hidden from the model with include_in_function_choices=False and bound by the host from the encounter, which is the documented pattern. On semantic-kernel 1.47.0 a tool call that carried patient_id anyway won: the kernel checked the model's arguments against every parameter, hidden ones included, then merged them over the host's. The order was placed for the model's patient. The approval filter, which runs after the merge, was shown the model's patient in the host's slot. The record read as a correctly scoped call.

1.48.0, released Monday, refuses it: "Parameters hidden from the model can only be set by the host." The refusal is a sentence in the chat history addressed to the model, "Please revise the arguments", with no filter run, nothing raised and the same None return as success. The host learns of the attempt only by reading its own transcript.

Same week, same seam. fastmcp 4.2.8 stopped an authenticated proxy forwarding the client's bearer token to the backend. a2a-sdk 1.4.1 stopped a request's tenant overwriting the authenticated one. pydantic-ai 2.80.0 gave each tool stage its own copy of the arguments. agent-framework 1.27.0 wrote down that the unprompted half of a mixed batch is "implicitly allowed". NIST drafted the SI RMF 2.0 with agents in the text.

A parameter the model can set is a parameter the model owns, whatever the schema says. Bind it in the host, assert it in the tool, never merge. Code in the issue.

#HealthcareAI #AIVelocity #AgentArchitecture #ClinicalSafety #SemanticKernel
