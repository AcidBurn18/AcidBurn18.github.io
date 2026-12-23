# Daily stats snapshot

`update_stats.py` reads Home Assistant (solar generation, savings, host uptime) and Grafana/Loki (DNS query totals), writes anonymized totals to `../stats.json`, and commits and pushes it. The hero stat strip in `index.html` loads that file.

Config comes from environment variables in `~/.config/portfolio-stats.env` (never committed):

    HA_URL=...         HA_TOKEN=...
    GRAFANA_URL=...    LOKI_DS_UID=...
    ARTICLE_COUNT=52

Scheduled with cron via `run_daily.sh`. It must run inside the home network.
