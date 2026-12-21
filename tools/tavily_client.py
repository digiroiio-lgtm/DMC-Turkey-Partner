#!/usr/bin/env python3
"""Minimal Tavily API client for the scheduled News Hub runs.

The cloud environment's network proxy injects the real API key into requests
to api.tavily.com, so the key never appears in this repository or in a
session. The placeholder below is replaced by the proxy. Outside that
environment set TAVILY_API_KEY.

Usage:
  python3 tools/tavily_client.py search "new flights to Antalya 2027" [--days 7] [--max 8] [--domains a.com,b.com]
  python3 tools/tavily_client.py extract URL [URL ...] [--query "figures to look for"]
  python3 tools/tavily_client.py theme THEME_ID [--days 7]    # all queries of a theme in sources.json

Blocked domains from content/news-hub/sources.json are always excluded.
Output is JSON on stdout.
"""

import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
API = "https://api.tavily.com"
KEY = os.environ.get("TAVILY_API_KEY", "tvly-proxy-injected")


def config():
    with open(os.path.join(ROOT, "content", "news-hub", "sources.json"), encoding="utf-8") as handle:
        return json.load(handle)


def call(endpoint, payload):
    req = urllib.request.Request(API + endpoint, data=json.dumps(payload).encode(), method="POST",
                                 headers={"Authorization": "Bearer " + KEY, "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.load(resp)


def search(query, days=None, max_results=8, domains=None):
    payload = {"query": query, "max_results": max_results, "include_published_date": True,
               "exclude_domains": config()["blocked"]}
    if days:
        payload["days"] = days
        payload["topic"] = "news"
    if domains:
        payload["include_domains"] = domains
    return call("/search", payload)


def extract(urls, query=None):
    payload = {"urls": urls, "format": "markdown"}
    if query:
        payload["query"] = query
    return call("/extract", payload)


def theme(theme_id, days=7):
    today = date.today()
    month = today.strftime("%B")
    for t in config()["themes"]:
        if t["id"] == theme_id:
            out = []
            for q in t["queries"]:
                q = q.format(year=today.year, next_year=today.year + 1, month=month)
                r = search(q, days=days)
                out.append({"query": q, "results": [
                    {k: x.get(k) for k in ("url", "title", "published_date", "content")} for x in r.get("results", [])]})
            return out
    raise SystemExit("unknown theme %r" % theme_id)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("search")
    s.add_argument("query")
    s.add_argument("--days", type=int)
    s.add_argument("--max", type=int, default=8)
    s.add_argument("--domains")
    e = sub.add_parser("extract")
    e.add_argument("urls", nargs="+")
    e.add_argument("--query")
    t = sub.add_parser("theme")
    t.add_argument("theme_id")
    t.add_argument("--days", type=int, default=7)
    a = ap.parse_args()
    try:
        run(a)
    except urllib.error.HTTPError as e:
        if e.code == 432:
            print("Tavily plan limit reached (HTTP 432): use the Exa MCP tools as docs/news-hub.md describes.", file=sys.stderr)
            sys.exit(3)
        raise


def run(a):
    if a.cmd == "search":
        out = search(a.query, a.days, a.max, a.domains.split(",") if a.domains else None)
    elif a.cmd == "extract":
        out = extract(a.urls, a.query)
    else:
        out = theme(a.theme_id, a.days)
    json.dump(out, sys.stdout, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
