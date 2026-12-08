# Publishing the Phyla landing page: design

## Intent

Put the finished landing page online at `www.phyladetroit.com` so people who search for Phyla find it.

## Current state

- The DNS for `phyladetroit.com` is at Gandi. Both the bare domain and `www` point to Shopify. The Shopify store is unused, so this replaces it.
- The page is in `~/src/phyla` on the `main` branch, with no remote. The brand kit is gitignored.

## Approaches

- **A. GitHub Actions publishes `site/` (chosen).** A workflow runs the checks on every push to `main`, then publishes `site/`. Nothing is rearranged.
- B. Rename `site/` to `docs/` and publish that folder directly. Rejected: `docs/` already holds the design docs, which would have to move or be published.
- C. Copy `site/` to a separate publishing branch by hand. Rejected: an extra step on every update.

## Design

- **Repo:** public `leedo/phyla-site` (GitHub Pages is free only for public repos). It contains everything in the local repo, minus the gitignored brand kit.
- **Workflow:** `.github/workflows/pages.yml` runs on every push to `main`, or on a manual trigger. It installs `requirements.txt`, runs `pytest`, then publishes `site/` with GitHub's official Pages actions. If any check fails, nothing is published.
- **Domain:** `www.phyladetroit.com` is the main address. GitHub redirects the bare domain to it. HTTPS is enforced once GitHub issues the certificate.
- **Domain verification:** verify `phyladetroit.com` in the GitHub account's Pages settings, so no other GitHub account can claim it.
- **Page changes:**
  - Set `og:image` to `https://www.phyladetroit.com/images/og-image.png`.
  - Add `og:url` and `<link rel="canonical" href="https://www.phyladetroit.com/">`.
  - Update the tests to match.
- **DNS at Gandi** (entered by the user):
  - Delete the Shopify A and CNAME records.
  - `www` CNAME `leedo.github.io.`
  - `@` A records `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153`.
  - `@` AAAA records `2606:50c0:8000::153`, `2606:50c0:8001::153`, `2606:50c0:8002::153`, `2606:50c0:8003::153`.
  - The `_github-pages-challenge-leedo` TXT record that GitHub's verification step provides.

## Non-goals

Analytics, a contact form, email setup, and keeping the Shopify store.
