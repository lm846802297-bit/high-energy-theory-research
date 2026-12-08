# Central CI Dispatch

**Status:** active on `main`; the first central manual-dispatch pilot passed. The automatic source-side `pull_request_target` path currently returns `startup_failure` with zero jobs. A source-side `workflow_dispatch` fallback now accepts an exact commit SHA and is ready for operator verification.

The central repository accepts a `repository_dispatch` event named `central-ci-request`. Its payload contains `repository` and the full 40-character `sha`. The central workflow checks the repository against `ci/repositories.json` or the private allowlist secret, checks out the exact SHA, and verifies `git rev-parse HEAD`.

## Source adapter

Copy `ci/templates/central-ci-dispatch.yml` to the source repository's `.github/workflows/central-ci-dispatch.yml`. The workflow must first be merged into the source repository's default branch: `pull_request_target` loads the workflow definition from the base/default branch, not from a PR that is introducing the workflow. After this one-time bootstrap, it reads only trusted PR event metadata and dispatches the exact head SHA; it never checks out or executes PR code. Fork PRs are skipped. The adapter filters PR and push events to `.central-ci.json` and manuscript changes. Add `CENTRAL_CI_DISPATCH_TOKEN` as a source repository secret, scoped only to this central repository with Contents read/write permission. The adapter also offers a manual `workflow_dispatch` input named `source_sha`; run it from the source repository's Actions page to test the source token and central `repository_dispatch` endpoint directly.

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

Initial public allowlist: axial-vector, non-gaussian-multiparticle-production, off-shell-vector-polarization, radiative-dark-matter-nuclear-currents, three-layer-fick-diffusion, and xsm-electroweak-transition. Registration does not mean migration is complete. The `three-layer-fick-diffusion` manual pilot passed in [central run #47993766168](https://github.com/lm846802297-bit/high-energy-theory-research/actions/runs/47993766168): exact source SHA checkout, manifest execution, main/supplementary LaTeX builds, artifact upload, and source commit status callback. The PR remains draft and the original project workflow remains enabled. The first source-event attempt produced `startup_failure` with zero jobs and no job logs. The next test is the source-side manual `workflow_dispatch` fallback with the exact PR head SHA. For a new project, first merge the adapter-only bootstrap PR; then the manifest PR can trigger central validation before it is merged.
