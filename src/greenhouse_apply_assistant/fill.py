"""Value-safe profile prefill and resume selection for one open Greenhouse form.

Returns control names and fixed statuses only (ok, mismatch, skipped, missing).
Never returns or logs field values. Resume failure reasons (exception type and
first line, or observed filename) go to stderr only.
"""

import re
import sys
import time
from pathlib import Path
from typing import Any, Dict, Mapping, Optional, Sequence, Tuple

from .answers import Planned, closest_option, is_education


_CONFIRM_SECONDS = 3.0
_SETTLE_MS = 10_000
_FILL_ATTEMPTS = 3
_RETRY_SECONDS = 0.5
# Hosted-form control ID -> profile key. Sensitive, user-specific, and custom
# questions are intentionally absent and are left blank for the human.
_PROFILE_CONTROLS = {
    "first_name": "first_name",
    "last_name": "last_name",
    "email": "email",
    "phone": "phone",
}
_LOCATION_CONTROL = "candidate-location"
_PHONE_COUNTRY_BUTTON = ".iti:has(#phone) button.iti__selected-country"
_PHONE_COUNTRY_US = '.iti:has(#phone) li.iti__country[data-country-code="us"]'
_RESUME_CONTROL = "resume"


def _single(page: Any, control_id: str) -> Optional[Any]:
    """Return the locator only when exactly one control has this ID."""
    if not control_id or '"' in control_id:
        return None
    # Numeric ids (Twilio's 75375) and react-select ids ending in [] (Figma's question_N[])
    # are invalid as CSS #ids; use an attribute selector. Checkbox groups share the name, not the id; see _boxes.
    selector = f"#{control_id}" if re.fullmatch(r"[A-Za-z_][\w-]*", control_id) else f'[id="{control_id}"]'
    locator = page.locator(selector)
    return locator if locator.count() == 1 else None


def _boxes(page: Any, control: str) -> Any:
    """Checkbox group named ``control`` (Greenhouse names end in ``[]``; IDs are suffixed)."""
    return page.locator(f'input[type=checkbox][name="{control}"]')


def fill_profile(page: Any, profile: Mapping[str, Any]) -> Dict[str, str]:
    """Fill whitelisted profile facts into empty controls, then read all back.

    A control is ``skipped`` when the profile lacks the value or the control is
    already non-empty, and ``missing`` when no unique control exists. Waits for
    network idle first (the hosted form re-renders after load). If any value
    reads back wrong, the whole batch is re-filled in order, up to
    ``_FILL_ATTEMPTS`` times, because later widget updates can reset earlier ones.
    """
    _settle(page)
    statuses: Dict[str, str] = {}
    expected: Dict[str, str] = {}
    # Widget steps first so the batch readback below catches any side effects.
    phone = _single(page, "phone")
    # A typed phone number means the owner set the country too; do not reset it.
    statuses["phone_country"] = (
        "skipped" if phone is not None and phone.input_value() else _phone_country(page, profile)
    )
    statuses[_LOCATION_CONTROL] = _location(page, profile)
    if statuses[_LOCATION_CONTROL] == "missing":
        statuses.update(_country_state(page, profile))
    for control_id, profile_key in _PROFILE_CONTROLS.items():
        value = profile.get(profile_key)
        if not isinstance(value, str) or not value.strip():
            statuses[control_id] = "skipped"
            continue
        locator = _single(page, control_id)
        if locator is None:
            statuses[control_id] = "missing"
        elif locator.input_value() != "":
            statuses[control_id] = "skipped"
        else:
            expected[control_id] = value
    observed: Dict[str, str] = {}
    for attempt in range(_FILL_ATTEMPTS):
        for control_id, value in expected.items():
            _single(page, control_id).fill(value)
        observed = _read_back(page, expected)
        if observed.keys() == expected.keys() and all(
            observed[cid] == expected[cid] for cid in expected
        ):
            break
        if attempt + 1 < _FILL_ATTEMPTS:
            time.sleep(_RETRY_SECONDS)
    for control_id, value in expected.items():
        if observed.get(control_id) == value:
            statuses[control_id] = "ok"
        else:
            statuses[control_id] = "mismatch"
            print(
                f"{control_id}: expected-length {len(value)}, "
                f"observed-length {len(observed.get(control_id, ''))}",
                file=sys.stderr,
            )
    order = ("first_name", "last_name", "email", "phone", "phone_country", _LOCATION_CONTROL)
    return {**{k: statuses[k] for k in order}, **statuses}


