<p align="center"><img src="logo.svg" width="96" alt="Q-Ready logo"></p>

<h1 align="center">Q-Ready</h1>
<p align="center"><b>A practical post-quantum cryptography field guide.</b><br>
What to do first, the deadlines, who ships what, and copy-paste hardening with a command to verify every step.</p>
<p align="center"><a href="https://pqc.graa.dev">pqc.graa.dev</a></p>

---

## What's in it

| Section | What you get |
|---|---|
| **This week** | Dated briefing on the latest PQC news, with sources, a countdown to the next hard deadline, and a clearly labelled "our read". Refreshed by the [weekly pipeline](#weekly-update-pipeline). |
| **Start here** | The three moves in order: hybrid key exchange → inventory & agility → PQ signatures & PKI. |
| **Live check** | Tests whether *your* browser negotiates hybrid ML-KEM, via Cloudflare's trace endpoint. |
| **Why** | Mosca risk calculator with presets, interactive timeline, deadline table (NIST IR 8547, NSA CNSA 2.0, US EO 14412, Chrome, EU, UK NCSC). |
| **What** | Algorithm cheat sheet (what each one replaces) and key/signature sizes with ×-multipliers. |
| **Who** | Searchable, filterable vendor radar. |
| **How** | Playbooks for SSH, Git, NGINX, Apache, Caddy/HAProxy, IPsec/WireGuard, Cisco IOS XE, RHEL, Windows, with a **Transition / Strict** toggle. PQ PKI: Chrome P-256 chain check, OpenSSL ML-DSA lab CA, ADCS inventory, EJBCA. Phased checklist that saves locally and exports to Markdown. |

Every playbook has a shareable deep link, e.g. [`#harden/nginx`](https://pqc.graa.dev/#harden/nginx) or [`#pki/chrome-p-256-check`](https://pqc.graa.dev/#pki/chrome-p-256-check).

The whole site is **one self-contained `index.html`**. Logo, styles, scripts and content data are all inline, so you can email it, open it from disk, or serve it anywhere. It supports light/dark mode, reduced motion and print (every playbook expands when printed).

## Run it

### Just open it

```sh
open index.html            # or double-click it
python -m http.server      # or serve the folder: http://localhost:8000
```

### Self-hosted container

The image is a non-root [Caddy](https://caddyserver.com) container. When Caddy terminates TLS itself it negotiates **hybrid X25519MLKEM768 by default**, so the site passes its own live check.

```sh
# Behind your existing reverse proxy (plain HTTP on :8080)
docker run -d --name q-ready -p 8080:8080 --read-only --tmpfs /tmp --tmpfs /data \
  ghcr.io/erikgraa/q-ready:latest

# Standalone with automatic HTTPS (needs DNS pointing at the host and ports 80/443)
docker run -d --name q-ready -p 80:80 -p 443:443 -p 443:443/udp \
  -e SITE_ADDRESS=pqc.example.com -v q-ready-data:/data \
  ghcr.io/erikgraa/q-ready:latest
```

Or with Compose: `docker compose up -d` (proxy mode), or `SITE_ADDRESS=pqc.example.com docker compose --profile tls up -d q-ready-tls`.

| | |
|---|---|
| Image | `ghcr.io/erikgraa/q-ready`, `linux/amd64` + `linux/arm64` |
| Tags | `latest` (main), `sha-<short>`, `YYYY-MM-DD` (weekly rebuild for Caddy/Alpine security fixes) |
| Health | built-in `HEALTHCHECK` on an internal `:8081/healthz` |
| Headers | CSP, HSTS, nosniff, referrer and permissions policy (see `Caddyfile`) |

Build it yourself with `docker build -t q-ready .`. CI builds, smoke-tests and publishes on every push to `main` (`.github/workflows/container.yml`).

### GitHub Pages on a custom domain

1. Settings → Pages → deploy from branch `main`, folder `/`. The `CNAME` file already contains `pqc.graa.dev`. Note that Pages on a **private** repo needs a paid GitHub plan.
2. DNS: `CNAME pqc → erikgraa.github.io`.
3. Tick **Enforce HTTPS**. `.dev` domains are HSTS-preloaded, so HTTPS is mandatory anyway.

Tip: check whether your host serves PQ TLS with `openssl s_client -connect pqc.graa.dev:443 -groups X25519MLKEM768`. If it doesn't, serve the site through Cloudflare or the container above.

## Weekly update pipeline

Every Monday at 05:23 UTC, `.github/workflows/weekly-update.yml`:

1. **Fetches** recent items from the feeds in [`scripts/update/sources.json`](scripts/update/sources.json): vendor blogs, NIST, NCSC, OpenSSL/OpenSSH/liboqs releases, and security press. It keeps PQC-relevant items from the last 8 days and skips anything the page already cites.
2. **Enriches** (optional): an LLM proposes a new weekly briefing, vendor and timeline updates, and playbook suggestions, all as structured output.
3. **Validates**: every proposal must cite a URL that was actually fetched this run. Text is stripped to plain text, and enums, lengths and dates are checked. Anything that fails is listed in the PR as *rejected*, not applied.
4. **Opens a pull request** (`bot/weekly-update`) with the edits and a report. **Nothing merges automatically.** You review, edit, and merge.

Without an enrichment provider you still get a weekly PR containing a digest of what was found.

### Enrichment providers

The first one configured wins. Force a specific one with the repo variable `ENRICH_PROVIDER` (`anthropic` | `foundry` | `copilot`).

| Provider | Secrets | Optional variables | Notes |
|---|---|---|---|
| **Anthropic API** | `ANTHROPIC_API_KEY` | `ANTHROPIC_MODEL` (default `claude-sonnet-5-5`) | Most reliable structured output (forced tool call). Billed via the Claude Console, separate from Claude Pro. |
| **Microsoft Foundry** | `FOUNDRY_ENDPOINT` (`https://<resource>.services.ai.azure.com`), `FOUNDRY_API_KEY` | `FOUNDRY_MODEL` (your deployment name), `FOUNDRY_API_STYLE` | Claude deployments use `/anthropic/v1/messages`; other models use `/openai/v1/chat/completions` with function calling. Style is detected from the model name. |
| **GitHub Copilot** | `COPILOT_GITHUB_TOKEN` (fine-grained PAT with the *Copilot Requests* permission) | `COPILOT_MODEL` | Runs the Copilot CLI in programmatic mode with no tools granted. Uses your Copilot plan's requests. |

Add these under **Settings → Secrets and variables → Actions**. Also enable **Settings → Actions → General → "Allow GitHub Actions to create and approve pull requests"**, otherwise the PR step fails.

### Backfill and manual runs

Adding a key later doesn't reprocess earlier weeks automatically. Run the workflow by hand (**Actions → Weekly PQC update → Run workflow**) with a larger `days` value, e.g. `28`. Most feeds only keep their latest 10–50 entries, so backfill is limited to what they still list.

Run it locally:

```sh
python scripts/update/fetch_sources.py --days 8      # -> build/candidates.json
ANTHROPIC_API_KEY=... python scripts/update/enrich.py # -> edits index.html, build/report.md
```

Both scripts use only the Python standard library.

### Why feed content is treated as hostile

Feeds are untrusted input to an LLM that drafts content for a security site. The pipeline assumes prompt injection will be attempted:

- The model only *proposes*: it never writes files or runs tools.
- Sources must match fetched URLs.
- Markup is stripped, and the page escapes all data when rendering.
- A human merges.

## Editing content

Dated content (news briefing, timeline, vendors) lives in one JSON block inside `index.html`, between `/*DATA-START*/` and `/*DATA-END*/`. Edit it by hand like any JSON, as plain text only. Playbooks, algorithms and the checklist are in the page's script section.

```
index.html                  the whole site (content data inline)
logo.svg                    standalone logo (README, social)
Caddyfile, Dockerfile, compose.yaml
scripts/update/             weekly pipeline: sources.json, fetch_sources.py, enrich.py, qdata.py
updates/                    weekly reports kept by the pipeline
.github/workflows/          container.yml (image), weekly-update.yml (pipeline)
```

> Content is a snapshot. Treat vendor and product claims as "verify before relying on it", and check primary sources (linked in the page footer).
