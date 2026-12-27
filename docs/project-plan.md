# ASHRAE 1651-RP Update: Project Plan

Draft 3, December 26, 2026. The original scripts are being rerun to check them against the archive (section 7). No other analysis work has started.

**Changes from draft 2**

- Added the results so far of rerunning the original 2015 scripts, including the eppy version they need.
- Phase 1 now compares new scripts with a working rerun of the originals, with known exceptions listed.
- PNNL release R3 has been found on this computer.
- Prototype models are now kept in the repository, in `input_files/prototypes`.

**Changes from draft 1 to draft 2**

- The Python 3 port and restructuring now come first (Phase 1).
- New Phase 2 recreates the report's tables and figures in Python with Plotly.
- New Phase 4 tests every EnergyPlus version from 8.3 to 26.2 on a subset of buildings and cities.
- Phase 6 now measures each PNNL prototype update separately, including intermediate releases and code editions.

## 1. Goal

Redo the 1651-RP maximum-technology analysis with the same 30 measures, using a current EnergyPlus, current prototype models, and restructured Python 3 scripts. Along the way, measure separately how much of the change in results comes from:

1. EnergyPlus, 8.3 to 26.2, **and which versions in between caused it**
2. Each PNNL release of the prototypes, with the code edition held at 90.1-2013
3. Each code edition: 90.1-2013, 2016, 2019 and 2022
4. The change of cities

Also recreate the original report's tables and figures from code, so that the same exhibits can be produced for the original and the new results.

**Not included:** new measures, updated measure performance levels, cost analysis, and PV. Keeping the measures fixed is what makes the comparison valid.

## 2. Approach: change one thing at a time

| Step | EnergyPlus | Prototype release | Code edition | Difference from the previous step |
|---|---|---|---|---|
| 0 | 8.3 | R1 (2014) | 2013 | Published results |
| 1 | 26.2 | R1, converted | 2013 | EnergyPlus effect |
| 2a | 26.2 | R2 (by August 2019) | 2013 | First prototype update |
| 2b | 26.2 | R3 (2020) | 2013 | Second prototype update |
| 2c | 26.2 | R4 (October 2023) | 2013 | Third prototype update |
| 3a | 26.2 | R4 | 2016 | Code edition 2013 to 2016 |
| 3b | 26.2 | R4 | 2019 | Code edition 2016 to 2019 |
| 3c | 26.2 | R4 | 2022 | Code edition 2019 to 2022 |
| 4 | 26.2 | R4 | 2022 | New study in the current cities |

Between steps 0 and 1, a separate sensitivity analysis runs a subset of cases through **every** EnergyPlus release (section 3).

Rules for the comparisons:

- **Same cities on both sides.** Any two steps are compared using only the cities they share (section 4).
- **Same weather files.** Use one weather file per city in every step.
- **Constant weights and site-to-source factors** through step 3c. Apply any new values in step 4 and report their effect separately.
- **The order is fixed.** The newer prototypes can't run in 8.3, so prototype effects are always measured in 26.2. The report should say so.

### Report results two ways

The original method keeps the option with the lowest site energy at each stage, so a tiny change early on can alter everything after it.

- **Locked:** use the 2015 selections. This shows the direct effect of the change. Used for every step.
- **Re-optimized:** select again. This shows the effect on the study's conclusions. Used for steps 1, 2c, 3c and 4.

The difference between the two is the effect of changed selections.

## 3. EnergyPlus version sensitivity analysis

**Question:** which EnergyPlus versions changed the results, for which buildings, climates and end uses, and why?

**Versions:** all 24 full releases, each already installed on this computer: 8.3, 8.4, 8.5, 8.6, 8.7, 8.8, 8.9, 9.0, 9.1, 9.2, 9.3, 9.4, 9.5, 9.6, 22.1, 22.2, 23.1, 23.2, 24.1, 24.2, 25.1, 25.2, 26.1 and 26.2. Release candidates and special builds are left out.

**Proposed subset** (decision 9):

| Building | Why it is included |
|---|---|
| Medium Office | Multiple-zone VAV with packaged cooling |
| Secondary School | VAV with chillers and boilers |
| Stand-alone Retail | Single-zone packaged systems |
| Small Hotel | Guest room units and high hot water use |
| Mid-rise Apartment | Residential schedules and systems |
| Full Service Restaurant | Kitchen exhaust, cooking and refrigeration |

