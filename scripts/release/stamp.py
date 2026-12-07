#!/usr/bin/env python3
"""Stamp the version and freshness status into index.html (between the VER/STATUS markers).

  stamp.py                       write VERSION into index.html
  stamp.py --checked ISO --updated ISO --built ISO   also write the footer status (Pages deploy, container build)
  stamp.py --check               fail if index.html's version differs from VERSION (CI)

The footer (index.html) shows a green "Up to date" pill when the weekly pipeline last succeeded within 8 days,
amber "Not checked lately" otherwise, and "Built <date>" for copies the pipeline doesn't track.
"""
import argparse, datetime as dt, json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
PAGE, VERFILE = ROOT / "index.html", ROOT / "VERSION"
VER = re.compile(r'(/\*VER-START\*/)"[^"]*"(/\*VER-END\*/)')
STA = re.compile(r"(/\*STATUS-START\*/).*?(/\*STATUS-END\*/)", re.S)
SEMVER = re.compile(r"^\d+\.\d+\.\d+(-[0-9A-Za-z.-]+)?$")


def iso(v):
    if not v:
        return None
    try:
        return dt.datetime.fromisoformat(v.replace("Z", "+00:00")).astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--checked"); ap.add_argument("--updated"); ap.add_argument("--built")
    a = ap.parse_args()
    version = VERFILE.read_text().strip()
    if not SEMVER.match(version):
        sys.exit(f"VERSION '{version}' is not semver")
    html = PAGE.read_text(encoding="utf-8")
    m = VER.search(html)
    if not m:
        sys.exit("index.html has no /*VER-START*/ marker")
    current = re.search(r'"([^"]*)"', m.group(0)).group(1)
    if a.check:
        if current != version:
            sys.exit(f"index.html says {current}, VERSION says {version}: run scripts/release/stamp.py")
        print(f"version {version} OK"); return
    html = VER.sub(lambda mm: f'{mm.group(1)}"{version}"{mm.group(2)}', html, count=1)
    # the footer's no-JS fallback text
    html = re.sub(r'(id="verBox"[^>]*>)v[^<]*(</a>)', lambda mm: f"{mm.group(1)}v{version}{mm.group(2)}", html, count=1)
    status = {k: iso(v) for k, v in (("checked", a.checked), ("dataUpdated", a.updated), ("built", a.built)) if iso(v)}
    if status:
        html = STA.sub(lambda mm: mm.group(1) + json.dumps(status) + mm.group(2), html, count=1)
    PAGE.write_text(html, encoding="utf-8")
    print(f"stamped v{version} {status}")


if __name__ == "__main__":
    main()
