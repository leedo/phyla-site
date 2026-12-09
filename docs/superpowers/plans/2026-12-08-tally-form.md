# Tally Contact Form Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace the contact page's Google Form with a Tally form whose frame resizes to fit.

**Architecture:** A stdlib-only script, `tools/create_tally_form.py`, defines the form and creates it through the Tally API. The contact page embeds the form with Tally's `embed.js`, which resizes the frame.

**Tech Stack:** Python 3 stdlib (`urllib`, `json`, `uuid`), pytest, static HTML/CSS, Tally API (`https://api.tally.so`).

**Spec:** `docs/superpowers/specs/2026-12-08-tally-form-design.md`

## Global Constraints

- API key: read from `~/.config/tally/api-key` (strip whitespace). Never commit it, print it, or pass it on a command line.
- API: base `https://api.tally.so`, header `Authorization: Bearer <key>`, 100 requests/minute.
- Form copy is exactly as listed in the spec, including the title "Phyla City Gardens: Get in touch" and the intro "Tell us a little about your space and how we can help."
- Embed URL: `https://tally.so/embed/<FORM_ID>?alignLeft=1&hideTitle=1&transparentBackground=1&dynamicHeight=1`
- Fallback URL: `https://tally.so/r/<FORM_ID>`
- Script: `<script async src="https://tally.so/widgets/embed.js"></script>`, the only outside script.
- Leave the Google Form itself alone.

## Review Focus

1. **The script doesn't load** (blocked, offline): the form must still show at a usable starting height, and the fallback link must work. Task 2 tests a CSS height on the frame.
2. **Creating the form twice:** rerunning the script creates a duplicate form. The script refuses to run if `tools/tally-form-id.txt` exists. Task 1 tests this.
3. **Phone numbers:** most respondents are in Detroit, so Phone defaults to US. Task 1 tests `defaultCountryCode == "US"`.
4. **Responses go unseen:** email notifications must be on. Task 1 verifies them in the created form's settings.
5. **A mistyped question in Tally:** the live form must match the spec. Task 1 reads the questions back from the API and compares titles and required flags.

---

### Task 1: Create the Tally form

**Files:**
- Create: `tools/create_tally_form.py`
- Create: `tools/tally-form-id.txt` (written by the script; committed, contains only the form ID)
- Test: `tests/test_tally_form.py`

**Interfaces:**
- Produces: `QUESTIONS: list[tuple[str, str, bool]]` (title, block type, required); `form_blocks() -> list[dict]`; `form_settings(email: str) -> dict`; `tools/tally-form-id.txt` holding the form ID used by Task 2.

- [ ] **Step 1: Write the failing tests** in `tests/test_tally_form.py` (import the script with `importlib` from `tools/`):

```python
def test_questions_match_the_google_form():
    assert [(t, req) for t, _, req in m.QUESTIONS] == [
        ("Name", True), ("Email", True), ("Phone", False),
        ("Neighborhood or ZIP code", True), ("Tell us about your project", True),
        ("When would you like to start?", True), ("How did you hear about Phyla?", False),
    ]

def test_blocks():
    blocks = m.form_blocks()
    assert blocks[0]["type"] == "FORM_TITLE" and blocks[0]["payload"]["title"] == "Phyla City Gardens: Get in touch"
    assert any(b["type"] == "TEXT" and "Tell us a little about your space" in b["payload"]["html"] for b in blocks)
    types = [b["type"] for b in blocks]
    for t in ("INPUT_TEXT", "INPUT_EMAIL", "INPUT_PHONE_NUMBER", "TEXTAREA"):
        assert t in types
    options = [b for b in blocks if b["type"] == "MULTIPLE_CHOICE_OPTION"]
    assert [o["payload"]["text"] for o in options] == ["This season", "Next season", "Just exploring"]
    assert len({o["groupUuid"] for o in options}) == 1
    assert options[0]["payload"]["isFirst"] and options[-1]["payload"]["isLast"]
    phone = next(b for b in blocks if b["type"] == "INPUT_PHONE_NUMBER")
    assert phone["payload"]["defaultCountryCode"] == "US"
    assert len({b["uuid"] for b in blocks}) == len(blocks)

def test_settings_turn_on_email():
    s = m.form_settings("me@example.com")
    assert s["hasSelfEmailNotifications"] is True and "me@example.com" in s["selfEmailTo"]["html"]

def test_refuses_to_create_a_second_form(tmp_path, monkeypatch):
    # point the ID file at tmp_path, create it, and check main() exits non-zero without calling the API
```

