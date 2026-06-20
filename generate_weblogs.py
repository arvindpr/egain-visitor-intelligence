"""
app.py — eGain Visitor Intelligence (Streamlit prototype)

Run locally:   streamlit run app.py
Deploy free:   push to GitHub -> share.streamlit.io (or Hugging Face Spaces) -> app.py

Shows: (1) a searchable/filterable account worklist sorted by intent, with a
week-over-week trend; (2) a per-account drill-down explaining WHY it scored as it
did; (3) an optional LLM brief stub grounded only in the account's own behavior.
"""

import streamlit as st
import pandas as pd
from pipeline import run, WEIGHTS

st.set_page_config(page_title="eGain Visitor Intelligence", layout="wide")

TREND_ICON = {"Heating up": "🔥", "Cooling": "❄️", "Steady": "➖"}


@st.cache_data
def load():
    return run("egain_weblogs.log", "ip_enrichment_seed.csv")

raw, pv, accounts = load()
accounts = accounts.copy()
accounts["trend_label"] = accounts.apply(
    lambda r: f"{TREND_ICON.get(r['trend'],'')} {r['trend']} ({r['trend_delta']:+d})", axis=1)

total_sessions = pv["session_id"].nunique()
ident_sessions = pv[pv["is_identified"]]["session_id"].nunique()

st.title("eGain Visitor Intelligence")
st.caption("Turning anonymous eGain.com traffic into a ranked, searchable account worklist for sales reps.")

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Identified accounts", len(accounts))
c2.metric("Hot", int((accounts["tier"] == "Hot").sum()))
c3.metric("Heating up", int((accounts["trend"] == "Heating up").sum()))
c4.metric("Sessions", f"{total_sessions:,}")
c5.metric("IP→company coverage", f"{ident_sessions/total_sessions:.0%}")

st.divider()

with st.sidebar:
    st.header("Search & filter")
    q = st.text_input("Company contains")
    tiers = st.multiselect("Tier", ["Hot", "Warm", "Cold"], default=["Hot", "Warm", "Cold"])
    trends = st.multiselect("Trend", ["Heating up", "Steady", "Cooling"],
                            default=["Heating up", "Steady", "Cooling"])
    inds = st.multiselect("Industry", sorted(accounts["industry"].unique()),
                          default=sorted(accounts["industry"].unique()))
    all_products = sorted({p for ps in accounts["products"] for p in ps})
    prod = st.multiselect("Showed interest in product", all_products)
    min_score = st.slider("Min intent score", 0, 100, 0)

view = accounts.copy()
if q:
    view = view[view["company"].str.contains(q, case=False)]
view = view[view["tier"].isin(tiers) & view["trend"].isin(trends)
            & view["industry"].isin(inds) & (view["intent_score"] >= min_score)]
if prod:
    view = view[view["products"].apply(lambda ps: any(p in ps for p in prod))]

st.subheader(f"Account worklist ({len(view)})")
st.dataframe(
    view[["company", "industry", "tier", "intent_score", "trend_label",
          "sessions", "intent_pages", "products", "days_since_last"]],
    use_container_width=True, hide_index=True,
    column_config={
        "intent_score": st.column_config.ProgressColumn(
            "Intent", min_value=0, max_value=100, format="%.0f"),
        "trend_label": st.column_config.TextColumn("Trend (wk/wk)"),
        "days_since_last": st.column_config.NumberColumn("Days since visit"),
    },
)

st.divider()

st.subheader("Account detail")
pick = st.selectbox("Select an account", view["company"].tolist() or accounts["company"].tolist())
if pick:
    r = accounts[accounts["company"] == pick].iloc[0]
    left, right = st.columns([1, 1])
    with left:
        st.markdown(f"### {r['company']}  ·  {r['tier']}  ·  **{r['intent_score']:.0f}/100**")
        st.write(f"**Industry:** {r['industry']}  |  **Size:** {r['employee_size']}  |  {r['country']}")
        st.write(f"**Trend:** {TREND_ICON.get(r['trend'],'')} {r['trend']}  —  "
                 f"{r['recent_sessions']} sessions this week vs {r['prior_sessions']} the week before")
        st.write(f"**Sessions:** {r['sessions']}  |  **Page views:** {r['page_views']}  "
                 f"|  **Pages/session:** {r['pages_per_session']}")
        st.write(f"**Last seen:** {r['days_since_last']} day(s) ago")
        st.write(f"**Products explored:** {', '.join(r['products']) or '—'}")
        st.write(f"**Buying-intent pages:** {', '.join(r['intent_pages']) or '—'}")
    with right:
        st.markdown("**Why this score** (component breakdown)")
        comp = pd.DataFrame({
            "component": ["Intent", "Recency", "Frequency", "Depth", "Breadth", "ICP fit"],
            "value": [r["c_intent"], r["c_recency"], r["c_frequency"],
                      r["c_depth"], r["c_breadth"], r["c_icp"]],
            "weight": [WEIGHTS["intent"], WEIGHTS["recency"], WEIGHTS["frequency"],
                       WEIGHTS["depth"], WEIGHTS["breadth"], WEIGHTS["icp_fit"]],
        })
        comp["contribution"] = (comp["value"] * comp["weight"]).round(1)
        st.dataframe(comp, hide_index=True, use_container_width=True)

    st.markdown("**Visit journey**")
    j = pv[pv["company"] == pick][["timestamp", "session_id", "path", "ref"]].sort_values("timestamp")
    st.dataframe(j, hide_index=True, use_container_width=True, height=240)

    with st.expander("AI account brief (optional — wire to LLM)"):
        st.caption("Grounded only in the visit facts above. In production: call the model "
                   "with these facts and forbid any claim not present in them.")
        st.code(
            f"Account: {r['company']} ({r['industry']}, {r['employee_size']})\n"
            f"Trend: {r['trend']} ({r['recent_sessions']} vs {r['prior_sessions']} sessions wk/wk)\n"
            f"Products viewed: {', '.join(r['products']) or 'none'}\n"
            f"Buying-intent pages: {', '.join(r['intent_pages']) or 'none'}\n"
            f"Sessions: {r['sessions']}, last seen {r['days_since_last']}d ago\n"
            "-> Prompt the LLM to draft 3 talking points + a next action, using ONLY these facts.",
            language="text")
