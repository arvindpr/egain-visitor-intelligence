#!/usr/bin/env python3
"""
Synthetic eGain.com visitor weblog generator (v2)
=================================================
Generates realistic web-server access logs for the eGain Visitor Intelligence
prototype, where no real logs were provided.

v2 adds:
  - ~30 identifiable target accounts across eGain's key verticals
  - a week-over-week TREND per account (heating up / cooling / steady), produced
    by distributing each account's sessions across the 3-week window so the
    analysis can show momentum, not just a static snapshot

The data is seeded with a deliberate story so the analysis surfaces clear,
demo-worthy insights: high-intent "hot" accounts (viewed pricing/ROI/demo),
warm accounts, cold/top-of-funnel accounts, a large ANONYMOUS residential/mobile
majority that will NOT resolve to a company, plus bot + static-asset noise.

Outputs (to ./out/):
  egain_weblogs.log          Apache "combined" access-log format (raw input)
  egain_weblogs.csv          Pre-parsed convenience copy
  ip_enrichment_seed.csv     Simulated IP->company enrichment provider response

Note: company names are real-world examples chosen for relatability; the IP
addresses and all visit behaviour are synthetic. ip_enrichment_seed.csv stands
in for a live reverse-IP / firmographic API (IPinfo, Clearbit Reveal).
"""

import csv
import random
import datetime as dt
import os

random.seed(42)  # reproducible
OUT = "out"
os.makedirs(OUT, exist_ok=True)

# 3-week window split into 3 comparable weeks (w0 oldest -> w2 most recent).
END_DATE = dt.datetime(2026, 6, 12, 23, 59, 59)
START_DATE = END_DATE - dt.timedelta(days=21)
WEEK_STARTS = [START_DATE + dt.timedelta(days=7 * i) for i in range(3)]

# How sessions spread across [w0, w1, w2] by trend -> creates the momentum signal
TREND_SPLIT = {
    "heating": [0.15, 0.30, 0.55],   # accelerating toward now
    "cooling": [0.55, 0.30, 0.15],   # fading
    "steady":  [0.34, 0.33, 0.33],
}

PAGES = {
    "/":                                  ("home",     "",                 0),
    "/products/ai-knowledge-hub":         ("product",  "AI Knowledge Hub", 2),
    "/products/ai-agent":                 ("product",  "AI Agent",         2),
    "/products/composer":                 ("product",  "Composer",         2),
    "/products/evaluator":                ("product",  "Evaluator",        2),
    "/products/sales-advisor":            ("product",  "Sales Advisor",    2),
    "/solutions/banking":                 ("vertical", "Banking",          1),
    "/solutions/insurance":               ("vertical", "Insurance",        1),
    "/solutions/retail":                  ("vertical", "Retail",           1),
    "/solutions/healthcare":              ("vertical", "Healthcare",       1),
    "/solutions/telecom":                 ("vertical", "Telecom",          1),
    "/solutions/government":              ("vertical", "Government",        1),
    "/pricing":                           ("intent",   "Pricing",          3),
    "/roi-calculator":                    ("intent",   "ROI Calculator",   3),
    "/request-demo":                      ("intent",   "Demo Request",     3),
    "/contact-sales":                     ("intent",   "Contact Sales",    3),
    "/best-knowledge-base-software-2026": ("content",  "",                 0),
    "/resources/km-for-dummies":          ("content",  "",                 0),
    "/resources/blog":                    ("content",  "",                 0),
    "/news":                              ("content",  "",                 0),
    "/company/about":                     ("content",  "",                 0),
    "/solve26":                           ("content",  "",                 0),
    "/careers":                           ("low",      "",                 0),
    "/privacy":                           ("low",      "",                 0),
}
INTENT_PAGES   = [p for p, v in PAGES.items() if v[0] == "intent"]
PRODUCT_PAGES  = [p for p, v in PAGES.items() if v[0] == "product"]
VERTICAL_PAGES = {v[1]: p for p, v in PAGES.items() if v[0] == "vertical"}
TOFU_PAGES     = [p for p, v in PAGES.items() if v[0] in ("home", "content")]

