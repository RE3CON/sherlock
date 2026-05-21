<img width="2172" height="724" alt="1000419908" src="https://github.com/user-attachments/assets/ea810f2a-8ce0-45df-aa72-836f66adb687" />

# Sherlock (RE3CON fork)

- Project site / Operator GUI: <https://re3con.github.io/sherlock/>
- Repository: <https://github.com/RE3CON/sherlock>
- Manual runner: <https://github.com/RE3CON/sherlock/actions/workflows/manual-run.yml>
- Releases: <https://github.com/RE3CON/sherlock/releases>
- Upstream: <https://github.com/sherlock-project/sherlock>

Sherlock is a username-based OSINT tool. You provide one or more handles, and
Sherlock checks whether public profiles exist for those exact usernames across a
large community-maintained catalog of social networks, forums, developer sites,
gaming platforms, creative communities, and international services.

This repository is a RE3CON-maintained fork of the upstream Sherlock Project. It
keeps the working upstream package flow while adding operational workflow support,
GitHub Actions execution, a static operator GUI, result artifacts, and source
manifest improvements.

## Verified working advantages

- **Open source and free:** Sherlock is community-driven and does not require a
  commercial people-search subscription.
- **Username-focused and fast:** it checks a supplied handle against hundreds of
  public profile endpoints.
- **Large source catalog:** the real catalog is stored in
  `sherlock_project/resources/data.json`.
- **CLI-first and reproducible:** the reliable install path is
  `pipx install sherlock-project`.
- **Privacy-aware local mode:** local CLI runs stay on the operator machine.
- **Proxy/Tor compatible by CLI:** advanced operators can pass supported Sherlock
  network options through the normal CLI or `extra_args` field.
- **GitHub Actions mode:** this fork can run Sherlock from the repository UI and
  publish downloadable artifacts.
- **Operator GUI:** <https://re3con.github.io/sherlock/> helps build inputs,
  source filters, commands, and report notes.

## Caveats

- **Strictly username-based:** Sherlock does not search by real name, phone
  number, or email address.
- **No identity proof:** a matching username does not prove who controls the
  account.
- **Username collisions are common:** common handles can produce unrelated hits
  across many sites.
- **Manual verification required:** treat every result as a lead until confirmed
  with independent evidence.

## Installation

The verified upstream-compatible install command is:

```bash
pipx install sherlock-project
sherlock --version
```

If `pipx` is not installed:

```bash
python -m pip install --user pipx
python -m pipx ensurepath
pipx install sherlock-project
```

Run a local search:

```bash
sherlock target_username
```

Restrict to selected sites:

```bash
sherlock --site GitHub --site Reddit target_username
```

Generate structured local output:

```bash
sherlock --csv --xlsx --folderoutput results target_username
```

## Releases and Execution

Downloadable release assets provide alternative execution paths:

- **Browser GUI**: Static browser GUI. Run locally or load from the release ZIP.
- **Android WebView APK**: Android app wrapper for the GUI.
- **Windows x64 portable executable**: Portable client for Windows (`sherlock.exe`).
- **Python client ZIP**: Portable bundle for manual execution.

**Official upstream install**:
```bash
pipx install sherlock-project
```

*Disclaimer: Sherlock results are OSINT leads, not proof of identity or attribution.*

## Operator GUI

Live GUI:

<https://re3con.github.io/sherlock/>

The GUI is a static browser helper. It does not secretly run scans or store
searches. It helps prepare:

- username inputs
- source filters from the Sherlock catalog
- equivalent CLI commands
- GitHub CLI workflow commands
- artifact review notes
- Markdown report notes

The actual remote scan is launched from GitHub Actions.

## Running searches via GitHub Actions

Workflow:

<https://github.com/RE3CON/sherlock/actions/workflows/manual-run.yml>

The workflow runs Sherlock on GitHub-hosted infrastructure and uploads results as
an artifact. No local installation is required.

### Inputs

| Input        | Required | Default | Description                                                  |
|--------------|----------|---------|--------------------------------------------------------------|
| `username`   | yes      | —       | One or more usernames. Separate multiple values with spaces. |
| `sites`      | no       | all     | Space-separated site names to restrict the search.           |
| `timeout`    | no       | `60`    | Per-request timeout in seconds.                              |
| `nsfw`       | no       | `false` | Include NSFW sites in the search.                            |
| `print_all`  | no       | `false` | Include not-found sites in output.                           |
| `extra_args` | no       | `""`    | Additional raw Sherlock CLI arguments.                       |

### Artifacts

Each run produces `sherlock-results-<tag>-<run_id>` with:

- `summary.txt` — captured Sherlock output.
- `<username>.csv` — CSV report.
- `<username>.xlsx` — Excel report.
- `<username>.json` — JSON rows converted from CSV.

## Source catalog

Sherlock's source catalog lives at:

```text
sherlock_project/resources/data.json
```

The GUI source picker should use that catalog rather than sample names. Source
names passed to `--site` must match Sherlock's catalog names.

## Added sources in this fork

This fork adds or highlights additional sources on top of upstream, including:

- **GitConnected**
- **Steemit**
- **Stocktwits**
- **mastodon.online**

## Webapp and Node checks

Static GUI files:

```text
index.html
docs/index.html
```

Run the webapp smoke check:

```bash
npm run check
```

The webapp check workflow uses Node.js 24 and sets:

```yaml
FORCE_JAVASCRIPT_ACTIONS_TO_NODE24: true
```

## License header automation

Run the Python license helper from the repository root:

```bash
python tools/fix_license_headers.py .
```

The workflow `.github/workflows/enforce-license-headers.yml` can commit header
updates automatically.

## OSINT workflow integration

Sherlock results are leads, not attribution. A hit means a username appears to be
registered or reachable on a public endpoint. It does not prove identity,
ownership, intent, or network membership.

Recommended classification:

- **confirmed** — independently verified account ownership or primary-source
  evidence.
- **strong_indication** — repeated cross-platform reuse or corroborated metadata.
- **weak_indication** — isolated username match only.
- **open** — requires manual verification.
- **not_proven** — insufficient evidence.

## Safety and ethics

Use Sherlock only for lawful OSINT and authorized investigations. Respect target
platform terms, applicable law, privacy rules, and publication standards. Do not
use username enumeration for harassment, stalking, doxxing, or harm.

## Upstream lineage

This fork is derived from the official Sherlock Project and keeps MIT licensing.
No ownership of the upstream project is claimed.

- Upstream repository: <https://github.com/sherlock-project/sherlock>
- Upstream website: <https://sherlockproject.xyz/>
- RE3CON fork: <https://github.com/RE3CON/sherlock>
- RE3CON GUI: <https://re3con.github.io/sherlock/>
- License: [`LICENSE`](LICENSE)
