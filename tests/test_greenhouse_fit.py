import pytest

from greenhouse_apply_assistant.client import GreenhouseJob
from greenhouse_apply_assistant.fit import (
    FitResult,
    adapt_criteria,
    evaluate_greenhouse_fit,
    evaluate_job_fit,
)


def make_job(**payload):
    return GreenhouseJob(
        board_token="example",
        job_id=17,
        job_url="https://boards.greenhouse.io/example/jobs/17",
        questions=(),
        payload=payload,
    )


def test_includes_match_title_and_named_location_case_insensitively():
    job = make_job(
        title="Senior DATA Platform Engineer",
        company_name="Example Co",
        location={"name": "Remote - United States"},
    )

    result = evaluate_job_fit(
        job,
        {
            "title": {"include": ["data platform", "analytics"]},
            "location": {"include": ["remote"]},
        },
    )

    assert result == FitResult(
        passed=True,
        reasons=(
            "criteria_matched:title.include",
            "criteria_matched:location.include",
        ),
    )
    assert result.status == "pass"


def test_excluded_substring_fails_even_when_include_matches():
    result = evaluate_job_fit(
        make_job(title="Senior Backend Engineer"),
        {"title": {"include": ["engineer"], "exclude": ["senior"]}},
    )

    assert not result.passed
    assert result.status == "fail"
    assert result.reasons == (
        "criteria_matched:title.include",
        "criteria_matched_exclusion:title",
    )


def test_include_mismatch_fails_with_reason():
    result = evaluate_job_fit(
        make_job(title="Product Manager"), {"title": {"include": ["engineer"]}}
    )

    assert not result.passed
    assert "criteria_unmatched:title.include" in result.reasons


def test_missing_metadata_fails_only_when_include_requires_match():
    missing_title = evaluate_job_fit(
        make_job(location="Remote"), {"title": {"include": ["engineer"]}}
    )
    missing_location = evaluate_job_fit(
        make_job(title="Engineer"), {"location": {"include": ["remote"]}}
    )

    assert not missing_title.passed
    assert "metadata_missing:title.include" in missing_title.reasons[0]
    assert not missing_location.passed
    assert "metadata_missing:location.include" in missing_location.reasons[0]


def test_missing_metadata_does_not_fail_exclude_only_criteria():
    result = evaluate_job_fit(
        make_job(title="Engineer"), {"location": {"exclude": ["onsite"]}}
    )

    assert result.passed
    assert result.status == "pass"
    assert result.reasons == (
        "metadata_unavailable:location.exclude",
    )


def test_empty_criteria_passes_and_invalid_field_is_rejected():
    assert evaluate_job_fit(make_job(), {}).status == "pass"

    with pytest.raises(ValueError, match="unsupported fit field"):
        evaluate_job_fit(make_job(), {"company_name": {"include": ["example"]}})


def test_native_company_filter_and_criteria_shape_validation():
    result = evaluate_job_fit(
        make_job(company_name="Sample Works"),
        {"company": {"include": ["sample"]}},
    )
    assert result.passed
    assert result.reasons == ("criteria_matched:company.include",)

    with pytest.raises(TypeError, match="sequence of strings"):
        adapt_criteria({"allowed_locations": "not-a-sequence"})


def test_legacy_criteria_adapter_maps_only_safe_location_and_role_rejections():
    adapted = adapt_criteria({
        "allowed_locations": ["Remote"],
        "reject_role_terms": ["Intern"],
        "allowed_role_terms": ["Engineer"],
    })

    assert adapted.criteria == {
        "location": {"include": ["Remote"], "exclude": []},
        "title": {"include": [], "exclude": ["Intern"]},
    }
    assert adapted.unsupported == ("allowed_role_terms",)
    assert adapted.blocking_unsupported == ()


def test_legacy_yoe_mapping_preserves_cli_fail_closed_compatibility():
    adapted = adapt_criteria({"max_required_yoe": 7})

    assert adapted.criteria == {}
    assert adapted.unsupported == ("max_required_yoe",)
    assert adapted.blocking_unsupported == ("max_required_yoe",)
    assert adapted.legacy_criteria == {"max_required_yoe": 7}


