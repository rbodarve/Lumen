#!/bin/bash
# Run the test suite in conda env "datasci".
cd "$(dirname "$0")"
exec /home/rbo/miniconda/bin/conda run --no-capture-output -n datasci env PYTHONPATH=src python -m pytest -q "$@"
