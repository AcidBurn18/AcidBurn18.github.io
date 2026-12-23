#!/usr/bin/env python3
"""Daily snapshot of homelab stats -> stats.json, then commit and push.

Reads Home Assistant (solar, uptime) and Grafana/Loki (DNS). Internal URLs and
the token come from environment variables (see scripts/README.md); only the
finished, anonymized numbers are written to stats.json.
"""
import json, os, subprocess, sys, time, urllib.parse, urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HA_URL = os.environ["HA_URL"].rstrip("/")
HA_TOKEN = os.environ["HA_TOKEN"]
GRAFANA_URL = os.environ["GRAFANA_URL"].rstrip("/")
LOKI_UID = os.environ["LOKI_DS_UID"]
ARTICLES = int(os.environ.get("ARTICLE_COUNT", "52"))

def get(url, headers=None):
    req = urllib.request.Request(url, headers=headers or {})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)

def ha(entity):
    return get(f"{HA_URL}/api/states/{entity}", {"Authorization": f"Bearer {HA_TOKEN}"})["state"]

def loki(expr):
    q = urllib.parse.urlencode({"query": expr, "time": int(time.time())})
    d = get(f"{GRAFANA_URL}/api/datasources/proxy/uid/{LOKI_UID}/loki/api/v1/query?{q}")
    return float(d["data"]["result"][0]["value"][1])

kwh = float(ha("sensor.solar_yield_utl_solar_total_energy"))
saved = float(ha("sensor.solar_yield_utl_total_savings"))
boot = datetime.fromisoformat(ha("sensor.proxmox_uptime"))
uptime_days = (datetime.now(timezone.utc) - boot).days

total = loki('sum(count_over_time({job="adguard"}[7d]))')
blocked = loki('sum(count_over_time({job="adguard"} !~ `"Result":\\s*\\{\\s*\\}` [7d]))')

stats = {
    "as_of": datetime.now().strftime("%d %b %Y"),
    "articles": ARTICLES,
    "solar_kwh": round(kwh),
    "solar_saved_inr": round(saved),
    "uptime_days": uptime_days,
    "dns_per_day": round(total / 7),
    "dns_blocked_pct": round(100 * blocked / total),
}
out = ROOT / "stats.json"
old = out.read_text() if out.exists() else ""
new = json.dumps(stats, indent=2) + "\n"
if new == old:
    print("no change"); sys.exit(0)
out.write_text(new)
run = lambda *a: subprocess.run(a, cwd=ROOT, check=True)
run("git", "add", "stats.json")
run("git", "commit", "-m", f"chore: daily stats snapshot ({stats['as_of']})")
run("git", "push")
print("updated", stats)
