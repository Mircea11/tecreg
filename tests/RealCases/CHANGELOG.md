# Changelog

## Unreleased

- **One continuous drawing; pages only when asked**: a sheet that grows past its paper is one
  continuous drawing, shown by default without margins, frames or title blocks (the paper shown is
  what prints). "Show pages" (toolbar, command palette; kept between sessions) lays the pages
  side by side as printed: each frame shows its part of the drawing, cut at the frame, so a cable
  crossing a page break stops at one frame and goes on at the next. Nothing shows in the margins,
  and nothing can be drawn there. The PDF, SVG and DXF print the same pages.
  - Page breaks run through cables only: adding, moving or deleting circuits and groups (panel,
    assistant, templates, quick fixes) moves a column a break would cut onto the next page.
  - R-DOC-04 now flags an element outside the frames or cut by a page break (was: beyond the
    first paper, so everything on a sheet that grew).
  - File format 13: what sat on the second page and beyond of a sheet that grew moves back by the
    margins between pages (revisions too), so it prints where it did.
  - The position plan's strip of points to place sits 2 mm higher, inside the frame.
- **AI assistant, the open points of the 12 Nov evaluation** (Qwen 3.5 9B chosen):
  - A rating above what a circuit's cable allows is never applied while the cable stays, even
    when asked (an injected "40 A on 2.5 mm²" was obeyed once). The assistant says which section
    the rating needs and asks whether to rewire, without a second call to the model.
  - Deleting the one circuit the user plainly asks to delete ("verwijder de kring van de
    vaatwasser") is done when the model refuses on a misread rule (R-CIR-03).
  - A reply that asks for details without a question mark ends with a question.
  - Questions about a cable's capacity get the editor's Iz table with the project (the system
    prompt is unchanged, so its cache and the other answers are too).
  - Replays of the 9B's 12 Nov answers: 122/122 (was 120); ideal answers 122/122 (was 118); the
    40 wrong answers are still all rejected.
- **EV charger template**: its own 30 mA RCD is type B, and the circuit is sized to the board's
  connection: one rating below it (40 A at most), the charger at 80 % of the breaker, the section
  that rating needs (32 A, 6 mm², 5.75 kW on a 40 A connection). No more R-RCD-05 and R-SEL-02 on
  a fresh insert; the quote bundle follows. Quotes price a type B RCD as one (generic price
  371.94 €, the median of the catalogue's type B references), not at the type A median (49.08 €).
- **Fix**: a supply whose rating an import left blank (Trikker) is unknown, not 0 A: its circuits
  no longer all get "not selective with the supply" (R-SEL-02).
- **Model server**: `deploy/model-server/record-versions.sh` records what the server runs (the
  running vLLM command and unit, packages, GPU, model; secrets blanked);
  `enable-batching.sh` turns on serving several users at once, runs the determinism check and
  undoes it if answers differ. README updated for the 9B on `mpinch`.
- **Model server, the 9B from its unit**: on `mpinch` the 9B ran from a second unit
  (`vllm-tablo-9b`) while `vllm-tablo` still started the 27B (a reboot would have started both).
  `vllm-tablo.service` is now the 9B's unit (the earlier one is `vllm-tablo.27b.service`), and
  `install-unit.sh` installs it after asking: it stops and disables any other unit that runs
  vLLM and keeps the API key in use. `enable-batching.sh` also restores the settings when vLLM
  does not start with them. The three scripts ask for the SSH password once.
  Serving several users at once with identical answers is not possible with the 9B on vLLM 0.32
  (its Gated DeltaNet layers have no batch-invariant mode): one request at a time stays.

- **Sheets grow with the drawing**: when symbols run past the right edge of the paper (or below
  it), the sheet grows by whole papers. The editor shows them side by side, each with its frame
  and title block ("Main board (2/3)"), the grid and "fit page" cover them all, and column
  references go on across them (9–16 on the second A4). The PDF prints one true-size page per
  paper instead of cutting the drawing at the first page's edge; SVG, PNG and DXF exports cover
  the whole drawing. Moving the symbols back drops the extra papers. At most 12 papers each way.

- **Import draw.io and Trikker files** (decision 0034): File → Import now also opens `.drawio`
  diagrams (plain or compressed, and `.drawio.svg` exports) and Trikker's `.trik` / `.trikback`
  files. draw.io shapes are converted like QElectroTech and ProfiCAD drawings: breakers, RCDs,
  sockets, lights… recognised by their stencil and label (with the ratings in it), the others kept
  as drawn, edges as wires. A Trikker file holds the installation rather than a drawing, so Tablo
  draws the single-line diagram again from it, one sheet per board: supply, meter, main switch
  and RCD, RCD groups, breakers with rating, curve, poles and breaking capacity, cables, sockets,
  lights, EV chargers, PV, batteries, inverters, sub-boards; relays and contacts are listed in the
  dialog, not drawn. Tested on the example files Bluebits publishes and on draw.io's own
  electrical templates.

- **Terms of Service** page at `/terms/` (French, Dutch, English, German), in the same layout as
  the privacy and support pages: your projects stay yours, AI suggestions and RGIE checks are an
  aid that does not replace the inspection by an accredited body, liability, cancellation and
  account deletion, Belgian law. Linked from About Tablo, the sign-in form and the footers of the
  other public pages. The publisher's details are filled in `legal/legal.js`; the enterprise
  number is hidden until there is one.

- **Editor UX review fixes**: Enter, Tab and arrows go to a focused button or to the open menu
  instead of the drawing (arrows no longer nudge the selection while a menu is open);
  **Shift+F10** / the menu key opens the selection's menu from the keyboard. On a tablet, a tap
  on the empty sheet clears the selection, a pinch never places a device or a wire corner, and
  touches lost by the browser no longer leave the canvas stuck in zoom mode. A wobble on a wire's
  end handle no longer redraws the wire, and an end cannot be dropped onto the wire's other end.
  Swapping a symbol matches terminals by direction and position (a contact's bottom wire stays at
  the bottom) and never deletes a wire; bends are kept when the terminals do not move.
  Alt + drag works over overlapping items (Alt + click still goes through them); a terminal of a
  device in a group selection moves the group. A device already wired is not cut into a wire;
  cloning twice does not stack copies; ink belongs to its sheet; Esc cancels a drag from the
  palette; a long press on a palette symbol no longer stars it. "16A" typed as a rating reads 16
  and an unreadable value keeps the old one; a digit never replaces a tag. Read-only projects
  show no editing toolbar, suggestions or ink. Hints show ⌘ on a Mac. Faster: the drawing being
  dragged and the drop preview are computed once per move, the selection's circuits and findings
  once per change, smart guides only look at nearby devices, and finding badges are hidden while
  comparing revisions.

- **Suggestions and fixes on the drawing** (editor UX, step 7): with a device selected, Tablo
  shows the usual next step faded on the drawing — another point like the selected one at the end
  of its circuit (numbered next), a first point for a breaker that has none (a light at 10 A, else
  a socket), or the usual cable for a circuit that has none (XVB 3G/5G, section from the rating) —
  and **Tab** (or the chip in the selection toolbar) accepts it; the new point stays selected, so
  Tab again adds the next. Local and instant: no AI service needed. **Check findings are badged on
  the devices** they concern (red: error, orange: warning, with their count), and the selection
  toolbar and the right-click menu list them with their fixes — the one-click fix, the usual
  button, or the assistant — applied without going to the check panel.

- **Learning the editor** (editor UX, step 6): **?** (or File → Keyboard shortcuts and gestures)
  shows every shortcut, mouse modifier and touch gesture on one sheet. The hint under the drawing
  now follows what is going on — over a terminal, with a selection, while dragging, sliding a
  wire, drawing a wire, placing, drawing by hand — so each gesture explains itself. **Ctrl/⌘ Z**
  while drawing a wire takes back its last corner instead of the step before. The tutorial's
  wiring step and the user guide (new section 11, "Drawing faster", in the four languages) present
  the new ways of drawing.

- **Tablets** (editor UX, step 5): the drawing now follows the fingers — **two fingers pan and
  pinch-zoom** (also in the middle of a wire or a move, which is dropped), one finger on the empty
  sheet pans, a **long press** on the empty sheet starts a selection box and on a device opens its
  menu, a **two-finger tap undoes** and a three-finger tap redoes. With touch, targets are larger
  and the terminals of the selection stay visible (a finger cannot hover). **Draw by hand** (D, the
  pencil in the toolbar; pen, finger or mouse): a straight or L-shaped stroke becomes a wire
  snapped to the terminals and wires at its ends; other strokes stay as blue ink, which **Turn into
  a diagram (AI)** sends to the sketch reader (the same as AI → Sketch, without photographing a
  paper).

- **Arranging** (editor UX, step 4): **smart guides** while dragging — a terminal or centre that
  comes close to a nearby device's lines up exactly, with a guide line (Alt drags freely);
  **Diagram → Align and distribute** (also in the selection toolbar and the right-click menu):
  left / one vertical line / right, top / one horizontal line / bottom, even spacing across or
  down, with the wires following; **Ctrl/⌘+Alt drag** on the empty sheet makes room, pushing
  everything beyond the line aside and stretching the wires that cross it; **Select the circuit**
  (from its device or any point: device, points and every wire of the circuit) and **Select all of
  this kind**, for editing them together; **Alt+click** goes through items lying on top of each
  other.

- **Editing on the drawing** (editor UX, step 3): a small toolbar floats next to the selection
  with its tag and the values that matter (rating and curve, count and IP, the cable on a wire, a
  text's text), edited in place — with several devices of the same kind selected, a value applies
  to all — plus rotate, mirror, another one below / to the right (connected), swap for another
  symbol, re-route and delete. Typing a digit with a device selected starts editing its value,
  Enter or F2 its first field, and a double-click edits the tag on the spot (the sidebar keeps every
  property). **Right-click** opens a menu for what is under the pointer (or, on the empty sheet,
  paste here / insert here / select all / fit). The circuit table highlights and scrolls to the
  circuit selected on the drawing, and a click on a circuit's code selects it on the drawing.

- **Faster placing** (editor UX, step 2): **Ctrl/⌘ K** (or **/**) opens one search box for
  symbols (in all four languages), macros, commands and the tags on the drawing — Enter places the
  symbol where the pointer was and keeps the tool armed, runs the command, or jumps to the tag;
  Shift+Enter swaps the selected devices for the symbol. Symbols can be dragged from the palette
  onto the drawing (mouse, pen or finger), the palette shows **Favourites** (☆, or right-click)
  and **Recent** symbols at the top, and has a compact grid view. **Ctrl/⌘ D** repeats the last
  step: move a copy where it belongs, and the next ones follow at the same distance; copied points
  keep their circuit letter (A3 → A4). **Alt+Shift+arrow** adds the same device next to the
  selected one, connected the same way (a point gets its own branch off the circuit line, which is
  extended to reach it), at the spacing already used. **Shift + click** in the palette swaps the
  selected devices for that symbol, keeping their place, wires and tag.

- **Faster wiring** (editor UX, step 1): drag from any terminal in select mode to draw a wire, no
  need for the wire tool; a device with two terminals dropped onto a wire (placed or moved) cuts
  it and connects to both halves, with the wire highlighted before the drop; free terminals that
  face each other straight across (25 mm at most, nothing in between) connect on their own, shown
  dashed before the click (Shift turns both off). Drag a wire's segment to slide it (its ends stay
  put), Alt + drag to add a bend where it is grabbed, drag the end of a selected wire to another
  terminal; **Diagram → Re-route wires** draws the selected wires (or all) again. A wire that
  would go back on itself after a move is re-routed, a second wire between the same two
  terminals is not created, and connection targets are drawn clearer (a halo on terminals, the
  junction dot on wires).

- **Invoice status: draft, sent, paid** (decision 0033, project format 12): an invoice can be
  saved as a draft (no number yet, continued and changed later, or deleted) and issued when
  ready; issued invoices are marked paid with the date of payment (or back to sent), and say when
  they are overdue. Drafts never reach the client's page or a shared link. The dashboard lists
  unpaid invoices past their due date and drafts to issue; the project page shows each invoice's
  state.
- **A dashboard for signed-in users** (decision 0032): after signing in, and when the app starts
  signed in, a home with the project to resume and a button for each of its parts, new survey /
  diagram / template / file, every project of the workspace and of this device with its stage
  (survey → diagram → checks → quote → invoice), its checks and its next step (filters and a
  search), a to-do list (errors to fix, inspections due or late, open remarks, quotes unanswered
  or expired, invoices to issue) and the team's activity. On a phone it replaces the survey's
  project list. The Tablo logo in the editor goes back to it. Each project has its own page: one
  column per stage with what it holds (rooms and points, sheets, errors and measurements, quotes
  sent online and their state, invoices, signatures) and the way into each part. The server's
  site summaries now carry each project's status, and `GET /api/teams/:id/activity` lists the
  workspace's recent work.
- **The phone survey, quicker on site**: tapping a point tile again counts one more on its line
  (with Undo), the tiles stay at the bottom of the room, one circuit for several points at once
  (and the room's next points follow it), delete in each line's ⋯ menu, the kind of room from its
  name. On the board: photo first, a new circuit set like the last, previous / next circuit,
  points from rooms, and circuits by voice ("circuit B, 16 A, 2,5 carré"); every Dictate button
  can also be held while talking. Checks list what is missing first, the site log has hour chips,
  the home screen offers the survey to continue and a search, a new survey asks for the client,
  the screen stays on, and a high-contrast display for sunlight (Project tab). Larger targets
  throughout. Decision 0031.
- **Ordering from the pick list** (Pick list → Order from Cebeo…): the "to order" part becomes an
  electronic purchase order with your Cebeo customer number — a cXML order file to download for
  an EDI link, a Peppol (UBL) order once both Peppol ids are known, or an email to your branch
  with the order file and the reference;quantity list, delivered to the site or collected.
  Services of a bundle (inspection, removal) are no longer on the pick list. Decision 0030.
- **One page per client** (File → Share → Client page): one link for the client with the quotes
  sent for acceptance (newest first, with their state; *Read and accept* and back), the invoices
  (amount, how to pay, the PDF) and the homeowner page with its reminders. A quote or an invoice
  made later shows up on the same link. Decision 0029.
- **Quote bundles** (Diagram → Insert → Bundle with its quote…, or *Add a bundle* in the quote):
  EV charger installation, heat pump connection, bathroom renovation, board replacement, PV +
  battery. One step adds the circuits to the diagram (with a cable length, so their cable is
  priced) and the equipment, services, labour hours and inspection to the quote, at indicative
  prices the installer adjusts once and that are remembered. The lines can be taken back out of
  the quote. Decision 0028.
- **Live readings from a tester** (Measurements → Live tester…): connect over Bluetooth, a cable
  or a Bluetooth serial port (Chrome, Edge), choose the circuit or RCD being tested, and each
  reading the tester sends as text (Riso, Zs, RPE, tΔ, IΔ…) is recorded on it, optionally moving
  to the next. Lines not understood are listed, and what the tester sends can be saved to a file
  so a reader for that tester can be written: Metrel's and Fluke's own protocols are not
  published. Decision 0027.
- **Drawing on photos**: open a photo of a remark's fix to draw arrows and circles on it (red or
  yellow, take the last one back), with a finger or the mouse. The photo is kept as taken; the
  marks show on the thumbnail and are printed in the re-inspection pack, where marked photos are
  larger. Escape now closes only the window on top (a photo viewer in a dialog). Decision 0026.
- **Dictation on site**: a Dictate button in the phone survey (room list and room) and in the
  site log. "Cuisine, six prises, 20 A, deux points lumineux" becomes the room, its points and a
  20 A circuit; "deux heures en plus, prise du garage" becomes 2 h of extra work with its note,
  "trois prises" the quote's socket line. What was heard can be corrected before it is added, in
  one undo step. Through the speech server when signed in, else the browser's own recognition.
  French, Dutch, English and German. Decision 0025.
- **EV charger and heat pump checks**, in every rule pack: a charger or heat pump circuit keeps its
  breaker at 80 % at most (continuous load), their power must be given, and the heat pump's RCD is
  at least the type in its manual (new property), else type A. A charger's type A RCD now passes
  only when the charger's 6 mA DC detection is ticked (new property). The EV charger and heat pump
  insertions are sized for it: 40 A 10 mm² for 7.4 kW, 25 A for 3.5 kW. Decision 0024.
- **Ready for the inspection** (Inspection → Ready for the inspection?): what the approved body
  looks at, checked on the project before the visit — single-line diagram, position plan, title
  block, open findings, earth, insulation, continuity and RCD tests, blanking plates — plus the
  things only seen on site to tick (labels, diagrams at the board, bonding, covers), with a score,
  a link to fix each item and one PDF to hand over. Decision 0023.
- **Import from QElectroTech and ProfiCAD** (File → Import QElectroTech / ProfiCAD…): `.qet` and
  `.sxe` drawings open as new projects, symbols kept as drawn, the usual devices (breakers, RCDs,
  sockets, lights, appliances…) recognised as Tablo symbols with their ratings so the checks,
  lists and quote work; wires stay connected. Decision 0022.
- **French and Dutch on one document** (Project information → Second language on documents): title
  blocks, drawing set and handover pack, inspection packs, quotes, invoices and the job workbook
  print every text in both languages, for Brussels clients. Decision 0021.
- **Extras on the invoice**: the extras the client asked for, logged on site, become invoice lines
  (from the site log or the invoice editor) at the quote's prices; once issued they show as
  invoiced. Decision 0020.
- **Quoted versus actual**: keep a quote as the job's reference (Quote → Keep as the job's quote, or
  automatically when sent for acceptance); log hours and material on site (Reports → Quoted vs
  actual, and the Site log tab of the phone survey), extras the client asked for apart; compare per
  line at the quote's prices, with the biggest gaps first, and export to Excel. Format version 11.
  Decision 0020.
- **Wholesaler price history**: the nightly refresh writes only what changed, keeps the old price
  and the time of each change (24 months), flags references the wholesaler no longer lists
  (their last price is kept and flagged in the quote) and logs every import; a quote line shows
  when its price last changed; /admin lists the refreshes and changes. Decision 0019.
- **Reminders on the homeowner page**: when to press the RCD test button (every 1, 3 or 6 months,
  recorded on the phone) and when the next inspection is due; a calendar file, or email reminders
  with a confirmation link and a stop link in every email. Privacy policy updated. Decision 0018.
- **Existing paper diagram → diagram** (AI menu): photos or a scan of the old single-line diagram,
  up to four sheets; the AI rebuilds it keeping the circuit letters, flags what it read unsure, and
  offers the old part (before Oct. 1981) from its date; the photos stay with the new sheet.
  Decision 0018.
- **Automatic backup export** (File → Settings, off by default): a `.tablo` copy of the open
  project in a chosen folder (desktop: Documents/Tablo backups) every 30 minutes while it changes,
  or on "Back up now", keeping the last 10 copies of each project. Decision 0017.
- **Opt-in usage statistics** (File → Settings, off by default): counts of the menu commands used,
  per day, app, version and language — nothing about who or what — to /api/stats; an admin
  section. Privacy policy updated. Decision 0017.
- **Accessibility**: axe-core checks (WCAG 2.1 AA) on the main screens in the end-to-end tests;
  contrast of secondary text, tab lists, names of icon buttons and of the circuit table's fields,
  keyboard access to scrolling tables. Decision 0017.
- **German drawings**: German as a project's drawing language — title blocks, generated sheets,
  room names, lists, packs and labels in German; the example and templates too. New projects take
  the interface language. Decision 0017.
- **Solar PV and batteries** (Diagram → PV installation…): the inverter's own circuit and RCD on the
  board, the DC side on a new sheet (strings, DC isolators, DC surge protector, inverter, battery),
  six RGIE PV checks (R-PV-01…06, to confirm) and an A4 sheet of warning labels (Reports → PV
  installation labels). Decision 0017.
- **Link for the inspection body** (Share → Link for the inspection body): the drawings read-only,
  remarks pinned straight on them without an account; the installer takes them over as a report
  whose remarks show as pins on the drawings. Decision 0017; privacy policy updated.
- **What changed since the last inspection**: compare two revisions (or a revision and now) on the
  drawings, as a list per sheet with the values before and after, and as a PDF of the list and
  the changed sheets outlined; one click from an inspection; in the re-inspection pack. Decision 0017.
- **Online quote acceptance** (Quote → Send for online acceptance…): the quote behind a link; the
  client reads it without an account, signs and accepts, then sees the deposit with its SEPA QR
  code; the installer gets an email and sees the signature in the app. `/api/offers`, decision
  0016; privacy policy updated.
- **Room scan** (position plan → Scan the rooms (LiDAR)…, iPhone / iPad with LiDAR): Apple RoomPlan
  through a local Tauri plugin (Swift, to be tried on a device); the scan becomes the vector
  floor plan of the sheet — walls, doors with their swing, windows, furniture, room names — at
  true scale. RoomPlan JSON files from any app import through *Import a plan* too. Decision 0016.
- **Remediation quote** (Inspection → reports → Remediation quote…): each open remark of a report
  becomes quote lines — the usual fix guessed from its words (FR/NL/DE/EN), its material and
  hours, adjustable — priced from the quote's sources, to Excel or to an invoice. Decision 0016.
- **Test results from a tester** (Inspection → Test results → Import from a tester): a CSV or Excel
  export of Metrel, Fluke, Megger, Benning or Gossen software; columns found from their headers
  (FR/NL/EN/DE) and shown for correction, units read from header or cell, rows matched to circuit
  letters, RCD tags or descriptions; trip values go to the circuit's RCD. Decision 0015.
- **Niko in the catalogue**: sockets and switches as their articles (mechanism, central plate,
  cover plate; Original White), the Niko Home Control II controller (6 modules). The bill of
  materials lists each article. New symbols: home automation controller, bus push-button
  (KNX / Niko Home Control).
- **Breaker labels for a label printer** (Reports): one strip per rail on 9, 12, 18 or 24 mm tape
  (Brother P-touch, Dymo), each cell as wide as its device. The board layout and the labels share
  the rail arrangement (`boardRails`).
- **Energy** (Inspection → Energy): the Flemish capacity tariff before and after the project's
  chargers and heat pumps, with load management, at the 2026 rate of each Fluvius area; the grid
  operator of the address and a PDF with the data and documents its online form asks for.
- **Teamleader**: send a quote to the installer's Teamleader Focus account (client found or added,
  deal, quotation with its lines at their VAT rate). `TEAMLEADER_CLIENT_ID/SECRET`; see
  deploy/README.md "Teamleader".
- **Material pick list** (Reports): needed, in the van (stock kept on the device), to order; the
  order as Excel or a reference;quantity CSV for the wholesaler; "Take from the van".
- **Homeowner page** behind the board's QR code (`#/home/<token>`): which breaker for which rooms,
  under which RCD, what to do when an RCD trips, then the drawings. The handover pack's QR code
  opens it; the share dialog copies its link.
- **Real-time cursors** in shared projects: the others' pointers with their name, live
  (`POST /api/projects/:id/cursor`, never stored).
- **Privacy policy** (5 Nov 2026): Billit and Teamleader as services the user connects, cursors,
  the homeowner page, the van stock.

- **German interface** (East Belgium, decision 0014): the whole app in German, picked from the
  browser or the language menu, with AREI terminology; rule texts and findings in German too.
  Symbol names, room types, templates, survey presets, account and invoice emails and the client
  documents (invoice PDF and VAT mentions, quote, bill of materials, circuit list, pick list,
  price list, measurement table) are in German too. Drawings and the assistant stay in French,
  English or Dutch: for those, German uses French (`contentLocale` in @elec/i18n).
- **Privacy policy, support page and user guide in German** (`?lang=de`, docs/guide/de.md).
- **Client and site records** (File → Clients and sites): every project of this device and of the
  account's workspaces, grouped by client and installation address, with the last inspection and
  when the next is due (RGIE: 12 months after a non-conform report or its deadline, 25 years after a
  conform one for a dwelling, 5 years non-domestic). Overdue and due within six months at the top;
  export to a calendar (.ics, 30-day alarm). New project fields: installation type
  (domestic / non-domestic), client's email and phone. `GET /api/teams/:id/sites`.
- **Client sign-off** (Inspection → Client sign-off, and the survey's Checks tab): the client signs
  on the tablet with a finger, pen or mouse; name, time, revision and reservations are kept with the
  signature. The handover pack prints the latest handover sign-off on its cover, and can now be
  made without a cloud link (no QR code). **File format 10** (`signoffs`; older apps refuse it).
- **"Report a problem with this rule"** under each finding: the rule, the standard, a reason and a
  comment go to Tablo (signed in; not the project). `POST /api/rules/report`; the reports per rule
  are on /admin ("Rule reports"; `GET /api/admin/rules`). New table `rule_reports` (kept 24
  months, deleted with the account).
- **Privacy policy** (fr/nl/en, 4 Nov 2026): rule reports, client contact details and signatures in
  projects, the client list kept on the device. App Store / Play privacy notes updated.
- **R-BOARD-01, blanking plates** (every pack): asks to check on site (info), warns when recorded
  missing, quiet once marked fitted — one tap in the check panel, or per board in the site survey
  (kept when the diagrams are generated again).
- **R-CALC-06, phase balance** of three-phase boards from the stated loads, only when moving
  circuits would help (a single big load that cannot be split is not reported); one-click
  "Balance the phases" sets each breaker's new `phase` field. The multi-line generator and the check
  share the phase assignment (`boardPhases` in @elec/analysis).
- **R-SEL-01 / R-SEL-02, selectivity**: RCDs in series where the upstream one is not at least 3 times
  less sensitive; a circuit rated as high as the supply connection. RCDs get a "time-delayed (S)"
  field.
- **Position plan (RGIE POS-02/03)**: north arrow symbol at any angle (R-PLAN-02, one tap adds it);
  board location and main cable routes (R-PLAN-03, one tap draws draft routes from the board to the
  points, labelled with circuit and cable).

- **Bounces, spam reports and unconfirmed accounts**: a webhook for the mail provider
  (`POST /api/mail/events`, secret `MAIL_WEBHOOK_TOKEN`; Brevo's hard bounce, invalid email,
  blocked, complaint and unsubscribed events) puts addresses on a suppression list, and nothing
  is sent to them again — account emails and invoices alike (an invoice to one answers 422). An
  unconfirmed account whose address bounced is deleted at once; the others are deleted daily,
  48 hours after their last confirmation link. Invoice emails from accounts less than 7 days old
  are limited to 5 an hour and 10 a day. See `deploy/README.md` "Bounces, spam reports…".

- **Billit** (0013, step 7): an installer connects their own Billit account from the invoices
  (Billit's login page, OAuth; tokens kept on the server, refreshed as they run out) and hands
  issued invoices and credit notes on to Billit: same number, lines (each at its VAT rate),
  client, payment reference and Tablo's PDF, reverse charge as Billit's code 21, credit notes
  with the invoice they correct — optionally delivered over Peppol at once. The invoice records
  its Billit order (the only change an issued invoice accepts) and shows its status there.
  Off until Tablo's OAuth client is set in `tablo.env` (sandbox first); tested against a fake
  Billit built from Billit's public documentation — what it leaves open is to be checked in the
  sandbox (decision 0013, `deploy/README.md` "Billit").

- **Email an invoice to the client** (0013, step 6): "E-mail…" on an issued invoice, credit note
  or deposit invoice sends its PDF (and the Peppol file for a company client) through the
  server's SMTP relay (`POST /api/invoices/email`), from the platform's address under the
  installer's name ("Électricité Dupont via Tablo"), with replies going to the installer. The
  message is a fixed text in the client's language around an optional short note; only a PDF and
  an XML file are accepted, for signed-in accounts, 20 a hour. Shown when the server has email.

- **One invoice series per company, on the server** (0013, step 5): invoices, credit notes and
  deposit invoices of a workspace project take their number from the server when issued
  (`POST /api/teams/:id/invoice-numbers`, each number given once whoever invoices), so two people
  invoicing no longer break the continuous series Belgian VAT law asks for. The number field
  shows a preview and is read-only; offline, issuing waits for the connection instead of
  numbering on the device. The workspace owner can say where an existing numbering goes on (never
  back to a number already given). Projects outside a workspace keep the device's series.

- **Several VAT rates on one invoice** (0013, step 4): a line can have its own rate (6 %
  renovation work and a 21 % appliance on the same invoice). Totals, the PDF and the Peppol file
  give the base and the VAT of each rate (one `TaxSubtotal` per rate, each rounded on its own as
  EN 16931 wants); the 6 % legal mention appears as soon as one line is at 6 %. Reverse charge
  still covers the whole invoice. A deposit on a mixed invoice has one line per rate, and the
  final invoice deducts each at its rate. Mixed invoice, its credit note and a final invoice after
  a mixed deposit validated against the UBL schema and the EN 16931 + Peppol rules.

- **Deposit invoices** (0013, step 3): a new invoice can be turned into a deposit invoice for a
  share of its lines (30 % by default), at their VAT rate. The final invoice deducts the open
  deposit invoices with one line each (quantity −1 at the deposit's amount excl. VAT — Peppol
  allows negative quantities, not negative prices), so the VAT is charged once, and refers to
  them in the Peppol file (`BillingReference`). PDF titled "Facture d'acompte / Voorschotfactuur /
  Deposit invoice". An invoice with a negative total or a negative price cannot be issued (make a
  credit note). Deposit and final invoices validated against the UBL schema and the EN 16931 +
  Peppol rules.

- **Credit notes** (decision 0013, step 2): an issued invoice is corrected with a credit note,
  made from it (all its lines, or remove / lower the ones not credited), numbered in the same
  series. PDF titled "Note de crédit / Creditnota / Credit note" with the invoice it concerns and
  no payment block; Peppol BIS 3.0 `CreditNote` (type 381, `BillingReference` to the invoice),
  validated against the UBL 2.1 schema and the EN 16931 + Peppol rules. File format 9 (older
  apps refuse it rather than read a credit note as an invoice). The validated Peppol documents
  are now listed in `packages/export/src/peppolCases.ts`; `scripts/peppol-fixtures.ts` writes
  them for validation before the fixtures are updated.

- **40 synthetic assistant cases** (`syn-…` in scripts/eval-assist.cases.ts), before real users
  send feedback: 14 in Dutch and 11 in English (there were 6 and 7), the apartment and workshop
  templates, the shutter and impulse-relay templates (never tested before), a new RCD group, RCD
  type, cable type, heaters, multi-turn answers and corrections, units, capitals and emoji, a
  Dutch/French mix and a second injection. 122 cases; the ideal answers pass 122/122, and
  `scripts/eval-assist.wrong.json` holds a plausible wrong answer per new case, all rejected.
- Fix: a three-phase socket asked by the assistant (`iec.socket-3p`) was drawn as a single-phase
  one (found by syn-nl-workshop-3p-socket); the prompt now says how to ask for one.
- **R-CIR-08 verified** against the RGIE text: Livre 1, 5.2.1.2 bans conductors below 2.5 mm²
  except as listed in table 5.1, whose 1.5 mm² row is for circuits without a socket-outlet
  (consolidated text on safety-lex.be, updated 6 Oct 2025; ACA practical guide, March 2025,
  6.1). The "to verify" badge goes. Circuits marked "partie ancienne" (begun before 1 Oct 1981)
  may keep sockets down to 1 mm² (ACA guide 14.1). Not modelled: a single 2.5 A socket built
  into a luminaire (1.5 mm²) and a single socket inside a board (0.75 mm²).
- **The assistant's cable figures are the editor's**: before a reply is shown, the model's own
  "Iz … A" and max ratings ("max 20 A", "20 A admissible", "jusqu'à 40 A", "maximaal 20 A")
  next to a section are checked against the editor's tables (Iz from @elec/calc with the
  sentence's method and cable, else the named circuit's, else the project's; max rating per
  section from the rule pack) and replaced when wrong (`correctFigures`, packages/ai/src/
  figures.ts, called by `finishReply`). Replaying the runs of 28–29 Oct fixes 1–3 replies per run
  ("Iz ≈ 37 A" for 4 mm² → 42 A, "Iz 63 A" for 10 mm² → 75 A) and changes nothing in the 82 ideal
  answers. `eval:assist` lists the corrections per run; two new cases ask for an Iz and a max
  rating.
- **Feedback says what answered**: each 👍/👎 now stores the model actually loaded (vLLM: the
  path behind the served name "tablo", read by the model-server probe; Claude: the model id),
  the server's release (deploy id, built into the Docker image or read from the release folder)
  and the app's version and platform ("0.12.1 ios"). New columns `model`, `server_release`,
  `app` in `ai_feedback` (empty for older rows). `feedback-export.ts` adds them to the
  fixtures and prints 👍/👎 per model, release and app version, so a deploy can be compared
  with the one before; it still reads backups from before the change. Privacy policy updated
  (3 Nov 2026): the feedback row lists the app version and the model.
- **Share good answers, and consent to training**: after a 👍 the assistant offers "Share this
  answer as a good example?". Sharing (after a 👍 or with a 👎) now has two boxes, both unticked:
  share as a test case, and, only with it, "also use it to train Tablo's own AI model". The
  choice is stored per feedback (`ai_feedback.consent`: `test` or `test+train`); feedback
  shared before counts as `test` and is never trained on. `POST /api/ai/feedback/share` adds the
  shared answer to the user's own 👍 once. `feedback-export.ts --training` writes only
  `test+train` rows to `datasets/assist-training`. Privacy policy (fr/nl/en) and the App Store /
  Play privacy notes updated; see docs/decisions/0012-feedback-for-training.md.
- **Feedback report at /admin**: totals, 👍/👎 per week, per model · server release · app
  version, per language, and the latest feedback with comments and the shared conversations,
  never who sent them. Only for the accounts in `ADMIN_EMAILS` (`/etc/tablo/tablo.env`), signed in
  to the web app on the same site. `GET /api/admin/feedback?days=90`, `/api/admin/feedback/<id>`.
- **Model server documented**: `deploy/model-server/` has the `vllm-tablo` and `whisper-tablo`
  systemd units as running on the GPU server, the `/etc/vllm/tablo.env` example and how to set up
  another server. Serving several users at once (vLLM batch-invariant mode, `VLLM_MAX_NUM_SEQS`,
  then `AI_MAX_CONCURRENT`) is a documented opt-in, checked with `check-determinism.sh`; the
  defaults stay as before (2 sequences, one request at a time).
- **App Review fixes (0.12.0 was refused on 29 Oct 2026, guideline 2.1)**: the reviewer could not
  sign in because `review@tablo-app.be` has no inbox and its address was never confirmed.
  `services/api/src/review-account.ts` (on the server) creates or resets an account that is
  confirmed without the emailed link; `scripts/seed-review.ts` (from your computer) puts three
  English sample projects in it. See docs/app-store.md, "Reviewer account".
- **AI temporarily unavailable**: with a self-hosted model, the server probes the model server
  (and the Whisper server) every 30 s. While it does not answer, the AI routes answer 503
  "AI temporarily unavailable" at once instead of waiting 3 minutes, `/api/health` says
  `aiUp: false`, and the apps show "The AI features (beta) are temporarily unavailable… the rest
  of Tablo works as usual" instead of "AI error: 502 …". No network counts the same.
- The AI sign-in prompt no longer says "Unlock AI" (read as a paywall by App Review): "AI
  features (beta) with a free Tablo account".

- **Wholesaler prices on the server, refreshed nightly**: the server keeps the wholesalers' price
  lists (Cebeo, Rexel, any other) in its database; the `tablo-prices` timer refreshes them every
  night from `/etc/tablo/price-sources.json`: a price file at a link (with the customer's token or
  login), the newest file dropped in a folder, or a JSON API with paging. Files are read like an
  imported list, now preferring the manufacturer's reference to the wholesaler's article number;
  columns can be named. A refresh that brings back a web page, nothing, or less than half the
  prices keeps the previous ones. Each source says which accounts may see it (net prices are the
  customer's). `GET /api/prices/sources`, `POST /api/prices/lookup` for signed-in accounts.
  Setup: run `scripts/deploy.sh --setup` again to install the timer; see deploy/README.md.
- **Quote: preferred price source**: the installer picks their preferred source (their imported
  list, a wholesaler from the server, or Tablo's reference prices); a price missing there comes
  from the next source. Each line shows where its price comes from; the invoice uses the same
  order. Without connection the quote is priced from the other sources.

- **Belgian reference prices built in**: quotes are priced out of the box from a list of 167
  public Belgian prices excl. VAT (all 113 catalogue references, 21 cables per metre, complete
  points such as sockets, switches and light points, generic prices for devices without a
  reference, appliance connection, labour at 55 €/h). The installer's wholesaler list still wins;
  the reference list fills the gaps (marked * in the quote) and can be turned off. Source of truth:
  `datasets/prices-be/prices-be.csv` (Excel), with `npm run prices` to check it and rebuild the
  JSON, `--check` for CI. See `datasets/prices-be/README.md`.
- **Quote: download the prices in use as Excel**, edit, import again — the installer's way to
  keep their prices up to date. **Labour hours** field: the labour line is priced and goes on to
  the invoice.

- **New RGIE check R-CIR-08: socket circuits in 2.5 mm² at least** (1.5 mm² is for lighting
  without sockets; marked "to be confirmed" against the RGIE text). One-click fix "Cable 2,5 mm²
  (rewiring)" when the rating allows it; the assistant may rewire when fixing it, and its own
  proposals with sockets on 1.5 mm² are sent back.
- **The assistant writes the project's cable type** (or its standard's: XVB, R2V, YMvK) unless
  the user names one: no more R2V in an RGIE project.
- Evaluation: 80 cases (sockets asked on 1.5 mm²); the empty-project board checks the cable type.
- **"Ib > In" asks before rewiring**: fixing R-CALC-01 by raising a rating or a cable before the
  user confirmed the power is sent back to the model, and the editor asks itself if it happens
  again ("is the power entered right, and do all loads run at once?").
- **Position plans always say they are a draft**: when the model leaves it out, the editor adds
  that the positions are a draft to move to their real place (the evaluation does the same).
  Live on the 23:00 deploy: 76/79, 79/79 with these two.
- **Pasted lists are new circuits**: each line of a pasted or dictated list becomes its own new
  circuit, even one like an existing circuit (the reply names the one it resembles). An answer
  that splits or extends existing circuits instead is sent back, and if the revised answer still
  does, the editor proposes the list as typed. Prompt (server): the same rule, and "chambre 2"
  is a room's name, not a count.
- **Position plan with no named room**: when neither the circuits' labels nor the user name a room
  (a hob or a dishwasher is not enough), the assistant asks which rooms there are; a drafted plan
  is sent back, and the editor asks itself if the model drafts one again. Prompt updated too.
- Evaluation: a plain request for the missing information ("Dites-moi quelles pièces…") counts as
  asking. Live (server prompt not yet deployed, new client checks): 79/79.
- **Assistant guards after the live run of the new prompt** (73/79 → 77/79 on the same answers):
  a circuit the conversation never names is not moved, changed or split ("garage 3 prises…"
  no longer moves circuit C); "pourquoi … ?" gets an explanation and an offer, not an edit;
  "6 prises et 8 points lumineux" spread over 14 one-point circuits is sent back; a drafted plan
  that leaves out a circuit whose label names a room ("Salle de bain") is sent back; sockets
  are never added to the circuit of a fixed appliance (R-CIR-03); and a split of a circuit that
  already feeds only that appliance says so instead of "cannot split".
- **One-click fixes in the checks**, done by the editor without the assistant: move a wet
  circuit under the only 30 mA RCD (R-RCD-02), make a type AC RCD type A (R-RCD-03), set the
  main RCD to 300 mA (R-RCD-01), lower a rating to what the cable allows (R-CIR-02), take the
  smallest section that brings the voltage drop within its limit (R-CALC-03, marked rewiring).
- **The assistant's reply appears as it is written** (streamed: `stream: true` on
  `/api/ai/assist`, NDJSON lines; older clients get plain JSON).
- **Faster answers**: the rules of the standard and the output schema now come before the
  project in the prompt (the same for every request of that standard), so the model server
  reuses them; the client sends the standard instead of the rules.
- **"Oui" to the assistant's question** counts with that question: a rewiring or a rating it
  offered is no longer removed as "not asked".
- **Circuits added to an empty diagram** become a board with a 300 mA main RCD (and 30 mA for
  the wet ones) instead of hanging from nothing. Prompt: a water heater or a washing machine
  names no room on the position plan.
- Privacy page: the AI models run on a server Tablo operates; no third-party AI provider
  (Anthropic removed). Play Store data-safety note updated.
- Evaluation: four follow-up cases ("oui", "ja, doe maar", "non") — 79 in all. End-to-end
  test of the check panel's buttons (`e2e/checks.spec.ts`).
- **Checks: info findings keep their buttons** (lengths to measure, a point outside any room,
  tests to do): "Estimate from the plan", "Draw a room around it" and "Enter test results" were
  missing. An unconnected point also offers "Connect to circuit…".
- **Assistant replies in Dutch to Dutch requests**: the context now ends with the reply language
  ("Ik stel voor…"), next to the conversation (5 Dutch requests tried live: all in Dutch).
- **"C10" is curve C, 10 A**: the prompt says so, and that a lower rating the cable allows is
  applied, not refused.
- Proposals show the editor's own ΔU and Iz before and after a circuit change ("ΔU 3,6 → 2,1 %"),
  instead of the model's estimate; an unchanged installation method is no longer listed.
- **Assistant fixes from the live run.** A quoted finding ("Ib 26,1 A > In 20 A") is no longer
  read as a request for 1 A (the retry told the model to set the circuit to 1 A). An earth
  resistance the user measured above the limit no longer sends the answer back to the model,
  and a "set the earth electrode" with no value after the board drew it is no longer an error.
  New check: an answer adding more sockets or lights than the request counts ("6 prises et 8
  points lumineux" read as 14 circuits) is sent back once.
- Evaluation: "ré câblage" and "au plus … art. 86" count as saying it; "earth-add-ask" also
  passes when the reply says where to enter the value.
- **"Fix with the assistant" knows the finding.** The request carries the rule and what it points
  at; the guards then allow the change the fix needs on those circuits only (a bigger section for
  a voltage drop, a rating and section for Ib > In or Iz), shown as "rewiring" in the proposal.
- **New assistant actions.** `update_rcd` (sensitivity, type, rating: R-RCD-01, R-RCD-03);
  `add_rcd_group` can move existing circuits under the new RCD (R-RCD-04, R-RCD-05), keeping
  their letters and plan points; `split_circuit` moves points to a new circuit and renames them
  on the plan (R-CIR-01, R-CIR-03, optionally under 30 mA); `earth_sockets` (R-CIR-05); the
  installation method and the breaking capacity in `update_circuit`. Prompt: fix the named
  finding only, cheapest change first, ask about an overstated power (R-CALC-01), explain failed
  measurements and what to check.
- **One-click buttons in the checks.** Number circuits (R-CIR-07, R-DOC-01), Number terminals
  (R-CTL-03), Switch the sheet to A3 when everything fits (R-DOC-04), Replace with earthed
  sockets (R-CIR-05), Rename a contact or coil to the near tag (R-CTL-01/02), Connect a point to
  a circuit / Delete a stray element (R-TOPO-01/02), Draw a room around a point (R-PLAN-01), Mark
  a circuit as spare (R-CIR-06; spare circuits need no points or length).
- **Information only the user has, easier to enter.** Lengths estimated from an imported floor
  plan with the board on it, marked "≈" until a length is typed (R-CALC-00); "Read from a photo"
  for a device's markings or a cable's (R-DEV-01, R-CIR-04; new `/api/ai/part`); "Measure again"
  on a failed test keeps the failed value on record and shows it under the new one (R-TEST-…).
- Evaluation: ten cases for fixing findings (75 in all).
- **Earth electrode (R-EARTH-01).**
  - The finding has an "Add the earth electrode" button: it draws the electrode beside the
    supply and opens its properties. Once drawn, it opens the test results for the value.
  - The assistant draws it and sets its measured resistance (`set_earth_electrode`), keeping
    only a value the user gave; without one it asks for the measurement, and above the limit it
    says the electrode must be improved and measured again. The model sees the electrode, its
    value and the limit.
  - Boards drawn by the assistant on an empty diagram, the board photo import and the sketch
    import include the electrode where the standard requires one (always for the RGIE; in TT
    for NF C 15-100 and NEN 1010), with the value when the sketch gives one. Drawing a board
    around an electrode already there keeps it and its value.
  - Test results has an earth resistance card with its verdict; the survey's earth field and
    the card keep the survey board and the diagram's electrode in step. The measurement table
    (CSV and PDF) starts with the earth electrode.
  - The fix text says where to find the symbol and where to enter the value, and what to do
    when it is too high.
- **Checks: "Fix with the assistant" only where the assistant can fix it.** Findings that need
  information only the user has, or drawing work, get a button to the place where it is done
  instead: an incomplete title block opens Project information on the first missing field; test
  results open the measurements; missing cables and lengths open the circuit table; an unknown
  protection value, breaking capacity or earth resistance opens the element's properties; an
  out-of-date sheet is updated; survey diagrams are generated; a sheet that overflows opens its
  settings; room, wiring and control-circuit findings are shown on the drawing. "No position
  plan" also offers "Create an empty position plan".
- **The assistant drafts the position plan (R-DOC-03).** With no plan, it adds one with a box per
  room holding its points, codes as in the diagram — only rooms that the user or a circuit label
  names (a cooker or dishwasher counts as the kitchen); the other points are put aside at the
  bottom of the sheet, and with no named room it asks which rooms there are. When a plan exists,
  it adds the missing points next to their circuit, or aside on an imported floor plan. Either
  way the reply says the positions are a draft to move. The model sees each circuit's point codes,
  and is told how to make a plan by hand. The R-DOC-03 fix text now says to add a "Position plan"
  sheet first when there is none.
- **Assistant answers in the user's language.** When the reply is in another language than the
  request (Qwen on vLLM answered some Dutch requests in French), the model is asked once more to
  write it in the user's language, keeping the same actions.
- **Assistant keeps only the values the user gave.** A power or a cable length the user did not
  state is dropped from a proposal (the model filled in guesses such as a 12 kW oven, which then
  raised false Ib > In warnings), and so is a rating change nobody asked for ("mets le circuit D
  en 3G10" no longer turns D into 40 A); the model is told and asked again. Prompt: never invent
  powers or lengths; reply in the user's language; a dedicated appliance circuit takes no other
  points; an appliance without a stated power gets the usual rating as a default to check.
- **`AI_THINKING=off`** asks Qwen3-style models not to reason before answering (faster).
- Evaluation: a reply in French to a Dutch or English request now fails.
- **👍/👎 on the assistant's answers.** 👍 sends only the rating. 👎 asks what went wrong and, only
  if the user ticks "share" for that answer, sends the conversation, the context the model saw, its
  proposal and the project without owner, addresses, author, company, title, survey notes, photos,
  revisions, measurements, inspection reports or invoices (`redactProject`). Stored in the new
  `ai_feedback` table with the account (deleted with it), at most 12 months (`POST /api/ai/feedback`,
  signed in). `scripts/feedback-export.ts` turns shared 👎 into fixtures in
  `datasets/assist-feedback`; once someone writes a fixture's `expect`, `npm run eval:assist` runs it
  as a case. Privacy page updated (27 Oct 2026); store privacy answers in docs/play-store.md and
  docs/app-store.md.
- **The assistant sees more of the project.** Per circuit: the rooms of its points on the position
  plan, the connected load, cable length and method, design current Ib (and whether it comes from
  the loads), cable capacity Iz, voltage drop ΔU and maximum protected length; and the findings of
  the check panel with their why and fix in the user's language. It can explain a finding ("why is
  circuit C flagged?"), size a circuit from a stated power (the power goes on the point, the length
  on the cable, so Ib and ΔU are checked) and set a circuit's length. Six new eval cases (55).
- **Findings in the interface language.** The check panel (message, why, fix) and the circuit table
  followed the project's language; they now follow the language chosen in the app, as do "Fix with
  the assistant" requests and the assistant's proposal lines and notes. English labels use ": "
  rather than " : ".
- **Assistant conversation is per project.** Starting or opening another project used to keep the
  previous project's conversation: it was sent to the model with the new project's context, and its
  old proposals (ops on the other project) could still be applied. The panel now starts empty for
  each project, and a "Fix with the assistant" request only goes to the project it came from.
- **Assistant draws the main switch on an empty diagram.** `set_main_switch` with an RCD group in
  the same answer heads the new board (supply → meter → main switch → main RCD); alone, it is drawn
  after the supply and meter, and a later RCD group redraws the board around it (same tag, same
  rating). A diagram with circuits but no main switch still says to add it by hand.
- **Assistant asks instead of guessing what to add.** When the request names neither points nor a
  count ("fais la cuisine") and the answer adds sockets or lights anyway, the editor sends it back
  once; if it still guesses, nothing is proposed and the assistant asks how many sockets and lights
  and which appliances. Prompt: defaults are for ratings, curves and cables, never for what to add.
- New eval case `gap-board-with-main-switch` (49 cases).
- **Assistant: delete, move and trim circuits, change the main switch.** New actions
  `delete_circuit` (only circuits the request names — by letter or by what they feed — so "empty the
  project" deletes nothing), `move_circuit` (under another RCD, by tag or sensitivity, keeping its
  letter, tags, points and cable), `remove_points` and `set_main_switch`. On the diagram the other
  columns close up and buses are shortened, never cut; the circuit's points leave the position plan
  too (`deleteCircuitOps`, `moveCircuitOps`, `setPointsOps` in the editor). The context sent to the
  model lists the RCDs and the main switch. The demo parser knows the four edits.
- **Apply only part of a proposal**: each line has a checkbox; the rest is recomputed and checked again.
- **"Fix with the assistant"** on a finding in the check panel: the assistant gets the finding as a
  request and proposes a fix.
- **Assistant preview**: hover a proposal to see it on the diagram before applying it (Preview button
  on touch screens).
  Points a proposal keeps on a circuit show as changed, not added; lines left out of a partial
  apply stay struck through after applying; proposal and "Fix" buttons look like buttons.
- **Assistant: new circuits always get a protective conductor.** A proposed XVB 2G… cable becomes 3G
  unless the user typed 2G (the model sometimes counted only the live conductors).

- **AI answers are reproducible.** The model server batched concurrent requests, which changed
  answers to identical questions even at temperature 0 (3 questions sent one at a time: identical
  answers; sent 5 at a time: 2 to 4 different answers each). The server now sends one request at a
  time to a self-hosted model (`AI_MAX_CONCURRENT`, default 1) with a fixed seed; see
  deploy/README.md, "Same question, same answer", for vLLM's batch-invariant mode.
- **New rule R-RCD-05: EV charger on its own 30 mA RCD** (type B, or type A with 6 mA DC
  detection; RGIE chapter 7.22). The assistant now gives a charger its own RCD group. The EV
  charger template no longer fails its own check (7.36 kW on 32 A).
- **New rule R-DEV-01: protection value unknown.** A rating, sensitivity or RCD type that a photo
  or sketch did not show stays empty instead of silently taking the symbol's default (16 A, curve C,
  30 mA, type A), which could hide a real problem; the rule asks for it. An empty sensitivity never
  counts as 30 mA.
- **Board photo import**: a rail without its own RCD is fed from the main RCD (no longer from the
  previous rail's 30 mA group); RCBOs go in the main group; a one-module breaker keeps 2 poles
  (1P+N). Clearer instructions to the model: unreadable markings stay empty, screw-in fuses are
  fuses, CT/jour-nuit devices are contactors, labels come from the label strip.
- **Sketch → diagram**: the model knows the usual abbreviations (PC, LL, SL, LV, CE…), reports the
  rewritten value of a correction, and the cable designation only (not "cuivre").
- **Assistant**: a "Général" circuit standing in for the main switch is dropped (and the model is
  told why).
- **`npm run eval:vision`**: 7 board photos and 5 sketches, drawn from specs with exact ground
  truth (`scripts/eval-vision/`), scored on what the model reads and on the diagram the app builds.

- **Sign-in and account, redesigned** (layouts approved on the design canvas, page "Compte").
  Sign in / create an account: a graphite brand panel (icon, what an account gives, data hosted in
  Europe) beside the form, with underlined tabs, "forgot password" on the password label, a
  show-password button and errors in a red box; on narrow screens (≤ 720 px) a centred card with
  the icon on top and a "create an account" button instead of tabs. Forgot password, check your
  inbox, new password and account activation use the same frame. Signed in, the account button
  opens an **account menu**: who is signed in, the open online project, the workspace (switch with
  one click), new workspace, online projects, members, team templates, sign out, delete account.
  The **account dialog** has the workspaces in a left rail (profile, sign out and delete account at
  the bottom) and the workspace on the right: projects with search, date and author columns and
  the open project tagged, members, team templates. Both close with ×; FR, NL, EN; light and dark.
  `CloudDialogs.tsx` (`AccountButton`), `e2e/cloud/account-menu.spec.ts`.
- **Right sidebar in sections** (`Sidebar.tsx`): **Selection** (properties of what is selected),
  **AI assistant** and **Sheet** (name, kind, paper, project information, plan background), each
  opening and closing from its header. The button at its top folds it to a 44 px rail of icons
  (with the number of selected items on the Selection icon); clicking an icon shows that section
  beside the rail, a click on the sheet puts it away. Folded state and open sections are kept
  between sessions. Double-clicking a device opens the Selection section.
- **AI assistant in the sidebar** instead of a dialog: AI → Assistant opens its section and puts
  the cursor in the message box; the conversation is kept while you draw. Signed out, the section
  explains it and offers to sign in. Narrow layout: message box full width, buttons below.
- **Tutorial**: a step on the AI assistant (19 steps); the workspace step shows the sidebar and
  folds it; the ← → keys move through the parts, then to the previous or next step; the best
  practice shows only in the summary at the end of a step.
- **Guided tutorial** (File → Guided tutorial, and a button on the welcome dialog): 18 steps in
  six parts — start a project, draw by hand, the circuit table, the check, more diagrams, save and
  hand over. Each step dims the screen around what it is about, explains it with a best-practice
  tip, and plays a demo with an animated cursor that uses the real menus, buttons and editor
  (typing the project information, placing and wiring symbols, adding circuits, generating the
  multi-line diagram). Each step is cut into parts — one paragraph and its bit of demo — shown one
  at a time: the ‹ › arrows (and dots) play the previous or next part, back restores the project
  as it was before it. After the last part every paragraph is listed; hover highlights one and a
  click plays its part again. Next applies the parts not watched at once; Show again, Back (to the
  previous step) and Skip demo. Works in a new project; FR, NL, EN; light and dark. `Tour.tsx`, `tourSteps.ts`,
  `e2e/tour.spec.ts`.
- **Privacy page** (fr, nl, en): mentions dictation — voice recordings of up to 60 s,
  transcribed on Tablo's own speech recognition server, not sent to Anthropic, then deleted; the
  microphone is used only while dictating. Android added to the platforms.
- **Email confirmation at sign-up** (servers that send email): a new account gets a link by email
  (Brevo or another SMTP relay, in the account's language) and can sign in once it is opened; the
  link signs in on the device that opens it. The app shows "check your inbox" with "send the link
  again"; signing in before confirming comes back to it. Links work once, for 48 hours; at most
  three emails an hour per address. A password reset link also confirms the address. An
  unconfirmed address is given up to a new sign-up once its link has expired, and unconfirmed
  accounts cannot be added to a workspace. Existing accounts count as confirmed; servers without
  email sign up at once as before. New routes `/api/auth/confirm` and `/api/auth/resend`;
  database version 4.
- **After the job** — new **Inspection** menu (Contrôle / Keuring); project format 8 (older files
  open as before). See `docs/decisions/0011-measurements-inspections-invoices.md`.
  - **Test results**: insulation (with test voltage), protective-conductor continuity and fault
    loop (TN) per circuit; trip time, trip current and test button per RCD. Each value is checked
    as it is typed (rules R-TEST-00…04 in every rule pack, limits to confirm with an inspector:
    `docs/requirements/measurements.md`), the table goes into the handover pack, CSV export.
    Measurements refer to circuit letters and RCD tags, so they can be entered in the survey
    before the diagrams are generated.
  - **Inspection reports**: photos or PDF of the approved body's report read by the AI
    (`/api/ai/inspection`; sample report in demo mode), reviewed, then kept with the project. Each
    remark is a task (circuit or point, what was done, photos, fixed on), also in the survey's
    Checks tab. **Re-inspection pack** PDF: remarks and what was done, test results, drawings.
  - **Photos on points and devices**: on any device of the drawing (right panel) and on each
    survey point. Survey point photos do not make the generated diagrams out of date.
  - **Invoices** from the quote or from scratch: seller details and number series kept on the
    device, VAT 21 % / 6 % / reverse charge with their legal mention, Belgian structured
    communication. Issued invoices are kept in the project and download as a PDF with a SEPA QR
    code, and as a **Peppol BIS Billing 3.0 (UBL)** file for Belgian B2B e-invoicing. Sending
    through a Peppol access point is not built yet.
- Feature ideas from the code review: `docs/roadmap-ideas.md`.
- **Rule packs for France and the Netherlands**: File → Project information → Standard (also in
  the survey) checks the project against the RGIE/AREI (Belgium, the default), **NF C 15-100**
  (France, 2024 revision) or **NEN 1010** (Netherlands). France: 30 mA on every circuit, two RCDs
  with one type A, 8 circuits per RCD, type A for hob and washing machine, sockets per section
  (8 / 12), 8 lighting points, rating per section, dedicated circuits, 2P+E sockets, two lighting
  circuits, minimum sockets per room, earth electrode (TT, 100 Ω). Netherlands: 30 mA for sockets
  and lighting, 4 groups per RCD, no single RCD for the whole installation, RCD type for
  electronic loads, dedicated groups, earthed sockets, earth electrode in TT. The panel and status
  bar name the standard; the position plan is required in Belgium only. Country rules are all
  marked "to confirm" (sources in `docs/requirements/nfc15100.md` and `nen1010.md`). Format
  version 7 (older files open as RGIE). See `docs/decisions/0010-rule-packs.md`.
- AI board photo and sketch: images are reduced to 2000 px (JPEG) before upload. A 12 Mpx phone
  photo is now 4× fewer pixels for the model (much faster on a self-hosted vision model, no more
  timeouts) and a lighter upload from the site; markings stay readable.
- **The last project opens again**: coming back to the app (a closed tab, a reload, the desktop
  app restarted) reopens the project that was open, on any sheet, with its unsaved changes still
  marked unsaved, its file name (and, where the browser allows, the file to save back to), or as
  the cloud or on-device project it was. A project still open in another tab is not opened twice:
  the new tab starts empty. The banner then offers the unsaved copies of the other projects.
- **Autosave per project, linked to the account**: every open project with unsaved changes is
  copied on the device (one copy per project, not just the last one) and, when signed in, to the
  account (at most every 15 s while editing, and when leaving the app). After a crash or a closed
  tab, the banner offers every copy, from this device or from another device signed in to the same
  account; pick one to recover, or delete it. A copy goes once its project is saved. Server: new
  `autosaves` table and `/api/autosaves` routes (20 kept per user).
- Fix: the **+** button of the sheet tabs did nothing visible: its menu opened inside the tab bar
  and was cut off. Menus are now drawn over the page, and open upward when there is no room below.
- **Dictation in the assistant**: a microphone button records your request (up to 60 s); it is
  transcribed by a Whisper model on your own server and lands in the message box, to check before
  sending. Shown when the server has `AI_STT_URL` set; French, Dutch and English. The iOS and macOS
  apps ask for the microphone with an explanation. See `deploy/README.md`.
- Server: AI settings are checked at startup (a quote left in the env file, a URL without `/v1`);
  a wrong one is logged and leaves the AI off instead of failing on the first request.
- **Self-hosted AI model**: the server can use your own model on vLLM, llama.cpp or any
  OpenAI-compatible server instead of Claude (`AI_BASE_URL`, `AI_MODEL`, `AI_API_KEY`), on another
  machine. Same features and review steps; replies are held to the same schemas (constrained
  decoding, validation, one retry). Connection check: `npm run ai:check`. See `deploy/README.md`.
- **Privacy policy and support pages** at tablo-app.be/privacy and /support (fr, nl, en), linked
  from File → About Tablo and from the account form. The publisher's details are set once in
  `apps/web/public/legal/legal.js`.
- Fix: opening another page of the site no longer replaced the installed app's offline copy.
- Server (Docker): nightly database backups (14 kept) and rotated logs; run the setup again to
  install them.
- **iOS app ready to build** (`docs/mobile.md`): files leave through the share sheet and open
  from the Files picker, camera and photo permissions declared, editor clear of the notch, no
  desktop updater on mobile. The Xcode project is created on a Mac with `npx tauri ios init`.
- **New address: https://tablo-app.be** (the desktop app connects there too). `www.tablo-app.be`
  and the earlier `tablo.pinchs.be` redirect to it; see `deploy/README.md` to move the server.
- **Password reset by email**: "Forgot your password?" on the sign-in form sends a single-use
  link valid for one hour; setting the new password signs the account out on every other device
  and sends a notice. Emails in French, Dutch and English. Sent through any SMTP relay (Brevo,
  Scaleway, Mailjet…) set in `/etc/tablo/tablo.env`, with a built-in client that requires TLS;
  checked at startup, plus a test command (`services/api/src/mail-test.ts`). See `deploy/README.md`.
- Deploy: uploads are made readable on the server (folders private on the Mac made the server
  fail with "Cannot find module"), and each release has its own Docker image so a rollback runs
  the previous version.

## 0.12.0 — Dutch, DXF plans, quotes (Phase 7, first part)

- **Nederlands**: the whole app in Dutch (interface, AREI rules, templates, site survey,
  reports, PDF title blocks, AI summaries), with Flemish terminology. The drawing language is a
  project setting, separate from the interface language. Dutch user guide in `docs/guide/nl.md`.
- **DXF floor plans**: import the architect's `.dxf` (R12 to R2018) as the position plan
  background: unit read from the file, scale proposed, layers to keep or leave out, stray
  entities ignored. Placed at true scale with no calibration, drawn as vectors on screen and in
  PDF/SVG. DWG files are recognised with instructions to save them as DXF.
- **Quote and bill of materials** (File menu): devices, cables by length with waste, labour;
  wholesaler price list (CSV or Excel, FR/NL/EN headers) kept on the device; VAT 21 % or 6 %,
  discount; Excel file with live formulas plus a CSV.
- Fix: the English wet-room rule message no longer contains a French reason.


- **New logo** (palette Signal): the socket-face icon (a Belgian socket with its earth pin) and a
  custom wordmark whose "o" is the socket. Source files and usage rules in `docs/brand/`.
- New favicon and in-app logo that follow the light/dark setting; web app icons
  (`node scripts/icons.ts`) and desktop, Android and iOS icons (`npm run icons -w @elec/desktop`,
  from `apps/desktop/app-icon.json`) regenerated; browser theme colour is now graphite.
- **Interface in the brand colours** (palette Signal): graphite top bar in both modes, hi-vis
  yellow for the active tool, main actions, current sheet tab, focus and selection; RGIE status
  colours (conforme, à vérifier, non conforme) everywhere. Fonts bundled for offline use: Geist
  (interface), Geist Mono (values, references, section labels), Barlow Condensed (titles, touch
  buttons). The drawing sheet is now white paper in dark mode too, with a yellow selection halo.

## 0.11.0 — Site survey on phones and tablets (Phase 6)

- **Survey mode** for phones and tablets: rooms (type, floor, photos), points per room in one tap
  with quantities, circuits picked or created on the spot with usual values (30 mA RCD for wet
  rooms and washing machines), boards with main switch, RCDs, circuits and measured earth
  resistance.
- Board photo read by the AI fills in the board's circuits; those already recorded keep their
  points.
- On-site checks: what is missing, and the full RGIE rules run on a preview of the diagrams.
- **Generate diagrams**: single-line diagram per board and position plan per floor, tagged alike
  (A1, A2…), regenerated in place when the survey changes (rule R-SRV-01 flags it).
- **Installable web app** (iPhone, iPad, Android, computers) that works fully offline: the whole
  app is cached on installation; projects and photos are kept on the device; cloud projects open
  from their device copy with no network and sync when the connection is back.
- Fixes: clearing a field now survives sync; file names from titles with "/" are valid.

## 0.10.0 — Tablo online (Phase 5)

- The app is now **Tablo** (tablo.pinchs.be); files are `.tablo` (`.elec` still opens).
- Accounts (email + password), personal and team workspaces with owner/editor/viewer roles.
- Cloud projects with live sync between users and devices: server-ordered transactions with
  client rebase, presence, offline queue, plan files in the cloud.
- Read-only share links (live or frozen at a revision) with a viewer; handover pack PDF with QR
  code.
- Team library: symbols, macros and project templates.
- Server on SQLite with nightly backups; deployment to tablo.pinchs.be (nginx, HTTPS, systemd or
  Docker) with `scripts/deploy.sh` and a GitHub Actions workflow.

## 0.9.0 — free beta (Phase 4)

- Calculations: design current, current-carrying capacity (IEC 60364-5-52, methods A1/B1/C),
  voltage drop, maximum protected length, breaking capacity against the Icc at the origin.
- Manufacturer catalogue (starter set, with sources): Hager, Schneider Electric, ABB, Legrand;
  references in the inspector, BOM and board layout.
- Board layout (DIN rails, modules, spare space).
- Three-phase multi-line diagrams; boards continued over several sheets (off-page connectors).
- Revisions with title-block index, revision table and visual diff; "partie ancienne" marking and
  derogations.
- Symbol editor, project symbols, macros, symbol/macro libraries.
- DXF export.
- Welcome screen, About (beta notice, updates), user guide FR/EN.
- Release workflow (signing and auto-update ready for keys), Linux packages, offline web app,
  API container.

## Phase 3

Multi-line and control schematics, templates, AI assistant and sketch import (demo mode).

## Phase 2

Circuits from the wiring, RGIE checker, position plans, reports, AI capture (demo mode).

## Phase 1

Core editor on desktop and web.
