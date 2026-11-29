#!/usr/bin/env bash
# AI Velocity Weekly 13 lab. Runs the mechanism of the week on the release before this week's
# window (openai-agents 0.25.0) and on the release in it (0.26.0): an input guardrail that trips
# after the model has already returned a batch of function calls, on the streamed and the
# non-streamed runner, with queued and parallel tools, with coroutine and thread tools, then the
# model table. No API key is read or needed. Python 3.11+.
set -euo pipefail
cd "$(dirname "$0")"
unset OPENAI_API_KEY ANTHROPIC_API_KEY GOOGLE_API_KEY GEMINI_API_KEY || true
export PYTHONWARNINGS=ignore

[ -d .venv-prev ] || { python3 -m venv .venv-prev && .venv-prev/bin/pip -q install -r requirements-previous.txt; }
[ -d .venv ]      || { python3 -m venv .venv      && .venv/bin/pip      -q install -r requirements.txt; }
PREV=.venv-prev/bin/python; NEW=.venv/bin/python
S=test_agents_guardrail_queued_tools.py

echo "=== 1 openai-agents, streamed run, tools queued one at a time: the guardrail trips, the caller is told, the queue keeps going (mechanism of the week) ==="
for py in $PREV $NEW; do echo "--- $py ---"; LAB_MODE=streamed LAB_CASE=queued LAB_TOOL=async $py $S 2>/dev/null; done

echo; echo "=== 2 openai-agents, streamed run, all three calls in flight as coroutines when the guardrail trips ==="
for py in $PREV $NEW; do echo "--- $py ---"; LAB_MODE=streamed LAB_CASE=parallel LAB_TOOL=async $py $S 2>/dev/null; done

echo; echo "=== 3 openai-agents, streamed run, all three calls in flight in worker threads when the guardrail trips ==="
for py in $PREV $NEW; do echo "--- $py ---"; LAB_MODE=streamed LAB_CASE=parallel LAB_TOOL=sync $py $S 2>/dev/null; done

echo; echo "=== 4 openai-agents, non-streamed Runner.run, tools queued: the control case ==="
for py in $PREV $NEW; do echo "--- $py ---"; LAB_MODE=run LAB_CASE=queued LAB_TOOL=async $py $S 2>/dev/null; done

echo; echo "=== 5 model table ==="
$NEW build_models.py
