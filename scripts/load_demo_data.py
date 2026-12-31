"""Load or reset the demo data in a Developer Edition org.

Uses the snapshot in tests/fixtures.py and moves every close date forward, so
the hygiene checks find the same problems today that they found when the
snapshot was taken.

Preview (changes nothing):
    python scripts/load_demo_data.py --org revops --user you@example.com
Write to the org:
    python scripts/load_demo_data.py --org revops --user you@example.com --apply

It logs in through the Salesforce CLI, so the MCP server stays read-only.
Safe to run again: it adds what is missing and resets what has drifted. It
never deletes records and never touches closed opportunities.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tests")]

import fixtures  # noqa: E402
from sf_revops_mcp import checks  # noqa: E402

API = "services/data/v67.0"
ACCOUNT_FIELDS = ("Name", "Website", "Industry", "BillingState")
OPP_FIELDS = ("StageName", "Amount", "CloseDate", "NextStep")
LEAD_FIELDS = ("FirstName", "LastName", "Company", "Email", "Phone", "Industry", "LeadSource", "State")


# --- Salesforce CLI ---------------------------------------------------------
def sf(*args: str) -> dict:
    """Run a Salesforce CLI command and return its JSON result."""
    proc = subprocess.run(["sf", *args, "--json"], capture_output=True, text=True)
    try:
        out = json.loads(proc.stdout)
    except json.JSONDecodeError:
        sys.exit(f"sf {args[0]} {args[1]} failed: {proc.stderr.strip()[:500]}")
    if "result" not in out:
        sys.exit(f"sf {args[0]} {args[1]} failed: {out.get('message', 'unknown error')}")
    return out["result"]


def query(org: str, soql: str) -> list[dict]:
    return sf("data", "query", "--target-org", org, "--query", soql)["records"]


def write(org: str, method: str, sobject: str, rows: list[dict]) -> list[str | None]:
    """Create (POST) or update (PATCH) up to 200 records. Returns their Ids."""
    if not rows:
        return []
    body = {"allOrNone": False, "records": [{"attributes": {"type": sobject}, **r} for r in rows]}
    res = sf(
        "api", "request", "rest", f"{API}/composite/sobjects", "--target-org", org, "--method", method,
        "--header", "Content-Type: application/json",
        # The demo needs duplicates, so save them even if a duplicate rule warns.
        "--header", "Sforce-Duplicate-Rule-Header: allowSave=true",
        "--body", json.dumps(body),
    )
    if res["statusCode"] >= 400:
        sys.exit(f"{sobject} {method} failed: {json.dumps(res['body'])[:500]}")
    for row, r in zip(rows, res["body"]):
        if not r["success"]:
            print(f"  FAILED {sobject} {row.get('Name') or row.get('LastName')}: {r['errors']}")
    return [r.get("id") if r["success"] else None for r in res["body"]]


# --- What should be in the org ----------------------------------------------
def shifted_opps(today: date) -> list[dict]:
    shift = today - date.fromisoformat(fixtures.TODAY)
    return [
        {**o, "CloseDate": (date.fromisoformat(o["CloseDate"]) + shift).isoformat()}
        for o in fixtures.OPPS
    ]


def loadable_leads() -> list[dict]:
    """Skip the leads whose emails Salesforce itself rejects as invalid."""
    return [l for l in fixtures.LEADS if not l["Email"] or checks.EMAIL_RE.match(l["Email"])]


def split(wanted: list[dict], existing: list[dict], key) -> tuple[list[dict], list[tuple[dict, dict]], list[dict]]:
    """Pair wanted records with existing ones. Returns (missing, pairs, extra)."""
    pool: dict = defaultdict(list)
    for e in existing:
        pool[key(e)].append(e)
    missing, pairs = [], []
    for w in wanted:
        if pool[key(w)]:
            pairs.append((w, pool[key(w)].pop(0)))
        else:
            missing.append(w)
    return missing, pairs, [e for rest in pool.values() for e in rest]


def read_org(org: str) -> tuple[list[dict], list[dict], list[dict]]:
    accounts = query(org, "SELECT Id, Name, Website, Industry, BillingState FROM Account ORDER BY CreatedDate, Id")
    opps = query(
        org,
        "SELECT Id, Name, Account.Name, StageName, Amount, CloseDate, NextStep, IsClosed "
        "FROM Opportunity WHERE IsClosed = false ORDER BY CreatedDate, Id",
    )
    leads = query(
        org,
        "SELECT Id, FirstName, LastName, Company, Email, Phone, Industry, LeadSource, State "
        "FROM Lead WHERE IsConverted = false ORDER BY CreatedDate, Id",
    )
    return accounts, opps, leads


def summary(accounts: list[dict], opps: list[dict], leads: list[dict], today: date) -> dict:
    h = checks.pipeline_hygiene(opps, today)
    return {
        "open opportunities": h["open_opportunities"],
        "flagged opportunities": h["flagged_opportunities"],
        "past-due pipeline": f"${h['past_due_pipeline_amount']:,.0f}",
        **{k.replace("_", " "): v for k, v in sorted(h["counts"].items())},
        "duplicate opportunities": len(checks.duplicate_opportunities(opps)),
        "duplicate account groups": len(checks.duplicate_accounts(accounts)),
        "open leads": len(leads),
        "duplicate lead groups": checks.lead_quality(leads)["counts"]["duplicate_groups"],
    }


# --- Main -------------------------------------------------------------------
def check_org(org: str, user: str) -> None:
    actual = sf("org", "display", "--target-org", org)["username"]
    if actual != user:
        sys.exit(f"Stopped: '{org}' is {actual}, not {user}. Nothing was changed.")
    if query(org, "SELECT OrganizationType FROM Organization")[0]["OrganizationType"] != "Developer Edition":
        sys.exit("Stopped: this is not a Developer Edition org. Nothing was changed.")
    if query(org, "SELECT QualifiedApiName FROM EntityDefinition WHERE QualifiedApiName = 'npe01__OppPayment__c'"):
        sys.exit("Stopped: NPSP is installed in this org. Nothing was changed.")
    print(f"Org: {org} ({actual})")


def main() -> None:
    p = argparse.ArgumentParser(description="Load or reset the demo data in a Developer Edition org.")
    p.add_argument("--org", required=True, help="Salesforce CLI alias")
    p.add_argument("--user", required=True, help="username you expect that alias to be; stops if it differs")
    p.add_argument("--apply", action="store_true", help="write to the org (default is a preview)")
    args = p.parse_args()
    today = date.today()

    check_org(args.org, args.user)
    accounts, opps, leads = read_org(args.org)

    want_opps, want_leads = shifted_opps(today), loadable_leads()
    new_accounts, _, extra_accounts = split(fixtures.ACCOUNTS, accounts, lambda a: a["Name"])
    new_opps, kept_opps, extra_opps = split(
        want_opps, opps, lambda o: ((o.get("Account") or {}).get("Name"), o["Name"])
    )
    new_leads, _, extra_leads = split(
        want_leads, leads, lambda l: (l["FirstName"], l["LastName"], l["Company"])
    )
    updates = [
        {"id": have["Id"], **{f: want[f] for f in OPP_FIELDS}}
        for want, have in kept_opps
        if any(want[f] != have[f] for f in OPP_FIELDS)
    ]

    print(f"Accounts:      {len(new_accounts)} to add")
    print(f"Opportunities: {len(new_opps)} to add, {len(updates)} open ones to reset")
    print(f"Leads:         {len(new_leads)} to add")
    for label, extra in (("accounts", extra_accounts), ("open opportunities", extra_opps), ("open leads", extra_leads)):
        if extra:
            print(f"Note: {len(extra)} other {label} already here. Left alone, so totals will be higher than the snapshot.")

    if not args.apply:
        print("\nPreview only. Nothing was changed. Add --apply to write to the org.")
        return

    write(args.org, "POST", "Account", [{f: a[f] for f in ACCOUNT_FIELDS} for a in new_accounts])
    ids: dict[str, str] = {}
    for a in read_org(args.org)[0]:
        ids.setdefault(a["Name"], a["Id"])
    lost = {o["Account"]["Name"] for o in new_opps} - ids.keys()
    if lost:
        sys.exit(f"Stopped before opportunities: accounts not found: {sorted(lost)}")
    write(args.org, "POST", "Opportunity", [
        {"Name": o["Name"], "AccountId": ids[o["Account"]["Name"]], **{f: o[f] for f in OPP_FIELDS}} for o in new_opps
    ])
    write(args.org, "PATCH", "Opportunity", updates)
    write(args.org, "POST", "Lead", [{f: l[f] for f in LEAD_FIELDS} for l in new_leads])

    expected = summary(fixtures.ACCOUNTS, want_opps, want_leads, today)
    actual = summary(*read_org(args.org), today)
    print(f"\n{'Check':<28}{'Snapshot':>14}{'Org now':>14}")
    for k in expected | actual:
        e, a = expected.get(k, 0), actual.get(k, 0)
        print(f"{k:<28}{e:>14}{a:>14}{'' if e == a else '   <- differs'}")


if __name__ == "__main__":
    main()
