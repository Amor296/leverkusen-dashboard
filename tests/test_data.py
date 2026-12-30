"""Checks from references/SPEC.md against data/processed/data.json."""
import json
from pathlib import Path

D = json.loads((Path(__file__).resolve().parents[1] / "data" / "processed" / "data.json").read_text(encoding="utf-8"))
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


def test_goal_lists_match_scores():
    for m in M:
        assert sum(g["team"] == "us" for g in m["goals"]) == m["gf"], m["opponent"]
        assert sum(g["team"] == "them" for g in m["goals"]) == m["ga"], m["opponent"]


def test_match_details():
    for m in M:
        assert m["formation"]["us"] and m["formation"]["them"]
        assert len(m["network"]["nodes"]) == 11
        s = m["stats"]["us"]
        assert 0 < s["passes_ok"] <= s["passes"] and s["shots"] == sum(x["team"] == "us" for x in m["shots"])


def test_player_games_add_up():
    for p in P:
        assert sum(g[2] for g in p["games"]) == p["goals"]
        assert len(p["games"]) == p["apps"]