| City | Climate |
|---|---|
| Miami | Very hot, humid (1A) |
| Albuquerque | Mixed, dry (4B) |
| Chicago | Cool, humid (5A) |
| Fairbanks | Subarctic (8) |

**Two models for each building and city:** the final 2015 baseline, and the final 2015 case with all selected measures. The second one matters because measures use parts of EnergyPlus that the baselines don't, and it shows whether *savings* moved as well as energy use.

**Size:** 6 buildings x 4 cities x 2 models x 24 versions = 1,152 runs, about 4 to 9 hours.

**Method**

1. Convert each model one version at a time, starting from 8.3, and run it in every version.
2. Plot site energy and each end use by version. The 23 version-to-version changes add up to the total change.
3. Flag any single step that moves whole-building site energy by more than 0.5%, or a significant end use by more than 2%.
4. For each flagged step, separate the two possible causes: the converter changed the inputs, or the simulation engine changed. Compare the files before and after conversion, then check the release notes.
5. If a measure seems responsible, add its case before and after the measure for that version step only.
6. Check that the subset is representative: Phase 3 runs all 272 baselines in both 8.3 and 26.2, so the subset's total change can be compared with the full set. Add buildings or cities if it isn't.

**Limits:** this analysis explains causes. It can't give national averages. Hospital, Large Office and Outpatient Healthcare are not covered unless step 6 shows they behave differently.

## 4. PNNL prototype updates

"Prototype version" means two different things, and the plan keeps them apart:

- **Release:** PNNL corrects and improves the models from time to time, for all code editions.
- **Code edition:** 90.1-2013, 2016, 2019 or 2022 requirements applied to the same building.

Releases found on PNNL's web page and archived copies of it:

| Release | Dates seen | EnergyPlus | 90.1 editions | Cities |
|---|---|---|---|---|
| R1, used in 1651-RP | On the page through at least December 2017 | 8.0 | 2004 to 2013 | Original 17 |
| R2 | On the page by August 2019 | 8.0 | 2004 to 2016 | 17, mostly new |
| R3 | Files dated June 2020 | 9.0 | 2004 to 2019 | 19 |
| R4, current | October 2023 | 22.1 | 2013 to 2022 | 19 |

**What still has to be confirmed in Phase 0**

- **Obtaining R2.** PNNL's page offers only R4. The Internet Archive holds some earlier files, but complete coverage has not been checked. If files are missing, ask PNNL for them. R3 is already in hand for the 2013, 2016 and 2019 editions.
- **Whether R2 changed the 2013 models** or only added the 2016 edition and new cities. If only the cities changed, step 2a shows no effect and can be dropped.
- **Any further releases** not visible in the archived pages.

**Shared cities.** El Paso, Albuquerque and Fairbanks appear in all four releases. Miami is in R1 and R4, but archived pages for R2 and early R3 list Honolulu for that climate instead. So steps 2a and 2b use three cities, while the overall R1 to R4 comparison uses four. Within R4, the code edition comparisons can use all 16 U.S. cities.

**Method**

1. Convert every release to 26.2, so only the prototypes differ.
2. First compare **baselines** for every step, all 16 buildings. This is quick and shows where the changes are.
3. Compare the input files themselves and list what PNNL changed: loads, schedules, envelope, HVAC, controls. PNNL publishes few change notes, so the files are the main evidence. Its 2014 enhancements report covers changes made before R1.
4. Apply the **locked measures** to every version, to see how savings change.
5. **Re-optimize** only at R4-2013 and R4-2022. Do the others only if locked results show a large shift.

**Limitation:** three or four cities can't give a national average, and most of them are hot or dry. If national figures are needed for the release effect, the models must be adapted to the original 17 cities (decision 3).

## 5. Tables and figures

**Goal:** every exhibit in the report produced by Python, with Plotly for the figures. Layout can differ; **the numbers must match**.

The report's list of tables and figures has 145 tables and 81 figures. The appendices add the weighting tables and a detailed page of results for each of the 272 building and city combinations.

| Group | Examples | Source of the numbers |
|---|---|---|
| A. Study results | Energy change by building and climate, end-use charts, scenario comparisons, measure savings | Archived results (CSV files) |
| B. Measure development | Fan efficiencies, lighting multipliers, office equipment power, boiler curves | Project spreadsheets in `Task2d`, `Task2e` and similar, or entered as data files |
| C. From other publications | Efficiency requirements, reproduced figures, literature tables | Entered from the report as data files, with the source cited |
| D. Pictures and diagrams | Photographs, equipment data sheets, system diagrams | Not numeric; keep the original image |

