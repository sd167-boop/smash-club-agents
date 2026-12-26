---
name: tournament-page
description: Create the start.gg page for the next Best of the Nest tournament (or a whole semester of them), using the club's standard template, venue map and the previous event's Top 8 graphic. Use when the user wants to set up, create or draft the next Best of the Nest / tournament page.
---

# Tournament page builder (start.gg)

Builds the next Best of the Nest page from `page-template.md` (this folder) and
`club-profile.md`. Uses the built-in browser with the user signed in to start.gg.
**The user always clicks Publish themselves.**

## 1. Gather the facts
Work these out first, then ask the user only for what's missing, all in **one** question.
For a whole semester, collect every date at once and number them in date order.

**Look for existing drafts first.** `https://www.start.gg/create/tournament/clone` lists unpublished
drafts that search can't see. If one already has the number you need, ask whether to re-date it
or leave it. Don't make a second one with the same number.

| Fact | Where it comes from |
|---|---|
| Number N and season | Latest page, via start.gg's site search (the API name search is unreliable): `https://www.start.gg/search/tournaments?query=best%20of%20the%20nest&past=true`; N = latest + 1, same season label unless the user says a new season started (seasons start in September). |
| Date | Ask. Offer to run the `conflict-checker` skill if they haven't picked one. Always a Saturday unless they say otherwise. Check it against Rice's academic calendar (registrar.rice.edu/calendars) for breaks and recesses, and against holidays such as Easter, and say what you find. |
| **Brackets** | Singles only, unless the user asks for doubles too. With both, ask which runs first and what time the second one starts. |
| **Entry fee** | **ASK every time**: "$5", another amount, or free. Ask about a venue fee only for special editions. |
| **Payout split** | **ASK** if there's a fee, for each bracket (see the splits in the template). If free, leave prizing out unless the user mentions prizes. |
| Room | ASK, default "PCF 4". If different, say the map may not match and add a note. |
| Extra notes | ASK: anything special this time (room change, theme, pot bonus, stream)? For a themed event, use the template's **Special editions** section. |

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
- The user uploads any new images (see "Images" below).
- **Stop before publishing.** Show the preview and ask the user to check and click Publish.

## 5. After publishing
- Ask for the new page link and update "latest page" in `club-profile.md`.
- Whenever a date is set or moved, update `data/schedule.json` too. `tournament-finder` relies on it.
- Offer to hand the link to `instagram-poster` for an announcement (that skill asks before posting).

## start.gg flow (checked 2026-12-26)
**Create by cloning** the most recent Best of the Nest that has the current page text, drafts included.
For a semester, finish the first page, then clone it for the others:
1. Go to `https://www.start.gg/create/tournament/clone` (lists tournaments the user admins).
2. Click the previous Best of the Nest (e.g. "#4 (2026-27 Season)").
3. Fill **Basic Information**:
   - Tournament Name: `Best of the Nest #{N} ({season} Season)`
   - Contact type/Contact: keep what the previous one had (an email)
   - Start Date: `{mm/dd/yyyy} 02:00 pm`, End Date: `{mm/dd/yyyy} 06:00 pm`.
     These fields are in Central time (CST or CDT), the tournament's zone. The hint underneath shows
     the browser's local time (it may say EST), so ignore that hint.
4. **Settings to copy:** leave the defaults: everything ticked **except Publishing**
   (unticked by default), so the new page starts **unpublished**.
   Short URL moves the short link (e.g. start.gg/bestofthenest4) to the new page. Keep it ticked for
   the next tournament only. Untick it for later ones, or the link ends up on the last page made.
5. Tell the user what you're about to create, then click **Create Tournament**.
   This is the one click that creates something, so wait for the user's OK first.

Cloning moves the registration deadline and event start to the new date by itself. **Re-dating an
existing draft doesn't:** change the tournament dates, the registration deadline, the event start
and the date in the page text, each on its own page.

**Then edit the new (unpublished) tournament:**
- `.../admin/tournament/{slug}/settings` (Tournament Details): check the name,
  dates and venue address, and click Save. Banner and profile picture are copied
  from the clone, so only change them if the user asks.
- `.../admin/tournament/{slug}/event-setup`: rename the event to match the fee, e.g.
  `BOTN Singles ($5 Entry)` or `BOTN Singles (Free Entry)`, and set the entry fee to
  match. Check the event start is 2:00 PM.
  The price is on the event's **Registration** tab.
- **Adding doubles:** Create Event → Super Smash Bros. Ultimate → "Ultimate Doubles (GOML Ruleset)" →
  Offline. **The form publishes by default:** set Event Publishing to **Admins Only** before
  pressing "Submit and Publish". That also hides sign-up, so afterwards tick "Enable Public Event
  Registration" on the event's Registration tab.
- `.../admin/tournament/{slug}/registration-settings`: registration closes at
  **2:00 PM** on tournament day. Click the Venue Fee row to set a venue fee.
- `.../admin/tournament/{slug}/payments`: only look. On-site payment should be on. Tell the user if
  "organizer processing fee" is on (it was 5% on #8), because it can add to the price.
- **Page text** (walked through for #5, 2026-12-14):
  - Set the browser to desktop size first: `resize_window` 1400x1600. At the default
    narrow width start.gg shows a mobile layout and the editor is unusable.
    Reset with preset "desktop" when done.
  - Open `https://www.start.gg/tournament/{slug}/details`, click **Edit Page**, then **Edit Layout**.
  - Layout (copied from the clone): Section 1 = welcome **Markdown** widget + a collapsible
    Markdown widget (title "Ruleset"); Section 2 = ruleset **Image**; Section 3 = map **Image**;
    then start.gg's fixed Events / Location / Contact Info / Admins sections.
  - To open a widget, click its tile in the editor panel. Get tile positions with JS
    (`[class*=widget-sggvIVgl]` rects × screenshot width / 1400 = click coordinates). Take a
    screenshot first: coordinate clicks fail without one.
  - **The panel's Apply / Save & Exit / Cancel buttons sit just off-screen.** Use the keyboard:
    click in the Markdown textarea → `ctrl+a` → type the new text (put a blank line after
    every bold heading line, or the heading and the next line run together) → Tab, Tab (focus is
    on Apply, check with `document.activeElement.innerText`) → Enter. Toast: "Changes applied".
  - A widget's title (e.g. "Ruleset") is on its **Display** tab (`config.title`). Change it there,
    switch back to **Settings**, then use the textarea → Tab, Tab → Enter route to Apply.
    The text box color is on the same tab.
  - Then click the small **Save** (Save Page Layout) icon in the editor toolbar.
    Toast: "Changes saved". The page is still unpublished.
  - **Apply every open change before Save.** An unapplied one (e.g. a page background color) blocks
    the save without an error.
  - **Reload the page and read the text back every time.** A save sometimes doesn't stick; if so, redo it.
- **Images:** the built-in browser can't upload files from disk, so ask the user to do it.
  A custom banner goes in Settings → Details → Banner Image (1600x800 to 4800x2400, 4 MB max;
  the current one is 2141x800). The Top 8 image goes in the page:
  Edit Page → Edit Layout → **+** under Section 3 (or the add-section icon) → Image →
  upload `output/graphics/best-of-the-nest-{N-1}-top8.png`, title
  "Last time: Best of the Nest #{N-1} Top 8" → Apply → Save.
- Read back the page with `get_page_text` and compare it to the approved draft.
- **The user clicks Publish** (dashboard → Publishing → Homepage first, then Registration, Attendees and Events).

## Don'ts
- Don't publish, open registration or change payment settings without the user's go-ahead.
- Don't guess the entry fee or payouts. Ask.
