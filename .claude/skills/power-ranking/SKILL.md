---
name: power-ranking
description: Make a power ranking (PR) from start.gg brackets, as two lists - everyone, and Rice players only - using seeds, head-to-heads and placements. Use when the user asks for a power ranking, PR, season or semester rankings, who should be ranked, a player's head-to-heads, or when they say whether someone is a Rice student or that two tags are the same person.
---

# Power ranking

Always produces **two lists**: *Everyone* and *Rice only*. Results against non-Rice players still
count on the Rice list for wins, losses and placement. Only head-to-head is limited to that list.

## Steps
1. **Pick the events.** Default: every finished Best of the Nest singles event this semester.
   Ask if they want other tournaments too. You need each *event* link.
2. **Save the results:** `python scripts/power_ranking.py fetch <event link> ...`
   (needs `STARTGG_TOKEN` in `.env`; never ask for the token in chat). Events already in
   `data/results/` don't need fetching again.
3. **Fill in who is Rice.** Run `python scripts/power_ranking.py unknown --from <date> --to <date>`.
   If anyone is listed, **ask the user before showing the Rice list**:
   - Show the unknown players as one numbered list and ask which are Rice. Best players first.
   - Tags with a `Rice` sponsor are probably Rice, and `UH` probably aren't. Say so as a
     suggestion, but still ask. **Never save a guess.**
   - Save the answers right away:
     `python scripts/power_ranking.py mark --rice "Tag A" "Tag B" --not-rice "Tag C"`
   - If they say "the rest aren't Rice", mark the rest. If they don't know someone, leave that
     player unknown and list them under the Rice table.
   - Answers live in `data/players.json`, so each player is only asked about once.
4. **Check for split players.** Guests without a start.gg account are matched by tag only. If two
   tags look like one person (e.g. `DAVIDDDDD` and `david`), ask, then
   `python scripts/power_ranking.py alias "other tag" "main tag"`.
5. **Rank:** `python scripts/power_ranking.py rank --from <date> --to <date>`
   (`--min-events 2` for regulars only; `--json` for every component and head-to-head).
6. **Report:** both tables, then:
   - anyone moved up on head-to-head (the script notes it)
   - who is ranked on **one event only**, because that's the shakiest part of the list
   - close calls (under about 3 points apart) the user may want to decide themselves
7. **The user has the last word.** If they reorder the list, use their order and say it was a
   manual change. Offer to save the final list to `output/rankings/<season>.md`.

## How the score works
| Part | Weight | What it rewards |
|---|---|---|
| Wins and losses | 40% | Beating high seeds, with a bonus for each round of upset. Losing to a low seed costs more. |
| Placement | 30% | Finishing high, relative to how many entered |
| Head-to-head | 30% | Winning records against people on the same list, more so against strong ones |

Averages are pulled down a little for players with few events. Then, if two neighbors are within
5 points and the lower one leads their head-to-head, they swap. The weights are at the top of
`scripts/power_ranking.py`. Change them only if the user asks.

## Don'ts
- **DQs never count** as wins, losses or attendance. start.gg's own standings page counts them, so
  its set records can differ from these.
- Don't guess Rice status, and don't put `data/players.json` in a public place.
- Don't post the ranking anywhere.
