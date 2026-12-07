#!/usr/bin/env python3
"""Config drift check: do the algorithms the playbooks recommend still exist in the latest OpenSSH and OpenSSL?

Reads the SSH directives (KexAlgorithms, HostKeyAlgorithms, PubkeyAcceptedAlgorithms, Ciphers, MACs) and the
OpenSSL TLS group lists (nginx, Apache, HAProxy, s_client -groups) straight out of index.html, then checks them
against the ssh and openssl binaries on PATH. CI runs it inside alpine:edge, which tracks upstream releases.

Reports three things:
  missing   a name the page recommends that the tools don't know (typo, rename or removal)
  promoted  a name listed as upcoming in drift.json that the tools now ship (time to update the page)
  new       a post-quantum name the tools offer that the page never mentions (consider adding it)

Standard library only. Writes a Markdown report and a JSON summary; prints the summary.
"""
import argparse, json, os, pathlib, re, shutil, socket, subprocess, sys, tempfile, time

ROOT = pathlib.Path(__file__).resolve().parents[2]
HERE = pathlib.Path(__file__).parent
PQ = re.compile(r"mlkem|ml-kem|sntrup|mldsa|ml-dsa|slh|falcon|mceliece|hqc|frodo", re.I)

SSH_DIRECTIVES = {"KexAlgorithms": "kex", "HostKeyAlgorithms": "key", "PubkeyAcceptedAlgorithms": "key",
                  "Ciphers": "cipher", "MACs": "mac"}
# A directive at the start of a config line, in a quoted PowerShell/Ansible string, or after ssh -o
SSH_RX = re.compile(r"(?:^[\s'\"]*|-o\s*|line:\s*')(" + "|".join(SSH_DIRECTIVES) + r")[ =]+([A-Za-z0-9@._+,-]*[A-Za-z0-9])", re.M)
TLS_RX = [re.compile(p) for p in (
    r"ssl_ecdh_curve\s+([\w:.-]+);",                      # nginx
    r"SSLOpenSSLConfCmd\s+Groups\s+([\w:.-]+)",           # Apache
    r"ssl-default-(?:bind|server)-curves\s+([\w:.-]+)",   # HAProxy
    r"openssl s_client[^\n]*?-groups\s+([\w:.-]+)",       # verify commands
)]


def page_text(path):
    return pathlib.Path(path).read_text(encoding="utf-8")


def extract(html):
    """Algorithm names the playbooks put in configs, by kind. Commented-out lines are ignored."""
    want = {"kex": set(), "key": set(), "cipher": set(), "mac": set(), "tls_group": set()}
    for m in SSH_RX.finditer(html):
        line = html[html.rfind("\n", 0, m.start()) + 1:m.end()]
        if line.lstrip(" \t'\"").startswith("#"):
            continue
        for name in m.group(2).split(","):
            name = name.lstrip("+-^")
            if name:
                want[SSH_DIRECTIVES[m.group(1)]].add(name)
    for rx in TLS_RX:
        for m in rx.finditer(html):
            line = html[html.rfind("\n", 0, m.start()) + 1:m.end()]
            if line.lstrip().startswith("#"):
                continue
            want["tls_group"].update(g for g in m.group(1).split(":") if g)
    return want


def run(*cmd, timeout=20):
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return p.returncode, p.stdout, p.stderr
    except (OSError, subprocess.TimeoutExpired) as e:
        return 127, "", str(e)


