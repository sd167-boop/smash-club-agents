"""Find Smash Ultimate tournaments that could conflict with Best of the Nest.

Usage:
  python scripts/startgg_conflicts.py --month 2027-02
  python scripts/startgg_conflicts.py --month 2027-02 --json

Reads STARTGG_TOKEN from .env at the project root. Standard library only.

It reports, for every day in the month:
  - local: Ultimate events within RADIUS of Rice University (in-person only)
  - big:   Texas Ultimate events with BIG_MIN+ attendees, anywhere in the state
  - weekly: recurring local weeklies (seen 3+ times in the last 8 weeks on that
            weekday) that don't have a start.gg page for that date yet
"""
import argparse
import calendar
import datetime as dt
import json
import pathlib
import re
import sys
import time
import urllib.error
import urllib.request

API = "https://api.start.gg/gql/alpha"
ULTIMATE_ID = 1386
RICE = "29.7174,-95.4018"
RADIUS = "25mi"
BIG_MIN = 150
OWN_SERIES = re.compile(r"best of the nest", re.I)
ROOT = pathlib.Path(__file__).resolve().parent.parent

QUERY = """
query Tourneys($page: Int!, $filter: TournamentPageFilter!) {
  tournaments(query: {page: $page, perPage: 40, sortBy: "startAt asc", filter: $filter}) {
    pageInfo { totalPages }
    nodes {
      name slug startAt endAt city addrState venueName numAttendees isOnline
      events(filter: {videogameId: [%d]}) { name startAt numEntrants }
    }
  }
}
""" % ULTIMATE_ID


# ---- Central Time without tzdata (US DST: 2nd Sun of March -> 1st Sun of Nov) ----
def _nth_sunday(year, month, n):
    d = dt.date(year, month, 1)
    d += dt.timedelta(days=(6 - d.weekday()) % 7)
    return d + dt.timedelta(weeks=n - 1)


def central(ts):
    """Unix timestamp -> naive local datetime in America/Chicago."""
    utc = dt.datetime.fromtimestamp(ts, dt.timezone.utc).replace(tzinfo=None)
    y = utc.year
    dst_start = dt.datetime.combine(_nth_sunday(y, 3, 2), dt.time(8))   # 2am CST = 08:00 UTC
    dst_end = dt.datetime.combine(_nth_sunday(y, 11, 1), dt.time(7))    # 2am CDT = 07:00 UTC
    offset = -5 if dst_start <= utc < dst_end else -6
    return utc + dt.timedelta(hours=offset)


def to_ts(local_dt):
    """Naive Central datetime -> unix timestamp (good to within the DST hour)."""
    guess = local_dt + dt.timedelta(hours=6)
    off = central(guess.replace(tzinfo=dt.timezone.utc).timestamp()) - guess
    return int((local_dt - off).replace(tzinfo=dt.timezone.utc).timestamp())


# ---- API ----
def token():
    env = ROOT / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8").splitlines():
            if line.strip().startswith("STARTGG_TOKEN="):
                val = line.split("=", 1)[1].strip().strip('"')
                if val:
                    return val
    sys.exit("No start.gg token: put STARTGG_TOKEN=... in .env (see .env comments).")


def gql(variables, tok):
    body = json.dumps({"query": QUERY, "variables": variables}).encode()
    req = urllib.request.Request(API, body, {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {tok}",
        "User-Agent": "club-conflict-checker",
    })
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                data = json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt < 3:
                time.sleep(15)
                continue
            sys.exit(f"start.gg API error {e.code}: {e.read()[:300]!r}")
        if data.get("errors"):
            sys.exit(f"start.gg query error: {data['errors'][:2]}")
        return data["data"]["tournaments"]
    sys.exit("start.gg rate limit kept failing; try again in a minute.")


def fetch(filter_, tok):
    out, page = [], 1
    while True:
        res = gql({"page": page, "filter": filter_}, tok)
        out += res["nodes"] or []
        if page >= (res["pageInfo"]["totalPages"] or 1):
            return out
        page += 1
        time.sleep(0.8)  # stay well under 80 requests/minute


def summarize(t):
    evs = t.get("events") or []
    start = min([e["startAt"] for e in evs if e.get("startAt")] or [t["startAt"]])
    entrants = max([e.get("numEntrants") or 0 for e in evs] or [0])
    local = central(start)
    return {
        "name": t["name"],
        "url": f"https://www.start.gg/{t['slug']}",
        "date": local.date().isoformat(),
        "weekday": local.strftime("%A"),
        "start_time": local.strftime("%I:%M %p").lstrip("0"),
        "city": t.get("city") or "",
        "venue": t.get("venueName") or "",
        "entrants": entrants or t.get("numAttendees") or 0,
    }


