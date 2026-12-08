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
| three-layer-fick-diffusion | Main and supplementary LaTeX build | Centralize manuscript compilation and PDF integrity checks | PR-head central run [#47999592237](https://github.com/lm846802297-bit/high-energy-theory-research/actions/runs/47999592237) and main-branch central run [#48000397420](https://github.com/lm846802297-bit/high-energy-theory-research/actions/runs/48000397420) both passed; exact source SHAs and commit-status callbacks verified; [PR #11](https://github.com/lm846802297-bit/three-layer-fick-diffusion/pull/11) merged; legacy workflow retained for automatic PR events and research-branch pushes while `pull_request_target` startup failure is resolved |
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

The central dispatcher is merged on main at `400753bf1d8a78e5e333d1a11afa433878a52a37`. The pilot owner has confirmed both narrowly scoped secrets are configured. Manual run #47993766168 passed on source SHA `5a36ed6ca123ba771493cc7d612a8d803260d3af` and posted a `success` commit status. The source-side `repository_dispatch` event adapter remains to be exercised. The two PATs expire on 2027-01-07 and must be rotated before expiry.

Do not disable the original project workflow until the source-event dispatch path has also passed and the central run has been observed on the PR and a main-branch commit.

## Acceptance
- Dispatch carries the exact 40-character source SHA and central checkout verifies it.
- Repository and profile are allowlisted.
- Project commands receive no dispatch, private-read, or status token.
- Private logs and artifacts are not published to the public central repository.
- The source commit receives a Central CI status.
- Existing CI is disabled only after end-to-end central execution passes.
- Primary scientific calculations, production scans, hardware diagnostics, deployments, and release workflows remain in their appropriate execution environments.

## Pilot credential rotation

The repository owner confirmed the two least-privilege pilot PATs are configured and each is scoped to one repository. Both expire on 2027-01-07; rotate them before expiry and update the corresponding Actions Secrets.
