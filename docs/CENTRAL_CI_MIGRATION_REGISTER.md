# Central CI Migration Register

| Repository | Existing CI evidence | Planned central scope | Status |
|---|---|---|---|
| axial-vector | Large workflow collection; includes structured results, standards, regressions, LaTeX and many manual research jobs | Move bounded push/PR software checks; keep primary scientific runs and manual benchmarks local | Inventory and per-workflow classification required |
| non-gaussian-multiparticle-production | Standards-adoption validation | Centralize standards validator | Pending adapter and manifest |
| off-shell-vector-polarization | Standards-adoption validation | Centralize standards validator | Pending adapter and manifest |
| radiative-dark-matter-nuclear-currents | Research-document and standards checks | Centralize document and standards validators | Pending adapter and manifest |
| three-layer-fick-diffusion | Main and supplementary LaTeX build | Centralize manuscript compilation | Pending adapter and manifest |
| xsm-electroweak-transition | Standards-adoption and tests | Centralize tests and standards validation | Pending adapter and manifest |
| LZ-3-body-for-hdm (private) | Lean, structured-result, standards, and many research workflows | Bounded CI after private allowlist and credentials | Private onboarding pending |
| hkmg-gaa-nanosheet-theory (private) | Python unit tests documented in README | Python regression manifest | Private onboarding pending |
| kapitza-waveform-optimization (private) | Manuscript and research archive | Only build/regression CI | Private onboarding pending |
| mathematics-research (private) | Formal proof archive | Lean build after toolchain pinning | Private onboarding pending |
| robin-capture-jsp (private) | Numerical and manuscript archive | Bounded tests and LaTeX build | Private onboarding pending |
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
