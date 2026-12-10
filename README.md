# dabaflow.dev

The presentation site of Dabaflow, text-driven database diagrams: you write tables, fields,
relationships and views as text and get the entity-relationship diagram, the data dictionary and
the SQL. One static page, in Italian (`/`) and English (`/en/`).

The app itself lives elsewhere; this repository holds only the site.

## Status

Published at https://dabaflow.dev by GitHub Pages. The copy is a proposal still to be reviewed:
until then the page is marked `noindex` and has no canonical address, share image or sitemap. The
app answers at `app.dabaflow.dev` and the "open the editor" buttons open it in a new tab: the
repository variables `APP_URL` and `API_URL` are set.

## Build and check

Requirements: Python 3 (standard library only).

```bash
python3 build.py       # page.html + texts.json → site/index.html and site/en/index.html
scripts/test.sh        # gate: fails if site/ was stale or a page holds an email address
scripts/test.sh -u     # same, accepting the regenerated pages
python3 -m http.server -d site 4321   # preview at http://localhost:4321
```

Edit `page.html` (layout) or `texts.json` (copy, it/en) and rebuild. `site/index.html` and
`site/en/index.html` are generated and committed: never edit them by hand. The rest of `site/`
(`assets/`, `favicon.svg`) is edited directly. The product name is `NAME` in `build.py`.

`site/assets/diagram.svg` is real output of the app for the sample text in `texts.json` (`code`).
To remake it when the sample or the app's drawing changes, with the app's development stack running:

```bash
DABAFLOW_EMAIL=… DABAFLOW_PASSWORD=… python3 build.py -d
```

The app draws only for who is signed in, so the two variables name a development account of the
local app; `DABAFLOW_API_URL` is the address of its API (default `http://localhost:4322`).

## Configuration

| Where | Name | What |
|---|---|---|
| `site/assets/site.js` | `APP_URL` | Public address of the app (`https://app.dabaflow.dev`). Empty: the "open the editor" buttons open a "coming soon" notice instead of the app. On `localhost` they open the development app on port 4320 |
| `site/assets/site.js` | `API_URL` | Public address of the app's API (`https://app.dabaflow.dev/api`). The launch offer is read from its `/promo` and shown only while the app says the offer is on; every figure is the app's. Empty: no offer on the page. On `localhost` the page asks the development API on port 4322 |

Dabaflow has no public access: the buttons lead to the app's sign-in page, and who has no account
signs up from there.

The contact form is the [mindcontact-forms](https://forms.mindcontact.net) widget. It takes the
site from the page's host name: that host must be listed in the `SITES` of the forms service,
otherwise sends are refused (as they are on `localhost`). No email address appears on any page, and
nothing is loaded from third parties but that widget: the typeface (IBM Plex, SIL Open Font
License) is served from `site/assets/fonts/`, and there are no analytics or cookies.

Both are empty in the repository. The publication workflow fills them from the repository
variables of the same name (`gh variable set APP_URL --body https://app.dabaflow.dev`, the same for
`API_URL`); while a variable is not set its constant stays empty.

## Publication

GitHub Pages, custom domain `dabaflow.dev`, source "GitHub Actions". Every push to `main` that
touches the pages or their sources runs `.github/workflows/pages.yml`: the gate, the two addresses
above, then `site/` as it is. The domain is set in the repository (Settings → Pages), not in a
`CNAME` file. Its DNS: `A` records of the apex to `185.199.108.153`, `185.199.109.153`,
`185.199.110.153` and `185.199.111.153`, `AAAA` to `2606:50c0:8000::153` … `8003::153`, and `www`
as a `CNAME` to `mindcontact.github.io`.

## Layout

| Path | Content |
|---|---|
| `page.html` | Layout of the page, with `{{placeholders}}` |
| `texts.json` | Copy, Italian and English |
| `build.py` | Builds the two pages; a missing text stops the build |
| `site/` | The site: the generated pages, `assets/` (styles, script, the sample diagram, the IBM Plex typeface in `fonts/` with its licence), `favicon.svg` |
| `site/assets/dabaflow-promo.mp4`, `video-poster.jpg` | The promo video and its still, made in the app's repository (`marketing/video/build.sh` there copies them here) |
| `scripts/test.sh` | Verification gate |
| `.github/workflows/pages.yml` | Publication to GitHub Pages |
