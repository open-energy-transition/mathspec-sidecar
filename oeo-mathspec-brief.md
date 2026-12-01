# Brief: Using the Open Energy Ontology (OEO) to support mathspec

- **Prepared:** 30 Nov 2026 (research snapshot, may be outdated when you read this)
- **Requested by:** Will Usher, Open Energy Transition (OET)
- **Intended reader:** an AI agent or developer picking up this work later

## 1. Goal

Find out how the OEO can give mathspec specs machine-readable meaning, so that a name like `Generator_p_nom` is linked to a shared concept and a unit. Do this without breaking mathspec's design rules, and prove the idea with a small prototype before proposing anything upstream.

## 2. Background

### mathspec (https://github.com/energy-models/mathspec)

- A Python package for writing the specification of an optimisation model (a "spec") as YAML. It checks the spec at load time, with no data, and prints it as math in Markdown, LaTeX and Typst. It does not build or solve models. Engines such as specsolve and linopy do that. Status: alpha, pre-1.0. The YAML format is not frozen.
- Top-level sections in `schema/mathspec.schema.json`: `assumptions, conditions, constraints, description, dimensions, expressions, given, macros, objective, parameters, piecewise, relations, sos, variables, version`.
- Entry fields are limited. For example:
  - `ParameterSpec`: `description, dims, dtype, missing, where`
  - `VariableSpec`: `bounds, description, dims, domain, missing, where`
  - `DimensionSpec`: `description, dtype, one_of, ordered`
- **The schema is closed.** `additionalProperties: false` applies at the top level and on parameter, variable and dimension entries, so you cannot simply add new keys to a spec.
- **There are no units and no unit checking.**
- **The language is deliberately closed** (see `docs/about/limits.md`). A new top-level section must state something no other section states, be checkable without data, and be printable by the typesetter. mathspec refuses helpers for a single domain, and any computation on the data, which belongs in "data preparation".
- **Precedent for sidecar files:** `examples/symbols/*.yaml` maps spec names to printed notation in a separate file, for example `Generator_p_nom: '\mathrm{p}^{\mathrm{nom}}'`. A semantic sidecar can follow the same pattern.
- **Examples from several frameworks:**
  - `examples/pypsa*` and `examples/library/*.yaml`: PyPSA's `n.optimize()`, using PyPSA names
  - `examples/times/capacity.yaml` and `trade.yaml`: TIMES equations such as EQ_CPT and EQ_CAPACT
  - YAML key conventions borrowed from Calliope
- Prior art: specsolve (where the code came from), Calliope (YAML keys), linopy (operator vocabulary).

### OEO (https://openenergyplatform.org/viewer/oeo/)

- An ontology built on BFO, with four modules: `oeo-model`, `oeo-physical`, `oeo-social` and `oeo-shared`.
- Relevant classes confirmed in Nov 2026:
  - *optimisation model* (OEO_00000314)
  - *optimisation* (OEO_00000313)
  - *objective function* (OEO_00000304)
  - *variable* and *objective variable* (OEO_00240004)
- Coverage of individual parameter and quantity concepts has **not** been checked term by term.
- OEMetadata v2 lets table columns on the Open Energy Platform (OEP) point to OEO IRIs (`isAbout`, `valueReference`).
- Related infrastructure: the OEP, model and framework factsheets, and the Open Energy Knowledge Graph (OEKG, which can be queried with SPARQL).

## 3. Opportunities, ranked by value

1. **A semantic sidecar file.** It maps each spec name (parameters, variables, dimensions) to an OEO class IRI and a unit. It needs no change to the mathspec language or to any engine, and it follows the `symbols/` precedent. It would let you line up the PyPSA, TIMES and Calliope formulations by meaning, which supports model comparison and coupling.
2. **Unit checking before any data exists.** This matches mathspec's "check at load" philosophy. Use the OEO for the *identity* of a quantity, and an existing units library (pint, or QUDT) for the *arithmetic*. Do not write your own unit algebra.
3. **Data binding with the OEP.** If spec parameters and OEP table columns share OEO IRIs, a tool can suggest which table and column feeds which parameter. That shortens data preparation.
4. **Auto-generated model descriptions.** mathspec's Program already knows each expression's degree and which variables are integer. Use that to emit OEO/OEKG triples or a draft OEP model factsheet (LP, MILP or QP, plus dimensions and quantities).
5. **Contributing back to the OEO.** The OEO is thin on the structure of the math itself: index sets, relations or mappings, bounds, formulations. mathspec's glossary (`docs/reference/glossary.md`: spec, relation, fragment, formulation, given) could seed OEO term proposals.

