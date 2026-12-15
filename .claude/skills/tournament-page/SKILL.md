---
name: tournament-page
description: Create the start.gg page for the next Best of the Nest tournament, using the club's standard template, venue map and the previous event's Top 8 graphic. Use when the user wants to set up, create or draft the next Best of the Nest / tournament page.
---

# Tournament page builder (start.gg)

Builds the next Best of the Nest page from `page-template.md` (this folder) and
`club-profile.md`. Uses the built-in browser with the user signed in to start.gg.
**The user always clicks Publish themselves.**

## 1. Gather the facts
Work these out first, then ask the user only for what's missing, all in **one** question:

| Fact | Where it comes from |
|---|---|
| Number N and season | Latest page, via start.gg's site search (the API name search is unreliable): `https://www.start.gg/search/tournaments?query=best%20of%20the%20nest&past=true`; N = latest + 1, same season label unless the user says a new season started (seasons start in September). |
| Date | Ask. Offer to run the `conflict-checker` skill if they haven't picked one. Always a Saturday unless they say otherwise. |
| **Entry fee** | **ASK every time**: "$5", another amount, or free. |
| **Payout split** | **ASK** if there's a fee (default 70/20/10). If free, ask whether there are prizes. |
| Room | ASK, default "PCF 4". If different, say the map may not match and add a note. |
| Extra notes | ASK: anything special this time (room change, theme, pot bonus, stream)? |

## 2. Make the previous Top 8 graphic
- Find event N-1's singles event link and check it is COMPLETED.
- If `output/graphics/best-of-the-nest-{N-1}-top8.png` doesn't exist, run the
  `top8-graphic` skill on it first. If N-1 hasn't finished, leave the section out and say so.

## 3. Draft the page and get approval
- Fill `page-template.md` and save it to `output/pages/best-of-the-nest-{N}.md`.
- Show the user the full text and list the images that will go in. **Wait for their OK.**

## 4. Fill it in on start.gg
- Have the user sign in to start.gg in the built-in browser if needed. Never type their password.
- Create the tournament, preferably by duplicating the previous Best of the Nest
  (see "start.gg flow" below), then set: name, date/time, registration close,
  venue, event name/fee, banner + profile picture, and the details text and images
  from the approved draft.
- Upload images from `assets/` and `output/graphics/`.
- **Stop before publishing.** Show the preview and ask the user to check and click Publish.

## 5. After publishing
- Ask for the new page link and update "latest page" in `club-profile.md`.
- Offer to hand the link to `instagram-poster` for an announcement (that skill asks before posting).

## start.gg flow (checked 2026-12-14)
**Create by cloning** the previous Best of the Nest:
1. Go to `https://www.start.gg/create/tournament/clone` (lists tournaments the user admins).
2. Click the previous Best of the Nest (e.g. "#4 (2026-27 Season)").
3. Fill **Basic Information**:
   - Tournament Name: `Best of the Nest #{N} ({season} Season)`
   - Contact type/Contact: keep what the previous one had (an email)
   - Start Date: `{mm/dd/yyyy} 02:00 pm`, End Date: `{mm/dd/yyyy} 06:00 pm`.
     These fields are in **CST**, the tournament's zone. The hint underneath shows
     the browser's local time (it may say EST), so ignore that hint.
4. **Settings to copy:** leave the defaults: everything ticked **except Publishing**
   (unticked by default), so the new page starts **unpublished**.
   Short URL moves the short link (e.g. start.gg/bestofthenest4) to the new page. Keep it.
5. Tell the user what you're about to create, then click **Create Tournament**.
   This is the one click that creates something, so wait for the user's OK first.

**Then edit the new (unpublished) tournament:**
- `.../admin/tournament/{slug}/settings` (Tournament Details): check the name,
  dates and venue address, and click Save. Banner and profile picture are copied
  from the clone, so only change them if the user asks.
- `.../admin/tournament/{slug}/event-setup`: rename the event to match the fee, e.g.
  `BOTN Singles ($5 Entry)` or `BOTN Singles (Free Entry)`, and set the entry fee to
  match. Check the event start is 2:00 PM.
- `.../admin/tournament/{slug}/registration-settings`: registration closes at
  **2:00 PM** on tournament day.
- **Page text** (walked through for #5, 2026-12-14):
  - Set the browser to desktop size first: `resize_window` 1400x1600. At the default
    narrow width start.gg shows a mobile layout and the editor is unusable.
    Reset with preset "desktop" when done.
  - Open `https://www.start.gg/tournament/{slug}/details`, click **Edit Page**, then **Edit Layout**.
  - Layout (copied from the clone): Section 1 = welcome **Markdown** widget + a collapsible
    Markdown widget (title "Ruleset"); Section 2 = ruleset **Image**; Section 3 = map **Image**;
    then start.gg's fixed Events / Location / Contact Info / Admins sections.
  - To open a widget, click its tile in the editor panel. Get tile positions with JS
    (`[class*=widget-sggvIVgl]` rects × 800/1400 = click coordinates).
  - **The panel's Apply / Save & Exit / Cancel buttons sit just off-screen.** Use the keyboard:
    click in the Markdown textarea → `ctrl+a` → type the new text (put a blank line after
    every bold heading line, or the heading and the next line run together) → Tab, Tab (focus is
    on Apply, check with `document.activeElement.innerText`) → Enter. Toast: "Changes applied".
  - A widget's title (e.g. "Ruleset") is on its **Display** tab (`config.title`). Change it there,
    switch back to **Settings**, then use the textarea → Tab, Tab → Enter route to Apply.
  - Then click the small **Save** (Save Page Layout) icon in the editor toolbar.
    Toast: "Changes saved". The page is still unpublished.
- **Top 8 image:** the built-in browser can't upload files from disk. Ask the user to add it:
  Edit Page → Edit Layout → **+** under Section 3 (or the add-section icon) → Image →
  upload `output/graphics/best-of-the-nest-{N-1}-top8.png`, title
  "Last time: Best of the Nest #{N-1} Top 8" → Apply → Save.
- Read back the page with `get_page_text` and compare it to the approved draft.
- **The user clicks Publish** (dashboard → Publishing → Homepage, then Registration).

## Don'ts
- Don't publish, open registration or change payment settings without the user's go-ahead.
- Don't guess the entry fee or payouts. Ask.
