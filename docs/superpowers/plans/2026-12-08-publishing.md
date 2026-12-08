# Publishing Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Publish `site/` at `https://www.phyladetroit.com` through GitHub Pages.

**Architecture:** A public GitHub repo with an Actions workflow that runs the checks and then publishes `site/`. DNS at Gandi points to GitHub.

**Spec:** `docs/2026-12-08-publishing-design.md`

## Global Constraints

- Canonical URL: `https://www.phyladetroit.com/`
- Repo: `leedo/phyla-site`, public.
- Action versions: `actions/checkout@v5`, `actions/setup-python@v6`, `actions/configure-pages@v5`, `actions/upload-pages-artifact@v4`, `actions/deploy-pages@v4`.
- The brand kit must never be pushed.

## Review Focus

1. **A failing check must block publishing.** The deploy job needs the test job.
2. **The brand kit must not be pushed.** Before pushing, `git ls-files` must show no `brand-kit/` paths.
3. **During the DNS switch**, the domain may briefly show a GitHub 404 or a certificate warning. HTTPS is enforced only after the certificate is issued.

---

### Task 1: Page URLs

**Files:** `site/index.html`, `tests/test_page.py`

- [ ] Change `test_title_and_meta` so it asserts:
  - `og:image == "https://www.phyladetroit.com/images/og-image.png"`
  - `og:url == "https://www.phyladetroit.com/"`
  - a `<link rel="canonical" href="https://www.phyladetroit.com/">` is present

  Change `test_no_third_party_resources` to also allow URLs starting with `https://www.phyladetroit.com/`. Run it and expect it to FAIL.
- [ ] Update `site/index.html`:
  - set `og:image` to `https://www.phyladetroit.com/images/og-image.png`
  - add `og:url` and the canonical link
  - remove the "when the site has a domain" comment

  Run `.venv/bin/pytest`. Expected: 19 passed.
- [ ] Commit: "Use www.phyladetroit.com for canonical and preview URLs".

### Task 2: Publishing workflow

**Files:** `.github/workflows/pages.yml`

- [ ] Add `.github/workflows/pages.yml`:
  - **Triggers:** `push` to `main`, and `workflow_dispatch`.
  - **Permissions:** `contents: read`, `pages: write`, `id-token: write`.
  - **Concurrency:** group `pages`, with `cancel-in-progress: false`.
  - **`test` job:** checkout, set up Python 3.12, `pip install -r requirements.txt`, `pytest`.
  - **`deploy` job:** `needs: test`, environment `github-pages` with `url` set to the deployment's page URL. It runs checkout, configure-pages, upload-pages-artifact (`path: site`), and deploy-pages.
- [ ] Validate that the file is well-formed YAML with `.venv/bin/python -c "import yaml…"`, or with `gh workflow view` after pushing.
- [ ] Commit: "Add GitHub Pages workflow".

### Task 3: Create the repo and enable Pages

- [ ] `git ls-files | grep -c brand-kit`. Expected: `0`.
- [ ] `gh repo create leedo/phyla-site --public --source . --push --description "Phyla City Gardens landing page"`
- [ ] Enable Pages with the workflow as its source:

  ```bash
  gh api -X POST repos/leedo/phyla-site/pages -f build_type=workflow
  ```

  Then set the domain:

  ```bash
  gh api -X PUT repos/leedo/phyla-site/pages -f cname=www.phyladetroit.com
  ```
- [ ] Run the workflow with `gh workflow run pages.yml` and watch it with `gh run watch`. Expected: both jobs succeed, and the page loads at `https://leedo.github.io/phyla-site/`. It may redirect to the custom domain.

### Task 4: DNS and HTTPS (needs the user)

- [ ] **User:** in GitHub, go to Settings → Pages → Add a verified domain, enter `phyladetroit.com`, and copy the TXT record GitHub shows.
- [ ] **User:** in Gandi DNS, delete the Shopify records, then add the records listed in the spec, including that TXT record.
- [ ] **Me:** watch `dig +short www.phyladetroit.com` until it returns `leedo.github.io.`, and check that the bare domain shows the four GitHub addresses.
- [ ] **User:** in GitHub, click Verify. **Me:** check whether the certificate has been issued:

  ```bash
  gh api repos/leedo/phyla-site/pages --jq .https_certificate.state
  ```

  Once it shows `approved`, turn on HTTPS enforcement:

  ```bash
  gh api -X PUT repos/leedo/phyla-site/pages -F https_enforced=true
  ```
- [ ] Check:
  - `curl -sI https://www.phyladetroit.com/` returns `200`.
  - `curl -sI http://phyladetroit.com/` redirects to `https://www.phyladetroit.com/`.
