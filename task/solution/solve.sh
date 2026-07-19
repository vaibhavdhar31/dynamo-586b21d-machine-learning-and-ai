#!/bin/bash
# Oracle solution for git merge-strategy inference task.
# Delegates to solve.py which does the actual analysis.
set -euo pipefail

cd /app
python3 /solution/solve.py
