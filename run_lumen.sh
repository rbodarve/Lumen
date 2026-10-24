#!/bin/bash
# Start Lumen (offline study app). Uses conda env "datasci".
cd "$(dirname "$0")"
PYTHONPATH=src exec "$HOME/miniforge3/Scripts/conda.exe" run --no-capture-output -n datasci python -m lumen "$@"
asdasdasdasd