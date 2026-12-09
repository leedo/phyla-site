# Tally Contact Form Design

## Why

The contact page embeds a Google Form in a frame. Google Forms can't tell the page how tall the form is, so the frame has a guessed height (1900px, 2400px on phones). That leaves empty space, or cuts the form off when questions wrap. Tally forms report their height to the page, so the frame can fit the form exactly, including the short "thanks" screen after submitting.

## Goals

- Replace the Google Form on `site/contact.html` with a Tally form that resizes the frame to fit.
- Keep the form's content the same as the Google Form.
- Send an email to the owner for each new response.

## Non-goals

- Moving existing Google Form responses. The Google Form stays as it is.
- Removing the "Made with Tally" badge (needs Tally Pro; the account is on the free plan).
- Restyling the form beyond what Tally's free embed options allow.

## Approaches

1. **Tally embed with its resizing script (chosen).** Tally's `embed.js` resizes the frame. The owner picked Tally for this.
2. **Our own HTML form posting to Google Forms.** Fits naturally and matches the site, but every question change in Google Forms needs a code change. Ruled out when the owner chose Tally.
3. **Keep Google Forms with better height guesses.** Still guesses; doesn't solve the problem.

## The form

Created in the owner's Tally account (`laylward@gmail.com`, free plan) through the Tally API, published.

- Title: "Phyla City Gardens: Get in touch"
- Intro text: "Tell us a little about your space and how we can help."
- Questions, in order:
  1. Name: short text, required
  2. Email: email, required
  3. Phone: phone number, optional, US by default
  4. Neighborhood or ZIP code: short text, required
  5. Tell us about your project: long text, required
  6. When would you like to start?: single choice, required; "This season", "Next season", "Just exploring"
  7. How did you hear about Phyla?: short text, optional
- Email notification for each response to `laylward@gmail.com`.

The API key lives in `~/.config/tally/api-key`, outside the repo. It must never be committed or printed.

## The contact page

- The frame loads `https://tally.so/embed/<FORM_ID>?alignLeft=1&hideTitle=1&transparentBackground=1&dynamicHeight=1`. The title is hidden because the page already has the Phyla lockup.
- `https://tally.so/widgets/embed.js` loads with `async` and resizes the frame. It's the only outside script on the site.
- The form has no panel background: the page color shows through the transparent form. Its text color is set to cream (`#f2f1e9`) in Tally's design settings, since the page's CSS can't reach inside the frame.
- The fixed 1900px/2400px heights go. The frame gets a modest starting height in CSS for when the script hasn't run; the script's inline height overrides it.
- "Form not showing? Open it in a new tab" links to `https://tally.so/r/<FORM_ID>`.

## Left to the builder

- The exact Tally block structure: build from the API schema, then confirm by reading the form's questions back from the API.
- The starting frame height.
