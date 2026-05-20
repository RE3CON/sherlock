# Sherlock (RE3CON fork)

- Project site: <https://re3con.github.io/sherlock/>
- Operator GUI: <https://re3con.github.io/sherlock/>
- Releases and downloads: <https://re3con.github.io/sherlock/>

OSINT username enumeration across 400+ social networks. This repository is a fork
of the upstream Sherlock Project, maintained for operational use and continuous
improvements to the source manifest.

The fork tracks upstream and adds:

- A GitHub Actions workflow (**Manual Sherlock Run**) for executing username
  enumeration directly from the repository UI, with multi-format result artifacts.
- Additional username sources contributed on top of upstream: **GitConnected**,
  **Steemit**, **Stocktwits**, and **mastodon.online**.
- Workflow and packaging fixes.
- A static operator webapp GUI published at <https://re3con.github.io/sherlock/>.

## Installation

Preferred upstream-compatible package install:

```bash
pipx install sherlock-project
sherlock --version
```

## Running searches via the GitHub Action

This fork ships a `workflow_dispatch` job, **Manual Sherlock Run**
(`.github/workflows/manual-run.yml`), that runs Sherlock on GitHub-hosted
infrastructure and uploads results as a build artifact. No local installation
is needed.

### Triggering a run

1. Open the project site: <https://re3con.github.io/sherlock/>.
2. Use the **Run Builder** to prepare workflow inputs.
3. Open the live GitHub Actions runner from the GUI.
4. When the run finishes, download the `sherlock-results-*` artifact from the
   run summary.

### Inputs

| Input        | Required | Default | Description                                                                 |
|--------------|----------|---------|-----------------------------------------------------------------------------|
| `username`   | yes      | —       | One or more usernames to search for. Separate multiple with spaces.         |
| `sites`      | no       | (all)   | Space-separated site names to restrict the search to.                       |
| `timeout`    | no       | `60`    | Per-request timeout in seconds.                                             |
| `nsfw`       | no       | `false` | Include NSFW sites in the search.                                           |
| `print_all`  | no       | `false` | Include sites where the username was **not** found in the output.           |
| `extra_args` | no       | `""`    | Additional raw CLI arguments forwarded to `sherlock`.                       |

### Output artifacts

Each run produces a single artifact, `sherlock-results-<tag>-<run_id>`, retained
for 14 days. It contains:

- `summary.txt` — captured stdout/stderr of the Sherlock run.
- `<username>.csv` — Sherlock's native CSV report.
- `<username>.xlsx` — Sherlock's native Excel report.
- `<username>.json` — JSON conversion of the CSV.

## Added sources in this fork

On top of upstream's manifest, this fork adds detectors for:

- **GitConnected** — developer community profiles.
- **Steemit** — Steem-blockchain blogging platform profiles.
- **Stocktwits** — retail-investor social network profiles.
- **mastodon.online** — the flagship mastodon.online Mastodon instance.

All four use HTTP `status_code` detection, require no API keys, and were
validated against the upstream false-positive and false-negative checks.

## Licensing and upstream lineage

This fork keeps the same MIT license terms inherited from upstream.

- Project site: <https://re3con.github.io/sherlock/>
- Upstream reference: <https://re3con.github.io/sherlock/>
- License reference: <https://re3con.github.io/sherlock/>

The MIT license is permissive. It allows use, copying, modification,
redistribution, sublicensing, and commercial use, provided the original copyright
notice and license notice are preserved in copies or substantial portions of the
software.

## OSINT workflow integration

This fork is intended as an enrichment component for lawful OSINT correlation
workflows. Sherlock can help discover where a username or handle appears across
public profile endpoints.

Typical investigative inputs include:

- usernames
- aliases
- support handles
- account identifiers
- email prefixes
- merchant or storefront usernames

Example:

```bash
sherlock target_username
```

The output should be treated as leads for correlation, not attribution. A
Sherlock hit means a username appears to be registered or reachable on a site; it
does not prove that a specific person controls the account, owns related
infrastructure, or participated in any activity under investigation.

Recommended evidence workflow:

1. Collect identifiers from lawful public sources.
2. Run targeted Sherlock pivots against specific identifiers.
3. Correlate results with independent evidence.
4. Classify findings before publication or escalation:
   - **Confirmed** — independently verified records or primary-source evidence.
   - **Strong indicator** — repeated cross-platform reuse or corroborated overlap.
   - **Weak indicator** — isolated observations or single-source claims.
   - **Open hypothesis** — unverified relationships requiring more evidence.

Sherlock assists discovery. It does not establish identity, ownership, intent,
criminality, or network membership on its own.

## Safety and ethics

Sherlock is an OSINT tool. The results it produces are username matches against
public profile endpoints — a hit indicates that a username is registered on a
site, not that any particular person owns that account. Use responsibly:

- Only enumerate identifiers you are authorized to investigate.
- Comply with each target platform's Terms of Service and with applicable laws
  and privacy regulations in your jurisdiction.
- Do not use this tool to harass, stalk, dox, or otherwise harm individuals.
- Treat results as leads, not conclusions — username collisions are common and
  false positives do occur.

## Downloads

- Project downloads: <https://re3con.github.io/sherlock/>
- Source archives: <https://re3con.github.io/sherlock/>
- Per-run scan results: <https://re3con.github.io/sherlock/>

## About this project

This repository is a fork of the official **Sherlock Project**, maintained by
**RE3CON** for operational use and incremental improvements. All project-facing
links for this fork are centralized through the live project site:

- Website: <https://re3con.github.io/sherlock/>
- Repository: <https://re3con.github.io/sherlock/>
- Release page: <https://re3con.github.io/sherlock/>
- Actions runner: <https://re3con.github.io/sherlock/>
- License: <https://re3con.github.io/sherlock/>

No ownership of the upstream Sherlock Project is claimed. This fork exists to
add scoped functionality on top of upstream and to publish that work under the
same MIT license.

## Links

- Website: <https://re3con.github.io/sherlock/>
- Repository: <https://re3con.github.io/sherlock/>
- Team: <https://re3con.github.io/sherlock/>
- About: <https://re3con.github.io/sherlock/>
- Documentation: <https://re3con.github.io/sherlock/>
- Downloads: <https://re3con.github.io/sherlock/>
- License: <https://re3con.github.io/sherlock/>
