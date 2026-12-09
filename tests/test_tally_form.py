import importlib.util
from pathlib import Path

import pytest

SCRIPT = Path(__file__).parent.parent / "tools" / "create_tally_form.py"
_spec = importlib.util.spec_from_file_location("create_tally_form", SCRIPT)
m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(m)


def test_questions_match_the_google_form():
    assert [(t, req) for t, _, req in m.QUESTIONS] == [
        ("Name", True),
        ("Email", True),
        ("Phone", False),
        ("Neighborhood or ZIP code", True),
        ("Tell us about your project", True),
        ("When would you like to start?", True),
        ("How did you hear about Phyla?", False),
    ]


def test_blocks():
    blocks = m.form_blocks()
    assert blocks[0]["type"] == "FORM_TITLE"
    assert blocks[0]["payload"]["title"] == "Phyla City Gardens: Get in touch"
    assert any(
        b["type"] == "TEXT" and "Tell us a little about your space and how we can help." in b["payload"]["html"]
        for b in blocks
    )
    types = [b["type"] for b in blocks]
    for t in ("INPUT_TEXT", "INPUT_EMAIL", "INPUT_PHONE_NUMBER", "TEXTAREA"):
        assert t in types
    titles = [b["payload"]["html"] for b in blocks if b["type"] == "TITLE"]
    assert titles == [t for t, _, _ in m.QUESTIONS]
    options = [b for b in blocks if b["type"] == "MULTIPLE_CHOICE_OPTION"]
    assert [o["payload"]["text"] for o in options] == ["This season", "Next season", "Just exploring"]
    assert len({o["groupUuid"] for o in options}) == 1
    assert options[0]["payload"]["isFirst"] and options[-1]["payload"]["isLast"]
    assert all(o["payload"]["isRequired"] for o in options)
    phone = next(b for b in blocks if b["type"] == "INPUT_PHONE_NUMBER")
    assert phone["payload"]["defaultCountryCode"] == "US"
    assert phone["payload"]["isRequired"] is False
    assert len({b["uuid"] for b in blocks}) == len(blocks)


def test_settings_turn_on_email():
    s = m.form_settings("me@example.com")
    assert s["hasSelfEmailNotifications"] is True
    assert "me@example.com" in s["selfEmailTo"]["html"]


def test_refuses_to_create_a_second_form(tmp_path, monkeypatch):
    id_file = tmp_path / "tally-form-id.txt"
    id_file.write_text("abc123\n")
    monkeypatch.setattr(m, "ID_FILE", id_file)

    def no_api(*args, **kwargs):
        raise AssertionError("must not call the API")

    monkeypatch.setattr(m, "api", no_api)
    with pytest.raises(SystemExit) as exc:
        m.main()
    assert exc.value.code != 0
