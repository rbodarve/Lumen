#!/bin/bash
# Safe commit for Lumen: run tests, refuse protected/personal files, then commit everything.
# Usage: tools/safe_commit.sh "message"
set -e
cd "$(dirname "$0")/.."
msg=${1:?usage: tools/safe_commit.sh "message"}
./run_tests.sh 2>&1 | grep -vE 'systemd|ulkan|GPUInfo' | tail -1
if ./run_tests.sh -q 2>&1 | grep -qE '(failed|error)'; then echo "TESTS FAILING - not committing"; exit 1; fi
git add -A
if git diff --cached --name-only | grep -qE '^(library|private-copies|sources/(text|maps|transcripts)|data|backups|work)/|^tmp_'; then
  echo "PROTECTED OR TEMP FILE STAGED - aborting"; git reset -q; exit 1
fi
git -c commit.gpgsign=false commit -q -m "$msg

Co-Authored-By: Claude Opus 5 <noreply@anthropic.com>"
git log --oneline -1