REFERRERS = [
    "https://www.google.com/", "https://www.google.com/search?q=ai+knowledge+management",
    "https://www.linkedin.com/", "https://www.gartner.com/reviews/market/...",
    "https://www.bing.com/", "-", "https://email.egain.com/campaign/solve26",
]
DESKTOP_UAS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.4 Safari/605.1.15",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36 Edg/124.0",
]
MOBILE_UAS = [
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_4 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148",
    "Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0 Mobile Safari/537.36",
]
BOT_UAS = [
    "Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)",
    "Mozilla/5.0 (compatible; bingbot/2.0; +http://www.bing.com/bingbot.htm)",
    "Mozilla/5.0 (compatible; AhrefsBot/7.0; +http://ahrefs.com/robot/)",
]
ASSETS = ["/assets/app.css", "/assets/main.js", "/assets/logo.png", "/assets/hero.webp", "/favicon.ico"]

# name, domain, industry, size, country, ip_prefix, n_ips, sessions, intent, vertical, trend
COMPANIES = [
    ("Wells Fargo",                "wellsfargo.com",   "Banking",       "200,000+", "US", "151.151.10.",  3, 9, "hot",  "Banking",       "heating"),
    ("JPMorgan Chase",             "jpmorganchase.com","Banking",       "250,000+", "US", "159.53.14.",   3, 8, "hot",  "Banking",       "steady"),
    ("MetLife",                    "metlife.com",      "Insurance",     "40,000+",  "US", "204.74.22.",   2, 8, "hot",  "Insurance",     "heating"),
    ("Rogue Credit Union",         "roguecu.org",      "Banking",       "500-1,000","US", "198.51.44.",   1, 7, "hot",  "Banking",       "heating"),
    ("Allstate",                   "allstate.com",     "Insurance",     "45,000+",  "US", "164.109.7.",   2, 7, "hot",  "Insurance",     "heating"),
    ("Citizens Bank",              "citizensbank.com", "Banking",       "18,000+",  "US", "162.119.5.",   2, 6, "warm", "Banking",       "steady"),
    ("Prudential Financial",       "prudential.com",   "Insurance",     "40,000+",  "US", "159.243.7.",   2, 6, "warm", "Insurance",     "steady"),
    ("T-Mobile",                   "t-mobile.com",     "Telecom",       "70,000+",  "US", "208.54.85.",   2, 6, "warm", "Telecom",       "heating"),
    ("Kaiser Permanente",          "kp.org",           "Healthcare",    "300,000+", "US", "199.106.13.",  2, 6, "warm", "Healthcare",    "heating"),
    ("SELCO Community Credit Union","selco.org",       "Banking",       "500-1,000","US", "192.0.66.",    1, 5, "warm", "Banking",       "heating"),
    ("Ally Financial",             "ally.com",         "Banking",       "11,000+",  "US", "12.130.60.",   1, 5, "warm", "Banking",       "cooling"),
    ("Nationwide",                 "nationwide.com",   "Insurance",     "25,000+",  "US", "167.239.2.",   2, 5, "warm", "Insurance",     "steady"),
    ("UnitedHealth Group",         "uhg.com",          "Healthcare",    "400,000+", "US", "198.45.18.",   2, 5, "warm", "Healthcare",    "steady"),
    ("Aviva (UK)",                 "aviva.co.uk",      "Insurance",     "20,000+",  "GB", "194.176.105.", 1, 5, "warm", "Insurance",     "cooling"),
    ("Verizon",                    "verizon.com",      "Telecom",       "100,000+", "US", "137.188.9.",   2, 5, "warm", "Telecom",       "steady"),
    ("Humana",                     "humana.com",       "Healthcare",    "65,000+",  "US", "192.231.4.",   1, 4, "warm", "Healthcare",    "steady"),
    ("Target Corporation",         "target.com",       "Retail",        "400,000+", "US", "161.69.30.",   1, 4, "warm", "Retail",        "steady"),
    ("Honeywell",                  "honeywell.com",    "Manufacturing", "95,000+",  "US", "150.207.3.",   1, 4, "warm", "Manufacturing", "heating"),
    ("Delta Air Lines",            "delta.com",        "Travel",        "100,000+", "US", "192.77.8.",    1, 4, "warm", "Travel",        "steady"),
    ("Best Buy",                   "bestbuy.com",      "Retail",        "90,000+",  "US", "208.71.44.",   1, 4, "cold", "Retail",        "heating"),
    ("Progressive",                "progressive.com",  "Insurance",     "50,000+",  "US", "208.42.3.",    1, 3, "cold", "Insurance",     "steady"),
    ("Cigna",                      "cigna.com",        "Healthcare",    "70,000+",  "US", "161.97.6.",    1, 3, "cold", "Healthcare",    "cooling"),
    ("Comcast Business",           "comcast.com",      "Telecom",       "180,000+", "US", "96.114.12.",   1, 3, "cold", "Telecom",       "cooling"),
    ("Boeing",                     "boeing.com",       "Manufacturing", "150,000+", "US", "130.76.96.",   2, 3, "cold", "Manufacturing", "steady"),
    ("Caterpillar",                "caterpillar.com",  "Manufacturing", "110,000+", "US", "162.94.11.",   1, 3, "cold", "Manufacturing", "cooling"),
    ("Lowe's",                     "lowes.com",        "Retail",        "300,000+", "US", "207.5.72.",    1, 3, "cold", "Retail",        "steady"),
    ("Vodafone",                   "vodafone.com",     "Telecom",       "90,000+",  "GB", "195.232.20.",  1, 3, "cold", "Telecom",       "steady"),
    ("City of Austin",             "austintexas.gov",  "Government",    "15,000+",  "US", "147.243.1.",   1, 3, "cold", "Government",     "heating"),
    ("State of California",        "ca.gov",           "Government",    "200,000+", "US", "134.186.5.",   1, 2, "cold", "Government",     "steady"),
    ("Marriott",                   "marriott.com",     "Travel",        "120,000+", "US", "204.62.40.",   1, 2, "cold", "Travel",        "steady"),
]

