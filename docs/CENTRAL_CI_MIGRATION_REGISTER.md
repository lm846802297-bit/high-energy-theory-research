# Central CI Migration Register

This public register tracks the user's repositories with executable CI workflows. Private repository names are intentionally excluded from this public file; private onboarding inventory belongs in the restricted central configuration.

## Research repositories

| Repository | Existing CI evidence | Planned central scope | Status |
|---|---|---|---|
| axial-vector | 140 workflows on main; includes structured-result, standards, regression, LaTeX, and many manually triggered research jobs | Move bounded push/PR software checks; retain primary scientific runs, production scans, and manual benchmarks locally | Workflow-by-workflow classification required |
| ColliderAgent | 2 workflows: structured-result and standards-adoption validation | Centralize Python record validators | Candidate; add Python toolchain profile and manifest |
| non-gaussian-multiparticle-production | Standards-adoption validation | Central CI owns standards-lock, task-provenance, report, and run-manifest validation | Fully migrated: PR-head and post-merge main central runs passed for both manifest onboarding PR #25 and local-workflow retirement PR #26; final main `01d61401ac1aa595a8034a602a680b3579894558` has `Central CI: success` ([#48012587803](https://github.com/lm846802297-bit/high-energy-theory-research/actions/runs/48012587803)); old `standards-adoption-validation.yml` retired in [PR #26](https://github.com/lm846802297-bit/non-gaussian-multiparticle-production/pull/26) |
| off-shell-vector-polarization | Standards-adoption validation | Central CI owns standards-lock, task-provenance, report, and run-manifest validation | Fully migrated: PR-head and post-merge main central runs passed for both manifest onboarding [PR #8](https://github.com/lm846802297-bit/off-shell-vector-polarization/pull/8) and local-workflow retirement [PR #9](https://github.com/lm846802297-bit/off-shell-vector-polarization/pull/9); final main `ffdb76664f1994aea27ae90974d8e2d1611cb015` has `Central CI: success` ([#48016412117](https://github.com/lm846802297-bit/high-energy-theory-research/actions/runs/48016412117)). The final tree has no task provenance, report, or `run_manifest.json` records to validate. |
| radiative-dark-matter-nuclear-currents | Research-document integrity, standards, native AFH/VV data checks, and VV baseline import tests | Central CI owns the existing documentation/provenance and standards validation suite | Adapter bootstrap merged in [PR #15](https://github.com/lm846802297-bit/radiative-dark-matter-nuclear-currents/pull/15); central manifest [PR #16](https://github.com/lm846802297-bit/radiative-dark-matter-nuclear-currents/pull/16) is Draft pending repository-scoped dispatch/status secrets; both original workflows remain active. The current tree includes one native AFH run manifest and an imported LZ task-provenance/report pair; the latter retains its original-repository identity. |
| three-layer-fick-diffusion | Main and supplementary LaTeX build | Central CI owns manuscript compilation and PDF integrity checks | Fully migrated: PR-head build [#48008023837](https://github.com/lm846802297-bit/high-energy-theory-research/actions/runs/48008023837) passed on exact PR SHA; post-merge main build [#48008383234](https://github.com/lm846802297-bit/high-energy-theory-research/actions/runs/48008383234) passed on exact main SHA; source commit statuses successful; local `.github/workflows/latex-build.yml` retired in [PR #30](https://github.com/lm846802297-bit/three-layer-fick-diffusion/pull/30) |
| xsm-electroweak-transition | Python 3.13 pytest suite and standards-adoption validation | Central CI owns project tests and standards-lock/task/run provenance validation | Regular checks migrated: manifest [PR #7](https://github.com/lm846802297-bit/xsm-electroweak-transition/pull/7) and fallback-routing [PR #8](https://github.com/lm846802297-bit/xsm-electroweak-transition/pull/8) merged. Final main `222752dc834800d9cf6e36554e0a1b83bca0e168` received `Central CI: success` ([run #48076562273](https://github.com/lm846802297-bit/high-energy-theory-research/actions/runs/48076562273)); 25 tests, 20 subtests, and standards validation passed. Duplicate regular local runs are retired; local fallbacks remain for forks, pre-manifest heads, differing PR merge trees, and manual dispatch. Fork routing was simulated locally; a hosted fork PR has not been tested. |
| research-compute-control | Windows/GPU diagnostics and native data-generation jobs | Keep hardware diagnostics and primary compute local | Excluded from generic central CI |

## Other public software repositories

| Repository | Existing CI evidence | Centralization decision | Reason / status |
|---|---|---|---|
| dsh-chatgpt-web | Linux Bun/Node tarball smoke, build, type-check, and tests | Centralize build/test CI | Candidate; needs pinned Bun/Node toolchain profile |
| buaa-hep-lab | Node module-boundary checks, agent preflight tests, dependency audit, plus deployment workflows | Centralize no-deploy validation; retain deployment and isolated Worker publishing locally | Candidate; Node 24 profile and audit artifact mapping |
| dsh-yuanbao-t2i | Ubuntu/Windows × Node 22/24 CI matrix, plus intentionally failing notification self-test | Centralize main test matrix later; retain issue notification and deliberate-failure self-test locally | Requires matrix and Windows runner support |
| mdlight | Windows native build, WebView2 runtime, full test suite, executable artifact | Retain locally until central Windows runner profile is implemented | Windows/WebView2-specific |
| swiftwind-accelerator | Android/JDK/Gradle build and unit tests | Centralize after Android SDK runner profile is implemented | Android toolchain-specific |
| lab-orbit | Deployment workflows | Retain locally | Deployment, not generic test CI |
| codex-cockpit | Release verification and publishing | Retain locally | Release workflow |
| SuperGoodViewer | Release workflow | Retain locally | Release workflow |

## Private research repositories

Private repositories are tracked only in the private allowlist and private onboarding plan. The initial migration candidates include Python regression, Lean builds, numerical validators, and manuscript builds. Private onboarding requires a separate least-privilege read credential, no public logs/artifacts, and a review of untrusted PR execution.

## Activation prerequisites

The central dispatcher is merged on main at `400753bf1d8a78e5e333d1a11afa433878a52a37`. The pilot owner has confirmed both narrowly scoped secrets are configured. Source-side manual dispatch, main-branch push, research-branch push, and the trusted PR `workflow_run` bridge all passed. Four exact source commits received successful `Central CI` statuses. The two PATs expire on 2027-01-07 and must be rotated before expiry.

Legacy local push triggers were removed after their central replacements passed. The local same-repository PR build was retired in PR #26 after the trusted PR workflow-run bridge passed on a real PR head SHA. The three-layer local LaTeX workflow has been retired. The xSM project retains its explicitly scoped local fallbacks for fork PRs, pre-manifest heads, differing PR merge trees, and manual dispatch.

## Acceptance
- Dispatch carries the exact 40-character source SHA and central checkout verifies it.
- Repository and profile are allowlisted.
- Project commands receive no dispatch, private-read, or status token.
- Private logs and artifacts are not published to the public central repository.
- The source commit receives a Central CI status.
- Retire each legacy trigger only after its central replacement passes on the corresponding event and exact source SHA.
- Primary scientific calculations, production scans, hardware diagnostics, deployments, and release workflows remain in their appropriate execution environments.

## Pilot credential rotation

The repository owner confirmed the two least-privilege pilot PATs are configured and each is scoped to one repository. Both expire on 2027-01-07; rotate them before expiry and update the corresponding Actions Secrets.

## Per-repository credentials for scale-up

Each onboarded source repository needs its own `CENTRAL_CI_DISPATCH_TOKEN` secret, scoped to Contents: write on the central repository only. The central repository needs a separate `CENTRAL_CI_STATUS_TOKEN_<REPOSITORY_SLUG>` secret for each source repository, scoped to Commit statuses: write on that source repository only. The central status callback selects tokens by exact repository name; it does not share a write-capable token across projects. The current pilot's legacy `CENTRAL_CI_STATUS_TOKEN` remains a three-layer-only fallback until its 2027-01-07 expiry/rotation.
