# LinkedIn post candidate, Issue 12

The session said the pharmacist's question was aborted by the client. The pharmacist answered it anyway, and the order was written.

Google ADK 2.15.0 shipped this morning with a fix I wanted: when the client streaming a run drops mid-confirmation, the confirmation stays open instead of being sealed as aborted. I ran it against 2.14.1 with a scripted model, no API key: three calls sealed on the old release, one on the new, and the pharmacist can answer on the next turn.

Then I sent the answer to the sealed request too. On 2.14.1, after a dropped client, the sealed confirmation was accepted and the order placed. With an explicit abort, both releases seal the question and both accept the answer. The session reads: question, "Invocation was aborted by client.", "ORDER PLACED". Nothing raised.

Same week, same seam. openai-agents 0.25.0 scopes a sticky approval to the agent that asked and names the missing owner on restore instead of "Error details are redacted." langchain 1.5.2 marks a clinician's rejection on the tool message. pydantic-ai 2.71.0 shows approvers the validated arguments and re-pauses a replayed pause. Claude Code 2.1.328 stopped firing PostToolUse hooks for refused calls, so if that hook was your log, it is not any more. HHS published the HIPAA Privacy Rule: 15 days to answer an access request.

A seal in the record is a promise to whoever reads it later. This week it was a promise the runtime did not keep. Code in the issue.

#HealthcareAI #AIVelocity #AgentArchitecture #ClinicalSafety #MCP
