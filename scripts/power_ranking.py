"""Power rankings from start.gg brackets: everyone, and Rice players only.

Usage (from the project root):
  python scripts/power_ranking.py fetch <event-slug> [<event-slug> ...]
      e.g. tournament/best-of-the-nest-4-2026-27-season/event/botn-singles-5-entry
      Saves each finished event to data/results/. Needs STARTGG_TOKEN in .env.
  python scripts/power_ranking.py unknown [--from YYYY-MM-DD] [--to YYYY-MM-DD]
      Lists players whose Rice status isn't saved yet.
  python scripts/power_ranking.py mark [--rice TAG ...] [--not-rice TAG ...]
  python scripts/power_ranking.py alias OTHER_TAG MAIN_TAG      (same person, two tags)
  python scripts/power_ranking.py rank [--from ...] [--to ...] [--min-events N] [--json]

How a score is built (0-100 within each list):
  40% wins and losses, weighted by seeds. Beating a high seed is worth more, and beating
      someone seeded above you earns an upset bonus. Losing to a low seed costs more.
  30% placement, relative to the size of the event.
  30% head-to-head against the other people on the same list.
Then, if two neighbors are within CLOSE points and the lower one leads their head-to-head,
they swap. DQs never count. Standard library only.
"""
import argparse
import datetime as dt
import json
import math
import pathlib
import re
import sys
import time
import urllib.error
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
RESULTS = ROOT / "data" / "results"
PLAYERS = ROOT / "data" / "players.json"
WEIGHTS = {"sets": 0.40, "placement": 0.30, "h2h": 0.30}
CLOSE = 5.0          # points within which a head-to-head lead swaps two neighbors
SHRINK = 0.5         # pulls down averages built on few events (1 event counts 67%, 4 count 89%)

ENTRANTS = """query($slug: String!, $page: Int!) { event(slug: $slug) {
  name startAt state numEntrants tournament { name }
  entrants(query: {page: $page, perPage: 60}) { pageInfo { totalPages }
    nodes { id initialSeedNum standing { placement }
      participants { gamerTag prefix user { id } } } } } }"""
SETS = """query($slug: String!, $page: Int!) { event(slug: $slug) {
  sets(page: $page, perPage: 40, sortType: STANDARD, filters: {state: [3]}) {
    pageInfo { totalPages }
    nodes { id winnerId displayScore fullRoundText slots { entrant { id } } } } } }"""


# ---- files ----
def key(tag):
    return re.sub(r"\s+", " ", tag).strip().lower()


def load_players():
    if PLAYERS.exists():
        return json.loads(PLAYERS.read_text(encoding="utf-8"))
    return {"players": {}, "aliases": {}}


