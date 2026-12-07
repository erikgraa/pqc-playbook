<p align="center"><img src="logo.svg" width="88" alt=""></p>
<h1 align="center">PQC Playbook</h1>
<p align="center">A hands-on post-quantum cryptography field guide: what to do first, the deadlines that matter,<br>and copy-paste configs with a command to verify every step.<br><b><a href="https://pqc.graa.dev">pqc.graa.dev</a></b></p>

<p align="center">
  <a href="https://github.com/erikgraa/pqc-playbook/releases"><img alt="Release" src="https://img.shields.io/github/v/release/erikgraa/pqc-playbook?sort=semver&label=release&color=7c5cff"></a>
  <a href="https://github.com/erikgraa/pqc-playbook/actions/workflows/weekly-update.yml"><img alt="Weekly update" src="https://github.com/erikgraa/pqc-playbook/actions/workflows/weekly-update.yml/badge.svg"></a>
  <a href="https://github.com/erikgraa/pqc-playbook/actions/workflows/pages.yml"><img alt="Deploy" src="https://github.com/erikgraa/pqc-playbook/actions/workflows/pages.yml/badge.svg"></a>
  <a href="https://github.com/erikgraa/pqc-playbook/pkgs/container/pqc-playbook"><img alt="Container" src="https://img.shields.io/badge/ghcr.io-pqc--playbook-00e0c6?logo=docker&logoColor=white"></a>
  <a href="https://github.com/erikgraa/pqc-playbook/commits/main"><img alt="Last commit" src="https://img.shields.io/github/last-commit/erikgraa/pqc-playbook?color=00e0c6"></a>
</p>

<p align="center"><img src="docs/hero-dark.webp" alt="PQC Playbook: live post-quantum check, key dates and where to start" width="100%"></p>

## Who it's for

| If you… | Start at | You get |
|---|---|---|
| run servers | **Harden** | SSH, Windows sshd, Git, NGINX, Apache, Caddy/HAProxy, IPsec, Cisco IOS XE, RHEL and cloud load balancers. Each comes with a Transition/Strict toggle, a verify command, and Ansible, PowerShell or Terraform where it fits. |
| own certificates | **PKI** | The Chrome P-256 check, certificate automation with ACME, an ML-DSA lab CA, ADCS, EJBCA and HashiCorp Vault |
| brief leadership | **Brief** (`?view=brief`) | A vendor-neutral summary for decision-makers: key dates, three moves, questions for your team and suppliers, and **Present** for full-screen slides |
| follow the news | **This week** | A sourced briefing, refreshed weekly, with a **Week \| Month** switch for monthly highlights |

The page also has a **live check** of whether your browser negotiates hybrid ML-KEM, a **risk calculator** (Mosca), **deadlines** from NIST, NSA, the EU, the UK, the CA/B Forum and Chrome, a **vendor radar**, and an exportable **migration checklist**. Press `Ctrl+K` or `/` to jump to any section, playbook step or vendor.

<p align="center"><img src="docs/playbooks-light.webp" alt="SSH playbook in light mode, with optional depth folded away" width="72%">&nbsp;&nbsp;<img src="docs/mobile.webp" alt="Mobile view" width="22%"></p>
<p align="center"><img src="docs/brief-dark.webp" alt="Brief view for leadership" width="100%"></p>

The whole site is one self-contained `index.html`. Open it from disk, or serve it anywhere.

## Run it

```sh
# Static
python -m http.server            # http://localhost:8000

# Container (non-root Caddy; does hybrid ML-KEM when it terminates TLS itself)
docker run -d -p 8080:8080 ghcr.io/erikgraa/pqc-playbook:stable
docker run -d -p 80:80 -p 443:443 -e SITE_ADDRESS=pqc.example.com \
  -v pqc-data:/data ghcr.io/erikgraa/pqc-playbook:stable     # automatic HTTPS
```