ISP_BLOCKS = [
    ("73.181.", "Comcast Cable"), ("98.207.", "Comcast Cable"), ("71.105.", "Verizon FiOS"),
    ("172.58.", "T-Mobile (mobile)"), ("174.193.", "AT&T Internet"),
    ("104.7.", "Charter Spectrum"), ("68.105.", "Cox Communications"),
]

log_rows = []


def rand_dt_in_week(wi):
    """Random business-hour-biased timestamp inside week wi (0,1,2)."""
    lo = WEEK_STARTS[wi]
    hi = min(lo + dt.timedelta(days=7), END_DATE)
    span = int((hi - lo).total_seconds())
    while True:
        d = lo + dt.timedelta(seconds=random.randint(0, span))
        if d.weekday() >= 5 and random.random() < 0.7:
            continue
        if 8 <= d.hour <= 18 or random.random() < 0.25:
            return d


def emit_session(ip, ua, pages, base_time):
    t = base_time
    prev = None
    for i, path in enumerate(pages):
        ref = random.choice(REFERRERS) if i == 0 else f"https://www.egain.com{prev}"
        status = 200 if random.random() > 0.03 else random.choice([301, 404])
        log_rows.append((t, ip, "GET", path, status, random.randint(8000, 60000), ref, ua))
        for asset in random.sample(ASSETS, k=random.randint(1, 3)):
            log_rows.append((t + dt.timedelta(seconds=random.randint(0, 2)), ip, "GET", asset,
                             200, random.randint(500, 9000), f"https://www.egain.com{path}", ua))
        prev = path
        t += dt.timedelta(seconds=random.randint(15, 240))


