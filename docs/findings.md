# Findings: an OEO semantic sidecar for mathspec

This note reports what a prototype sidecar found on three mathspec specs. Two are mathspec examples, one from PyPSA (Python for Power System Analysis) and one from TIMES (The Integrated MARKAL-EFOM System). The third is the full OSeMOSYS (Open Source Energy Modelling System) model. The OEO is the Open Energy Ontology. A sidecar is a YAML file kept next to a spec that gives each name an OEO class and a unit. The [recommendation](#recommendation) is at the end.

## Coverage

- **OEO version:** 2.14.0 (`owl:versionIRI` https://openenergyplatform.org/ontology/oeo/releases/2.14.0/oeo.owl), from the pinned `oeo-full.owl`.
- **mathspec version:** 0.5.0a1. Specs: the vendored `library_generator.yaml`, `times_capacity.yaml` and `osemosys.yaml`.
- **Sidecars:** `examples/semantics/library_generator.yaml`, `examples/semantics/times_capacity.yaml` and `examples/semantics/osemosys.yaml`.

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

### OSeMOSYS (`osemosys.yaml`)

The spec is the full OSeMOSYS model, 2017_11_08 version: 57 parameters, 67 variables, 19 named expressions, 94 constraints and 12 dimensions. Its units are user-chosen too. The sidecar uses PJ for energy, PJ/a for every rate, GW for capacity, PJ for storage, MEUR for money and Mt for emissions. `CapacityToActivityUnit` is then PJ/(GW·a), as in TIMES. `YearSplit` and `DaySplit`, the share of the year a time slice or daily time bracket stands for, are read as lengths in years (`a`), so a rate times `YearSplit` gives an amount. The [unit checks](#unit-checks) say why.

The table is the output of `uv run mathspec-oeo coverage` on the pair. The named expressions carry a unit only, so they show as "not reviewed".

<details>
<summary>OSeMOSYS coverage table (155 rows)</summary>

| Name | Kind | OEO CURIE | OEO label | Match | Unit | Note |
| --- | --- | --- | --- | --- | --- | --- |
| `DAILYTIMEBRACKET` | dimension |  |  | none |  | A recurring part of a day, such as morning. OEO has no recurring part of a day. |
| `DAYTYPE` | dimension |  |  | none |  | A recurring kind of day within a season, such as weekday. Typical day (OEO_00020091) is a time series, so it is a data set, not a part of time. |
| `EMISSION` | dimension | `oeo:OEO_00000147` | emission | close |  | Each label is a kind of emission, such as CO2 (OEO has CO2 emission as a subclass). Models also use the set for any tracked output, so it is not always an emission. |
| `FUEL` | dimension | `oeo:OEO_00020039` | energy carrier | close |  | Most OSeMOSYS fuels are energy carriers. The set also holds electricity and heat, which OEO models as energy, not as a material carrier, and energy services such as passenger-km. OEO has no class for all three. |
| `MODE_OF_OPERATION` | dimension |  |  | none |  | A way a technology can run, each with its own input and output ratios. OEO has no operating mode. |
| `REGION` | dimension | `oeo:OEO_00360020` | region of relevance | close |  | An OSeMOSYS region balances its own fuels and can trade with others; region of relevance covers any region a study uses. |
| `SEASON` | dimension |  |  | none |  | A recurring part of the year that groups time slices for storage. Like TIMESLICE, it is not a contiguous time step. |
| `STORAGE` | dimension | `oeo:OEO_00000159` | energy storage object | close |  | An OSeMOSYS storage is a modelled storage facility, often the aggregate of many objects. |
| `TECHNOLOGY` | dimension | `oeo:OEO_00000407` | technology | close |  | An OSeMOSYS technology is anything that converts, stores or delivers a fuel, including dummy and import technologies. |
| `TIMESLICE` | dimension |  |  | none |  | A recurring, non-contiguous part of the year, such as winter weekday nights. Time step (OEO_00030033) needs one start and one end; typical period (OEO_00020089) is a time series. |
| `YEAR` | dimension | `oeo:OEO_00020097` | scenario year | exact |  |  |
| `_REGION` | dimension | `oeo:OEO_00360020` | region of relevance | close |  | The same labels as REGION, standing for the other end of a trade route. |
| `AccumulatedAnnualDemand` | parameter | `oeo:OEO_00140146` | energy demand | close | PJ | A demand for a fuel in a year that may be met at any time of the year. |
| `AnnualEmissionLimit` | parameter | `oeo:OEO_00010079` | emission value | broad | Mt | An upper limit on the emission of a year. OEO has no class for an emission limit value. |
| `AnnualExogenousEmission` | parameter | `oeo:OEO_00010079` | emission value | close | Mt |  |
| `AvailabilityFactor` | parameter | `oeo:OEO_00140126` | planned availability | close | 1 | The share of the year capacity is available after planned maintenance. OEO counts the same as time per year. |
| `CapacityFactor` | parameter | `oeo:OEO_00320072` | utilisation value | broad | 1 | The most a unit of capacity can run in a time slice, a limit like TIMES coef_af_up. Net capacity factor (OEO_00240016) is an outcome, not a limit. OEO has no availability factor. |
| `CapacityOfOneTechnologyUnit` | parameter | `oeo:OEO_00140128` | block size | close | GW | The size of one unit where capacity comes in whole units. Block size is defined for power generating units only. |
| `CapacityToActivityUnit` | parameter |  |  | none | PJ/(GW*a) | Converts capacity to activity per year (31.536 PJ per GW-year), like TIMES prc_capact. OEO has no such factor; full load hours (OEO_00140144) is an outcome, not a conversion. |
| `CapitalCost` | parameter | `oeo:OEO_00020167` | investment cost | broad | MEUR/GW | The cost of one unit of new capacity, undiscounted. OEO has no specific investment cost. |
| `CapitalCostStorage` | parameter | `oeo:OEO_00020167` | investment cost | broad | MEUR/PJ | The cost of one unit of new storage capacity. OEO has no specific investment cost. |
| `Conversionld` | parameter |  |  | none | 1 | One where a time slice falls on a day type, zero elsewhere. A mapping between time sets, not a quantity. |
| `Conversionlh` | parameter |  |  | none | 1 | One where a time slice falls in a daily time bracket, zero elsewhere. A mapping between time sets, not a quantity. |
| `Conversionls` | parameter |  |  | none | 1 | One where a time slice falls in a season, zero elsewhere. A mapping between time sets, not a quantity. |
| `DailyTimeBracketCount` | parameter |  |  | none | 1 | How many daily time brackets there are, the width of a window. Model bookkeeping. |
| `DaySplit` | parameter | `oeo:OEO_00140127` | fraction value | broad | a | The share of a year one daily time bracket stands for, read as a length in years like YearSplit. |
| `DaysInDayType` | parameter |  |  | none | 1 | How many days of a day type one week of a season holds. A count of days, unit 1. OEO has no such count. |
| `DepreciationMethod` | parameter |  |  | none |  | A method code, 1 for sinking fund and 2 for straight line. Not a quantity, so it has no unit. |
| `DiscountRate` | parameter | `oeo:OEO_00240021` | discount rate | exact | 1 | Given as a fraction (0.05), where the OEO definition states percent. |
| `DiscountRateIdv` | parameter | `oeo:OEO_00240021` | discount rate | exact | 1 | A technology's own discount rate, given as a fraction. |
| `DiscountRateStorage` | parameter | `oeo:OEO_00240021` | discount rate | exact | 1 | Given as a fraction, like DiscountRate. |
| `EmissionActivityRatio` | parameter | `oeo:OEO_00340063` | emission factor value | close | Mt/PJ | Emission per unit of activity in a mode. OEO places emission factor value under fraction value, though its unit is a mass per energy here. |
| `EmissionsPenalty` | parameter | `oeo:OEO_00010268` | emission price | close | MEUR/Mt |  |
| `FixedCost` | parameter | `oeo:OEO_00020168` | fixed cost | broad | MEUR/GW | The cost of one unit of capacity in one model year. MEUR/GW, not MEUR/(GW*a), because the model sums annual costs over YEAR as a count. OEO's fixed cost is an amount, not a cost per unit of capacity. |
| `InputActivityRatio` | parameter | `oeo:OEO_00020423` | relational quantity value | broad | 1 | Fuel used per unit of activity (PJ per PJ here). With OutputActivityRatio it gives an efficiency value (OEO_00140050), but alone it relates a flow to activity, which OEO has no class for. |
| `MinStorageCharge` | parameter | `oeo:OEO_00330013` | energy storage level | close | 1 | The lowest storage level as a share of storage capacity, a lower limit on the energy storage level. |
| `ModelPeriodEmissionLimit` | parameter | `oeo:OEO_00010079` | emission value | broad | Mt | An upper limit on the emission of the model period. OEO has no class for an emission limit value. |
| `ModelPeriodExogenousEmission` | parameter | `oeo:OEO_00010079` | emission value | close | Mt |  |
| `OperationalLife` | parameter | `oeo:OEO_00020178` | operational life time | close | 1 | A count of years, unit 1, because it is an exponent in CapitalRecoveryFactor and the window of a sum over years. The OEO class is the life of one object; this is the life of a technology's new capacity. |
| `OperationalLifeStorage` | parameter | `oeo:OEO_00020178` | operational life time | close | 1 | A count of years, unit 1, like OperationalLife. |
| `OutputActivityRatio` | parameter | `oeo:OEO_00020423` | relational quantity value | broad | 1 | Fuel produced per unit of activity (PJ per PJ here). OEO has only the value type. |
| `REMinProductionTarget` | parameter | `oeo:OEO_00020255` | renewable energy share value | close | 1 | The least renewable energy share of target-fuel production, a lower limit on the share. |
| `RETagFuel` | parameter |  |  | none | 1 | One where a fuel counts towards the renewable target, zero elsewhere. A tag, not a quantity. |
| `RETagTechnology` | parameter |  |  | none | 1 | One where a technology counts as renewable, zero elsewhere. A tag, not a quantity. |
| `ReserveMargin` | parameter | `oeo:OEO_00020423` | relational quantity value | broad | 1 | The capacity that has to stand behind peak production, as a multiple of it. OEO has no reserve margin. |
| `ReserveMarginTagFuel` | parameter |  |  | none | 1 | One where a fuel needs a reserve margin, zero elsewhere. A tag, not a quantity. |
| `ReserveMarginTagTechnology` | parameter | `oeo:OEO_00140127` | fraction value | broad | 1 | The share of a technology's capacity that counts towards the reserve margin. OEO has no reserve margin. |
| `ResidualCapacity` | parameter | `oeo:OEO_00010257` | power capacity | close | GW | Capacity built before the model period and still in service in the year. A power capacity only in power units. |
| `ResidualStorageCapacity` | parameter | `oeo:OEO_00230000` | energy storage capacity | close | PJ | Storage capacity built before the model period and still in service. |
| `SpecifiedAnnualDemand` | parameter | `oeo:OEO_00140146` | energy demand | close | PJ | The demand for a fuel in a year, spread over time slices by a profile. It can also be an energy service demand. |
| `SpecifiedDemandProfile` | parameter | `oeo:OEO_00140127` | fraction value | broad | 1 | The share of the annual specified demand that falls in a time slice. OEO has only the value type. |
| `StorageLevelStart` | parameter | `oeo:OEO_00330012` | energy storage content | close | PJ | The energy in a storage at the start of the first year. |
| `StorageMaxChargeRate` | parameter | `oeo:OEO_00230001` | power rating | close | PJ/a | The highest rate a storage charges at, in PJ/a like every OSeMOSYS rate. |
| `StorageMaxDischargeRate` | parameter | `oeo:OEO_00230001` | power rating | close | PJ/a | The highest rate a storage discharges at. |
| `TechnologyFromStorage` | parameter | `oeo:OEO_00140127` | fraction value | broad | 1 | The share of a technology's activity in a mode that discharges a storage. OEO has only the value type. |
| `TechnologyToStorage` | parameter | `oeo:OEO_00140127` | fraction value | broad | 1 | The share of a technology's activity in a mode that charges a storage. OEO has only the value type. |
| `TotalAnnualMaxCapacity` | parameter | `oeo:OEO_00010257` | power capacity | broad | GW | An upper limit on the capacity in a year. OEO has no class for a limit set by a model. |
| `TotalAnnualMaxCapacityInvestment` | parameter | `oeo:OEO_00010257` | power capacity | broad | GW | An upper limit on the capacity added in a year. OEO has no capacity addition and no model limit. |
| `TotalAnnualMinCapacity` | parameter | `oeo:OEO_00010257` | power capacity | broad | GW | A lower limit on the capacity in a year. OEO has no class for a limit set by a model. |
| `TotalAnnualMinCapacityInvestment` | parameter | `oeo:OEO_00010257` | power capacity | broad | GW | A lower limit on the capacity added in a year. OEO has no capacity addition and no model limit. |
| `TotalTechnologyAnnualActivityLowerLimit` | parameter | `oeo:OEO_00050019` | energy value | broad | PJ | A lower limit on a technology's activity in a year. OEO has no activity class. |
| `TotalTechnologyAnnualActivityUpperLimit` | parameter | `oeo:OEO_00050019` | energy value | broad | PJ | An upper limit on a technology's activity in a year. OEO has no activity class, and activity is not always energy. |
| `TotalTechnologyModelPeriodActivityLowerLimit` | parameter | `oeo:OEO_00050019` | energy value | broad | PJ | A lower limit on a technology's activity over the model period. OEO has no activity class. |
| `TotalTechnologyModelPeriodActivityUpperLimit` | parameter | `oeo:OEO_00050019` | energy value | broad | PJ | An upper limit on a technology's activity over the model period. OEO has no activity class. |
| `TradeRoute` | parameter |  |  | none | 1 | One where a fuel may be traded between two regions, zero elsewhere. Network bookkeeping, not a quantity. |
| `VariableCost` | parameter | `oeo:OEO_00040008` | marginal cost | close | MEUR/PJ | The cost of one unit of activity in a mode, not of one unit of output. |
| `YearSplit` | parameter | `oeo:OEO_00140127` | fraction value | broad | a | OSeMOSYS units are user-chosen. This sidecar uses PJ for energy, PJ/a for rates, GW for capacity, PJ for storage, MEUR for money and Mt for emissions. It reads YearSplit, the share of the year a time slice stands for, as the length of the slice in years, so a rate times YearSplit is an amount. TIMES g_yrfr has the same meaning with unit 1. OEO has no year fraction class. |
| `YearsSinceStart` | parameter | `oeo:OEO_00030035` | time span | broad | 1 | Years from the first year to this one. A count of years, unit 1, because it is the exponent of a discount factor. OEO has only time span in general. |
| `YearsUntilEnd` | parameter | `oeo:OEO_00030035` | time span | broad | 1 | Years from this one to the end of the model period. A count of years, unit 1, like YearsSinceStart. |
| `AccumulatedNewCapacity` | variable | `oeo:OEO_00010257` | power capacity | close | GW | Capacity built in the model period and still in service. |
| `AccumulatedNewStorageCapacity` | variable | `oeo:OEO_00230000` | energy storage capacity | close | PJ | Storage capacity built in the model period and still in service. |
| `AnnualEmissions` | variable | `oeo:OEO_00010079` | emission value | close | Mt | The emission a region releases over a year. |
| `AnnualFixedOperatingCost` | variable | `oeo:OEO_00020168` | fixed cost | close | MEUR | The undiscounted fixed operating cost of a year. |
| `AnnualTechnologyEmission` | variable | `oeo:OEO_00010079` | emission value | close | Mt | The emission a technology releases over a year. |
| `AnnualTechnologyEmissionByMode` | variable | `oeo:OEO_00010079` | emission value | close | Mt | The emission a technology releases in a mode over a year. |
| `AnnualTechnologyEmissionPenaltyByEmission` | variable | `oeo:OEO_00040009` | cost | broad | MEUR | The undiscounted penalty on one emission of a technology in a year. OEO has emission price but no emission cost. |
| `AnnualTechnologyEmissionsPenalty` | variable | `oeo:OEO_00040009` | cost | broad | MEUR | The undiscounted penalty on every emission of a technology in a year. OEO has no emission cost. |
| `AnnualVariableOperatingCost` | variable | `oeo:OEO_00020145` | variable cost | close | MEUR | The undiscounted variable operating cost of a year. |
| `CapitalInvestment` | variable | `oeo:OEO_00020167` | investment cost | close | MEUR | The undiscounted cost of the capacity built in a year. |
| `CapitalInvestmentStorage` | variable | `oeo:OEO_00020167` | investment cost | close | MEUR | The undiscounted cost of the storage capacity built in a year. |
| `Demand` | variable | `oeo:OEO_00140146` | energy demand | close | PJ | The fuel demanded in a time slice, an amount. |
| `DemandNeedingReserveMargin` | variable | `oeo:OEO_00000333` | power | broad | PJ/a | The rate of production that needs a reserve margin in a time slice. OEO has only power in general. |
| `DiscountedCapitalInvestment` | variable | `oeo:OEO_00020167` | investment cost | close | MEUR | The investment cost of a year, discounted to the first year. |
| `DiscountedCapitalInvestmentStorage` | variable | `oeo:OEO_00020167` | investment cost | close | MEUR | The investment cost of a year, discounted to the first year. |
| `DiscountedOperatingCost` | variable | `oeo:OEO_00040009` | cost | broad | MEUR | The operating cost of a year, discounted from mid-year. OEO has no operating cost. |
| `DiscountedSalvageValue` | variable | `oeo:OEO_00040003` | monetary value | broad | MEUR | The salvage value, discounted to the first year. OEO has no salvage value. |
| `DiscountedSalvageValueStorage` | variable | `oeo:OEO_00040003` | monetary value | broad | MEUR | The salvage value of storage, discounted to the first year. OEO has no salvage value. |
| `DiscountedTechnologyEmissionsPenalty` | variable | `oeo:OEO_00040009` | cost | broad | MEUR | The emissions penalty of a year, discounted from mid-year. OEO has no emission cost. |
| `ModelPeriodCostByRegion` | variable | `oeo:OEO_00020116` | system cost | close | MEUR | Every discounted cost of a region over the model period. |
| `ModelPeriodEmissions` | variable | `oeo:OEO_00010079` | emission value | close | Mt | The emission a region releases over the model period, exogenous emission included. |
| `NetChargeWithinDay` | variable | `oeo:OEO_00050019` | energy value | broad | PJ | The net energy into a storage in a daily time bracket, over one day. OEO has no net charge class. |
| `NetChargeWithinYear` | variable | `oeo:OEO_00050019` | energy value | broad | PJ | The net energy into a storage in a daily time bracket, over the year. OEO has no net charge class. |
| `NewCapacity` | variable | `oeo:OEO_00010257` | power capacity | broad | GW | Capacity added in a year. OEO has no class for a capacity addition. |
| `NewStorageCapacity` | variable | `oeo:OEO_00230000` | energy storage capacity | broad | PJ | Storage capacity added in a year. OEO has no class for a capacity addition. |
| `NumberOfNewTechnologyUnits` | variable |  |  | none | 1 | How many whole units are built in a year. OEO has no count of units. |
| `OperatingCost` | variable | `oeo:OEO_00040009` | cost | broad | MEUR | The fixed and variable operating cost of a year. OEO has fixed cost and variable cost, but no operating cost. |
| `Production` | variable | `oeo:OEO_00050019` | energy value | broad | PJ | The fuel produced in a time slice. OEO has energy consumption value but no production value. |
| `ProductionAnnual` | variable | `oeo:OEO_00050019` | energy value | broad | PJ | The fuel produced in a year. OEO has no production value. |
| `ProductionByTechnology` | variable | `oeo:OEO_00050019` | energy value | broad | PJ | The fuel a technology produces in a time slice. OEO has no production value. |
| `ProductionByTechnologyAnnual` | variable | `oeo:OEO_00050019` | energy value | broad | PJ | The fuel a technology produces in a year. OEO has no production value. |
| `RETotalProductionOfTargetFuelAnnual` | variable | `oeo:OEO_00050019` | energy value | broad | PJ | The production of the fuels the renewable target counts, in a year. OEO has no production value. |
| `RateOfActivity` | variable | `oeo:OEO_00000333` | power | broad | PJ/a | The rate a technology runs at in a mode and a time slice. In PJ/a it is a power. OEO has no activity class, and activity is not always energy. |
| `RateOfDemand` | variable | `oeo:OEO_00140146` | energy demand | close | PJ/a | The rate a fuel is demanded at in a time slice, so the demand per year, not per slice. |
| `RateOfProduction` | variable | `oeo:OEO_00000333` | power | broad | PJ/a | The rate a fuel is produced at, over every technology. OEO has only power in general. |
| `RateOfProductionByTechnology` | variable | `oeo:OEO_00000333` | power | broad | PJ/a | The rate a technology produces a fuel at. OEO has only power in general. |
| `RateOfProductionByTechnologyByMode` | variable | `oeo:OEO_00000333` | power | broad | PJ/a | The rate a technology produces a fuel at in a mode. OEO has only power in general. |
| `RateOfStorageCharge` | variable | `oeo:OEO_00000333` | power | broad | PJ/a | The rate a storage charges at in a daily time bracket. OEO has only power in general. |
| `RateOfStorageDischarge` | variable | `oeo:OEO_00000333` | power | broad | PJ/a | The rate a storage discharges at in a daily time bracket. OEO has only power in general. |
| `RateOfTotalActivity` | variable | `oeo:OEO_00000333` | power | broad | PJ/a | The rate a technology runs at in a time slice, over every mode. OEO has no activity class. |
| `RateOfUse` | variable | `oeo:OEO_00000333` | power | broad | PJ/a | The rate a fuel is used at, over every technology. OEO has only power in general. |
| `RateOfUseByTechnology` | variable | `oeo:OEO_00000333` | power | broad | PJ/a | The rate a technology uses a fuel at. OEO has only power in general. |
| `RateOfUseByTechnologyByMode` | variable | `oeo:OEO_00000333` | power | broad | PJ/a | The rate a technology uses a fuel at in a mode. OEO has only power in general. |
| `SalvageValue` | variable | `oeo:OEO_00040003` | monetary value | broad | MEUR | What capacity is still worth at the end of the model period. OEO has no salvage or residual value. |
| `SalvageValueStorage` | variable | `oeo:OEO_00040003` | monetary value | broad | MEUR | What storage capacity is still worth at the end of the model period. OEO has no salvage or residual value. |
| `StorageLevelDayTypeFinish` | variable | `oeo:OEO_00330012` | energy storage content | close | PJ | The energy in a storage at the end of the last day of a day type. |
| `StorageLevelDayTypeStart` | variable | `oeo:OEO_00330012` | energy storage content | close | PJ | The energy in a storage at the start of the first day of a day type. |
| `StorageLevelSeasonStart` | variable | `oeo:OEO_00330012` | energy storage content | close | PJ | The energy in a storage at the start of a season. |
| `StorageLevelYearFinish` | variable | `oeo:OEO_00330012` | energy storage content | close | PJ | The energy in a storage at the end of a year. |
| `StorageLevelYearStart` | variable | `oeo:OEO_00330012` | energy storage content | close | PJ | The energy in a storage at the start of a year. |
| `StorageLowerLimit` | variable | `oeo:OEO_00330012` | energy storage content | broad | PJ | The lowest energy a storage may hold, a lower limit on its content. OEO has no such limit. |
| `StorageUpperLimit` | variable | `oeo:OEO_00230000` | energy storage capacity | close | PJ | The highest energy a storage may hold, its capacity. |
| `TotalAnnualTechnologyActivityByMode` | variable | `oeo:OEO_00050019` | energy value | broad | PJ | A technology's activity in a mode over a year. OEO has no activity class. |
| `TotalCapacityAnnual` | variable | `oeo:OEO_00010257` | power capacity | close | GW | All capacity in service in a year. A power capacity only for technologies whose capacity is in power units. |
| `TotalCapacityInReserveMargin` | variable | `oeo:OEO_00010257` | power capacity | broad | PJ/a | The capacity that counts towards the reserve margin, in activity units per year. OEO has no reserve margin. |
| `TotalDiscountedCost` | variable | `oeo:OEO_00020116` | system cost | close | MEUR | Every discounted cost of a region in a year. |
| `TotalDiscountedCostByTechnology` | variable | `oeo:OEO_00040009` | cost | broad | MEUR | Every discounted cost of a technology in a year, less its discounted salvage value. OEO has only cost in general. |
| `TotalDiscountedStorageCost` | variable | `oeo:OEO_00040009` | cost | broad | MEUR | Discounted storage investment less its discounted salvage value. OEO has only cost in general. |
| `TotalREProductionAnnual` | variable | `oeo:OEO_00050019` | energy value | broad | PJ | The fuel renewable technologies produce in a year. OEO has no renewable production value. |
| `TotalTechnologyAnnualActivity` | variable | `oeo:OEO_00050019` | energy value | broad | PJ | A technology's activity over a year. OEO has no activity class. |
| `TotalTechnologyModelPeriodActivity` | variable | `oeo:OEO_00050019` | energy value | broad | PJ | A technology's activity over the model period. OEO has no activity class. |
| `Trade` | variable | `oeo:OEO_00050019` | energy value | broad | PJ | The fuel one region sends another in a time slice, negative where it receives. OEO has import and export values for electricity only. |
| `TradeAnnual` | variable | `oeo:OEO_00050019` | energy value | broad | PJ | The fuel one region sends another in a year. OEO has import and export values for electricity only. |
| `Use` | variable | `oeo:OEO_00240019` | energy consumption value | close | PJ | The fuel used in a time slice. |
| `UseAnnual` | variable | `oeo:OEO_00240019` | energy consumption value | close | PJ | The fuel used in a year. |
| `UseByTechnology` | variable | `oeo:OEO_00240019` | energy consumption value | close | PJ | The fuel a technology uses in a time slice. |
| `UseByTechnologyAnnual` | variable | `oeo:OEO_00240019` | energy consumption value | close | PJ | The fuel a technology uses in a year. |
| `CapitalRecoveryFactor` | expression |  |  | not reviewed | 1 |  |
| `DiscountFactor` | expression |  |  | not reviewed | 1 |  |
| `DiscountFactorMid` | expression |  |  | not reviewed | 1 |  |
| `DiscountFactorMidStorage` | expression |  |  | not reviewed | 1 |  |
| `DiscountFactorStorage` | expression |  |  | not reviewed | 1 |  |
| `DiscountedCostByRegion` | expression |  |  | not reviewed | MEUR |  |
| `DiscountedCostByTechnology` | expression |  |  | not reviewed | MEUR |  |
| `DiscountedCostOfEmissionsPenalty` | expression |  |  | not reviewed | MEUR |  |
| `DiscountedCostOfStorage` | expression |  |  | not reviewed | MEUR |  |
| `OutflowAnnual` | expression |  |  | not reviewed | PJ |  |
| `OutflowAnnualOfTrade` | expression |  |  | not reviewed | PJ |  |
| `OutflowEachTS` | expression |  |  | not reviewed | PJ |  |
| `OutflowEachTSOfTrade` | expression |  |  | not reviewed | PJ |  |
| `PvAnnuity` | expression |  |  | not reviewed | 1 |  |
| `StorageLevelDayTypeFinishCarried` | expression |  |  | not reviewed | PJ |  |
| `StorageLevelDayTypeStartCarried` | expression |  |  | not reviewed | PJ |  |
| `StorageLevelSeasonStartCarried` | expression |  |  | not reviewed | PJ |  |
| `StorageLevelYearFinishCarried` | expression |  |  | not reviewed | PJ |  |
| `StorageLevelYearStartCarried` | expression |  |  | not reviewed | PJ |  |

</details>

### Hit rate

Counted over non-given parameters and variables only.

| Spec | Total | Exact or close | Broad | None |
|---|---|---|---|---|
| PyPSA generator | 3 | 2 (67%) | 1 (33%) | 0 (0%) |
| TIMES capacity | 10 | 2 (20%) | 7 (70%) | 1 (10%) |
| OSeMOSYS | 124 | 48 (39%) | 64 (52%) | 12 (10%) |
| All three | 137 | 52 (38%) | 72 (53%) | 13 (9%) |

OSeMOSYS splits into 21 of 57 parameters and 27 of 67 variables at `exact` or `close`. The combined row is dominated by OSeMOSYS, which has 124 of the 137 names. Unweighted, the mean of the three rates is 42%.

Dimensions: PyPSA has 2 of 3 close and 1 none. TIMES has 3 of 5 close and 2 none. OSeMOSYS has 7 of 12 exact or close and 5 none: `TIMESLICE`, `SEASON`, `DAYTYPE`, `DAILYTIMEBRACKET` and `MODE_OF_OPERATION`.

What the numbers say:

1. The OEO covers the quantities of a dispatch model well: capacity, marginal cost, power, cost.
2. It covers the quantities of a capacity-expansion model poorly. Seven of ten TIMES names fall back to a general class (*power capacity*, *fraction value*, *utilisation value*, *investment cost*, *power*), so the class says little more than the unit.
3. Every `broad` TIMES entry lacks the same kind of concept: a time structure (vintage, timeslice, year fraction), a capacity stock and flow (addition, survival), or a model coefficient (availability factor, capacity-to-activity).
4. The OEO's time classes assume a contiguous time step. They do not fit TIMES timeslices, nor the four recurring time sets of OSeMOSYS (time slice, season, day type, daily time bracket).
5. OSeMOSYS lands between the two, at 39%. Its emissions, storage, demand and cost amounts match well: *emission value*, *energy storage content*, *energy storage capacity*, *energy demand*, *investment cost*, *system cost* and *discount rate*.
6. Its 64 `broad` entries cluster in a few classes. Amounts of activity, production, trade and net charge go to *energy value* (17). Rates go to *power* (11). Costs with no class of their own go to *cost* (7), and salvage values to *monetary value* (4). Shares, ratios and year counts go to a value type: *fraction value*, *relational quantity value* or *time span* (11). Across these and other classes, 11 names are limits that the model sets on a quantity, such as `TotalAnnualMaxCapacity`. OEO has no class for such a limit, so each goes to the class of the quantity it limits.
7. Relations and constraints are not reviewed in these sidecars: `Generator_port`, `rtp_vintyr`, `prc_ts`, `ts_map`, `TradeReverse` and every constraint. The loader accepts them under `names:` (a relation without `unit:`), beyond plan section 3 rule 3, which lists no relations although its own example annotates `rtp_vintyr`.

### OEO gaps

Each gap is a candidate OEO term proposal. The labels and definitions are drafts. `docs/drafts/oeo-term-proposals.md` turns five of them into proposals and says why it leaves out the other ten.

| Spec names | Draft label | Draft definition |
|---|---|---|
| `timeslice`, `TIMESLICE` | time slice | A time slice is a one-dimensional temporal region that groups recurring parts of a year with similar characteristics, such as winter weekday nights, and that an energy system model treats as one unit of time. |
| `vintage` | vintage | A vintage is a time step in which a cohort of artificial objects of the same technology is commissioned. |
| `g_yrfr`, `YearSplit`, `DaySplit` | year fraction | A year fraction is a fraction value that states the share of a year that a time slice or time step covers. |
| `ncap`, `ncap_pasti`, `NewCapacity` | capacity addition | A capacity addition is a power capacity of the artificial objects of one technology that are commissioned in one time step. |
| `coef_cpt` | capacity survival share | A capacity survival share is a fraction value that states the share of a capacity addition of one vintage that is still in operation in a later time step. |
| `coef_af_up`, `CapacityFactor` | availability factor | An availability factor is a utilisation value that states the maximum share of a power capacity that can be used in a time step or time slice. |
| `prc_capact`, `CapacityToActivityUnit` | capacity-to-activity factor | A capacity-to-activity factor is a relational quantity value that states the activity that one unit of capacity yields when used fully for one year. |
| `act`, `RateOfActivity`, `RateOfTotalActivity`, `TotalAnnualTechnologyActivityByMode`, `TotalTechnologyAnnualActivity`, `TotalTechnologyModelPeriodActivity` | process activity | A process activity is a process attribute that quantifies how much of its main commodity a modelled technology produces or uses per time unit. |
| `obj_icost`, `CapitalCost` | specific investment cost | A specific investment cost is an investment cost per unit of power capacity of an artificial object. |
| `Generator_p`, `Port_p` | dispatched power | Dispatched power is a power that an energy transformation unit feeds in or takes out during one time step. |
| `port` | component port | A component port is a model component that represents the point where a modelled component connects to a node of a network model. |
| `MODE_OF_OPERATION` | operating mode | An operating mode is a plan specification that describes one way a technology can run, with its own inputs and outputs. |
| `Production`, `ProductionAnnual`, `ProductionByTechnology`, `ProductionByTechnologyAnnual` | energy production value | An energy production value is an energy amount value that measures the energy produced over a time span. |
| `SalvageValue`, `SalvageValueStorage` | salvage value | A salvage value is a monetary value that states what an artificial object is still worth at the end of a time span. |
| `FixedCost` | specific fixed cost | A specific fixed cost is a fixed cost per unit of power capacity of an artificial object and per year. |

The label *port* is taken in the OEO by a harbour for ships (`OEO_00320032`), so that candidate would need another label. The last four rows come from OSeMOSYS alone. The OSeMOSYS storage names `CapitalCostStorage` and `NewStorageCapacity` are a specific investment cost and a capacity addition too, but per unit of energy storage capacity, so the drafts above, which are per unit of power capacity, do not cover them.

## Unit checks

Run with `uv run mathspec-oeo check SPEC SIDECAR` on each vendored spec and its sidecar in `examples/semantics/`. All three pass with no issues and exit code 0. PyPSA and TIMES leave nothing unchecked. OSeMOSYS leaves 19 comparisons unchecked, all inside masks and assumptions.

The checker applies these rules, from plan section 4:

1. Two units agree only if the factor between them is exactly 1. So `MWh` and `MW*h` agree, but `MW` and `kW` do not, because the data would not be converted.
2. A sum or difference needs both sides to agree. A product or quotient multiplies or divides the units.
3. A power keeps its unit only if the exponent folds to a number, such as `-1`, `1/2` or `2*3`. Otherwise the exponent and the base must both be dimensionless.
4. A constant is a wildcard. It takes the unit of the other operand.
5. A name without a unit is unknown. Every check above it is reported as unchecked, not as passed.
6. A comparison of two quantities inside a `where:` mask, an assumption or a named condition is reported as unchecked. A test against a fixed value, such as `AvailabilityFactor < 1`, is a presence or range test and is not listed.

| Spec | Issues | Checked | Unchecked | Objective unit |
|---|---|---|---|---|
| PyPSA generator | 0 | 5: `adds_to total_cost from Generator_cost`, `bound lower of Generator_p`, `bound upper of Generator_p`, `constraint Generator_injection`, `expression Generator_cost` | 0 | none (the fragment has no objective) |
| TIMES capacity | 0 | 6: `bound lower of act`, `bound lower of cap`, `bound lower of ncap`, `constraint eq_capact_up`, `constraint eq_cpt`, `objective` | 0 | MEUR (pint prints `megaEUR`) |
| OSeMOSYS | 0 | 172: 58 bounds, 94 constraints, 19 named expressions and the objective | 19: 12 `where:` masks and 7 assumptions | MEUR |

Each finding below says whether it is about the spec, a sidecar choice or a limit of the checker.

1. **PyPSA cost per snapshot (spec).** `Generator_cost` is `sum(Generator_p * Generator_marginal_cost)` with no snapshot weighting, so its unit is MW × EUR/MWh = EUR/h, a cost rate. Declaring `total_cost` as EUR fails with `adds_to total_cost from Generator_cost: term and target units disagree: EUR * megawatt / megawatt_hour vs EUR`. Declaring `Generator_cost` as EUR as well fails one step earlier, with `expression Generator_cost: computed and declared units disagree`. The sidecar declares both as EUR/h. Full PyPSA multiplies by the snapshot weightings in the objective, which this fragment leaves out. mathspec's own full PyPSA example does weight: `Process_opex` in `examples/pypsa/process.yaml` multiplies by `snapshot_weightings_objective`. The library's `surface.yaml` describes `total_cost` as "what running the system costs", and no description in the fragment states a unit. So the fragment's total is a cost in EUR only if every snapshot lasts one hour. If it is meant to be a cost in EUR, this is a spec bug. This is the result the plan expected.
2. **TIMES activity per year (sidecar choice).** EQ_CAPACT compares activity with `coef_af_up * prc_capact * g_yrfr * cap`. With `prc_capact` in PJ/(GW·a) and `g_yrfr` dimensionless, the right side is PJ/a, so `act` must be PJ/a. With `act: PJ` the check fails: `constraint eq_capact_up: lhs and rhs units disagree: petajoule vs petajoule / year`, and the objective fails as well (`megaEUR vs megaEUR * year`).
3. **TIMES activity cost carries a year (sidecar choice, spec description gap).** With `act` in PJ/a, `obj_acost` must be MEUR·a/PJ for the two objective terms to agree. With `obj_acost: MEUR/PJ` the check fails: `objective: terms disagree: megaEUR vs megaEUR / year`. The extra year is the sum over the years of a period that TIMES folds into OBJ_ACOST. The spec describes `obj_acost` only as "the cost of a unit of activity, discounted", so the year sum is invisible in the spec.
4. **Two consistent TIMES unit sets (checker limit).** A second assignment also passes with no issues: `act` PJ, `g_yrfr` in years (`a`, the length of the timeslice) and `obj_acost` MEUR/PJ. The checker proves each assignment consistent, but it cannot choose between them. The choice is whether "per year" is a time dimension or a count of years. The sidecar keeps PJ/a, because then `act` lines up with PyPSA's power in the comparison, and says so in the `cap` note. Any unit label in mathspec (#836) would have to state this choice per spec.
5. **Constants are wildcards (checker limit).** A constant takes the unit of whatever it meets, so `lower: 0` counts as a checked bound although nothing was compared, and a hidden conversion constant such as `8760 * p` would pass unseen. All three specs keep their conversions in parameters (`prc_capact`, `CapacityToActivityUnit`), so this did not hide anything here.
6. **Given names take their unit from the sidecar only (checker limit).** `Port_p` and `total_cost` are given, so their units are what the sidecar says. The check covers how the fragment uses them, not how the host model defines them. Merged specs need merged sidecars to close this (plan section 8).
7. **Nothing reported as unchecked in PyPSA and TIMES (checker limit).** Neither spec has a dual, piecewise curve, SOS set, assumption or `where:` comparison of quantities, which are the parts the checker skips. The masks in TIMES (`rtp_vintyr AND prc_ts`, `coef_af_up`) test membership and presence only, so they carry no unit.

The OSeMOSYS findings follow. Unit strings on 142 names (56 parameters, 67 variables and 19 named expressions) pass every check. `DepreciationMethod` is a method code and has no unit.

8. **OSeMOSYS is consistent with one unit set (sidecar choice).** Rates are PJ/a, `YearSplit` and `DaySplit` are lengths in years, amounts are PJ, capacity GW, storage PJ, costs MEUR and emissions Mt. Then all 94 constraints, the 19 named expressions and the objective agree. The checker found no spec bug.
9. **A second OSeMOSYS unit set also passes (checker limit).** With `YearSplit` and `DaySplit` dimensionless, `CapacityToActivityUnit` in PJ/GW and every rate in PJ, the check also has no issues. This is the TIMES choice of finding 4 again. Mixing the two fails: dimensionless `YearSplit` with rates in PJ/a gives 11 issues, such as `constraint Acc1_FuelProductionByTechnology: lhs and rhs units disagree: petajoule / year vs petajoule`. The sidecar picks the first set, because `CapacityToActivityUnit` is then PJ/(GW·a) as in TIMES, and every OSeMOSYS `RateOf...` name is a power. The cost is that `YearSplit` (unit `a`) and TIMES `g_yrfr` (unit `1`) have the same meaning but different units in the two sidecars.
10. **A year is both a time and a count (spec, sidecar choice).** OSeMOSYS discounts with `(1 + DiscountRate) ** YearsSinceStart` and recovers capital with `(1 + DiscountRateIdv) ** (-OperationalLife)`. An exponent must be dimensionless, so `YearsSinceStart`, `YearsUntilEnd`, `OperationalLife` and `OperationalLifeStorage` are counts of years, unit `1`. With `OperationalLife: a` the check fails four times, for example `expression CapitalRecoveryFactor: exponent must be dimensionless, not year`. With `YearsSinceStart: a` it fails seven times, for example `expression DiscountFactor: exponent must be dimensionless, not year`. Yet `YearSplit` is a length in years. So one spec reads "year" as a time in its balances and as a count in its discounting. A discount rate per year would need the exponent `t / (1 a)`, and the spec leaves the `1 a` out. A unit label in mathspec would need a convention for counts of years.
11. **An annual cost is a cost per model year (spec description gap).** `FixedCost` is described as "the annual cost of one unit of installed capacity", which reads as MEUR/(GW·a). With that unit the check fails: `constraint OC2_OperatingCostsFixedAnnual: lhs and rhs units disagree: megaEUR / year vs megaEUR`. OSeMOSYS multiplies capacity by `FixedCost`, calls the product the cost of the year, and sums years as counts in the objective. That is right only because every `YEAR` lasts one year, which the spec's description states ("consecutive integers"). The sidecar declares `FixedCost` as MEUR/GW. This is the OSeMOSYS form of the hidden year sum in TIMES `obj_acost` (finding 3).
12. **Constants hide where a mismatch starts (checker limit).** With `OperationalLife: a`, `SV2_SalvageValueAtEndOfPeriod2` reports `lhs and rhs units disagree: megaEUR vs megaEUR / year`. The real mismatch is in `1 - YearsUntilEnd / OperationalLife`, but the constant `1` takes the unit 1/a and passes. In the same way, the assumption `year_split_sums_to_one` compares `sum(YearSplit)` with `0.9999` and `1.0001`, and the constants cannot say whether they mean 1 or 1 year.
13. **19 OSeMOSYS comparisons are unchecked (checker limit).** Six `where:` masks compare a sum with 0 (`EBa3`, `EBa5` to `EBa8`, `OC1`). These are presence tests, listed only because their left side is an expression and not a single parameter. Six more compare `OperationalLife` or `OperationalLifeStorage` with `YearsUntilEnd` (`SV1` to `SV3`, `SI6` to `SI8`). Seven assumptions make comparisons too: six between two quantities, such as `max_capacity_can_meet_min_activity`, and `year_split_sums_to_one` between a sum and two constants. Working the units of both sides out with the checker's own rules, all 19 agree under the sidecar: years with years, GW with GW, and PJ with PJ. Checking them would take the same left-against-right check that constraints get.
14. **Assumptions and named conditions were skipped silently (checker bug, fixed).** Before this change, the checker neither checked nor listed a comparison inside an assumption or a named condition. For example, a spec with `p_nom` in MW, `energy` in MWh and the assumption `p_nom >= energy` gave `unchecked=()` and `issues=()`, so a reader would take the assumption as fine. The checker now lists such comparisons as unchecked (`holds of assumption ...`, `where of assumption ...`, `condition ...`), with a parametrised test per case. PyPSA and TIMES have neither, so their numbers do not change. One case of the same kind remains: a `when:` comparison inside `cases:`, such as `when: p_nom > energy`, is still skipped silently. OSeMOSYS uses only position tests there (`position(YEAR) == 0`), so this report does not depend on it.
15. **A window width is not checked (checker limit).** `sum_back(NewCapacity, along=YEAR, window=OperationalLife)` reads `OperationalLife` as a number of positions, so it must be a count. The checker does not look at the width's unit. Here the exponent in finding 10 catches a wrong unit anyway.
16. **What OSeMOSYS does not use.** The merged spec has no given names, duals, piecewise curves or SOS sets. Its three macros (`brackets_before`, `brackets_after`, `every_storage_period`) expand before the checker sees the program, so they need no rule.

## Comparison

`uv run mathspec-oeo compare` groups the names of all three specs by OEO class: one row per class that any sidecar uses, one column per spec. Each cell gives the name, its kind, its unit and the match.

```bash
uv run mathspec-oeo compare \
  tests/fixtures/specs/library_generator.yaml=examples/semantics/library_generator.yaml \
  tests/fixtures/specs/times_capacity.yaml=examples/semantics/times_capacity.yaml \
  tests/fixtures/specs/osemosys.yaml=examples/semantics/osemosys.yaml
```

| OEO label | OEO CURIE | library_generator | times_capacity | osemosys |
| --- | --- | --- | --- | --- |
| block size | `oeo:OEO_00140128` |  |  | `CapacityOfOneTechnologyUnit` (parameter, GW, close) |
| cost | `oeo:OEO_00040009` |  |  | `AnnualTechnologyEmissionPenaltyByEmission` (variable, MEUR, broad)<br>`AnnualTechnologyEmissionsPenalty` (variable, MEUR, broad)<br>`DiscountedOperatingCost` (variable, MEUR, broad)<br>`DiscountedTechnologyEmissionsPenalty` (variable, MEUR, broad)<br>`OperatingCost` (variable, MEUR, broad)<br>`TotalDiscountedCostByTechnology` (variable, MEUR, broad)<br>`TotalDiscountedStorageCost` (variable, MEUR, broad) |
| discount rate | `oeo:OEO_00240021` |  |  | `DiscountRate` (parameter, 1, exact)<br>`DiscountRateIdv` (parameter, 1, exact)<br>`DiscountRateStorage` (parameter, 1, exact) |
| emission | `oeo:OEO_00000147` |  |  | `EMISSION` (dimension, close) |
| emission factor value | `oeo:OEO_00340063` |  |  | `EmissionActivityRatio` (parameter, Mt/PJ, close) |
| emission price | `oeo:OEO_00010268` |  |  | `EmissionsPenalty` (parameter, MEUR/Mt, close) |
| emission value | `oeo:OEO_00010079` |  |  | `AnnualEmissionLimit` (parameter, Mt, broad)<br>`AnnualExogenousEmission` (parameter, Mt, close)<br>`ModelPeriodEmissionLimit` (parameter, Mt, broad)<br>`ModelPeriodExogenousEmission` (parameter, Mt, close)<br>`AnnualEmissions` (variable, Mt, close)<br>`AnnualTechnologyEmission` (variable, Mt, close)<br>`AnnualTechnologyEmissionByMode` (variable, Mt, close)<br>`ModelPeriodEmissions` (variable, Mt, close) |
| energy carrier | `oeo:OEO_00020039` |  |  | `FUEL` (dimension, close) |
| energy consumption value | `oeo:OEO_00240019` |  |  | `Use` (variable, PJ, close)<br>`UseAnnual` (variable, PJ, close)<br>`UseByTechnology` (variable, PJ, close)<br>`UseByTechnologyAnnual` (variable, PJ, close) |
| energy demand | `oeo:OEO_00140146` |  |  | `AccumulatedAnnualDemand` (parameter, PJ, close)<br>`SpecifiedAnnualDemand` (parameter, PJ, close)<br>`Demand` (variable, PJ, close)<br>`RateOfDemand` (variable, PJ/a, close) |
| energy storage capacity | `oeo:OEO_00230000` |  |  | `ResidualStorageCapacity` (parameter, PJ, close)<br>`AccumulatedNewStorageCapacity` (variable, PJ, close)<br>`NewStorageCapacity` (variable, PJ, broad)<br>`StorageUpperLimit` (variable, PJ, close) |
| energy storage content | `oeo:OEO_00330012` |  |  | `StorageLevelStart` (parameter, PJ, close)<br>`StorageLevelDayTypeFinish` (variable, PJ, close)<br>`StorageLevelDayTypeStart` (variable, PJ, close)<br>`StorageLevelSeasonStart` (variable, PJ, close)<br>`StorageLevelYearFinish` (variable, PJ, close)<br>`StorageLevelYearStart` (variable, PJ, close)<br>`StorageLowerLimit` (variable, PJ, broad) |
| energy storage level | `oeo:OEO_00330013` |  |  | `MinStorageCharge` (parameter, 1, close) |
| energy storage object | `oeo:OEO_00000159` |  |  | `STORAGE` (dimension, close) |
| energy value | `oeo:OEO_00050019` |  |  | `TotalTechnologyAnnualActivityLowerLimit` (parameter, PJ, broad)<br>`TotalTechnologyAnnualActivityUpperLimit` (parameter, PJ, broad)<br>`TotalTechnologyModelPeriodActivityLowerLimit` (parameter, PJ, broad)<br>`TotalTechnologyModelPeriodActivityUpperLimit` (parameter, PJ, broad)<br>`NetChargeWithinDay` (variable, PJ, broad)<br>`NetChargeWithinYear` (variable, PJ, broad)<br>`Production` (variable, PJ, broad)<br>`ProductionAnnual` (variable, PJ, broad)<br>`ProductionByTechnology` (variable, PJ, broad)<br>`ProductionByTechnologyAnnual` (variable, PJ, broad)<br>`RETotalProductionOfTargetFuelAnnual` (variable, PJ, broad)<br>`TotalAnnualTechnologyActivityByMode` (variable, PJ, broad)<br>`TotalREProductionAnnual` (variable, PJ, broad)<br>`TotalTechnologyAnnualActivity` (variable, PJ, broad)<br>`TotalTechnologyModelPeriodActivity` (variable, PJ, broad)<br>`Trade` (variable, PJ, broad)<br>`TradeAnnual` (variable, PJ, broad) |
| fixed cost | `oeo:OEO_00020168` |  |  | `FixedCost` (parameter, MEUR/GW, broad)<br>`AnnualFixedOperatingCost` (variable, MEUR, close) |
| fraction value | `oeo:OEO_00140127` |  | `coef_cpt` (parameter, 1, broad)<br>`g_yrfr` (parameter, 1, broad) | `DaySplit` (parameter, a, broad)<br>`ReserveMarginTagTechnology` (parameter, 1, broad)<br>`SpecifiedDemandProfile` (parameter, 1, broad)<br>`TechnologyFromStorage` (parameter, 1, broad)<br>`TechnologyToStorage` (parameter, 1, broad)<br>`YearSplit` (parameter, a, broad) |
| investment cost | `oeo:OEO_00020167` |  | `obj_icost` (parameter, MEUR/GW, broad) | `CapitalCost` (parameter, MEUR/GW, broad)<br>`CapitalCostStorage` (parameter, MEUR/PJ, broad)<br>`CapitalInvestment` (variable, MEUR, close)<br>`CapitalInvestmentStorage` (variable, MEUR, close)<br>`DiscountedCapitalInvestment` (variable, MEUR, close)<br>`DiscountedCapitalInvestmentStorage` (variable, MEUR, close) |
| marginal cost | `oeo:OEO_00040008` | `Generator_marginal_cost` (parameter, EUR/MWh, exact) | `obj_acost` (parameter, MEUR*a/PJ, close) | `VariableCost` (parameter, MEUR/PJ, close) |
| monetary value | `oeo:OEO_00040003` |  |  | `DiscountedSalvageValue` (variable, MEUR, broad)<br>`DiscountedSalvageValueStorage` (variable, MEUR, broad)<br>`SalvageValue` (variable, MEUR, broad)<br>`SalvageValueStorage` (variable, MEUR, broad) |
| operational life time | `oeo:OEO_00020178` |  |  | `OperationalLife` (parameter, 1, close)<br>`OperationalLifeStorage` (parameter, 1, close) |
| planned availability | `oeo:OEO_00140126` |  |  | `AvailabilityFactor` (parameter, 1, close) |
| power | `oeo:OEO_00000333` | `Generator_p` (variable, MW, broad)<br>`Port_p` (given variable, MW, broad) | `act` (variable, PJ/a, broad) | `DemandNeedingReserveMargin` (variable, PJ/a, broad)<br>`RateOfActivity` (variable, PJ/a, broad)<br>`RateOfProduction` (variable, PJ/a, broad)<br>`RateOfProductionByTechnology` (variable, PJ/a, broad)<br>`RateOfProductionByTechnologyByMode` (variable, PJ/a, broad)<br>`RateOfStorageCharge` (variable, PJ/a, broad)<br>`RateOfStorageDischarge` (variable, PJ/a, broad)<br>`RateOfTotalActivity` (variable, PJ/a, broad)<br>`RateOfUse` (variable, PJ/a, broad)<br>`RateOfUseByTechnology` (variable, PJ/a, broad)<br>`RateOfUseByTechnologyByMode` (variable, PJ/a, broad) |
| power capacity | `oeo:OEO_00010257` | `Generator_p_nom` (parameter, MW, exact) | `ncap_pasti` (parameter, GW, broad)<br>`cap` (variable, GW, close)<br>`ncap` (variable, GW, broad) | `ResidualCapacity` (parameter, GW, close)<br>`TotalAnnualMaxCapacity` (parameter, GW, broad)<br>`TotalAnnualMaxCapacityInvestment` (parameter, GW, broad)<br>`TotalAnnualMinCapacity` (parameter, GW, broad)<br>`TotalAnnualMinCapacityInvestment` (parameter, GW, broad)<br>`AccumulatedNewCapacity` (variable, GW, close)<br>`NewCapacity` (variable, GW, broad)<br>`TotalCapacityAnnual` (variable, GW, close)<br>`TotalCapacityInReserveMargin` (variable, PJ/a, broad) |
| power generating unit | `oeo:OEO_00000334` | `generator` (dimension, close) |  |  |
| power rating | `oeo:OEO_00230001` |  |  | `StorageMaxChargeRate` (parameter, PJ/a, close)<br>`StorageMaxDischargeRate` (parameter, PJ/a, close) |
| region of relevance | `oeo:OEO_00360020` |  | `region` (dimension, close) | `REGION` (dimension, close)<br>`_REGION` (dimension, close) |
| relational quantity value | `oeo:OEO_00020423` |  |  | `InputActivityRatio` (parameter, 1, broad)<br>`OutputActivityRatio` (parameter, 1, broad)<br>`ReserveMargin` (parameter, 1, broad) |
| renewable energy share value | `oeo:OEO_00020255` |  |  | `REMinProductionTarget` (parameter, 1, close) |
| scenario year | `oeo:OEO_00020097` |  | `period` (dimension, close) | `YEAR` (dimension, exact) |
| system cost | `oeo:OEO_00020116` | `total_cost` (given expression, EUR/h, close) |  | `ModelPeriodCostByRegion` (variable, MEUR, close)<br>`TotalDiscountedCost` (variable, MEUR, close) |
| technology | `oeo:OEO_00000407` |  | `process` (dimension, close) | `TECHNOLOGY` (dimension, close) |
| time span | `oeo:OEO_00030035` |  |  | `YearsSinceStart` (parameter, 1, broad)<br>`YearsUntilEnd` (parameter, 1, broad) |
| time step | `oeo:OEO_00030033` | `snapshot` (dimension, close) |  |  |
| utilisation value | `oeo:OEO_00320072` |  | `coef_af_up` (parameter, 1, broad) | `CapacityFactor` (parameter, 1, broad) |
| variable cost | `oeo:OEO_00020145` | `Generator_cost` (expression, EUR/h, close) |  | `AnnualVariableOperatingCost` (variable, MEUR, close) |

Eleven of the 36 rows hold names from at least two specs. Three hold names from all three: *marginal cost*, *power* and *power capacity*. With two specs, 3 of 13 rows were shared.

What lines up:

1. *Marginal cost* now has a match in units between two models. OSeMOSYS `VariableCost` (MEUR/PJ) and PyPSA `Generator_marginal_cost` (EUR/MWh) are both money per energy. TIMES `obj_acost` (MEUR·a/PJ) is the odd one out, because of the year sum in unit finding 3.
2. *Power* holds PyPSA's dispatch (MW), TIMES `act` (PJ/a) and 11 OSeMOSYS rates (PJ/a), all of one dimension.
3. *Power capacity* holds the installed stock of all three: `Generator_p_nom`, `cap` and `TotalCapacityAnnual`.
4. TIMES and OSeMOSYS meet on six more rows, each with the same meaning on both sides: *technology* (`process`, `TECHNOLOGY`), *region of relevance*, *scenario year* (`period`, `YEAR`), *investment cost* (`obj_icost`, `CapitalCost`, both MEUR/GW), *utilisation value* (`coef_af_up`, `CapacityFactor`, both a cap on the share of capacity used in a time slice) and *fraction value* (`g_yrfr`, `YearSplit`).
5. PyPSA and OSeMOSYS meet on *system cost* and *variable cost*.

What does not line up:

1. Three classes hold units of different dimensions. *Fraction value* holds `g_yrfr` in `1` and `YearSplit` in `a`, though the two mean the same (unit finding 9). *System cost* holds PyPSA's `total_cost` (EUR/h, a rate) and OSeMOSYS `TotalDiscountedCost` (MEUR, a discounted amount). *Energy demand* holds OSeMOSYS amounts (PJ) and the rate `RateOfDemand` (PJ/a). The unit has to travel with the class.
2. OSeMOSYS splits activity across two rows by unit: rates go to *power* and annual amounts to *energy value*. A comparison by class alone would not pair TIMES `act` with OSeMOSYS `TotalTechnologyAnnualActivity`.
3. *Power capacity* now mixes stocks, additions (`ncap`, `NewCapacity`), limits (`TotalAnnualMaxCapacity` and three more) and a reserve in activity units (`TotalCapacityInReserveMargin`, PJ/a). The proposed *capacity addition* term would split off the additions. Nothing in the OEO splits off the limits.
4. 25 rows hold names from one spec only, 23 of them OSeMOSYS. Most cover parts of a model the two small fragments do not have, such as emissions, storage and demand. Two PyPSA rows, *time step* and *power generating unit*, have no counterpart, so the time dimensions still never meet: PyPSA's `snapshot` is a *time step*, and the time slices of TIMES and OSeMOSYS have no class.
5. Value-type rows such as *fraction value* and *relational quantity value* group by kind of number, not by meaning. *Fraction value* now holds eight names, and only `g_yrfr`, `YearSplit` and `DaySplit` share a meaning.

### How the OSeMOSYS spec was added

The spec comes from `osemosys-mathspec` at commit `8ee1bf7`, after its port to mathspec 0.4.0. That port removed both blockers that stopped an earlier attempt: variables now use `missing: absent`, and `YEAR` is declared `ordered: true`. Its fragments merge with `api.load_spec()`, and mathspec 0.4.0's `to_yaml()` wrote the merge, which is vendored as `tests/fixtures/specs/osemosys.yaml`. It loads unchanged under 0.5.0a1. Adding it needed one checker fix (unit finding 14) and no other code change.

## Recommendation

**Short answer:** go on a `unit:` label in mathspec, go on five OEO terms (and ask the OEO maintainers about process activity), and go on the OET (Open Energy Transition) tool with a narrower focus on units. No-go on asking mathspec to adopt the sidecar format or to check units.

### What the prototype measured

1. **Hit rate.** Over non-given parameters and variables, the PyPSA generator has 2 of 3 names (67%) at `exact` or `close`. TIMES capacity has 2 of 10 (20%). OSeMOSYS has 48 of 124 (39%). Across all three, 52 of 137 (38%) match well, 72 (53%) only `broad` and 13 (9%) not at all.
2. **Main OEO gaps.** The OEO lacks the time structure of capacity-expansion models (time slice, vintage, year fraction). It also lacks capacity stocks and flows (capacity addition, survival share) and common model coefficients (availability factor, specific investment cost). Seven of ten TIMES names fall back to a general class that says little more than the unit. OSeMOSYS adds more of the same: recurring parts of a year and a day (season, day type, daily time bracket), operating modes, process activity, production amounts, salvage values and limits that a model sets on a quantity.
3. **Comparison.** 11 of 36 rows in the three-way table hold names from at least two specs, and 3 from all three. With OSeMOSYS, *marginal cost* now pairs two models with the same dimension (EUR/MWh and MEUR/PJ), while TIMES's MEUR·a/PJ still differs. Three classes still join units of different dimensions. So an OEO class alone does not line up two models. The unit has to travel with it.
4. **Unit checks.** Unit strings on 158 names gave 183 checks across the three specs (bounds, constraints, `adds_to` targets, named expressions and objectives), all passing. 19 OSeMOSYS comparisons inside masks and assumptions stay unchecked. The checker found that the PyPSA generator fragment adds a cost rate (EUR/h) to `total_cost`. It also found that TIMES activity must be per year, and that `obj_acost` then hides a sum over years. The full OSeMOSYS model is consistent, but it reads a year as a time in its balances and as a count in its discounting, and its annual costs are costs per model year. Two unit sets pass for TIMES and two for OSeMOSYS, so only the spec author can say which one is meant. Adding OSeMOSYS also found one checker bug, now fixed: assumptions were skipped without a trace.

### (a) Propose a sidecar, `unit:` or `tags:` upstream to mathspec

**Go for an unchecked `unit:` string, or `tags: {unit: ...}`, as a comment on mathspec issue #836. No-go for an upstream sidecar format or for checking.**

1. The checker needs only a free unit string per name. The `unit:` that #836 asks for gives it exactly that, and mathspec would not need to parse it.
2. The findings that matter are about the spec, not the ontology. The PyPSA cost rate, the TIMES year choice and the OSeMOSYS year conventions are the author's intent, so they belong in the spec file, not in a file beside it.
3. A sidecar drifts from its spec. It cannot follow `mathspec.merge` or `mathspec.rename`, and given names take their unit from the sidecar alone (unit finding 6).
4. `docs/about/limits.md` declines unit checking at load. The checker stays outside mathspec, so the request does not reopen that decision.
5. The OEO class (`about:`) serves one domain, energy, while mathspec serves any optimisation model. So the class mapping should stay outside mathspec. A free `tags:` mapping could carry it later if the maintainers choose that route.

Draft: `docs/drafts/mathspec-836-comment.md`.

### (b) Propose OEO terms

**Go for five terms: time slice, year fraction, availability factor, capacity addition and specific investment cost. No-go for the other ten gaps for now, but ask about process activity.**

1. Each of the five appears in at least two frameworks, and the OSeMOSYS sidecar now confirms this by measurement, not by reading files. TIMES `timeslice` and OSeMOSYS `TIMESLICE` both have no class. TIMES `g_yrfr` and OSeMOSYS `YearSplit` and `DaySplit` all fall back to *fraction value*. TIMES `coef_af_up` and OSeMOSYS `CapacityFactor` share the *utilisation value* row. TIMES `ncap` and OSeMOSYS `NewCapacity` fall back to *power capacity*, and TIMES `obj_icost` and OSeMOSYS `CapitalCost` to *investment cost*.
2. Each would turn a `broad` or `none` match into `exact` or `close`. With all five, TIMES would rise from 2 to 7 of 10 at `exact` or `close` (`g_yrfr`, `coef_af_up`, `ncap`, `ncap_pasti`, `obj_icost`), and `timeslice` would get a class. OSeMOSYS would rise from 48 to 53 of 124, or 39% to 43% (`YearSplit`, `DaySplit`, `CapacityFactor`, `NewCapacity`, `CapitalCost`), and `TIMESLICE` would get a class. These are projections, not measurements.
3. Reading the OSeMOSYS names corrected two details of the drafts. OSeMOSYS `AvailabilityFactor` is not the proposed *availability factor*: it is the share of the year capacity is available after maintenance, which matches *planned availability* (`close`). And the storage names `CapitalCostStorage` and `NewStorageCapacity` are per unit of energy, so drafts defined per unit of power capacity do not cover them.
4. Process activity is the largest cluster of `broad` matches the prototype measured: TIMES `act` and nine OSeMOSYS names (five activity variables and four activity limits), with rates in *power* and amounts in *energy value*. The draft still leaves it out, because its meaning depends on the commodity each process picks. But it is now worth a question to the OEO maintainers.
5. The other gaps are a role, model bookkeeping, a unit conversion or wiring, or appear in one framework only. The draft lists why each was left out.
6. The matches are one reviewer's judgement. An OEO contact should review the coverage tables before the requester posts anything.

Draft: `docs/drafts/oeo-term-proposals.md`.

### (c) Keep developing the OET-internal tool

**Go, with units first and OEO classes second.**

1. The unit checker found a real question in all three specs, with no data and no change to mathspec. That is the clearest payoff of the prototype. On the full OSeMOSYS model it ran 172 checks with no false alarm.
2. The OEO mapping helps less for now. Its hit rate on the capacity-expansion specs is 20% (TIMES) and 39% (OSeMOSYS), and the three-way comparison lines up 11 of 36 rows.
3. Next steps, in order:
    1. Sidecars across merged and renamed specs, because real specs are built from fragments (plan section 8).
    2. Run the checker on mathspec's full PyPSA examples, which weight snapshots and so should give costs in EUR.
    3. Check comparisons inside `where:` masks, assumptions and named conditions like constraints, and list `when:` comparisons inside `cases:` (unit findings 13 and 14).
    4. If #836 lands, read units from the spec's `unit:` field and keep the sidecar for OEO classes only.
4. Keep it OET-internal until mathspec decides on #836 and the OEO answers the term proposals.
