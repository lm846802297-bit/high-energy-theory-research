# Central CI templates

Copy `central-ci.json` to the project root as `.central-ci.json`, then copy `central-ci-dispatch.yml` to `.github/workflows/central-ci-dispatch.yml`.

Add a fine-grained PAT as the source repository secret `CENTRAL_CI_DISPATCH_TOKEN`, scoped only to this central repository with Contents read/write permission. The adapter does not check out or execute project code.

Central secrets: `CENTRAL_CI_STATUS_TOKEN` (source Commit statuses write), `CENTRAL_CI_PRIVATE_READ_TOKEN` (private source Contents read), and `CENTRAL_CI_PRIVATE_REPOSITORIES` (JSON private allowlist). Do not place secrets in project manifests.