def pages_for_intent(intent, vertical):
    pages = ["/"]
    vpage = VERTICAL_PAGES.get(vertical)
    if intent == "hot":
        pages += random.sample(PRODUCT_PAGES, k=random.randint(2, 3))
        if vpage: pages.append(vpage)
        pages += random.sample(INTENT_PAGES, k=random.randint(1, 2))
    elif intent == "warm":
        pages += random.sample(PRODUCT_PAGES, k=random.randint(1, 2))
        if vpage: pages.append(vpage)
        if random.random() < 0.3: pages.append(random.choice(INTENT_PAGES))
        pages.append(random.choice(TOFU_PAGES))
    else:
        pages += random.sample(TOFU_PAGES, k=random.randint(1, 2))
        if random.random() < 0.3 and vpage: pages.append(vpage)
    rest = pages[1:]; random.shuffle(rest)
    return [pages[0]] + rest


# --- Corporate (identifiable) traffic, distributed across weeks by trend ---
for (name, domain, industry, size, country, prefix, n_ips, sessions, intent, vertical, trend) in COMPANIES:
    ips = [prefix + str(random.randint(2, 250)) for _ in range(n_ips)]
    weights = TREND_SPLIT[trend]
    for _ in range(sessions):
        wi = random.choices([0, 1, 2], weights=weights)[0]
        ip = random.choice(ips)
        ua = random.choice(DESKTOP_UAS if random.random() > 0.2 else MOBILE_UAS)
        emit_session(ip, ua, pages_for_intent(intent, vertical), rand_dt_in_week(wi))

# --- Anonymous residential/ISP traffic (the realistic majority) ---
for _ in range(1600):
    prefix, _isp = random.choice(ISP_BLOCKS)
    ip = prefix + f"{random.randint(2,250)}.{random.randint(2,250)}"
    ua = random.choice(MOBILE_UAS if random.random() > 0.4 else DESKTOP_UAS)
    pages = ["/"] + random.sample(TOFU_PAGES, k=random.randint(0, 2))
    if random.random() < 0.15:
        pages.append(random.choice(PRODUCT_PAGES))
    emit_session(ip, ua, pages, rand_dt_in_week(random.randint(0, 2)))

# --- Bot traffic (filtered out in analysis) ---
for _ in range(200):
    ip = f"66.249.{random.randint(64,95)}.{random.randint(2,250)}"
    log_rows.append((rand_dt_in_week(random.randint(0, 2)), ip, "GET",
                     random.choice(list(PAGES.keys())), 200, random.randint(8000, 40000),
                     "-", random.choice(BOT_UAS)))

log_rows.sort(key=lambda r: r[0])


def apache_ts(d):
    return d.strftime("%d/%b/%Y:%H:%M:%S -0700")

with open(f"{OUT}/egain_weblogs.log", "w") as f:
    for (d, ip, method, path, status, size, ref, ua) in log_rows:
        f.write(f'{ip} - - [{apache_ts(d)}] "{method} {path} HTTP/1.1" {status} {size} "{ref}" "{ua}"\n')

with open(f"{OUT}/egain_weblogs.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["timestamp", "ip", "method", "path", "status", "bytes", "referer", "user_agent"])
    for (d, ip, method, path, status, size, ref, ua) in log_rows:
        w.writerow([d.isoformat(), ip, method, path, status, size, ref, ua])

with open(f"{OUT}/ip_enrichment_seed.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["ip_block", "company", "domain", "industry", "employee_size", "country", "type"])
    for (name, domain, industry, size, country, prefix, *_rest) in COMPANIES:
        w.writerow([prefix + "0/24", name, domain, industry, size, country, "corporate"])
    for prefix, isp in ISP_BLOCKS:
        w.writerow([prefix + "0.0/16", "", "", "", "", "US", f"isp:{isp}"])

print(f"Total log lines: {len(log_rows)}")
print(f"Window: {START_DATE.date()} -> {END_DATE.date()} (3 weeks)")
print(f"Identifiable companies: {len(COMPANIES)} | Anonymous sessions: ~1600 | Bot hits: 200")
print("Files written to ./out/")
