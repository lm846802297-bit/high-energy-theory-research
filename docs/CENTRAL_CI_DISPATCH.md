# Central CI Dispatch

**Status:** active on `main`. The `three-layer-fick-diffusion` pilot has passed source-side manual dispatch, main and research-branch pushes, and the automatic same-repository PR workflow-run bridge. Central builds check out exact 40-character source SHAs and post commit statuses to the source repository.

The central repository accepts a `repository_dispatch` event named `central-ci-request`. Its payload contains `repository` and the full 40-character `sha`. The central workflow validates the repository/profile allowlist, checks out the exact SHA, verifies `git rev-parse HEAD`, executes the bounded manifest, uploads logs/reports/artifacts, and posts the source commit status in a separate job.

## Source workflows

Install these three files on the source repository's default branch:

1. `ci/templates/central-ci-dispatch.yml` → `.github/workflows/central-ci-dispatch.yml`. This handles filtered pushes and operator-triggered exact-SHA manual dispatch.
2. `ci/templates/central-ci-pr-signal.yml` → `.github/workflows/central-ci-pr-signal.yml`. This is the PR entry point. It uses `pull_request`, has `permissions: {}`, no secrets, no checkout, and emits only a fixed signal for manifest/manuscript changes.
3. `ci/templates/central-ci-pr-dispatch.yml` → `.github/workflows/central-ci-pr-dispatch.yml`. This trusted `workflow_run` workflow runs from the default branch after the PR signal completes. It verifies the signal workflow path, PR event, same-repository head repository, and exact 40-character `workflow_run.head_sha`, then sends `repository_dispatch`. The PR signal workflow itself restricts events to PRs targeting `main`. Using `head_sha` avoids depending on `workflow_run.pull_requests`, which GitHub may leave empty for some completed/merged PR runs.

The trusted `workflow_run` dispatcher never checks out or executes PR code. Fork PRs are skipped by the central dispatcher; retain an appropriate local no-secret check for forks if the project needs fork validation. For new projects, merge the adapter workflows into the default branch before expecting PR events to trigger central CI.

## Project manifest

Copy `ci/templates/central-ci.json` to the source repository root as `.central-ci.json`. Its profile must be centrally allowlisted. The manifest defines commands, working directories, timeouts, and optional non-secret environment variables. Never put credentials in it.

For `xsm-electroweak-transition`, the central dispatcher provisions Python 3.13 using a pinned `actions/setup-python` revision before running the manifest. The condition is limited to that exact repository; existing repositories retain their previous toolchain setup. The manifest remains responsible for recording its Python environment and checking the requested interpreter version.

## Secrets

- `CENTRAL_CI_DISPATCH_TOKEN`: source-repository secret; fine-grained token with Contents: write only on the central repository.
- `CENTRAL_CI_STATUS_TOKEN_<REPOSITORY>`: one central-repository secret per source repository; each fine-grained PAT has Commit statuses: write on exactly that one source repository. Use the uppercase repository slug with hyphens replaced by underscores, for example `CENTRAL_CI_STATUS_TOKEN_AXIAL_VECTOR` or `CENTRAL_CI_STATUS_TOKEN_THREE_LAYER_FICK_DIFFUSION`. The legacy `CENTRAL_CI_STATUS_TOKEN` is temporarily accepted only as a fallback for the three-layer pilot.
- `CENTRAL_CI_PRIVATE_READ_TOKEN`: Contents: read only on onboarded private source repositories.
- `CENTRAL_CI_PRIVATE_REPOSITORIES`: JSON allowlist for private repositories. Private repository names remain outside the public registry.

Private logs and artifacts are not uploaded to the public central repository. Project test commands receive no dispatch token, status token, or private source-read token. The private read token is scoped to the private checkout step. The status-report job selects a token by exact repository name and never reuses one repository's token for another repository.

## Scope

Centralize syntax, unit/regression/integration tests, schema and provenance checks, and manuscript builds. Keep primary scientific calculations, production scans, hardware diagnostics, release publishing, deployment, and intentional write-back workflows project-local. GitHub Actions remains independent verification, not the primary scientific compute environment.

## Verified pilot

The `three-layer-fick-diffusion` pilot passed:
- PR-head manual source dispatch: [central run #47999592237](https://github.com/lm846802297-bit/high-energy-theory-research/actions/runs/47999592237), source SHA `0337824cc55f93921fb52f78cb3943b5912517a9`.
- Main-branch push: [central run #48000397420](https://github.com/lm846802297-bit/high-energy-theory-research/actions/runs/48000397420), source SHA `769d5884798f5fffa47b10b14f666f00ab5c61e6`.
- Research-branch push: [central run #48002088912](https://github.com/lm846802297-bit/high-energy-theory-research/actions/runs/48002088912), source SHA `4a88551d686f97cf2b64f29dfce66ba46a631665`.
- Automatic PR workflow-run bridge: [central run #48004479191](https://github.com/lm846802297-bit/high-energy-theory-research/actions/runs/48004479191), source SHA `5474ec29aa9a6d1e58262000647a733f498e4cf0`.

All four initial central builds passed exact-SHA checkout, LaTeX compilation, PDF validation, artifact upload, and source status callback. The final retirement was completed in source PR #30: PR-head central build [#48008023837](https://github.com/lm846802297-bit/high-energy-theory-research/actions/runs/48008023837) passed on SHA `648daf84d9ab2c8787f45cf1bbb867b15e563f84`, and post-merge main build [#48008383234](https://github.com/lm846802297-bit/high-energy-theory-research/actions/runs/48008383234) passed on SHA `46253be669a7c54665f1eee46ff3dda00551c9fd`. The source repository's `.github/workflows/latex-build.yml` has been deleted. The central source adapter retains an operator-triggered exact-SHA `workflow_dispatch`; fork PRs are skipped and no local LaTeX fallback remains.
