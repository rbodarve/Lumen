#!/bin/bash
# Run the test suite in conda env "datasci".
cd "$(dirname "$0")"
PYTHONPATH=src exec "$HOME/miniforge3/Scripts/conda.exe" run --no-capture-output -n datasci python -m pytest -q "$@"
assdasdas