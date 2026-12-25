# Deutsche Post — `porto_data/providers/deutschepost/`

Reference for **reconciling JSON with official letter/postcard tariffs** (not a legal tariff publication). Verify on [deutschepost.de](https://www.deutschepost.de) and current **Preisblätter** before production changes.

---

## Verification status

| Field | Value |
|-------|--------|
| Last checked (UTC) | 2026-12-25 |
| Confidence | **verified** — domestic + international letter ladder + Einschreiben surcharges |
| Tariff period | 2026 rows run from **2026-01-01** until **2027-01-01**. |
| 2027-01-01 | Checked 2026-12-25. Bundesnetzagentur provisionally approved the 2027 prices on 2026-12-18. Domestic Standardbrief 115, Kompaktbrief 125, Großbrief 235, Maxibrief 500. International Standardbrief 145, Kompaktbrief 210, Midibrief 380, Großbrief 680. International Maxibrief ends. National Einschreiben stays unchanged. International Einschreiben is 395. The approval is provisional until the spring 2027 decision. |

---

## Files in this provider (and shared deps)

| Path | `file_type` | Role |
|------|-------------|------|
| `products.json` | `products` | Product ids, zones, weights, envelope refs, services |
| `prices/products.json` | `product_prices` | Base postage grid (product × zone × weight tier) |
| `prices/services.json` | `service_prices` | Surcharges (Einschreiben, etc.) |
| `services.json` | `services` | Service definitions |
| `features.json` | `features` | Feature ids used by services |
| `marks.json` | `marks` | Mark/label profiles and optional checkout calibrations |
| `execution.json` | `execution` | Execution manifest (`internetmarke`, billing/execution capability tokens) |
| `weights.json` | `weights` | Weight tier ids (`W0020` …) |
| `zones.json` | `zones` | Domestic / EU / Europe / world buckets |
| `graph.json` | `graph` | Edges, units (EUR cents), `services` |

**Loaded with the bundle:** `policy/jurisdictions.json`, `policy/markets.json`, `policy/restrictions.json`, `formats/envelopes.json`, `formats/layouts.json` — see `graph.json` `dependencies`.

---

## Known pitfalls

- **International single price:** consumer pages use **“Alle Länder – ein Preis – weltweit”** — `zone_1_eu`, `zone_2_europe`, and `world` must share the **same** cent amounts per product/tier (do not invent regional splits).
- **Add-ons vs products:** Einschreiben variants are **surcharges** in `prices/services.json`, not separate products.
- **VAT-free letters:** Deutsche Post letter prices are **umsatzsteuerfrei** on official pages — amounts map 1:1 to euro cents.
- **Maxibrief Plus (5,10 € domestic):** separate format — **not** in `products.json`.

---

## Pricing & geography rules (how we model)

- **Domestic:** prices by **format + weight** (no domestic “zone”).
- **International:** flat worldwide ladder per format/weight (see pitfalls).
- **Add-ons:** Einschreiben etc. in `prices/services.json`.

## Service support (proof/signature/AR)

- **Proof of mailing:** Internetmarke + Einschreiben → **Einlieferungsbeleg** once scanned.
- **Recipient signature:** `einschreiben` requires signature; `einschreiben_einwurf` does not (mailbox + tracking).
- **Return receipt:** `einschreiben_rueckschein` in `service_prices.json`.

---

## Official sources (checklist)

| Date (UTC) | Source | Use |
|------------|--------|-----|
| 2026-06-21 | [Briefe in Deutschland](https://www.deutschepost.de/de/b/briefe-in-deutschland.html) | Domestic ladder 2026 |
| 2026-06-21 | [Brief International](https://www.deutschepost.de/de/b/briefe-ins-ausland/brief-postkarte-international.html) | Worldwide single-price ladder |
| 2026-06-21 | [Internetmarke](https://www.deutschepost.de/de/i/internetmarke-porto-drucken.html) | Product scope |
| — | PDF Gesamtpreisliste (`dp-leistungen-und-preise-*.pdf` on site) | Authoritative PDF, effective dates |

---

## Official snapshots (€ — from deutschepost.de)

**2026 domestic:** Standard / Postkarte **0,95** · Kompakt **1,10** · Groß **1,80** · Maxi **2,90**.

**2026 international (worldwide):** Standard / Postkarte **1,25** · Kompakt **1,80** · Groß **3,30** · Maxi **6,50** · heavy Maxi (1,001–2,000 g) **17,00**.

**2027 domestic:** Standard **1,15** · Kompakt **1,25** · Groß **2,35** · Maxi **5,00**.

**2027 international:** Standard **1,45** · Kompakt **2,10** · Midi **3,80** · Groß **6,80**. International Maxibrief ends.

**Einschreiben (add to base):** Einwurf **+2,35** · standard **+2,65** domestic / **+3,70** international through 2026-12-31, then **+3,95** from 2027-01-01 · Rückschein **+4,85**.

---

## In-repo alignment (`effective_from`: `2026-01-01`, amounts in **cents**)

| `product_id` | Domestic | International (`zone_1_eu`, `zone_2_europe`, `world`) | Notes |
|--------------|---------:|--------------------------------------------------------:|-------|
| `standardbrief` | 95, then 115 from 2027-01-01 | 125, then 145 from 2027-01-01 | W0020 |
| `kompaktbrief` | 110, then 125 from 2027-01-01 | 180, then 210 from 2027-01-01 | W0050 |
| `grossbrief` | 180, then 235 from 2027-01-01 | 330, then 680 from 2027-01-01 | W0500, and W1000 from 2027-01-01 |
| `midibrief` | — | 380 from 2027-01-01 | International only, W0500 |
| `maxibrief` | 290, then 500 from 2027-01-01 | 650 until 2027-01-01 | W1000; domestic W2000 from 2027-01-01 |
| `maxibrief_ausland` | — | 1700 until 2027-01-01 | Abroad only, W2000 (1001–2000 g) |

**`service_prices` (cents):** `einschreiben` 265 domestic / 370 international (`zone_1_eu`, `zone_2_europe`, `world`) · `einschreiben_einwurf` 235 · `einschreiben_rueckschein` 485 · `zusatzversicherung` 250.

**Graph:** weight tiers in official ladder must appear in **`edges`**; prices via `dependencies` + `prices/products.json` / `prices/services.json`. Product and mark edges stay undated. Internetmarke codes follow PPL 6.1 from 2027-01-01: Midibrief International `10051` / Einschreiben `11056`; Großbrief International `10071` / `11076`. Those two codes belonged to Großbrief and Maxibrief International in 2026, so the international wire rows are dated. Domestic codes stay `1` / `11` / `21` / `31`.

---

## Mark profiles & Internetmarke calibrations

Cross-provider resolution rules: [marks.md](../marks.md). Public clearance matrix: [clearance/README.md](../clearance/README.md).

### Zone × service → profile

| Zone | Selected services | Profile id |
|------|-------------------|------------|
| `domestic` | none | `domestic` |
| `world` | none | `international` |
| `domestic` | `einschreiben` | `registered` |
| `world` | `einschreiben` | `registered_international` |

Mapped in `graph.json` → `edges.marks`; catalog sizes in `marks.json` → `profiles[]`.

### Envelope franking placement

[clearance/README.md](../clearance/README.md)

| Field | Catalog | Confidence |
|-------|---------|------------|
| `placement` | **74×40** TR flush (`x = face−74`, `y: 0`) on DL/C6/C5/C4/B4 | **verified** — Frankiervermerk-Merkblatt / automation PDF |
| `size` | 37×20 · 62×20 · 62×33 | **measured** — IM calibrations (reg-intl cal **32.5** vs profile **33**) |
| `clearance` | omit | IM FAQ has no mm; Frankierwelle **5 mm** “sollte” is **not** IM clearance |

Zone = reserved area, not free drag, not flush-to-edge mandate. Composition inset stays in Licko (fit-check per profile).

### Internetmarke checkout calibrations

`marks.json` → `calibrations[]` at checkout **DPI300** (measured from live Internetmarke output):

| `calibrations[].mark_profile` (wire layout token) | Asset | Size (mm) | Size (px) |
|---------------------------------------------------|-------|-----------|-----------|
| `FRANKING_ZONE` | Marke only (per Porto `profiles[].id` in `by_mark_profile`) | 37×20 · 62×20 · 62×32.5 | 437×236 · 732×236 · 732×384 |
| `ADDRESS_ZONE` | Full label (all Porto profiles) | **85×43** | **1004×508** |

`profiles[].id` / `by_mark_profile` keys are Porto **mark profiles** (`domestic`, …). `calibrations[].mark_profile` is the wire checkout layout token (Internetmarke `voucherLayout`: `FRANKING_ZONE` / `ADDRESS_ZONE`). `profiles[].size` is nominal marke footprint (mm). Wire layout tokens stay **internal** — not public SDK vocabulary.

### Addresses vs mark profile (CIS R-202802)

Address requirements follow the **selected mark/output profile**, not services such as `einschreiben` / `registered`:

| Output | SDK rule |
|--------|----------|
| Stamp / `FRANKING_ZONE` | No `ADDRESS_*` in `requires`. Einschreiben is encoded in the franking graphic. |
| Label / `ADDRESS_ZONE` | Profile may set `ADDRESS_*` in `requires`; SDK refuses empty address-zone labels when required. |

CIS ticket **R-202802**: addresses on Internetmarke are descriptive; consumers may purchase a stamp now and compose Licko address labels later (Sperrflächen). Deutsche Post / Portokasse backends delete address data after about **10 days** — Licko must **persist purchased marks** at buy time. Grouping which letters share one checkout is a **Licko** concern; the SDK executes the given list in order.

---

## Out of scope

- `postkarte` as separate product (same € as Standardbrief — not in `products.json`)
- **Maxibrief Plus** (5,10 €, 2 kg domestic)
- **Warensendung** and other non-letter Internetmarke products

---

## Reconcile

Latest Preisblätter / deutschepost.de → diff `prices/*.json`, `graph.json` → update this doc’s status date → `make validate` → `make metadata`.
