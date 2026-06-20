@echo off
REM One command to run the full demo on Windows.
cd /d "%~dp0"
pip install -q -r requirements.txt
python generate_weblogs.py
copy out\egain_weblogs.log . >nul
copy out\ip_enrichment_seed.csv . >nul
python pipeline.py
streamlit run app.py
