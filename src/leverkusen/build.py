"""Build the season: download Leverkusen's 34 Bundesliga 2023/24 matches and reduce them to data/processed/data.json and docs/data.js.

Each event file is read in memory and dropped, so nothing big is kept on disk.
Run from the repository root: python -m src.leverkusen.build
"""
from __future__ import annotations

import json
from collections import Counter, defaultdict

from .config import COMP, DATA, SEASON, SITE_DATA, TEAM
from .dataset import get
from .features import card, in_box, minutes_played, pass_network, progressive, t

STAT_KEYS = ["passes", "passes_ok", "pressures", "shots", "corners", "fouls", "yellow", "red", "tackles",
             "interceptions", "dribbles_ok", "crosses", "final_third_passes", "box_entries"]
PLAYER_KEYS = ["minutes", "apps", "starts", "shots", "on_target", "goals", "xg", "npxg", "assists", "xa", "key_passes",
               "passes", "passes_ok", "prog", "crosses", "dribbles", "dribbles_ok", "tackles", "interceptions",
               "pressures", "recoveries"]



def match(m: dict, players: dict, names: dict, idx: int) -> dict:
    ev = get(f"events/{m['match_id']}.json")
    for side in get(f"lineups/{m['match_id']}.json"):
        for p in side["lineup"]:
            names[p["player_name"]] = p.get("player_nickname") or p["player_name"]
    home = m["home_team"]["home_team_name"] == TEAM
    opp = m["away_team"]["away_team_name"] if home else m["home_team"]["home_team_name"]
    gf, ga = (m["home_score"], m["away_score"]) if home else (m["away_score"], m["home_score"])
    nm = lambda n: names.get(n, n)
    shot_xg = {e["id"]: e["shot"]["statsbomb_xg"] for e in ev if e["type"]["name"] == "Shot"}
    assister = {}
    for e in ev:
        if e["type"]["name"] == "Pass" and e["pass"].get("assisted_shot_id"):
            assister[e["pass"]["assisted_shot_id"]] = e["player"]["name"]
    shots, goals, own = [], [], {"for": 0, "against": 0}
    stats = {"us": dict.fromkeys(STAT_KEYS, 0), "them": dict.fromkeys(STAT_KEYS, 0)}
    formation = {}
    per = defaultdict(lambda: [0, 0, 0.0, 0])   # this match: minutes, goals, xg, assists
    for e in ev:
        kind, ours = e["type"]["name"], e["team"]["name"] == TEAM
        side = stats["us" if ours else "them"]
        who = e.get("player", {}).get("name")
        P = players[who] if ours and who else None
        if kind == "Starting XI":
            formation["us" if ours else "them"] = "-".join(str(e["tactics"]["formation"]))
        elif kind == "Shot" and e["period"] < 5:
            s = e["shot"]; goal = s["outcome"]["name"] == "Goal"
            on_t = s["outcome"]["name"] in ("Goal", "Saved", "Saved To Post")
            row = {"team": "us" if ours else "them", "player": nm(who), "min": e["minute"],
                   "x": e["location"][0], "y": e["location"][1], "xg": round(s["statsbomb_xg"], 3), "goal": goal,
                   "pen": s["type"]["name"] == "Penalty", "body": s["body_part"]["name"], "play": e["play_pattern"]["name"],
                   "outcome": s["outcome"]["name"]}
            shots.append(row)
            side["shots"] += 1
            if goal:
                goals.append({"team": row["team"], "min": e["minute"] + (0 if e["period"] < 2 else 0), "player": nm(who),
                              "assist": nm(assister[e["id"]]) if e["id"] in assister else "", "xg": row["xg"],
                              "pen": row["pen"], "body": row["body"], "play": row["play"], "box": in_box(e["location"])})
            if P:
                P["shots"] += 1; P["on_target"] += on_t; P["xg"] += s["statsbomb_xg"]; P["goals"] += goal
                P["npxg"] += 0 if row["pen"] else s["statsbomb_xg"]
                per[who][1] += goal; per[who][2] += s["statsbomb_xg"]
                P["shotmap"].append([e["location"][0], e["location"][1], round(s["statsbomb_xg"], 3), int(goal)])
        elif kind == "Pass":
            pa = e["pass"]; ok = "outcome" not in pa
            if pa.get("type", {}).get("name") == "Corner":
                side["corners"] += 1
            side["passes"] += 1; side["passes_ok"] += ok
            side["crosses"] += bool(pa.get("cross"))
            if ok and pa["end_location"][0] >= 80 and e["location"][0] < 80:
                side["final_third_passes"] += 1
            if ok and in_box(pa["end_location"]) and not in_box(e["location"]):
                side["box_entries"] += 1
            if P:
                P["passes"] += 1; P["passes_ok"] += ok; P["crosses"] += bool(pa.get("cross"))
                if ok:
                    P["prog"] += progressive(e["location"], pa["end_location"])
                if pa.get("shot_assist") or pa.get("goal_assist"):
                    P["key_passes"] += 1
                if pa.get("goal_assist"):
                    P["assists"] += 1; per[who][3] += 1
                if pa.get("assisted_shot_id"):
                    P["xa"] += shot_xg.get(pa["assisted_shot_id"], 0)
        elif kind == "Own Goal For":
            own["for" if ours else "against"] += 1
            goals.append({"team": "us" if ours else "them", "min": e["minute"], "player": "Own goal", "assist": "",
                          "xg": 0, "pen": False, "body": "", "play": e["play_pattern"]["name"], "box": True, "og": True})
        elif kind == "Pressure":
            side["pressures"] += 1
            if P: P["pressures"] += 1
        elif kind == "Duel" and e["duel"]["type"]["name"] == "Tackle":
            side["tackles"] += 1
            if P: P["tackles"] += 1
        elif kind == "Interception":
            side["interceptions"] += 1
            if P: P["interceptions"] += 1
        elif kind == "Dribble":
            ok = e["dribble"]["outcome"]["name"] == "Complete"
            side["dribbles_ok"] += ok
            if P: P["dribbles"] += 1; P["dribbles_ok"] += ok
        elif kind == "Ball Recovery" and P:
            P["recoveries"] += 1
        elif kind == "Foul Committed":
            side["fouls"] += 1
        c = card(e) if kind in ("Foul Committed", "Bad Behaviour") else None
        if c:
            side["red" if "Red" in c else "yellow"] += 1
        if ours and who and "position" in e:
            players[who]["positions"][e["position"]["name"]] += 1
    mins = minutes_played(ev, TEAM)
    first_sub = min([b for a, b in mins.values() if a == 0 and b < max(b for _, b in mins.values())] or [90])
    for who, (a, b) in mins.items():
        P = players[who]; P["minutes"] += b - a; P["apps"] += 1; P["starts"] += a == 0
        per[who][0] = round(b - a)
        P["games"].append([idx, per[who][0], per[who][1], round(per[who][2], 2), per[who][3]])
    goals.sort(key=lambda g: g["min"])
    xf = sum(s["xg"] for s in shots if s["team"] == "us")
    xa = sum(s["xg"] for s in shots if s["team"] == "them")
    return {"id": m["match_id"], "date": m["match_date"], "week": m["match_week"], "opponent": opp, "home": home,
            "stadium": (m.get("stadium") or {}).get("name", ""), "referee": (m.get("referee") or {}).get("name", ""),
            "gf": gf, "ga": ga, "result": "W" if gf > ga else "D" if gf == ga else "L",
            "xg_for": round(xf, 2), "xg_against": round(xa, 2),
            "possession": round(100 * stats["us"]["passes"] / max(1, stats["us"]["passes"] + stats["them"]["passes"]), 1),
            "own_goals_for": own["for"], "own_goals_against": own["against"], "formation": formation,
            "stats": stats, "goals": goals, "shots": shots, "network": pass_network(ev, names, first_sub, TEAM)}


