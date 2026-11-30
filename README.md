! # Full Stars Review

Marketing website for a 360° virtual tour photography and Google review growth business.

## Pages / sections

- Hero with call-to-action
- Services: 360° virtual tours, professional photography, Google review growth
- Interactive demo panorama (drag to look around)
- Process: consultation → photo day → publish
- Contact form (opens the visitor's email client via `mailto:`)

## Run locally

Open `index.html` directly in a browser, or serve it:

```bash
python3 -m http.server 8000
```

Then visit http://localhost:8000.

## Publish with GitHub Pages

1. Go to **Settings → Pages** in this repository.
2. Under **Source**, choose the branch this site is merged to (e.g. `main`), folder `/ (root)`.
3. Save — the site will be available at `https://<owner>.github.io/<repo>/`.

## Customize

- Contact details: `kowalchujjanis@gmail.com` and `+1 (505) 706-0077` in the contact section; the form sends email via `mailto:` and the phone links via `tel:`.
- Colors: edit the CSS variables at the top of `styles.css`.
- Replace the demo panorama in `index.html` with an embedded Google Street View or Matterport iframe once a real tour exists.