A first look suggests about half of the exhibits are in group A. The exact split comes from the catalogue in Phase 2.

**How a match is judged**

- Tables: every value equals the printed value at the printed precision.
- Figures: the plotted data equals the data behind the original chart. Where only the picture survives, check labelled values and overall shape, and mark the figure as visually checked.
- Any mismatch is explained: an error in the new code, or an error or later change in the original.

**Design**

- One function per exhibit, which takes a results set as input. The same function then draws the original, the new, or a side-by-side comparison.
- Interactive HTML versions, plus static images for the written report.
- Automated tests compare group A values with the published numbers.

New exhibits, not in the original report: change by EnergyPlus version, change by prototype release and code edition, and an overall chart stepping from the published result to the new one.

## 6. What we already have

| Item | Status |
|---|---|
| Archived input files, all six scenarios | 68,634 files, 14,031 of them for Scenario 0, with measures applied |
| Archived results | CSV files for all six scenarios, 244 columns per run |
| Result and analysis spreadsheets | In `Task2d`, `Task2e`, `Task2i`, `Task3c` and others |
| Original scripts | `allMeasures.py`, about 9,600 lines and 183 functions, plus three smaller scripts, Python 2 |
| Code repository | `D:\repos\MaxTech`, with this plan, the original scripts, the new structure and a map of where each function will go. Nothing ported yet |
| Lighting schedules needed by some measures | In `Task2f\gatherLiteSchCsvFromZips`, covering all 272 building and city combinations |
| Original 17 weather files | In the EnergyPlus 8.3 install |
| EnergyPlus 8.3 to 26.2 | All 24 full releases installed, in `D:\EnergyPlusVersions` and on C: |
| Version converters, 8.3 to 26.2 | All found on this computer |
| Prototypes as used in 2015 (R1) | All 272, as the archived `BASE-orig` files: converted to 8.3 and lightly edited by the script. Of the untouched PNNL originals, only Secondary School in Chicago has been found |
| Intermediate prototypes (R3) | 16 buildings, 19 cities, editions 2013, 2016 and 2019, with PNNL's results, in `D:\energycodes-prototypes` |
| Intermediate prototypes (R2) | Not yet obtained |
| Current prototypes (R4) | Available from PNNL; not yet downloaded |
| Complete 2015 run packages | Input files, results and logs for every case, in `F:\arc\2016-12-22`. All 68,634 input files are identical to the published archive |
| Working rerun of the original scripts | In `F:\MaxTech-work` (section 7) |

## 7. Findings that shape the plan

**Zone names have not changed.** For all 16 buildings, the zone names in the 90.1-2019 examples shipped with EnergyPlus 26.2 are identical to the 2015 baselines. Zone-based lookups should therefore carry over. This still needs checking in the other releases and editions.

**Packaged HVAC has changed.** Eight building types now include `AirLoopHVAC:UnitarySystem` with `Fan:SystemModel`: Small Hotel, both restaurants, both retail buildings, both schools and Warehouse. The fan, duct and DX cooling measures look for the older objects and could skip the new ones without any error. The intermediate releases will show when this changed.

**Some buildings already include heat recovery.** The newer apartment models have energy recovery units that the originals did not, so that measure needs a new applicability check.

**Several measures are relative to the baseline.** Applied unchanged to a more efficient baseline, they would overstate or distort the technology:

| Measure | How it is defined now | Proposed treatment |
|---|---|---|
| Exterior lighting (XL01) | Existing power x 0.221 | Fix the resulting 2015 power level |
| Interior LED lighting (IL06) | Multiplier per zone | Fix the resulting 2015 power density |
| Office equipment (IE03) | Subtracts a set W/m2 per building | Fix the resulting 2015 power density |
| Roof insulation (EO04) | 2 to 5 x baseline R-value | Fix the resulting 2015 R-values by climate zone |
| Duct pressure (HDP05) | Cuts part of the pressure rise by half | Fix the resulting 2015 pressure, or document as relative |
| Fans (HDE01) | Existing motor efficiency + 0.022, fixed impeller efficiency | Fix the resulting 2015 efficiency |

