# Draft OEO term proposals from the mathspec sidecar prototype

- **Target:** the Open Energy Ontology (OEO) issue tracker, https://github.com/OpenEnergyPlatform/ontology/issues, one issue per term.
- **Status:** draft, not posted. Will Usher posts them, after an OEO contact has reviewed the coverage table in `docs/findings.md`.
- **Written by AI** (Claude). Checked against OEO 2.14.0 (`oeo-full.owl`, 8 Oct 2026). Every parent IRI below exists in that release and is not deprecated.

## Summary

This draft proposes five terms: *time slice*, *year fraction*, *availability factor*, *capacity addition* and *specific investment cost*. Each one fills a gap that the prototype measured in a TIMES (The Integrated MARKAL-EFOM System) example spec. Each one also appears in at least one other modelling framework. It leaves out six other gaps. The [last section](#gaps-left-out) says why.

The evidence comes from two example specs of mathspec, a language for writing optimisation models as YAML. A sidecar file mapped each spec name to an OEO class, and the match was rated `exact`, `close`, `broad` or `none`. In the TIMES capacity spec, only 2 of 10 parameters and variables match at `exact` or `close`. Seven fall back to a general class. With these five terms, 7 of 10 would match at `exact` or `close`. That is a projection, not a measurement.

Each proposal follows the same layout. It gives the label, the definition, the parent class, the spec names it would cover, and why existing terms do not fit.

## 1. time slice

- **Label:** time slice
- **Alternative terms:** timeslice
- **Definition:** A time slice is a one-dimensional temporal region that groups recurring parts of a year with similar characteristics, such as winter weekday nights, and that an energy system model treats as one unit of time.
- **Parent:** *one-dimensional temporal region*, `http://purl.obolibrary.org/obo/BFO_0000038` (from BFO, the Basic Formal Ontology, imported in OEO). This makes it a sibling of *time step* (`https://openenergyplatform.org/ontology/oeo/OEO_00030033`).
- **Example usage:** the TIMES spec declares the dimension `timeslice`, "a slice of the year, at any level of the timeslice tree". It indexes `coef_af_up`, `g_yrfr` and `act`. OSeMOSYS (Open Source Energy Modelling System) declares the same set as `TIMESLICE`.
- **Why existing terms do not fit:** *time step* (`OEO_00030033`) "has a start time and an ending time". A time slice has neither, because it recurs and its parts are not contiguous. *Typical period* (`OEO_00020089`) is a time series, so it is a data set, not a part of time. The sidecar rates `timeslice` as `none`.

## 2. year fraction

- **Label:** year fraction
- **Alternative terms:** year split
- **Definition:** A year fraction is a fraction value that states the share of a year that a time slice or time step covers.
- **Parent:** *fraction value*, `https://openenergyplatform.org/ontology/oeo/OEO_00140127`
- **Example usage:** TIMES `g_yrfr`, "the share of the year a timeslice covers". OSeMOSYS `YearSplit`, "the fraction of a year each time slice stands for".
- **Why existing terms do not fit:** *fraction value* is only the value type. In the prototype's comparison table, the *fraction value* row holds `g_yrfr` together with `coef_cpt`, a capacity survival share. The two share nothing but the unit, so the row does not help a comparison. The sidecar rates `g_yrfr` as `broad`.

## 3. availability factor

- **Label:** availability factor
- **Alternative terms:** maximum capacity factor, per-unit availability
- **Definition:** An availability factor is a utilisation value that states the maximum share of a power capacity that can be used in a time step or time slice.
- **Parent:** *utilisation value*, `https://openenergyplatform.org/ontology/oeo/OEO_00320072`
- **Example usage:** TIMES `coef_af_up`, "the upper availability factor", which caps activity in constraint EQ_CAPACT. The same idea is PyPSA's `p_max_pu` (`Process_p_max_pu` in mathspec's `examples/pypsa/process.yaml`) and OSeMOSYS `CapacityFactor`, "the most a unit of capacity can run in a time slice, per unit".
- **Why existing terms do not fit:** *net capacity factor* (`OEO_00240016`) is computed from the generation that happened, so it is an outcome, not a limit. *Planned availability* (`OEO_00140126`) is a quality that counts time per year. The OSeMOSYS name `CapacityFactor` clashes with *net capacity factor*, so the label matters. The sidecar rates `coef_af_up` as `broad`.

