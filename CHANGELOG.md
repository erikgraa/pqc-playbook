# Changelog

All notable changes to **PQC Playbook** are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses [Semantic Versioning](https://semver.org/).
Weekly content updates (briefings, vendor and timeline edits) don't bump the version. The footer shows when the content last changed.

## [Unreleased]

## [0.16.0] - 2026-12-08

### Added

- 🔎 **Config drift check** (`drift-check.yml`, weekly and on pull requests that touch the page). It reads every algorithm the playbooks put in a config (SSH `KexAlgorithms`, `HostKeyAlgorithms`, `PubkeyAcceptedAlgorithms`, `Ciphers`, `MACs`; TLS groups for nginx, Apache and HAProxy) and checks them against the latest OpenSSH and OpenSSL in `alpine:edge`. TLS groups are tested with a real handshake. It reports names that are missing, names listed as upcoming that have now shipped, and new post-quantum names the page doesn't cover, in one issue that is updated only when the findings change. Settings live in `scripts/check/drift.json`.
- 🌱 **Development-tree sources** for the weekly pipeline: OpenSSH and OpenSSL commits, read through the GitHub API with tight keyword filters. Changes like OpenSSH's new P‑384 default now surface before a release, and the model is told to label them as development-tree changes and to propose a playbook suggestion when they affect a config.

### Changed

- Sources in `sources.json` can set their own `keywords` and `max_items`.

## [0.15.4] - 2026-12-08

### Added

- ♻️ **"This won't be the last migration"** note under the roadmap: post‑quantum algorithms can be broken too (RFC 9794), NIST is standardising HQC as a backup, and post‑post‑quantum will follow, so build for the next swap. Links to [State of post‑quantum cryptography in 2026](https://blog.graa.dev/PQC-2026).

## [0.15.3] - 2026-12-07

### Fixed

- 🔑 OpenSSH's P‑384 default is described as a development-tree change, not a release (news ribbon and "Our read").

## [0.15.2] - 2026-12-07

### Fixed

- 🔐 The live check no longer says "your connection is post‑quantum". It checks the key exchange, so it now says "your key exchange is post‑quantum", names Cloudflare as the other end, and notes that certificates are still classical and that every site chooses its own key exchange.

## [0.15.1] - 2026-12-07

### Added

- 🪟 **Posh-ACME on Windows** in the Automation (ACME) playbook: P‑384 keys, a new key on each renewal, install into the Windows certificate store, DNS validation, and a daily renewal task that follows ARI.
- 📘 README reworked around who it's for, with new screenshots (home, playbook, phone, Brief view).

### Changed

- 👔 The Brief view is described by what it gives decision-makers (key dates, risks, questions to ask) instead of as "plain language" or "non-technical".

## [0.15.0] - 2026-12-07

### Changed

- 🧭 **Easier to find your way**: the full page is about a third shorter (18.7 → 12.9 screens on desktop, 40 → 24 on phones), and nothing was removed.
  - **"What brings you here?"**: four starting points under the key numbers: servers → Harden, certificates → PKI, leadership → Brief view, news → This week.
  - **Folded depth**: in playbooks, Ansible/PowerShell rollouts, the HTTP API and Terraform add‑ons, "Why P‑384" and "Coming next" are collapsible sections. The config and verify steps stay open.
  - **Compact vendor radar**: 6 vendors with "Show all", and 2 points per card with "Show all points". Searching or filtering shows everything.
  - **Compact news**: two lines per item, with "Read more" for the full text and sources. On phones, "Our read" shows 2 points with "Show all".
  - **Reference area**: Algorithms and byte costs moved to a collapsed "Reference" section at the end. Nav links and `#algos` / `#sizes` links open it automatically.
  - **Timeline on phones**: milestone titles only, tap to expand.
- 🔎 **Quick finder**: press <kbd>Ctrl</kbd>+<kbd>K</kbd> or <kbd>/</kbd>, or use the search button, to jump to any section, playbook, playbook step or vendor (try `nginx`, `vault`, `acme`, `p-256`).

### Fixed

- ♿ Footer heading level, and larger touch targets for the new expand buttons.

## [0.14.0] - 2026-12-07

### Added

- 🔄 **Automation (ACME) playbook** (PKI tab):
  - Why renewal and re‑keying must be automated now: public TLS lifetimes go to 100 days on 15 March 2027 (the same day as Chrome's P‑256 cutoff) and 47 days in 2029, and every PQ step means re‑issuing.
  - What to automate with what: ACME + ARI, private ACME CAs, ADCS auto‑enrolment, cert‑manager, EST/SCEP, SSH certificates.
  - Pinning P‑384 in certbot, Caddy, cert‑manager and Posh‑ACME, plus a verify command.
  - A list of questions to put to vendors in RFPs and renewals.
- 📅 CA/B Forum certificate‑lifetime dates in the deadline table and on the 2027 milestone.
- 👔 Brief view: one automation question each for your team and your suppliers, and "automate certificate renewal" in the second move.

## [0.13.0] - 2026-12-07

### Added

- 🔐 **HashiCorp Vault playbook** (PKI tab):
  - An ML‑DSA root, issuing CA and role, with CLI, HTTP API and Terraform versions (provider 5.13.0+, `key_type = "ml-dsa"` + `parameter_set`).
  - Transit ML‑DSA and hybrid ML‑DSA + EC signing keys, signing and verifying, and rotating an existing key to ML‑DSA (Enterprise).
  - Verify commands, and the limits to plan around: no OCSP or ACME for ML‑DSA CAs, and no ML‑KEM.
- 🏢 HashiCorp in the vendor radar.

### Fixed

- ✏️ The Vault card under "Other CAs" said no hybrid modes had been announced; Transit has hybrid ML‑DSA + EC keys. It now points to the new tab.

## [0.12.0] - 2026-12-07

### Added

- 🗓️ **Monthly highlights**: a **Week | Month** switch in the briefing. Month shows a curated digest of the 3–6 developments that mattered most, each with why it mattered, plus a short take. Until a month's digest is written, it shows the month so far, picked automatically from the weekly briefings (action items first). There's a picker for earlier months, `#news/YYYY-MM` links, and each reader's choice is remembered.
- 🤖 **The pipeline writes monthly digests**: on the first run of a month, the AI step also drafts the previous month's highlights. Sources must come from that month's briefings or that run's feeds, and dates must fall inside the month. Tests added.
- ⚙️ **`BRIEFING_CADENCE`** repository variable: `weekly` (default) or `monthly`. With `monthly`, the pipeline only publishes on the first Monday of each month, so there's one PR a month to review, and the page opens on Month.

## [0.11.1] - 2026-12-07

### Fixed

- 🔁 **The weekly pipeline no longer re-briefs a week that's already covered.** Briefing items dated on or before the current briefing's end date are dropped, so a run can't replace a fuller briefing with a thinner one for the same days.
- ♻️ The pipeline also rejects vendor points and timeline text that only repeat what the page already says. The 2027 milestone and the Google card each lost one such duplicate.

### Added

- 📰 This week's briefing now includes the UK NCSC's guidance on building cryptographic agility into PQC migration (3 Dec).

## [0.11.0] - 2026-12-07

### Added

- 🎞️ **Present mode**: a **Present** button in the Brief view (or press <kbd>P</kbd>) shows the brief as full‑screen slides: title, key numbers, this week in short, three moves, risk, deadlines, questions to ask, and a closing slide. Use the arrow keys, Space or a swipe to move between slides, and Esc to exit. Slides scale to fit the screen, so they work on a projector and a laptop alike, and the risk calculator stays live. `#slide/3` links straight to a slide.

## [0.10.0] - 2026-12-07

### Added

- 👔 **Brief view**: a **Brief** switch in the nav turns the page into a short, non‑technical, vendor‑neutral summary for leadership. It shows this week in three sentences (what happened, why it matters, what to do), three moves with owner, effort and cost, the risk calculator, the deadline table, market status at a glance, and questions to ask your team and your suppliers. It hides the algorithms, byte costs, vendor detail and all configs. The full guide stays the default. `?view=brief` gives a shareable link, the page remembers each reader's choice, and links into technical sections switch back to the full guide.
- 🤖 The weekly pipeline now also writes the three‑sentence summary for the Brief view. It's optional: if a provider leaves it out or gets it wrong, the briefing is still published and the Brief view falls back to the lede.
- 📰 The ribbon at the top now includes OpenSSH's move to a P‑384 default key.

### Fixed

- 🏷️ `stamp.py` also updates the footer's fallback version text, which still said v0.7.0.

## [0.9.0] - 2026-12-07

### Changed

- 🔑 **SSH: ECDSA P‑384 replaces Ed25519 as the classical fallback**, following OpenSSH's own change of default key type (Dec 2026). Host‑key order is now ML‑DSA hybrid → P‑384 → RSA, with commands to generate P‑384 host and user keys.
- 🪟 **Windows sshd**: a P‑384 host key for every build (in‑box 9.5 included), a new **PowerShell** rollout script alongside the Ansible playbook (both now set the P‑384 host key), and what to do when OpenSSH 10 ships in‑box.

### Added

- ❓ **Why P‑384, not Ed25519 or P‑521?** A comparison table in the SSH playbook, plus a warning that some services (e.g. EC2 key pairs) still accept only RSA and Ed25519.
- 🧪 **Coming next: `ssh-mldsa87-p384`**, the ML‑DSA‑87 + P‑384 hybrid in OpenSSH's development tree (not enabled by default yet).
- 📰 Briefing item and vendor note on the OpenSSH changes, sourced to the OpenSSH commits and the OpenBSD Journal.

## [0.8.0] - 2026-12-06

### Added

- The project is now available under the [MIT License](LICENSE).

## [0.7.1] - 2026-12-06

### Fixed

- 🗂️ The "Earlier briefings" selector no longer shows up empty when there are no earlier briefings.
- 🧭 The nav no longer overflows at mid widths. It drops the group labels and subtitle first, then collapses into the menu.

## [0.7.0] - 2026-12-06

### Added

- 🗂️ **Earlier briefings**: an "Earlier briefings" selector next to the weekly briefing, an "Archived briefing" label with **Back to latest**, and a link for every week (`#news/2026-11-30`). The page keeps 12 weeks; the pipeline saves older weeks to `briefings/`.
- 🏷️ **Versioning**: a `VERSION` file, the version in a box in the footer linking to this changelog, and container tags `stable`, `latest`, `x.y.z`, `x.y` and `edge`. Pushing a `vX.Y.Z` tag publishes the image and a GitHub release whose notes are taken from this changelog.
- 🟢 **Freshness at a glance**: the footer shows **Up to date** in green when the weekly update pipeline last succeeded within 8 days, and **Not checked lately** in amber otherwise. Hover to see when it was checked and when the content last changed. Copies the pipeline doesn't track (local, container) show their build date. The site redeploys after each successful weekly run.
- 🐙 GitHub and "Report an issue" links in the footer; status badges in the README.

## [0.6.0] - 2026-12-06

### Added

- 🤖 **Ansible** playbooks: SSH and NGINX (both follow the Transition/Strict toggle), RHEL crypto-policies, Windows sshd (Win32-OpenSSH 10.x, pinned and hash-checked) and a fleet TLS audit.
- ☁️ **Cloud (Terraform)** tab: AWS ALB/NLB post-quantum security policies, an Organizations guardrail that blocks non-PQ listeners, and Azure Front Door's default hybrid policy.
- 🪟 **Windows sshd** playbook: the built-in OpenSSH 9.5 has no PQ key exchange; how to check and upgrade.

### Changed

- 🎨 New brand: **|PQC⟩ Playbook**, the name written as a quantum ket, with a |P⟩ tile as logo and favicon. Updated link preview, README screenshots and video.
- 🔐 WireGuard: v2 with post-quantum support is in exploratory stages; Rosenpass remains the option meanwhile.

### Fixed

- ♿ All text meets WCAG 2.2 AA contrast in dark and light themes; heading levels no longer skip; skip-to-content link; 44 px touch targets on touch screens.
- ⚡ Web fonts no longer block rendering; the background lattice caches its lines, animates at 20 fps and pauses off-screen; the page is idle below the hero.

## [0.5.0] - 2026-12-06

### Added

- 🖼️ Link-preview image (Open Graph and Twitter card).
- ⚖️ "Do your own due diligence" notice in the footer, including that briefings may be drafted with AI assistance and are reviewed by a human.

### Changed

- 🗄️ HashiCorp Vault 2.2: ML-DSA in the PKI secrets engine and Transit.
- 🕰️ A briefing older than 10 days drops the NEW banner and is labelled "Latest briefing".

### Fixed

- 🔎 The live check no longer truncates the negotiated key exchange.

## [0.4.0] - 2026-12-06

### Changed

- ✏️ Renamed from Q-Ready to **PQC Playbook** (`erikgraa/pqc-playbook`, `pqc.graa.dev`).

### Added

- 🚀 GitHub Pages deployment to pqc.graa.dev on every merge to `main`.
- 📸 README screenshots.

## [0.3.0] - 2026-12-06

### Added

- 📰 **Weekly update pipeline**: fetches PQC news from vendor, government and standards feeds and drafts updates with the Anthropic API, Microsoft Foundry or the GitHub Copilot CLI. Proposals are validated (sources must be fetched URLs, plain text only) and opened as a pull request for review.
- 🐳 **Container**: non-root Caddy image with security headers and a health check; hybrid ML-KEM when it terminates TLS itself; multi-arch builds to GHCR.

## [0.2.0] - 2026-12-06

### Added

- 🧭 Restructured guide: Start here, then Why, What, Who and How; live check in the hero; Mosca presets; size multipliers; vendor search and filters; Transition/Strict toggle; deep links to every playbook; phased checklist with Markdown export.
- 🗞️ Briefing on the week of 30 November 2026: NSA advisory, Chrome P-256 CA distrust, Cloudflare's 2027 target, NIST's statement and the AI-lab disclosures.
- 📌 Chrome P-256 chain check, OpenSSH 10.6 ML-DSA host keys, NIST IR 8547 final, US EO 14412 dates.

## [0.1.0] - 2026-12-03

### Added

- 🌱 First version: PQC field guide with timeline, algorithm cheat sheet, vendor radar, hardening playbooks, PQ PKI and migration checklist.

[Unreleased]: https://github.com/erikgraa/pqc-playbook/compare/v0.7.1...HEAD
[0.7.1]: https://github.com/erikgraa/pqc-playbook/compare/v0.7.0...v0.7.1
[0.7.0]: https://github.com/erikgraa/pqc-playbook/releases/tag/v0.7.0
