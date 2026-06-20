# eGain Visitor Intelligence

A prototype that turns anonymous eGain.com visitor weblogs into a **ranked, searchable list of target accounts** for sales reps — showing which companies are on the site, what they're interested in, which ones are most likely to be in-market, and **whether their interest is heating up or cooling down week over week**.

**Live demo:** _add your link here_

## The problem
Most website traffic is anonymous, but for a B2B sales team the valuable question is simple: *which companies are visiting, what are they looking at, and who should a rep contact first?* This prototype answers that by resolving visitor IPs to companies, scoring their engagement, and presenting the result as a prioritized worklist with a momentum signal.

## How it works
A layered pipeline (Raw → Silver → Gold), so each stage is easy to inspect:

1. **Parse** the raw web-server access log.
2. **Clean** — remove bots and static assets, keep genuine page views.
3. **Sessionize** — group page views into visits (same IP + user-agent, 30-minute inactivity gap).
4. **Enrich** — resolve each IP to a company, industry and size.
5. **Build accounts** — aggregate to one row per company, including a recent-week vs prior-week trend.
6. **Score** — a transparent 0–100 intent score, surfaced in the UI with search, filters, trend and a per-account drill-down.

## Quick start (one command)
```bash
python run_demo.py        # installs deps, regenerates data, runs analysis, opens the site
python run_demo.py --no-ui  # just regenerate data + print the ranked analysis
```
On macOS/Linux you can also run `./run_demo.sh`; on Windows, `run_demo.bat`.

## Run it manually
```bash
pip install -r requirements.txt
python generate_weblogs.py        # writes synthetic data to out/, copy the two files up one level
streamlit run app.py
```

## Deployment (free)
Point a free host at `app.py`:
- **Hugging Face Spaces** (recommended) — choose the Streamlit SDK; a free Space sleeps only after 48h of inactivity and any visitor restarts it automatically (no button to click).
- **Streamlit Community Cloud** — deploys straight from GitHub, but free apps sleep after ~12h; the optional `wake.py` + `.github/workflows/keepalive.yml` visit the app every 6h to keep it awake (only needed on this host).

## Intent scoring
Each account is scored 0–100 from six weighted components:

`intent 35% · recency 20% · frequency 15% · depth 15% · breadth 10% · ICP-fit 5%`

Every component is kept rather than collapsed into one opaque number, so the UI shows *why* an account scored as it did. Tiers: **≥70 Hot · 40–69 Warm · <40 Cold**. The weights live in one place (`WEIGHTS` in `pipeline.py`) and are easy to tune.

## Week-over-week trend
For each account the pipeline compares sessions in the **last 7 days** against the **prior 7 days** and labels it **Heating up / Steady / Cooling**, so a rep can prioritise momentum, not just a static score.

## A note on the data
Real visitor logs weren't available, so I generated a representative synthetic dataset (`generate_weblogs.py`): ~30 identifiable corporate visitors across eGain's key verticals, a large majority of anonymous residential/mobile traffic, and bot/asset noise to filter out. Company names are real-world examples chosen for relatability; the IP addresses and visit behaviour are synthetic. `ip_enrichment_seed.csv` stands in for a live reverse-IP / firmographic API (e.g. IPinfo, Clearbit Reveal).

## Known limitations
- IP-based identification only resolves corporate networks, so visitors from home, mobile, or public Wi-Fi stay anonymous (around 8% of sessions resolve here). The output is an **account-level** signal, not a person.
- The intent score is a heuristic; in production I'd validate and tune the weights against real conversion outcomes.
- Enrichment data can be stale or coarse, so at scale it needs caching, a confidence score per match, and company-name normalization.

## Possible next steps
Real-time ingestion, a live enrichment API with caching, a warehouse for the account layer, a production front-end and CRM push so reps act in-flow, and an LLM-generated account brief grounded strictly in each account's own visit history.

## Project structure
| File | Purpose |
|---|---|
| `pipeline.py` | the analysis engine: parse → clean → sessionize → enrich → score + trend |
| `app.py` | the Streamlit interface |
| `generate_weblogs.py` | reproducible synthetic-data generator (~30 accounts, weekly trend) |
| `run_demo.py` / `.sh` / `.bat` | one-command demo runner |
| `egain_weblogs.log` | input data (Apache combined log format) |
| `ip_enrichment_seed.csv` | simulated IP → company enrichment |
| `requirements.txt` | dependencies |
| `wake.py`, `.github/workflows/keepalive.yml` | optional keep-alive (Streamlit Cloud only) |