## 4. capacity addition

- **Label:** capacity addition
- **Alternative terms:** new capacity, capacity investment
- **Definition:** A capacity addition is a power capacity of the artificial objects of one technology that are commissioned in one time step.
- **Parent:** *power capacity*, `https://openenergyplatform.org/ontology/oeo/OEO_00010257`
- **Example usage:** TIMES `ncap`, "new capacity (VAR_NCAP)", and `ncap_pasti`, "capacity built before the first period". OSeMOSYS `NewCapacity`, "capacity built in the year".
- **Why existing terms do not fit:** *power capacity* is the rating of a stock. In the comparison table, its row mixes the stocks `Generator_p_nom` and `cap` with the additions `ncap` and `ncap_pasti`. A tool cannot tell them apart, yet the constraint EQ_CPT sums additions into the stock. The sidecar rates `ncap` and `ncap_pasti` as `broad`.
- **Open point:** *power capacity* is defined for "a generator or power generating unit". TIMES capacity can be in other units, for example a heat or a production capacity. The OEO maintainers may prefer a more general parent.

## 5. specific investment cost

- **Label:** specific investment cost
- **Alternative terms:** capital cost per unit of capacity, overnight cost
- **Definition:** A specific investment cost is an investment cost per unit of power capacity of an artificial object.
- **Parent:** *investment cost*, `https://openenergyplatform.org/ontology/oeo/OEO_00020167`. This follows *levelised cost of electricity* (`OEO_00020127`), a cost per unit that the OEO already places under *cost*.
- **Example usage:** TIMES `obj_icost`, "the cost of a unit of new capacity, discounted". OSeMOSYS `CapitalCost`, "the cost of one unit of new capacity". PyPSA `capital_cost` (`Process_capital_cost` in mathspec's `examples/pypsa/process.yaml`), the cost of one unit of nominal power.
- **Why existing terms do not fit:** *investment cost* is an amount of money. A cost per MW has a different unit, so a tool that compares units cannot use one class for both. The sidecar rates `obj_icost` as `broad`. With this term it would be `close`, because the TIMES coefficient is also discounted.

## Gaps left out

The prototype found eleven gaps. These six have no solid case yet.

| Gap (spec names) | Draft label in `docs/findings.md` | Why it is left out |
|---|---|---|
| `vintage` | vintage | A vintage is a role that a time step plays for a cohort of capacity. The OEO may prefer to state it with its commissioning classes and a relation, not a new class. Ask the maintainers how they model cohorts first. |
| `coef_cpt` | capacity survival share | TIMES computes it from the lifetime in data preparation. It appears in no other framework we checked, and *operational life time* (`OEO_00020178`) already holds the input. |
| `prc_capact` | capacity-to-activity factor | It is a unit conversion (31.536 PJ per GW-year), and OSeMOSYS has the same `CapacityToActivityUnit`. A unit library handles it, as the prototype's units do. It names no quantity in the energy system. |
| `act` | process activity | Its meaning depends on the commodity each process chooses as its activity, so a definition is hard to pin down. A `broad` match to *power* already lines it up with PyPSA's `Generator_p` in the comparison. |
| `Generator_p`, `Port_p` | dispatched power | A `broad` match to *power* already works. The class would add a role, not a new quantity. |
| `port` | component port | It is wiring inside mathspec's component library, not part of the energy system. The label *port* is also taken by a harbour for ships (`OEO_00320032`). |
