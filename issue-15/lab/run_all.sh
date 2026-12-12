#!/usr/bin/env bash
# AI Velocity Weekly 15 lab. Runs the mechanism of the week on the release before this week's window
# (semantic-kernel 1.47.0) and on the release in it (semantic-kernel 1.48.0), then the model table.
# No model, no API key. Python 3.10+.
set -euo pipefail
cd "$(dirname "$0")"
unset OPENAI_API_KEY ANTHROPIC_API_KEY GOOGLE_API_KEY GEMINI_API_KEY AZURE_OPENAI_API_KEY || true
export PYTHONWARNINGS=ignore

[ -d .venv-prev ] || { python3 -m venv .venv-prev && .venv-prev/bin/pip -q install -r requirements-previous.txt; }
[ -d .venv ]      || { python3 -m venv .venv      && .venv/bin/pip      -q install -r requirements.txt; }
S=test_sk_hidden_param_spoof.py

echo "=== 1 semantic-kernel, a parameter the host hid from the model and the model set anyway (mechanism of the week) ==="
for py in .venv-prev/bin/python .venv/bin/python; do echo "--- $py ---"; $py $S 2>/dev/null; done

echo; echo "=== 2 model table ==="
.venv/bin/python build_models.py
