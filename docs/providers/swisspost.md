# Swiss Post — `porto_data/providers/swisspost/`

Reference for **reconciling JSON with official letter tariffs** (not a legal tariff publication). Verify on [post.ch](https://www.post.ch) and brochure PDFs before production changes.

---

## Verification status

| Field | Value |
|-------|--------|
| Last checked (UTC) | 2026-12-25 |
| Confidence | **verified** — A/B domestic standard + large letters, international document ladder, thickness surcharge |
| Baseline | A/B letter prices **unchanged 2026-01-01** per Swiss Post press release. JSON `effective_from`: **2026-01-01**. |
| 2027-01-01 | Checked 2026-12-25. Official amendment. A-Post standard 1–50 g is 140. B-Post standard 1–50 g is 110. Domestic midi `a_post_midibrief` / `b_post_midibrief` is 170 / 135. Large letters are 275 / 225. International Großbrief goes to 1000 g. International maxi letter ends. Thickness surcharge `zuschlag_dicke` ends. A Mail Plus is 390, then 410. |

---

## Files in this provider (and shared deps)

| Path | `file_type` | Role |
|------|-------------|------|
| `products.json` | `products` | **Explicit A vs B** domestic + international document products |
| `prices/products.json` | `product_prices` | Base postage (CHF → **rappen** in JSON) |
| `prices/services.json` | `service_prices` | Surcharges (thickness, A Mail Plus) |
| `services.json` | `services` | Service ids referenced by rules and prices |
| `features.json` | `features` | Features |
| `marks.json` | `marks` | Mark profiles |
| `weights.json` | `weights` | Tiers for standard / gross / maxi ladders |
| `zones.json` | `zones` | `domestic`, `zone_1_eu`, `world` |
| **`rules.json`** | **`provider_rules`** | Thickness band → `zuschlag_dicke` |
| `graph.json` | `graph` | Edges, units (CHF cents/rappen), `services` |

**Loaded with the bundle:** `policy/jurisdictions.json`, `policy/markets.json`, `policy/restrictions.json`, `formats/envelopes.json`, `formats/layouts.json` — see `graph.json` `dependencies`.

**Swiss-only:** `rules.json` is not used for Deutsche Post / La Poste in this bundle.

---

## Known pitfalls

- **A Mail vs B Mail:** separate product ids (`a_post_*` vs `b_post_*`); weight alone does not pick between them.
- **Thickness surcharge:** domestic letters **>2 cm and ≤5 cm** → **+2,00 CHF** via `rules.json` + `zuschlag_dicke` (200 rappen).
- **Midi letters:** from 2027-01-01, `a_post_midibrief` / `b_post_midibrief` cover 51–500 g.
- **International flat zones:** `zone_1_eu` and `world` share amounts where post.ch table is destination-independent.

---

## Pricing & geography rules (how we model)

- **Domestic:** A vs B × standard vs gross (large) format products.
- **International documents:** standard / gross / maxi ladders from [international letters](https://www.post.ch/en/sending-letters/international-letters).
- **`rules.json`:** thickness (20, 50] mm → attach **`zuschlag_dicke`**.

## Service support (proof/signature/AR)

- **Proof of mailing:** Registered flow (not in minimal JSON).
- **Recipient signature:** Registered requires signature when modeled.
- **Return receipt:** deferred until registered products added.

---

## Official sources (checklist)

| Date (UTC) | Source | Use |
|------------|--------|-----|
| 2026-06-21 | [DigitalStamp](https://www.post.ch/en/sending-letters/franking-mail/franking/online-stamp-digitalstamp) | Domestic A/B standard + large |
| 2026-06-21 | [Domestic letters](https://www.post.ch/en/sending-letters/domestic-letters) | Midi tiers, thickness footnote |
| 2026-06-21 | [International letters](https://www.post.ch/en/sending-letters/international-letters) | CHF document letter tables |
| 2026-06-21 | [Press release Offer 2026](https://www.post.ch/en/about-us/media/press-releases/2025/swiss-post-is-adjusting-prices-and-collection-times-in-selected-cases) | A/B letters unchanged Jan 2026 |
| — | [Versenden International (PDF)](https://www.post.ch/-/media/portal-opp/pm/dokumente/versenden-international-broschuere.pdf) | Dimensions, footnotes |

---

## Official snapshots (CHF — post.ch)

**2026 domestic (DigitalStamp — standard / large, 1–100 g / 1–1000 g)**

| Class | Standard 1–100 g | Large 1–1000 g |
|-------|-----------------:|---------------:|
| **A Mail** | 1,20 | 2,50 |
| **B Mail** | 1,00 | 2,00 |

**2027 domestic**

| Class | Standard 1–50 g | Midi 51–500 g | Large 1–1000 g |
|-------|----------------:|--------------:|---------------:|
| **A Mail** | 1,40 | 1,70 | 2,75 |
| **B Mail** | 1,10 | 1,35 | 2,25 |

**Thickness:** >2 cm up to 5 cm → **+2,00 CHF** surcharge through 2026-12-31. The surcharge ends on 2027-01-01.

**International — documents**

| Ladder | Weight steps (summary) | CHF |
|--------|-------------------------|-----|
| Standard | 20 / 50 / 100 g | 1,90 / 3,10 / 4,30 |
| Gross 2026 | 100 / 250 / 500 g | Zone 1 **4,30 / 7,50 / 12,00** · Zone 2 **6,00 / 9,50 / 16,00** |
| Gross 2027 | 100 / 250 / 500 / 1000 g | Zone 1 **4,50 / 8,00 / 12,50 / 19,00** · Zone 2 **6,20 / 10,00 / 16,50 / 28,00** |
| Maxi | 500 / 1000 / 2000 g | 13,00 / 19,00 / 26,00 through 2026-12-31 |

---

## In-repo alignment (`effective_from`: `2026-01-01`, amounts in **rappen**)

| Domestic `product_id` | Standard | Midi | Gross |
|-----------------------|----------:|-----:|------:|
| `a_post_standardbrief`, `a_post_midibrief`, `a_post_grossbrief` | A **120**, then **140** from 2027-01-01 on W0020–W0050 | A **170** from 2027-01-01 | A **250**, then **275** from 2027-01-01 |
| `b_post_standardbrief`, `b_post_midibrief`, `b_post_grossbrief` | B **100**, then **110** from 2027-01-01 on W0020–W0050 | B **135** from 2027-01-01 | B **200**, then **225** from 2027-01-01 |

| International `product_id` | Standard | Gross | Maxi |
|-----------------------------|----------|-------|------|
| `international_standardbrief` | W0020 **190→200**, W0050 **310→320**, W0100 **430→450** | — | — |
| `international_grossbrief` | — | W0020–W0100 **430→450**, W0250 **750→800**, W0500 **1200→1250**, W1000 **1900** from 2027-01-01 | — |
| `international_maxibrief` | — | — | W0500 **1300**, W1000 **1900**, W2000 **2600** until 2027-01-01 |

World zone uses the Zone 2 amounts: standard **250→260 / 420→430 / 550→570**, large **600→620 / 950→1000 / 1600→1650 / 2800**.

**`service_prices`:** `zuschlag_dicke` **200** until 2027-01-01. `a_mail_plus` **390**, then **410** from 2027-01-01.

**Zones:** `zone_1_eu` and `world` — same amounts per row where table is flat.

**Rules:** `domestic_letter_thickness` → thickness (20, 50] mm → `zuschlag_dicke` until 2027-01-01. The service row ends on that date.

---

## Out of scope

- **Registered** product flow
- International small goods, Pro Juventute
- Volume letter replacement for the discontinued thickness surcharge

---

## Reconcile

Latest post.ch / PDF → diff `prices/*.json`, `rules.json`, `graph.json` → update status date → `make validate` → `make metadata`.
