<p align="center"><img src="logo.svg" width="88" alt=""></p>
<h1 align="center">PQC Playbook</h1>
<p align="center">A practical post-quantum cryptography field guide: what to do first, the deadlines, who ships what,<br>and copy-paste hardening with a command to verify every step.<br><b><a href="https://pqc.graa.dev">pqc.graa.dev</a></b></p>

<p align="center">
  <a href="https://github.com/erikgraa/pqc-playbook/releases"><img alt="Release" src="https://img.shields.io/github/v/release/erikgraa/pqc-playbook?sort=semver&label=release&color=7c5cff"></a>
  <a href="https://github.com/erikgraa/pqc-playbook/actions/workflows/weekly-update.yml"><img alt="Weekly update" src="https://github.com/erikgraa/pqc-playbook/actions/workflows/weekly-update.yml/badge.svg"></a>
  <a href="https://github.com/erikgraa/pqc-playbook/actions/workflows/pages.yml"><img alt="Deploy" src="https://github.com/erikgraa/pqc-playbook/actions/workflows/pages.yml/badge.svg"></a>
  <a href="https://github.com/erikgraa/pqc-playbook/pkgs/container/pqc-playbook"><img alt="Container" src="https://img.shields.io/badge/ghcr.io-pqc--playbook-00e0c6?logo=docker&logoColor=white"></a>
  <a href="https://github.com/erikgraa/pqc-playbook/commits/main"><img alt="Last commit" src="https://img.shields.io/github/last-commit/erikgraa/pqc-playbook?color=00e0c6"></a>
</p>

<p align="center"><img src="docs/hero-dark.webp" alt="PQC Playbook home: live post-quantum check and deadlines" width="100%"></p>

## What's inside

- **This week / this month**: a dated PQC news briefing with sources, refreshed by a weekly pipeline, with a Week | Month switch for monthly highlights. Earlier weeks are one click away, and each week has its own link (e.g. `#news/2026-11-30`).
- **Start here**: hybrid key exchange → inventory & agility → PQ signatures & PKI.
- **Live check**: does *your* browser negotiate hybrid ML-KEM?
- **Risk & deadlines**: Mosca calculator, timeline, and NIST / NSA / EU / UK / Chrome dates.
- **Playbooks**: SSH, Windows sshd, Git, NGINX, Apache, Caddy, HAProxy, IPsec, Cisco IOS XE, RHEL, plus PKI (Chrome P-256 check, certificate automation with ACME, ML-DSA lab CA, ADCS, EJBCA, HashiCorp Vault). Each one has a Transition/Strict toggle and a verify command.
- **Vendor radar** and an exportable **migration checklist**.
- **Find anything**: press `Ctrl+K` or `/` to jump to a section, playbook or vendor.
- **Brief view** for leadership: a vendor-neutral, non-technical summary with three moves and questions to ask your team and suppliers. Switch with **Brief** in the nav, or link `?view=brief`. **Present** shows it as full-screen slides for a meeting.

<p align="center"><img src="docs/playbooks-light.webp" alt="Hardening playbooks in light mode" width="72%">&nbsp;&nbsp;<img src="docs/mobile.webp" alt="Mobile view" width="22%"></p>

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
| `0.15.0` | A pinned release |
| `0.15` | Latest `0.15.x` release |
| `edge` | Every push to `main` (and a weekly rebuild for base-image fixes) |

Merging to `main` deploys to GitHub Pages (`pages.yml`). The footer shows the version and a non-linking freshness badge with the last successful weekly check and, when available, the date the content last changed. After eight days without a successful check the badge shows **Not checked lately**; builds without a recorded check show their build date when available.

## Weekly updates

Every Monday, `weekly-update.yml` fetches PQC news from the feeds in [`scripts/update/sources.json`](scripts/update/sources.json). If a provider is configured, it drafts edits. It then opens a **pull request for review**; nothing merges automatically.

| Provider | Configure (Actions secrets / variables) |
|---|---|
| Anthropic API | `ANTHROPIC_API_KEY` (opt. `ANTHROPIC_MODEL`) |
| Microsoft Foundry | `FOUNDRY_ENDPOINT`, `FOUNDRY_API_KEY`, `FOUNDRY_MODEL` |
| GitHub Copilot | `COPILOT_GITHUB_TOKEN` (fine-grained PAT, *Copilot Requests*) |
| none | digest-only PR |

Drafted edits must cite a URL fetched in that run. The enrichment prompt asks providers to keep policy, deadline, and product claims scoped to the source, even in headlines, and to use categorical wording only when a primary source explicitly supports it. Text is stripped of markup and validated, and anything that fails is listed in the PR instead of applied. To backfill after adding a key, run the workflow manually with `days: 28`.

### Weekly or monthly

The page has a **Week | Month** switch. Month shows a curated digest of the month's 3–6 most important developments, each with why it mattered. Until a month's digest exists, it shows that month so far, picked automatically from the weekly briefings with action items first. Months link as `#news/2026-11`.

The repository variable `BRIEFING_CADENCE` sets how often there's a PR to review:

| `BRIEFING_CADENCE` | What the pipeline publishes |
|---|---|
| `weekly` (default) | A briefing every Monday, plus the previous month's digest on the first run of each month |
| `monthly` | Only on the first Monday of each month: the previous month's digest, no weekly briefings. The page opens on Month by default. |

Monthly digests follow the same rules as briefings: highlights may only cite URLs from that month's briefings or that run's feeds, dates must fall inside the month, and the text is validated as plain text.

If enrichment fails, the workflow still opens a digest PR when there are candidates. The Actions run shows a warning, and the report records the provider and failure category without including raw provider output.

## Setup checklist

1. **Settings → Actions → General**: allow GitHub Actions to create pull requests.
2. **Settings → Pages**: source *GitHub Actions*, custom domain `pqc.graa.dev`, Enforce HTTPS. Pages on a private repo needs a paid plan.
3. **DNS**: `CNAME pqc → erikgraa.github.io`.
4. Optional: add an enrichment secret from the table above.

## Releasing

1. Bump `VERSION`, run `python scripts/release/stamp.py`, and move the `Unreleased` notes in [CHANGELOG.md](CHANGELOG.md) under the new version.
2. Merge to `main`, then `git tag vX.Y.Z && git push --tags`. The container workflow publishes the image and a GitHub release with that changelog section as its notes.

## Editing content

News (current briefing plus `newsArchive`, the last 12 weeks; older weeks are saved to `briefings/`), timeline and vendors live in one JSON block in `index.html` between `/*DATA-START*/` and `/*DATA-END*/`, as plain text only. Playbooks and the checklist are in the page script.

> Content is a snapshot. Verify vendor and product claims against the primary sources linked in the footer.

## License

Released under the [MIT License](LICENSE).
