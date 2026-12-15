"""Look up start.gg tournaments: search by name, or dump one tournament's page content.

Usage:
  python scripts/startgg_tournament.py search "Best of the Nest"
  python scripts/startgg_tournament.py show <tournament-slug>      (prints JSON)
"""
import json
import sys
import urllib.request

sys.path.insert(0, __file__.rsplit("\\", 1)[0].rsplit("/", 1)[0])
from startgg_conflicts import API, central, token  # noqa: E402

SEARCH = """query($n: String!) { tournaments(query: {perPage: 50, filter: {name: $n}}) {
  nodes { name slug startAt numAttendees venueName city } } }"""

SHOW = """query($s: String!) { tournament(slug: $s) {
  name slug startAt endAt timezone numAttendees isOnline
  venueName venueAddress city addrState postalCode mapsPlaceId lat lng
  hashtag primaryContact primaryContactType rules
  images { type url width height }
  links { facebook discord }
  owner { player { gamerTag } }
  events { name slug startAt numEntrants isOnline
           type competitionTier state
           videogame { name } phases { name bracketType } }
} }"""


def gql(query, variables):
    req = urllib.request.Request(API, json.dumps({"query": query, "variables": variables}).encode(), {
        "Content-Type": "application/json", "Authorization": f"Bearer {token()}",
        "User-Agent": "club-page-builder"})
    data = json.load(urllib.request.urlopen(req, timeout=30))
    if data.get("errors"):
        sys.exit(f"start.gg error: {data['errors'][:2]}")
    return data["data"]


if __name__ == "__main__":
    cmd, arg = sys.argv[1], sys.argv[2]
    if cmd == "search":
        nodes = gql(SEARCH, {"n": arg})["tournaments"]["nodes"] or []
        for t in sorted(nodes, key=lambda t: t["startAt"] or 0):
            print(f"{central(t['startAt']).date()} | {t['name']} | {t['slug']} | "
                  f"{t['numAttendees']} attendees | {t['venueName']} | {t['city']}")
    elif cmd == "show":
        print(json.dumps(gql(SHOW, {"s": arg})["tournament"], indent=2))
