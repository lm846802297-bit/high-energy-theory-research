# Central CI Migration Register

This public register tracks migration by repository. Private repository names are intentionally kept out of the public infrastructure repository; private onboarding inventory belongs in the encrypted central configuration.

| Repository | Existing CI evidence | Planned central scope | Status |
|---|---|---|---|
| axial-vector | 140 workflows on main; includes structured results, standards, regressions, LaTeX and many manual research jobs | Move bounded push/PR software checks; keep primary scientific runs and manual benchmarks local | Inventory and per-workflow classification required |
| ColliderAgent | 2 workflows: structured-result and standards-adoption validation | Centralize the bounded record validators | Pending adapter and manifest |
| non-gaussian-multiparticle-production | Standards-adoption validation | Centralize standards validator | Pending adapter and manifest |
| off-shell-vector-polarization | Standards-adoption validation | Centralize standards validator | Pending adapter and manifest |
| radiative-dark-matter-nuclear-currents | Research-document and standards checks | Centralize document and standards validators | Pending adapter and manifest |
| three-layer-fick-diffusion | Main and supplementary LaTeX build | Centralize manuscript compilation | Pilot manifest and adapter staged in [PR #11](https://github.com/lm846802297-bit/three-layer-fick-diffusion/pull/11); waiting for central activation |
| xsm-electroweak-transition | Standards-adoption and tests | Centralize tests and standards validation | Pending adapter and manifest |
| Private research repositories | Mix of Python tests, Lean builds, numerical validation and manuscript compilation | Bounded CI after private allowlist, least-privilege read access, and security review | Private onboarding pending |
| research-compute-control | Windows/GPU diagnostics and data-generation jobs | Keep hardware diagnostics and primary compute local | Not a generic CI target |

Application releases, deployments, and non-research utilities are outside this initial research-CI scope.

## Acceptance
- Exact 40-character source SHA is dispatched and checked out.
- Central allowlist and manifest profile are validated.
- Project code receives no write/status/read token.
- Private project logs and artifacts are not published.
- Source commit receives a Central CI status.
- Old push/PR CI is disabled only after an end-to-end central run passes.
- Manual scientific workflows and production calculations remain intact.