def save_players(p):
    PLAYERS.write_text(json.dumps(p, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def load_events(start=None, end=None):
    events = [json.loads(f.read_text(encoding="utf-8")) for f in sorted(RESULTS.glob("*.json"))]
    events = [e for e in events if (not start or e["date"] >= start) and (not end or e["date"] <= end)]
    if not events:
        sys.exit("No saved results in that date range. Run `fetch` first.")
    return sorted(events, key=lambda e: e["date"])


# ---- start.gg ----
def gql(query, variables, tok):
    from startgg_conflicts import API
    req = urllib.request.Request(API, json.dumps({"query": query, "variables": variables}).encode(), {
        "Content-Type": "application/json", "Authorization": f"Bearer {tok}",
        "User-Agent": "club-power-ranking"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                data = json.load(r)
            break
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt < 3:
                time.sleep(15)
                continue
            sys.exit(f"start.gg API error {e.code}: {e.read()[:300]!r}")
    if data.get("errors"):
        sys.exit(f"start.gg query error: {data['errors'][:2]}")
    if not data["data"]["event"]:
        sys.exit(f"No event at {variables['slug']}. Use the full tournament/.../event/... slug.")
    return data["data"]["event"]


def pages(query, field, slug, tok):
    page, nodes = 1, []
    while True:
        ev = gql(query, {"slug": slug, "page": page}, tok)
        nodes += ev[field]["nodes"] or []
        if page >= (ev[field]["pageInfo"]["totalPages"] or 1):
            return ev, nodes
        page += 1
        time.sleep(0.8)


def convert(slug, ev, entrants, sets, date):
    """start.gg nodes -> the saved format. Singles only."""
    ids, out = {}, []
    for n in entrants:
        if len(n["participants"]) != 1:
            sys.exit(f"{slug} is not a singles event.")
        p = n["participants"][0]
        ids[n["id"]] = p["gamerTag"]
        out.append({"tag": p["gamerTag"], "sponsor": p.get("prefix") or "",
                    "user_id": (p.get("user") or {}).get("id"), "seed": n["initialSeedNum"],
                    "placement": (n.get("standing") or {}).get("placement")})
    rows = []
    for s in sets:
        pair = [sl["entrant"]["id"] for sl in s["slots"] if sl.get("entrant")]
        if len(pair) != 2 or s["winnerId"] not in pair:
            continue
        loser = pair[0] if pair[1] == s["winnerId"] else pair[1]
        rows.append({"winner": ids[s["winnerId"]], "loser": ids[loser],
                     "dq": (s.get("displayScore") or "").strip().upper() == "DQ",
                     "score": s.get("displayScore") or "", "round": s.get("fullRoundText") or ""})
    return {"slug": slug, "tournament": ev["tournament"]["name"], "event": ev["name"], "date": date,
            "entrants": out, "sets": rows}


def cmd_fetch(a):
    from startgg_conflicts import central, token
    tok = token()
    RESULTS.mkdir(parents=True, exist_ok=True)
    for slug in a.slugs:
        slug = re.sub(r"^https?://(www\.)?start\.gg/", "", slug).strip("/")
        m = re.match(r"(tournament/([^/]+)/event/[^/]+)", slug)
        if not m:
            sys.exit(f"Not an event link: {slug}")
        ev, entrants = pages(ENTRANTS, "entrants", m[1], tok)
        if ev["state"] not in ("COMPLETED", 3):
            print(f"SKIPPED {m[1]}: not finished yet")
            continue
        _, sets = pages(SETS, "sets", m[1], tok)
        data = convert(m[1], ev, entrants, sets, central(ev["startAt"]).date().isoformat())
        path = RESULTS / (m[1].replace("tournament/", "").replace("/event/", "__") + ".json")
        path.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Saved {data['tournament']}: {len(entrants)} entrants, {len(data['sets'])} sets")


# ---- identity ----
class People:
    """Merges entries by start.gg account, saved alias, or identical tag."""

    def __init__(self, events, saved):
        self.saved, self.alias = saved, {key(k): key(v) for k, v in saved["aliases"].items()}
        self.name, self.sponsor, by_user = {}, {}, {}
        for e in events:
            for n in e["entrants"]:
                k, u = key(n["tag"]), n.get("user_id")
                if u and u in by_user and self.resolve(k) != by_user[u]:
                    self.alias[self.resolve(k)] = by_user[u]
                k = self.resolve(k)
                if u:
                    by_user.setdefault(u, k)
                self.name[k] = n["tag"]
                if n.get("sponsor"):
                    self.sponsor[k] = n["sponsor"]

    def resolve(self, k):
        seen = set()
        while k in self.alias and k not in seen:
            seen.add(k)
            k = self.alias[k]
        return k

    def id(self, tag):
        return self.resolve(key(tag))

    def rice(self, pid):
        """True, False, or None if nobody has said."""
        for k, v in self.saved["players"].items():
            if self.resolve(key(k)) == pid:
                return v.get("rice")
        return None


# ---- scoring ----
def strength(rank, size):
    """1.0 for 1st down to 0.0 for last, on a log scale because brackets are."""
    return max(0.0, 1 - math.log2(max(rank, 1)) / math.log2(max(size, 2)))


def tier(seed):
    """How many bracket rounds deep a seed is: 1,2,3,4,5,7,9,13,17,25,33..."""
    n, cut, steps = 0, 1, [1, 2, 3, 4, 5, 7]
    while True:
        cut = steps[n] if n < len(steps) else (2 ** (n // 2) + 1 if n % 2 == 0 else 3 * 2 ** (n // 2 - 1) + 1)
        if seed < cut:
            return n - 1
        n += 1


def upset(winner_seed, loser_seed):
    return max(0, tier(winner_seed) - tier(loser_seed))


def win_value(winner_seed, loser_seed, size):
    return 1 + 2 * strength(loser_seed, size) + 0.5 * upset(winner_seed, loser_seed)


def loss_cost(winner_seed, loser_seed, size):
    return 0.5 + 1.5 * (1 - strength(winner_seed, size)) + 0.5 * upset(winner_seed, loser_seed)


def normalize(d):
    lo, hi = min(d.values()), max(d.values())
    return {k: (100 * (v - lo) / (hi - lo) if hi > lo else 50.0) for k, v in d.items()}


def rank(events, people, include=lambda pid: True, min_events=1):
    stats, h2h = {}, {}
    for e in events:
        played = [s for s in e["sets"] if not s["dq"]]
        seeds = {people.id(n["tag"]): n["seed"] or len(e["entrants"]) for n in e["entrants"]}
        place = {people.id(n["tag"]): n["placement"] for n in e["entrants"]}
        size = len(e["entrants"])
        active = {people.id(s[side]) for s in played for side in ("winner", "loser")}
        for pid in active:
            st = stats.setdefault(pid, {"events": 0, "w": 0, "l": 0, "sets": 0.0, "place": 0.0,
                                        "places": {}, "best": None})
            st["events"] += 1
            st["places"][e["tournament"]] = place[pid]
            st["place"] += 100 * strength(place[pid] or size, size)
        for s in played:
            w, l = people.id(s["winner"]), people.id(s["loser"])
            v = win_value(seeds[w], seeds[l], size)
            stats[w]["w"] += 1
            stats[l]["l"] += 1
            stats[w]["sets"] += v
            stats[l]["sets"] -= loss_cost(seeds[w], seeds[l], size)
            if not stats[w]["best"] or v > stats[w]["best"][0]:
                stats[w]["best"] = (v, people.name[l], seeds[l], seeds[w], e["tournament"])
            h2h.setdefault(w, {}).setdefault(l, [0, 0])[0] += 1
            h2h.setdefault(l, {}).setdefault(w, [0, 0])[1] += 1
    pool = [p for p in stats if include(p) and stats[p]["events"] >= min_events]
    if not pool:
        return [], h2h
    sets = normalize({p: stats[p]["sets"] / (stats[p]["events"] + SHRINK) for p in pool})
    plc = normalize({p: stats[p]["place"] / (stats[p]["events"] + SHRINK) for p in pool})
    base = {p: (sets[p] + plc[p]) / 200 for p in pool}
    raw = {}
    for p in pool:
        opp = {o: r for o, r in h2h.get(p, {}).items() if o in base}
        # Leading a strong player counts for more; trailing a weak one hurts more.
        total = sum(((w - l) / (w + l)) * ((0.5 + base[o]) if w >= l else (1.5 - base[o]))
                    for o, (w, l) in opp.items())
        raw[p] = total / (len(opp) + 2)
    direct = normalize(raw)
    rows = [{"id": p, "player": people.name[p], "sponsor": people.sponsor.get(p, ""),
             "rice": people.rice(p), "sets_score": sets[p], "placement_score": plc[p],
             "h2h_score": direct[p],
             "score": WEIGHTS["sets"] * sets[p] + WEIGHTS["placement"] * plc[p] + WEIGHTS["h2h"] * direct[p],
             "events": stats[p]["events"], "wins": stats[p]["w"], "losses": stats[p]["l"],
             "placements": stats[p]["places"], "best_win": stats[p]["best"], "note": ""} for p in pool]
    rows.sort(key=lambda r: (-r["score"], r["player"].lower()))
    swapped = set()
    for i in range(1, len(rows)):          # one pass, each pair at most once, so cycles can't loop
        a, b = rows[i - 1], rows[i]
        w, l = h2h.get(b["id"], {}).get(a["id"], (0, 0))
        if w > l and a["score"] - b["score"] <= CLOSE and frozenset((a["id"], b["id"])) not in swapped:
            swapped.add(frozenset((a["id"], b["id"])))
            b["note"] = f"moved above {a['player']} on head-to-head ({w}-{l})"
            rows[i - 1], rows[i] = b, a
    for i, r in enumerate(rows, 1):
        r["rank"] = i
    return rows, h2h


# ---- commands ----
def cmd_unknown(a):
    events = load_events(a.start, a.end)
    people = People(events, load_players())
    rows, _ = rank(events, people)
    todo = [r for r in rows if r["rice"] is None]
    for r in todo:
        tag = f"{r['sponsor']} | {r['player']}" if r["sponsor"] else r["player"]
        print(f"{tag}  ({r['events']} event{'s' * (r['events'] != 1)}, {r['wins']}-{r['losses']})")
    print(f"\n{len(todo)} of {len(rows)} players have no saved Rice status.")


def cmd_mark(a):
    p, today = load_players(), dt.date.today().isoformat()
    for tags, val in ((a.rice, True), (a.not_rice, False)):
        for t in tags or []:
            old = next((k for k in p["players"] if key(k) == key(t)), t)
            p["players"][old] = {**p["players"].get(old, {}), "rice": val, "updated": today}
            print(f"Saved: {old} = {'Rice' if val else 'not Rice'}")
    save_players(p)


def cmd_alias(a):
    p = load_players()
    if People([], p).resolve(key(a.main)) == key(a.other):
        sys.exit("Those two are already linked the other way round.")
    p["aliases"][a.other] = a.main
    save_players(p)
    print(f"Saved: {a.other} is the same person as {a.main}")


def table(title, rows):
    print(f"## {title}\n\n| Rank | Player | Score | Sets W-L | Events | Best win |\n|---|---|---|---|---|---|")
    for r in rows:
        b = r["best_win"]
        best = f"{b[1]} (seed {b[2]}, as seed {b[3]})" if b else "-"
        print(f"| {r['rank']} | {r['player']} | {r['score']:.1f} | {r['wins']}-{r['losses']} | {r['events']} | {best} |")
    for r in rows:
        if r["note"]:
            print(f"- {r['player']} {r['note']}")
    print()


def cmd_rank(a):
    events = load_events(a.start, a.end)
    people = People(events, load_players())
    everyone, h2h = rank(events, people, min_events=a.min_events)
    rice, _ = rank(events, people, lambda p: people.rice(p) is True, a.min_events)
    unknown = [r["player"] for r in everyone if r["rice"] is None]
    if a.json:
        names = {r["id"]: r["player"] for r in everyone}
        print(json.dumps({"events": [e["tournament"] for e in events], "everyone": everyone, "rice": rice,
                          "unknown_rice_status": unknown,
                          "head_to_head": {names[p]: {names[o]: f"{w}-{l}" for o, (w, l) in d.items() if o in names}
                                           for p, d in h2h.items() if p in names}}, indent=1, ensure_ascii=False))
        return
    print("Events: " + ", ".join(f"{e['tournament']} ({e['date']})" for e in events) + "\n")
    table("Everyone", everyone)
    table("Rice only", rice)
    if unknown:
        print(f"NOT IN THE RICE LIST YET, status unknown ({len(unknown)}): " + ", ".join(unknown))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("fetch"); f.add_argument("slugs", nargs="+"); f.set_defaults(fn=cmd_fetch)
    m = sub.add_parser("mark"); m.add_argument("--rice", nargs="+"); m.add_argument("--not-rice", nargs="+")
    m.set_defaults(fn=cmd_mark)
    al = sub.add_parser("alias"); al.add_argument("other"); al.add_argument("main"); al.set_defaults(fn=cmd_alias)
    for name, fn in (("unknown", cmd_unknown), ("rank", cmd_rank)):
        s = sub.add_parser(name)
        s.add_argument("--from", dest="start"); s.add_argument("--to", dest="end")
        s.set_defaults(fn=fn)
        if name == "rank":
            s.add_argument("--min-events", type=int, default=1); s.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")   # Windows consoles default to cp1252
    a.fn(a)


if __name__ == "__main__":
    main()
