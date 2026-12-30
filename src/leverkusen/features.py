"""Football metrics computed from StatsBomb events: progressive passes, box entries, minutes played, cards, pass networks."""
from collections import Counter, defaultdict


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


def pass_network(ev, names, until: float, team: str):
    """Average positions of the starting XI and how often they passed to each other, up to the first substitution."""
    starters = next(e for e in ev if e["type"]["name"] == "Starting XI" and e["team"]["name"] == team)["tactics"]["lineup"]
    ids = [p["player"]["name"] for p in starters]
    pos = defaultdict(list)
    pairs = Counter()
    for e in ev:
        if e["team"]["name"] != team or e["type"]["name"] != "Pass" or t(e) >= until or e["period"] > 2:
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
