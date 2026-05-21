# Upstream PRs skipped because they modify workflow files

These PRs require manual review because the default GitHub Actions token cannot push workflow-file changes without extra workflow permission.

| PR | Title | Workflow files |
|---:|---|---|

| #2881 | chore: remove `stem` from dependencies | .github/workflows/exclusions.yml, .github/workflows/update-site-list.yml, .github/workflows/validate_modified_targets.yml |
| #2879 | feat: migrate from poetry to uv | .github/workflows/exclusions.yml, .github/workflows/update-site-list.yml, .github/workflows/validate_modified_targets.yml |
| #2877 | feat: dynamic version | .github/workflows/exclusions.yml, .github/workflows/update-site-list.yml, .github/workflows/validate_modified_targets.yml |
| #2875 | feat: use project section | .github/workflows/exclusions.yml, .github/workflows/update-site-list.yml, .github/workflows/validate_modified_targets.yml |
| #2851 | feat: add duplicate entry detection to site validation CI | .github/workflows/validate_modified_targets.yml |
| #2846 | fix: pin 4 unpinned action(s) | .github/workflows/exclusions.yml, .github/workflows/regression.yml, .github/workflows/update-site-list.yml, .github/workflows/validate_modified_targets.yml |
| #2792 | chore: Update outdated GitHub Actions versions | .github/workflows/exclusions.yml, .github/workflows/regression.yml, .github/workflows/update-site-list.yml, .github/workflows/validate_modified_targets.yml |