def _phone_country(page: Any, profile: Mapping[str, Any]) -> str:
    """Select the US (+1) country in the intl-tel-input widget; read it back.

    Only +1 / 1 is mapped (to US); other or absent profile codes are skipped.
    The dropdown list is hidden, so its item is clicked via DOM dispatch.
    """
    code = str(profile.get("phone_country_code") or "").strip().lstrip("+")
    if code != "1":
        return "skipped"
    button = page.locator(_PHONE_COUNTRY_BUTTON)
    if button.count() != 1:
        return "missing"
    if not _is_us(button):
        button.evaluate("e => e.click()")
        page.locator(_PHONE_COUNTRY_US).evaluate("e => e.click()")
    if _is_us(button):
        return "ok"
    print("phone_country: not US after selection", file=sys.stderr)
    return "mismatch"


_IS_US_JS = """(e) => {
  const flag = e.querySelector('.iti__flag');
  const dial = e.querySelector('.iti__selected-dial-code');
  return !!flag && flag.classList.contains('iti__us') && (!dial || dial.textContent.trim() === '+1');
}"""


def _is_us(button: Any) -> bool:
    return bool(button.evaluate(_IS_US_JS))


_LOCATION_JS = """(id) => {
  const el = document.getElementById(id);
  if (!el) return {shown: [], hidden: []};
  const shell = el.closest('[class*="select-shell"]') || el.parentElement;
  const shown = [...shell.querySelectorAll('[class*="single-value"], [class*="multi-value__label"]')]
    .map(e => e.textContent.trim());
  const scope = el.closest('form') || document;
  const hidden = [...scope.querySelectorAll('input[type=hidden]')]
    .filter(h => /lat|lng|long|place|location|city/i.test(h.name + ' ' + h.id))
    .map(h => ({name: h.name || h.id, filled: h.value !== ''}));
  return {shown, hidden};
}"""


def _location(page: Any, profile: Mapping[str, Any]) -> str:
    """Pick the city suggestion in the places-style location box, then read back.

    Typed text alone does not set the underlying place, so the option whose text
    starts with the profile city is clicked. OK only when the displayed value
    names the city and any hidden lat/lng/place inputs in the form are filled.
    """
    city = profile.get("city")
    if not isinstance(city, str) or not city.strip():
        return "skipped"
    city = city.strip()
    locator = _single(page, _LOCATION_CONTROL)
    if locator is None:
        return "missing"
    if _location_state(page, city)[0] or locator.input_value() != "":
        return "skipped"
    state = profile.get("state")
    query = f"{city}, {state.strip()}" if isinstance(state, str) and state.strip() else city
    option_text = re.compile("^" + re.escape(city))
    for attempt in range(_FILL_ATTEMPTS):
        if attempt:
            time.sleep(_RETRY_SECONDS)
        locator.click()
        locator.fill(query)
        option = page.locator('[class*="select__option"]', has_text=option_text).first
        try:
            option.wait_for(state="visible", timeout=5000)
        except Exception:
            print(f"{_LOCATION_CONTROL}: no suggestion for city", file=sys.stderr)
            continue
        option.click()
        time.sleep(_RETRY_SECONDS)
        if _location_state(page, city)[0]:
            break
    shown_ok, hidden = _location_state(page, city)
    hidden_ok = all(item["filled"] for item in hidden)
    if shown_ok and hidden_ok:
        return "ok"
    print(
        f"{_LOCATION_CONTROL}: shown={shown_ok} hidden={[(h['name'], h['filled']) for h in hidden]}",
        file=sys.stderr,
    )
    return "mismatch"


_COUNTRY_LABEL = "Current country of residence"
_STATE_LABEL = "State"


def _labelled_combobox(page: Any, text: str) -> Tuple[Optional[Any], str]:
    """Unique combobox whose visible label starts with ``text`` (label ``for`` = control id)."""
    label = page.locator("label").filter(has_text=re.compile(rf"^\s*{re.escape(text)}\b"))
    if label.count() != 1:
        return None, ""
    control_id = label.get_attribute("for") or ""
    return _single(page, control_id), control_id


