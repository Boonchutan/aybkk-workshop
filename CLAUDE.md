# AYBKK Workshop — Claude Code Guide

This is the Mission Control repo for Ashtanga Yoga Bangkok (AYBKK), covering:
- Student tracking for the Huizhou workshop (March–April 2026)
- Agent monitoring dashboard (Neo4j graph backend)
- Marketing strategy for the China high-ticket cohort (180,000 THB, 10 to 12 students, 2026)

**Stack:** Node.js · Neo4j · Railway · LINE Bot · Express

---

## Custom Slash Commands

### `/remotecontrol`
**Purpose:** Positioning strategy session for the China high-ticket cohort.

Use when you need to make any marketing decision about the 180,000 THB China program:
writing the sales page, drafting application criteria, briefing a copywriter,
or testing whether the messaging is defensible vs. competitors.

The teacher holds direct multi-year authorization from the late Sharath Jois
(18-year personal relationship, hosted Sharath in Bangkok 2018 and 2024).
This is the core asset that shapes all positioning — it must never be inflated
and must always be the anchor of the strategy.

**Do not use for:** student management, scheduling, server ops, or daily tasks.

### `/qualify`
**Purpose:** Name-Disqualify-Release framework — writes the qualification section of a high-ticket offer page to filter buyers, not persuade them.

Use when writing or reviewing the "this is not for you" section of the China cohort page, drafting application criteria, or auditing existing copy for false urgency and vague claims.

**Do not use for:** general copywriting, student emails, or operations.

### `/hook`
**Purpose:** Hook writer for Reels and Shorts — generates 5 hook options per topic using distinct psychological levers (authority, contrarian, stakes, question, pattern interrupt), then recommends the strongest one.

Use when writing the opening line of any video content. Designed to stop a 10-year practitioner, not a beginner.

**Do not use for:** captions, carousels, sales copy, or long-form content.

### `/story`
**Purpose:** Reel script builder — structures the full video on the invisible 4-beat skeleton (Hook, Context, Ordeal, Takeaway): 4 beats for 60 seconds, 3 beats for 30. Works in two modes: spoken to camera (writes the lines) or caption-on-screen edit (writes a shot list from existing footage with max-8-word captions).

Use when turning a story or teaching point into a complete Reel script, or planning a caption edit. `/hook` writes seconds 0–3; `/story` writes the rest. Enforces one ordeal per video — a story with two lessons becomes two videos.

**Do not use for:** photo captions, carousels, sales copy, or long-form content.

### `/shop`
**Purpose:** Shop builder & operations — the full recipe for AYBKK pre-order shops (tee shop live at cn.aybkk.net/shop.html; future: Bangkok price list with classes and courses).

Use when adding/changing shop products, stock, prices, sections, or order operations. Covers the seed mechanism, photo pipeline, China access rules, and every incident fix already built.

**Do not use for:** marketing copy, journals, or orientation pages.

### `/dm`
**Purpose:** DM triage — reads an incoming inquiry about the China cohort, classifies the sender (tourist / beginner / serious), and drafts a response under 60 words that filters or routes. No selling in DMs.

Use when handling Instagram, LINE, or WeChat messages about the 180,000 THB program. Paste the incoming message after the command.

**Do not use for:** existing student questions, general inquiries, or anything unrelated to the China program.

### `/design-taste-frontend`
**Purpose:** Third-party design skill (Leonxlnx/taste-skill v2.1.5, MIT) in `.claude/skills/design-taste-frontend/`. Art direction and "looks AI-made" checks for web pages and app screens.

Use when redesigning a public page (aybkk.net, cn.aybkk.net shop, sales pages). Always pass `--keep palette,type`: our fonts are self-hosted because Google Fonts is blocked in China, so ignore any advice to load fonts from a CDN.

**Do not use for:** copy, Reels, or admin screens nobody outside the team sees.

---

## Business direction: The Habit Gap (Boonchu, 4 Oct 2026)

Wellness spending keeps rising; results don't. People don't lack tools, they quit.
**AYBKK sells a habit system: same practice, same time, a teacher who notices when you're gone.**
All writing, advice, Reels and builds follow this. Full brief: `bots/direction.md` on the
`claude/bots-memory` branch.

- Sell the outcome (stronger, calmer, better sleep, aging well) plus the habit, never "poses".
- No equipment race (cold plunge, sauna, reformers): chains win there. We win on habit and teacher.
- Pilates, runners, office-syndrome classes are front doors to Mysore, judged by conversions.
- 180K program pitch: "how to build students who stay for years" (retention).
- Builds: the student profile is the habit system (attendance streak, "see you tomorrow" list,
  12-week proof check, renewal shown with the proof).
- Never use a statistic in public until it is checked against its source.
- **Rule #1, the stakes test (Boonchu, 2 Nov 2026):** every piece of content and every selling line
  (Reels, hooks, captions, carousels, stories, jokes, quotes, learning artifacts, lead replies) first answers
  "Stakes: what happens if this does not work or does not happen?" and "Why care?", one line each.
  For a problem: what happens if nobody solves it. For a benefit or quote: what happens if I don't.
  True stakes only: no health fear, no medical promise, no unchecked number, no shaming. Full text:
  `bots/direction.md` on `claude/bots-memory`.

## Key Facts for Any Claude Instance

