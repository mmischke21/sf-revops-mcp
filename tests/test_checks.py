from datetime import date

import pytest

from fixtures import ACCOUNTS, LEADS, OPPS, TODAY
from sf_revops_mcp import checks
from sf_revops_mcp.server import _SELECT_ONLY

AS_OF = date.fromisoformat(TODAY)


# --- normalization ----------------------------------------------------------
@pytest.mark.parametrize("raw,expected", [
    ("ACME Robotics Inc.", "acme robotics"),
    ("Acme Robotics, Inc", "acme robotics"),
    ("Summit Ridge Software LLC", "summit ridge software"),
    ("Northwind Health Systems", "northwind health"),
    ("Harbor & Pine Financial", "harbor & pine financial"),
])
def test_normalize_company(raw, expected):
    assert checks.normalize_company(raw) == expected


@pytest.mark.parametrize("raw,expected", [
    ("https://acmerobotics.com", "acmerobotics.com"),
    ("www.acmerobotics.com", "acmerobotics.com"),
    ("http://www.uos.com/about", "uos.com"),
    ("", ""),
    (None, ""),
])
def test_normalize_domain(raw, expected):
    assert checks.normalize_domain(raw) == expected


# --- pipeline hygiene -------------------------------------------------------
@pytest.fixture(scope="module")
def hygiene():
    return checks.pipeline_hygiene(OPPS, AS_OF)


def test_hygiene_counts(hygiene):
    assert hygiene["open_opportunities"] == 56
    assert hygiene["counts"] == {
        "past_close_date": 23,
        "late_stage_no_next_step": 10,
        "missing_amount": 7,
        "amount_outlier": 2,
        "early_stage_closing_soon": 4,
    }


def test_past_due_amount(hygiene):
    assert hygiene["past_due_pipeline_amount"] == 4_031_000


def test_outliers_are_the_planted_ones(hygiene):
    amounts = sorted(o["Amount"] for o in hygiene["issues"]["amount_outlier"])
    assert amounts == [1, 12_500_000]


def test_days_overdue(hygiene):
    oldest = max(hygiene["issues"]["past_close_date"], key=lambda o: o["days_overdue"])
    assert oldest["Name"] == "GenePoint - Expansion Seats - FY26"
    assert oldest["days_overdue"] == 117


def test_duplicate_opportunity():
    dupes = checks.duplicate_opportunities(OPPS)
    assert len(dupes) == 1
    assert dupes[0]["name"] == "Express - Expansion Seats - FY26"
    assert dupes[0]["amount"] == 21_000


# --- account duplicates -----------------------------------------------------
@pytest.fixture(scope="module")
def dup_accounts():
    return {c["suggested_master"]: c for c in checks.duplicate_accounts(ACCOUNTS)}


def test_duplicate_account_groups(dup_accounts):
    assert set(dup_accounts) == {
        "Acme Robotics", "Northwind Health", "Summit Ridge Software",
        "Keystone Manufacturing", "United Oil & Gas Corp.",
    }
    assert len(dup_accounts["Acme Robotics"]["accounts"]) == 3


def test_confidence_labels(dup_accounts):
    assert dup_accounts["Acme Robotics"]["confidence"] == "high"
    assert dup_accounts["United Oil & Gas Corp."]["confidence"].startswith("review")


# --- lead quality -----------------------------------------------------------
@pytest.fixture(scope="module")
def leads():
    return checks.lead_quality(LEADS, ACCOUNTS)


def _last_names(rows):
    return sorted(r["LastName"] for r in rows)


def test_lead_issues(leads):
    i = leads["issues"]
    assert _last_names(i["junk_or_test"]) == ["Test"]
    assert _last_names(i["invalid_email"]) == ["Brooks", "Kim"]
    assert _last_names(i["personal_email_domain"]) == ["Clark"]
    assert _last_names(i["missing_email"]) == ["Becker"]


def test_duplicate_leads(leads):
    assert len(leads["duplicates"]) == 1
    assert {r["Company"] for r in leads["duplicates"][0]} == {"Acme Robotics", "ACME Robotics Inc"}


def test_lead_matches_most_complete_account(leads):
    m = {x["lead"]: x for x in leads["lead_to_account_matches"]}
    assert m["Priya Shah"]["matched_account"] == "Acme Robotics"
    assert m["Priya Shah"]["matched_on"] == "email_domain"
    assert m["Noah Fischer"]["matched_account"] == "Pyramid Construction Inc."
    assert "Ethan Clark" not in m  # gmail lead must not match anything


# --- safety -----------------------------------------------------------------
@pytest.mark.parametrize("q,ok", [
    ("SELECT Id FROM Account", True),
    ("  select Name from Lead", True),
    ("DELETE FROM Account", False),
    ("update Account set Name='x'", False),
])
def test_run_soql_is_select_only(q, ok):
    assert bool(_SELECT_ONLY.match(q)) is ok
