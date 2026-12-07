"""Tests for drift.py. Run: python -m unittest discover scripts/check"""
import json, pathlib, subprocess, sys, tempfile, unittest

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
import drift  # noqa: E402

PAGE = r"""
${code2('sshd_config',`
# Hybrid PQ first
KexAlgorithms mlkem768x25519-sha256,curve25519-sha256
HostKeyAlgorithms ssh-mldsa44-ed25519,ecdsa-sha2-nistp384
Ciphers chacha20-poly1305@openssh.com
MACs hmac-sha2-512-etm@openssh.com
#   HostKeyAlgorithms ssh-mldsa87-p384,ssh-mldsa44-ed25519`)}
git config --global core.sshCommand "ssh -o KexAlgorithms=sntrup761x25519-sha512"
  $want = @('KexAlgorithms mlkem768x25519-sha256',
    'HostKeyAlgorithms ecdsa-sha2-nistp384,ssh-ed25519')
  $lines = Get-Content $cfg | Where-Object { $_ -notmatch '^(KexAlgorithms|HostKeyAlgorithms|HostKey) ' }
        - { re: '^KexAlgorithms ', line: 'KexAlgorithms mlkem768x25519-sha256' }
<p>Set <code>Ciphers</code> and MACs as below.</p>
ssl_ecdh_curve X25519MLKEM768:X25519:prime256v1;
SSLOpenSSLConfCmd Groups X25519MLKEM768:secp256r1
ssl-default-bind-curves X25519MLKEM768:P-256
openssl s_client -connect example.com:443 -groups X25519MLKEM768 </dev/null
<p>ML‑KEM‑768 and mlkem1024nistp384-sha384 are covered.</p>
"""

TOOLS = {
    "versions": {"openssh": "OpenSSH_10.6p1", "openssl": "OpenSSL 3.6.0"},
    "ssh": {"kex": ["mlkem768x25519-sha256", "curve25519-sha256", "sntrup761x25519-sha512", "mlkem1024nistp384-sha384"],
            "key": ["ssh-mldsa44-ed25519", "ecdsa-sha2-nistp384", "ssh-ed25519", "ssh-mldsa44-ed25519-cert-v01@openssh.com"],
            "cipher": ["chacha20-poly1305@openssh.com"], "mac": ["hmac-sha2-512-etm@openssh.com"]},
    "tls_supported": ["X25519MLKEM768", "X25519", "prime256v1", "secp256r1", "P-256"],
    "tls_offered": ["X25519MLKEM768", "X25519", "secp256r1", "ML-KEM-768"],
}
CFG = {"upcoming": {"ssh-mldsa87-p384": "coming next"}, "acknowledged": []}


class Extract(unittest.TestCase):
    def test_reads_configs_not_prose_or_comments(self):
        w = drift.extract(PAGE)
        self.assertEqual(w["kex"], {"mlkem768x25519-sha256", "curve25519-sha256", "sntrup761x25519-sha512"})
        self.assertEqual(w["key"], {"ssh-mldsa44-ed25519", "ecdsa-sha2-nistp384", "ssh-ed25519"})
        self.assertEqual(w["cipher"], {"chacha20-poly1305@openssh.com"})
        self.assertEqual(w["tls_group"], {"X25519MLKEM768", "X25519", "prime256v1", "secp256r1", "P-256"})

    def test_real_page_extracts_sensible_names(self):
        w = drift.extract((HERE.parents[1] / "index.html").read_text(encoding="utf-8"))
        self.assertIn("mlkem768x25519-sha256", w["kex"])
        self.assertIn("X25519MLKEM768", w["tls_group"])
        self.assertNotIn("ssh-mldsa87-p384", w["key"])  # only in a commented "once both ends support it" line
        for names in w.values():
            for n in names:
                self.assertRegex(n, r"^[A-Za-z0-9][A-Za-z0-9@._-]*$")


class Check(unittest.TestCase):
    def tools(self, **over):
        d = json.loads(json.dumps(TOOLS))
        for k, v in over.items():
            d[k] = v
        f = pathlib.Path(tempfile.mkdtemp()) / "t.json"
        f.write_text(json.dumps(d))
        return drift.Fixture(f)

    def test_clean(self):
        r = drift.check(PAGE, CFG, self.tools())
        self.assertEqual((r["missing"], r["promoted"], r["new"], r["drift"]), ([], [], [], False))

    def test_missing_ssh_and_tls(self):
        t = TOOLS["ssh"] | {"kex": ["curve25519-sha256", "sntrup761x25519-sha512"]}
        r = drift.check(PAGE, CFG, self.tools(ssh=t, tls_supported=["X25519", "prime256v1", "secp256r1", "P-256"]))
        self.assertIn({"kind": "ssh kex", "name": "mlkem768x25519-sha256"}, r["missing"])
        self.assertIn({"kind": "tls group", "name": "X25519MLKEM768"}, r["missing"])
        self.assertTrue(r["drift"])

    def test_upcoming_not_missing_until_shipped_then_promoted(self):
        page = PAGE + "\nHostKeyAlgorithms ssh-mldsa87-p384\n"
        self.assertEqual(drift.check(page, CFG, self.tools())["missing"], [])
        ssh = TOOLS["ssh"] | {"key": TOOLS["ssh"]["key"] + ["ssh-mldsa87-p384"]}
        r = drift.check(page, CFG, self.tools(ssh=ssh))
        self.assertEqual([p["name"] for p in r["promoted"]], ["ssh-mldsa87-p384"])

    def test_new_pq_names_reported_unless_acknowledged(self):
        ssh = TOOLS["ssh"] | {"kex": TOOLS["ssh"]["kex"] + ["mlkem1024x448-sha512"]}
        r = drift.check(PAGE, CFG, self.tools(ssh=ssh, tls_offered=TOOLS["tls_offered"] + ["X448MLKEM1024"]))
        self.assertEqual({n["name"] for n in r["new"]}, {"mlkem1024x448-sha512", "X448MLKEM1024"})
        cfg = CFG | {"acknowledged": ["mlkem1024x448-sha512", "x448mlkem1024"]}
        self.assertEqual(drift.check(PAGE, cfg, self.tools(ssh=ssh, tls_offered=TOOLS["tls_offered"] + ["X448MLKEM1024"]))["new"], [])

    def test_cli_report_and_strict(self):
        tmp = pathlib.Path(tempfile.mkdtemp())
        (tmp / "page.html").write_text(PAGE)
        (tmp / "cfg.json").write_text(json.dumps(CFG))
        bad = json.loads(json.dumps(TOOLS)); bad["tls_supported"] = []
        (tmp / "tools.json").write_text(json.dumps(bad))
        args = [sys.executable, str(HERE / "drift.py"), "--page", str(tmp / "page.html"), "--config", str(tmp / "cfg.json"),
                "--fixture", str(tmp / "tools.json"), "--report", str(tmp / "r.md"), "--json", str(tmp / "r.json")]
        self.assertEqual(subprocess.run(args, capture_output=True).returncode, 0)
        self.assertEqual(subprocess.run(args + ["--strict"], capture_output=True).returncode, 1)
        md = (tmp / "r.md").read_text()
        self.assertIn("### Missing", md)
        self.assertIn("`X25519MLKEM768`", md)
        self.assertIn("OpenSSH_10.6p1", md)


if __name__ == "__main__":
    unittest.main()
