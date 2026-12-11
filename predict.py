#!/usr/bin/env python3
"""bnty_0828: QB passing-yard projections for the Sat 2026-12-12 college football slate.

Method (documented in README.md):
  point projection = season mean of the QB's documented starts, rounded half-up
  range            = [floor(0.8*mean), floor(0.8*mean) + floor(0.4*mean)]
                     -> width is <= 40% of the point projection, as the bounty requires

Stdlib only. Run: python3 predict.py   (writes predictions.json next to this file)
"""
import csv
import json
import math
import os
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))

# The three picked games. Kickoff times: Army-Navy from ESPN (event 401862844);
# FCS quarterfinals from the home/away team Wikipedia schedule entries (local times
# converted to UTC: SDSU 11:00 a.m. CT, SFA 2:00 p.m. CT).
GAMES = [
    {
        "game": "Army Black Knights vs Navy Midshipmen",
        "qb": "Jackson Gutierrez",
        "team": "Navy",
        "kickoff_utc": "2026-12-12T20:00:00Z",
        "kickoff_source": "ESPN schedule API, event id 401862844",
    },
    {
        "game": "Youngstown State at South Dakota State (FCS quarterfinal)",
        "qb": "Beau Brungard",
        "team": "Youngstown State",
        "kickoff_utc": "2026-12-12T17:00:00Z",
        "kickoff_source": "team wiki schedule entries: SDSU 11:00 a.m. CT / YSU 12:00 p.m. ET (same instant)",
    },
    {
        "game": "Austin Peay at Stephen F. Austin (FCS quarterfinal)",
        "qb": "Gavin Rutherford",
        "team": "Stephen F. Austin",
        "kickoff_utc": "2026-12-12T20:00:00Z",
        "kickoff_source": "team wiki schedule entries: both sides list 2:00 p.m. CT",
    },
]


def load_logs():
    logs = {}
    with open(os.path.join(HERE, "data", "qb_games.csv"), newline="") as f:
        for row in csv.DictReader(f):
            logs.setdefault(row["qb"], []).append(int(row["pass_yards"]))
    return logs


def project(yards):
    mean = sum(yards) / len(yards)
    point = math.floor(mean + 0.5)  # round half-up (not banker's rounding)
    low = math.floor(0.8 * mean)
    high = low + math.floor(0.4 * mean)
    assert high - low <= 0.40 * point, f"range wider than 40% of point for mean={mean}"
    return {
        "point": point,
        "low": low,
        "high": high,
        "games_used": len(yards),
        "season_mean": round(mean, 1),
    }


def parse_utc(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def main():
    logs = load_logs()
    filed_at = datetime.now(timezone.utc)
    predictions = []
    for g in GAMES:
        p = project(logs[g["qb"]])
        assert filed_at < parse_utc(g["kickoff_utc"]), f"filed after kickoff: {g['game']}"
        predictions.append({**g, **p})
    out = {
        "bounty": "bnty_0828",
        "filed_at_utc": filed_at.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "range_rule": "width <= 40% of point projection",
        "predictions": predictions,
    }
    path = os.path.join(HERE, "predictions.json")
    with open(path, "w") as f:
        json.dump(out, f, indent=2)
        f.write("\n")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
