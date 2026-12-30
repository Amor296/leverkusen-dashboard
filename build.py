"""Download Leverkusen's 2023/24 Bundesliga matches from StatsBomb open data and reduce them to data.json (+ data.js).

Each event file is read in memory and dropped, so nothing big is kept on disk.
Run: python build.py
"""
from __future__ import annotations

import json
import time
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path

BASE = "https://raw.githubusercontent.com/statsbomb/open-data/master/data"
COMP, SEASON, TEAM = 9, 281, "Bayer Leverkusen"
OUT = Path(__file__).with_name("data.json")
STAT_KEYS = ["passes", "passes_ok", "pressures", "shots", "corners", "fouls", "yellow", "red", "tackles",
             "interceptions", "dribbles_ok", "crosses", "final_third_passes", "box_entries"]
PLAYER_KEYS = ["minutes", "apps", "starts", "shots", "on_target", "goals", "xg", "npxg", "assists", "xa", "key_passes",
               "passes", "passes_ok", "prog", "crosses", "dribbles", "dribbles_ok", "tackles", "interceptions",
               "pressures", "recoveries"]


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


def in_box(loc) -> bool:
    return loc[0] >= 102 and 18 <= loc[1] <= 62


def t(e) -> float:
    return e["minute"] + e["second"] / 60


def minutes_played(events, team) -> dict[str, tuple[float, float]]:
    """(on, off) minute per player from the starting XI and substitutions (red cards not subtracted)."""
    end = max(t(e) for e in events)
    on, off = {}, {}
    for e in events:
        if e["team"]["name"] != team:
            continue
        if e["type"]["name"] == "Starting XI":
            for p in e["tactics"]["lineup"]:
                on[p["player"]["name"]] = 0.0
        elif e["type"]["name"] == "Substitution":
            off[e["player"]["name"]] = t(e)
            on[e["substitution"]["replacement"]["name"]] = t(e)
    return {p: (t0, off.get(p, end)) for p, t0 in on.items()}


def card(e):
    for k in ("foul_committed", "bad_behaviour"):
        c = e.get(k, {}).get("card", {}).get("name")
        if c:
            return c
    return None


def pass_network(ev, names, until: float):
    """Average positions of the starting XI and how often they passed to each other, up to the first substitution."""
    starters = next(e for e in ev if e["type"]["name"] == "Starting XI" and e["team"]["name"] == TEAM)["tactics"]["lineup"]
    ids = [p["player"]["name"] for p in starters]
    pos = defaultdict(list)
    pairs = Counter()
    for e in ev:
        if e["team"]["name"] != TEAM or e["type"]["name"] != "Pass" or t(e) >= until or e["period"] > 2:
            continue
        pa = e["pass"]
        if "outcome" in pa or "recipient" not in pa:
            continue
        a, b = e["player"]["name"], pa["recipient"]["name"]
        if a in ids and b in ids:
            pos[a].append(e["location"]); pos[b].append(pa["end_location"])
            pairs[tuple(sorted((ids.index(a), ids.index(b))))] += 1
    nodes = []
    for p in starters:
        n = p["player"]["name"]; L = pos[n] or [[60, 40]]
        nodes.append({"name": names.get(n, n), "no": p["jersey_number"], "pos": p["position"]["name"],
                      "x": round(sum(x for x, _ in L) / len(L), 1), "y": round(sum(y for _, y in L) / len(L), 1),
                      "n": len(pos[n])})
    edges = [[i, j, c] for (i, j), c in pairs.items() if c >= 3]
    return {"until": round(until), "nodes": nodes, "edges": edges}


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
            "stats": stats, "goals": goals, "shots": shots, "network": pass_network(ev, names, first_sub)}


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
    OUT.write_text(json.dumps({"team": TEAM, "season": "2023/24", "source": "StatsBomb open data",
                               "matches": out, "players": table}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    OUT.with_name("data.js").write_text("window.DATA=" + OUT.read_text(encoding="utf-8") + ";\n", encoding="utf-8")
    print("wrote", OUT, OUT.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()