class Live:
    """Ask the real ssh and openssl binaries."""

    def versions(self):
        rc1, _, ssh = run("ssh", "-V")
        rc2, ossl, _ = run("openssl", "version")
        return {"openssh": ssh.strip() if rc1 != 127 else "not found", "openssl": ossl.strip() if rc2 != 127 else "not found"}

    def ssh_list(self, kind):
        queries = {"key": ("key", "key-sig", "HostKeyAlgorithms")}.get(kind, (kind,))
        names = set()
        for q in queries:
            rc, out, _ = run("ssh", "-Q", q)
            if rc == 0:
                names.update(out.split())
        return names

    def tls_offered(self):
        """Every TLS group this OpenSSL knows, for spotting new PQ ones (OpenSSL 3.5+ lists them)."""
        for args in (("list", "-all-tls-groups"), ("list", "-tls-groups")):
            rc, out, _ = run("openssl", *args)
            if rc == 0 and out.strip():
                return set(re.split(r"[\s:]+", out.strip()))
        rc, out, _ = run("openssl", "list", "-kem-algorithms")
        return set(re.findall(r"\b(?:X25519|X448|SecP\d+r1|curveSM2)MLKEM\d+\b", out)) if rc == 0 else set()

    def tls_group_works(self, group, tmp):
        """A real TLS 1.3 handshake on loopback, client and server both restricted to this one group."""
        key, crt = tmp / "k.pem", tmp / "c.pem"
        if not crt.exists():
            run("openssl", "req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:P-256", "-nodes",
                "-keyout", str(key), "-out", str(crt), "-subj", "/CN=drift", "-days", "1")
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            port = s.getsockname()[1]
        srv = subprocess.Popen(["openssl", "s_server", "-accept", f"127.0.0.1:{port}", "-cert", str(crt), "-key", str(key),
                                "-tls1_3", "-groups", group, "-naccept", "1", "-quiet"],
                               stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            time.sleep(0.5)
            if srv.poll() is not None:
                return False  # the server refused the group list
            rc, out, err = run("openssl", "s_client", "-connect", f"127.0.0.1:{port}", "-tls1_3", "-groups", group, timeout=15)
            text = out + err
            return "Cipher is" in text and "Cipher is (NONE)" not in text
        finally:
            if srv.poll() is None:
                srv.kill()
            srv.wait()


class Fixture:
    """Canned tool output for tests: a JSON file with versions, ssh lists and supported TLS groups."""

    def __init__(self, path):
        self.d = json.loads(pathlib.Path(path).read_text())

    def versions(self):
        return self.d["versions"]

    def ssh_list(self, kind):
        return set(self.d["ssh"].get(kind, []))

    def tls_offered(self):
        return set(self.d.get("tls_offered", []))

    def tls_group_works(self, group, tmp):
        return group in self.d.get("tls_supported", [])


def check(html, cfg, tools):
    want = extract(html)
    upcoming = cfg.get("upcoming", {})
    acknowledged = {a.lower() for a in cfg.get("acknowledged", [])}
    flat = html.replace("‑", "-").replace("‐", "-").lower()

    have = {k: tools.ssh_list(k) for k in ("kex", "key", "cipher", "mac")}
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="drift-"))
    try:
        tls_ok = {g for g in sorted(want["tls_group"]) if g not in upcoming and tools.tls_group_works(g, tmp)}
        tls_up = {u for u in upcoming if "MLKEM" in u.upper() and tools.tls_group_works(u, tmp)}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    missing = []
    for kind in ("kex", "key", "cipher", "mac"):
        for n in sorted(want[kind]):
            if n not in upcoming and n not in have[kind]:
                missing.append({"kind": "ssh " + kind, "name": n})
    for g in sorted(want["tls_group"]):
        if g not in upcoming and g not in tls_ok:
            missing.append({"kind": "tls group", "name": g})

    shipped = set().union(*have.values()) | tls_up
    promoted = [{"name": u, "note": upcoming[u]} for u in sorted(upcoming) if u in shipped]

    offered = {("ssh " + k, n) for k in ("kex", "key") for n in have[k]} | {("tls group", g) for g in tools.tls_offered()}
    new = [{"kind": k, "name": n} for k, n in sorted(offered)
           if PQ.search(n) and n.lower() not in flat and n.lower() not in acknowledged
           and not n.lower().endswith("-cert-v01@openssh.com")]

    return {"versions": tools.versions(), "checked": {k: sorted(v) for k, v in want.items()},
            "missing": missing, "promoted": promoted, "new": new, "drift": bool(missing or promoted or new)}


def report(r):
    v = r["versions"]
    L = ["Weekly check of the algorithms the playbooks recommend against the latest OpenSSH and OpenSSL (alpine:edge).", "",
         f"- OpenSSH: `{v['openssh']}`", f"- OpenSSL: `{v['openssl']}`", ""]
    n = sum(len(x) for x in r["checked"].values())
    if not r["drift"]:
        return "\n".join(L + [f"No drift: all {n} names the page configures are supported, and no new post-quantum names to add.", ""])
    if r["missing"]:
        L += ["### Missing: on the page, not in the tools", "",
              "Typo, rename or removal. Fix the config on the page, or, if it's not released yet, list it under `upcoming` in `scripts/check/drift.json`.", "",
              "| Kind | Name |", "|---|---|", *[f"| {m['kind']} | `{m['name']}` |" for m in r["missing"]], ""]
    if r["promoted"]:
        L += ["### Now shipped: listed as upcoming", "",
              "Update the page (it may still say \"coming next\"), then remove the name from `upcoming` in `scripts/check/drift.json`.", "",
              "| Name | Note |", "|---|---|", *[f"| `{p['name']}` | {p['note']} |" for p in r["promoted"]], ""]
    if r["new"]:
        L += ["### New post-quantum names the page doesn't mention", "",
              "Consider covering them, or add them to `acknowledged` in `scripts/check/drift.json` to stop this report.", "",
              "| Kind | Name |", "|---|---|", *[f"| {x['kind']} | `{x['name']}` |" for x in r["new"]], ""]
    L += [f"<sub>{n} names checked. Run locally: `python3 scripts/check/drift.py` with ssh and openssl on PATH.</sub>", ""]
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--page", default=str(ROOT / "index.html"))
    ap.add_argument("--config", default=str(HERE / "drift.json"))
    ap.add_argument("--fixture", help="JSON file with canned tool output (tests)")
    ap.add_argument("--report", default=str(ROOT / "build" / "drift.md"))
    ap.add_argument("--json", default=str(ROOT / "build" / "drift.json"))
    ap.add_argument("--strict", action="store_true", help="exit 1 if anything the page recommends is missing")
    a = ap.parse_args()

    tools = Fixture(a.fixture) if a.fixture else Live()
    r = check(page_text(a.page), json.loads(pathlib.Path(a.config).read_text()), tools)
    for path, body in ((a.report, report(r)), (a.json, json.dumps(r, indent=1))):
        pathlib.Path(path).parent.mkdir(parents=True, exist_ok=True)
        pathlib.Path(path).write_text(body)
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as f:
            f.write(f"drift={str(r['drift']).lower()}\nmissing={len(r['missing'])}\n")
    print(json.dumps({k: r[k] for k in ("versions", "missing", "promoted", "new", "drift")}, indent=1))
    return 1 if a.strict and r["missing"] else 0


if __name__ == "__main__":
    sys.exit(main())
