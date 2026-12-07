# Elite Reconstruction website

## What's in here
- `dist/` — the live website. This is the folder Netlify publishes.
- `build.py` — generates every page. Settings (phone, domain, towns) are at the top.
- `src/assets/` — styles, script, logos, favicon, share image.
- `netlify.toml` — tells Netlify to publish `dist/`.

## Pages
- `/` home
- `/water-damage/`, `/fire-damage/`, `/mold-remediation/`, `/storm-damage/`
- `/service-areas/` plus `/service-areas/<town>-tx/` for each town
- `/thank-you/` (after a form is sent), `404.html`, `sitemap.xml`, `robots.txt`

## Making changes
1. Edit `build.py` (or the files in `src/assets/`).
2. Run `python3 build.py`.
3. Commit and push — Netlify redeploys automatically.

## Gallery photos
Put photos in `src/gallery/` and run `python3 build.py`. They are resized for the web automatically.
Name each file `service__town__short-title__before.jpg` and `...__after.jpg` for a before/after slider,
or `service__town__short-title.jpg` for a single photo. Service is `water`, `fire`, `mold`, `storm` or `bio`.
Example: `water__humble__kitchen-rebuild__before.jpg` + `water__humble__kitchen-rebuild__after.jpg`.
Until the folder has photos, the gallery shows labelled placeholders.

## Forms
Every inspection form is a Netlify Form named `inspection`. Each lead records which page it came from (`source`).
In Netlify: Site configuration → Forms → enable form detection, then add an email notification for new submissions.

## Before launch
- In Netlify: Forms → Notifications → add an email notification to office@elite-reconstruction.com.
- Replace placeholder reviews with real Google reviews.
- Add real job photos.
