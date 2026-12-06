#!/usr/bin/env python3
"""Fetch PQC-relevant items from the feeds in sources.json.

Standard library only. Writes build/candidates.json:
  {"generated": ISO, "window_days": N, "items": [...], "errors": [...]}
Items already cited on the page are skipped, so the bot doesn't re-propose them.
"""
import argparse, datetime as dt, email.utils, html, json, pathlib, re, sys, urllib.request
import xml.etree.ElementTree as ET

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import qdata  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
UA = "q-ready-weekly-update/1.0 (+https://github.com/erikgraa/q-ready)"
ATOM = "{http://www.w3.org/2005/Atom}"


def known_urls(data):
    urls = set()
    for it in data.get("news", {}).get("items", []):
        for s in it.get("sources", []):
            urls.add(s.get("url", "").rstrip("/"))
    for wk in data.get("newsArchive", []):
        for it in wk.get("items", []):
            for s in it.get("sources", []):
                urls.add(s.get("url", "").rstrip("/"))
    return urls


def clean(s, limit=700):
    s = html.unescape(re.sub(r"<[^>]+>", " ", s or ""))
    s = re.sub(r"\s+", " ", s).strip()
    return s[:limit] + ("…" if len(s) > limit else "")


def parse_date(s):
    if not s:
        return None
    s = s.strip()
    try:
        d = email.utils.parsedate_to_datetime(s)
    except (TypeError, ValueError):
        try:
            d = dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
        except ValueError:
            return None
    return d if d.tzinfo else d.replace(tzinfo=dt.timezone.utc)


def fetch(url, timeout=25):
    if url.startswith("file://") or pathlib.Path(url).exists():
        return pathlib.Path(url.replace("file://", "")).read_bytes()
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/rss+xml, application/atom+xml, application/xml;q=0.9, */*;q=0.5"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read(5_000_000)


def parse_feed(raw):
    root = ET.fromstring(raw)
    out = []
    if root.tag == ATOM + "feed":
        for e in root.findall(ATOM + "entry"):
            link = ""
            for l in e.findall(ATOM + "link"):
                if l.get("rel", "alternate") == "alternate":
                    link = l.get("href", "")
                    break
            out.append({
                "title": clean(e.findtext(ATOM + "title"), 200),
                "url": link,
                "date": e.findtext(ATOM + "published") or e.findtext(ATOM + "updated"),
                "summary": clean(e.findtext(ATOM + "summary") or e.findtext(ATOM + "content")),
            })
    else:  # RSS 2.0 / RDF
        for i in root.iter():
            if i.tag.split("}")[-1] != "item":
                continue
            g = lambda n: next((c.text for c in i if c.tag.split("}")[-1] == n and c.text), "")
            out.append({
                "title": clean(g("title"), 200),
                "url": g("link").strip(),
                "date": g("pubDate") or g("date") or g("updated"),
                "summary": clean(g("description") or g("encoded")),
            })
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sources", default=str(pathlib.Path(__file__).with_name("sources.json")))
    ap.add_argument("--out", default=str(ROOT / "build" / "candidates.json"))
    ap.add_argument("--now", help="override current time (ISO), for tests")
    ap.add_argument("--days", type=int, help="look-back window in days (overrides sources.json); use for backfills")
    a = ap.parse_args()

    cfg = json.loads(pathlib.Path(a.sources).read_text())
    now = dt.datetime.fromisoformat(a.now) if a.now else dt.datetime.now(dt.timezone.utc)
    if not now.tzinfo:
        now = now.replace(tzinfo=dt.timezone.utc)
    since = now - dt.timedelta(days=a.days or cfg.get("window_days", 8))
    kw = re.compile(cfg["keywords"], re.I)
    seen = known_urls(qdata.load())

    items, errors = [], []
    for src in cfg["sources"]:
        try:
            entries = parse_feed(fetch(src["url"]))
        except Exception as e:  # noqa: BLE001 - one broken feed must not stop the run
            errors.append({"source": src["name"], "url": src["url"], "error": f"{type(e).__name__}: {e}"[:200]})
            continue
        for en in entries:
            d = parse_date(en["date"])
            if not d or d < since or d > now + dt.timedelta(days=1):
                continue
            if not en["url"].startswith("https://") or en["url"].rstrip("/") in seen:
                continue
            if src.get("filter", True) and not kw.search(en["title"] + " " + en["summary"]):
                continue
            seen.add(en["url"].rstrip("/"))
            items.append({**en, "date": d.date().isoformat(), "source": src["name"], "kind": src.get("kind", "other")})

    items.sort(key=lambda x: x["date"])
    out = pathlib.Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({
        "generated": now.isoformat(timespec="seconds"),
        "window": [since.date().isoformat(), now.date().isoformat()],
        "items": items, "errors": errors,
    }, indent=1, ensure_ascii=False))
    print(f"{len(items)} candidate items, {len(errors)} feed errors -> {out}")


if __name__ == "__main__":
    sys.exit(main())
