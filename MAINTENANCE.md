# Maintenance

Mission Terminal is generated from small config files and standard-library Python (3.9+). No packages are needed except `markdown` for the local preview.

## Layout

| Path | Purpose |
|---|---|
| `README.md` | Hand-written copy. Blocks between `<!-- NAME:START/END -->` markers are generated. |
| `config/projects.json` | Project registry. Add an entry to add a card. |
| `config/capabilities.json` | Technologies by category. Each needs evidence. |
| `config/comms.json` | Verified public contact channels. |
| `scripts/build-assets.py` | Offline. Builds hero, headers, cards, capabilities, comms. |
| `scripts/generate-telemetry.py` | Fetches public data, builds stats, heatmap, language SVGs. |
| `scripts/update-activity.py` | Refreshes the DEVELOPMENT LOG block. |
| `scripts/validate.py` | SVG, link, alt text and copy checks. |
| `scripts/build-preview.py`, `PREVIEW.bat` | Local preview (dark/light, desktop/mobile). |
| `.github/workflows/` | `update-profile` (daily + manual), `validate`. |

## Common tasks

**Add a project:** append to `config/projects.json` (`tier`: `featured` or `archive`; `art`: `atc`, `reid`, `registry`, `schema`), then `python scripts/build-assets.py`. Leave `demo` as `null` until the URL is verified. Do not describe private or unapproved work.

**Add LinkedIn or another channel:** add it to `config/comms.json` (see its `_readme`), then `python scripts/build-assets.py`. I could not verify a LinkedIn URL, so none is published.

**Preview:** double-click `PREVIEW.bat`. First run: `pip install markdown`.

## Automation

- Runs daily at 03:17 UTC and on demand (Actions tab, update-profile, Run workflow).
- Uses only the built-in `GITHUB_TOKEN` with `contents: write`, and no other secrets. Public data only.
- Commits only when generated files change. Commits carry `[skip ci]`, and pushes made with `GITHUB_TOKEN` never trigger other workflows, so there is no loop.
- If the API fails or is rate limited the scripts exit cleanly and keep the previous assets.
- `actions/checkout` is pinned to a commit SHA (v7.0.1). To update, look up the new tag's SHA with `gh api repos/actions/checkout/git/ref/tags/<tag>`.
- GitHub disables scheduled workflows after 60 days without repository activity. The weekly heatmap shift normally keeps the repo active. If the schedule is ever disabled, re-enable it in the Actions tab.

## Data rules

- Contribution counts come from the public contribution calendar (GraphQL). In Actions this contains public activity only.
- Language shares are bytes of source in owned, non-fork public repositories, as classified by GitHub linguist. The profile repo is excluded.
- The development log lists public pull requests from the last 180 days, grouped by project.
- Heatmap levels are quartiles of the user's own non-zero days, not GitHub's thresholds.

## Known limitations

- SVG text is small on phones because images scale to the screen width. The name, section headers and stats stay legible. Card descriptions are also in each image's alt text.
- Animation is CSS inside the SVG. Users with reduced-motion settings get the static variants.
- Fonts are system monospace, so glyph widths differ slightly between platforms.
