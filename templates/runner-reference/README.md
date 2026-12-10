# Windows runner diagnostic reference

`windows-runner-diagnostics.yml.txt` preserves the inactive [control repository diagnostic](https://github.com/lm846802297-bit/research-compute-control/blob/4236ba3465e7fea756e0f7b1959e217e3b0ed2bb/.github/workflows/runner-diagnostics.yml), Git blob `2a6e56c4331f0524b13de0370661ac84d5453519`. It is outside the Actions workflow directory and cannot run as a workflow in this location.

The diagnostic reports CPU, memory, NVIDIA GPU, Python and Wolfram visibility. It does not implement disk preflight, dependency caching, or post-job cleanup. For any future deployment, implement and test those controls against the target machine; limit cleanup to explicitly designated temporary paths and preserve native research outputs and checkpoints. Prefer trusted manual jobs and review runner access, triggers, source pins and permissions before use.

The historical diagnostic exits with failure when `nvidia-smi` is unavailable or fails; it is not a general CPU-only runner readiness check. Python and Wolfram absence are reported but do not themselves fail the diagnostic.
