#!/usr/bin/env bash
# AI Velocity Weekly 12 lab. Runs the mechanism of the week on the release before this week's
# window (google-adk 2.14.1) and on the release in it (2.15.0): a client that drops mid-confirmation,
# a client that aborts, then the supporting checks on the session store and the telemetry
# serializer, then the model table. No API key is read or needed. Python 3.11+.
set -euo pipefail
cd "$(dirname "$0")"
unset OPENAI_API_KEY ANTHROPIC_API_KEY GOOGLE_API_KEY GEMINI_API_KEY GOOGLE_GENAI_USE_VERTEXAI || true
export PYTHONWARNINGS=ignore

[ -d .venv-prev ] || { python3 -m venv .venv-prev && .venv-prev/bin/pip -q install -r requirements-previous.txt; }
[ -d .venv ]      || { python3 -m venv .venv      && .venv/bin/pip      -q install -r requirements.txt; }
PREV=.venv-prev/bin/python; NEW=.venv/bin/python

echo "=== 1 google-adk: the client dropped while the pharmacist's question was open (mechanism of the week) ==="
for py in $PREV $NEW; do echo "--- $py ---"; LAB_CASE=cancel $py test_adk_cancel_keeps_confirmation.py 2>/dev/null; done

echo; echo "=== 2 google-adk: the client aborted on purpose, and the sealed question was answered anyway ==="
for py in $PREV $NEW; do echo "--- $py ---"; LAB_CASE=abort $py test_adk_cancel_keeps_confirmation.py 2>/dev/null; done

echo; echo "=== 3 google-adk: what the in-memory session keeps, and what the telemetry serializer exports ==="
for py in $PREV $NEW; do echo "--- $py ---"; $py test_adk_session_copy.py 2>/dev/null; done

echo; echo "=== 4 model table ==="
$NEW build_models.py
