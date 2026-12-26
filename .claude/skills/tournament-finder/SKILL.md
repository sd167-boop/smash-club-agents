---
name: tournament-finder
description: Find and suggest Smash Ultimate tournaments for club members to attend - nearby events, bigger regionals and majors - that don't clash with Best of the Nest dates. Use when the user asks what tournaments to go to, what's coming up nearby, which majors are worth a trip, or wants a semester travel plan. To pick a date for our own tournament, use conflict-checker instead.
---

# Tournament finder

## Steps
1. **Get our dates right first.** `data/schedule.json` lists our tournaments, and any day in it is
   off limits. Confirm it's current if the user is planning a new semester. Ask about other
   days to avoid (exams, breaks) and pass them with `--avoid`.
2. **Run it** for the range they want (default: today to the end of the semester):
   `python scripts/tournament_finder.py --from YYYY-MM-DD --to YYYY-MM-DD --json`
   Needs `STARTGG_TOKEN` in `.env`. Never ask for the token in chat.
   **If the API can't be reached** (no token, or a sandbox that blocks `api.start.gg`), use the
   built-in browser instead. These pages list upcoming Ultimate events (game 1386):
   - Biggest first, 10 a page: `https://www.start.gg/search/tournaments?refinementList%5Bstate%5D%5B0%5D=1&refinementList%5Bevents.videogame.id%5D=1386&page=1`
   - Within 100 miles of a point: add `&configure%5BaroundRadius%5D=160934&configure%5BaroundLatLng%5D=29.76%2C%20-95.37`
     (Houston). Larger radii are ignored, so repeat for Austin (30.27, -97.74), Dallas
     (32.78, -96.80) and Baton Rouge (30.4, -91.6).
   Open each pick's own page for its end date before checking it against ours.
3. **Search the web for majors too.** The script judges size by sign-ups so far, so a major that
   just opened, or isn't on start.gg yet, gets missed. Search for announced Smash Ultimate majors
   in the range, and open each one's own page to confirm the date. Drop any that overlap our dates.
   Mark these "found by web search".
4. **Suggest a short list**, not everything:
   - **Majors:** up to 3, with city, dates, sign-ups and when registration closes
   - **Regional:** up to 3 within driving distance (300 miles)
   - **Nearby:** up to 5 within 60 miles. Show a weekly once, with its free dates.
   Give each a reason to go, and pass on any warning (e.g. "day before ours, tight for travel").
5. **Say what was skipped** because it clashes with ours. If a major is one of them, point it out:
   they may want to move their date.
6. Offer to save the list to `output/finder/<from>_<to>.md`.

## Settings
`--nearby 60`, `--regional 300`, `--regional-min 25`, `--major-min 300` (miles and people).

## Don'ts
- Don't register anyone, pay for anything or contact organizers.
- Don't suggest anything that overlaps our dates, even a major. Mention it only as skipped.
- Don't call an event confirmed unless its own page shows the date.
