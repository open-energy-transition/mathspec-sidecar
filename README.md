# mathspec-sidecar-oeo

Give the names in a [mathspec](https://github.com/energy-models/mathspec) spec a meaning and a unit, and check the units without data.

A spec stays unchanged. A sidecar YAML file sits next to it and links each name to a class in the [Open Energy Ontology](https://openenergyplatform.org/viewer/oeo/) (OEO) and to a unit. The tool then does three things:

- **check:** validates the sidecar against the spec and the OEO, and checks that every bound, constraint, `adds_to` target and objective has consistent units.
- **coverage:** prints a Markdown table of how well the OEO covers the spec's names.
- **compare:** prints a Markdown table that lines up the names of several specs by OEO class.

It is an internal prototype of OET (Open Energy Transition). It reads specs through mathspec's public API only.

## Install

The project uses [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/open-energy-transition/mathspec-sidecar.git && cd mathspec-sidecar
uv sync
uv run pytest
```

The first command that needs the OEO downloads the pinned release (`oeo-full.owl`, about 4 MB) into `~/.cache/mathspec-sidecar-oeo/`. Later runs work offline.

## Pinned versions

| Dependency | Version |
|---|---|
| mathspec | `0.5.0a1` |
| OEO | `2.14.0` |
| Units | [pint](https://pint.readthedocs.io), with `EUR`, `USD` and `GBP` as their own dimensions and no exchange rates |

Each sidecar repeats both versions. The tool refuses a sidecar whose versions differ from the installed mathspec or the loaded OEO.

## Sidecar format

```yaml
oeo_version: '2.14.0'
mathspec_version: '0.5.0a1'
dimensions:
  snapshot: { about: oeo:OEO_00030033, match: close }
names:
  Generator_p_nom: { about: oeo:OEO_00010257, match: exact, unit: MW }
  Generator_marginal_cost: { about: oeo:OEO_00040008, match: exact, unit: EUR/MWh }
  total_cost: { unit: EUR/h, note: the fragment has no snapshot weighting }
```

- `dimensions:` and `names:` take names the spec declares. An unknown name is an error with a "did you mean" hint.
- `about:` is an OEO class as an `oeo:` prefixed identifier. It must exist in the pinned release and must not be deprecated.
- `match:` rates the link as `exact`, `close` or `broad`, or `none` when no class fits. `about:` needs a match other than `none`.
- `unit:` is a pint unit string, such as `MW`, `EUR/MWh` or `1` for dimensionless. It is allowed on parameters, variables and expressions only.
- `note:` is free text. Use it to explain a `broad` or `none` match.

Every entry is optional. A name without a unit makes the checks that use it "unchecked", never "passed". Full examples are in `examples/semantics/`.

## Commands

Check a sidecar and the units of a spec. It exits with 1 on any unit issue.

```bash
uv run mathspec-oeo check tests/fixtures/specs/times_capacity.yaml examples/semantics/times_capacity.yaml
```

Print the OEO coverage of a spec.

```bash
uv run mathspec-oeo coverage tests/fixtures/specs/library_generator.yaml examples/semantics/library_generator.yaml
```

Compare several specs by OEO class. Pass each spec and its sidecar as `SPEC=SIDECAR`.

```bash
uv run mathspec-oeo compare \
  tests/fixtures/specs/library_generator.yaml=examples/semantics/library_generator.yaml \
  tests/fixtures/specs/times_capacity.yaml=examples/semantics/times_capacity.yaml \
  tests/fixtures/specs/osemosys.yaml=examples/semantics/osemosys.yaml
```

The vendored specs in `tests/fixtures/specs/` are the PyPSA generator and TIMES capacity examples from mathspec, and the full OSeMOSYS (Open Source Energy Modelling System) model from `osemosys-mathspec`. Each has a sidecar in `examples/semantics/`.

## Findings

`docs/findings.md` reports the coverage hit rate, the OEO gaps, what the unit checks found and a recommendation. Drafts for an upstream comment and for OEO term proposals are in `docs/drafts/`.