| Tag | What you get |
|---|---|
| `stable` | Latest full release |
| `latest` | Newest release, including release candidates |
| `0.16.0` | A pinned release |
| `0.15` | Latest `0.15.x` release |
| `edge` | Every push to `main` (and a weekly rebuild for base-image fixes) |

Merging to `main` deploys to GitHub Pages (`pages.yml`). The footer shows the version and when the weekly pipeline last ran successfully. After eight days without a successful run it shows **Not checked lately**.

## News pipeline

Every Monday, `weekly-update.yml` fetches PQC news from the feeds in [`scripts/update/sources.json`](scripts/update/sources.json), optionally drafts edits with an AI provider, and opens a **pull request for review**. Nothing merges automatically.

| Provider | Configure (Actions secrets / variables) |
|---|---|
| Anthropic API | `ANTHROPIC_API_KEY` (opt. `ANTHROPIC_MODEL`) |
| Microsoft Foundry | `FOUNDRY_ENDPOINT`, `FOUNDRY_API_KEY`, `FOUNDRY_MODEL` |
| GitHub Copilot | `COPILOT_GITHUB_TOKEN` (fine-grained PAT, *Copilot Requests*) |
| none | digest-only PR |

**Guard rails:**
- Every claim must cite a URL fetched in that run.
- Text is plain and validated, and dates and lengths are checked.
- Days the current briefing already covers aren't briefed again.
- Text that repeats what the page already says is rejected.
- Anything that fails validation is listed in the PR instead of applied.

The feeds include OpenSSH's and OpenSSL's development trees (commits, read through the GitHub API), so changes to defaults and new algorithms show up before a release. Those become playbook suggestions in the PR; the pipeline never edits configs itself.

If the provider fails, you still get a digest PR. To backfill after adding a key, run the workflow by hand with `days: 28`.

**Cadence** (repository variable `BRIEFING_CADENCE`):

| Value | What you review |
|---|---|
| `weekly` (default) | A briefing every Monday, plus the previous month's highlights on the first run of each month |
| `monthly` | One PR on the first Monday of each month with the previous month's highlights; the page opens on Month |

## Config drift check

Every Monday, `drift-check.yml` reads every algorithm the playbooks put in a config and checks it against the latest OpenSSH and OpenSSL (`alpine:edge`), with a real TLS handshake for each group. It opens one issue, updated only when the findings change, listing:

- **Missing:** names on the page the tools don't know (a typo, rename or removal).
- **Now shipped:** names listed as `upcoming` in [`scripts/check/drift.json`](scripts/check/drift.json) that have been released.
- **New:** post-quantum names the tools offer that the page doesn't mention. Add them to the page, or to `acknowledged`.

Pull requests that touch the page get the same report in the job summary, as a warning only. Run it locally with `python3 scripts/check/drift.py` (ssh and openssl on PATH).

## Setup checklist

1. **Settings → Actions → General**: allow GitHub Actions to create pull requests.
2. **Settings → Pages**: source *GitHub Actions*, custom domain `pqc.graa.dev`, Enforce HTTPS. Pages on a private repo needs a paid plan.
3. **DNS**: `CNAME pqc → erikgraa.github.io`.
4. Optional: add an AI provider secret from the table above, and set `BRIEFING_CADENCE`.

## Releasing

1. Bump `VERSION`, run `python scripts/release/stamp.py`, and move the `Unreleased` notes in [CHANGELOG.md](CHANGELOG.md) under the new version.
2. Merge to `main`, then `git tag vX.Y.Z && git push origin vX.Y.Z`. The container workflow publishes the image and a GitHub release with that changelog section as its notes.

## Editing content

News (the current briefing, the last 12 weeks in `newsArchive`, and monthly digests in `months`), the timeline and the vendors live in one JSON block in `index.html` between `/*DATA-START*/` and `/*DATA-END*/`, as plain text only. Playbooks and the checklist are in the page script.

> Content is a snapshot. Verify vendor and product claims against the primary sources linked in the footer.

## License

Released under the [MIT License](LICENSE).
