# Porting map

Where each part of `legacy/2015/allMeasures.py` is planned to go in `src/maxtech`. All 183 functions are listed. Nothing has been ported yet, and the module names can change.

Homes for shared functions come from tracing which measures call them in the 2015 script.

## Measures

| Code | Measure | New module in `measures/` | Entry function | Line |
|---|---|---|---|---|
| XL01 | LED exterior lighting | `xl01_ext_lighting.py` | `measXL01_ExtLtg` | 741 |
| IE03 | Highest efficiency office equipment | `ie03_office_equipment.py` | `measIE03_OffcEqp` | 753 |
| IL06 | High performance lighting (LED) | `il06_led_lighting.py` | `measIL06_IntLtg` | 818 |
| IL05 | Shift from general to task illumination | `il05_task_lighting.py` | `measIL05_TskIllm` | 857 |
| DA02 | Optimal daylighting control | `da02_daylighting.py` | `measDA02_DayLite` | 936 |
| DA05 | Daylighting and occupant control by fixture | `da05_fixture_control.py` | `measDA05_DyLtFix` | 1178 |
| EO04 | Optimal roof insulation level | `eo04_roof_insulation.py` | `measEO04_RfInsul` | 1221 |
| EF01 | Optimal choice of vertical fenestration | `ef01_fenestration.py` | `measEF01_Fene` | 1294 |
| DP01 | External light shelves | `dp01_light_shelves.py` | `measDP01_LitShlf` | 1337 |
| HDE01 | High performance fans | `hde01_fans.py` | `measHDE01_Fans` | 1578 |
| HDP05 | High performance ducts | `hdp05_duct_pressure.py` | `measHDP05_DuctPrs` | 1618 |
| HS39 | Indirect evaporative cooling | `hs39_evap_cooling.py` | `measHS39_EvapCl` | 1639 |
| HV17 | Demand controlled ventilation | `hv17_demand_ventilation.py` | `measHV17_DCV` | 1998 |
| HC11 | Multiple-zone VAV ventilation optimization | `hc11_vav_optimization.py` | `measHC11_VAVopt` | 2263 |
| HDE12 | Optimal water/air cooling coils | `hde12_water_air_coils.py` | `measHDE12_WtrAir` | 2281 |
| HDO03 | Occupant sensors for air handling equipment | `hdo03_occupancy_ahu.py` | `measHDO03_OccAHU` | 2376 |
| HV09 | Energy recovery ventilators | `hv09_energy_recovery.py` | `measHV09_ERV` | 2616 |
| HCE16 | High efficiency, variable speed DX cooling | `hce16_dx_cooling.py` | `measHCE16_DXcool` | 2791 |
| HHE06 | High efficiency heat pumps | `hhe06_heat_pump.py` | `measHHE06_HtPump` | 3074 |
| HS03 | Ground source heat pump | `hs03_ground_source.py` | `measHS03_GSHP` | 3526 |
| HCE15 | High efficiency, variable speed chillers | `hce15_chillers.py` | `measHCE15_Chlr` | 4234 |
| HS52 | Heat recovery chiller | `hs52_heat_recovery_chiller.py` | `measHS52_HtRecCh` | 4317 |
| HHE05 | High efficiency boilers | `hhe05_boilers.py` | `measHHE05_Boiler` | 4662 |
| IE01 | High efficiency building transformers | `ie01_transformers.py` | `measIE01_Trnsfrm` | 4715 |
| HS59 | Chilled/cooled beam | `hs59_chilled_beam.py` | `measHS59_ChlBeam` | 4751 |
| HV02 | Dedicated outside air system with heat recovery | `hv02_doas_recovery.py` | `measHV02_DOASrec` | 5877 |
| HS29 | Underfloor air distribution | `hs29_underfloor_air.py` | `measHS29_UFAD` | 6613 |
| HV06 | Hybrid/mixed mode ventilation | `hv06_mixed_mode.py` | `measHV06_MixVent` | 7172 |
| HS18 | Radiant heating and cooling with DOAS | `hs18_radiant_doas.py` | `measHS18_RadDOAS` | 7293 |
| HS57 | Variable refrigerant flow | `hs57_vrf.py` | `measHS57_VRF` | 7607 |

## Baseline modifications

| Code | New module in `baselines/` | Entry function | Line |
|---|---|---|---|
| orig | `original.py` | `baseOrig` | 7985 |
| FixDSOA | `outdoor_air.py` | `baseFixDSOA` | 8121 |
| AutoAll | `autosize.py` | `baseAutoAll` | 8278 |
| FixOPHCJntrVAV | `outpatient_vav.py` | `baseFixOPHCJntrVAV` | 8126 |
| FixAptHiCycle | `apartment_cycling.py` | `baseFixAptHiCycle` | 8140 |
| PrivOffc | `private_offices.py` | `basePrivOffc` | 8360 |
| RandOcc | `random_occupancy.py` | `baseRandOcc` | 8445 |
| Trnsfrmr | `transformer.py` | `baseTrnsfrmr` | 8541 |

