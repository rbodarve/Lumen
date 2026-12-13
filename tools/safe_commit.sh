#!/bin/bash
# Safe commit for Lumen: run tests, refuse protected/personal files, then commit everything.
# Usage: tools/safe_commit.sh "message"
set -e
cd "$(dirname "$0")/.."
msg=${1:?usage: tools/safe_commit.sh "message"}
if ! test_output=$(./run_tests.sh -rfE 2>&1); then  # pytest's exit status decides; -rfE lists each failure
  echo "$test_output" | tail -30; echo "TESTS FAILING - not committing"; exit 1
fi
echo "$test_output" | tail -1
git add -A
if git diff --cached --name-only | grep -qE '^(library|private-copies|sources/(text|maps|transcripts)|data|backups|work)/|^tmp_'; then
  echo "PROTECTED OR TEMP FILE STAGED - aborting"; git reset -q; exit 1
fi
git -c commit.gpgsign=false commit -q -m "$msg"
git log --oneline -1
