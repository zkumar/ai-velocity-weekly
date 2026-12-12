# AI Velocity Technology Update

A weekly technical brief for people building healthcare AI systems, by
[Vijay Zharotia](https://www.linkedin.com/in/vijayzharotia/). Every issue reads the
source of the agent frameworks we build on, runs at least one mechanism, and
reports what changed for anyone putting an agent into a clinical or payer
workflow. The code behind each finding is in this repository.


**Read it online:** [zkumar.github.io/ai-velocity-weekly](https://zkumar.github.io/ai-velocity-weekly/)

## How an issue is laid out

Each issue has two layers.

**`summary.html`** and **`architect-intelligence-NN.pdf`** are the two-minute scan: the week in
one line, five changes tagged executed, docs or unverified, WHAT CHANGED and WHAT TO
CHANGE per card, and the mechanism of the week with its observed numbers. The PDF is
the same content as a square carousel for LinkedIn. Both are generated from one manifest
in `tools/architect-intelligence/`.

**`details.html`** is the long-form technical edition it links to:
framework and API changes read from source with runnable code, a model table
priced on one real workload, papers with an implementation note each, what the
architects shipped, and the lab.

Claims carry a tag. **Executed** means the mechanism was run in a sandbox and the
quoted output is what came back. **Docs** means the documentation or source was
read but not run. **Unverified** means it could not be confirmed from a primary
source. An asterisk on a number means the vendor reported it; unasterisked
numbers come from a named independent measurement.

## Issues

| Issue | Week ending | Subject | Read |
|---|---|---|---|
| 01 | 5 September 2026 | The clinician's signature belongs in the tool protocol, not the prompt | [Summary](https://zkumar.github.io/ai-velocity-weekly/issue-01/summary.html) · [Details](https://zkumar.github.io/ai-velocity-weekly/issue-01/details.html) · [PDF](https://zkumar.github.io/ai-velocity-weekly/issue-01/architect-intelligence-01.pdf) · [Lab](https://github.com/zkumar/ai-velocity-weekly/tree/main/issue-01/lab) |
| 02 | 11 September 2026 | Prior authorisation: let the model read the chart, let a solver decide | [Summary](https://zkumar.github.io/ai-velocity-weekly/issue-02/summary.html) · [Details](https://zkumar.github.io/ai-velocity-weekly/issue-02/details.html) · [PDF](https://zkumar.github.io/ai-velocity-weekly/issue-02/architect-intelligence-02.pdf) · [Lab](https://github.com/zkumar/ai-velocity-weekly/tree/main/issue-02/lab) |
| 03 | 18 September 2026 | What the clinician's yes covers: the arguments that were approved, or the ones that ran | [Summary](https://zkumar.github.io/ai-velocity-weekly/issue-03/summary.html) · [Details](https://zkumar.github.io/ai-velocity-weekly/issue-03/details.html) · [PDF](https://zkumar.github.io/ai-velocity-weekly/issue-03/architect-intelligence-03.pdf) · [Lab](https://github.com/zkumar/ai-velocity-weekly/tree/main/issue-03/lab) |
| 04 | 25 September 2026 | After the yes: how many times an approved write runs, and who is told when it is zero | [Summary](https://zkumar.github.io/ai-velocity-weekly/issue-04/summary.html) · [Details](https://zkumar.github.io/ai-velocity-weekly/issue-04/details.html) · [PDF](https://zkumar.github.io/ai-velocity-weekly/issue-04/architect-intelligence-04.pdf) · [Lab](https://github.com/zkumar/ai-velocity-weekly/tree/main/issue-04/lab) |
| 05 | 2 October 2026 | The reach of a yes: which agent an approval belongs to, and where the pending request is kept | [Summary](https://zkumar.github.io/ai-velocity-weekly/issue-05/summary.html) · [Details](https://zkumar.github.io/ai-velocity-weekly/issue-05/details.html) · [PDF](https://zkumar.github.io/ai-velocity-weekly/issue-05/architect-intelligence-05.pdf) · [Lab](https://github.com/zkumar/ai-velocity-weekly/tree/main/issue-05/lab) |
| 06 | 9 October 2026 | While it waits: what a paused run reports as still open, and what it has already done | [Summary](https://zkumar.github.io/ai-velocity-weekly/issue-06/summary.html) · [Details](https://zkumar.github.io/ai-velocity-weekly/issue-06/details.html) · [PDF](https://zkumar.github.io/ai-velocity-weekly/issue-06/architect-intelligence-06.pdf) · [Lab](https://github.com/zkumar/ai-velocity-weekly/tree/main/issue-06/lab) |
| 07 | 16 October 2026 | The sibling that failed: what the history keeps about a write when the call beside it fails | [Summary](https://zkumar.github.io/ai-velocity-weekly/issue-07/summary.html) · [Details](https://zkumar.github.io/ai-velocity-weekly/issue-07/details.html) · [PDF](https://zkumar.github.io/ai-velocity-weekly/issue-07/architect-intelligence-07.pdf) · [Lab](https://github.com/zkumar/ai-velocity-weekly/tree/main/issue-07/lab) |
| 08 | 25 October 2026 | The gate inside the tool: what a parent agent is handed when its child stops for a person | [Summary](https://zkumar.github.io/ai-velocity-weekly/issue-08/summary.html) · [Details](https://zkumar.github.io/ai-velocity-weekly/issue-08/details.html) · [PDF](https://zkumar.github.io/ai-velocity-weekly/issue-08/architect-intelligence-08.pdf) · [Lab](https://github.com/zkumar/ai-velocity-weekly/tree/main/issue-08/lab) |
| 09 | 30 October 2026 | The record that thinned: what a framework's log, a checkpoint stream and a federal rule stopped carrying | [Summary](https://zkumar.github.io/ai-velocity-weekly/issue-09/summary.html) · [Details](https://zkumar.github.io/ai-velocity-weekly/issue-09/details.html) · [PDF](https://zkumar.github.io/ai-velocity-weekly/issue-09/architect-intelligence-09.pdf) · [Lab](https://github.com/zkumar/ai-velocity-weekly/tree/main/issue-09/lab) |
| 10 | 6 November 2026 | The tool nobody listed: what an approval policy does with a write it does not name, a guard that fails, and an answer nobody is waiting for | [Summary](https://zkumar.github.io/ai-velocity-weekly/issue-10/summary.html) · [Details](https://zkumar.github.io/ai-velocity-weekly/issue-10/details.html) · [PDF](https://zkumar.github.io/ai-velocity-weekly/issue-10/architect-intelligence-10.pdf) · [Lab](https://github.com/zkumar/ai-velocity-weekly/tree/main/issue-10/lab) |
| 11 | 13 November 2026 | The question that left the run: what an approval becomes when it leaves on a token, who may answer it, and what the record keeps of the name | [Summary](https://zkumar.github.io/ai-velocity-weekly/issue-11/summary.html) · [Details](https://zkumar.github.io/ai-velocity-weekly/issue-11/details.html) · [PDF](https://zkumar.github.io/ai-velocity-weekly/issue-11/architect-intelligence-11.pdf) · [Lab](https://github.com/zkumar/ai-velocity-weekly/tree/main/issue-11/lab) |
| 12 | 20 November 2026 | The seal that was not a gate: what a runtime writes when the client walks away from an open question, and whether that line binds anyone | [Summary](https://zkumar.github.io/ai-velocity-weekly/issue-12/summary.html) · [Details](https://zkumar.github.io/ai-velocity-weekly/issue-12/details.html) · [PDF](https://zkumar.github.io/ai-velocity-weekly/issue-12/architect-intelligence-12.pdf) · [Lab](https://github.com/zkumar/ai-velocity-weekly/tree/main/issue-12/lab) |
| 13 | 27 November 2026 | The no that arrived late: what a runtime does with the tool calls already in flight when a guardrail says stop, and what the record keeps of them | [Summary](https://zkumar.github.io/ai-velocity-weekly/issue-13/summary.html) · [Details](https://zkumar.github.io/ai-velocity-weekly/issue-13/details.html) · [PDF](https://zkumar.github.io/ai-velocity-weekly/issue-13/architect-intelligence-13.pdf) · [Lab](https://github.com/zkumar/ai-velocity-weekly/tree/main/issue-13/lab) |
| 14 | 4 December 2026 | The id minted after the fact: what a message is called on the stream, in the checkpoint and after a restart, and who the record says approved | [Summary](https://zkumar.github.io/ai-velocity-weekly/issue-14/summary.html) · [Details](https://zkumar.github.io/ai-velocity-weekly/issue-14/details.html) · [PDF](https://zkumar.github.io/ai-velocity-weekly/issue-14/architect-intelligence-14.pdf) · [Lab](https://github.com/zkumar/ai-velocity-weekly/tree/main/issue-14/lab) |
| 15 | 11 December 2026 | The parameter the host owned: what a tool received when the model named a different patient, what the gate was shown, and what the refusal left behind | [Summary](https://zkumar.github.io/ai-velocity-weekly/issue-15/summary.html) · [Details](https://zkumar.github.io/ai-velocity-weekly/issue-15/details.html) · [PDF](https://zkumar.github.io/ai-velocity-weekly/issue-15/architect-intelligence-15.pdf) · [Lab](https://github.com/zkumar/ai-velocity-weekly/tree/main/issue-15/lab) |

## Running a lab

Every issue ships the code behind its findings, with pinned versions. Synthetic
data only; no model key is needed for any script.

```bash
cd issue-02/lab && bash run_all.sh
```

That builds a clean virtual environment, installs `requirements.txt`, and runs
every script. Each lab's `README.md` records the output observed when it was
written, so you can tell immediately whether your run matches.

## Corrections

Errors get corrected in the next issue with a note saying what changed. In
Issue 01 a list of risk-adjustment category codes was wrong by one entry; the
rerun caught it and the issue text was corrected. Quiet edits are worse.

## Licence

Code is [MIT](LICENSE): everything under `issue-NN/lab/` and any helper scripts.
The writing is [CC BY 4.0](LICENSE-CONTENT): the issues, `start-here.html` and
these README files. Benchmark figures, quoted release notes and paper results
belong to their original publishers and are cited in each issue.
`assets/mermaid.min.js` is Mermaid 12.0.0, vendored under its own MIT licence.

## Notes

The diagrams render from `assets/mermaid.min.js`, kept in the repository so the
pages work offline and without a CDN. Research and code execution are done with
Claude; the judgement, the corrections and the positions are mine, and are mine
alone rather than my employer's.