def _country_state(page: Any, profile: Mapping[str, Any]) -> Dict[str, str]:
    """Country then state comboboxes, for forms with no ``candidate-location`` (New Relic).

    Each is picked from the profile ``country`` / ``state`` (exact option, else closest),
    then read back. Skipped when the profile lacks the value or the control is already set.
    """
    statuses: Dict[str, str] = {}
    for name, label, profile_key in (
        ("country", _COUNTRY_LABEL, "country"),
        ("state", _STATE_LABEL, "state"),
    ):
        value = profile.get(profile_key)
        if not isinstance(value, str) or not value.strip():
            statuses[name] = "skipped"
            continue
        locator, control_id = _labelled_combobox(page, label)
        if locator is None:
            statuses[name] = "missing"
            continue
        if _shown(page, control_id):
            statuses[name] = "skipped"
            continue
        for attempt in range(_FILL_ATTEMPTS):
            if attempt:
                time.sleep(_RETRY_SECONDS)
            _choose(page, locator, value.strip())
            shown = _shown(page, control_id)
            if shown and closest_option(value.strip(), shown) is not None:
                break
        statuses[name] = "ok" if shown and closest_option(value.strip(), shown) is not None else "mismatch"
    return statuses


def _location_state(page: Any, city: str) -> Tuple[bool, list]:
    info = page.evaluate(_LOCATION_JS, _LOCATION_CONTROL)
    shown_ok = any(city in text for text in info["shown"])
    return shown_ok, info["hidden"]


_SHOWN_JS = """(id) => {
  const el = document.getElementById(id);
  const shell = el && (el.closest('[class*="select-shell"]') || el.parentElement);
  if (!shell) return [];
  return [...shell.querySelectorAll('[class*="single-value"], [class*="multi-value__label"]')]
    .map(e => e.textContent.trim());
}"""


def fill_answers(page: Any, planned: Sequence[Planned]) -> Dict[str, str]:
    """Fill bank answers by control type, then read back; returns key -> status.

    Text/textarea use fill. Select/multi are react-select comboboxes: open the
    control and click the option whose text equals the answer; readback uses the
    displayed value. Only pending controls are re-written on each retry, so
    already-selected multi options are never toggled off.
    """
    statuses: Dict[str, str] = {}
    todo = []
    for item in planned:
        locator = _single(page, item.control)
        if locator is None and _boxes(page, item.control).count() == 0:
            statuses[item.key] = "missing"
        elif _has_content(page, item, locator):
            statuses[item.key] = "skipped"
        else:
            todo.append(item)
    for attempt in range(_FILL_ATTEMPTS):
        if attempt:
            time.sleep(_RETRY_SECONDS)
        pending = [item for item in todo if not _matches(item, _read(page, item))]
        if not pending:
            break
        for item in pending:
            _write(page, item)
    for item in todo:
        ok = _matches(item, _read(page, item))
        statuses[item.key] = ("ok~bank" if item.fuzzy else "ok~" if item.approx else "ok") if ok else "mismatch"
    return statuses


_SCAN_JS = """(skip) => {
  const root = document.getElementById('first_name')?.closest('form') || document;
  const clean = s => (s || '').replace(/\\s+/g, ' ').trim();
  const textOf = el => {
    const lab = (el.id && root.querySelector(`label[for="${CSS.escape(el.id)}"]`)) || el.closest('label');
    return clean(lab ? lab.textContent : '') || clean(el.getAttribute('aria-label'));
  };
  const groupLabel = el => {
    const fs = el.closest('fieldset');
    const legend = fs && fs.querySelector('legend');
    if (legend) return clean(legend.textContent);
    const field = el.closest('[class*="field"], [class*="question"]');
    const lab = field && field.querySelector('label, [class*="label"]');
    return clean(lab ? lab.textContent : '');
  };
  const reqFlag = el => el.required || el.getAttribute('aria-required') === 'true';
  const out = [];
  const groups = new Map();
  for (const el of root.querySelectorAll('input, textarea, select')) {
    const tag = el.tagName.toLowerCase();
    const type = tag === 'input' ? (el.type || 'text').toLowerCase() : tag;
    if (['hidden', 'file', 'submit', 'button', 'reset', 'image', 'password'].includes(type)) continue;
    if (type === 'radio' || type === 'checkbox') {
      if (!el.name) continue;
      if (!groups.has(el.name)) groups.set(el.name, []);
      groups.get(el.name).push(el);
      continue;
    }
    if (!el.id || skip.includes(el.id)) continue;
    if (el.getClientRects().length === 0) continue;
    const raw = textOf(el);
    let kind;
    if (tag === 'textarea') kind = 'textarea';
    else if (tag === 'select') kind = 'native_select';
    else if (el.getAttribute('role') === 'combobox') kind = 'combobox';
    else if (['text', 'email', 'tel', 'url', 'number', 'search', ''].includes(type)) kind = 'text';
    else continue;
    let empty = el.value === '';
    if (kind === 'combobox') {
      const shell = el.closest('[class*="select-shell"]') || el.parentElement;
      empty = shell.querySelectorAll('[class*="single-value"], [class*="multi-value__label"]').length === 0;
    }
    const options = kind === 'native_select' ? [...el.options].map(o => clean(o.text)) : [];
    out.push({id: el.id, label: raw, type: kind, required: reqFlag(el) || raw.includes('*'),
              empty, options: options.filter(Boolean)});
  }
  for (const [name, els] of groups) {
    if (skip.includes(name) || !els.some(e => e.getClientRects().length > 0)) continue;
    const raw = groupLabel(els[0]);
    out.push({id: name, label: raw, type: els[0].type, required: els.some(reqFlag) || raw.includes('*'),
              empty: !els.some(e => e.checked), options: els.map(textOf).filter(Boolean)});
  }
  return out.map(item => ({...item, label: item.label.replace(/\\*/g, '').trim()}));
}"""


