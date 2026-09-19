#!/bin/bash
# Start Lumen (offline study app). Uses conda env "datasci".
cd "$(dirname "$0")"
exec /home/rbo/miniconda/bin/conda run --no-capture-output -n datasci env PYTHONPATH=src python -m lumen "$@"
