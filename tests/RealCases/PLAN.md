# Tablo — product plan

*v0.2, 18 Oct 2026. Updated with the decisions below. The previous version is kept as `PLAN.v0.1.md`.*

---

## 0. Decisions so far

- **Name: Tablo** (18 Oct 2026). Hosted at tablo-app.be (tablo.pinchs.be until 19 Oct 2026, now redirected).

| Topic | Decision |
|---|---|
| Target market | **Belgium (RGIE/AREI)** first |
| Users | **Residential and tertiary installers** first |
| Diagram types in v1 | Single-line + position plan **and** multi-line wiring + control schematics |
| Platforms at launch | **Linux + macOS + Windows + Web**, all four at once |
| Business model | To be decided (see §7: AI usage costs push towards subscription or credits) |
| Team / timeline | Claude executes each phase; no deadline; quality over speed |
| Stack | TypeScript + Tauri 2 + Rust (approved) |
| Interoperability | PDF/image backgrounds at first; DWG/DXF **import** later |
| AI | **Core differentiator from the start** |
| Mobile survey mode | After the web version |
| Languages at launch | **FR + EN** (NL planned next, see §7) |
| Access to users | Yes: electricians and inspectors available for interviews and beta |

---

## 1. Vision

A fast, modern, affordable diagramming tool for **installing electricians**. It covers single-line diagrams, position plans, multi-line wiring and control schematics, and distribution-board layouts. It understands the electrical meaning of what is drawn, so it can **check, calculate and document** the installation. An **AI assistant** captures existing installations and drafts diagrams, which removes the most tedious part of the job.

Positioning: the high-end CAD suites (EPLAN, AutoCAD Electrical, Zuken E3, SEE Electrical) are powerful, expensive and slow to learn, and built for panel builders. The free tools (QElectroTech, ProfiCAD) are basic. Many electricians still use paper or Excel. Our target is **the electrician on a job site, from survey to inspection.**

Beachhead market: Belgium. Every installation sold or renovated needs a single-line diagram (*schéma unifilaire / eendraadschema*) and a position plan (*plan de position / situatieschema*) that pass inspection by an approved body.

---

## 2. Market scan: what the leaders do

| Software | Target | Strengths | Weaknesses for electricians |
|---|---|---|---|
| **EPLAN Electric P8** | Panel builders, engineering offices | Database-driven, global cross-references, terminal/cable/PLC reports, ERC, huge parts catalogs | Very expensive, heavy configuration, steep learning curve |
| **AutoCAD Electrical** | Engineering offices | DWG-native, auto wire numbers and tags, BOM, terminal plans | Depends on attribute discipline, Windows only, subscription |
| **SEE Electrical (IGE+XAO / Schneider)** | Electricians to engineering offices | Strong in FR/BE, modular editions, building module | Dated UI, Windows only, costly modules |
| **Zuken E3.series** | Industrial, harnesses | Connectivity-driven, panel and harness design | Overkill and expensive for installers |
| **SolidWorks Electrical** | Machine builders | 2D/3D link, collaborative database | Requires the SolidWorks ecosystem |
| **WSCAD** | SMEs, panel builders | Good catalog, building module | Windows only, mid-high price |
| **ProfiCAD** | Small electricians | Light, cheap, IEC/ANSI symbols, wire numbering | Basic automation and checks, Windows only |
| **QElectroTech** | Free/open-source users | IEC symbols, cross-references, folios, PDF/SVG | Dated UX, little rule checking, no calculations |
| **Caneco BT / Elec Calc** | Engineering offices | Cable sizing, voltage drop, short-circuit, selectivity | Calculation tools, not drawing tools |
| **Manufacturer configurators** | Installers | Free board configurators | Locked to one brand, no real diagrams |
| **Paper / Excel / Visio** | Many residential electricians | Free, familiar | No checks, slow, error-prone |

### Baseline features to match (table stakes)
- IEC 60617 symbol library, plus Belgian single-line variants and a custom symbol editor
- Multi-sheet projects (folios), title blocks, page templates, revisions
- Smart wires: ports, wire numbering, potentials, cross-references between sheets (coil ↔ contacts)
- Device tagging (Q1, K2, X1...) and properties (rating, curve, section, length)
- Reports: BOM, cable list, terminal plan, circuit list, labels
- Exports: vector PDF, SVG, PNG, DXF; printing to scale (A4/A3)
- Parts catalog with manufacturer references
- Undo/redo, snapping, alignment, copy/paste, macros (reusable groups)

