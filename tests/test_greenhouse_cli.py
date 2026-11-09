import json

import pytest

from greenhouse_apply_assistant import cli
from greenhouse_apply_assistant import client


JOB_URL = "https://boards.greenhouse.io/acme/jobs/42"
REDIRECT_URL = "https://job-boards.greenhouse.io/other/jobs/99"
PROFILE_YAML = (
    "first_name: Synthetic\n"
    "last_name: Applicant\n"
    "email: synthetic@example.test\n"
    "phone: '000'\n"
    "city: Test City\n"
)
VALUES = ("Synthetic", "Applicant", "synthetic@example.test", "000", "Test City")


def make_job(title="Sample Role"):
    payload = {
        "id": 42,
        "title": title,
        "company_name": "Acme",
        "location": {"name": "Remote"},
        "compliance": [{"type": "eeoc", "questions": [{"label": "Optional"}]}],
        "demographic_questions": [],
        "location_questions": [],
    }
    return client.GreenhouseJob(
        board_token="acme",
        job_id=42,
        job_url=JOB_URL,
        questions=(
            {"label": "First name", "required": True,
             "fields": [{"name": "first_name", "type": "input_text", "values": []}]},
            {"label": "Custom", "required": False,
             "fields": [{"name": "custom", "type": "input_text", "values": []}]},
        ),
        payload=payload,
    )


@pytest.fixture(autouse=True)
def stub_job_fetch(monkeypatch, tmp_path):
    monkeypatch.setattr(cli, "fetch_greenhouse_job", lambda _url: make_job())
    monkeypatch.setattr(cli, "_chrome_installed", lambda: True)
    monkeypatch.setattr(cli, "UNKNOWNS_PATH", tmp_path / "unknowns.md")
    monkeypatch.setattr(cli, "APPLICATIONS_PATH", tmp_path / "applications.md")


class FakeLocator:
    """Records only fill/read/upload calls; any other method raises AttributeError."""

    def __init__(self, log, name, count=1):
        self.log, self.name, self.n, self.value = log, name, count, ""

    def count(self):
        return self.n

    def click(self):
        self.log.append(("click", self.name))

    def wait_for(self, **kwargs):
        pass

    @property
    def first(self):
        return self

    def input_value(self):
        return self.value

    def fill(self, value):
        self.log.append(("fill", self.name))
        self.value = value

    def set_input_files(self, path):
        self.log.append(("upload", self.name))
        self.value = "C:\\fakepath\\" + path.rsplit("/", 1)[-1]


class FakePage:
    title_text = "Job Application for Sample Role at Acme"

    def __init__(self, log, landed_url=JOB_URL):
        self.log = log
        self.url = landed_url
        self.controls = {
            name: FakeLocator(log, name)
            for name in ("first_name", "last_name", "email", "phone",
                         "candidate-location", "resume")
        }

    def goto(self, url):
        self.log.append(("goto", url))

    def title(self):
        return self.title_text

    def locator(self, selector, **kwargs):
        return self.controls.get(selector.removeprefix("#"), FakeLocator(self.log, selector, 0))

    def evaluate(self, script, control_id):
        if isinstance(control_id, list):  # live form scan: no extra controls in fake
            return []
        value = self.controls[control_id].value
        return {"shown": [value] if value else [], "hidden": []}


class FakePlaywright:
    def __init__(self, landed_url=JOB_URL):
        self.log = []
        self.browsers = []
        self.landed_url = landed_url

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    @property
    def chromium(self):
        return self

    def launch(self, channel, headless):
        assert channel == "chrome" and headless is False
        browser = FakeBrowser(self)
        self.browsers.append(browser)
        return browser


class FakeBrowser:
    def __init__(self, playwright):
        self.playwright = playwright
        self.closed = False

    def new_context(self):
        return self

    def new_page(self):
        return FakePage(self.playwright.log, self.playwright.landed_url)

    def close(self):
        self.closed = True


