"""Salesforce RevOps MCP server.

Gives Claude a small set of purpose-built, read-only RevOps tools instead of
raw database access, so the same checks run the same way every time.
"""

from __future__ import annotations

import re

from mcp.server.fastmcp import FastMCP
from simple_salesforce import format_soql

from . import checks
from .salesforce import query_all

mcp = FastMCP("salesforce-revops")

OPP_FIELDS = (
    "Id, Name, Account.Name, StageName, Amount, CloseDate, NextStep, "
    "IsClosed, IsWon, Owner.Name, LastModifiedDate"
)


@mcp.tool()
def pipeline_hygiene_report(owner_name: str = "") -> dict:
    """Audit open opportunities for forecast risk.

    Flags: close date in the past, missing amount, suspicious amount outliers,
    late-stage deals with no Next Step, and early-stage deals closing within
    14 days. Also returns the total past-due pipeline amount.

    Args:
        owner_name: Optional. Only check opportunities owned by this user.
    """
    soql = f"SELECT {OPP_FIELDS} FROM Opportunity WHERE IsClosed = false"
    if owner_name:
        soql += format_soql(" AND Owner.Name = {}", owner_name)
    opps = query_all(soql)
    report = checks.pipeline_hygiene(opps)
    report["duplicate_opportunities"] = checks.duplicate_opportunities(opps)
    report["counts"]["duplicate_opportunities"] = len(report["duplicate_opportunities"])
    return report


@mcp.tool()
def pipeline_summary() -> dict:
    """Summarize open pipeline by stage (count and total amount) plus
    closed won/lost totals for the last 12 months."""
    by_stage = query_all(
        "SELECT StageName, COUNT(Id) n, SUM(Amount) total FROM Opportunity "
        "WHERE IsClosed = false GROUP BY StageName ORDER BY SUM(Amount) DESC NULLS LAST"
    )
    closed = query_all(
        "SELECT IsWon, COUNT(Id) n, SUM(Amount) total FROM Opportunity "
        "WHERE IsClosed = true AND CloseDate = LAST_N_DAYS:365 GROUP BY IsWon"
    )
    won = next((r for r in closed if r["IsWon"]), {"n": 0, "total": 0})
    lost = next((r for r in closed if not r["IsWon"]), {"n": 0, "total": 0})
    decided = (won["n"] or 0) + (lost["n"] or 0)
    return {
        "open_by_stage": [
            {"stage": r["StageName"], "count": r["n"], "amount": r["total"] or 0} for r in by_stage
        ],
        "last_12_months": {
            "won_count": won["n"],
            "won_amount": won["total"] or 0,
            "lost_count": lost["n"],
            "lost_amount": lost["total"] or 0,
            "win_rate_by_count": round(won["n"] / decided, 3) if decided else None,
        },
    }


@mcp.tool()
def find_duplicate_accounts() -> list[dict]:
    """Find likely duplicate Accounts by normalized company name
    (ignoring Inc/LLC/Corp and punctuation) or matching website domain.
    Suggests the most complete record in each group as the master."""
    accounts = query_all(
        "SELECT Id, Name, Website, Industry, Type, BillingState, Phone, "
        "NumberOfEmployees, AnnualRevenue, CreatedDate FROM Account"
    )
    return checks.duplicate_accounts(accounts)


@mcp.tool()
def lead_quality_audit() -> dict:
    """Audit Leads for junk/test records, invalid or personal email addresses,
    missing key fields and duplicates. Also matches Leads to existing Accounts
    by email domain or company name (useful for lead-to-account routing)."""
    leads = query_all(
        "SELECT Id, FirstName, LastName, Company, Email, Phone, Industry, "
        "LeadSource, Status, State, Country FROM Lead WHERE IsConverted = false"
    )
    accounts = query_all("SELECT Id, Name, Website FROM Account")
    return checks.lead_quality(leads, accounts)


_SELECT_ONLY = re.compile(r"^\s*select\s", re.I)


@mcp.tool()
def run_soql(query: str, max_rows: int = 200) -> list[dict]:
    """Run a read-only SOQL SELECT query for questions the other tools
    don't cover. Results are capped at max_rows (default 200)."""
    if not _SELECT_ONLY.match(query):
        raise ValueError("Only SELECT queries are allowed.")
    if not re.search(r"\blimit\s+\d+", query, re.I):
        query = f"{query.rstrip().rstrip(';')} LIMIT {int(max_rows)}"
    rows = query_all(query)[: int(max_rows)]
    for r in rows:
        r.pop("attributes", None)
    return rows


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
