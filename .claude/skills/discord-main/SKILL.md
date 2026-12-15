---
name: discord-main
description: Prepare the fact sheet for a Best of the Nest announcement in Rice's OWN Discord server, which the user writes and posts themselves. Use when the user wants to announce a tournament in the Rice Smash server or asks for the announcement info.
---

# Discord announcement kit (Rice's server)

Announcements in Rice's own server are **written and posted by a person**. This skill only
gathers the facts, checked against start.gg, so the writer doesn't have to look anything up.

## Don'ts
- Don't write the announcement, a draft, an example post or suggested wording.
- Don't post anything in the Rice server.
If the user asks for wording anyway, remind them of this rule and ask if they want to
make an exception this time.

## Steps
1. Find the tournament (club-profile "latest page", or the user's link) and run
   `python scripts/startgg_tournament.py show <slug>`. Check it against `club-profile.md`.
   If the page isn't published yet, say so at the top: the link won't work for players until it is.
2. Ask the user only for what start.gg and the profile don't have: entry fee and payout if
   it isn't clear, and anything special this time.
3. Write `output/discord/best-of-the-nest-<N>-facts.md` as plain bullet facts, in this order:
   - **Event:** full name and number
   - **Date:** weekday, date
   - **Times:** friendlies 1:00 PM, bracket 2:00 PM, registration closes 2:00 PM (from start.gg)
   - **Where:** room, address, parking line; map image path to attach
   - **Entry:** fee and payment (Venmo or cash), or "free"
   - **Registration link:** the start.gg URL
   - **Setups:** ask people to bring setups (Switch + Ultimate + monitor/TV + cables).
     Include this every time.
   - **Controllers:** bring your own strongly preferred, a few provided
   - **Format:** Bo3, Bo5 from Top 8; DQ 10 min after your set is called
   - **Last time:** previous Best of the Nest's winner and entrant count, and the Top 8 graphic
     path if it exists (`output/graphics/best-of-the-nest-<N-1>-top8.png`)
   - **Suggested post dates:** 2 weeks, 5 days and 1 day before, matching `discord-promo`
4. Show the facts in chat and give the file path. Offer `discord-promo` for the other servers.