def test_greenhouse_fit_maps_public_fields_and_html_content_filters():
    job = make_job(
        title="Systems Builder",
        company_name="Acme Labs",
        location={"name": "North City"},
        content=(
            "<h2>Requirements</h2><p>At least 3-5 years experience.</p>"
            "<p>Compensation: $180k-$220k</p><p>Platform tools are preferred.</p>"
            "<script>Hidden unsafe phrase</script>"
        ),
    )
    result = evaluate_greenhouse_fit(
        job,
        {
            "allowed_locations": ["North City"],
            "reject_role_terms": ["research role"],
            "max_required_yoe": 5,
            "hard_gap_terms": ["unfamiliar-tool"],
            "target_min_base": 190000,
        },
    )

    assert result.passed
    assert result.status == "pass"
    assert "criteria_passed:max_required_yoe" in result.reasons
    assert "criteria_passed:hard_gap_terms" in result.reasons
    assert "criteria_passed:target_min_base" in result.reasons
    assert all("North City" not in reason for reason in result.reasons)


def test_content_filters_reject_hard_yoe_gap_and_base_floor_without_values():
    result = evaluate_greenhouse_fit(
        make_job(content=(
            "<h2>Requirements</h2><p>8+ years with rare-tool are required.</p>"
            "<p>Compensation range: $80k-$100k</p>"
        )),
        {
            "max_required_yoe": 4,
            "hard_gap_terms": ["rare-tool"],
            "target_min_base": 120000,
        },
    )

    assert not result.passed
    assert set(result.reasons) == {
        "criteria_rejected:max_required_yoe",
        "criteria_rejected:hard_gap_terms",
        "criteria_rejected:target_min_base",
    }
    assert "rare-tool" not in repr(result)
    assert "120000" not in repr(result)


def test_absent_legacy_content_keys_keep_default_yoe_and_base_limits():
    result = evaluate_greenhouse_fit(
        make_job(content=(
            "<h2>Requirements</h2><p>6 years of experience required.</p>"
            "<p>Compensation: $150k</p>"
        )),
        {},
    )

    assert not result.passed
    assert set(result.reasons) == {
        "criteria_rejected:max_required_yoe",
        "criteria_rejected:target_min_base",
    }
    assert "150000" not in repr(result)


@pytest.mark.parametrize("content", [None, {"unexpected": "shape"}, "<script>hidden</script>"])
def test_default_content_checks_fail_closed_for_missing_or_invalid_content(content):
    result = evaluate_greenhouse_fit(make_job(content=content), {})

    assert not result.passed
    assert set(result.reasons) == {
        "content_unavailable:max_required_yoe",
        "content_unavailable:target_min_base",
    }


def test_zero_max_required_yoe_remains_active():
    result = evaluate_greenhouse_fit(
        make_job(content="<h2>Requirements</h2><p>1 year experience required.</p>"),
        {"max_required_yoe": 0},
    )

    assert not result.passed
    assert "criteria_rejected:max_required_yoe" in result.reasons


def test_greenhouse_fit_rejects_role_matches_in_company_and_reports_codes_only():
    result = evaluate_greenhouse_fit(
        make_job(
            title="Systems Builder",
            company_name="Research Role Group",
            content="<p>Ordinary posting.</p>",
        ),
        {"reject_role_terms": ["research role"]},
    )

    assert not result.passed
    assert result.reasons == ("criteria_matched_exclusion:title",)
    assert "research role" not in repr(result)


def test_hard_gap_matches_in_preferred_and_responsibilities_are_notes_only():
    result = evaluate_greenhouse_fit(
        make_job(content=(
            "<h2>Responsibilities</h2><p>Use rare-tool for daily workflows.</p>"
            "<h2>Preferred Qualifications</h2><p>Experience with rare-tool is useful.</p>"
        )),
        {"hard_gap_terms": ["rare-tool"]},
    )

    assert result.passed
    assert "criteria_passed:hard_gap_terms" in result.reasons
    assert set(result.notes) == {
        "informational_match:hard_gap_terms:preferred",
        "informational_match:hard_gap_terms:responsibilities",
    }
    assert "rare-tool" not in repr(result)


