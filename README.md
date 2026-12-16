# High-Energy Theory Research

- Mandatory research compute architecture and reproducibility policy: [RESEARCH_COMPUTE_POLICY.md](RESEARCH_COMPUTE_POLICY.md)

简体中文版本：[README.zh-CN.md](README.zh-CN.md)。

A shared infrastructure repository for high-energy-theory research. It maintains reusable workflows, Skills, research standards, schemas, templates, tests, and navigation metadata. Project-specific research records, source code, calculations, validation outputs, and artifacts are maintained in their respective project repositories.

## Shared Research Standards

The [Central Research Standards Index](docs/governance/CENTRAL_STANDARDS_INDEX.md) is the single entry point for shared research governance, task handoff, quality gates, compute, provenance, archival, structured records, review, and Git integration. Downstream projects adopt standards by a reviewed PR pinned to a full central commit SHA; project-specific physics procedures remain in their own repositories.

## Scientific Diff Workflow

A **scientific diff** is more than a text or code comparison. It records what changed in a research state, why it changed, what evidence supports the change, which checks were performed, and which downstream results or claims may be affected.

The workflow is designed for theoretical particle physics, UV–EFT matching, perturbative calculations, numerical phenomenology, and manuscript/reviewer-response work. It organizes evidence; it does **not** replace scientific judgment or prove a result correct merely because a workflow completed.

### Start here

