"""Salesforce connection using the OAuth 2.0 Client Credentials flow.

Credentials come from environment variables (or a local .env file):
  SF_DOMAIN         https://yourdomain.my.salesforce.com
  SF_CLIENT_ID      Consumer Key of the External Client App
  SF_CLIENT_SECRET  Consumer Secret of the External Client App
"""

from __future__ import annotations

import os
import time

import requests
from dotenv import load_dotenv
from simple_salesforce import Salesforce

load_dotenv()

_cache: dict = {"sf": None, "expires": 0.0}
TOKEN_TTL_SECONDS = 50 * 60  # refresh a little before the typical session timeout


def _env(name: str) -> str:
    value = os.environ.get(name, "").strip()
    if not value:
        raise RuntimeError(f"Missing environment variable {name}. See .env.example.")
    return value


def get_client() -> Salesforce:
    """Return a cached Salesforce client, fetching a new token when needed."""
    if _cache["sf"] and time.time() < _cache["expires"]:
        return _cache["sf"]

    domain = _env("SF_DOMAIN").rstrip("/")
    resp = requests.post(
        f"{domain}/services/oauth2/token",
        data={
            "grant_type": "client_credentials",
            "client_id": _env("SF_CLIENT_ID"),
            "client_secret": _env("SF_CLIENT_SECRET"),
        },
        timeout=30,
    )
    if resp.status_code != 200:
        raise RuntimeError(f"Salesforce auth failed ({resp.status_code}): {resp.text}")
    token = resp.json()

    _cache["sf"] = Salesforce(instance_url=token["instance_url"], session_id=token["access_token"])
    _cache["expires"] = time.time() + TOKEN_TTL_SECONDS
    return _cache["sf"]


def query_all(soql: str) -> list[dict]:
    return get_client().query_all(soql)["records"]