def scan_form(page: Any, skip: Sequence[str], with_options: bool) -> list:
    """Visible form controls whose id (or radio/checkbox name) is not in ``skip``.

    Each item: id, label (asterisk removed), type (text | textarea | combobox |
    native_select | radio | checkbox), required, empty, options. Empty combobox
    options are read by opening the menu and closing it with Escape (never selects).
    """
    items = list(page.evaluate(_SCAN_JS, sorted(skip)))
    if with_options:
        for item in items:
            if item["type"] == "combobox" and item["empty"]:
                item["options"] = _combobox_options(page, item["id"])
    return items


def _combobox_options(page: Any, control_id: str) -> list:
    locator = _single(page, control_id)
    if locator is None:
        return []
    locator.click()
    try:
        page.locator('[class*="select__option"]').first.wait_for(state="attached", timeout=2000)
    except Exception:
        pass
    texts = page.locator('[class*="select__option"]').all_text_contents()
    page.keyboard.press("Escape")
    return [" ".join(text.split()) for text in texts if text.strip()]


def _has_content(page: Any, item: Planned, locator: Any) -> bool:
    if item.kind == "checkbox":
        boxes = _boxes(page, item.control)
        return any(boxes.nth(i).is_checked() for i in range(boxes.count()))
    if item.kind in ("select", "multi"):
        return bool(_read(page, item))
    return locator.input_value() != ""


def _checkbox_wanted(item: Planned) -> bool:
    """Single unlabelled checkbox: a ``Yes`` answer means checked."""
    return item.values[0].strip().casefold() == "yes"


def _write_checkbox(page: Any, item: Planned) -> None:
    wanted = _checkbox_wanted(item)
    boxes = _boxes(page, item.control)
    for index in range(boxes.count()):
        box = boxes.nth(index)
        if box.is_checked() != wanted:
            box.evaluate("e => e.click()")


def _write(page: Any, item: Planned) -> None:
    locator = _single(page, item.control)
    if item.kind == "checkbox":
        _write_checkbox(page, item)
        return
    if item.kind in ("text", "textarea"):
        locator.fill(item.values[0])
        return
    if _boxes(page, item.control).count():
        _write_checkboxes(page, item)
        return
    if locator is None:
        return
    for value in item.values:
        _choose(page, locator, value, exact=is_education(item.key))


def _choose(page: Any, locator: Any, value: str, exact: bool = False) -> None:
    """Open the combobox and pick ``value``; typed search when it is not shown.

    An exact visible option wins. Unless ``exact``, then the unfiltered menu: the closest
    option by ``closest_option`` (same matching as the readback, so decline synonyms
    match). Otherwise type the answer (then its first two words), wait for results, and
    click the closest visible option. ``exact`` (education controls) picks only an exact
    option text; otherwise nothing is selected and the readback logs a mismatch.
    """
    locator.click()
    if _pick(page, value):
        return
    options = page.locator('[class*="select__option"]')
    if not exact:
        try:
            options.first.wait_for(state="visible", timeout=1500)
            listed = [" ".join(t.split()) for t in options.all_text_contents() if t.strip()]
        except Exception:
            listed = []
        label = closest_option(value, listed) if listed else None
        if label is not None and _pick(page, label):
            return
    for typed in (value, " ".join(value.split()[:2])):
        locator.fill(typed)
        try:
            options.first.wait_for(state="visible", timeout=3000)
        except Exception:
            continue
        if exact:
            if _pick(page, value):
                return
            continue
        texts = [" ".join(t.split()) for t in options.all_text_contents() if t.strip()]
        label = closest_option(value, texts)
        if label is not None and _pick(page, label):
            return
    if exact:
        page.keyboard.press("Escape")