- **Server:** `server.js` — main Express app, runs on Railway
- **Database:** Neo4j (credentials in `.env`, never commit)
- **Student pages:** `pages/` — HTML templates for student-facing UI
- **Public assets:** `public/` — CSS, JS, images
- **Bangkok shala:** `bkk-api.js` + `public/bkk.html` (`/book`, `/shala`),
  `bkk-admin.html`, `bkk-door.html` (`/door`, teacher-side check-in).
  Own `bkk_*` Postgres tables — Rezerv's tables are read-only here.
  Fonts are self-hosted in `public/fonts/` (Long Cang for display, IBM Plex Sans
  Thai for text) because the Google Fonts CDN is blocked in China.
  On `/book` (day list and week view) an online class hangs under its shala class of the same kind that day
  as one small "online" button, never a row of its own: students booked it by mistake (Boonchu, 30 Nov 2026).
  On `/book` a class leaves the timetable when it ends (start + its length; an online class with the shala class it
  hangs under), and the day list opens on the first day that still has a class (`dropEnded`, `firstDay`; Boonchu,
  4 Dec 2026: at 9 pm the morning's classes still showed). The schedule API still lists them until midnight for Admin.
- **One-date classes and closed days (30 Nov 2026):** a slot with `only_date` runs on that date only (`ONE_OFF_SLOTS` in
  `bkk-api.js`, inserted once by code with weekday 7, so older code never shows it; `slotOn(slot, date)`, or
  `SLOT_ON_SQL` in SQL, everywhere a class is picked by weekday). `CLOSED_DAYS` (whole day, or named classes that day) are
  off the student timetable (`closedDays` in the schedule, "Closed" on the month poster) and refused for student
  bookings, but a seat booked before stays booked: staff press "Close this class" in Admin (credit back + email) when
  Boonchu says so. Until then Admin marks the class "off the student timetable", the door tablet, /teach, Admin Today and
  the team brief show it only while someone holds a seat (never as the next class), and a student who cancels it always
  gets the credit back. New Year 2026/27: Led Primary Wed 30 Dec 07:00 instead of Mysore, closed 31 Dec and 1 Jan, Sat 2 Jan led Primary only (M).
- **Door tablet:** `public/bkk-tablet.html` at `/tablet` (an iPad at the door, iPadOS 16 Safari, Guided Access).
  Students tap their own booked tile, "Is this you?", and are checked in. The whole screen follows the language
  button (ไทย, EN, 中文, RU); with none picked it is Thai + English; screens with no buttons (waiting, moon day,
  pairing) show all 4. With two classes open at once the list has a part for each class, the one still to start on top (28 Nov 2026). It holds a door key in the header
  `x-door-key` (localStorage `aybkk_door_key`), never the admin key. Pair it in Admin, Settings, Door tablets:
  the tablet shows a code, staff type it there; one tablet at a time, Unpair ends it. The door key opens only
  `/api/bkk/door/*` and those routes take nothing else: it sees "Name L." and in or not for the seats of today's
  in-person classes whose window is open (an hour before the start until the class ends), each seat as a signed
  handle, and for a student with a profile photo one signed face link (`f`, 320 px), shown in the tile and "Is this
  you?" circles (initials when there is none). That link opens with no key but names the tablet and ends with the
  class: it stops at the class end, at once on Unpair, a staff sign-out or a removed photo. Boonchu asked students to
  add a photo for check-in, so a photo in a profile is shown there (20 Nov 2026); the upload card says so in all 4
  languages. Never a member code, email, phone, pass or price. It cannot open Admin, /door or /teach.
  After a fresh check-in (not an "already") the welcome also shows the shala's two asks in the screen's languages and
  stays 8 s, a tap closes it: don't move your mat yourself, the teacher arranges the space; nothing breakable on the floor (Boonchu,
  18 Dec 2026; `tipMat`, `tipThings`). The same asks follow every in-person booking popup on /book and a paid booking's
  (`matNote`), and sit in "Your first class" (`f7`). TH, ZH and RU need a native check; the Thai popup says นะคะ.
  `/teach` can check in, undo, add someone with a started pass and take off its own add (today, in person,
  each saying who in `bkk_bookings.checkin_via`/`checkin_by`); wrong teacher passcodes lock an address out, but a
  browser that signed in before sends its `X-Teacher-Known` mark and is counted on its own (the shala wifi is one address).