def test_hybrid_location_needs_hybrid_context_in_posting_content():
    allowed = {
        "allowed_locations": ["North City"],
        "hybrid_allowed_locations": ["South City"],
    }
    hybrid_job = make_job(
        location={"name": "South City"},
        content="<p>This position follows a hybrid work schedule.</p>",
    )
    remote_job = make_job(location={"name": "South City"}, content="<p>Work schedule details.</p>")

    assert evaluate_greenhouse_fit(hybrid_job, allowed).passed
    rejected = evaluate_greenhouse_fit(remote_job, allowed)
    assert not rejected.passed
    assert "criteria_unmatched:location.include" in rejected.reasons

    missing = evaluate_greenhouse_fit(
        make_job(location={"name": "South City"}), allowed
    )
    assert not missing.passed
    assert set(missing.reasons) == {
        "content_unavailable:hybrid_location",
        "content_unavailable:max_required_yoe",
        "content_unavailable:target_min_base",
    }


def test_hybrid_metadata_does_not_qualify_hybrid_location_without_content_marker():
    result = evaluate_greenhouse_fit(
        make_job(
            title="Hybrid Systems Builder",
            company_name="Hybrid Works",
            location={"name": "South City"},
            content="<p>Work schedule details.</p>",
        ),
        {
            "allowed_locations": ["North City"],
            "hybrid_allowed_locations": ["South City"],
        },
    )

    assert not result.passed
    assert "criteria_unmatched:location.include" in result.reasons


def test_active_content_filters_and_context_rules_fail_closed_without_content():
    result = evaluate_greenhouse_fit(
        make_job(title="Systems Builder", location="North City"),
        {
            "max_required_yoe": 5,
            "hard_gap_terms": ["secret-term"],
            "target_min_base": 100000,
        },
        context_rules={"sample_rule": {"anchors": ["credential"], "reject": True}},
    )

    assert not result.passed
    assert set(result.reasons) == {
        "content_unavailable:max_required_yoe",
        "content_unavailable:hard_gap_terms",
        "content_unavailable:target_min_base",
        "content_unavailable:context_rules",
    }
    assert "secret-term" not in repr(result)


def test_context_rules_reject_using_plain_text_from_html_without_value_diagnostics():
    result = evaluate_greenhouse_fit(
        make_job(content="<h2>Requirements</h2><p>credential-x is mandatory.</p>"),
        {},
        context_rules={
            "sample_rule": {
                "reject": True,
                "anchors": ["credential-x"],
                "required_context": ["mandatory"],
                "soft_context": [],
            }
        },
    )

    assert not result.passed
    assert "context_rules:rejected" in result.reasons
    assert "credential-x" not in repr(result)


def test_easy_apply_and_score_only_criteria_are_explicitly_non_blocking():
    result = evaluate_greenhouse_fit(
        make_job(
            title="Systems Builder",
            company_name="Sample Co",
            content="<p>Ordinary posting.</p>",
        ),
        {
            "require_easy_apply": True,
            "allowed_role_terms": ["systems builder"],
            "preferred_company_terms": ["sample co"],
        },
    )

    assert result.passed
    assert result.status == "pass_with_notes"
    assert set(result.notes) == {
        "ignored_non_blocking_criteria:require_easy_apply",
        "ignored_non_blocking_criteria:allowed_role_terms",
        "ignored_non_blocking_criteria:preferred_company_terms",
    }
    assert "systems builder" not in repr(result)


def test_unknown_active_criteria_fail_closed_without_echoing_values():
    result = evaluate_greenhouse_fit(
        make_job(content="<p>Ordinary posting.</p>"),
        {"unknown_filter": ["private-term"]},
    )

    assert not result.passed
    assert result.reasons == ("unsupported_active_criteria:unknown_filter",)
    assert "private-term" not in repr(result)


def test_invalid_content_type_fails_closed_for_content_dependent_rule():
    result = evaluate_greenhouse_fit(
        make_job(content={"unexpected": "shape"}), {"max_required_yoe": 4}
    )

    assert not result.passed
    assert set(result.reasons) == {
        "content_unavailable:max_required_yoe",
        "content_unavailable:target_min_base",
    }


def test_invalid_context_rules_fail_closed_without_echoing_rule_values():
    result = evaluate_greenhouse_fit(
        make_job(content="<p>Ordinary posting.</p>"),
        {},
        context_rules={"sample_rule": "private-context"},
    )

    assert not result.passed
    assert result.reasons == ("invalid_context_rules",)
    assert "private-context" not in repr(result)