def stem(name):
    s = re.sub(r"#\s*\d+|\b(vol(ume)?|week|wk|no)\.?\s*\d+|\d+", "", name, flags=re.I)
    return re.sub(r"[^a-z]+", " ", s.lower()).strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--month", required=True, help="YYYY-MM")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    y, m = map(int, a.month.split("-"))
    first = dt.datetime(y, m, 1)
    last = dt.datetime(y, m, calendar.monthrange(y, m)[1], 23, 59, 59)
    after, before = to_ts(first), to_ts(last)
    tok = token()
    base = {"videogameIds": [ULTIMATE_ID]}

    local_raw = fetch({**base, "afterDate": after, "beforeDate": before,
                       "location": {"distanceFrom": RICE, "distance": RADIUS}}, tok)
    state_raw = fetch({**base, "afterDate": after, "beforeDate": before,
                       "addrState": "TX"}, tok)
    hist_from = dt.datetime.now() - dt.timedelta(weeks=8)
    hist_raw = fetch({**base, "afterDate": to_ts(hist_from), "beforeDate": int(time.time()),
                      "location": {"distanceFrom": RICE, "distance": RADIUS}}, tok)

    def keep(t):
        return not t.get("isOnline") and not OWN_SERIES.search(t["name"])

    local = [summarize(t) for t in local_raw if keep(t)]
    local_urls = {e["url"] for e in local}
    big = [summarize(t) for t in state_raw if keep(t)]
    big = [e for e in big if e["entrants"] >= BIG_MIN and e["url"] not in local_urls]

    # recurring weeklies: same name stem + weekday, 3+ times in the last 8 weeks
    groups = {}
    for e in (summarize(t) for t in hist_raw if keep(t)):
        groups.setdefault((stem(e["name"]), e["weekday"]), []).append(e)
    weeklies = []
    for (st, wd), evs in groups.items():
        if len(evs) >= 3 and st:
            latest = max(evs, key=lambda e: e["date"])
            series = re.sub(r"\s*(#|\bvol\.?|\bweek)?\s*\d+\b.*$", "", latest["name"], flags=re.I)
            weeklies.append({"series": series or latest["name"], "stem": st, "weekday": wd,
                             "times_seen": len(evs), "usual_start": latest["start_time"],
                             "city": latest["city"], "url": latest["url"],
                             "typical_entrants": sorted(e["entrants"] for e in evs)[len(evs) // 2]})

    days = []
    for d in range(1, last.day + 1):
        day = dt.date(y, m, d)
        iso, wd = day.isoformat(), day.strftime("%A")
        loc = [e for e in local if e["date"] == iso]
        stems_today = {stem(e["name"]) for e in loc}
        wk = [w for w in weeklies if w["weekday"] == wd and w["stem"] not in stems_today]
        bg = [e for e in big if e["date"] == iso]
        days.append({"date": iso, "weekday": wd, "local": loc, "big": bg,
                     "likely_weeklies": wk,
                     "clear": not (loc or bg or wk)})

    report = {"month": a.month, "radius": RADIUS, "center": "Rice University",
              "big_event_min": BIG_MIN, "recurring_weeklies": weeklies, "days": days}
    if a.json:
        print(json.dumps(report, indent=2))
        return

    print(f"# Conflicts for {a.month} (Ultimate, {RADIUS} of Rice + Texas {BIG_MIN}+)\n")
    if weeklies:
        print("## Recurring local weeklies (last 8 weeks)")
        for w in weeklies:
            print(f"- {w['weekday']}s: {w['series']} ({w['city']}, ~{w['usual_start']}, "
                  f"~{w['typical_entrants']} entrants, seen {w['times_seen']}x) {w['url']}")
        print()
    print("## Day by day")
    for d in days:
        if d["clear"]:
            print(f"- {d['weekday'][:3]} {d['date']}: clear")
            continue
        print(f"- {d['weekday'][:3]} {d['date']}:")
        for e in d["local"]:
            print(f"    - LOCAL: {e['name']} - {e['start_time']}, {e['city']}, "
                  f"{e['entrants']} entrants - {e['url']}")
        for w in d["likely_weeklies"]:
            print(f"    - LIKELY WEEKLY (no page yet): {w['series']} ~{w['usual_start']}")
        for e in d["big"]:
            print(f"    - BIG TX EVENT: {e['name']} - {e['city']}, {e['entrants']} entrants - {e['url']}")


if __name__ == "__main__":
    main()