0. Before every task, read [AGENTS.md](AGENTS.md) and the [Central Research Standards Index](docs/governance/CENTRAL_STANDARDS_INDEX.md).
1. Read the [Research Governance Standard](docs/RESEARCH_GOVERNANCE_STANDARD.md) and [detailed User Guide](docs/USER_GUIDE.md) for project setup, workstreams, research changes, evidence, validation, and review.
2. Read [the workflow specification](docs/scientific-diff-workflow.md) and [Research Quality Gate](docs/governance/RESEARCH_QUALITY_GATE.md).
3. Prepare a [Research Task Brief](templates/research-task-brief.md) before substantive work. Copy [the research-change template](templates/research-change.md) to record the resulting scientific change.
4. Use [the claim–evidence matrix template](templates/claim-evidence-matrix.md) to track the support for important physical statements.
5. Apply [the review checklist](docs/review-checklist.md) before marking a change complete or synchronizing it into a manuscript.
6. Use the [project registry](projects/README.md) to locate project-specific research repositories. The canonical RC-001 archive is maintained in [axial-vector-review-response](https://github.com/lm846802297-bit/axial-vector-review-response/tree/main/research/rc001-vll-higgs-singlet-uv-eft).
7. Use the [project registry](projects/README.md) to distinguish top-level research projects from workstreams and research-change records. The VLL–Higgs–Singlet UV–EFT workstream belongs to the parent project axial-vector-model-building; it is not a separate top-level project.
8. For the reusable research Skill, start at [SKILL.md](skills/high-energy-theory-research/SKILL.md), then read its reference guides.
9. Review [repository status](docs/REPOSITORY_STATUS.md), [open issues](docs/OPEN_ISSUES.md), and the [normative decision register](docs/governance/DECISION_REGISTER.md) before changing candidate schemas.
10. Read the [v1.6.5 design baseline](docs/design/high-energy-theory-research-Skill-v1.6.5.md), the [v1.6.7 consolidated design/implementation report](docs/design/high-energy-theory-research-Skill-v1.6.7.md), and the [v1.6.6 Artifact-identity candidate clarification](schema/v1.4.3.7/audit/高能理论物理研究-Skill-详细设计文档-v1.6.6-Artifact身份语义候选修订.md).
11. Follow the mandatory [calculation-result archival policy](docs/CALCULATION_RESULT_ARCHIVAL_POLICY.md), including original-plus-extracted archive bundles, stage manifests, and GitHub read-back verification; use the [archive manifest](templates/research-archive-manifest.json) and [stage README](templates/research-archive-stage-README.md) templates.
12. Follow the [Generated Figure and Report Artifact Policy](docs/GENERATED_FIGURE_AND_REPORT_POLICY.md): archive source data, plotting code, configuration, and provenance; generate routine rendered PDFs/PNGs/SVGs on demand; retain frozen deliverables with their hashes.
13. Follow the project-wide [Research Compute Policy](RESEARCH_COMPUTE_POLICY.md): ordinary GPT chat uses ChatGPT Linux; Codex/Work may use the user's Windows local environment or a GPT-managed cloud computer; GitHub is the canonical archive and Actions is for independent verification.
14. Follow the normative [Git merge strategy and commit-history policy](docs/governance/GIT_MERGE_POLICY.md): substantive research PRs default to merge commits.

### Core chain

Scientific question → baseline and assumptions → derivation → computation → verification → physical claim → manuscript.

Every arrow should be traceable. A change to an upstream assumption or formula must trigger an impact review of dependent calculations, plots, constraints, and manuscript statements.

### Repository layout

- **docs/scientific-diff-workflow.md** — workflow, definitions, status model, and physics-specific guidance.
- **projects/** — top-level project registry and project/workstream hierarchy; navigation metadata only at this stage.
- **docs/USER_GUIDE.md** — detailed operating manual for project setup, research changes, calculation evidence, validation, and migration discipline.
- **RESEARCH_COMPUTE_POLICY.md** — normative separation of primary computation, GitHub archival, and independent Actions verification.
- **docs/CALCULATION_RESULT_ARCHIVAL_POLICY.md** — mandatory rules for native outputs, original-plus-extracted research bundle archival, stage manifests/archive states, run provenance, checksums, large-file storage, and remote read-back verification; see the [Chinese version](docs/CALCULATION_RESULT_ARCHIVAL_POLICY.zh-CN.md).
- **docs/PROJECT_REGISTRY_AUDIT.md** — scope and evidence of the Phase A registry/path pre-audit, including explicit limits on unrun tests and future file migration.
- **docs/review-checklist.md** — checks for scientific changes and manuscript synchronization.
- **docs/design/** — retained design baseline and consolidated implementation report.
- **docs/governance/** — normative decisions and fingerprint-contract review.
- **templates/research-change.md** — record for an individual research change.
- **templates/project-record.md** — template for registering a top-level research project or a nested workstream.
- **templates/claim-evidence-matrix.md** — generic template for a new claim–evidence ledger.
- **Project-specific research repositories** — canonical scientific records, calculation source, native outputs, validation records, and artifacts remain in their respective project repositories; this central repository retains navigation metadata only.
- **schema/v1.4.3.7/** — candidate JSON Schemas, fixtures, validators, migration prototype, audit reports, and requirement/test traceability.
- **skills/high-energy-theory-research/** — reusable Skill entry point, reference guides, fingerprinting, structured-record validation, and project-registry validation tools.
- **tests/eval-cases/** — bounded analytic-matrix and UV–EFT hard-derivative pilot cases.
- **tests/unit/** — regression tests for the Skill scaffold, record validator, fingerprints, migration reference resolution, and pilots.

## Research Skill and schema candidate

**Status: development / candidate stage. No formal schema release is declared.**

- Research design baseline: v1.6.5.
- Artifact-identity clarification: v1.6.6 candidate; its normative decisions remain pending approval.
- Consolidated design/implementation report: v1.6.7.
- Schema package: `schema/v1.4.3.7/`, imported as a candidate bundle.
- The candidate contains 25 JSON Schema entry points, 83 indexed fixtures, cross-record validation, a conservative migration prototype, a directory-manifest helper, audit reports, and traceability data.
- The canonical `manifest.fixture_index` is version-matched to `1.4.3.7-candidate`; `manifest.legacy_fixture_index` preserves the `1.4.3.6-candidate` expectation baseline. Both digests and version relationships are checked.
- The project-record validator is `skills/high-energy-theory-research/scripts/validate_project_records.py`. It supports JSON/YAML parsing, candidate-schema checks, bounded reference and ID validation, status/reason consistency, and local source/artifact path checks.
- The end-to-end UV–EFT pilot checks a bounded hard-kernel derivative and small-`r` expansion against independent Feynman-parameter quadrature. It does not establish completeness of the full UV diagram set, full dimension-six basis reduction, or scientific acceptance of a final Wilson coefficient.

## Operating principles

- Preserve the baseline; do not silently overwrite prior results.
- Separate assumptions, derivations, code, numerical outputs, evidence, and claims.
- Record the exact scope and conditions under which a result holds.
- Distinguish calculation completion from independent verification and claim confirmation.
- Mark checks as not applicable only with a reason; mark missing evidence as unresolved, not passed.
- Keep manuscript wording no stronger than the verified evidence.
- Use Git diffs for versioned text/code, and record hashes or metadata for notebooks, datasets, generated figures, and other artifacts that ordinary text diffs cannot meaningfully compare.

## Local validation

A historical pre-integration validation run for PR HEAD `5c5b10b6889c2e4146d0a696fde16f2b3ca847bf` passed its bounded candidate workflow on 2026-10-21 ([recorded run](https://github.com/lm846802297-bit/high-energy-theory-research/actions/runs/39542332657)). Its results included 25/25 schema entry points, 83/83 fixture expectations, 16/16 semantic cases, 29/29 integration tests, 36/36 repository unit tests, Python compilation, 8/8 bounded physics-audit cases, and a 22-record project graph with zero errors/warnings. These results apply only to that historical SHA and do not establish complete Schema coverage, historical migration compatibility, or scientific correctness. The separate Mathematica verification script was not run in that historical workflow.

The owner reports a rules-v5 local verification on code/test HEAD `0799dada7eaa8dcd08b8db2f2311a844335d7198`:

- Directory-manifest tests: 7/7 passed.
- Migration regression tests: 33/33 passed.
- Integration tests: 30/30 passed.
- Full `tests/unit` suite: 83/83 passed.
- Python compilation: passed.
- Full Schema validator: 68/68 checks, 83/83 candidate fixture outcomes, 16/16 semantic cases, and 125 trace rows passed.

The MIG-014 dependent-reference withholding regression and the new directory-manifest safety tests passed. The Schema report was generated in a temporary directory and did not replace the checked-in historical report. Four legacy `1.4.3.6-candidate` Fixture expectation mismatches remain separately recorded. The original v1.4.3.6 archive is unavailable, so its byte-for-byte lineage remains unverified.

A subsequent static review found a DD-ART-010 migration gap: Task Execution Contract hashes could be carried forward without target-payload revalidation, and a missing `alternative_identity_methods` registry could pass because the candidate Schema makes it optional. The migrator and contract were advanced to rules v6 (MIG-015), with regression tests for the registry/hash guard and source-root symlink rejection. The owner later reported full local validation on exact pre-sync HEAD `9bebbdf279fefba098fa237915ff71361103201a`: directory-manifest 8/8, migration regression 36/36, integration 30/30, full unit tests 87/87, Python compilation, and Schema validation 68/68 checks, 83/83 candidate Fixture outcomes, 16/16 semantic cases, and 125 trace rows. These are local results, not GitHub Actions evidence; the provisional directory-manifest vector remains non-normative.

GitHub Actions remains unverified for this phase. These local results do not establish full historical v1.3 compatibility, complete cross-record/state-machine semantics, scientific correctness, or transaction safety. The current candidate remains unreleased; DD-ART-007 through DD-ART-010 remain pending owner approval and `commit_allowed=false` remains mandatory.

### Latest local verification and CI boundary — 2026-10-24

The repository owner reports that the pre-sync PR HEAD `9bebbdf279fefba098fa237915ff71361103201a` passed: directory-manifest tests 8/8, migration regression 36/36, integration 30/30, full unit tests 87/87, Python compilation, and Schema validation 68/68 checks, 83/83 candidate Fixture outcomes, 16/16 semantic cases, and 125 trace rows. Four historical `1.4.3.6-candidate` Fixture expectation differences remain; they were not rewritten.

The Schema validation report was generated outside the repository under the desktop environment's `%TEMP%\schema-validation-pr6-*` directories. Two such directories remain because recursive deletion was denied; no repository files were deleted. The exact `9bebbdf` temporary path was not included in the handoff record.

GitHub Actions Run [#40013524904](https://github.com/lm846802297-bit/high-energy-theory-research/actions/runs/40013524904) failed before a runner or any workflow step was recorded (`runner_id=0`, empty runner name, empty steps, no artifact). A main-branch commit also records that GitHub Actions could not allocate a runner. The exact account/organization-level cause is not exposed by the available run evidence. Do not treat this as a code-test failure or a passing CI run.

### Validation commands

```bash
python -m pip install -r requirements-dev.txt
python schema/v1.4.3.7/tools/schema-v1.4.3.6-validate.py schema/v1.4.3.7
python schema/v1.4.3.7/tests/integration/test_v1_4_3_7.py
python -m unittest discover -s tests/unit -v
python skills/high-energy-theory-research/scripts/validate_project_registry.py --registry projects/registry.yaml --repo-root .
python skills/high-energy-theory-research/scripts/validate_project_records.py path/to/project/records --project-root path/to/project
```

## Governance and release limits

Do not treat the candidate as an approved release until all release gates have been addressed:

1. DD-ART-007 through DD-ART-010 are recommendations, not approvals; obtain explicit normative decisions.
2. Fixture-index semantics are now explicit: the canonical index matches `1.4.3.7-candidate`, and the legacy `1.4.3.6-candidate` index is preserved separately. The unavailable source archive means byte-for-byte source-archive equality remains unverified.
3. The source-aware `validation_ids` resolver has positive and negative synthetic regression cases. Missing or ambiguous targets remain unresolved; migration stays staging-only with `commit_allowed=false`. Full historical v1.3 compatibility and transactional commit/rollback remain blocked.
4. Expand semantic/state-machine coverage and verify directory manifests against actual filesystem contents.
5. Define and review the `FingerprintInputs` field and hashing contract, then complete the structured record coverage needed for full reproducibility acceptance.
6. Implement scientific acceptance tests for real research tasks before claiming end-to-end scientific reproducibility.

## Scientific integrity boundary

Passing software tests is not proof of a correct physical derivation. A correct derivation is not, by itself, proof that a numerical implementation or an experimental constraint has been applied correctly. The relevant checks depend on the model, approximation, renormalization scheme, data, and observable.

This workflow makes those dependencies explicit; it does not certify physics automatically. A candidate schema or completed merge must not be described as scientific approval of the UV–EFT matching, a Wilson coefficient, or an experimental-acceptance claim.


## Central CI

- [Central CI dispatch protocol](docs/CENTRAL_CI_DISPATCH.md)
- [Central CI migration register](docs/CENTRAL_CI_MIGRATION_REGISTER.md)
