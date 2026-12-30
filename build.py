"""Download Leverkusen's 2023/24 Bundesliga matches from StatsBomb open data and reduce them to data.json.

Each event file is read in memory and dropped, so nothing big is kept on disk.
Run: python build.py
"""
from __future__ import annotations

import json
import time
import urllib.request
from collections import defaultdict
from pathlib import Path

BASE = "https://raw.githubusercontent.com/statsbomb/open-data/master/data"
COMP, SEASON, TEAM = 9, 281, "Bayer Leverkusen"
OUT = Path(__file__).with_name("data.json")


def get(path: str):
    for i in range(4):
        try:
            with urllib.request.urlopen(f"{BASE}/{path}", timeout=60) as r:
                return json.load(r)
        except Exception:
            if i == 3:
                raise
            time.sleep(3 * (i + 1))


def progressive(start, end) -> bool:
    """At least 10 yards closer to the goal line, ending in the final 60 yards (pitch is 120 long)."""
    return end[0] - start[0] >= 10 and end[0] >= 60


def minutes_played(events) -> dict[str, float]:
    """Minutes per player from the starting XI and substitutions (red cards not subtracted)."""
    end = max(e["minute"] + e["second"] / 60 for e in events)
    on, off = {}, {}
    for e in events:
        if e["team"]["name"] != TEAM:
            continue
        if e["type"]["name"] == "Starting XI":
            for p in e["tactics"]["lineup"]:
                on[p["player"]["name"]] = 0.0
        elif e["type"]["name"] == "Substitution":
            t = e["minute"] + e["second"] / 60
            off[e["player"]["name"]] = t
            on[e["substitution"]["replacement"]["name"]] = t
    return {p: round(off.get(p, end) - t0, 1) for p, t0 in on.items()}


def match(m: dict, players: dict) -> dict:
    ev = get(f"events/{m['match_id']}.json")
    home = m["home_team"]["home_team_name"] == TEAM
    opp = m["away_team"]["away_team_name"] if home else m["home_team"]["home_team_name"]
    gf, ga = (m["home_score"], m["away_score"]) if home else (m["away_score"], m["home_score"])
    shot_xg = {e["id"]: e["shot"]["statsbomb_xg"] for e in ev if e["type"]["name"] == "Shot"}
    shots, passes, own = [], {"us": 0, "them": 0}, {"for": 0, "against": 0}
    for e in ev:
        kind, ours = e["type"]["name"], e["team"]["name"] == TEAM
        if kind == "Shot" and e["period"] < 5:   # period 5 is a shoot-out (none in the league)
            s = e["shot"]
            shots.append({"team": "us" if ours else "them", "player": e["player"]["name"], "min": e["minute"],
                          "x": e["location"][0], "y": e["location"][1], "xg": round(s["statsbomb_xg"], 3),
                          "goal": s["outcome"]["name"] == "Goal", "pen": s["type"]["name"] == "Penalty",
                          "body": s["body_part"]["name"]})
            if ours:
                p = players[e["player"]["name"]]
                p["shots"] += 1; p["xg"] += s["statsbomb_xg"]; p["goals"] += s["outcome"]["name"] == "Goal"
                p["npxg"] += 0 if s["type"]["name"] == "Penalty" else s["statsbomb_xg"]
        elif kind == "Pass":
            passes["us" if ours else "them"] += 1
            pa = e["pass"]
            if ours and "outcome" not in pa:   # completed
                p = players[e["player"]["name"]]
                p["passes"] += 1
                p["prog"] += progressive(e["location"], pa["end_location"])
                if pa.get("goal_assist"):
                    p["assists"] += 1
                if pa.get("assisted_shot_id"):
                    p["xa"] += shot_xg.get(pa["assisted_shot_id"], 0)
        elif kind == "Own Goal For":
            own["for" if ours else "against"] += 1
        elif kind == "Pressure" and ours:
            players[e["player"]["name"]]["pressures"] += 1
    for name, mins in minutes_played(ev).items():
        players[name]["minutes"] += mins
        players[name]["apps"] += 1
    xf = sum(s["xg"] for s in shots if s["team"] == "us")
    xa = sum(s["xg"] for s in shots if s["team"] == "them")
    return {"id": m["match_id"], "date": m["match_date"], "week": m["match_week"], "opponent": opp, "home": home,
            "gf": gf, "ga": ga, "result": "W" if gf > ga else "D" if gf == ga else "L",
            "xg_for": round(xf, 2), "xg_against": round(xa, 2),
            "possession": round(100 * passes["us"] / max(1, passes["us"] + passes["them"]), 1),
            "own_goals_for": own["for"], "own_goals_against": own["against"], "shots": shots}


def main():
    ms = sorted(get(f"matches/{COMP}/{SEASON}.json"), key=lambda m: m["match_date"])
    blank = lambda: dict.fromkeys(["minutes", "apps", "shots", "goals", "xg", "npxg", "assists", "xa",
                                   "passes", "prog", "pressures"], 0)
    players = defaultdict(blank)
    out = []
    for i, m in enumerate(ms, 1):
        out.append(match(m, players))
        print(f"{i}/{len(ms)} {out[-1]['date']} {out[-1]['opponent']} {out[-1]['gf']}-{out[-1]['ga']}")
    table = [{"player": n, **{k: round(v, 2) if isinstance(v, float) else v for k, v in p.items()}}
             for n, p in players.items() if p["minutes"] > 0]
    table.sort(key=lambda p: (-p["goals"], -p["xg"]))
    OUT.write_text(json.dumps({"team": TEAM, "season": "2023/24", "source": "StatsBomb open data",
                               "matches": out, "players": table}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    OUT.with_name("data.js").write_text("window.DATA=" + OUT.read_text(encoding="utf-8") + ";\n", encoding="utf-8")
    print("wrote", OUT, OUT.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()
