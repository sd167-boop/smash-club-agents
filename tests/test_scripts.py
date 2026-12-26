"""Offline checks: python tests/test_scripts.py"""
import argparse
import datetime as dt
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "scripts"))
import power_ranking as pr  # noqa: E402
import tournament_finder as tf  # noqa: E402
from startgg_conflicts import to_ts  # noqa: E402

SAVED = {"players": {"Ann": {"rice": True}, "Cy": {"rice": True}, "Bo": {"rice": False}}, "aliases": {"annie": "Ann"}}


def event(date, seeds, sets):
    places = {t: i + 1 for i, t in enumerate(seeds)}
    return {"tournament": date, "date": date,
            "entrants": [{"tag": t, "sponsor": "", "user_id": None, "seed": s, "placement": places[t]}
                         for t, s in seeds.items()],
            "sets": [{"winner": w, "loser": l, "dq": dq} for w, l, dq in sets]}


def test_seeds():
    assert [pr.tier(s) for s in (1, 2, 3, 4, 5, 7, 9, 13, 17, 25, 33)] == list(range(11))
    assert pr.upset(17, 1) == 8 and pr.upset(1, 17) == 0
    assert pr.win_value(5, 1, 16) > pr.win_value(5, 12, 16)          # beating a higher seed is worth more
    assert pr.win_value(12, 3, 16) > pr.win_value(2, 3, 16)          # and more again as the underdog
    assert pr.loss_cost(12, 3, 16) > pr.loss_cost(1, 3, 16)          # losing to a low seed costs more


def test_ranking():
    ev = [event("2026-01-01", {"Ann": 1, "Bo": 2, "Cy": 3, "Di": 4},
                [("Ann", "Bo", False), ("Ann", "Cy", False), ("Bo", "Cy", False), ("Cy", "Di", True)]),
          event("2026-02-01", {"annie": 1, "Bo": 2}, [("annie", "Bo", False)])]
    people = pr.People(ev, SAVED)
    rows, _ = pr.rank(ev, people)
    assert [r["id"] for r in rows] == ["ann", "bo", "cy"]            # Di only had a DQ, so isn't ranked
    assert rows[0]["wins"] == 3 and rows[0]["events"] == 2           # the alias was merged
    rice, _ = pr.rank(ev, people, lambda p: people.rice(p) is True)
    assert [r["id"] for r in rice] == ["ann", "cy"]


def test_convert():
    ent = [{"id": i, "initialSeedNum": i, "standing": {"placement": i},
            "participants": [{"gamerTag": t, "prefix": None, "user": None}]} for i, t in ((1, "A"), (2, "B"))]
    sets = [{"winnerId": 2, "displayScore": "DQ", "fullRoundText": "GF", "slots": [{"entrant": {"id": 1}}, {"entrant": {"id": 2}}]}]
    out = pr.convert("s", {"tournament": {"name": "T"}, "name": "E"}, ent, sets, "2026-01-01")
    assert out["sets"][0] == {"winner": "B", "loser": "A", "dq": True, "score": "DQ", "round": "GF"}


def test_finder():
    def t(name, start, end, size, lat, lng, st="TX"):
        return {"name": name, "slug": "tournament/" + name.replace(" ", "-"), "startAt": to_ts(dt.datetime.fromisoformat(start)),
                "endAt": to_ts(dt.datetime.fromisoformat(end)), "city": "X", "addrState": st, "numAttendees": size,
                "isOnline": False, "lat": lat, "lng": lng, "events": [{"name": "Singles"}]}
    a = argparse.Namespace(nearby=60, regional=300, regional_min=100, major_min=300)
    days = {dt.date(2027, 2, 13): "Ours"}
    nodes = [t("Weekly 1", "2027-02-05T19:00", "2027-02-06T01:00", 20, 29.76, -95.37),
             t("Weekly 2", "2027-02-12T19:00", "2027-02-13T01:00", 25, 29.76, -95.37),  # ends 1 AM: not a clash
             t("Same Day", "2027-02-13T12:00", "2027-02-13T20:00", 40, 29.76, -95.37),
             t("Big Weekend", "2027-02-12T09:00", "2027-02-14T20:00", 900, 33.7, -84.4, "GA"),
             t("Next Day Major", "2027-02-14T09:00", "2027-02-15T20:00", 900, 33.7, -84.4, "GA"),
             t("Dallas Small", "2027-02-20T12:00", "2027-02-20T20:00", 30, 32.78, -96.8),
             t("Dallas Regional", "2027-02-20T12:00", "2027-02-20T20:00", 150, 32.78, -96.8)]
    good, clash = tf.pick(nodes, days, a)
    assert {i["name"] for i in clash} == {"Same Day", "Big Weekend"}
    out = {i["name"]: i for i in tf.collapse(good)}
    assert set(out) == {"Weekly 1", "Next Day Major", "Dallas Regional"}
    assert out["Weekly 1"]["dates"] == ["2027-02-05", "2027-02-12"]
    assert "tight" in out["Next Day Major"]["warning"]
    assert 220 < out["Dallas Regional"]["miles"] < 245


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
