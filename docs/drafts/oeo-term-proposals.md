# Draft OEO term proposals from the mathspec sidecar prototype

- **Target:** the Open Energy Ontology (OEO) issue tracker, https://github.com/OpenEnergyPlatform/ontology/issues, one issue per term.
- **Status:** draft, not posted. Will Usher posts them, after an OEO contact has reviewed the coverage table in `docs/findings.md`.
- **Written by AI** (Claude). Checked against OEO 2.14.0 (`oeo-full.owl`, 8 Oct 2026). Every parent IRI below exists in that release and is not deprecated.

## Summary

This draft proposes five terms: *time slice*, *year fraction*, *availability factor*, *capacity addition* and *specific investment cost*. Each one fills a gap that the prototype measured in a TIMES (The Integrated MARKAL-EFOM System) example spec and in the full OSeMOSYS (Open Source Energy Modelling System) model. It leaves out ten other gaps. The [last section](#gaps-left-out) says why.

The evidence comes from three specs written in mathspec, a language for writing optimisation models as YAML: two mathspec examples (PyPSA and TIMES) and the OSeMOSYS model. A sidecar file mapped each spec name to an OEO class, and the match was rated `exact`, `close`, `broad` or `none`. In the TIMES capacity spec, only 2 of 10 parameters and variables match at `exact` or `close`. Seven fall back to a general class. In OSeMOSYS, 48 of 124 match at `exact` or `close`. With these five terms, TIMES would rise to 7 of 10 and OSeMOSYS to 53 of 124. Those are projections, not measurements.

Each proposal follows the same layout. It gives the label, the definition, the parent class, the spec names it would cover, and why existing terms do not fit.

## 1. time slice

- **Label:** time slice
- **Alternative terms:** timeslice
- **Definition:** A time slice is a one-dimensional temporal region that groups recurring parts of a year with similar characteristics, such as winter weekday nights, and that an energy system model treats as one unit of time.
- **Parent:** *one-dimensional temporal region*, `http://purl.obolibrary.org/obo/BFO_0000038` (from BFO, the Basic Formal Ontology, imported in OEO). This makes it a sibling of *time step* (`https://openenergyplatform.org/ontology/oeo/OEO_00030033`).
- **Example usage:** the TIMES spec declares the dimension `timeslice`, "a slice of the year, at any level of the timeslice tree". It indexes `coef_af_up`, `g_yrfr` and `act`. OSeMOSYS declares the same set as `TIMESLICE`, "the time slices a year is divided into", and its sidecar rates it `none` too. OSeMOSYS also has three related recurring sets, `SEASON`, `DAYTYPE` and `DAILYTIMEBRACKET`, which group time slices for storage. They are out of scope here.
- **Why existing terms do not fit:** *time step* (`OEO_00030033`) "has a start time and an ending time". A time slice has neither, because it recurs and its parts are not contiguous. *Typical period* (`OEO_00020089`) is a time series, so it is a data set, not a part of time. The sidecar rates `timeslice` as `none`.

## 2. year fraction

- **Label:** year fraction
- **Alternative terms:** year split
- **Definition:** A year fraction is a fraction value that states the share of a year that a time slice or time step covers.
- **Parent:** *fraction value*, `https://openenergyplatform.org/ontology/oeo/OEO_00140127`
- **Example usage:** TIMES `g_yrfr`, "the share of the year a timeslice covers". OSeMOSYS `YearSplit`, "the fraction of a year each time slice stands for", and `DaySplit`, "the fraction of a year one daily time bracket stands for". All three fall back to *fraction value* in the sidecars.
- **Why existing terms do not fit:** *fraction value* is only the value type. In the prototype's comparison table, the *fraction value* row holds `g_yrfr` together with `coef_cpt`, a capacity survival share. The two share nothing but the unit, so the row does not help a comparison. The sidecars rate `g_yrfr`, `YearSplit` and `DaySplit` as `broad`.
- **Open point:** the OSeMOSYS sidecar gives `YearSplit` the unit `a` (a length in years), so that a rate in PJ/a times `YearSplit` is an amount in PJ. The TIMES sidecar gives `g_yrfr` the unit `1`. Both choices pass the unit checks of their spec. A term defined as a fraction value fits the `1` reading. The OEO maintainers may want to say whether a year fraction can also be read as a duration.

## 3. availability factor

- **Label:** availability factor
- **Alternative terms:** maximum capacity factor, per-unit availability
- **Definition:** An availability factor is a utilisation value that states the maximum share of a power capacity that can be used in a time step or time slice.
- **Parent:** *utilisation value*, `https://openenergyplatform.org/ontology/oeo/OEO_00320072`
- **Example usage:** TIMES `coef_af_up`, "the upper availability factor", which caps activity in constraint EQ_CAPACT. The same idea is PyPSA's `p_max_pu` (`Process_p_max_pu` in mathspec's `examples/pypsa/process.yaml`) and OSeMOSYS `CapacityFactor`, "the most a unit of capacity can run in a time slice, per unit". In the comparison table, `coef_af_up` and `CapacityFactor` share the *utilisation value* row.
- **Why existing terms do not fit:** *net capacity factor* (`OEO_00240016`) is computed from the generation that happened, so it is an outcome, not a limit. *Planned availability* (`OEO_00140126`) is a quality that counts time per year. The OSeMOSYS name `CapacityFactor` clashes with *net capacity factor*, so the label matters. The OSeMOSYS name `AvailabilityFactor` clashes with this proposal's label: it is "the share of the year capacity is available, after planned maintenance", which the sidecar maps to *planned availability* as `close`. So the term's definition should say it limits a time step or time slice, not a year. The sidecars rate `coef_af_up` and `CapacityFactor` as `broad`.