## 4. Constraints and risks

- **Granularity mismatch.** Many mathspec names are artefacts of the model, with no counterpart in the real world, for example `p_min_pu`, `cycle_incidence`, `rtp_vintyr`. Annotations must be **optional and partial**, and several names may map to one class.
- **Dimension labels are data.** Mapping carrier or technology labels to OEO classes belongs in data preparation, not in the spec.
- **Version churn.** Both projects are still changing. Pin an OEO release in the sidecar and pin the exact mathspec version (the project advises this).
- **Respect upstream design.** Don't propose new top-level sections unless the prototype shows clear value and the proposal meets the three conditions in `docs/about/limits.md`.

## 5. Suggested tasks

1. **Check this brief is current.** Re-clone mathspec and read `CHANGELOG.md`, the schema and `docs/about/limits.md`. Search mathspec issues and PRs for "unit", "ontology", "OEO", "semantic" and "metadata". The original research couldn't read the issue tracker.
2. **Measure how much the OEO covers.** For every parameter and variable in `examples/library/generator.yaml` and `examples/times/capacity.yaml`, look for a matching OEO class (OEO viewer, TIB Terminology Service, or the OEO GitHub release). Record each as an exact match, a broader-class match, or no match.
3. **Prototype the sidecar.** Draft a format, for example `examples/semantics/<name>.yaml` with `names: {<spec_name>: {about: <OEO IRI>, unit: <unit>}}` and an `oeo_version` field. Write a small standalone checker that:
   - loads a spec through mathspec's public Program API
   - refuses sidecar names the spec doesn't declare (as the symbols tables do)
   - optionally checks unit consistency of expressions with pint
4. **Demonstrate the payoff.** Produce a table comparing PyPSA and TIMES concepts through their shared OEO classes.
5. **Write up the findings.** Report the coverage hit rate, the gaps in the OEO, and a recommendation: whether to propose the sidecar upstream, propose OEO terms, or stop.

## 6. Acceptance criteria

- A coverage table with OEO IRIs and the OEO version used.
- A working sidecar and checker for at least two example specs, written outside mathspec's core, with no schema changes.
- A short recommendation for a go or no-go decision, giving the hit rate and the main gaps.

## 7. Open questions for Will

- Should this become an upstream mathspec feature, an OEO contribution, or an OET-internal tool?
- Which units library: pint, QUDT, or whatever the OEO itself recommends?
- Which OET or OEO contacts to involve, for example people working on PyPSA documentation, the OEO steering committee, or NFDI4Energy?

## 8. Collaboration notes

- OET contributes heavily to PyPSA, and PyPSA's `n.optimize()` is mathspec's flagship example. An OEO-annotated PyPSA spec is a natural joint output with OET's PyPSA work.
- Reuse what already exists (OEMetadata, OEKG, pint or QUDT, mathspec's Program API) instead of building new infrastructure.

## Sources

- mathspec repository: https://github.com/energy-models/mathspec
- mathspec documentation: https://mathspec.readthedocs.io
- OEO viewer: https://openenergyplatform.org/viewer/oeo/
- OEO *optimisation model*: https://toep.iks.cs.ovgu.de/ontology/oeo/OEO_00000314
- OEO *objective variable*: https://toep.iks.cs.ovgu.de/ontology/oeo/OEO_00240004
- OEO *objective function*: https://toep.iks.cs.ovgu.de/ontology/oeo/OEO_00000304
- NFDI4Energy OEO overview: https://nfdi4energy.uol.de/resource/open-energy-ontology/