---

## 3. Differentiators (problems the leaders don't solve)

1. **Single-line diagram ↔ position plan, always in sync.** One model drives both views; cross-reference codes (e.g. *B3*) are automatic.
2. **Single-line → multi-line generation.** Draw the circuit once; the multi-line wiring view is derived and kept consistent.
3. **Pre-inspection compliance checker (RGIE/AREI).** Socket counts, cable vs protection, RCD types and ratings, header data, untagged circuits, "partie ancienne", mandatory items (doorbell, ventilation, PV, EV charger).
4. **Built-in calculations.** Cable section vs breaker vs length, voltage drop, simple Icc, checked as you draw.
5. **AI assistant (core, from the start):**
   - Board photo → draft circuit list (breakers, ratings, RCDs, labels)
   - Floor-plan photo or PDF → cleaned, scaled background with rooms detected
   - Voice or text → circuits ("kitchen, circuit C, 6 sockets 2.5 mm², 20 A")
   - Hand sketch → clean diagram
   - Explains each non-conformity and proposes the fix
   - Chat that edits the project ("add an EV charger circuit with a type-A 30 mA RCD")
6. **Floor plan import and scaling** in two clicks.
7. **Board layout generated from the diagram**, multi-brand catalog, printable breaker labels.
8. **Quote and BOM bridge** to supplier prices and invoicing tools.
9. **Living documentation**: QR code on the board linking to the current diagram; one-click handover pack.
10. **Revision diff**: "what changed since the last inspection".
11. **Modern UX, every platform, fair price**: Linux/macOS/Windows/Web from day one.
12. **Open, documented file format.**

---

## 4. Architecture

```
┌───────────────────────── apps ─────────────────────────┐
│  desktop (Tauri 2: Linux/macOS/Windows)   web (browser)  │
└──────────────┬──────────────────────────────┬──────────┘
               │ platform adapter (files, AI, auth, print)
┌──────────────▼──────────────────────────────▼──────────┐
│ ui (React panels, i18n FR/EN)  │  canvas renderer (WebGL) │
├────────────────────────────────┴────────────────────────┤
│ editor core: commands, undo/redo, selection, tools       │
├──────────────────────────────────────────────────────────┤
│ domain model: devices, ports, wires, circuits, rooms,    │
│ sheets, views (single-line / multi-line / plan / board)  │
├──────────────┬───────────────┬──────────────┬───────────┤
│ rules (RGIE) │ calculations  │ symbol lib   │ exporters │
└──────────────┴───────────────┴──────────────┴───────────┘
              ▲ AI produces *commands*, never raw edits
┌─────────────┴────────────────────────────────────────────┐
│ backend (thin): accounts, licences, AI proxy, later sync  │
└──────────────────────────────────────────────────────────┘
```

Key choices:
- **Monorepo** (pnpm workspaces): `packages/domain`, `packages/editor`, `packages/renderer`, `packages/rules`, `packages/symbols`, `packages/export`, `packages/ai`, `apps/desktop`, `apps/web`, `services/api`.
- **One front-end, two shells.** A platform adapter hides the differences: native file system and printing on desktop; File System Access API, IndexedDB and a service worker (offline) on the web.
- **Domain model in pure TypeScript**, no UI dependencies, heavily unit-tested. Every change goes through a **command**; that gives undo/redo, AI edits, and later CRDT sync, all from one mechanism.
- **AI writes commands, not files.** The assistant proposes a batch of commands that the user previews (ghosted on the canvas) and accepts or rejects. Nothing AI-generated is applied without review.
- **AI calls go through our backend** (API keys never shipped in the client). Vision and LLM provider: Claude API, behind an internal interface so it can be swapped. GDPR: EU hosting, no training on customer data, photos deleted after processing unless the user keeps them.
- **File format:** `.elec` = zip of JSON + assets, versioned with migrations, documented.
- **Rendering:** WebGL (PixiJS or custom) for the canvas; SVG-based symbol definitions with port metadata.
- **Exports:** vector PDF, SVG, PNG first; DXF export in phase 4; DWG/DXF import later.
- **CI from day one:** builds and tests for Linux, macOS, Windows and web on every commit; visual regression tests on exports.

---

