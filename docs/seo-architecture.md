# SEO architecture

Static GitHub Pages site. No framework change.

This note is internal. It is not linked from the public pages and it is not in the sitemap. Pages listed as future are not published and must not be added to the sitemap until each claim on them passes `docs/seo-fact-registry.md`.

GitHub Pages for this repository is a legacy Jekyll build from the repository root (`build_type: legacy`, source path `/`, no `.nojekyll`). Jekyll publishes ordinary folders. `robots.txt` `Disallow` does not remove a file from that output. `_config.yml` excludes `docs/` and `scripts/`. In Jekyll 3, `exclude` replaces the default list, so those defaults are repeated in the file.

## Published pages

| URL | Role |
|---|---|
| `/` | Homepage and the Hod Hasharon page. Title, H1 and canonical are protected by the validator. |
| `/services/washing-machines/`, `/services/dryers/`, `/services/dishwashers/`, `/services/ovens/` | One page per appliance: symptoms, safe checks, error codes, FAQ. |
| `/areas/kfar-saba/` | All appliances in Kfar Saba. Subject: what is urgent and what can wait. |
| `/areas/raanana/` | Subject: preparing for the visit. |
| `/areas/herzliya/` | Subject: repair or replace. |
| `/areas/ramat-hasharon/` | Subject: built-in appliances. |
| `/areas/kfar-saba/washing-machines/` | Washing machines in Kfar Saba only. Search Console showed this as the top query (143 impressions, position 11.5, three months to 22 December 2026). Child of `/areas/kfar-saba/`, which links here for washers so the two do not compete. |
| `/areas/hod-hasharon/washing-machines/` | Washing machines in Hod Hasharon. Subject: first steps in a flood, a real local case and what to ask a technician. The homepage stays the general Hod Hasharon page. |
| `/areas/raanana/washing-machines/` | Washing machines in Raanana. Subject: noise, vibration and a machine that moves. |
| `/areas/herzliya/washing-machines/` | Washing machines in Herzliya. Subject: laundry not clean, no heating, smell. |
| `/areas/ramat-hasharon/washing-machines/` | Washing machines in Ramat Hasharon. Subject: does not turn on, trips the breaker. |

The three pages above were added on 25 December 2026. A manual Google check that day found the site on page one for washing-machine searches in Hod Hasharon and Kfar Saba, which have such a page, and not for Raanana, Herzliya or Ramat Hasharon, which did not. Compare in Search Console after about four weeks.
| `/accessibility.html` | Accessibility statement. |

Each city page has its own subject because no city-specific facts are confirmed. Real jobs, photos or customer quotes per city would strengthen them.

## Future URLs — do not create until the registry allows the claims

```text
/about-avi-zidki/
/areas/drom-hasharon/
/brands/...
/guides/
/en/
/en/hod-hasharon/washing-machine-repair/
```

`/areas/drom-hasharon/` is the first regional hub to consider later. Individual moshav pages wait for confirmed coverage, unique copy, and search evidence.

English pages wait until English service is confirmed by the owner. When they exist they need their own canonical URL and reciprocal `hreflang` for `he-IL`, `en-IL`, and optionally `x-default`.

## Page pattern

Each new indexable page includes:

- `lang="he"` and `dir="rtl"`
- one H1
- a unique title and meta description
- a self-canonical on `https://avisherut.info/.../`
- Open Graph title, description, and URL
- visible breadcrumbs and `BreadcrumbList`
- `HomeAndConstructionBusiness` (a `LocalBusiness` subtype) only with verified fields (no address, rating, or geo; hours are confirmed and appear on the homepage node)
- phone `tel:+972522230741` and WhatsApp `https://wa.me/972522230741`
- crawlable `<a href>` links
- the shared header, footer hub, accessibility toolbar and mobile call bar. There is no build step, so a change to one must be copied to every page; the validator fails if the footers differ
- root-absolute asset paths (`/assets/...`, `/favicon.ico`)

Breadcrumbs may link only to URLs that exist. There is no `/services/` or `/areas/` hub yet, so those crumbs are not used.

City pages must not be produced by swapping the city name. `scripts/validate-seo.py` compares the `main` text of every pair of service and city pages and fails when the distinctive wording is too similar.

## Analytics

No measurement ID is present in the repository or on the current homepage. Do not add a fake ID.

When the owner supplies a GA4 measurement ID, add one tag, not a second, and send:

| Event | When | Parameters |
|---|---|---|
| `click_call` | click on `tel:` | `page_path`, `city`, `service`, `language` |
| `click_whatsapp` | click on `wa.me` | same |
| `lead_form_submit` | homepage form opens WhatsApp | same |

Until then, do not put analytics code in production HTML.

## Search Console

No export is in the repository. The canonical was kept for that reason. The homepage title and H1 were kept until 23 December 2026, when the owner side approved new ones after a crawl and a Search Console report. The old title was 699 pixels wide and opened with the brand, so the city could be cut off. "טכנאי מכונות כביסה בהוד השרון" had 85 impressions, position 7.0 and no clicks in three months. Compare around 21 January 2027 using the last 28 days. Previous title, if it has to be restored: "אבי צדקי – שירות למוצרי חשמל | טכנאי מכונות כביסה, מייבשים, מדיחים ותנורים בהוד השרון".

## Structured data

`ApplianceRepair` is not a Schema.org type (the type URL returned 404). `LocalBusiness` is a valid Schema.org type. The site uses its subtype `HomeAndConstructionBusiness`. Every business node uses `@id` `https://avisherut.info/#business`.

That markup is not eligible for Google’s Local Business rich result. Google’s documentation requires a physical `address`, and customers do not visit the business address. No address is published to chase that rich result.

`FAQPage` markup on these pages is valid Schema.org when it matches the visible questions. Google Search FAQ rich-result support is discontinued: FAQ rich results stopped appearing in Google Search on 7 May 2026, and Google removed the FAQ rich-result documentation in June 2026. Do not describe this markup as eligible for, or useful for, a Google FAQ rich result. Keep the visible FAQ content. Do not remove the existing `FAQPage` JSON-LD only because the rich result is gone.

## llms.txt

`llms.txt` stays for compatibility with other systems. It is not expected to improve or reduce Google Search ranking or visibility.

`sameAs` is limited to profiles rechecked on 27 September 2026 with the same name, phone 052-2230741, and website `avisherut.info`: Google Maps `cid=217656120142298216`, the B144 business profile, and Easy page `3396589`. The Facebook page was added on 22 December 2026. The D.co.il profile is not included because the number it displays is 072-3210760.