## Other scripts and data

| 2015 file | Planned home |
|---|---|
| `epXML2CSV.py`, `epErrIncProc.py`, `extractMain.xtr` | `results.py` |
| `makeResultTables.py` | `reports.py` |
| `IL06-LED-IntLtg-Details-Measure.csv`, `Window_Avg_wEdits.idf` | `data/` |
| Building, city, measure and scenario lists in `allMeasures.py` (lines 110-330) | `data/` |

## Every function, by new home

- **`baselines/apartment_cycling.py`**: `baseFixAptHiCycle` (8140)
- **`baselines/autosize.py`**: `baseAutoAll` (8278), `addWaterHeaterSizing` (8340), `autosize_fieldname` (8352)
- **`baselines/original.py`**: `baseOrig` (7985), `addMeteringObjects` (8015), `removePreprocessorMessage` (8083), `addWindowLibraryToFile` (8087)
- **`baselines/outdoor_air.py`**: `baseFixDSOA` (8121), `fixDSOA` (8177), `setConvergenceTolerance` (8192)
- **`baselines/outpatient_vav.py`**: `baseFixOPHCJntrVAV` (8126)
- **`baselines/private_offices.py`**: `basePrivOffc` (8360), `addPrivateOfficeSchedule` (8366)
- **`baselines/random_occupancy.py`**: `baseRandOcc` (8445), `modPeopleSchedsToRandWithEMS` (8450)
- **`baselines/transformer.py`**: `baseTrnsfrmr` (8541), `adjustTransformerCapacity` (8591)
- **`hvac/`**: `findFanNear` (1838), `getClassTypeToCOPs` (2928), `convertToSimpleWaterHeaters` (4769), `createSwhUseEqToWtrHtMx` (4819), `getMultBySWHuse` (4860), `retainOperatingScheduleNames` (4871), `deleteHVAC` (4902), `addDOAS` (5009), `addHotWaterLoop` (5515), `addChilledWaterLoop` (5685), `fixZeroBranches` (5866), `fixRefrigRackAirInletNode` (5872), `findPlantLoopsUsingObjNames` (6808), `deleteEMSforHVAC` (7311), `getBranchNameUsingNode` (8162), `associateZoneWithSys` (8975)
- **`idf_tools.py`**: `appendMeasureToBuildingName` (711), `getOrigBuildingName` (734), `addReportingObjects` (8005), `changeToQuickSim` (8092), `changeToAnnualSim` (8111), `appendFieldValue` (8937), `prependFieldValue` (8949), `printFieldNames` (8963), `delObject` (8971), `containKeyword` (9020), `is_number` (9028), `returnCopyOfObj` (9035), `addAlways1` (9041), `addAlways0` (9056)
- **`measures/da02_daylighting.py`**: `measDA02_DayLite` (936), `changeExistingDaylitZonesStep2` (1101)
- **`measures/da05_fixture_control.py`**: `measDA05_DyLtFix` (1178), `measDA05_DyLtFix_ignorePre` (8633), `addLiteSchReport` (8697), `postDA05_DyLtFix_ignorePre` (8714), `deleteMapFile` (8732), `readMapFile` (8738), `processIllumData` (8789), `dayLightControl` (8815), `monthDayHourToJulian` (8827), `readExistingSchedule` (8861), `combineSchedules` (8903), `createScheduleFile` (8919)
- **`measures/dp01_light_shelves.py`**: `measDP01_LitShlf` (1337), `getGlobalGeometry` (1555), `pythagoreanDist` (1575)
- **`measures/ef01_fenestration.py`**: `measEF01_Fene` (1294)
- **`measures/eo04_roof_insulation.py`**: `measEO04_RfInsul` (1221), `matFromCons` (1271)
- **`measures/hc11_vav_optimization.py`**: `measHC11_VAVopt` (2263), `modSizSysFor62rep` (8210), `modifyOrAddCtrMechVentPoorEzHt` (8219), `addGenericDSZADHt08` (8264), `makeDSZADpoorHeat` (8270)
- **`measures/hce15_chillers.py`**: `measHCE15_Chlr` (4234)
- **`measures/hce16_dx_cooling.py`**: `measHCE16_DXcool` (2791), `changeToUnitarySystem` (2965), `makeHeatPumpIntoUnitarySystem` (2991), `makeHeatCoolIntoUnitarySystem` (3020), `findBranchWithNode` (3052), `findComponentOnBranch` (3061)
- **`measures/hde01_fans.py`**: `measHDE01_Fans` (1578), `adjFanEff` (1585), `fanEffAdjust` (1605)
- **`measures/hde12_water_air_coils.py`**: `measHDE12_WtrAir` (2281)
- **`measures/hdo03_occupancy_ahu.py`**: `measHDO03_OccAHU` (2376), `addThermoStatSetbackWhenEmpty` (2384), `getCountThStPtRefs` (2484), `modFanAndVAVWhenEmpty` (2508)
- **`measures/hdp05_duct_pressure.py`**: `measHDP05_DuctPrs` (1618)
- **`measures/hhe05_boilers.py`**: `measHHE05_Boiler` (4662), `adjBoilerEffCurv` (4670), `removeBoilerEMS` (4686)
- **`measures/hhe06_heat_pump.py`**: `measHHE06_HtPump` (3074), `fixSizeOfHpHeatByClimate` (3082), `addHeatPump` (3095), `addHpfromUnitHC` (3236), `addCoilSysHeatDXToBranch` (3325)
- **`measures/hs03_ground_source.py`**: `measHS03_GSHP` (3526), `associatePTACwithZone` (9005)
- **`measures/hs18_radiant_doas.py`**: `measHS18_RadDOAS` (7293), `modifySurfacesConsMat` (7408)
- **`measures/hs29_underfloor_air.py`**: `measHS29_UFAD` (6613), `zonesForUFAD` (6630), `doesContainTerms` (6640), `addRoomAirUFAD` (6646), `isZoneExterior` (6697), `adjZoneStat` (6709), `adjFanStatic` (6728), `adjChWtemp` (6784), `modifyLightHeatToReturn` (6831), `addModfiyPlenums` (6840), `shiftSurfaceZ` (6970), `changeTerminalUnits` (7004), `modifySupplyPath` (7091), `adjSATandEcono` (7128)
- **`measures/hs39_evap_cooling.py`**: `measHS39_EvapCl` (1639), `addIndEvap` (1648), `fixHeatDesSupAirTemp` (1757), `getValIfAlwaysSchedule` (1775), `findSetPointManagerNodes` (1783), `findControllerOutsideAir` (1799), `findOutdoorAirMixer` (1818), `findAirLoopHVAC` (1907), `addDirEvap` (1952)
- **`measures/hs52_heat_recovery_chiller.py`**: `measHS52_HtRecCh` (4317)
- **`measures/hs57_vrf.py`**: `measHS57_VRF` (7607), `associateZoneWithSysOrPTAC` (7621), `retainSpecObjNames` (7676), `addVariableRefrigerantFlow` (7781)
- **`measures/hs59_chilled_beam.py`**: `measHS59_ChlBeam` (4751), `addChillBeamAndBaseboard` (5410), `fixZoneSplitter` (5503)
- **`measures/hv02_doas_recovery.py`**: `measHV02_DOASrec` (5877), `fixStPtManSZrh` (5897), `fixSensHeatRatio` (5913), `fixZoneSizingSupplyTempForDOASrec` (5943), `removeDanglingMAUexhaustBranch` (5949), `fixDanglingPTACreturn` (5966), `fixDanglingEvapCoolSetPtMan` (5987), `removeOAfromSizingSystem` (6010), `removeAirLoopOA` (6016), `addOutAirUnitPerZone` (6223), `fixHospitalZoneSplitter` (6604)
- **`measures/hv06_mixed_mode.py`**: `measHV06_MixVent` (7172), `addWindStackObjects` (7181), `addAvailManHybridVentObjects` (7255)
- **`measures/hv09_energy_recovery.py`**: `measHV09_ERV` (2616), `addHXifNotPresent` (2624), `impEffHx` (2745), `getFanForBranch` (2757)
- **`measures/hv17_demand_ventilation.py`**: `measHV17_DCV` (1998), `addPeopleToUnoccCondZones` (2012), `adjustDSOAtoUsePeople` (2038), `addZoneAirContaminantBalance` (2127), `addSchedulesHV17` (2133), `addContaminantControllers` (2159), `adjustControllerOutdoorAir` (2169), `addGenericDSZADHt10` (2180), `modifyOrAddCtrMechVentHV17` (2186), `areaInZone` (2222), `peopleCountInZone` (2233)
- **`measures/ie01_transformers.py`**: `measIE01_Trnsfrm` (4715)
- **`measures/ie03_office_equipment.py`**: `measIE03_OffcEqp` (753)
- **`measures/il05_task_lighting.py`**: `measIL05_TskIllm` (857)
- **`measures/il06_led_lighting.py`**: `measIL06_IntLtg` (818), `getMultiplierIL06` (840), `readMultipliersIL06` (848)
- **`measures/xl01_ext_lighting.py`**: `measXL01_ExtLtg` (741)
- **`results.py`**: `getMaxPowerFromTabularXML` (8598), `getTextFromEPXML` (8621), `reportNewErrMsgs` (9123), `fixXMLfile` (9439)
- **`runner.py`**: `createSpecificMeasure` (626), `createSpecificBaseline` (7958), `makeXMLoutputFileName` (9424), `makeXMLCSVoutputfile` (9429), `makeERRfileName` (9434), `deleteExtraOutputFiles` (9461), `runSimulation` (9486), `runBldgCity` (9510), `runSuite` (9600)
- **`selection.py`**: `getWeighting` (9071), `selectOption` (9129)