- **Student agreement:** the text is `CONSENT_TEXT` in `bkk-api.js` (v2 since 25 Nov 2026: v1 word for word but for the privacy notice's photo sentence, which names Cloudflare; the agreement being the same words, a v1 signature and a guardian's paper for v1 still count (`CONSENT_SAME`: every version whose agreement hash equals the current one in all 4 languages), new ones are v2; v1: EN and TH "draft 3", Thai says เค้า for he/she/they, never เขา; ZH and RU need a native check), hashes pinned in `test/bkk-api.test.js` (new words are a new version), served at `GET /api/bkk/consent`; signatures go to append-only `bkk_consents`, and a copy is emailed (a checkout's once paid). Its privacy notice names every service personal data goes to (inbox.js, team-brief.js and server.js too, OpenRouter for the staff AI summary of a journal): a new one means new text. Admin, Settings, Student agreement holds the switch `consent_mode`: off as shipped (nothing changes), ask (checkout asks before the gateway), require (a student's own booking asks too); while on, `/bkk` and `/orientation-bkk.html` (the old waiver form) 302 to `/book` (a database that does not answer in 1.5 s reads as off there and on `/policy`). It cannot leave off without all 4 languages and the privacy notice's legal name, address and email. Payments, staff, /teach, imports and check-ins are never refused. The door key and `/tablet` get nothing of it; `/teach` gets only `signed` and `under20` as true/false.
- **Monthly theme (/book section, 30 Nov 2026):** `public/themes/<YYYY-MM>.json`, listed in `public/themes/index.json`; the latest month at or
  before today shows, and next month's from its own `from` day (the day its Reel goes out). Fields in 4 languages: `title`, `lead`, a
  comparison `rows` table or an article `body` (parts, each an optional `h` and paragraphs `p`), `stakes`, `cta` (`lead`, a bold line above
  the buttons; `href` "#book" opens the timetable, "#packages" the Packages tab; `more`, a second button with its own `label` and `href`). `/theme` (always the current one) sends readers to `/book?src=…#theme`, which opens the
  article whole; Admin's landing box counts them as page `theme` (`view`, `book`, `pkgs`), by `?src=` (a channel or post, never a person).
  `/bandha` (December 2026, Boonchu's text, 1 Dec 2026) is an article page of its own: `public/bandha.html` on aybkk.net,
  `public/bandha-zh.html` on cn.aybkk.net (style `public/article.css`), both in the sitemap; each counts a `view` and its Book tap as page `theme` (`?src=`, default `bandha`, on the Chinese page `bandha-zh`; a src with an @ counts as the default).
  The English page's ไทย and RU links open `/book?src=bandha-th&lang=th#theme` (and `-ru`, `ru`): `/book` takes `?lang=` (en, th, zh, ru) and keeps it as the language button does.
- **Getting here guide (Boonchu, 11 Dec 2026):** `/arrive` is `public/arrive.html` on aybkk.net and `public/arrive-zh.html` on
  cn.aybkk.net (style `public/article.css`), both in the sitemap, linked from Find us on `/book` (`arriveBtn`, 4 languages; TH and
  RU readers get the English page). Before you fly (30 days visa-free for Chinese passports, a visa before travel for longer
  stays; TDAC; SIM; money), a Thai card for the driver, 5 ways from each airport (BKK, DMK), the last walk (Phrom Phong Exit 5,
  never crossing Sukhumvit Road), safety and help numbers, and 31 numbered places (stay, coffee, food, shops) matching the map
  `public/img/arrive-map-en.svg` / `-zh.svg`: a static SVG drawn from OpenStreetMap data (ODbL, credited on the map), so it loads
  in China with no map service. Every fact was checked on 11 Dec 2026 against official or 2025-2026 sources; prices are ranges.
  ZH needs a native check; the Thai driver card needs a Thai check.
- **After paying on /book (Boonchu, 1 Dec 2026):** a box under "Book a class" (`#afterPay`, `drawAfter` in `public/bkk.html`)
  replaces the one popup. While pay/check says `pending` within 20 minutes of Pay it shows "Payment not confirmed yet" (a
  stopped or declined payment reads the same, so the box says both and can be closed; the jump to it happens once) and asks
  again 4 times (about 6 minutes), then says it stopped; void, unknown and older orders show nothing. A returning student (email already on a profile, so checkout signs this phone out on purpose) gets
  "Payment received" with the email they paid with (kept in `aybkk_pending`, then `aybkk_after` in their own browser) and an
  "Email me a link" button (`/api/bkk/login/request`; the server sends 3 links an hour per email, the receipt's included, so
  the box allows 2 taps an hour and then says so); it stays until this phone is
  signed in, they close it, or 2 days pass. A signed-in buyer gets the popup as before (now in 4 languages); a booked class keeps
  its popup. Inside LINE, Instagram, Facebook or WeChat the buy dialog says to open the page in Safari or Chrome before paying
  (LINE gets a button: `?openExternalBrowser=1`), because the bank often hands the student back to the phone's browser.
- **No-shows (Boonchu, 2 Dec 2026):** `noShowSweep` in `bkk-api.js` (every 10 min, 3 min after start, advisory lock;
  BKK_TIMERS=off in tests, which call it) turns a seat still `booked` and never checked in into status `noshow` 15 minutes
  after its class ends, with one row in `bkk_noshows` (keyed by booking, `marked_at`/`marked_via`, `undone_at`/`undone_via`/
  `undone_by`): the negative mark; its detail is staff only (never /me, the door tablet, emails; a student who taps Cancel
  on one reads "that class is over"), but the student sees the count (below). It starts on `noshow_from` in `bkk_settings` (JSON, the day it went live) and each run looks back
  2 days only, so a later pause or slot change never marks an old seat. Never swept: online classes, CLOSED_DAYS, cancelled
  classes, moon days, Rezerv seats (`source` rezerv), seats moved onto a pass, a pass paused that day. Any check-in after it
  (Admin In, /teach, /door, a late add, a Rezerv import saying attended) turns it back to `booked`; a staff cancel ("Excuse"
  in the class view), Close this class or a merge cancels it. The trigger `bkk_noshow_undone` closes the mark on every such
  path (`undone_via`: the check-in's `checkin_via`, or `cancelled`, `closed`, `merged`); an unmerge brings a no-show back with
  its mark. Students cannot cancel an unchecked seat on a class that is over (except a CLOSED_DAYS one). Admin: the Students
  card and History say "No-shows: N in the last 30 days", each History row says when it was recorded or how it was undone,
  the calendar shows "✗N" (a swept seat still counts as booked and full), Admin Today, /teach and /door list today's no-shows
  with Check in (/door by the booking itself). Rolling back to code from before this: first run
  `UPDATE bkk_bookings SET status='booked' WHERE status='noshow' AND source IS DISTINCT FROM 'rezerv'` (the trigger closes
  the marks), since older code only knows Rezerv no-shows; the table and trigger can stay.
- **Class counts on a student's record (Boonchu, 2 Dec 2026):** came, cancelled and no-show, all and the last 30 days, by one
  rule (`classCounts` in `bkk-api.js`): came = checked in (`ATTENDED`, as mornings practised; online classes have no
  check-in); cancelled = the student's own cancels or staff's for them, not a class the shala closed (`class cancelled:`, or
  `closed day:` written when a student cancels a CLOSED_DAYS seat), a merged double or a name staff or /teach added by
  mistake (`added … by mistake`); no-show = recorded here (`noshow`, not Rezerv's own; older seats never checked in are not
  counted: their check-ins were not reliable); 30 days by class day, a cancel by the earlier of the day it was made and the
  class day. The student sees them in My account ("My classes", under the mornings practised, with a line on how
  to fix a wrong no-show; `classes` in `GET /api/bkk/me/:code`, numbers only); staff on the Admin Students card and at the
  top of History (`counts`).
- **Passes on the student page and the desk note (24 Nov 2026):** `GET /api/bkk/me/:code` never lists a void pass,
  and marks one whose last day has gone `ended` (a running freeze has moved its end out already); My account shows live passes, with
  ended ones folded under "Past passes". The desk note is `bkk_members.desk_note` (+ `desk_note_at`), one box on the
  Admin student card, saved by `POST /api/bkk/admin/members/:code/note` (admin key, a stale `at` is 409): staff only,
  never on /me, the door, /teach, emails or exports.
- **Bills, "Ask to pay" (Boonchu, 2 Dec 2026):** staff ask one student to pay for something that is not a package (a mat,
  a tee) on the Admin student card; `bkk_bills` (item, `base_thb` = the price before VAT); the student sees a "To pay" card at
  the top of My account (`/me` `bills`: open ones only, never who asked or a cancel note). Under 2,000 baht (`BILL_ONLINE_FROM`,
  on the price before VAT) it is paid at the desk: "Paid at the desk" (cash, transfer, card) records a paid `bkk_orders` row
  of kind `'bill'`, no fee: cash is the price typed with VAT inside it, never zero (Boonchu, 2 Dec 2026: a 200 mat is 200
  cash, booked 187 + 13 VAT, `billCash`); a transfer or the card machine adds VAT like a desk sale (200 + 14). From 2,000 the student pays online (`POST /api/bkk/me/:code/bills/:id/pay`,
  fee and VAT added as a package; a try is used again for a day and asked about first); `activateBill` never makes a pass,
  and a payment after a cancel, or a second one, is kept (bill paid, Telegram says so). "Undo payment" on a paid bill
  (Admin card) voids its payment (`/admin/orders/:id/void`): the bill is owed again (or stays paid by its other payment, or cancelled). Merges carry bills. Receipts are
  `billReceipt` (EN). ZH and RU texts on the card need a native check.
- **Birthday code BOONCHU53 (Boonchu's 53rd, 2 Dec 2026):** `PROMOS` in `bkk-api.js`: 53% off 1 month unlimited (`unlim1`),
  bought online on 6 Dec 2026 (00:00 to 23:59 Bangkok; moved from 5 Dec by Boonchu, 3 Dec 2026, so nothing shows before 6 Dec 00:00), everyone, one per person (a profile that paid with it, by the email
  typed; `promoUsed`); the fee and VAT go on the discounted price. `POST /api/bkk/promo/check` prices it for the code box;
  `/api/bkk/products` has `promo` (package, %, from, until, start, never the word) from a day before until it ends;
  /book shows a line on that package and a code box in its buy dialog only between from and until (`promoOn()`, the page
  clock, so an open tab switches on at midnight). `bkk_orders.promo` keeps the code (Payments shows it). Paid (Boonchu, 4 Dec
  2026): one rule, `promoPlan`: the day after the last package the member held ends, fixed, whether or not they come that
  day: a membership (or any frozen pass) on its last day (a 1-year member: the day after the year), a class pack on its
  last day while classes are left, else on its last class booked (using it up early starts the month early; a class
  cancelled back moves it later again); else 7 Dec or the payment day, whichever is later. Only packages made before
  the month count, or ones that had started by the last day of the sale (a Rezerv import, a corrected grant): a renewal
  bought after it never pushes it. A membership or pack bought but not started (frozen or not): the month waits, undated ("Starts the
  day after the pass you hold now ends" in My account, `afterPass` in `/me`; no class is booked on it meanwhile,
  `PROMO_WAITING`), and is dated once that one has its dates.
  `realignPromo` keeps every birthday month not begun yet on that rule, never on a day before tomorrow: after every seat
  `takeSeat` takes, a freeze, unfreeze, extension or void, and `promoRealignSweep` every 10 minutes for anything else.
  A move keeps the month's length (days staff added to it stay); a class booked on it that the move leaves outside goes
  onto the membership that now covers that day, and when none does the month stays and Telegram says so once
  (`promo-stuck`). One member's months change one at a time: `takeSeat`, /teach's add and `realignPromo` take the
  advisory lock (`PROMO_LOCK`, member id) after the class lock and before touching a pass. Unfreeze re-checks the pass is still frozen (a double tap hands days
  back once). The receipt gives the dates (with a pack that alone set the day: "If you use up your class pack before
  then, it can start sooner, on the day after your last class"); /book's code box says the same in 4 languages (ZH and
  RU need a native check). The promo tests pick classes from the real day (the timetable's clock), never fixed dates.
  Fixed starts use `bkk_passes.start_fixed`, so a class booked before it never moves it earlier.
  Two tries both paid keep both months and ping `promo-twice`. The receipt says when the month runs. Online only (Boonchu).
- **Photo costs (Cloudinary free plan):** never change a `PHOTO_SIZES` or `FACE_SIZES` string in `bkk-api.js` (a new string re-bills every photo opened again). Download goes through the signed `/api/bkk/photo/<id>.<sig>/AYBKK-photo.jpg` (the stored JPEG, no copy made); staff `/photos` shows Drive thumbnails for Drive imports (the Drive id never reaches a student); `photos_daily_cap` (default 100, 0 = none, Admin, Settings) limits new photos a day while Cloudinary is 90% used or more.
- **IDCN#3 teacher training (24 Nov 2026):** Machi's `idcn-api.js` app (`idc_*` tables, `/idcn3/<slug>`, admin
  `public/idcn-admin.html`), now tied to AYBKK accounts: `idc_students.member_id` links a student to their
  `bkk_members` profile (folded profiles followed), so the student's own AYBKK sign-in (`x-member-code`) opens their page
  and only theirs; the old passcode still works. `/idcn3` is the one cohort link (sends a signed-in student to their page,
  else bkk's email sign-in); My account shows an IDCN card. Admin: bulk add (code or email, never a second account),
  "Link AYBKK account", a 7-day login link per student (bkk's `staffSigninLink`), the calendar pasted as Boonchu's table
  (`idc_days`, `idc_sessions` from "#N"/"SN" in a slot), assignments per session and one teacher comment per student per
  day; hand-ins are per session (the old daily video box is gone, Boonchu, 25 Nov 2026; earlier videos still
  list under Assignments & notes), or answer one of the student's own assignments outside the calendar (`for_note`, a form
  under each such assignment). An assignment may carry a deadline (`due_at`, Admin's "Deadline, Bangkok time", through the
  end of that minute; Boonchu, 2 Dec 2026): the student page shows a red banner on top and a red box on it (Bangkok and China
  time, time left; before signing it says to confirm the spot first; never for a withdrawn student) until it is handed in,
  then "on time" or "late"; a late one is still taken. A hand-in to an assignment needs its video (or photo): words alone are
  refused, it is dated when the request arrives (not when a slow upload ends), and it counts only once its file arrived. Every hand-in pings Boonchu's
  Telegram (bkk's `notify`: name, what, Bangkok time, on time or late), and Admin, Students lists "Hand-ins with a deadline"
  (`/api/idcn/admin/<course>/due`: the first hand-in decides; withdrawn students left out; "not signed" marks those who
  cannot see it yet), one line per assignment (same title and words; a student's second copy of them, a task sent again,
  is a line of its own); "Change deadline" moves the line, and a student's own "deadline" button moves hers alone (travel,
  sickness; Boonchu, 3 Dec 2026): `/due/move` with `one: true` sets `idc_notes.due_own`, shown as "own deadline" and left
  out when the line moves (a line move clears it for those it moves); the line's deadline is the most common among the
  rest. Each student is judged on her own deadline everywhere (page, dots, Telegram). Send to ALL names the deadline first. "My homework" (Boonchu, 3 Dec 2026): `homeworkOf` in `idcn-api.js` is the one rule
  (each assignment outside the calendar, and each session with an assignment, is one item, but not a session on a day
  before the student's own start unless she answered it; an assignment is in once a
  hand-in to it has its file, a session once a hand-in there has words or a file; the first one decides on time): the
  student page shows a dot per item at the top (green on time, amber late, red past its deadline, grey not yet; tap opens
  it; never for a withdrawn student) and Admin's student card says "homework N/M" with late and past-deadline counts.
  The page's undated feed carries every assignment and every hand-in to one, and the newest 100 of the other notes.
  The teacher's word on a hand-in (Boonchu, 3 Dec 2026): `PUT /api/idcn/admin/<course>/submissions/<id>/reply` (admin key)
  saves a comment (`reply`, `reply_by`, `reply_at`; saved again it is edited) or, with no text, "watched" only; `seen_at`
  keeps the first watched time; `watched: true` keeps a comment already there (an older tab); `clear` takes it back; a
  hand-in whose file has not arrived is refused (409). A comment typed in one box survives another box's save. Staff write it on the student's own page opened from Admin (the
  profile says `staff`; the name is remembered in that browser); the student sees "Teacher's comment" or "Your teacher has
  watched this ✓" under the hand-in, and My homework counts how many were watched. Admin's hand-in list marks "watched ✓". `start_date` is per student (alumni start 2027-01-24, session #13); Mon 11 Jan 2027 is arrival (morning practice only), Tue 12 Jan the first session, Tue 9 Feb the last day (`COURSE_DAYS`, Boonchu, 27 Nov 2026), shown beside the signed terms, whose date line stays "11 Jan to 9 Feb"; `terms_arranged` opens the course
  without the sign flow. The staff note (`cohort_note`) never reaches the student. The roster, calendar text and links
  are entered in Admin, never in git.
- **Course files and old workshop photos off Cloudinary (25 Nov 2026, `lib/media-store.js`):** with the same four
  `R2_*` variables, every IDCN upload (hub photos, hand-ins with videos up to 100 MB, notes, payment screenshots) goes to
  R2; the database keeps `r2:<key>` and pages get signed `/md/<exp>.<sig>/idcn/...` links made when sent (`private`,
  byte ranges for video; a payment screenshot's link ends within 2 days). Assignment and note files (`/note/`) are watch-only
  (Boonchu, 2 Dec 2026): their link ends within 2 days too and one that never ends, handed out before, opens nothing
  (`SHORT` in `lib/media-store.js`); on the student page their player has no Download, picture in picture or right-click,
  a "For course members only" line under it, and fetches the page again when its link has ended; a withdrawn student
  keeps the words of notes and assignments, never their files (staff still see them). Hand-ins keep links that never end.
  No page can stop a screen recording: a name burned into the video by the editor is the deterrent. The hub lists from `idc_hub_photos`, plus
  Cloudinary's tag search until `hub_copied`. A file that fails never costs the words or the payment: the row is saved
  with `media_state`/`proof_state` 'failed' and the file is sent again (student: the button on the hand-in; staff:
  Send again or Day by day; a payment shows "Screenshot missing" on its student's card with Upload screenshot, and
  Remove for a row saved twice, `DELETE /api/idcn/admin/<course>/payments/<id>`, only rows with no screenshot). With
  R2 on, photos are made again with no camera data (the decode in `lib/photo-queue.js`, one photo at a time on the
  whole server, shared with `lib/r2.js`); a payment screenshot keeps its own size (up to 25 MP, a PNG stays PNG), a
  GIF is kept as it came, a video sent as application/octet-stream is known by its first bytes, and a photo it cannot
  use (HEIC) gets its reason and `photoType`/`photoBig`, never "send again". Old workshop photos
  (`POST /api/upload/student-photo`, no key, as before: anyone can still set a student's face to a new file; with R2 on
  at most 300 an hour from one address, faces at most 16 MP) go to R2 as a new random `/sp/<32 hex>.jpg` (400 px
  square, public like the old links); Neo4j's old `aybkk-students` Cloudinary links are not changed but rewritten in
  every answer (`wsPhotos.rewrite`, percent-encoded ids too) once `ws_photo_map` has their copy (read at start, tried
  again every 30 s if the database refused, read again every 5 min), and the share card reads the copy from R2. The
  copies (`/api/idcn/admin/media-copy` for every course and `/api/idcn/admin/<course>/media-copy`,
  `/api/ws-photos/copy`, staff key) start by themselves with R2 on, 3 min after each start and every 3 h until nothing
  is left (until 2027), one server at a time (a Postgres advisory lock); staff see them and Copy now in Admin, Settings,
  "Course files and old workshop photos" and in IDCN admin, "Files on Cloudinary". After one whole old-workshop pass
  with nothing failed or left, a done mark (`ws_photo_copy`) stops its runs by themselves for good and Admin says done;
  Copy now still runs a full pass. A row points at a copy only after a
  HEAD check (size, MD5, and the size Cloudinary lists) and keeps the old link in `media_src`/`proof_src`;
  Cloudinary's files are kept. With R2 off all of this is as before, except that a failed file still saves the row.
- **Class photos:** new ones go to Cloudflare R2 when `R2_ACCOUNT_ID`, `R2_ACCESS_KEY_ID`, `R2_SECRET_ACCESS_KEY`
  and `R2_BUCKET` are all set (`lib/r2.js`); until then everything is on Cloudinary as before. Once a photo is in R2
  the switch is one-way: with a variable missing, or the code rolled back past this change, R2 photos do not show
  (`/ph` answers 503, Save fails) until the variables are back. The privacy notice names Cloudflare since v2.
  `bkk_photos.store` says where a photo is; in R2 it is `cls/<class date>/<r2_key>/v.jpg` (long side 2560 px, upright,
  no metadata) and `t.webp` (the 600 px tile). Students get `/ph/<id>.<sig>/t.webp` and `v.jpg` (signed, never
  ending, relative so cn.aybkk.net works too), sent `public, max-age=86400, s-maxage=86400` so Cloudflare's edge keeps
  them: a deleted photo can still show for up to a day. Admin, Settings, "Photo storage": Test R2, photo counts, and
  Start/Stop for moving the older Cloudinary photos (about 3 a minute, after Test R2 passes, each checked in R2 before
  it switches; state in `bkk_settings` `photo_r2_move`; a server start stops it, Start goes on). Copies to remove
  (a moved photo's Cloudinary copy a day after its move, R2 copies that could not be deleted) wait in
  `bkk_photo_orphans`. With R2 on, `photos_daily_cap` does not apply.
  **Cloudinary exit (25 Nov 2026, the account closes 29 Nov):** Photo storage offers "Fast move (before Cloudinary
  closes)": faces first, then 4 photos at a time a quarter second apart, photos with no Drive copy first, from the stored
  Cloudinary JPEG, else Drive's 2048 px copy (never the Drive original); a JPEG of at most 2560 px with no EXIF turn goes
  to R2 as it is, metadata and anything after its end out. A Drive copy is taken only if it is the same shape and not
  smaller than the one on Cloudinary (both moves). A new pass (Start after the end) tries every photo left again, those
  passed over after two server stops too. A fast move keeps every Cloudinary copy (`not_before` infinity in
  `bkk_photo_orphans`, faces' copies there too as `aybkk-profile/<ref>`) until staff press "Remove the Cloudinary copies
  of moved photos" (Boonchu's call). Faces with R2 on are `bkk_members.photo_id` `r2face/<8 hex>/<ref>`
  (`face/<8 hex>/<ref>/l|d|s.jpg`, 600, 320, 160 px; the 8 hex is new for each upload or move, so two tries never share
  files), under the same ref, so every face link handed out (door tablet too) keeps working; the face route stays
  `private, max-age` and never a public cache. A new face is a square from the middle of a wide photo and near the top of
  a tall one (no face finder); a HEIC is refused with 415 (the page asks for a JPEG or a screenshot) and anything over
  4096 px or 16 MP with 413, neither counted as a try. A normal Start moves the faces too. Rolled back to code from
  before this, faces in R2 show as initials until rolled forward, and the kept Cloudinary copies stay (that code's sweeps
  never take a `not_before` infinity row). The save, face and `/ph` links are
  signed with `PHOTO_LINK_SECRET`, else `CLOUDINARY_API_SECRET`: never remove `CLOUDINARY_API_SECRET` unless
  `PHOTO_LINK_SECRET` holds the same value, or every photo and face link stops. The `PHOTO_SIZES`/`FACE_SIZES` strings
  never change (a new one re-bills every photo). **Cloudinary is closed from 29 Nov 2026:** nothing a student or
  teacher does waits on it (a delete there is noted in `bkk_photo_orphans` or `bkk_face_orphans` and tried in the
  background, 10 s at most; with R2 on the `/photos` meter does not ask it), and the Cloudinary variables stay in
  Railway unless `PHOTO_LINK_SECRET` holds `CLOUDINARY_API_SECRET`'s value.
- **Inbox:** `inbox.js` keeps 1:1 chats from the LINE Official Account (`/line/webhook`) and
  Instagram/Facebook DMs and comments (`/meta/webhook`) in `aybkk_inbox` for 90 days.
  Machi reads `GET /api/inbox` (header `x-inbox-key`). Env: `INBOX_KEY`; `LINE_CHANNEL_SECRET`
  (LINE signature); `META_APP_SECRET`, `META_VERIFY_TOKEN`, optional `META_PAGE_TOKEN` (names).
  Optional `ANTHROPIC_API_KEY` sorts each message on arrival and sends hot ones to Boonchu's
  Telegram (`INBOX_AI_MODEL`, default Opus 5.5; `INBOX_AI_DAILY_CAP`, default 150 calls).
  **Real fit** on an In-Depth application is worked out at save time by the one `REAL_FIT` rule in `inbox.js`
  (now: Primary yes, Mysore and led classes yes, all 30 days on the Chinese list, 4+ mornings, 2+ years; not
  teaching, not the video). The weekly counts (Admin "Landing pages, by week", `/api/bkk/admin/landing-weeks`,
  rows in `bkk_start_events`) hold no personal data, outlive the 90-day purge and stay staff only. A `?src=` or
  `?for=` code names a channel, post or headline, never a person (no names, phones or IDs in a link).
- **Practice journal pings (Boonchu, 10 Dec 2026):** every journal entry an aybkk.net member writes (`POST /api/journal/checkin`,
  journal id `bkk-…`) pings Boonchu's Telegram through bkk's `notify` (`app.locals.bkkReady`, set in `server.js`): the
  profile's name (never the name a request types), practice day, what was hard, the note on the last asana and the
  practice note (cut by characters, never inside an emoji), and a `/my-journal.html?id=` link (`PUBLIC_BASE_URL`). Only
  the journal id the request names, when it belongs to a profile, pings (a made-up `bkk-` id, or a request with no id,
  sends nothing; a name never finds a `bkk-` journal); at most 3 pings an hour per journal and 60 in all (the chat is
  shared with payment alerts). China workshop journals send nothing, and a failed
  ping never fails the save (`journalPing` in `api/student-journal.js`). The 20:00 team summary still counts entries.
- **Team brief:** `team-brief.js`, sent by the main AYBKK LINE OA (`LINE_CHANNEL_ACCESS_TOKEN`) to the one staff group accepted in Admin. Groups it hears of on `/line/webhook` (signed with `LINE_CHANNEL_SECRET`, `team.takeLine(req)` beside the inbox) or that staff add by ID wait until accepted; nothing is saved by itself and leaving the saved group clears it. On its first start it clears, once per database (`team_line_sender`), the group and switches the LINE account used before left under the same keys. Morning brief Tue to Fri 05:00, Mon 05:30, Sat and Sun 06:00 (Bangkok), 20:00 day summary, each off until switched on. Admin, Settings, "LINE team brief" shows the secret and token (whose account), the last signed event, the group, waiting groups, add by ID, the switches and tomorrow's preview. Never a reply in a group. A group push counts once per member against the main account's monthly quota, shared with messages to students. Admin routes `/api/bkk/admin/team/*` (status, preview, send, brief, group) and `/api/bkk/admin/inbox`, all with `x-bkk-key`.
- **Tee pre-order (pickup in China, 24 Nov 2026):** `bkk-api.js` (`bkk_tee_drops`, `bkk_tee_stock`, `bkk_tee_orders`,
  `bkk_tee_lines`; money rows are `bkk_orders.kind='tee'`), the `#tees` section of `public/bkk.html` (`/tees`, the
  order link `cn.aybkk.net/book#tee=<token>`), Admin "Tees" tab. Paid through PaySolutions like a package, never a
  member, pass or the class agreement; its own notice `TEE_NOTICE` (EN, ZH needs a native check). Stock is worked out
  from the order lines under a drop lock, never counted down; an unpaid order holds its tees for `hold_min`, can be
  paid from its link while held and let go by it ("Change my order"). Telegram lines carry the ref and tee count,
  never the buyer. Contact details go `purge_days` after hand-over (7 after a cancel or a lapsed hold), never early
  while the money could still turn paid; a problem note or a wrong-amount payment keeps them at most 60 days longer
  (the notice says so). Finish waits for live holds; a payment after Finish is oversold (refund).
- **Rezerv import from the command line:** `scripts/rezerv-import.js` (`check`, `write --expect`, `plan`, `run-all`) is the admin page's "Move everything from Rezerv" box without the uploads. It runs the page's own parsing code, taken out of `public/bkk-admin.html` by name, so renaming one of those functions stops the tool until it is brought in line.
  It prints counts and reason codes only (names go to `--details`, mode 0600) and sends `x-bkk-key` only when `BKK_ADMIN_KEY` is set. Test: `test/rezerv-import-cli.test.js`.
  Rows go only to `https://aybkk.net`, `https://my.aybkk.com` or a test server on this machine. `run-all <dir>` only looks; `run-all <dir> --save` saves, and stops at the first file a person must see. Rezerv exports and details files name students and this repo is public: keep them outside the repo (or in the git-ignored `rezerv-export/`); the tool refuses a path git would take.
  `compare <dir>` (26 Nov 2026) puts every Rezerv pass saved here next to that folder's passes and visits files through the read-only `POST /api/bkk/admin/rezerv/compare` and saves nothing; it writes a 0600 fixes file (`compare-fixes.json`, or `--fixes`) and a token, and `compare <dir> --apply FILE --expect TOKEN` makes the fixes (rows marked `"skip": true` left out) through `POST /api/bkk/admin/passes/:id/rezerv-fix` (look first by default, a note, the pass as the look saw it, a row in `bkk_pass_fixes`; Admin's "Fix as in Rezerv" on a pass uses it too) only while a fresh look gives that token. Count once, class by class (a Rezerv row is the class here with its booking ref, else the same day and slot or start): a pack's classes used is Rezerv's own count, plus each class here on that pass Rezerv did not count (a seat, or one cancelled late), each door seat "Rezerv package" Rezerv did not count that it alone could pay for, and each Rezerv booking brought over that was used here while Rezerv has it cancelled, less each one given back here (cancelled in time, class closed) that Rezerv still counts, up to its size; a pass Rezerv lists twice is compared as the copy in use, as the import keeps it. What cannot be worked out (over its size, a class tied to no one pack, a hand change here, an unpause after a fix included, a pass next to an aybkk.net one, a cancel with bookings here, a blank classes-left cell or one over the pack, a pause still to come, two profiles, two copies in use that differ) is listed for Boonchu with its baht value and never fixed. compare stops, comparing nothing, without past visits for each year from the day visits matter and the upcoming file, when the visits do not reach back to that day, or when a Rezerv booking brought over is in no visits file.
- **Student lists are private:** student lists and any count of students, members, bookings or practice at the shala are private: never in public pages, posts, Reels, captions, PR text or the public repo, and every route that lists students needs the admin key (`staffOnly` in `lib/staff-key.js`, header `X-Bkk-Key`; team pages load `/staff-key.js`).
  Two narrow exceptions: the door key (`x-door-key`) sees only "Name L." (and the face link) for today's open
  in-person classes, and a teacher passcode (`x-teacher-key`) sees the teacher's list (`/api/bkk/teacher/*`: students
  by a sealed ref with the small face link, no member codes, except the student view opened by a code the teacher typed).
  Every other route that lists students still needs the admin key.
  Files that name students (workshop rosters, QR cards, print files, journals, class photos) live in the git-ignored
  `private-data/` on a computer and in `/data/private` on the Railway volume. Rosters reach the server by
  `PUT /api/bkk/admin/rosters/<city>` (`x-bkk-key`), never by git.
- **No secrets in code:** passwords, keys and tokens come from `.env` / Railway variables only, never a typed-in
  fallback. `test/repo-hygiene.test.js` (CI: `repo-hygiene.yml`, every push) fails on a password, key or token in a
  tracked file, and on a tracked file that names students.
- **Inline JS gate:** After every Write/Edit, `scripts/check-inline-js.js` runs automatically (PostToolUse hook). If it fails, fix the JS syntax before proceeding.
- **package-lock.json** is tracked in git (intentional — see `.gitignore`)
- **Obsidian vault:** Boonchu's vault ("1st obsidian vault") syncs with Google Drive. ONE note per topic — never create companion/extra notes (e.g. "X students", "X links") next to an existing note. The Drive connector cannot edit or delete existing files, so to update a vault note, put the complete updated note content in the chat reply for Boonchu to paste in himself.

## AYBKK bot team (Claude routines on the Max plan, set up 28 Sep 2026)

Replaces the Hermes agents that billed OpenRouter per message. Each run is a fresh cloud
session on Boonchu's Claude Max plan (no API billing), model Opus 5.5 (Boonchu's choice).
Manage at claude.ai/code/routines. Neo (coder) is not a routine: it is Claude Code itself.
This repo is attached to each routine (Boonchu set it in the routines UI), which gives push access.

| Bot (short name) | Job | Daily (Bangkok) | Trigger id |
|---|---|---|---|
| Carnegie (Carne) | 180K lead list, reply and follow-up drafts | 06:37 | `trig_01NXpBtYBpHnsD6j9CWYB3si` |
| Plato | daily story-series Reel: his life or safe news → Indian myth or history → behavior → asana; hooks, script, EN/TH/ZH/RU captions, XHS title | 06:43 | `trig_018F4MLqhbuRom8kUVe4ARph` |
| Machiavelli (Machi) | chief of staff: morning brief at 07:08, check-ins at 13:08 and 19:08 that chase open decisions (one-tap choice, countdown, default), deliver due reminders and show the score (wins vs the gap, no pep talk) | 07:08, 13:08, 19:08 | `trig_01Awdy7kZdUgdu46mhfETVCT` |

- Memory and team chat live on the `claude/bots-memory` data branch: `bots/notebook/<bot>.md`,
  `bots/posts/<date>-<bot>.md`, `bots/board.md`. Never merge that branch into main.
- This repo is public, so Carnegie's lead table is stored only as
  `bots/notebook/carnegie-leads.md.enc` (openssl AES-256). The key lives in the Carnegie
  routine prompt and with Boonchu, never in this repo. Posts carry counts, never names.
- Boonchu talks to the team in two permanent sessions: "💬 Machi · AYBKK team chat"
  (`session_01QRPtAqCjY8bjNihjxsdNLn`: money, leads, decisions, reminders, wins) and
  "✍️ Plato · AYBKK content chat" (`session_01EpfSiAFErEs2e4MYfzK1F9`: Reels, carousels,
  captions, Postiz). They are his control panel for the connectors on his account; anything
  public or paid needs his "go" on that exact item. Machi's notebook has "Reminders" and
  "Wins" sections that the chat writes and the 3x-daily runs read. Scheduled runs are separate
  "⚡ AYBKK bot: …" sessions that don't show in the normal session list; find them under
  each routine at claude.ai/code/routines.
- Hard rules live in each routine prompt: drafts only, no logins to Meta, WeChat, Xiaohongshu,
  TikTok, LINE or Rezerv, no spending, never a price in a DM draft. Plato also never touches
  politics, war, royalty, government leaders, religious conflict or tragedies with victims:
  the business runs in China, Russia and Thailand.
- The routines hold no connectors. Giving a bot Gmail, Calendar or Postiz is done in the
  routines UI and needs Boonchu's yes first.

## AYBKK Bangkok study fees (aybkk.net), check here before quoting a price

From 12 Nov 2026, every price + 7% VAT (posters: bots/media/2026-11-06-price-poster on claude/bots-memory):
- 1 month 9,600 · 3 months 19,500 (6,500/month; Boonchu, 6 Nov 2026) · 6 months 34,200 (5,700/month, teacher's pick) · 12 months 63,600 (5,300/month, 12 months only; Boonchu, 11 Nov 2026: was 32,000 and 59,900)
- Drop-in 1,500 · 8 classes 7,600, use within 2 months (Boonchu, 9 Nov 2026)
- One price for everyone: no returning-student or promo price. The Sharathji promotion (Duo, Rookie Pack, Reset & Restart, Back to the Beat) ended on 11 Nov 2026.
- Unlimited (monthly) members: no minimum, no set 4 days a week (Boonchu, 9 Nov 2026). Thai: "ไม่กำหนด 4 วันต่ออาทิตย์ มาฝึกตามเวลาที่สะดวก", never "ไม่ต้องมา...".

Passes sold before 12 Nov keep what was bought: 12 months sold before 21 Oct keep their 13 months, Rezerv's old 45,000 THB 6-month passes are honored, and 10-class packs stay valid.

## Environment

Never commit `.env`. Required vars are documented in `check-env.js`.
Run `node check-env.js` to verify all secrets are present before starting the server.

## When Adding Features

- Edit existing files rather than creating new ones
- No comments unless the WHY is non-obvious
- No backwards-compatibility shims for removed code
- Test any student-facing UI change in a browser before marking done
