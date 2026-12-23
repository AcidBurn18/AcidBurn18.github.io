#!/bin/bash
# Cron wrapper: load private env, run the updater, log output.
set -a; . "$HOME/.config/portfolio-stats.env"; set +a
cd "$(dirname "$0")/.." && /usr/bin/python3 scripts/update_stats.py >> "$HOME/.config/portfolio-stats.log" 2>&1
