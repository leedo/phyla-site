"""Create the Phyla contact form in Tally, through the Tally API.

Run once, from anywhere:

    .venv/bin/python tools/create_tally_form.py

Reads the API key from ~/.config/tally/api-key (never commit it) and writes the new
form's ID to tools/tally-form-id.txt. Refuses to run if that file exists, so it
can't create a duplicate form. To change the live form later, edit it in Tally.
"""

import json
import sys
import urllib.error
import urllib.request
import uuid
from pathlib import Path

API = "https://api.tally.so"
KEY_FILE = Path.home() / ".config" / "tally" / "api-key"
ID_FILE = Path(__file__).resolve().parent / "tally-form-id.txt"

TITLE = "Phyla City Gardens: Get in touch"
INTRO = "Tell us a little about your space and how we can help."
START_OPTIONS = ["This season", "Next season", "Just exploring"]

# (title, Tally block type, required), in form order. The same questions as the Google Form.
QUESTIONS = [
    ("Name", "INPUT_TEXT", True),
    ("Email", "INPUT_EMAIL", True),
    ("Phone", "INPUT_PHONE_NUMBER", False),
    ("Neighborhood or ZIP code", "INPUT_TEXT", True),
    ("Tell us about your project", "TEXTAREA", True),
    ("When would you like to start?", "MULTIPLE_CHOICE", True),
    ("How did you hear about Phyla?", "INPUT_TEXT", False),
]


def _id() -> str:
    return str(uuid.uuid4())


def _block(type_: str, payload: dict, group_type: str | None = None, group: str | None = None) -> dict:
    uid = _id()
    return {
        "uuid": uid,
        "type": type_,
        "groupUuid": group or uid,
        "groupType": group_type or type_,
        "payload": payload,
    }


def form_blocks() -> list[dict]:
    blocks = [
        _block("FORM_TITLE", {"title": TITLE, "html": TITLE}),
        _block("TEXT", {"html": INTRO}),
    ]
    for title, type_, required in QUESTIONS:
        # Each question is a TITLE block (its label) followed by the input itself.
        blocks.append(_block("TITLE", {"html": title}, group_type="QUESTION"))
        if type_ == "MULTIPLE_CHOICE":
            group = _id()  # the options share one group: they're one question
            last = len(START_OPTIONS) - 1
            for i, text in enumerate(START_OPTIONS):
                payload = {"index": i, "isFirst": i == 0, "isLast": i == last, "isRequired": required, "text": text}
                blocks.append(_block("MULTIPLE_CHOICE_OPTION", payload, group_type="MULTIPLE_CHOICE", group=group))
        else:
            payload = {"isRequired": required}
            if type_ == "INPUT_PHONE_NUMBER":
                payload["defaultCountryCode"] = "US"  # most respondents are in Detroit
            blocks.append(_block(type_, payload))
    return blocks


def form_settings(email: str) -> dict:
    return {
        "language": "en",
        "hasSelfEmailNotifications": True,
        "selfEmailTo": {"html": email},
    }


def api(method: str, path: str, key: str, body: dict | None = None) -> dict:
    req = urllib.request.Request(
        API + path,
        method=method,
        data=json.dumps(body).encode() if body is not None else None,
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req) as resp:
            return json.load(resp)
    except urllib.error.HTTPError as err:
        sys.exit(f"Tally API {method} {path} failed: {err.code} {err.read().decode(errors='replace')}")


def main() -> None:
    if ID_FILE.exists():
        sys.exit(f"{ID_FILE} exists, so the form was already created (ID {ID_FILE.read_text().strip()}).")
    key = KEY_FILE.read_text().strip()
    email = api("GET", "/users/me", key)["email"]
    form = api("POST", "/forms", key, {"status": "PUBLISHED", "blocks": form_blocks(), "settings": form_settings(email)})
    ID_FILE.write_text(form["id"] + "\n")
    print(f"Created form {form['id']}: https://tally.so/r/{form['id']}")


if __name__ == "__main__":
    main()
