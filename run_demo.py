#!/usr/bin/env python3
"""
run_demo.py — one command to see the whole thing.
Installs dependencies, regenerates the synthetic data, runs the analysis
pipeline (prints the ranked account worklist), then launches the web app.

    python run_demo.py            # full demo + launch the website
    python run_demo.py --no-ui    # just regenerate data + print the analysis
"""
import subprocess, sys, shutil, os

HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)

def run(cmd):
    print(f"\n$ {' '.join(cmd)}")
    subprocess.check_call(cmd)

print("Step 1/4  Installing dependencies...")
run([sys.executable, "-m", "pip", "install", "-q", "-r", "requirements.txt"])

print("\nStep 2/4  Generating synthetic weblogs (30 accounts, 3-week trend)...")
run([sys.executable, "generate_weblogs.py"])
for f in ("egain_weblogs.log", "ip_enrichment_seed.csv"):
    shutil.copy(os.path.join("out", f), f)

print("\nStep 3/4  Running the analysis pipeline...")
run([sys.executable, "pipeline.py"])

if "--no-ui" in sys.argv:
    print("\nDone (--no-ui). Run 'streamlit run app.py' to open the website.")
    sys.exit(0)

print("\nStep 4/4  Launching the website (Ctrl+C to stop)...")
run([sys.executable, "-m", "streamlit", "run", "app.py"])
