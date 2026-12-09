# LinkedIn post candidate, Issue 14

The clinician's instruction had three names: one on the stream, one in the checkpoint, one after the restart.

A LangGraph ward agent, no model, nothing sets a message id. On langgraph 1.2.24 the reducer named each message when it read the write, not when the write was saved. In one process that is invisible: the stream and the state agree. The checkpointer's saved copy caught the id or not depending on a race, and across two runs the triage call, the tool result and the clinician's own instruction were each saved without one. Then a worker died between a write and its checkpoint. The stream had the message as None, the checkpointer had it as None, and the resume minted an id no log had seen.

1.2.25, released Monday, stamps the id into the write; langchain-core 1.9.0, released Wednesday, stamps it at construction. Four readings, one id. Neither gives it to you: set the id yourself, from the tool_call_id or the record the instruction came from, before the graph sees the message.

Same week, same seam. openai-agents 0.26.2 rewrote its approval ledger under a RunState schema that 0.26.1 cannot read; drain the old workers first. Mastra 1.87.0 stopped a restart from approving a waiting call on a session-wide yes, and a resume now runs as the person who resumed. The Claude Agent SDK can say a permission was answered by the host "without asking anyone". And HL7 published the FHIR guide for recording that an AI touched a resource.

An id assigned by the reader is a fact about the reader. The audit trail needs a fact about the write. Code in the issue.

#HealthcareAI #AIVelocity #AgentArchitecture #ClinicalSafety #FHIR
