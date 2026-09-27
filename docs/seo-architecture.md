# SEO architecture

Static GitHub Pages site. No framework change.

This note is internal. It is not linked from the public pages and it is not in the sitemap. Pages listed as future are not published and must not be added to the sitemap until each claim on them passes `docs/seo-fact-registry.md`.

GitHub Pages for this repository is a legacy Jekyll build from the repository root (`build_type: legacy`, source path `/`, no `.nojekyll`). Jekyll publishes ordinary folders. `robots.txt` `Disallow` does not remove a file from that output. `_config.yml` excludes `docs/` and `scripts/`. In Jekyll 3, `exclude` replaces the default list, so those defaults are repeated in the file.

## Published in this change

| URL | Role |
|---|---|
| `https://avisherut.info/` | Existing Hod Hasharon homepage. Title, H1, canonical, and main positioning stay as they were. |
| `https://avisherut.info/services/washing-machines/` | Service page for washing-machine repair. It does not retarget the homepage's Hod Hasharon title. |
| `https://avisherut.info/areas/kfar-saba/washing-machines/` | First city page. Kfar Saba is a listed service area. |
| `https://avisherut.info/accessibility.html` | Existing accessibility statement. |

## Future URLs — do not create until the registry allows the claims

```text
/about-avi-zidki/
/services/dryers/
/services/dishwashers/
/services/ovens/
/areas/kfar-saba/
/areas/raanana/
/areas/herzliya/
/areas/ramat-hasharon/
/areas/drom-hasharon/
/brands/crystal/
/brands/bosch/
/brands/siemens/
/brands/miele/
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
- `LocalBusiness` only with verified fields (no address, hours, rating, or geo until those facts are cleared)
- phone `tel:0522230741` and WhatsApp `https://wa.me/972522230741`
- crawlable `<a href>` links
- the existing accessibility widget and mobile call bar
- root-absolute asset paths (`/assets/...`, `/favicon.ico`)

Breadcrumbs may link only to URLs that exist. There is no `/services/` or `/areas/` hub yet, so those crumbs are not used.

City pages must not be produced by swapping the city name. `scripts/validate-seo.py` compares the `main` text of commercial pages and fails when the distinctive wording is too similar.

## Homepage links

The washing-machine card links to `/services/washing-machines/`. The call buttons on that card stay. The service page links to the Kfar Saba page. Other appliance cards stay as they are until those pages exist.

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

No export is in the repository. Homepage title, H1, canonical, and Hod Hasharon positioning were not rewritten for that reason.

## Structured data

`ApplianceRepair` is not a Schema.org type (the type URL returned 404). `LocalBusiness` is a valid Schema.org type. Every `LocalBusiness` node uses `@id` `https://avisherut.info/#business`.

That markup is not eligible for Google’s Local Business rich result. Google’s documentation requires a physical `address`, and the customer-facing address is unresolved. No address is published to chase that rich result.

`FAQPage` markup on these pages is valid Schema.org when it matches the visible questions. Google Search FAQ rich-result support is discontinued: FAQ rich results stopped appearing in Google Search on 7 May 2026, and Google removed the FAQ rich-result documentation in June 2026. Do not describe this markup as eligible for, or useful for, a Google FAQ rich result. Keep the visible FAQ content. Do not remove the existing `FAQPage` JSON-LD only because the rich result is gone.

## llms.txt

`llms.txt` stays for compatibility with other systems. It is not expected to improve or reduce Google Search ranking or visibility.

`sameAs` is limited to profiles rechecked on 27 September 2026 with the same name, phone 052-2230741, and website `avisherut.info`: Google Maps `cid=217656120142298216`, the B144 business profile, and Easy page `3396589`. The D.co.il profile is not included because the number it displays is 072-3210760.
