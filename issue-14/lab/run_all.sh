#!/usr/bin/env bash
# AI Velocity Weekly 14 lab. Runs the mechanism of the week on the release before this week's
# window (langgraph 1.2.24 with langchain-core 1.8.5) and on the releases in it (langgraph 1.2.25
# with langchain-core 1.9.0), plus a third environment that isolates the two changes (langgraph
# 1.2.25 with langchain-core 1.8.5), then the model table. No model, no API key. Python 3.11+.
set -euo pipefail
cd "$(dirname "$0")"
unset OPENAI_API_KEY ANTHROPIC_API_KEY GOOGLE_API_KEY GEMINI_API_KEY || true
export PYTHONWARNINGS=ignore

[ -d .venv-prev ]  || { python3 -m venv .venv-prev  && .venv-prev/bin/pip  -q install -r requirements-previous.txt; }
[ -d .venv-mixed ] || { python3 -m venv .venv-mixed && .venv-mixed/bin/pip -q install -r requirements-mixed.txt; }
[ -d .venv ]       || { python3 -m venv .venv       && .venv/bin/pip       -q install -r requirements.txt; }
S=test_langgraph_message_ids.py

echo "=== 1 langgraph, the id of a message on the updates stream, in the saved write, in the state and in a fork; then a crash between a write and its checkpoint (mechanism of the week) ==="
for py in .venv-prev/bin/python .venv-mixed/bin/python .venv/bin/python; do echo "--- $py ---"; LAB_FORK=update $py $S 2>/dev/null; done

echo; echo "=== 2 the same, forking by replaying the earlier checkpoint instead of update_state ==="
for py in .venv-prev/bin/python .venv/bin/python; do echo "--- $py ---"; LAB_FORK=replay $py $S 2>/dev/null; done

echo; echo "=== 3 model table ==="
.venv/bin/python build_models.py