def main():
    ms = sorted(get(f"matches/{COMP}/{SEASON}.json"), key=lambda m: m["match_date"])
    blank = lambda: {**dict.fromkeys(PLAYER_KEYS, 0), "positions": Counter(), "shotmap": [], "games": []}
    players, names, out = defaultdict(blank), {}, []
    for i, m in enumerate(ms):
        out.append(match(m, players, names, i))
        print(f"{i + 1}/{len(ms)} {out[-1]['date']} {out[-1]['opponent']} {out[-1]['gf']}-{out[-1]['ga']}")
    table = []
    for n, p in players.items():
        if p["minutes"] <= 0:
            continue
        row = {"player": names.get(n, n), "full": n, "position": p["positions"].most_common(1)[0][0] if p["positions"] else ""}
        row.update({k: round(p[k], 2) if isinstance(p[k], float) else p[k] for k in PLAYER_KEYS})
        row["shotmap"], row["games"] = p["shotmap"], p["games"]
        table.append(row)
    table.sort(key=lambda p: (-p["goals"], -p["xg"]))
    DATA.parent.mkdir(parents=True, exist_ok=True)
    DATA.write_text(json.dumps({"team": TEAM, "season": "2023/24", "source": "StatsBomb open data",
                               "matches": out, "players": table}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    SITE_DATA.write_text("window.DATA=" + DATA.read_text(encoding="utf-8") + ";\n", encoding="utf-8")
    print("wrote", DATA, DATA.stat().st_size // 1024, "KB and", SITE_DATA)


if __name__ == "__main__":
    main()
