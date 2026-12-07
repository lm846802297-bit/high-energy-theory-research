# Central CI Dispatch

**Status:** staged implementation; downstream projects are not yet onboarded.

The central repository accepts a `repository_dispatch` event named `central-ci-request`. Its payload contains `repository` and the full 40-character `sha`. The central workflow checks the repository against `ci/repositories.json` or the private allowlist secret, checks out the exact SHA, and verifies `git rev-parse HEAD`.

## Source adapter

Copy `ci/templates/central-ci-dispatch.yml` to the source repository's `.github/workflows/central-ci-dispatch.yml`. It uses `pull_request_target` only to read trusted event metadata and dispatch the head SHA; it does not check out or execute pull-request code. Fork PRs are skipped. Add `CENTRAL_CI_DISPATCH_TOKEN` as a source repository secret, scoped only to this central repository with Contents read/write permission.

Copy `ci/templates/central-ci.json` to the source repository root as `.central-ci.json`. Its profile must be allowlisted centrally. The manifest defines commands, working directories, timeouts, and optional non-secret environment variables. Do not put credentials in it.

## Central secrets

- `CENTRAL_CI_STATUS_TOKEN`: fine-grained token with Commit statuses write on onboarded source repositories.
- `CENTRAL_CI_PRIVATE_READ_TOKEN`: Contents read-only on private source repositories.
- `CENTRAL_CI_PRIVATE_REPOSITORIES`: JSON array of private allowlist entries, for example:
```json
[{"repository":"owner/private-project","allowed_profiles":["python","latex"],"max_timeout_minutes":45}]
```

Private repository names are not placed in the public registry. Private logs and artifacts are not uploaded. Manual dispatch is public-only. Test jobs receive no project write token or status token; the private read token is used only for source checkout.

## Scope

Centralize syntax, unit/regression/integration tests, schema and provenance checks, and manuscript builds. Keep primary scientific calculations, production scans, hardware diagnostics, release publishing, deployment, and intentional write-back workflows project-local. Actions remains independent verification, not the primary scientific compute environment.

## Rollout

Initial public allowlist: axial-vector, non-gaussian-multiparticle-production, off-shell-vector-polarization, radiative-dark-matter-nuclear-currents, three-layer-fick-diffusion, and xsm-electroweak-transition. Registration does not mean migration is complete. Add the manifest and adapter, configure secrets, verify the central status on a test commit, and only then disable the corresponding old CI workflow.
