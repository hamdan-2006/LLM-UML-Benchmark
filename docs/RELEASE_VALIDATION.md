# Release Validation Checklist

> **Document status:** Normative for LLM-UML Benchmark v1.0 unless explicitly labeled informative or planned.  
> **Benchmark release:** Version 1.0  
> **Implemented release scope:** Task 1 — Diagram → Structured UML JSON  
> **Supported diagram types:** Use Case, Class, and Sequence


## Documentation

- [ ] Version and scope are consistent across files.
- [ ] Task status is accurate.
- [ ] prompts, schemas, and metrics are documented.
- [ ] changelog and citation instructions are current.

## Dataset

- [ ] Exactly 90 unique indexed cases.
- [ ] 30 cases per diagram type and 10 per complexity/type cell.
- [ ] Every required file exists.
- [ ] JSON and schema validation pass.
- [ ] PlantUML sources render successfully.
- [ ] PNGs pass visual inspection.
- [ ] relationship endpoints and message orders pass referential checks.
- [ ] checksums are generated.

## Code

- [ ] Python compilation passes.
- [ ] editable installation passes.
- [ ] deterministic offline tests pass.
- [ ] critical lint checks pass.
- [ ] experiment/evaluation CLIs load.
- [ ] no secrets, caches, temporary archives, or generated runs are included unintentionally.

## Experiment readiness

- [ ] API environment check provides clear errors.
- [ ] pilot preflight identifies nine expected cases.
- [ ] full preflight identifies 90 expected cases.
- [ ] model IDs/settings are captured in manifests.
- [ ] raw and parsed outputs are preserved.

## Publication package

- [ ] release tag created;
- [ ] license included;
- [ ] DOI/repository link recorded when available;
- [ ] known limitations documented;
- [ ] archive can be extracted and validated from a clean environment.

A validation claim must state which checks were actually executed. Live provider calls must not be reported as validated when credentials were unavailable.
