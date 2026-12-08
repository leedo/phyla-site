# Phyla landing page: design

## Intent

Phyla is a seasonal design-build studio for city gardens in Detroit. Before it launches, people who hear about it will search for it. This page gives them something to find and one thing to do: open a Google Form and sign up as a future client.

## Goals

- Look unmistakably like Phyla, using the brand kit's colors, fonts, and icon.
- Appear well in search results and link previews.
- Send visitors to the contact form.

## Non-goals

- Other pages, navigation, or detailed service descriptions.
- Building the Google Form (the button uses a placeholder link for now).
- Hosting, domain, or analytics setup.

## Approach

One static HTML file with its fonts and images in a folder beside it. A site builder or framework would add tools and upkeep that a single page doesn't need. The folder works on any static host.

## Page content (top to bottom, centered, fills the screen)

1. **Logo lockup.** `PHYLA_FILL_ICON.svg` (the framed leaf with PHYLA lettered above it) in peach. **CITY GARDENS** sits directly beneath it with no gap, so the two read as one unit.
2. **Body line.** "A seasonal design-build studio rooted in Detroit."
3. **Button.** "Contact us", linking to the Google Form.

No "coming soon" text. No separate PHYLA wordmark, because the icon already carries the name.

## Visual spec (from the approved preview)

| Element | Font | Size | Color | Notes |
|---|---|---|---|---|
| Background | | | `#8c623d` soil brown | |
| Icon | | 280px wide on desktop; shrinks to fit phones | `#ead2bb` peach | |
| CITY GARDENS | Albert Sans Regular | 22px | `#ead2bb` | letter-spacing 0.14em; 18px extra space below the lockup |
| Body line | Hubballi Regular | 19px | `#f2f1e9` cream | letter-spacing 0.02em |
| Button | Albert Sans Medium, uppercase | 14px | `#8c623d` text on `#ead2bb` | letter-spacing 0.16em; padding 14px × 28px; radius 2px |

Space between the lockup, body line, and button: 30px.

## Decisions made by the builder

- **Cream body text.** Peach on brown measures 3.67:1, below the 4.5:1 readability guideline for small text. Cream measures 4.72:1. Peach stays for the large lockup and the button.
- **Fonts.** Albert Sans Regular and Medium, and Hubballi, converted to WOFF2 and trimmed to Latin characters. That cuts about 300 KB to about 40 KB. Both fonts use the SIL Open Font License, which permits this, and neither declares a reserved font name. The page hosts the fonts itself instead of loading them from Google Fonts.
- **Logo.** The page draws the icon from the brand SVG, so it stays sharp at any size.
- **Search and sharing.** Title "Phyla · City Gardens · Detroit", a meta description, Open Graph tags for link previews, and the leaf icon as the favicon.
- **Form link.** A placeholder (`https://forms.gle/REPLACE-ME`) defined in one obvious place so it is easy to swap.

## Output

`~/src/phyla/site/`: `index.html` plus `fonts/` and `images/`.

## Source assets

The brand kit, downloaded from the shared Google Drive folder, is in `~/src/phyla/brand-kit/`. The design follows `PHYLA_BRAND_GUIDE.pdf`.
