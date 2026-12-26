# Smash Club Agents

AI agent skills that automate the busywork of running **Best of the Nest**, Rice University's
monthly Super Smash Bros. Ultimate tournament. Built with [Claude Code](https://claude.com/claude-code)
skills, Python, and the start.gg GraphQL API.

![Best of the Nest #4 Top 8 graphic made by the top8-graphic skill](docs/botn-4-top8.png)

Running a monthly campus tournament means the same chores every time: picking a date that
doesn't clash with other Houston events, building the start.gg page, making the results
graphic and posting to Instagram. This project turns each chore into a skill that an AI agent can
run on request, with a human approving anything public.

## Skills

| Skill | What it does | How |
|---|---|---|
| [`conflict-checker`](.claude/skills/conflict-checker/SKILL.md) | Scans a month for Ultimate tournaments within 25 miles of Rice, plus big (150+ entrant) Texas events, and recommends the clearest Saturday | start.gg GraphQL API ([`scripts/startgg_conflicts.py`](scripts/startgg_conflicts.py)) |
| [`top8-graphic`](.claude/skills/top8-graphic/SKILL.md) | Turns a finished bracket into a branded Top 8 graphic, checks for missing character data, and asks instead of guessing | Browser automation on [Top8er](https://www.top8er.com) |
| [`tournament-page`](.claude/skills/tournament-page/SKILL.md) | Builds the next tournament's start.gg page from a template: clones the last event, updates dates, fees and registration, and rewrites the page text. It stops before publishing. | Browser automation on start.gg + [page template](.claude/skills/tournament-page/page-template.md) |
| [`discord-main`](.claude/skills/discord-main/SKILL.md) | Gathers a start.gg-checked fact sheet for announcements in the club's own server. A person writes and posts the announcement. | start.gg API + club profile |
| [`discord-promo`](.claude/skills/discord-promo/SKILL.md) | Writes and posts ads in other communities' promo channels in three waves (2 weeks, 5 days, 1 day out). It respects each server's rules, logs every post, and stops at any warning. | Browser automation on Discord |
| [`power-ranking`](.claude/skills/power-ranking/SKILL.md) | Ranks everyone, and Rice players separately, from seeds, head-to-heads and placements. Asks who is Rice once and remembers. | start.gg GraphQL API ([`scripts/power_ranking.py`](scripts/power_ranking.py)) |
| [`tournament-finder`](.claude/skills/tournament-finder/SKILL.md) | Suggests nearby events, regionals and majors that don't clash with our dates | start.gg GraphQL API ([`scripts/tournament_finder.py`](scripts/tournament_finder.py)) + web search |

Player character alts (which color each regular plays) are saved in
[`data/player-alts.json`](data/player-alts.json), so Top 8 graphics fill them in automatically.

Shared club settings (branding, venue, schedule, house rules) live in [`club-profile.md`](club-profile.md),
so every skill produces output that matches the club.

## Design choices

- **Human in the loop:** anything public (creating a tournament, publishing, posting) waits for approval.
- **Never guess player data:** missing characters or placements are flagged and asked about.
- **No secrets in the repo:** the start.gg API token is read from a local, git-ignored `.env`.
  Who is a Rice student is also kept in a git-ignored file, `data/players.json`.
- **Handles real-world quirks:** recurring weeklies that haven't posted their start.gg page yet are
  inferred from the last 8 weeks of history. Central Time is computed without extra dependencies.

## Setup

1. Install [Claude Code](https://claude.com/claude-code) and Python 3.
2. Create a start.gg API token at https://start.gg/admin/profile/developer and put it in `.env`:
   ```
   STARTGG_TOKEN=your-token-here
   ```
3. Open this folder in Claude Code and ask, for example, *"Which Saturdays in February are clear?"*
   or *"Make the Top 8 graphic for Best of the Nest #4."*

## Roadmap

- Waiting on real use: `discord-promo` needs the list of partner servers
- `instagram-poster`: drafts captions in the club's voice and posts after approval
- `club-manager` agent: runs the whole monthly cycle end to end