@pytest.fixture
def inputs(tmp_path):
    profile = tmp_path / "profile.yaml"
    profile.write_text(PROFILE_YAML, encoding="utf-8")
    resume = tmp_path / "resume.pdf"
    resume.write_bytes(b"%PDF-1.4 synthetic")
    return profile, resume


def no_browser(*_args, **_kwargs):
    raise AssertionError("browser must not launch")


def test_inspect_outputs_public_identity_and_question_counts(monkeypatch, capsys, tmp_path):
    monkeypatch.setattr(cli, "fetch_greenhouse_job", lambda _url: make_job())
    monkeypatch.setattr(cli, "ANSWERS_PATH", tmp_path / "answers.md")
    monkeypatch.setattr(cli, "UNKNOWNS_PATH", tmp_path / "unknowns.md")

    assert cli.main(["inspect", JOB_URL]) == 0
    stdout = capsys.readouterr().out
    assert json.loads(stdout) == {
        "job": {
            "board_token": "acme",
            "company": "Acme",
            "job_id": 42,
            "title": "Sample Role",
            "url": JOB_URL,
        },
        "question_counts": {"application": 2, "compliance": 1, "demographic": 0, "location": 0},
    }


def test_parser_wires_three_commands_and_retires_prepare_and_apply(capsys):
    with pytest.raises(SystemExit):
        cli.main(["--help"])
    help_text = capsys.readouterr().out
    for command in ("inspect", "discover", "open"):
        assert command in help_text
    assert "prepare" not in help_text and "apply" not in help_text

    for retired in ("prepare", "apply"):
        with pytest.raises(SystemExit) as excinfo:
            cli.main([retired, JOB_URL])
        assert excinfo.value.code == 2


def test_open_requires_resume_pdf(capsys):
    with pytest.raises(SystemExit) as excinfo:
        cli.main(["open", JOB_URL])
    assert excinfo.value.code == 2


@pytest.mark.parametrize("url", [
    "http://boards.greenhouse.io/acme/jobs/42",
    "https://example.com/acme/jobs/42",
    "https://boards.greenhouse.io/acme/jobs/abc",
])
def test_open_rejects_unapproved_url_before_browser_launch(url, inputs, monkeypatch, capsys):
    profile, resume = inputs
    monkeypatch.setattr(cli, "_playwright", no_browser)

    assert cli.main(["open", url, "--resume", str(resume), "--profile", str(profile)]) == 2
    assert "url: fail" in capsys.readouterr().err


def test_open_rejects_non_pdf_before_browser_launch(tmp_path, inputs, monkeypatch):
    profile, _ = inputs
    not_pdf = tmp_path / "resume.txt"
    not_pdf.write_text("x", encoding="utf-8")
    monkeypatch.setattr(cli, "_playwright", no_browser)

    assert cli.main(["open", JOB_URL, "--resume", str(not_pdf), "--profile", str(profile)]) == 2


def test_open_fills_whitelist_never_clicks_and_prints_status_only(
    inputs, monkeypatch, capsys, tmp_path
):
    profile, resume = inputs
    monkeypatch.setattr(cli, "ANSWERS_PATH", tmp_path / "answers.md")
    playwright = FakePlaywright()
    prompts = []
    monkeypatch.setattr(cli, "_playwright", lambda: playwright)
    monkeypatch.setattr("builtins.input", lambda prompt="": prompts.append(prompt) or "")

    assert cli.main(["open", JOB_URL, "--resume", str(resume), "--profile", str(profile)]) == 0
    captured = capsys.readouterr()

    assert ("goto", JOB_URL) in playwright.log
    assert ("upload", "resume") in playwright.log
    assert {event for event in playwright.log if event[0] == "fill"} == {
        ("fill", name) for name in ("first_name", "last_name", "email", "phone", "candidate-location")
    }
    # Only goto, fill, upload, and the location-suggestion click were recorded: no submit or POST.
    assert {event[0] for event in playwright.log} <= {"goto", "fill", "upload", "click"}
    assert {event[1] for event in playwright.log if event[0] == "click"} <= {"candidate-location", "[class*=\"select__option\"]"}
    assert len(prompts) == 1 and "submit" in prompts[0].lower()
    assert playwright.browsers[0].closed is True

    lines = captured.out.strip().splitlines()
    assert lines[:5] == [
        "url: ok acme job 42",
        "job: ok Sample Role | Acme",
        "profile: ok present first_name, last_name, email, phone, city",
        f"resume: ok {resume.parent.name}/resume.pdf ({len(b"%PDF-1.4 synthetic")} bytes)",
        "browser: ok Google Chrome present",
    ]
    assert lines[5] == "form: ok application form present"
    assert lines[-1].startswith("recorded: ")
    assert lines[6:-1] == [
        "first_name: ok",
        "last_name: ok",
        "email: ok",
        "phone: ok",
        "phone_country: skipped",
        "candidate-location: ok",
        "resume: ok",
        "unanswered: 0 (see data/unknowns.md; run inspect to refresh)",
        "required-empty: 0",
    ]
    # The recorded path is a tmp path in tests and may contain digits from a value.
    printed = "\n".join(line for line in captured.out.splitlines() if not line.startswith("recorded: "))
    for value in VALUES:
        assert value not in printed and value not in captured.err


