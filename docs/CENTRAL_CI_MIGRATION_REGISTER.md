# Central CI Migration Register

This public register tracks the user's repositories with executable CI workflows. Private repository names are intentionally excluded from this public file; private onboarding inventory belongs in the restricted central configuration.

## Research repositories

| Repository | Existing CI evidence | Planned central scope | Status |
|---|---|---|---|
| axial-vector | 140 workflows on main; includes structured-result, standards, regression, LaTeX, and many manually triggered research jobs | Move bounded push/PR software checks; retain primary scientific runs, production scans, and manual benchmarks locally | Workflow-by-workflow classification required |
| ColliderAgent | 2 workflows: structured-result and standards-adoption validation | Centralize Python record validators | Candidate; add Python toolchain profile and manifest |
| non-gaussian-multiparticle-production | Standards-adoption validation | Centralize standards validator | Candidate; Python profile |
| off-shell-vector-polarization | Standards-adoption validation | Centralize standards validator | Candidate; Python profile |
| radiative-dark-matter-nuclear-currents | Research-document and standards checks | Centralize document, standards, and structured-result validators | Candidate; Python profile |
| three-layer-fick-diffusion | Main and supplementary LaTeX build | Centralize manuscript compilation and PDF integrity checks | PR-head run [#47999592237](https://github.com/lm846802297-bit/high-energy-theory-research/actions/runs/47999592237), main run [#48000397420](https://github.com/lm846802297-bit/high-energy-theory-research/actions/runs/48000397420), research-branch push run [#48002088912](https://github.com/lm846802297-bit/high-energy-theory-research/actions/runs/48002088912), and automatic PR workflow-run bridge [#48004479191](https://github.com/lm846802297-bit/high-energy-theory-research/actions/runs/48004479191) all passed with exact source SHAs and successful status callbacks; [PR #11](https://github.com/lm846802297-bit/three-layer-fick-diffusion/pull/11) and research-branch onboarding [PR #17](https://github.com/lm846802297-bit/three-layer-fick-diffusion/pull/17) merged; local push triggers removed in [PR #18](https://github.com/lm846802297-bit/three-layer-fick-diffusion/pull/18) and [PR #19](https://github.com/lm846802297-bit/three-layer-fick-diffusion/pull/19); local same-repository PR build retired in [PR #26](https://github.com/lm846802297-bit/three-layer-fick-diffusion/pull/26); local fork-PR/manual fallback retained |
| xsm-electroweak-transition | Tests and standards-adoption validation | Centralize software tests and standards validation | Candidate; Python profile |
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

The central dispatcher is merged on main at `400753bf1d8a78e5e333d1a11afa433878a52a37`. The pilot owner has confirmed both narrowly scoped secrets are configured. Source-side `workflow_dispatch` to central `repository_dispatch` passed for the PR head, the main-branch push path passed, and the research-branch push path passed. All three exact source commits received successful `Central CI` statuses. The two PATs expire on 2027-01-07 and must be rotated before expiry.

The legacy push trigger has been removed from the research branch and default-branch workflow definitions after the central research-branch run passed. The legacy pull_request build for PRs targeting main remains active because automatic source-side `pull_request_target` runs still fail before job creation. Retire that last local trigger only after a trusted central PR-dispatch replacement passes on an actual PR.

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
