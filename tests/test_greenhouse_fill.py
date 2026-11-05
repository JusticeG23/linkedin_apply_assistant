from pathlib import Path

from greenhouse_apply_assistant.fill import fill_profile, upload_resume


PROFILE = {
    "first_name": "Synthetic",
    "last_name": "Applicant",
    "email": "synthetic@example.test",
    "phone": "000",
    "city": "Test City",
    "work_authorized_us": True,
    "needs_sponsorship": False,
}


class FakeLocator:
    """Only the operations fill.py may use; there is deliberately no click()."""

    def __init__(self, value="", count=1, on_fill=None, fail_upload=False):
        self.value = value
        self.n = count
        self.on_fill = on_fill
        self.fail_upload = fail_upload
        self.files = []

    def count(self):
        return self.n

    def input_value(self):
        return self.value

    def fill(self, value):
        self.value = value
        if self.on_fill:
            self.on_fill()

    def click(self):
        pass

    def wait_for(self, **kwargs):
        pass

    @property
    def first(self):
        return self

    def set_input_files(self, path):
        if self.fail_upload:
            raise RuntimeError("raw browser error with /private/path")
        self.files.append(path)
        self.value = "C:\\fakepath\\" + Path(path).name


class FakePage:
    def __init__(self, controls):
        self.controls = controls

    def locator(self, selector, **kwargs):
        if selector.startswith("[class"):
            return FakeLocator(count=0)  # location suggestion; click is a no-op
        return self.controls.get(selector.removeprefix("#"), FakeLocator(count=0))

    def evaluate(self, script, control_id):
        # Stand-in for the places box: displayed value mirrors typed text.
        value = self.controls[control_id].value
        return {"shown": [value] if value else [], "hidden": []}


def form(**overrides):
    controls = {
        key: FakeLocator() for key in (
            "first_name", "last_name", "email", "phone", "candidate-location",
            "resume", "question_immigration",
        )
    }
    controls.update(overrides)
    return controls


def test_profile_fill_whitelist_ignores_sensitive_controls_and_reads_back():
    controls = form()
    statuses = fill_profile(FakePage(controls), PROFILE)

    assert statuses == {
        "first_name": "ok",
        "last_name": "ok",
        "email": "ok",
        "phone": "ok",
        "phone_country": "skipped",
        "candidate-location": "ok",
    }
    assert controls["question_immigration"].value == ""


def test_missing_profile_values_skip_and_nonempty_or_absent_controls_report_status():
    controls = form(
        first_name=FakeLocator(value="already typed"),
        phone=FakeLocator(count=0),
    )
    statuses = fill_profile(FakePage(controls), {"last_name": "Applicant"})

    assert statuses["first_name"] == "skipped"
    assert statuses["email"] == "skipped"
    assert statuses["phone"] == "skipped"
    assert statuses["last_name"] == "ok"
    assert controls["first_name"].value == "already typed"


def test_control_missing_from_form_is_reported_as_missing():
    controls = form(email=FakeLocator(count=0))
    statuses = fill_profile(FakePage(controls), PROFILE)

    assert statuses["email"] == "missing"


def test_fill_rechecks_earlier_fields_after_later_widget_changes():
    controls = form()
    resets = []

    def reset_phone_once():
        if not resets:
            resets.append(1)
            controls["phone"].value = ""

    controls["phone"] = FakeLocator(on_fill=reset_phone_once)
    statuses = fill_profile(FakePage(controls), PROFILE)

    assert resets == [1]
    assert statuses["phone"] == "ok"
    assert statuses["candidate-location"] == "ok"


def test_resume_selected_on_unique_file_input_and_basename_verified(tmp_path):
    pdf = tmp_path / "resume.pdf"
    pdf.write_bytes(b"synthetic pdf bytes")
    target = FakeLocator()

    assert upload_resume(FakePage({"resume": target}), pdf) == "ok"
    assert target.files == [str(pdf)]


def test_resume_missing_input_or_upload_failure_is_status_only(tmp_path):
    pdf = tmp_path / "resume.pdf"
    pdf.write_bytes(b"synthetic pdf bytes")

    assert upload_resume(FakePage({}), pdf) == "missing"
    failing = FakeLocator(fail_upload=True)
    status = upload_resume(FakePage({"resume": failing}), pdf)
    assert status == "mismatch"
    assert "private" not in status