## 4. capacity addition

- **Label:** capacity addition
- **Alternative terms:** new capacity, capacity investment
- **Definition:** A capacity addition is a power capacity of the artificial objects of one technology that are commissioned in one time step.
- **Parent:** *power capacity*, `https://openenergyplatform.org/ontology/oeo/OEO_00010257`
- **Example usage:** TIMES `ncap`, "new capacity (VAR_NCAP)", and `ncap_pasti`, "capacity built before the first period". OSeMOSYS `NewCapacity`, "capacity built in the year", and the limits on it, `TotalAnnualMaxCapacityInvestment` and `TotalAnnualMinCapacityInvestment`.
- **Why existing terms do not fit:** *power capacity* is the rating of a stock. In the comparison table, its row mixes the stocks `Generator_p_nom` and `cap` with the additions `ncap` and `ncap_pasti`. A tool cannot tell them apart, yet the constraint EQ_CPT sums additions into the stock. The OSeMOSYS row adds `NewCapacity` and the investment limits to the same mix. The sidecars rate `ncap`, `ncap_pasti` and `NewCapacity` as `broad`.
- **Open point:** *power capacity* is defined for "a generator or power generating unit". TIMES capacity can be in other units, for example a heat or a production capacity. The OEO maintainers may prefer a more general parent. OSeMOSYS `NewStorageCapacity` is a capacity addition in energy units (PJ), under *energy storage capacity*, so a parent of *power capacity* would not cover it.

## 5. specific investment cost

- **Label:** specific investment cost
- **Alternative terms:** capital cost per unit of capacity, overnight cost
- **Definition:** A specific investment cost is an investment cost per unit of power capacity of an artificial object.
- **Parent:** *investment cost*, `https://openenergyplatform.org/ontology/oeo/OEO_00020167`. This follows *levelised cost of electricity* (`OEO_00020127`), a cost per unit that the OEO already places under *cost*.
- **Example usage:** TIMES `obj_icost`, "the cost of a unit of new capacity, discounted". OSeMOSYS `CapitalCost`, "the cost of one unit of new capacity". In the comparison table, `obj_icost` and `CapitalCost` share the *investment cost* row, both in MEUR/GW. PyPSA `capital_cost` (`Process_capital_cost` in mathspec's `examples/pypsa/process.yaml`), the cost of one unit of nominal power.
- **Why existing terms do not fit:** *investment cost* is an amount of money. A cost per MW has a different unit, so a tool that compares units cannot use one class for both. The sidecars rate `obj_icost` and `CapitalCost` as `broad`. With this term both would be `close`: `CapitalCost` because OSeMOSYS capacity is not always a power capacity, and `obj_icost` because the TIMES coefficient is also discounted. OSeMOSYS `CapitalCostStorage` is a cost per unit of energy storage capacity (MEUR/PJ), so this definition, per unit of power capacity, does not cover it.

## Gaps left out

The prototype found fifteen gaps. These ten have no solid case yet.

| Gap (spec names) | Draft label in `docs/findings.md` | Why it is left out |
|---|---|---|
| `vintage` | vintage | A vintage is a role that a time step plays for a cohort of capacity. The OEO may prefer to state it with its commissioning classes and a relation, not a new class. Ask the maintainers how they model cohorts first. |
| `coef_cpt` | capacity survival share | TIMES computes it from the lifetime in data preparation. It appears in no other framework we checked, and *operational life time* (`OEO_00020178`) already holds the input. OSeMOSYS reads `OperationalLife` directly, and its sidecar maps it to that class. |
| `prc_capact`, `CapacityToActivityUnit` | capacity-to-activity factor | It is a unit conversion (31.536 PJ per GW-year). OSeMOSYS has the same `CapacityToActivityUnit`, and both sidecars rate it `none` with the unit PJ/(GW·a). A unit library handles it, as the prototype's units do. It names no quantity in the energy system. |
| `act`, `RateOfActivity`, `RateOfTotalActivity`, `TotalAnnualTechnologyActivityByMode`, `TotalTechnologyAnnualActivity`, `TotalTechnologyModelPeriodActivity` | process activity | Its meaning depends on the commodity each process chooses as its activity, so a definition is hard to pin down. A `broad` match to *power* lines `act` up with PyPSA's `Generator_p`. But OSeMOSYS splits activity across *power* (rates) and *energy value* (amounts), with four activity limits on top, so this is the strongest candidate to raise next. Ask the maintainers first. |
| `Generator_p`, `Port_p` | dispatched power | A `broad` match to *power* already works. The class would add a role, not a new quantity. |
| `port` | component port | It is wiring inside mathspec's component library, not part of the energy system. The label *port* is also taken by a harbour for ships (`OEO_00320032`). |
| `MODE_OF_OPERATION` | operating mode | OSeMOSYS only. It is a modelling device for alternative input and output ratios, not yet seen in another framework. |
| `Production`, `ProductionAnnual`, `ProductionByTechnology`, `ProductionByTechnologyAnnual` | energy production value | OSeMOSYS only. A `broad` match to *energy value* works, and the OEO's *energy consumption value* suggests the pattern a production value would follow. |
| `SalvageValue`, `SalvageValueStorage` | salvage value | OSeMOSYS only. A `broad` match to *monetary value* works. |
| `FixedCost` | specific fixed cost | OSeMOSYS only here, though TIMES has the same parameter (NCAP_FOM) outside the example fragment. It would follow *specific investment cost*, so propose it after that one. |
