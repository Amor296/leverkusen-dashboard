"""Checks from SPEC.md (D1-D4) against data.json."""
import json
from pathlib import Path

D = json.loads(Path(__file__).with_name("data.json").read_text(encoding="utf-8"))
M, P = D["matches"], D["players"]


def test_d1_all_matches():
    assert len(M) == 34


def test_d2_season_record():
    r = [m["result"] for m in M]
    assert (r.count("W"), r.count("D"), r.count("L")) == (28, 6, 0)
    assert (sum(m["gf"] for m in M), sum(m["ga"] for m in M)) == (89, 24)


def test_d3_goals_match_scores():
    for m in M:
        us = sum(s["goal"] for s in m["shots"] if s["team"] == "us") + m["own_goals_for"]
        them = sum(s["goal"] for s in m["shots"] if s["team"] == "them") + m["own_goals_against"]
        assert (us, them) == (m["gf"], m["ga"]), m["opponent"]


def test_d4_players():
    assert all(1 <= p["minutes"] <= 34 * 130 for p in P)
    assert sum(p["goals"] for p in P) + sum(m["own_goals_for"] for m in M) == 89
