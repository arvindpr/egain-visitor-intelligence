#!/usr/bin/env bash
# One command to run the full demo on macOS / Linux.
set -e
cd "$(dirname "$0")"
pip install -q -r requirements.txt
python generate_weblogs.py
cp out/egain_weblogs.log out/ip_enrichment_seed.csv .
python pipeline.py
streamlit run app.py
