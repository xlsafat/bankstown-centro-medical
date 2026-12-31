# Bankstown Centro Medical Practice — website

A static site (plain HTML/CSS/JS, no frameworks) for GitHub Pages.

## Pages
`index.html` · `services.html` · `our-team.html` · `after-hours.html` · `visit-us.html` · `privacy-policy.html` · `404.html`

## Making changes
The pages are generated from **`tools/build.py`**. Edit the data there
(phone numbers, address, services, doctors, FAQ, page text), then run:

```sh
python3 tools/build.py
```

That rewrites all the `.html` files so the header, footer and contact details stay identical everywhere.

**Opening hours** live in two places:
1. `tools/build.py` → the `HOURS_TABLE` text shown on the pages
2. `assets/js/site.js` → the `HOURS` object that powers the live "Open now / Closed" badge (Sydney time)

## Languages
The site is in English, Arabic (`ar/`) and Simplified Chinese (`zh/`). `build.py` generates all three.

- The Arabic and Chinese wording is in `tools/translations.py`, next to the English it translates.
- After changing English text in `build.py`, update the same line in `translations.py`. The build lists
  any text with no translation as `NO TRANSLATION`; it appears in English until you add it.
- The live wording ("Open now", "Opens tomorrow at...") is in the `WORDS` object in `assets/js/site.js`.
- Phone numbers and addresses are filled in automatically. Opening hours need updating in all languages.

## AI agents
`build.py` also writes `llms.txt` (site summary) and `index.md` (the homepage as Markdown) from the same data.
`.htaccess` serves `index.md` to agents that ask for Markdown, adds the `Link` header, and redirects
`/about` and `/contact` to the team and visit pages. It only works on the live host, so upload it with the site.

## Files
- `assets/css/site.css` — all styles (light + dark themes, larger-text mode)
- `assets/js/site.js` — open-now status, menu, theme/text toggles, services filter
- `assets/img/` — logo and icons