def _pick(page: Any, value: str) -> bool:
    """Click the open menu option whose text equals ``value``; False when absent."""
    option = page.locator('[class*="select__option"]').filter(
        has_text=re.compile(f"^{re.escape(value)}$")
    )
    if option.count() == 0:
        return False
    option.first.click()
    return True


def _write_checkboxes(page: Any, item: Planned) -> None:
    """Make the checked set equal the answer labels: click only boxes that differ."""
    boxes = _boxes(page, item.control)
    for index in range(boxes.count()):
        box = boxes.nth(index)
        wanted = box.evaluate(_BOX_JS)["label"] in item.values
        if box.is_checked() != wanted:
            box.evaluate("e => e.click()")


_BOX_JS = """(e) => {
  const lab = e.labels && e.labels[0];
  const text = lab ? lab.textContent : (e.closest('label') || {}).textContent || '';
  return {label: text.replace(/\\s+/g, ' ').trim(), checked: e.checked};
}"""


def _read(page: Any, item: Planned) -> Tuple[str, ...]:
    if item.kind == "checkbox":
        boxes = _boxes(page, item.control)
        checked = any(boxes.nth(i).is_checked() for i in range(boxes.count()))
        # Readback matches the answer when the box state equals what the answer asks for.
        return item.values if checked == _checkbox_wanted(item) else ()
    if item.kind in ("select", "multi"):
        boxes = _boxes(page, item.control)
        if boxes.count():
            infos = [boxes.nth(i).evaluate(_BOX_JS) for i in range(boxes.count())]
            return tuple(sorted(info["label"] for info in infos if info["checked"]))
        return tuple(sorted(_shown(page, item.control)))
    locator = _single(page, item.control)
    return (locator.input_value(),) if locator is not None else ()


def _matches(item: Planned, observed: Tuple[str, ...]) -> bool:
    if item.kind in ("select", "multi"):
        if item.approx and item.kind == "select":
            # Displayed label must fuzzy-match the answer; the exact label is unknown up front.
            return len(observed) == 1 and closest_option(item.values[0], observed) is not None
        return observed == tuple(sorted(item.values))
    return observed == item.values


def _shown(page: Any, control_id: str) -> list:
    return list(page.evaluate(_SHOWN_JS, control_id))


def _settle(page: Any) -> None:
    """Wait for network idle so late re-renders happen before filling."""
    try:
        page.wait_for_load_state("networkidle", timeout=_SETTLE_MS)
    except Exception:
        # Busy pages may never go idle; fill anyway and let readback decide.
        pass


def _read_back(page: Any, expected: Mapping[str, str]) -> Dict[str, str]:
    observed: Dict[str, str] = {}
    for control_id in expected:
        locator = _single(page, control_id)
        if locator is not None:
            observed[control_id] = locator.input_value()
    return observed


def upload_resume(page: Any, pdf_path: Path) -> str:
    """Select the PDF on the unique resume file input and confirm the upload.

    Greenhouse swaps the hidden #resume input for a filename block after upload,
    so confirm by either the input's basename or the visible filename, polling
    briefly. Failure reasons go to stderr; they may hold local paths (D-019).
    """
    if page.locator(".file-upload__filename").count() > 0:
        return "skipped"  # already uploaded (by the owner or an earlier run)
    locator = _single(page, _RESUME_CONTROL)
    if locator is None:
        return "missing"
    if locator.input_value():
        return "skipped"
    name = pdf_path.name
    try:
        locator.set_input_files(str(pdf_path))
    except Exception as exc:
        print(f"resume: set_input_files failed: {_brief(exc)}", file=sys.stderr)
        return "mismatch"
    reason = "upload not confirmed"
    deadline = time.monotonic() + _CONFIRM_SECONDS
    while True:
        try:
            if locator.count() == 1:
                # Chromium reports C:\fakepath\name.pdf; compare the basename only.
                observed = str(locator.input_value() or "").replace("\\", "/")
                observed_name = observed.rsplit("/", 1)[-1]
                if observed_name == name:
                    return "ok"
                reason = f"input reads back {observed_name!r}"
            if page.locator(".file-upload__filename", has_text=name).count() > 0:
                return "ok"
            reason = "resume input replaced; filename not shown"
        except Exception as exc:
            reason = _brief(exc)
        if time.monotonic() >= deadline:
            print(f"resume: not confirmed - {reason}", file=sys.stderr)
            return "mismatch"
        time.sleep(0.2)


def _brief(exc: BaseException) -> str:
    lines = str(exc).strip().splitlines()
    return f"{type(exc).__name__}: {lines[0] if lines else 'no message'}"
