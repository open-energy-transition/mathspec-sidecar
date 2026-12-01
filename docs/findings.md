# Findings: an OEO semantic sidecar for mathspec

This note reports what a prototype sidecar found on two mathspec example specs. One comes from PyPSA (Python for Power System Analysis) and one from TIMES (The Integrated MARKAL-EFOM System). The OEO is the Open Energy Ontology. A sidecar is a YAML file kept next to a spec that gives each name an OEO class and a unit. The [recommendation](#recommendation) is at the end.

## Coverage

- **OEO version:** 2.14.0 (`owl:versionIRI` https://openenergyplatform.org/ontology/oeo/releases/2.14.0/oeo.owl), from the pinned `oeo-full.owl`.
- **mathspec version:** 0.5.0a1. Specs: the vendored `library_generator.yaml` and `times_capacity.yaml`.
- **Sidecars:** `examples/semantics/library_generator.yaml` and `examples/semantics/times_capacity.yaml`.

### Method

1. Searched every OEO entity in the cached OWL file by `rdfs:label`, by alternative term (`IAO_0000118`, which also holds the German labels and acronyms), by `oboInOwl:hasExactSynonym` and by definition (`IAO_0000115`).
2. Cross-checked the candidates in the search API of the TIB (German National Library of Science and Technology) Terminology Service. Every OEO class TIB returned also exists in the cached file.
3. Read each candidate's definition and chose the class that denotes the quantity, not the process or role. No chosen class is `owl:deprecated`.
4. Classified each match with SKOS (Simple Knowledge Organization System) mapping terms: `exact`, `close`, `broad` (the OEO class is more general) or `none`.

### PyPSA generator (`library_generator.yaml`)

| Name | Kind | Description (from the spec) | OEO CURIE | OEO label | Match | Unit | Note |
|---|---|---|---|---|---|---|---|
| `snapshot` | dimension | dispatch periods | `oeo:OEO_00030033` | time step | close | | PyPSA labels a snapshot by its start time and weights it separately. |
| `port` | dimension | the connections components make, one label per connection | | | none | | OEO *port* (`OEO_00320032`) is a harbour for ships. *Grid node* (`OEO_00000296`) is the bus, not the connection. |
| `generator` | dimension | generating units, each on one port | `oeo:OEO_00000334` | power generating unit | close | | A PyPSA generator often aggregates several units. |
| `Generator_p_nom` | parameter | nominal power | `oeo:OEO_00010257` | power capacity | exact | MW | |
| `Generator_marginal_cost` | parameter | cost of one unit of output | `oeo:OEO_00040008` | marginal cost | exact | EUR/MWh | |
| `Generator_p` | variable | what a generator produces in a snapshot | `oeo:OEO_00000333` | power | broad | MW | The generator's dispatch. OEO has only power in general. |
| `Port_p` | given variable | declared by the surface, and fixed at each generator's port by `Generator_injection` | `oeo:OEO_00000333` | power | broad | MW | A flow at a connection. OEO has no such class. |
| `Generator_cost` | expression | (none) | `oeo:OEO_00020145` | variable cost | close | EUR/h | A cost rate, not a cost amount. |
| `total_cost` | given expression | (none) | `oeo:OEO_00020116` | system cost | close | EUR/h | EUR/h because the fragment has no snapshot weighting. |

### TIMES capacity (`times_capacity.yaml`)

TIMES units are user-chosen. The sidecar uses GW for capacity, PJ/a for activity and MEUR for costs. With this choice EQ_CPT is GW on both sides, EQ_CAPACT_UP is PJ/a on both sides (`prc_capact` in PJ/GW/a turns GW into PJ/a), and both objective terms are MEUR.

| Name | Kind | Description (from the spec) | OEO CURIE | OEO label | Match | Unit | Note |
|---|---|---|---|---|---|---|---|
| `region` | dimension | a region of the model | `oeo:OEO_00360020` | region of relevance | close | | Covers both study subregions and external regions. |
| `period` | dimension | a milestone year | `oeo:OEO_00020097` | scenario year | close | | A period spans several years. Its milestone year is a scenario year. |
| `vintage` | dimension | the period a capacity was built in | | | none | | Includes years before the horizon. OEO has only the commissioning date of one object (`OEO_00020421`). |
| `process` | dimension | a technology | `oeo:OEO_00000407` | technology | close | | Includes trade and dummy processes. |
| `timeslice` | dimension | a slice of the year, at any level of the timeslice tree | | | none | | Recurring and non-contiguous. *Time step* needs one start and one end. *Typical period* is a time series. |
| `coef_cpt` | parameter | the share of a vintage that still exists in a period | `oeo:OEO_00140127` | fraction value | broad | 1 | OEO has only the value type. |
| `ncap_pasti` | parameter | capacity built before the first period | `oeo:OEO_00010257` | power capacity | broad | GW | OEO has no class for a capacity addition. |
| `coef_af_up` | parameter | the upper availability factor | `oeo:OEO_00320072` | utilisation value | broad | 1 | OEO has *planned availability* (time per year) and *net capacity factor* (an outcome), not an availability factor. |
| `prc_capact` | parameter | the activity a unit of capacity can produce in a year | | | none | PJ/GW/a | A unit conversion (31.536 PJ per GW-year). *Full load hours* is an outcome, not a conversion. |
| `g_yrfr` | parameter | the share of the year a timeslice covers | `oeo:OEO_00140127` | fraction value | broad | 1 | OEO has no year fraction. |
| `obj_icost` | parameter | the cost of a unit of new capacity, discounted | `oeo:OEO_00020167` | investment cost | broad | MEUR/GW | Specific (per GW) and discounted. OEO has no specific investment cost. |
| `obj_acost` | parameter | the cost of a unit of activity, discounted | `oeo:OEO_00040008` | marginal cost | close | MEUR*a/PJ | Discounted and summed over the years of a period, hence the extra year. |
| `ncap` | variable | new capacity (VAR_NCAP) | `oeo:OEO_00010257` | power capacity | broad | GW | OEO has no class for a capacity addition. |
| `cap` | variable | installed capacity (VAR_CAP) | `oeo:OEO_00010257` | power capacity | close | GW | A power capacity only if the process's capacity is in power units. |
| `act` | variable | activity of a vintage of a process in a timeslice (VAR_ACT) | `oeo:OEO_00000333` | power | broad | PJ/a | In PJ/a, activity is a power. OEO has no activity class, and activity is not always energy. |

### Hit rate

Counted over non-given parameters and variables only.

| Spec | Total | Exact or close | Broad | None |
|---|---|---|---|---|
| PyPSA generator | 3 | 2 (67%) | 1 (33%) | 0 (0%) |
| TIMES capacity | 10 | 2 (20%) | 7 (70%) | 1 (10%) |
| Both | 13 | 4 (31%) | 8 (62%) | 1 (8%) |

Dimensions: PyPSA has 2 of 3 close and 1 none. TIMES has 3 of 5 close and 2 none.

What the numbers say:

1. The OEO covers the quantities of a dispatch model well: capacity, marginal cost, power, cost.
2. It covers the quantities of a capacity-expansion model poorly. Seven of ten TIMES names fall back to a general class (*power capacity*, *fraction value*, *utilisation value*, *investment cost*, *power*), so the class says little more than the unit.
3. Every `broad` TIMES entry lacks the same kind of concept: a time structure (vintage, timeslice, year fraction), a capacity stock and flow (addition, survival), or a model coefficient (availability factor, capacity-to-activity).
4. The OEO's time classes assume a contiguous time step. They do not fit TIMES timeslices.
5. Relations and constraints are not reviewed in these sidecars: `Generator_port`, `rtp_vintyr`, `prc_ts`, `ts_map` and every constraint. The loader accepts them under `names:` (a relation without `unit:`), beyond plan section 3 rule 3, which lists no relations although its own example annotates `rtp_vintyr`.

### OEO gaps

Each gap is a candidate OEO term proposal. The labels and definitions are drafts. `docs/drafts/oeo-term-proposals.md` turns five of them into proposals and says why it leaves out the other six.

| Spec names | Draft label | Draft definition |
|---|---|---|
| `timeslice` | time slice | A time slice is a one-dimensional temporal region that groups recurring parts of a year with similar characteristics, such as winter weekday nights, and that an energy system model treats as one unit of time. |
| `vintage` | vintage | A vintage is a time step in which a cohort of artificial objects of the same technology is commissioned. |
| `g_yrfr` | year fraction | A year fraction is a fraction value that states the share of a year that a time slice or time step covers. |
| `ncap`, `ncap_pasti` | capacity addition | A capacity addition is a power capacity of the artificial objects of one technology that are commissioned in one time step. |
| `coef_cpt` | capacity survival share | A capacity survival share is a fraction value that states the share of a capacity addition of one vintage that is still in operation in a later time step. |
| `coef_af_up` | availability factor | An availability factor is a utilisation value that states the maximum share of a power capacity that can be used in a time step or time slice. |
| `prc_capact` | capacity-to-activity factor | A capacity-to-activity factor is a relational quantity value that states the activity that one unit of capacity yields when used fully for one year. |
| `act` | process activity | A process activity is a process attribute that quantifies how much of its main commodity a modelled technology produces or uses per time unit. |
| `obj_icost` | specific investment cost | A specific investment cost is an investment cost per unit of power capacity of an artificial object. |
| `Generator_p`, `Port_p` | dispatched power | Dispatched power is a power that an energy transformation unit feeds in or takes out during one time step. |
| `port` | component port | A component port is a model component that represents the point where a modelled component connects to a node of a network model. |

The label *port* is taken in the OEO by a harbour for ships (`OEO_00320032`), so that candidate would need another label.

## Unit checks

Run with `uv run mathspec-oeo check SPEC SIDECAR` on each vendored spec and its sidecar in `examples/semantics/`. Both pass: no issues, nothing unchecked, exit code 0.

The checker applies these rules, from plan section 4:

1. Two units agree only if the factor between them is exactly 1. So `MWh` and `MW*h` agree, but `MW` and `kW` do not, because the data would not be converted.
2. A sum or difference needs both sides to agree. A product or quotient multiplies or divides the units.
3. A power keeps its unit only if the exponent folds to a number, such as `-1`, `1/2` or `2*3`. Otherwise the exponent and the base must both be dimensionless.
4. A constant is a wildcard. It takes the unit of the other operand.
5. A name without a unit is unknown. Every check above it is reported as unchecked, not as passed.

| Spec | Issues | Checked | Unchecked | Objective unit |
|---|---|---|---|---|
| PyPSA generator | 0 | 5: `adds_to total_cost from Generator_cost`, `bound lower of Generator_p`, `bound upper of Generator_p`, `constraint Generator_injection`, `expression Generator_cost` | 0 | none (the fragment has no objective) |
| TIMES capacity | 0 | 6: `bound lower of act`, `bound lower of cap`, `bound lower of ncap`, `constraint eq_capact_up`, `constraint eq_cpt`, `objective` | 0 | MEUR (pint prints `megaEUR`) |

Each finding below says whether it is about the spec, a sidecar choice or a limit of the checker.

1. **PyPSA cost per snapshot (spec).** `Generator_cost` is `sum(Generator_p * Generator_marginal_cost)` with no snapshot weighting, so its unit is MW × EUR/MWh = EUR/h, a cost rate. Declaring `total_cost` as EUR fails with `adds_to total_cost from Generator_cost: term and target units disagree: EUR * megawatt / megawatt_hour vs EUR`. Declaring `Generator_cost` as EUR as well fails one step earlier, with `expression Generator_cost: computed and declared units disagree`. The sidecar declares both as EUR/h. Full PyPSA multiplies by the snapshot weightings in the objective, which this fragment leaves out. mathspec's own full PyPSA example does weight: `Process_opex` in `examples/pypsa/process.yaml` multiplies by `snapshot_weightings_objective`. The library's `surface.yaml` describes `total_cost` as "what running the system costs", and no description in the fragment states a unit. So the fragment's total is a cost in EUR only if every snapshot lasts one hour. If it is meant to be a cost in EUR, this is a spec bug. This is the result the plan expected.
2. **TIMES activity per year (sidecar choice).** EQ_CAPACT compares activity with `coef_af_up * prc_capact * g_yrfr * cap`. With `prc_capact` in PJ/(GW·a) and `g_yrfr` dimensionless, the right side is PJ/a, so `act` must be PJ/a. With `act: PJ` the check fails: `constraint eq_capact_up: lhs and rhs units disagree: petajoule vs petajoule / year`, and the objective fails as well (`megaEUR vs megaEUR * year`).
3. **TIMES activity cost carries a year (sidecar choice, spec description gap).** With `act` in PJ/a, `obj_acost` must be MEUR·a/PJ for the two objective terms to agree. With `obj_acost: MEUR/PJ` the check fails: `objective: terms disagree: megaEUR vs megaEUR / year`. The extra year is the sum over the years of a period that TIMES folds into OBJ_ACOST. The spec describes `obj_acost` only as "the cost of a unit of activity, discounted", so the year sum is invisible in the spec.
4. **Two consistent TIMES unit sets (checker limit).** A second assignment also passes with no issues: `act` PJ, `g_yrfr` in years (`a`, the length of the timeslice) and `obj_acost` MEUR/PJ. The checker proves each assignment consistent, but it cannot choose between them. The choice is whether "per year" is a time dimension or a count of years. The sidecar keeps PJ/a, because then `act` lines up with PyPSA's power in the comparison, and says so in the `cap` note. Any unit label in mathspec (#836) would have to state this choice per spec.
5. **Constants are wildcards (checker limit).** A constant takes the unit of whatever it meets, so `lower: 0` counts as a checked bound although nothing was compared, and a hidden conversion constant such as `8760 * p` would pass unseen. Both specs keep their conversions in parameters (`prc_capact`), so this did not hide anything here.
6. **Given names take their unit from the sidecar only (checker limit).** `Port_p` and `total_cost` are given, so their units are what the sidecar says. The check covers how the fragment uses them, not how the host model defines them. Merged specs need merged sidecars to close this (plan section 8).
7. **Nothing reported as unchecked (checker limit).** Neither spec has a dual, piecewise curve, SOS set or `where:` comparison of quantities, which are the parts the checker skips. The masks in TIMES (`rtp_vintyr AND prc_ts`, `coef_af_up`) test membership and presence only, so they carry no unit.

## Comparison

`uv run mathspec-oeo compare` groups the names of both specs by OEO class: one row per class that either sidecar uses, one column per spec. Each cell gives the name, its kind, its unit and the match.

| OEO label | OEO CURIE | library_generator | times_capacity |
| --- | --- | --- | --- |
| fraction value | `oeo:OEO_00140127` |  | `coef_cpt` (parameter, 1, broad)<br>`g_yrfr` (parameter, 1, broad) |
| investment cost | `oeo:OEO_00020167` |  | `obj_icost` (parameter, MEUR/GW, broad) |
| marginal cost | `oeo:OEO_00040008` | `Generator_marginal_cost` (parameter, EUR/MWh, exact) | `obj_acost` (parameter, MEUR*a/PJ, close) |
| power | `oeo:OEO_00000333` | `Generator_p` (variable, MW, broad)<br>`Port_p` (given variable, MW, broad) | `act` (variable, PJ/a, broad) |
| power capacity | `oeo:OEO_00010257` | `Generator_p_nom` (parameter, MW, exact) | `ncap_pasti` (parameter, GW, broad)<br>`cap` (variable, GW, close)<br>`ncap` (variable, GW, broad) |
| power generating unit | `oeo:OEO_00000334` | `generator` (dimension, close) |  |
| region of relevance | `oeo:OEO_00360020` |  | `region` (dimension, close) |
| scenario year | `oeo:OEO_00020097` |  | `period` (dimension, close) |
| system cost | `oeo:OEO_00020116` | `total_cost` (given expression, EUR/h, close) |  |
| technology | `oeo:OEO_00000407` |  | `process` (dimension, close) |
| time step | `oeo:OEO_00030033` | `snapshot` (dimension, close) |  |
| utilisation value | `oeo:OEO_00320072` |  | `coef_af_up` (parameter, 1, broad) |
| variable cost | `oeo:OEO_00020145` | `Generator_cost` (expression, EUR/h, close) |  |

Three of the 13 rows hold names from both specs: *power*, *power capacity* and *marginal cost*.

What lines up:

1. PyPSA's dispatch `Generator_p` and TIMES's activity `act` both map to *power*, in MW and PJ/a. The two units have the same dimension and differ only in scale (1 PJ/a ≈ 31.7 MW), so a tool could convert one into the other.
2. PyPSA's `Generator_p_nom` (MW) and TIMES's `cap` (GW) are both *power capacity*, with the same dimension. TIMES's `ncap` and `ncap_pasti` land in the same row because OEO has no *capacity addition*, so the row mixes a stock of capacity with additions to it.

What does not line up:

1. *Marginal cost* holds `Generator_marginal_cost` in EUR/MWh and `obj_acost` in MEUR·a/PJ. These have different dimensions, because the TIMES coefficient is discounted and summed over the years of a period (unit finding 3). One OEO class with incompatible units is the clearest sign that the class alone is not enough to compare models: the unit has to travel with it.
2. The other ten rows are filled by one spec only. PyPSA's cost rows (*variable cost*, *system cost*) have no counterpart in this TIMES fragment, and TIMES's coefficients (*fraction value*, *utilisation value*, *investment cost*) have none in the PyPSA fragment. Most of this is because the two fragments cover different parts of a model, not because OEO lacks classes.
3. The dimensions never meet. PyPSA's `snapshot` is a *time step* and TIMES's `period` a *scenario year*, and TIMES's `timeslice` and `vintage` have no class (see the gap list).
4. *Fraction value* holds two unrelated TIMES coefficients (`coef_cpt`, `g_yrfr`). Such a row groups by value type, not by meaning, so it does not help a comparison.

### OSeMOSYS (stretch, skipped)

The OSeMOSYS spec in `osemosys-mathspec` (commit `c87b54e7`, 8 Oct 2026) pins mathspec 0.2.1 and does not load under 0.5.0a1, so it has no third column. Merged with its own environment (`load_spec().to_yaml()`), it fails under 0.5.0a1 for two reasons:

1. 67 variables use the key `absence: undefined`. mathspec 0.5 renamed the key to `missing:`, and on a variable `missing:` takes only `absent` or a finite number, so `undefined` has no direct equivalent.
2. Two assumptions (`years_since_start_counts_from_the_first_year`, `years_until_end_counts_to_the_last_year`) use `position(YEAR)`, and 0.5 refuses that unless `YEAR` is declared `ordered: true`.

Both are changes to the OSeMOSYS spec, not to this package. Once it is ported to 0.5, its sidecar can be added as a third column with no code change.

## Recommendation

**Short answer:** go on a `unit:` label in mathspec, go on five OEO terms, and go on the OET (Open Energy Transition) tool with a narrower focus on units. No-go on asking mathspec to adopt the sidecar format or to check units.

### What the prototype measured

1. **Hit rate.** Over non-given parameters and variables, the PyPSA generator has 2 of 3 names (67%) at `exact` or `close`. TIMES capacity has 2 of 10 (20%). Across both, 4 of 13 (31%) match well, 8 (62%) only `broad` and 1 (8%) not at all.
2. **Main OEO gaps.** The OEO lacks the time structure of capacity-expansion models (time slice, vintage, year fraction). It also lacks capacity stocks and flows (capacity addition, survival share) and common model coefficients (availability factor, specific investment cost). Seven of ten TIMES names fall back to a general class that says little more than the unit.
3. **Comparison.** Only 3 of 13 rows in the PyPSA versus TIMES table hold names from both specs. One of them, *marginal cost*, joins units of different dimensions (EUR/MWh and MEUR·a/PJ). So an OEO class alone does not line up two models. The unit has to travel with it.
4. **Unit checks.** Unit strings on 16 names were enough for all 11 checks in both specs (bounds, constraints, `adds_to` targets and the objective), with none left unchecked. The checker found that the PyPSA generator fragment adds a cost rate (EUR/h) to `total_cost`. It also found that TIMES activity must be per year, and that `obj_acost` then hides a sum over years. Two different TIMES unit sets both pass, so only the spec author can say which one is meant.

### (a) Propose a sidecar, `unit:` or `tags:` upstream to mathspec

**Go for an unchecked `unit:` string, or `tags: {unit: ...}`, as a comment on mathspec issue #836. No-go for an upstream sidecar format or for checking.**

1. The checker needs only a free unit string per name. The `unit:` that #836 asks for gives it exactly that, and mathspec would not need to parse it.
2. The findings that matter are about the spec, not the ontology. The PyPSA cost rate and the TIMES year choice are the author's intent, so they belong in the spec file, not in a file beside it.
3. A sidecar drifts from its spec. It cannot follow `mathspec.merge` or `mathspec.rename`, and given names take their unit from the sidecar alone (unit finding 6).
4. `docs/about/limits.md` declines unit checking at load. The checker stays outside mathspec, so the request does not reopen that decision.
5. The OEO class (`about:`) serves one domain, energy, while mathspec serves any optimisation model. So the class mapping should stay outside mathspec. A free `tags:` mapping could carry it later if the maintainers choose that route.

Draft: `docs/drafts/mathspec-836-comment.md`.

### (b) Propose OEO terms

**Go for five terms: time slice, year fraction, availability factor, capacity addition and specific investment cost. No-go for the other six gaps for now.**

1. Each of the five appears in at least two frameworks: TIMES, OSeMOSYS (Open Source Energy Modelling System) or PyPSA.
2. Each would turn a `broad` or `none` match into `exact` or `close`. With all five, TIMES would rise from 2 to 7 of 10 at `exact` or `close` (`g_yrfr`, `coef_af_up`, `ncap`, `ncap_pasti`, `obj_icost`), and `timeslice` would get a class. This is a projection, not a measurement.
3. The other six are a role, model bookkeeping, a unit conversion or wiring, or they already work through a broad match. The draft lists why each was left out.
4. The matches are one reviewer's judgement. An OEO contact should review the coverage table before the requester posts anything.

Draft: `docs/drafts/oeo-term-proposals.md`.

### (c) Keep developing the OET-internal tool

**Go, with units first and OEO classes second.**

1. The unit checker found a real question in both example specs, with no data and no change to mathspec. That is the clearest payoff of the prototype.
2. The OEO mapping helps less for now. Its hit rate on the capacity-expansion spec is 20%, and the comparison table lines up only 3 rows.
3. Next steps, in order:
    1. Sidecars across merged and renamed specs, because real specs are built from fragments (plan section 8).
    2. Run the checker on mathspec's full PyPSA examples, which weight snapshots and so should give costs in EUR.
    3. Add OSeMOSYS as a third column once its spec is ported to mathspec 0.5.
    4. If #836 lands, read units from the spec's `unit:` field and keep the sidecar for OEO classes only.
4. Keep it OET-internal until mathspec decides on #836 and the OEO answers the term proposals.