- [ ] **Step 2: Run** `.venv/bin/python -m pytest tests/test_tally_form.py -v`. Expected: FAIL (module not found).

- [ ] **Step 3: Implement `tools/create_tally_form.py`.** Each question is a `TITLE` block (`groupType: "QUESTION"`, `payload.html` = title) followed by its input block, each with its own uuid as `groupUuid`, except the three choice options, which share one `groupUuid`. `main()`: refuse if `tools/tally-form-id.txt` exists; read the key; `GET /users/me` for the email; `POST /forms` with `status: "PUBLISHED"`; write the returned `id` to the ID file; print the ID and the `/r/` URL.

- [ ] **Step 4: Run the tests.** Expected: PASS.

- [ ] **Step 5: Create the form:** `.venv/bin/python tools/create_tally_form.py`. If the API answers 400, read the error, fix the blocks, and rerun (no form was created).

- [ ] **Step 6: Verify live:** `GET /forms/<id>/questions` returns the 7 titles in order with the spec's required flags; `GET /forms/<id>` shows `status: PUBLISHED` and `hasSelfEmailNotifications: true`; `https://tally.so/r/<id>` returns 200.

- [ ] **Step 7: Commit** `tools/create_tally_form.py`, `tools/tally-form-id.txt`, `tests/test_tally_form.py`: "Add Tally contact form, created through the Tally API".

### Task 2: Embed the Tally form on the contact page

**Files:**
- Modify: `site/contact.html` (the iframe, the fallback link, add the script)
- Modify: `site/styles.css` (`.form-panel iframe` and its 600px media query)
- Test: `tests/test_contact.py`

**Interfaces:**
- Consumes: the form ID in `tools/tally-form-id.txt`.

- [ ] **Step 1: Update the tests** in `tests/test_contact.py`. Read `FORM_ID` from `tools/tally-form-id.txt`.
  - `FORM = f"https://tally.so/r/{FORM_ID}"`; `EMBED = f"https://tally.so/embed/{FORM_ID}?alignLeft=1&hideTitle=1&transparentBackground=1&dynamicHeight=1"`
  - `test_form_is_embedded_once`: one iframe, `src == EMBED`, has a `title`; `"docs.google.com" not in raw`.
  - `test_fallback_link_opens_form_in_new_tab`: one link to `FORM`, `target="_blank"`, `rel` has `noopener`.
  - `test_resizing_script_loads_async`: exactly one `<script src=...>`, src `https://tally.so/widgets/embed.js`, has `async`.
  - `test_only_the_form_is_third_party`: allow refs starting with `https://tally.so/` only.
  - `test_frame_has_a_starting_height`: `.form-panel iframe` rule has a `height` in px, and the CSS no longer contains `1900px` or `2400px`.

- [ ] **Step 2: Run** `.venv/bin/python -m pytest tests/test_contact.py -v`. Expected: the new tests FAIL.

- [ ] **Step 3: Update `site/contact.html` and `site/styles.css`.** Swap the iframe `src` and fallback `href`; add the script before `</body>`; set `.form-panel iframe` to `height: 700px` and remove the 600px media query's height rule (delete the query if nothing else is left in it).

- [ ] **Step 4: Run the full suite:** `.venv/bin/python -m pytest -q`. Expected: all pass.

- [ ] **Step 5: Check resizing in a browser.** Serve with `.venv/bin/python -m http.server -d site 8000`. Load `http://localhost:8000/contact.html` with Playwright at 1280px and 390px wide. Expected: the iframe's inline `style.height` is set by the script and differs from 700px, and the page has no inner scrollbar on the frame.

- [ ] **Step 6: Commit:** "Contact page: embed the Tally form, sized by Tally's script".

### Task 3: Deploy and verify

- [ ] **Step 1:** `git push origin main`, then watch the Pages workflow: `gh run watch <id> --exit-status`. Expected: test and deploy succeed.
- [ ] **Step 2:** `curl -s https://www.phyladetroit.com/contact.html` contains the embed URL and `embed.js`.
- [ ] **Step 3:** Repeat Task 2 Step 5 against `https://www.phyladetroit.com/contact.html`.
