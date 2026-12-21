"""openFDA drug enforcement (recall) lookup."""
import os
import re

import httpx

URL = "https://api.fda.gov/drug/enforcement.json"
LIMIT = 100


def _query(client: httpx.Client, search: str) -> tuple[list[dict], bool]:
    params = {"search": search, "limit": LIMIT}
    if os.getenv("OPENFDA_API_KEY"):
        params["api_key"] = os.environ["OPENFDA_API_KEY"]
    r = client.get(URL, params=params)
    if r.status_code == 404:  # openFDA answers 404 for "no matches"
        return [], True
    r.raise_for_status()
    body = r.json()
    total = body.get("meta", {}).get("results", {}).get("total", 0)
    return body.get("results", []), total <= LIMIT


def _clean(term: str) -> str:
    return re.sub(r"[^A-Za-z0-9 \-]", " ", term).strip()


def search(product_name: str, lot: str) -> tuple[list[dict], bool]:
    """Return (records, complete). complete=False means results were truncated."""
    with httpx.Client(timeout=30) as c:
        by_lot, a = _query(c, f'code_info:"{_clean(lot)}"')
        by_name, b = _query(c, f'product_description:"{_clean(product_name)}"')
    merged = {r.get("recall_number", str(i)): r for i, r in enumerate(by_lot + by_name)}
    return list(merged.values()), a and b