def test_open_skips_fields_missing_from_profile(tmp_path, monkeypatch, capsys):
    profile = tmp_path / "profile.yaml"
    profile.write_text("first_name: Synthetic\n", encoding="utf-8")
    resume = tmp_path / "resume.pdf"
    resume.write_bytes(b"%PDF-1.4 synthetic")
    playwright = FakePlaywright()
    monkeypatch.setattr(cli, "_playwright", lambda: playwright)
    monkeypatch.setattr("builtins.input", lambda prompt="": "")

    assert cli.main(["open", JOB_URL, "--resume", str(resume), "--profile", str(profile)]) == 0
    captured = capsys.readouterr()
    out = captured.out.splitlines()
    assert "profile: warn present first_name; missing last_name, email, phone, city" in out
    assert "first_name: ok" in out
    assert "last_name: skipped" in out
    assert "candidate-location: skipped" in out
    assert ("fill", "last_name") not in playwright.log


def test_open_redirect_to_other_job_fills_nothing_and_closes_browser(
    inputs, monkeypatch, capsys
):
    profile, resume = inputs
    playwright = FakePlaywright(landed_url=REDIRECT_URL)
    monkeypatch.setattr(cli, "_playwright", lambda: playwright)
    monkeypatch.setattr("builtins.input", lambda prompt="": "")

    assert cli.main(["open", JOB_URL, "--resume", str(resume), "--profile", str(profile)]) == 2
    assert [event[0] for event in playwright.log] == ["goto"]
    assert playwright.browsers[0].closed is True
    assert "not the requested job" in capsys.readouterr().err


def test_open_reports_exception_type_and_message_and_closes_browser(inputs, monkeypatch, capsys):
    profile, resume = inputs
    playwright = FakePlaywright()

    def broken_goto(self, url):
        raise RuntimeError("network failure with private detail")

    monkeypatch.setattr(FakePage, "goto", broken_goto)
    monkeypatch.setattr(cli, "_playwright", lambda: playwright)

    assert cli.main(["open", JOB_URL, "--resume", str(resume), "--profile", str(profile)]) == 2
    assert playwright.browsers[0].closed is True
    assert "RuntimeError: network failure with private detail" in capsys.readouterr().err


def test_open_missing_form_reports_page_facts_before_filling(inputs, monkeypatch, capsys):
    profile, resume = inputs
    playwright = FakePlaywright()
    monkeypatch.setattr(cli, "_playwright", lambda: playwright)

    def no_form(self, selector):
        return FakeLocator(self.log, selector, 0)

    monkeypatch.setattr(FakePage, "locator", no_form)

    assert cli.main(["open", JOB_URL, "--resume", str(resume), "--profile", str(profile)]) == 2
    err = capsys.readouterr().err
    assert "form: fail" in err and "Job Application for Sample Role" in err
    assert not any(event[0] in ("fill", "upload") for event in playwright.log)
    assert playwright.browsers[0].closed is True
