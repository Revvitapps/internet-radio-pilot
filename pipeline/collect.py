"""Collect: pull every station's feeds, clean them, drop duplicates, keep the last 48 hours.

Usage: python collect.py            (all stations)
       python collect.py mexico     (one station)
"""
import json
import sys
import time
from datetime import datetime, timedelta, timezone

import feedparser
import requests

from common import DATA, clean, load_stations, norm_title

UA = "RevvitRadioBot/0.1 (+https://revvit.io; news bulletins with credit and links)"
KEEP_HOURS = 48


def fetch_rss(feed):
    resp = requests.get(feed["url"], headers={"User-Agent": UA}, timeout=20)
    resp.raise_for_status()
    parsed = feedparser.parse(resp.content)
    items = []
    for e in parsed.entries:
        ts = e.get("published_parsed") or e.get("updated_parsed")
        published = datetime.fromtimestamp(time.mktime(ts), tz=timezone.utc) if ts else datetime.now(timezone.utc)
        items.append({
            "title": clean(e.get("title", "")),
            "summary": clean(e.get("summary", "") or e.get("description", "")),
            "link": e.get("link", ""),
            "published": published.isoformat(),
        })
    return items


def fetch_federal_register(feed):
    resp = requests.get(feed["url"], headers={"User-Agent": UA}, timeout=20)
    resp.raise_for_status()
    items = []
    for d in resp.json().get("results", []):
        items.append({
            "title": clean(d.get("title", "")),
            "summary": clean(d.get("abstract") or ""),
            "link": d.get("html_url", ""),
            "published": f"{d.get('publication_date', '')}T12:00:00+00:00",
        })
    return items


def collect_station(station):
    cutoff = datetime.now(timezone.utc) - timedelta(hours=KEEP_HOURS)
    out = {"home": [], "immigration": [], "errors": []}
    for bucket, key in (("home", "home_feeds"), ("immigration", "immigration_feeds")):
        seen = set()
        for feed in station[key]:
            try:
                fetch = fetch_federal_register if feed.get("type") == "federal_register" else fetch_rss
                items = fetch(feed)
            except Exception as exc:  # one bad feed never stops the station
                out["errors"].append({"source": feed["name"], "error": str(exc)[:200]})
                continue
            for it in items:
                if not it["title"] or datetime.fromisoformat(it["published"]) < cutoff:
                    continue
                k = norm_title(it["title"])
                if k in seen:
                    continue
                seen.add(k)
                it["source"] = feed["name"]
                it["public_domain"] = bool(feed.get("public_domain"))
                out[bucket].append(it)
        out[bucket].sort(key=lambda i: i["published"], reverse=True)
    out["collected_at"] = datetime.now(timezone.utc).isoformat()
    DATA.mkdir(exist_ok=True)
    (DATA / f"{station['id']}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    return out


def main(only=None):
    for st in load_stations()["stations"]:
        if only and st["id"] != only:
            continue
        res = collect_station(st)
        print(f"{st['id']}: {len(res['home'])} home, {len(res['immigration'])} immigration, {len(res['errors'])} feed errors")
        for err in res["errors"]:
            print(f"   ! {err['source']}: {err['error']}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
