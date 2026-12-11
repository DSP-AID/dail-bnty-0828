"""Tests for bnty_0828 predictions: range-width rule, pre-kickoff filing, hand-checked math."""
import csv
import json
import math
import os
import subprocess
import sys
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
PRED_PATH = os.path.join(HERE, "predictions.json")

# Hand-computed from data/qb_games.csv:
#   Brungard 12 games sum=3150 mean=262.5 -> point 263, [floor(210.0), 210+floor(105.0)] = [210, 315]
#   Gutierrez 5 games sum=559 mean=111.8 -> point 112, [floor(89.44), 89+floor(44.72)] = [89, 133]
#   Rutherford 4 games sum=1032 mean=258.0 -> point 258, [floor(206.4), 206+floor(103.2)] = [206, 309]
EXPECTED = {
    "Beau Brungard": (263, 210, 315),
    "Jackson Gutierrez": (112, 89, 133),
    "Gavin Rutherford": (258, 206, 309),
}


def _load():
    with open(PRED_PATH) as f:
        return json.load(f)


def test_generator_runs_and_file_is_fresh():
    r = subprocess.run([sys.executable, os.path.join(HERE, "predict.py")],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    _load()  # must parse


def test_range_width_at_most_40_percent():
    for p in _load()["predictions"]:
        width = p["high"] - p["low"]
        assert width <= 0.40 * p["point"], f"{p['qb']}: width {width} > 40% of {p['point']}"


def test_filed_before_every_kickoff():
    data = _load()
    filed = datetime.fromisoformat(data["filed_at_utc"].replace("Z", "+00:00"))
    for p in data["predictions"]:
        kickoff = datetime.fromisoformat(p["kickoff_utc"].replace("Z", "+00:00"))
        assert filed < kickoff, f"filed after kickoff for {p['game']}"


def test_projections_match_hand_computed_values():
    by_qb = {p["qb"]: p for p in _load()["predictions"]}
    assert set(by_qb) == set(EXPECTED)
    for qb, (point, low, high) in EXPECTED.items():
        p = by_qb[qb]
        assert (p["point"], p["low"], p["high"]) == (point, low, high), qb
        # independently recompute from the shipped CSV
        with open(os.path.join(HERE, "data", "qb_games.csv"), newline="") as f:
            yards = [int(r["pass_yards"]) for r in csv.DictReader(f) if r["qb"] == qb]
        mean = sum(yards) / len(yards)
        assert p["point"] == math.floor(mean + 0.5)
        assert p["low"] == math.floor(0.8 * mean)
        assert p["high"] == p["low"] + math.floor(0.4 * mean)
        assert p["games_used"] == len(yards)


def test_three_distinct_games_one_qb_each():
    preds = _load()["predictions"]
    assert len(preds) == 3
    assert len({p["game"] for p in preds}) == 3
    assert len({p["qb"] for p in preds}) == 3
