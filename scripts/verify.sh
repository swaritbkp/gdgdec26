#!/usr/bin/env bash
set -euo pipefail
export GEMINI_MOCK=1 HOST_KEY=test-host-key
ruff check app tests
python -m pytest -q
echo "VERIFY OK"
