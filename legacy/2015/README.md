# Original 2015 scripts

The scripts and supporting files used for ASHRAE 1651-RP, unchanged. They are the
reference that the new code is checked against, so please don't edit them.

They need Python 2.7, eppy r0.464a or later (r0.46 has a bug that leaves branches out of
plant loops, eppy issue #21) and EnergyPlus 8.3, and contain folder paths for the
computers used at the time. They do not run on Python 3.

| File | Purpose |
|---|---|
| `allMeasures.py` | Creates the baseline and measure models, runs them and selects options |
| `epXML2CSV.py` | Extracts values from EnergyPlus XML reports into a CSV file |
| `epErrIncProc.py` | Compares EnergyPlus error files; used by `allMeasures.py` |
| `makeResultTables.py` | Builds the result tables |
| `extractMain.xtr` | List of values for `epXML2CSV.py` to extract |
| `IL06-LED-IntLtg-Details-Measure.csv` | Lighting power multipliers by zone for the LED measure |
| `Window_Avg_wEdits.idf` | Window constructions for the fenestration measure |
