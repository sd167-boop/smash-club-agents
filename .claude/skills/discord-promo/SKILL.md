---
name: discord-promo
description: Advertise the next Best of the Nest in OTHER Discord servers' promo channels (not Rice's own server), by writing and posting short ads from the user's signed-in Discord in the built-in browser. Use when the user says to send the 2-week / 5-day / day-before ads, or asks to advertise a tournament in other servers.
---

# Discord promo (other servers)

Writes and posts tournament ads in the promo channels on `data/discord-servers.json`.
Claude writes these ads. Rice's own server is never posted to here: that's `discord-main`,
where the user writes.

## The go-ahead
- Ads go out in three **waves** per tournament: **2w** (2 weeks before), **5d** (5 days before),
  **1d** (day before).
- Post a wave only when the user asks for it in chat ("send the 5-day ads for #5").
  That one message covers every listed server for that wave. Don't post on a schedule
  with nobody asking, and don't post a wave twice.
- If the user asks for a **dry run**, do everything except pressing Enter, and show the posts.
- Before a real wave, check the tournament is **published** (the page opens when signed out).
  If it isn't published, stop: the link would show nobody anything.

## Account safety (this is the user's personal account)
Discord treats automation of a personal account as against its rules. The user chose
this knowing that. Keep the risk low:
- Post only in the listed promo channel of each server. Never send DMs, never use @everyone,
  @here or role pings, and never reply to anyone (tell the user about replies instead).
- Wait about 60–90 seconds between servers. Write each server's post a little differently.
- Stop the whole run on any CAPTCHA, "you are sending messages too quickly", phone-verification
  prompt, slowmode lock, or warning. Never try to get past it; tell the user.
- The user signs in to discord.com in the built-in browser. Never type their password or codes.

## Steps
1. **Facts.** Find the tournament slug (club-profile "latest page", or the user's link) and run
   `python scripts/startgg_tournament.py show <slug>`: date, time, venue, events, entrants so far.
   Get fee, payment and house rules from `club-profile.md`.
2. **Servers.** Read `data/discord-servers.json` (if it's missing, copy the example and ask the
   user for servers). Use servers with `active: true` whose `waves` include this wave.
   Check `output/discord/promo-log.json` and skip any server already done for this wave.
3. **Write the ad for each server** within its `rules`. Plain Discord markdown, no images (the
   start.gg link unfurls with the banner). Keep it scannable:
   - **2w:** full ad: name, date, Rice University (PCF 4), times (friendlies 1 PM, bracket 2 PM),
     fee or "free entry", registration link, registration closes 2 PM day-of, parking line,
     Rice Discord link.
   - **5d:** short: "X days out", entrants so far if more than 5, link, fee.
   - **1d:** shortest: "Tomorrow", start time, place, link, "register by 2 PM".
   Never invent prizes, sponsors, streams or numbers that aren't in the facts.
4. **Post.** For each server: open `channel_url`, confirm the channel name matches, and read the
   channel topic or pins for rules the first time (save what you learn into `rules`). Then
   click the message box, type the ad (shift+Enter for new lines), and press Enter. Check the
   message appears, then log it.
5. **Log** each post to `output/discord/promo-log.json`:
   `{tournament, wave, server, channel, posted_at, ok, note}`.
6. **Report:** a table of server → posted / skipped / failed (and why), plus any replies seen.
   Mention the next wave's date.

## Don'ts
- Don't post in servers that aren't on the list, even if they look relevant: suggest them
  to the user instead.
- Don't edit or delete old posts unless the user asks.