Any rule needs a guard: never make a building worse than its new baseline. The remaining measures need the same review.

**Some failures are silent.** The LED lighting measure makes no change if it can't find a zone in its table. The new scripts must stop with an error instead.

**Transformer size depends on the previous run.** Most measures resize transformers from the previous simulation's peak power. The 2015 run packages on F: include those outputs, so the value can be reproduced and compared like any other.

### Rerunning the original 2015 scripts

**Question:** does the original script still create the archived input files?

**Method.** The unmodified script logic runs in Python 2.7. Each EnergyPlus run is replaced by that case's 2015 output, so the script makes its own selections and transformer sizes. Every file created is compared with the archive, ignoring only line endings.

**Results on the evening of December 26, 2026** (296 of 1,632 cases; the rest are still running)

| Files | Count | Explanation |
|---|---|---|
| Identical to the archive | 14,236 | All 16 building types and all six scenarios, but few cases yet for Scenarios 1 to 5 |
| Different | 70 | Hospital daylighting, Scenario 0, four cities |
| In the archive but not created | 30 | Leftover files in one case, Strip Mall in Vancouver |

The selection and results spreadsheets match in every finished case, apart from the computer name and folder columns.

**eppy must include the fix for issue #21.** The script needs **eppy r0.464a (January 13, 2015) or later**, not r0.46 as the project notes say. In r0.46, `makeplantloop` and `makecondenserloop` leave the inlet and outlet branches out of the `BranchList` objects. The script has a commented-out workaround, with a note that r0.464a fixed the problem. With plain r0.46, the ground source heat pump, chilled beam, radiant and some other HVAC files come out wrong, without any error. No copy of r0.464a has been found, so the rerun uses r0.46 with four lines corrected in `hvacbuilder.py`, which reproduces the archived files. The new code needs a test that every loop's branch lists include the inlet and outlet branches.

**Exact comparisons of angles make results depend on rounding.** The daylighting and light shelf measures test for values such as `tilt == 90` and `azimuth != 0`. Tiny rounding differences then decide which windows and rooms count. Two consequences:

- The new scripts must compare angles with a tolerance.
- **The 2015 results are not consistent with each other.** Two corner patient rooms (`PatRoom5` on floors 3 and 4) have the same geometry in all 17 Hospital models. In Scenario 0 they get daylighting controls in six cities (Baltimore, Chicago, Fairbanks, Helena, Memphis and Vancouver) and not in the other eleven. The rerun gives the eleven-city version. Rounding is the likely cause, but this has not been proven. The effect on energy use has not been measured, and it carries into later measures wherever the daylighting option was selected.

**One archived case contains leftovers.** Scenario 0 Strip Mall in Vancouver has 76 input files, of which 30 come from an earlier run with an extra baseline step, `FixStPtMnSZRH`, that the final script does not have. Its results spreadsheets use only the 46 correct files. Leave the 30 out of comparisons and counts.

**Not covered by the rerun**

- The first file in each case, `BASE-orig`, which is made from PNNL's models. The one case that could be tested, Secondary School in Chicago, matches: all 2,266 objects.
- The lighting schedules for daylighting by fixture. They come from illuminance maps that the 2015 runs deleted, so the archived schedules were used.

## 8. Work phases

### Phase 0: Set up
- Create a working folder on F: (about 1,087 GB free) for models and outputs. C: has only about 10 GB free. Code stays in `D:\repos\MaxTech`.
- Make no changes anywhere under the archived project folder, including new files. Copy inputs out of it before working on them.
- Fix the versions of Python and libraries.
- Obtain prototype releases R2 and R4, and the weather files for all releases. Add the models to `input_files/prototypes`. This can continue during Phases 1 to 3.
- Record the source and checksum of every input.

**Done when:** the inputs for Phases 1 to 3 are catalogued, and R2 is either in hand or requested from PNNL.

### Phase 1: Port and restructure the scripts
Still producing 8.3 files. Port first and restructure second, so any difference has one cause.

