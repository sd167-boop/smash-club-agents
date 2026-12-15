---
name: top8-graphic
description: Make a Top 8 results graphic for a finished Smash Ultimate bracket using Top8er.com. Use when the user gives a start.gg event link and wants a top 8 / results graphic, or when the club-manager flow reaches the "results" step after a tournament. Also use when the user says what character or color alt a player uses ("X plays green Bowser"), to save it.
---

# Top 8 graphic (Top8er)

Turns a finished start.gg event into a Top 8 graphic with Top8er.com in the
built-in browser. Top8er reads start.gg itself, so no login or API token is needed.

## Inputs
- **start.gg event URL** (required). It must point at the *event*, e.g.
  `https://www.start.gg/tournament/<slug>/event/<event-slug>`. If the user gives
  only a tournament URL, open it and pick the Ultimate singles event; ask if there is more than one.
- Club settings from `club-profile.md` at the project root (colors, top/bottom text).
  If a field is blank, keep Top8er's default.

## Steps
1. Open `https://www.top8er.com/template/top8er-2023/game/ssbu`
   (template: Top8er 2023; game: Super Smash Bros Ultimate).
2. Paste the event URL into the **Load from tournament URL** box and click **Load**
   (click it by element ref; coordinate clicks sometimes miss). Wait about 8 seconds for
   "Tournament data loaded successfully". If the names still say "Player", click Load again.
3. **Check what was loaded.** Read the input values with JavaScript (each player's
   Name, Social Username and Character label). Make a short list of problems:
   - a character left as **Random** (start.gg had no character data for that player)
   - a doubled separator from an empty sponsor tag, e.g. `TCGG | | Yalmanac`.
     Fix it to `TCGG | Yalmanac`.
   - the bottom text says "Participantes". Change it to "Participants".
     The top/bottom text fields are inside the **Options** panel, which starts
     collapsed: click its header first.
   Edit fields by triple-clicking the field and typing the new value.
   - **Saved alts:** read `data/player-alts.json`. Match each player by gamer tag (no sponsor,
     case-insensitive). If the loaded character matches a saved one, open that player's
     **Color** dropdown and pick the saved color (option names come from
     `[role=option]` innerText). start.gg never sends alts, so this is the only way they get set.
     If the saved color isn't in the list, ask.
   - If a character is **Random** and the player has saved characters, show them as a
     suggestion ("saved: green Bowser") in the question below. Still ask; don't fill it in yourself.
4. **Ask the user before going further** if there are problems: show the top 8 as a
   table (place, name, character, alt, handle; mark alts that came from the saved list)
   and ask for the missing characters. Never guess a player's character.
   **Save what the user tells you.** When they give a character or alt ("X played pink Kirby"),
   add or update that player in `data/player-alts.json`: Top8er's option name in `color`,
   their words in `said_as`, today's date in `updated`. Say what you saved. If they say the
   color is a one-off, don't save it. The user can also ask outside a graphic run to save,
   change or remove an alt; just edit the file.
5. Apply the club look from `club-profile.md` (Brand section). Every time:
   - **Social Username:** clear all 8 (no @ line on the graphic). Keep sponsor tags.
   - **Top Text:** `Best of the Nest #N`. Take N from the start.gg tournament name.
     If the name has no number, ask the user.
   - **URL:** clear it, so nothing shows under the title.
   - **Bottom Text:** `Rice University - <count> Participants`. Take the count from
     the bottom text Top8er loaded (e.g. "... - 115 Participantes" → 115).
   - **Layout Color** `#00205B`, **Main/Secondary Font Color** `#FFFFFF`,
     **Main/Secondary Font Shadow Color** `#000000`.
   Type each color as a hex value into its text box (triple-click, type).
   Confirm all values with JavaScript before generating.
   The bottom-right "Made in top8er.com / Generator / Design" credit is part of the
   template and can't be removed. Leave it.
6. Click **Generate** and wait until the preview shows real names (about 10–20 seconds).
7. Take a screenshot of the preview and show it to the user.
8. Save the graphic to `output/graphics/best-of-the-nest-<N>-top8.png`.
   (Ask before downloading, per browser rules.) The browser's own Download button
   doesn't save into this folder, so instead:
   - Run the browser `find` tool with query `Download graphic`. Its result is too big
     to show and gets saved to a tool-results `.txt` file, whose path the error gives.
   - Run `powershell -NoProfile -ExecutionPolicy Bypass -File .claude/skills/top8-graphic/save-png.ps1 -Source <that path> -Out output/graphics/<slug>-top8.png`.
   - Open the PNG with Read to check it's 1920x1080 and correct.
9. Report: file path, the top 8 list, and anything you corrected. Then offer to hand
   it to the `instagram-poster` skill (that one will ask for approval before posting).

## Don'ts
- Don't post anything. This skill only makes the image.
- Don't invent characters, handles or placements.
