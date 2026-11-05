import pytest

from greenhouse_apply_assistant import client
from greenhouse_apply_assistant import cli
from greenhouse_apply_assistant import discovery


SEED_URL = "https://boards.greenhouse.io/acme/jobs/1"
GOOD_CONTENT = "Requires 5 years. Base salary $200,000."


def make_job(job_id, *, company="Acme", content=GOOD_CONTENT):
    return client.GreenhouseJob(
        board_token="acme",
        job_id=job_id,
        job_url=f"https://boards.greenhouse.io/acme/jobs/{job_id}",
        questions=(),
        payload={
            "id": job_id,
            "title": "Synthetic Engineer",
            "company_name": company,
            "location": {"name": "Remote"},
            "content": content,
        },
    )


def listing_job(job_id, *, content=GOOD_CONTENT, **overrides):
    job = {
        "id": job_id,
        "internal_job_id": job_id + 10000,
        "title": "Synthetic Engineer",
        "absolute_url": f"https://boards.greenhouse.io/acme/jobs/{job_id}",
        "location": {"name": "Remote"},
        "content": content,
    }
    job.update(overrides)
    return job


def stub_board(monkeypatch, jobs, total=None, detail=None):
    monkeypatch.setattr(
        discovery,
        "fetch_greenhouse_job",
        detail or (lambda url: make_job(1)),
    )
    monkeypatch.setattr(
        discovery,
        "fetch_greenhouse_board_jobs",
        lambda _token: client.GreenhouseBoardJobs(
            tuple(jobs), len(jobs) if total is None else total
        ),
    )


def test_search_excludes_prospects_and_unclassified(monkeypatch):
    stub_board(
        monkeypatch,
        [
            listing_job(1, internal_job_id=None),
            listing_job(2, internal_job_id=0),
            listing_job(3),
        ],
    )
    search = discovery.search_board(SEED_URL)
    assert [job.job_id for job in search.candidates] == [3]
    assert (search.total, search.prospects, search.unclassified) == (3, 1, 1)


@pytest.mark.parametrize(
    "override",
    [
        {"absolute_url": "https://boards.greenhouse.io/other/jobs/2"},
        {"absolute_url": "https://evil.example/acme/jobs/2"},
        {"id": 0},
        {"id": True},
        {"id": None},
    ],
)
def test_search_rejects_bad_listing_identity(monkeypatch, override):
    stub_board(monkeypatch, [listing_job(2, **override)])
    with pytest.raises(discovery.DiscoveryError) as error:
        discovery.search_board(SEED_URL)
    assert error.value.code == "invalid_listing_job"


def test_search_rejects_incomplete_listing(monkeypatch):
    stub_board(monkeypatch, [listing_job(2)], total=2)
    with pytest.raises(discovery.DiscoveryError, match="incomplete_board_listing"):
        discovery.search_board(SEED_URL)


def test_filter_counts_matches_and_rejections(monkeypatch):
    stub_board(monkeypatch, [listing_job(1), listing_job(2, content="")])
    search = discovery.search_board(SEED_URL)
    result = discovery.filter_board(search, {"title": {"include": ["synthetic"]}}, {})
    assert [job.job_id for job, _ in result.matches] == [1]
    assert result.rejected == 1


def test_filter_fetches_detail_only_when_content_missing(monkeypatch):
    calls = []

    def detail(url):
        calls.append(url)
        return make_job(1) if url == SEED_URL else make_job(2, company="Other")

    stub_board(monkeypatch, [listing_job(2, content="")], detail=detail)
    search = discovery.search_board(SEED_URL)
    assert calls == [SEED_URL]
    result = discovery.filter_board(search, {"title": {"include": ["synthetic"]}}, {})
    assert calls == [SEED_URL, "https://boards.greenhouse.io/acme/jobs/2"]
    assert [job.payload["company_name"] for job, _ in result.matches] == ["Acme"]


def test_filter_counts_unavailable_detail_as_rejection(monkeypatch):
    def detail(url):
        if url == SEED_URL:
            return make_job(1)
        raise client.FetchError("private raw response marker")

    stub_board(monkeypatch, [listing_job(2, content="")], detail=detail)
    search = discovery.search_board(SEED_URL)
    result = discovery.filter_board(search, {}, {})
    assert result.matches == ()
    assert result.rejected == 1
    assert result.rejection_reason_counts == {"detail_unavailable": 1}


def test_cli_discover_search_table_and_out_file(monkeypatch, capsys, tmp_path):
    monkeypatch.setattr(cli, "PROJECT_ROOT", tmp_path)
    stub_board(
        monkeypatch,
        [listing_job(1, content="private body"), listing_job(2, internal_job_id=None)],
    )
    out = tmp_path / "out" / "discover.md"
    assert cli.main(["discover", SEED_URL, "--out", str(out)]) == 0
    output = capsys.readouterr().out
    assert output.splitlines()[0] == "| # | Title | Location | URL |"
    assert "| 1 | Synthetic Engineer | Remote | https://boards.greenhouse.io/acme/jobs/1 |" in output
    assert output.rstrip().endswith("(listing total 2; 1 prospect and 0 unclassified excluded)")
    assert "private body" not in output
    assert out.read_text(encoding="utf-8") == output


def test_cli_discovery_error_does_not_echo_chained_api_error(monkeypatch, capsys):
    def fail(*_args, **_kwargs):
        try:
            raise RuntimeError("raw private response marker")
        except RuntimeError as exc:
            raise discovery.DiscoveryError("board_listing_unavailable") from exc

    monkeypatch.setattr(cli, "search_board", fail)
    assert cli.main(["discover", SEED_URL]) == 2
    diagnostic = capsys.readouterr().err
    assert "board_listing_unavailable" in diagnostic
    assert "raw private response marker" not in diagnostic