1. Finish the rerun of the original scripts (section 7) and keep it as the reference for the port.
2. Port with no change in logic, starting with one simple measure (exterior lighting) and one difficult one (DX cooling).
3. For each archived case, apply the measure to the same starting file and compare the result with the archived file, object by object. **No simulations are needed for this.**
4. Compare numbers with a tolerance, because Python 2 and 3 write them differently. Read transformer peak power from the 2015 run packages.
5. Port the option selection and results scripts, and check them against the archived results.
6. Restructure into the layout in section 9, rerunning the same comparisons after each change.
7. Replace exact angle comparisons with a tolerance as a separate, recorded change, because it will alter some Hospital files.
8. Build the runner and test it on a small set of 8.3 cases.

The archived script is the one that made the archived files: apart from the license header, it matches the copy saved with each scenario's August 2015 runs, except for the scenario number. Mismatches in the port are therefore porting errors, apart from the exceptions in section 7.

**Done when:** all 14,031 Scenario 0 files and the archived selections are reproduced, apart from the 30 leftover files, or each difference is explained.

### Phase 2: Recreate the report's tables and figures
Uses the archived results, so it needs no simulations. It can start once the results scripts are ported.

1. Load the archived results for all six scenarios into the results database.
2. Catalogue every exhibit: group, data source, and status.
3. Build group A first, starting with the executive summary and Sections 7 and 8, then the measure results in Section 6, then the appendices.
4. Add groups B and C as data files.
5. Check every exhibit against the published report.

**Done when:** every numeric exhibit matches or its difference is explained, and every other exhibit is listed with the reason.

### Phase 3: Baselines
- Rerun the 272 original baselines in 8.3 and compare them with the archived results. This confirms that this computer reproduces the published study.
- Convert the 272 baselines to 26.2 and run them.
- Review conversion messages and new warnings.

**Done when:** 8.3 matches the archive within tolerance, and the total 8.3 to 26.2 change is known for every building and city.

### Phase 4: EnergyPlus version sensitivity
- Pilot with Medium Office in Chicago through all 24 versions.
- Run the full subset and explain each flagged version step, as described in section 3.
- Test the custom control programs used for occupancy and transformers in each version.

**Done when:** every flagged step has a cause, and unexplained change is small and stated.

### Phase 5: EnergyPlus effect with measures (step 1)
- Pilot: convert and run Medium Office and Secondary School in Chicago, all measures.
- Record conversion time and failure rate, then convert and run all 14,031 Scenario 0 files (locked).
- Expand HVAC templates before simulating. The variable refrigerant flow files need this; check for others.
- Update the scripts to write 26.2 files directly and compare them with the converted files.
- Run step 1 re-optimized.
- Use the Phase 4 findings to explain changes in each measure's savings.

**Done when:** each measure has an 8.3-to-26.2 comparison, and failed cases are listed with causes.

### Phase 6: PNNL prototype updates (steps 2a to 3c)
1. Convert all releases and editions to 26.2. Run unmodified R4 models in 22.1 first and compare them with the results PNNL supplies; do the same for R3 in 9.0 if its results are available.
2. Run and compare baselines for every step, and list what PNNL changed.
3. Review the eight baseline modifications from 2015 for each release: still needed, already fixed by PNNL, or no longer applicable.
4. Convert the relative measures to fixed targets, and add support for the newer HVAC objects.
5. Work building by building: Medium Office first, then Small Office, one retail building and Secondary School, then the rest.
6. Run locked measures for every step, then re-optimize R4-2013 and R4-2022.

**Done when:** each prototype update has a measured effect with its main causes, and every applicable measure demonstrably changes the intended objects in every building.

This is likely the largest and least predictable phase.

### Phase 7: New study (step 4)
- Run Scenario 0 for 90.1-2022 in the current PNNL cities.
- Resolve errors using a small set of buildings and cities before each full run.
- Run Scenarios 1 to 5 if they are still wanted.

**Done when:** all cases complete, or exceptions are documented, and the quality checks pass.

### Phase 8: Analysis and reporting
- Produce the Phase 2 exhibits from the new results, side by side with the originals.
- Show the change from the published result to the new one, step by step, by building, climate and end use.
- Compare each measure's savings and how often it is selected.
- Publish the scripts, inputs and results in a form others can rerun.

### What can overlap

| Phase | Needs |
|---|---|
| 1. Scripts | Phase 0 inputs |
| 2. Tables and figures | Results scripts from Phase 1 |
| 3. Baselines | Runner from Phase 1 |
| 4. Version sensitivity | Phase 3 |
| 5. Measures in 26.2 | Phases 1 and 3; best after 4 |
| 6. Prototype updates | Phases 1 and 5; R2 obtained or dropped |
| 7. New study | Phase 6 |
| 8. Reporting | Phases 2 and 7 |

