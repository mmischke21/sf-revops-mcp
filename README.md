# Salesforce RevOps MCP Server

An [MCP](https://modelcontextprotocol.io) server that gives Claude **purpose-built, read-only RevOps tools** for Salesforce. With a generic "run any query" connector, the AI has to work out the rules every time. This server builds the business rules into the tools, so pipeline hygiene, duplicate detection and lead quality checks run the same way on every request.

> Built by Michael Mischke, Salesforce Administrator.

## Tools

| Tool | What it does | RevOps use case |
|---|---|---|
| `pipeline_hygiene_report` | Flags open opps with past close dates, missing amounts, amount outliers, late-stage deals with no Next Step, early-stage deals closing within 14 days and exact duplicates. Totals past-due pipeline. | Forecast-call prep, pipeline reviews |
| `pipeline_summary` | Open pipeline by stage, plus won/lost and win rate over the last 12 months | Exec snapshot |
| `find_duplicate_accounts` | Groups Accounts by normalized name (ignores Inc/LLC/Corp and punctuation) or website domain. Suggests a master record and labels likely parent/subsidiary groups. | Data hygiene before routing and attribution |
| `lead_quality_audit` | Finds junk/test leads, invalid or personal emails, incomplete records and duplicates. Matches each Lead to an existing Account by email domain or company name. | Lead-to-account matching and routing QA |
| `run_soql` | Read-only SELECT queries (write statements are blocked, row count is capped) | Questions the other tools don't cover |

### Example prompts
- "Run a pipeline hygiene report and tell me the top 5 deals to fix before Friday's forecast call."
- "Which duplicate Accounts should I merge, and which record should survive?"
- "Audit our leads. Which ones should be routed to an existing Account owner?"

## Design choices
- **Read-only by design.** No tool can create, update or delete records, and `run_soql` accepts only SELECT.
- **Least privilege.** Connects as a dedicated integration user through the OAuth 2.0 Client Credentials flow, so Claude sees only what that user's permission set allows.
- **Business rules in plain Python.** All logic lives in `checks.py`, separate from the Salesforce API calls, which makes it easy to review and to unit test. Stage names, thresholds and free-email domains are constants at the top of that file.
- **Tested with known answers.** `tests/` holds a snapshot of a demo org and the expected result of each check.

## Setup

### 1. Salesforce: integration user and External Client App
1. Create an integration user with a **read-only** permission set: Read on Account, Opportunity and Lead, plus *API Enabled*.
2. In Setup, open **External Client App Manager**, click **New External Client App**, and name it `RevOps MCP Server`.
3. Enable OAuth:
   - **Callback URL:** `https://login.salesforce.com/services/oauth2/callback` (the Client Credentials flow doesn't use it, but the field is required)
   - **Scopes:** *Manage user data via APIs (api)*
   - Check **Enable Client Credentials Flow**
4. Save. In the app's **Policies** tab, set **Client Credentials Flow → Run As** to your integration user.
5. Copy the **Consumer Key** and **Consumer Secret**, and note your My Domain URL (Setup → My Domain).

### 2. Local install
```bash
git clone https://github.com/mmischke21/sf-revops-mcp.git && cd sf-revops-mcp
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env   # then fill in SF_DOMAIN, SF_CLIENT_ID, SF_CLIENT_SECRET
pytest                 # 24 tests, no Salesforce connection needed
```

### 3. Try it in the MCP Inspector
```bash
mcp dev src/sf_revops_mcp/server.py
```

### 4. Connect to Claude
**Claude Desktop:** go to Settings → Developer → Edit Config and add:
```json
{
  "mcpServers": {
    "salesforce-revops": {
      "command": "/ABSOLUTE/PATH/sf-revops-mcp/.venv/bin/sf-revops-mcp",
      "env": {
        "SF_DOMAIN": "https://yourdomain.my.salesforce.com",
        "SF_CLIENT_ID": "...",
        "SF_CLIENT_SECRET": "..."
      }
    }
  }
}
```
**Claude Code:**
```bash
claude mcp add salesforce-revops -- /ABSOLUTE/PATH/sf-revops-mcp/.venv/bin/sf-revops-mcp
```
(With Claude Code, credentials are read from `.env` in the project folder.)

Restart Claude, then ask: *"Run a pipeline hygiene report."*

## Project layout
```
src/sf_revops_mcp/
  server.py      MCP tool definitions (thin layer: query, then call checks)
  checks.py      Business rules: hygiene, duplicates, lead quality, matching
  salesforce.py  Client Credentials auth and token caching
tests/
  fixtures.py    Snapshot of the demo org
  test_checks.py Expected results for every check
```

## Roadmap
- Lead routing QA: compare each Lead's owner to the matched Account owner or territory rules
- Stage-aging analysis using `OpportunityHistory`
- Migrate to MCP Python SDK 2.x (`MCPServer`)
- Optional write-back tools (for example, a Task for the Opportunity owner) that require approval before running
