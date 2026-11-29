# LinkedIn post candidate, Issue 13

The guardrail said no. The caller was told no. Then the agent placed the order and messaged the pharmacy.

openai-agents runs your input guardrails in parallel with the first model call by default. I gave a ward agent a privilege check that takes a quarter of a second and trips, and a scripted model that answers at once with three tool calls. On 0.25.0's streamed runner the caller gets InputGuardrailTripwireTriggered at 0.27 s, and the order is written at 0.65 s and the pharmacy message at 0.85 s. Two rows. The session the runner was given holds one item, the user's message.

0.26.0, released on Monday, stops the queue and cancels the coroutines: zero rows. Then I made the tools plain functions, which run in worker threads, and both releases wrote both rows about 80 ms after the no. A thread cannot be cancelled; the check has to live inside the tool.

Same week, same seam. Vercel's AI SDK had been signing approval requests for calls its policy had already denied, so a client holding the history could replay a denial as an approval; the fix needs a secret rotation. pydantic-ai 2.75.0 lets a clinician's approval suspend a Temporal workflow instead of raising. Claude Code fixed three ways its approval transcript lost entries. And CMS proposed that from 2028 every Medicare Advantage provider contract requires the FHIR Prior Authorization API, with an annual bidirectional test.

A refusal is a fact about the run. Whether it is a fact about the record depends on who reads it, and when. Code in the issue.

#HealthcareAI #AIVelocity #AgentArchitecture #ClinicalSafety #MCP