Phase 2 can run alongside Phases 3 and 4.

## 9. New script structure

The folders are set up in `D:\repos\MaxTech`; `docs/porting-map.md` shows where each original function will go.

| Part | Purpose |
|---|---|
| `measures/` | One module per measure, each stating where it applies and what it must change |
| `baselines/` | One module per baseline modification |
| `hvac/` | Shared functions for finding and replacing systems, old and new object types |
| `data/` | Building-specific values, zone tables, weights and cities, moved out of the code |
| `runner.py` | Runs 12 cases at once in any EnergyPlus version, resumes after interruption, compresses outputs |
| `selection.py` | Locked and re-optimized modes |
| `results.py` | Results database: one row per run, tagged by EnergyPlus version, prototype release, code edition, city, scenario and measure |
| `reports.py` | Tables and Plotly figures; likely to become a folder with one module per report section |
| Version conversion (to be added) | Steps models through the EnergyPlus converters and records every message |
| `tests/` | File comparisons, unit tests per measure, published-value checks, and a short simulation set |

Prototype models are in `input_files/prototypes`, sorted by release, code edition and building, with a list of sources and checksums.

Keep the eppy library for the port, since the originals were built on it. Use a current release, and test its loop branch lists (issue #21). Consider alternatives only after the port is proven.

## 10. Quality checks

- **Right inputs:** building, city, weather file and version in the output must match the case name.
- **Measure took effect:** the intended inputs changed, and nothing else did.
- **Completeness:** no missing, failed or duplicate cases.
- **Errors:** compare warnings and severe errors with the baseline for every case.
- **Unmet hours:** flag cases where a measure saves energy by failing to meet setpoints. The original selection used site energy alone.
- **Reasonableness:** review end uses across buildings and climates, as in Appendix 5 of the report.
- **Published values:** group A tables and figures still match after every code change.

Proposed starting tolerances, to be revised after Phase 3:

| Comparison | Flag if energy differs by more than |
|---|---|
| Recreated tables against the report | Any difference at the printed precision |
| 8.3 rerun against the archive, site energy | 0.1% |
| 26.2 against 8.3, whole building | 2% |
| 26.2 against 8.3, any significant end use | 5% |
| One EnergyPlus version to the next, whole building | 0.5% |
| One EnergyPlus version to the next, any significant end use | 2% |
| PNNL model in its own version against PNNL's results | 0.1% |

## 11. Decisions needed

| # | Decision | Recommendation | Needed by |
|---|---|---|---|
| 1 | Final code edition | 90.1-2022 | Phase 6 |
| 2 | Final EnergyPlus version | Fix at 26.2 for the whole project | Phase 3 |
| 3 | Cities for the prototype steps | The shared cities; adapt to all 17 only if national figures are needed | Phase 6 |
| 4 | Cities for the new study | The 16 U.S. cities; add the 3 international ones if useful | Phase 7 |
| 5 | Relative measures | Fix at the 2015 performance levels | Phase 6 |
| 6 | Construction weights | Keep the originals through step 3c, then update | Phase 7 |
| 7 | Scenarios 1 to 5 | Decide after seeing Scenario 0 | Phase 7 |
| 8 | Permission to reuse and publish | Confirm with ASHRAE what can be released, including report tables and results. The code repository is public | Before publishing |
| 9 | Subset for the version sensitivity | The six buildings and four cities in section 3 | Phase 4 |
| 10 | How far to recreate groups B and C | Do all numeric exhibits, but after group A | Phase 2 |

None of these blocks Phase 1.

## 12. Computing time and disk space

Based on timing runs on this computer (12-core Ryzen 9 3900X), 12 simulations at a time. The 26.2 figures come from prototypes without measures, plus up to about 50% for measures. They cover one clean pass, with no reruns.

| Work | Runs | Time | Compressed output |
|---|---|---|---|
| Phases 1 and 2: scripts, tables and figures | Few | Not significant | Small |
| Phase 3: baselines in 8.3 | 272 | about 2 hours | under 1 GB |
| Phase 3: baselines in 26.2 | 272 | 15 to 30 minutes | under 1 GB |
| Phase 4: 24 EnergyPlus versions | 1,152 | 4 to 9 hours | about 1 GB |
| Phase 5: archived Scenario 0 files | 14,031 | 14 to 20 hours, plus conversion | 10 to 15 GB |
| Phase 5: Scenario 0, re-optimized | about 14,000 | 14 to 20 hours | 10 to 15 GB |
| Phase 6: baselines, all releases and editions | about 1,200 | 1 to 2 hours | about 1 GB |
| Phase 6: locked measures, three cities | about 6,900 | 7 to 10 hours | 5 to 7 GB |
| Phase 6: re-optimized R4-2013 and R4-2022, four cities | about 6,600 | 6 to 10 hours | 5 to 7 GB |
| Phase 7: Scenario 0, 16 cities | about 13,200 | 13 to 19 hours | 10 to 14 GB |
| Phase 7: Scenarios 1 to 5 | about 51,000 | 2 to 3 days | 40 to 60 GB |

- **One clean pass takes roughly 4.5 to 7 days of computing**, and up to about 120 GB. The new sensitivity and prototype work adds less than a day of that.
- Conversion time has not been measured, and Phase 4 converts through every version. The pilots in Phases 4 and 5 will establish it.
- The original project repeated all or some of its runs almost seventy times. Plan for many partial reruns.
- Avoid full runs in 8.3: Scenario 0 alone would take about 4 days.
- People's working time is not estimated here. The first ported measures and the first group of exhibits will give a sound basis for it.

## 13. Main risks

| Risk | Response |
|---|---|
| Release R2 can't be found | Check the Internet Archive early and ask PNNL; if it is missing, combine steps 2a and 2b and say so |
| The archive has flaws that look like porting errors | Use the exceptions found by the rerun (section 7) and add to them as they are found |
| Rounding changes which rooms or windows a measure affects | Compare angles with a tolerance, and test buildings with identical geometry for identical treatment |
| Version effects are blamed on the engine when the converter caused them | Compare inputs before and after conversion for each flagged step |
| The subset misses an effect in other buildings | Compare with the full 272-baseline change from Phase 3 |
| Porting takes longer than expected and holds up everything | Start Phases 2 and 3 as soon as the results scripts and runner work |
| Published numbers can't be reproduced from archived data | Trace to the project spreadsheets; log the ones that remain |
| Measures silently do nothing on new HVAC systems | Each measure must confirm what it changed, or stop |
| Conversion alters or breaks complex HVAC files | Pilot first; compare converted files with freshly generated ones |
| A small change flips selections and hides the cause | Report locked and re-optimized results |
| Prototype fixes get applied twice | Review each baseline modification for each release in Phase 6 |
| Scope grows into new measures | Keep a list for a later phase |
| Archive is damaged or lost | Keep it read-only, with a second copy on another drive |

## 14. First tasks

1. Create the working folder and catalogue the archived inputs.
2. Finish the rerun of the original scripts and explain any new differences.
3. Look for the R2 prototype files, and ask PNNL for any that are missing.
4. Turn the rerun's comparison into a tool that checks new files against the archive.
5. Port exterior lighting and DX cooling, and check them against the archive.
6. Port the remaining measures and baseline modifications, then the selection and results scripts.
7. Restructure, keeping the comparisons passing.
8. Load the archived results and recreate the first exhibits: Tables E1 to E3 and Figure E6.

## Sources

- 1651-RP final report, Sections 2, 4, 5, 6, 7 and 8 and the appendices
- Archived scripts, input files and results in `electronic results`
- [DOE/PNNL prototype building models](https://www.energycodes.gov/prototype-building-models), viewed December 26, 2026
- Internet Archive copies of PNNL's prototype page: [May 2016](https://web.archive.org/web/20160513042026/https://www.energycodes.gov/development/commercial/prototype_models), [December 2017](https://web.archive.org/web/20171203101000/https://www.energycodes.gov/development/commercial/prototype_models), [August 2019](https://web.archive.org/web/20190822192228/https://www.energycodes.gov/development/commercial/prototype_models), [April 2021](https://web.archive.org/web/20210420020109/https://www.energycodes.gov/development/commercial/prototype_models), [December 2023](https://web.archive.org/web/20231219214213/https://www.energycodes.gov/prototype-building-models)
- [Enhancements to ASHRAE Standard 90.1 Prototype Building Models](https://www.pnnl.gov/main/publications/external/technical_reports/PNNL-23269.pdf), PNNL-23269, 2014
