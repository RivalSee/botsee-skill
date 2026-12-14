#!/usr/bin/env python3
"""Pull Google Search Console data and rank pages worth editing.

Picks "striking distance" pages: average position 4-20 with enough impressions
that a copy change could move them. Prints JSON keyed by property, with each
page's top queries. With --site-map, each page also gets the local repo that
serves it (longest matching URL prefix; "www." ignored; null if unmapped).

Auth: uses GSC_ACCESS_TOKEN if set, otherwise
`gcloud auth application-default print-access-token`. One-time setup:
  gcloud auth application-default login \\
    --scopes=https://www.googleapis.com/auth/webmasters.readonly,https://www.googleapis.com/auth/cloud-platform
With a gcloud user login, also set GSC_QUOTA_PROJECT to a Google Cloud project ID
that has the Search Console API enabled:
  gcloud services enable searchconsole.googleapis.com --project=<project-id>
"""

import argparse
from datetime import date, timedelta
import json
import os
from pathlib import Path
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request

SITES_API = "https://www.googleapis.com/webmasters/v3/sites"
MIN_POSITION, MAX_POSITION = 4.0, 20.0
GSC_LAG_DAYS = 3  # Search Console data is final after ~3 days


def access_token():
    token = os.environ.get("GSC_ACCESS_TOKEN")
    if token:
        return token
    return subprocess.run(
        ["gcloud", "auth", "application-default", "print-access-token"],
        check=True, capture_output=True, text=True,
    ).stdout.strip()


def api_request(url, body=None):
    headers = {"Authorization": f"Bearer {access_token()}", "Content-Type": "application/json"}
    if os.environ.get("GSC_QUOTA_PROJECT"):
        headers["x-goog-user-project"] = os.environ["GSC_QUOTA_PROJECT"]
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return json.load(resp)
    except urllib.error.HTTPError as e:
        sys.exit(f"Search Console API error {e.code}: {e.read().decode()}")


def list_sites():
    entries = api_request(SITES_API).get("siteEntry", [])
    return [e["siteUrl"] for e in entries if e["permissionLevel"] != "siteUnverifiedUser"]


def fetch_rows(site, days):
    end = date.today() - timedelta(days=GSC_LAG_DAYS)
    body = {
        "startDate": (end - timedelta(days=days)).isoformat(),
        "endDate": end.isoformat(),
        "dimensions": ["page", "query"],
        "rowLimit": 25000,
    }
    url = f"{SITES_API}/{urllib.parse.quote(site, safe='')}/searchAnalytics/query"
    return api_request(url, body).get("rows", [])


def _bare(url):
    return url.split("://", 1)[-1].removeprefix("www.")


def repo_for(page, site_map):
    matches = [prefix for prefix in site_map if _bare(page).startswith(_bare(prefix))]
    if not matches:
        return None
    return os.path.expanduser(site_map[max(matches, key=lambda m: len(_bare(m)))])


def rank_pages(rows, min_impressions, top):
    pages = {}
    for r in rows:
        page, query = r["keys"]
        p = pages.setdefault(page, {"page": page, "impressions": 0, "clicks": 0, "_pos": 0.0, "queries": []})
        p["impressions"] += r["impressions"]
        p["clicks"] += r["clicks"]
        p["_pos"] += r["position"] * r["impressions"]
        p["queries"].append({
            "query": query,
            "impressions": r["impressions"],
            "clicks": r["clicks"],
            "position": round(r["position"], 1),
        })

    picked = []
    for p in pages.values():
        p["position"] = round(p.pop("_pos") / p["impressions"], 1)
        if p["impressions"] >= min_impressions and MIN_POSITION <= p["position"] <= MAX_POSITION:
            p["ctr"] = round(p["clicks"] / p["impressions"], 4)
            p["queries"] = sorted(p["queries"], key=lambda q: -q["impressions"])[:10]
            picked.append(p)
    return sorted(picked, key=lambda p: -p["impressions"])[:top]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("site", nargs="?", help="Search Console property, e.g. sc-domain:example.com or https://example.com/")
    target.add_argument("--all", action="store_true", help="every verified property this login can read")
    parser.add_argument("--site-map", help='JSON file mapping URL prefixes to repo paths, e.g. {"https://example.com/": "~/dev/example"}')
    parser.add_argument("--days", type=int, default=28)
    parser.add_argument("--top", type=int, default=10)
    parser.add_argument("--min-impressions", type=int, default=50)
    args = parser.parse_args()

    site_map = json.loads(Path(args.site_map).expanduser().read_text()) if args.site_map else None
    result = {}
    for site in list_sites() if args.all else [args.site]:
        pages = rank_pages(fetch_rows(site, args.days), args.min_impressions, args.top)
        if site_map is not None:
            for p in pages:
                p["repo"] = repo_for(p["page"], site_map)
        result[site] = pages
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