## 5. Build plan in phases

No deadline: each phase ends when its exit criteria are met. I'll execute each phase and review results with you at every exit gate.

### Phase 0: Foundations (start here)
- Monorepo, tooling, lint/format/test, CI building all four targets.
- Tauri 2 shell + web shell running the same "hello canvas" app.
- Renderer spike: 5,000+ objects at 60 fps, pan/zoom, hit-testing.
- Domain model v0 and command system (with undo/redo) + `.elec` format v1.
- i18n framework with FR + EN.
- **AI spike:** board-photo → circuit list on 20–30 real board photos; measure accuracy.
- RGIE/AREI requirements checklist (symbols, header data, per-circuit data, mandatory rules).
- *Your part:* gather real diagrams, board photos and inspection reports from your electricians/inspectors; 5–10 short interviews.
- **Exit:** the empty app runs on all four platforms; spikes prove performance and AI feasibility; requirements documented.
- **Status (18 Oct 2026):** done, except the AI accuracy run, which waits for real board photos and an API key.

### Phase 1: Core editor (all platforms)
- Canvas: grid, snapping, select, move/rotate/mirror, copy/paste, zoom to fit.
- Symbol library v1: ~200 IEC 60617 symbols covering residential single-line, multi-line and basic control (contactors, relays, push-buttons, timers, lights).
- Smart wires attached to ports, auto tags, property panel.
- Multi-sheet projects, title block with RGIE header fields.
- Open/save/autosave/crash recovery (desktop + web).
- Export PDF/SVG/PNG, print to scale.
- **Exit:** an electrician can draw a complete single-line diagram and a simple control schematic, and print them, on any of the four platforms.
- **Status (18 Oct 2026):** done on web and Linux desktop (verified by an end-to-end browser test and a desktop build); macOS/Windows builds wait for CI. 84 symbols instead of ~200: variants (pole count, socket count, IP rating…) are properties rather than separate symbols, and the remaining symbols come from electrician feedback.

### Phase 2: Residential intelligence + AI capture v1
- Circuit model (circuits, protections, RCDs, cables, loads) with table view ↔ single-line view.
- Position plan: PDF/image background, scale calibration, rooms, symbols bound to circuits, automatic cross-reference codes.
- RGIE rule checker v1 (top 20 non-conformities) with AI explanations.
- **AI:** board-photo → circuit list; voice/text → circuits; floor-plan photo → scaled background. All results go through preview-and-accept.
- Reports: circuit list, BOM, breaker labels.
- Thin backend: accounts, AI proxy, usage metering.
- **Exit:** an inspection-ready diagram + plan in under an hour, starting from a board photo. **Private beta with your electricians.**
- **Status (18 Oct 2026):** built and tested, except real AI: the board-photo and text capture run on a stand-in (demo mode) until the accuracy test on real photos is done. Accounts are postponed until the business model is decided; the AI server has rate limiting and usage logs instead. The "under an hour" target needs timing with real electricians.

### Phase 3: Multi-line and control schematics
- Single-line → multi-line generation, kept in sync.
- Control schematics: coil ↔ contact cross-references, wire numbering, potentials, terminal strips and terminal plans.
- Templates: house, apartment, garage, EV charger, PV, heat pump, shutters/lighting control.
- **AI:** hand sketch → schematic; chat that edits the project.
- **Exit:** beta users produce wiring and control drawings for real jobs.
- **Status (18 Oct 2026):** built and tested (unit and end-to-end), with the AI on a stand-in again: the assistant understands a fixed set of requests in demo mode, and the sketch reader returns a sample until the API key is set. The multi-line generator covers single-phase residential boards; three-phase boards and continuation sheets for boards wider than A3 (about 8 circuits) are for Phase 4. The exit criterion needs the beta electricians.

