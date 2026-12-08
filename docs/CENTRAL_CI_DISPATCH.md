# Central CI Dispatch

**Status:** active on `main`; the `three-layer-fick-diffusion` pilot has passed exact-PR-SHA, main-branch push, and research-branch push central builds through real source-side dispatch. The automatic source-side `pull_request_target` event still returns `startup_failure` with zero jobs; manual source dispatch and push dispatch paths are verified.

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

Initial public allowlist: axial-vector, non-gaussian-multiparticle-production, off-shell-vector-polarization, radiative-dark-matter-nuclear-currents, three-layer-fick-diffusion, and xsm-electroweak-transition. Registration does not mean migration is complete. The `three-layer-fick-diffusion` pilot passed in three source-triggered central runs: [PR-head run #47999592237](https://github.com/lm846802297-bit/high-energy-theory-research/actions/runs/47999592237) validated source SHA `0337824cc55f93921fb52f78cb3943b5912517a9`; [main run #48000397420](https://github.com/lm846802297-bit/high-energy-theory-research/actions/runs/48000397420) validated merge SHA `769d5884798f5fffa47b10b14f666f00ab5c61e6`; and [research-branch run #48002088912](https://github.com/lm846802297-bit/high-energy-theory-research/actions/runs/48002088912) validated SHA `4a88551d686f97cf2b64f29dfce66ba46a631665`. All three built their main and supplementary PDFs, uploaded logs/reports/artifacts, and posted successful `Central CI` statuses to their exact source commits. The manifest PR #11 and research-branch onboarding PR #17 are merged. Legacy push triggers were removed after successful central replacements. The local `pull_request` build for PRs targeting main remains active because automatic `pull_request_target` runs still return `startup_failure` with zero jobs. Retire that last local trigger after a trusted central PR-dispatch replacement passes on an actual PR. For a new project, first merge the adapter-only bootstrap PR; then the manifest PR can trigger central validation before it is merged.
