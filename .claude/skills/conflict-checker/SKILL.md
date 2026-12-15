---
name: conflict-checker
description: Scan a month for Smash Ultimate tournaments that would conflict with a Best of the Nest date, and suggest the clearest dates. Use when the user asks which dates are clear, whether a date conflicts, or before scheduling/creating a new Best of the Nest tournament page.
---

# Conflict checker

Finds other Ultimate tournaments that could pull players away from Best of the Nest.

## Rules (agreed with the user)
- **Local:** in-person Ultimate events within **25 miles of Rice University**.
- **Conflict = same day.** Show each event's start time so the user can judge overlap.
- **Big Texas events:** also flag Ultimate events anywhere in Texas with **150+ entrants**.
- **Recurring weeklies:** many weeklies only post their start.gg page a week ahead.
  A local series seen 3+ times on the same weekday in the last 8 weeks counts as
  "likely" on that weekday even without a page yet.
- Best of the Nest's own events are left out.
- The user usually **scans a whole month**.

## Steps
1. Work out the month (`YYYY-MM`). If the user gave none, use next month.
2. Run from the project root:
   `python scripts/startgg_conflicts.py --month YYYY-MM --json`
   It needs `STARTGG_TOKEN` in `.env`. If it's missing, tell the user to add it
   (create one at https://start.gg/admin/profile/developer). Never ask them to paste it in chat.
3. Read `club-profile.md` for the usual day/time: currently **Saturdays, once a month,
   friendlies 1 PM, bracket 2–5 PM**. Only recommend Saturdays unless the user asks otherwise.
4. Report back:
   - **Recommended Saturday:** one best pick for the month, plus backups, best first.
     For a same-day event, say whether its start time overlaps 1–5 PM (an evening
     event starting 7 PM+ is a weaker conflict: players may do both).
     A date with only a small weekly (under ~20 entrants) far from Rice is "mostly clear".
   - **Dates to avoid:** each with what conflicts: name, start time, city, entrants, link.
   - **Recurring weeklies:** which weekdays have them.
   - **Limits:** events not on start.gg yet (or on other sites) can't be seen.
5. Offer to save the report to `output/conflicts/YYYY-MM.md`.

## Don'ts
- Don't contact other TOs or post anything.
- Don't call a date "clear" without saying a weekly may not have posted yet.