### Phase 4: Pro features and v1.0 launch
- Calculations: voltage drop, cable/protection coordination, simple Icc.
- Board layout (DIN rails, modules), multi-brand catalog v1 (Hager, Schneider, ABB, Legrand).
- Custom symbol editor, macros, revisions with visual diff, "partie ancienne" handling.
- DXF export; licensing and billing; auto-update; code signing (Apple notarisation, Windows), Linux packages (AppImage/deb/rpm/Flatpak); web hosting.
- Onboarding, docs and video tutorials in FR + EN.
- **Exit:** paid v1.0 on Linux, macOS, Windows and Web.
- **Status (18 Oct 2026):** built and tested as **0.9.0, free beta** (no licensing or billing until the business model is decided). Done: calculations; catalogue starter set (113 references with sources, to be checked by electricians); board layout; symbol editor, macros; revisions with visual diff; "partie ancienne"; DXF export; three-phase multi-line and continuation sheets (Phase 3 leftovers); release workflow with signing and auto-update ready for keys, Linux packages, offline web app, API container; welcome screen, user guide FR/EN, tutorial scripts. Waiting on you: GitHub repository, Apple/Windows signing accounts, updater key, hosting choice, and recording the videos with real use.

### Phase 5: Cloud and collaboration
- Cloud sync (CRDT over the command system), sharing, read-only links, QR-code handover pack.
- Team workspaces, company symbol/template libraries.
- **Exit:** start on one device, continue on another; share with clients and inspectors.
- **Status (18 Oct 2026):** built and tested. Accounts (email + password), workspaces with owner/editor/viewer roles, cloud projects with live sync between users and devices (server-ordered transactions with client rebase, presence, offline queue), plan files in the cloud, read-only links (live or at a revision) with a viewer, handover pack with QR code, team library (symbols, macros, templates). Deployment to tablo-app.be prepared and tested against nginx; it runs from your computer (`scripts/deploy.sh --setup`, then `scripts/deploy.sh`) because this workspace cannot open SSH connections. Password reset by email added on 19 Oct 2026 (SMTP relay, see `deploy/README.md`). Not yet: real-time cursors.

### Phase 6: Mobile survey mode
- Tablet/phone app (Tauri mobile or PWA): rooms, circuits, board photos with AI capture, fully offline, syncs to the project.
- **Status (18 Oct 2026):** built and tested as **0.11.0**, as an installable web app (native apps later, see `docs/mobile.md`). Survey mode on phone and tablet: rooms, points, circuits, boards and photos stored in the project and synced; board photo read by the AI (demo mode until the API key is set); on-site checks including the RGIE rules on a preview of the diagrams; generation of the single-line diagram and one position plan per floor, regenerated in place when the survey changes. Works fully offline (whole app cached on install, projects and photos on the device, cloud projects opened from their copy and synced when back online). Exit criterion: a real survey by the beta electricians, on their phones, once tablo-app.be is live.

### Phase 7: Ecosystem and expansion
- Dutch (NL) localisation; DWG/DXF import; quote/BOM integrations; public API and plug-ins.
- Rule packs: NF C 15-100 (France), NEN 1010 (Netherlands), others.
- **Status (19 Oct 2026):** first part built and tested as **0.12.0**: Dutch everywhere (interface, AREI rules, templates, survey, reports, AI summaries) with a drawing language separate from the interface language; DXF floor plans imported at true scale as vectors (layers, units, scale; DWG recognised and explained, see `docs/decisions/0009-dutch-dxf-quotes.md`); quote and bill of materials to Excel with formulas, priced from the wholesaler's CSV/Excel price list. Deferred: public API and plug-ins.
- **Status (23 Oct 2026):** NF C 15-100 (France) and NEN 1010 (Netherlands) rule packs built and tested: the standard is a project setting, the shared rules are reused and the country rules are marked "to confirm" until checked against the standards' texts and with local installers (see `docs/decisions/0010-rule-packs.md`).

### Cross-cutting
Tests on the domain model and rules, visual regression tests on exports, opt-in telemetry, beta feedback loop, accessibility, security reviews of the backend.

---

## 6. Name ideas (to check for trademarks and domains)

Unifil · Wattline · Schemo · Fuseline · Sparkplan · Tablo · Voltrace · Ohmap · Kringo · Neutra

---

## 7. Remaining open points

1. **Dutch.** Done in 0.12.0. Have a Flemish electrician read the terminology before the public beta.
2. **Business model.** AI features have a per-use cost, which suits a subscription with included AI credits, or a cheap base plan plus AI add-on. A free tier without AI could compete with QElectroTech/ProfiCAD.
3. **Name.** Pick one (or a shortlist) so trademark and domain checks can start before the public beta.
4. **Open source?** Open file format is decided; open-sourcing the core is a separate choice.
5. **AI data.** Do your beta electricians agree to share board photos and diagrams for testing the AI (anonymised, EU-hosted)?
