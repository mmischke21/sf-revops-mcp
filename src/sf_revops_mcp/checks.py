"""Pure RevOps check logic.

Nothing in this module talks to Salesforce. Each function takes plain lists of
record dicts (the shape simple-salesforce returns) and returns findings. That
keeps the business rules easy to read, easy to change and easy to unit test.
"""

from __future__ import annotations

import re
import statistics
from collections import defaultdict
from datetime import date, timedelta
from urllib.parse import urlparse

# ---------------------------------------------------------------------------
# Configuration: adjust these to match your org's sales process
# ---------------------------------------------------------------------------
EARLY_STAGES = {"Prospecting", "Qualification"}
LATE_STAGES = {"Perception Analysis", "Proposal/Price Quote", "Negotiation/Review"}
EARLY_STAGE_CLOSE_WINDOW_DAYS = 14
MIN_REASONABLE_AMOUNT = 1_000
OUTLIER_MULTIPLIER = 10  # flag amounts > N x the median open amount

FREE_EMAIL_DOMAINS = {
    "gmail.com", "yahoo.com", "hotmail.com", "outlook.com", "aol.com",
    "icloud.com", "me.com", "proton.me", "protonmail.com", "live.com",
}
JUNK_PATTERNS = re.compile(r"^(test|asdf|xxx|none|n/?a|sample|fake)$", re.I)
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$")
COMPANY_SUFFIXES = re.compile(
    r"\b(inc|incorporated|llc|ltd|limited|corp|corporation|co|company|plc|gmbh|group|systems)\b\.?",
    re.I,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def _d(value: str | None) -> date | None:
    return date.fromisoformat(value[:10]) if value else None


def _owner(rec: dict) -> str | None:
    owner = rec.get("Owner") or {}
    return owner.get("Name") if isinstance(owner, dict) else None


def _slim(rec: dict, *fields: str) -> dict:
    out = {f: rec.get(f) for f in fields}
    if "Owner" in fields:
        out["Owner"] = _owner(rec)
    if "Account" in fields:
        acct = rec.get("Account") or {}
        out["Account"] = acct.get("Name") if isinstance(acct, dict) else None
    return out


def normalize_company(name: str | None) -> str:
    """'ACME Robotics, Inc.' -> 'acme robotics'"""
    if not name:
        return ""
    n = COMPANY_SUFFIXES.sub(" ", name.lower())
    n = re.sub(r"[^a-z0-9& ]", " ", n)
    return re.sub(r"\s+", " ", n).strip()


def normalize_domain(website: str | None) -> str:
    """'https://www.AcmeRobotics.com/about' -> 'acmerobotics.com'"""
    if not website or not website.strip():
        return ""
    w = website.strip().lower()
    if "://" not in w:
        w = "http://" + w
    host = urlparse(w).hostname or ""
    return host[4:] if host.startswith("www.") else host


# ---------------------------------------------------------------------------
# Pipeline hygiene
# ---------------------------------------------------------------------------
def pipeline_hygiene(opps: list[dict], today: date | None = None) -> dict:
    """Flag open opportunities with common forecast-risk problems."""
    today = today or date.today()
    open_opps = [o for o in opps if not o.get("IsClosed")]
    amounts = [o["Amount"] for o in open_opps if o.get("Amount")]
    median = statistics.median(amounts) if amounts else 0

    issues: dict[str, list[dict]] = defaultdict(list)
    fields = ("Id", "Name", "Account", "StageName", "Amount", "CloseDate", "NextStep", "Owner")

    for o in open_opps:
        close = _d(o.get("CloseDate"))
        stage = o.get("StageName")
        amount = o.get("Amount")
        row = _slim(o, *fields)

        if close and close < today:
            issues["past_close_date"].append({**row, "days_overdue": (today - close).days})
        if amount in (None, 0):
            issues["missing_amount"].append(row)
        elif amount < MIN_REASONABLE_AMOUNT or (median and amount > OUTLIER_MULTIPLIER * median):
            issues["amount_outlier"].append({**row, "median_open_amount": median})
        if stage in LATE_STAGES and not (o.get("NextStep") or "").strip():
            issues["late_stage_no_next_step"].append(row)
        if (
            stage in EARLY_STAGES
            and close
            and today <= close <= today + timedelta(days=EARLY_STAGE_CLOSE_WINDOW_DAYS)
        ):
            issues["early_stage_closing_soon"].append(row)

    at_risk = sum((r.get("Amount") or 0) for r in issues["past_close_date"])
    flagged_ids = {r["Id"] for rows in issues.values() for r in rows}
    return {
        "as_of": today.isoformat(),
        "open_opportunities": len(open_opps),
        "flagged_opportunities": len(flagged_ids),
        "past_due_pipeline_amount": at_risk,
        "counts": {k: len(v) for k, v in issues.items()},
        "issues": dict(issues),
    }


def duplicate_opportunities(opps: list[dict]) -> list[dict]:
    """Same account + same name + same amount = likely duplicate."""
    groups: dict[tuple, list[dict]] = defaultdict(list)
    for o in opps:
        acct = (o.get("Account") or {}).get("Name") if isinstance(o.get("Account"), dict) else o.get("AccountId")
        key = (acct, (o.get("Name") or "").strip().lower(), o.get("Amount"))
        groups[key].append(o)
    return [
        {
            "account": k[0],
            "name": v[0].get("Name"),
            "amount": k[2],
            "records": [_slim(r, "Id", "StageName", "CloseDate") for r in v],
        }
        for k, v in groups.items()
        if len(v) > 1
    ]


# ---------------------------------------------------------------------------
# Account duplicates
# ---------------------------------------------------------------------------
def duplicate_accounts(accounts: list[dict]) -> list[dict]:
    """Cluster accounts that share a normalized name OR a website domain."""
    parent = {a["Id"]: a["Id"] for a in accounts}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        parent[find(a)] = find(b)

    by_name: dict[str, list[str]] = defaultdict(list)
    by_domain: dict[str, list[str]] = defaultdict(list)
    for a in accounts:
        if n := normalize_company(a.get("Name")):
            by_name[n].append(a["Id"])
        if d := normalize_domain(a.get("Website")):
            by_domain[d].append(a["Id"])
    for ids in list(by_name.values()) + list(by_domain.values()):
        for other in ids[1:]:
            union(ids[0], other)

    clusters: dict[str, list[dict]] = defaultdict(list)
    for a in accounts:
        clusters[find(a["Id"])].append(a)

    result = []
    for members in clusters.values():
        if len(members) < 2:
            continue
        domains = {normalize_domain(m.get("Website")) for m in members} - {""}
        names = {normalize_company(m.get("Name")) for m in members}
        same_name = len(names) == 1
        result.append({
            "matched_on": [r for r, ok in (("name", same_name), ("domain", bool(domains) and len(domains) == 1)) if ok]
            or ["name_or_domain"],
            # Same domain but different names is often a parent/subsidiary, not a true duplicate.
            "confidence": "high" if same_name else "review: possible parent/subsidiary",
            "suggested_master": max(members, key=_completeness)["Name"],
            "accounts": [_slim(m, "Id", "Name", "Website", "Industry", "BillingState", "CreatedDate") for m in members],
        })
    return sorted(result, key=lambda c: -len(c["accounts"]))


def _completeness(rec: dict) -> int:
    """Score how filled-in a record is, used to suggest the surviving record."""
    return sum(1 for k, v in rec.items() if k != "attributes" and v not in (None, "", 0))


# ---------------------------------------------------------------------------
# Lead quality
# ---------------------------------------------------------------------------
def lead_quality(leads: list[dict], accounts: list[dict] | None = None) -> dict:
    """Flag junk, incomplete and duplicate leads, and match leads to accounts."""
    issues: dict[str, list[dict]] = defaultdict(list)
    fields = ("Id", "FirstName", "LastName", "Company", "Email", "Status", "LeadSource", "Industry")

    for l in leads:
        row = _slim(l, *fields)
        email = (l.get("Email") or "").strip()
        domain = email.split("@")[-1].lower() if "@" in email else ""

        if any(JUNK_PATTERNS.match((l.get(f) or "").strip()) for f in ("FirstName", "LastName", "Company")):
            issues["junk_or_test"].append(row)
        if not email:
            issues["missing_email"].append(row)
        elif not EMAIL_RE.match(email):
            issues["invalid_email"].append(row)
        elif domain in FREE_EMAIL_DOMAINS:
            issues["personal_email_domain"].append(row)
        missing = [f for f in ("Industry", "LeadSource", "Phone", "State") if not l.get(f)]
        if len(missing) >= 2:
            issues["incomplete"].append({**row, "missing_fields": missing})

    # duplicates: same person name at the same normalized company
    groups: dict[tuple, list[dict]] = defaultdict(list)
    for l in leads:
        key = (
            (l.get("FirstName") or "").strip().lower(),
            (l.get("LastName") or "").strip().lower(),
            normalize_company(l.get("Company")),
        )
        if key[1]:
            groups[key].append(l)
    dupes = [[_slim(r, *fields) for r in g] for g in groups.values() if len(g) > 1]

    # lead-to-account matching (by email domain, then by company name)
    matches = []
    if accounts:
        # When several accounts share a domain/name, prefer the most complete one.
        # Ties go to the earliest record, matching duplicate_accounts' suggested master.
        ranked = [a for _, a in sorted(enumerate(accounts), key=lambda p: (_completeness(p[1]), -p[0]))]
        acct_by_domain = {normalize_domain(a.get("Website")): a for a in ranked if a.get("Website")}
        acct_by_name = {normalize_company(a.get("Name")): a for a in ranked}
        for l in leads:
            email = l.get("Email") or ""
            dom = email.split("@")[-1].lower() if "@" in email else ""
            acct = acct_by_domain.get(dom) or acct_by_name.get(normalize_company(l.get("Company")))
            if acct:
                matches.append({
                    "lead": f"{l.get('FirstName', '')} {l.get('LastName', '')}".strip(),
                    "lead_company": l.get("Company"),
                    "matched_account": acct.get("Name"),
                    "account_id": acct.get("Id"),
                    "matched_on": "email_domain" if dom and dom in acct_by_domain else "company_name",
                })

    return {
        "total_leads": len(leads),
        "counts": {**{k: len(v) for k, v in issues.items()}, "duplicate_groups": len(dupes)},
        "issues": dict(issues),
        "duplicates": dupes,
        "lead_to_account_matches": matches,
    }
