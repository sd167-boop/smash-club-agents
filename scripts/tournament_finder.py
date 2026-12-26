"""Suggest Smash Ultimate tournaments to go to that don't clash with our own dates.

Usage (from the project root):
  python scripts/tournament_finder.py --from 2027-01-01 --to 2027-04-30 [--json]
  Options: --avoid YYYY-MM-DD ...   extra days to keep free (exams, trips)
           --nearby 60 --regional 300 --regional-min 25 --major-min 300

Three groups, in person only:
  nearby    within --nearby miles of Rice, any size
  regional  within --regional miles with --regional-min+ people signed up
  major     anywhere in the US with --major-min+ people signed up
Sign-ups are counted today, so a major that just opened can look small. The skill covers
that with a web search. Needs STARTGG_TOKEN in .env. Standard library only.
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
from startgg_conflicts import API, OWN_SERIES, RICE, ULTIMATE_ID, central, stem, to_ts, token  # noqa: E402

SCHEDULE = ROOT / "data" / "schedule.json"
QUERY = """query($page: Int!, $filter: TournamentPageFilter!) {
  tournaments(query: {page: $page, perPage: 40, sortBy: "startAt asc", filter: $filter}) {
    pageInfo { totalPages }
    nodes { name slug startAt endAt city addrState venueName numAttendees isOnline lat lng
      isRegistrationOpen registrationClosesAt
      events(filter: {videogameId: [%d]}) { name numEntrants } } } }""" % ULTIMATE_ID


def fetch(filter_, tok):
    out, page = [], 1
    while True:
        body = json.dumps({"query": QUERY, "variables": {"page": page, "filter": filter_}}).encode()
        req = urllib.request.Request(API, body, {"Content-Type": "application/json",
                                                 "Authorization": f"Bearer {tok}",
                                                 "User-Agent": "club-tournament-finder"})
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
        res = data["data"]["tournaments"]
        out += res["nodes"] or []
        if page >= (res["pageInfo"]["totalPages"] or 1):
            return out
        page += 1
        time.sleep(0.8)


def miles(lat, lng):
    if lat is None or lng is None:
        return None
    a, b = (math.radians(float(x)) for x in RICE.split(","))
    c, d = math.radians(float(lat)), math.radians(float(lng))
    h = math.sin((c - a) / 2) ** 2 + math.cos(a) * math.cos(c) * math.sin((d - b) / 2) ** 2
    return 3959 * 2 * math.asin(math.sqrt(h))


def our_days(nodes, avoid):
    """date -> what we have on. From schedule.json, our published pages, and --avoid."""
    days = {}
    if SCHEDULE.exists():
        for t in json.loads(SCHEDULE.read_text(encoding="utf-8"))["tournaments"]:
            days[dt.date.fromisoformat(t["date"])] = t["name"]
    for t in nodes:
        if OWN_SERIES.search(t["name"]) and (t.get("addrState") == "TX"):
            days.setdefault(central(t["startAt"]).date(), t["name"])
    for d in avoid or []:
        days[dt.date.fromisoformat(d)] = "kept free"
    return days


def pick(nodes, days, a):
    good, clashes, seen = [], [], set()
    for t in nodes:
        if t["slug"] in seen or t.get("isOnline") or not t.get("events") or OWN_SERIES.search(t["name"]):
            continue
        seen.add(t["slug"])
        start = central(t["startAt"]).date()
        # Ends just after midnight still belong to the night before.
        end = max(start, (central(t.get("endAt") or t["startAt"]) - dt.timedelta(hours=6)).date())
        size, dist = t.get("numAttendees") or 0, miles(t.get("lat"), t.get("lng"))
        if size >= a.major_min:
            group = "major"
        elif dist is not None and dist <= a.nearby:
            group = "nearby"
        elif dist is not None and dist <= a.regional and size >= a.regional_min:
            group = "regional"
        else:
            continue
        far = dist is None or dist > a.nearby
        item = {"group": group, "name": t["name"], "url": f"https://www.start.gg/{t['slug']}",
                "start": start.isoformat(), "end": end.isoformat(), "weekday": start.strftime("%A"),
                "city": ", ".join(x for x in (t.get("city"), t.get("addrState")) if x),
                "miles": None if dist is None else round(dist), "signed_up": size,
                "registration_open": t.get("isRegistrationOpen"),
                "registration_closes": central(t["registrationClosesAt"]).date().isoformat()
                if t.get("registrationClosesAt") else None, "warning": ""}
        hit = [n for d, n in days.items() if start <= d <= end]
        if hit:
            clashes.append({**item, "warning": f"same day as {hit[0]}"})
            continue
        near = [n for d, n in days.items() if start - dt.timedelta(1) == d or end + dt.timedelta(1) == d]
        if far and near:
            item["warning"] = f"day before or after {near[0]}, tight for travel"
        good.append(item)
    return good, clashes


def collapse(items):
    """Weeklies show once, with all their free dates."""
    groups = {}
    for i in items:
        groups.setdefault((i["group"], stem(i["name"]) or i["name"], i["weekday"]), []).append(i)
    out = []
    for g in groups.values():
        first = dict(min(g, key=lambda i: i["start"]))
        first["dates"] = sorted(i["start"] for i in g)
        first["signed_up"] = max(i["signed_up"] for i in g)
        first["warning"] = "; ".join(sorted({i["warning"] for i in g if i["warning"]}))
        out.append(first)
    return sorted(out, key=lambda i: i["start"])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--from", dest="start", required=True)
    ap.add_argument("--to", dest="end", required=True)
    ap.add_argument("--avoid", nargs="+")
    ap.add_argument("--nearby", type=float, default=60)
    ap.add_argument("--regional", type=float, default=300)
    ap.add_argument("--regional-min", type=int, default=25)
    ap.add_argument("--major-min", type=int, default=300)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    first, last = (dt.datetime.fromisoformat(x) for x in (a.start, a.end))
    nodes = fetch({"videogameIds": [ULTIMATE_ID], "countryCode": "US", "hasOnlineEvents": False,
                   "afterDate": to_ts(first), "beforeDate": to_ts(last + dt.timedelta(hours=23, minutes=59))},
                  token())
    days = our_days(nodes, a.avoid)
    good, clashes = pick(nodes, days, a)
    ours = {d.isoformat(): n for d, n in sorted(days.items()) if a.start <= d.isoformat() <= a.end}
    report = {"from": a.start, "to": a.end, "our_dates": ours, "scanned": len(nodes),
              "suggestions": collapse(good), "clashes": collapse(clashes)}
    if a.json:
        print(json.dumps(report, indent=1, ensure_ascii=False))
        return
    print("Our dates: " + (", ".join(f"{d} ({n})" for d, n in ours.items()) or "none in this range"))
    for g, title in (("major", "Majors"), ("regional", "Regional"), ("nearby", "Nearby")):
        print(f"\n## {title}")
        rows = [i for i in report["suggestions"] if i["group"] == g]
        for i in rows:
            extra = f" [{i['warning']}]" if i["warning"] else ""
            print(f"- {', '.join(i['dates'])}: {i['name']}, {i['city']}, {i['miles']} mi, "
                  f"{i['signed_up']} signed up{extra} {i['url']}")
        if not rows:
            print("- none found")
    if report["clashes"]:
        print("\n## Skipped (clash with ours)")
        for i in report["clashes"]:
            print(f"- {i['start']}: {i['name']}, {i['city']} ({i['warning']})")


if __name__ == "__main__":
    main()
