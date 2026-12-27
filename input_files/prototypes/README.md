# Prototype building models

EnergyPlus input files for the 16 commercial prototype buildings, developed by Pacific
Northwest National Laboratory (PNNL) for the U.S. Department of Energy. They are the
starting point for every baseline and measure. **Don't edit them:** changes belong in the
code, in `src/maxtech/baselines`.

Layout: `<release>/STD<90.1 edition>/<building>/<original file name>`

| Release | 90.1 editions | EnergyPlus | Cities | Files | Source |
|---|---|---|---|---|---|
| `R1-2014` | 2013 | 8.3 | 17 | 272 | `BASE-orig` files from the 2015 Scenario 0 runs |
| R2 (by August 2019) | – | – | – | – | Not yet obtained |
| `R3-2020` | 2013, 2016, 2019 | 9.0 | 19 | 912 | PNNL downloads, files dated June 2020 |
| R4 (October 2023) | – | – | – | – | Not yet downloaded |

**The R1 files are not exactly as PNNL published them.** They were converted to
EnergyPlus 8.3 for 1651-RP, and the 2015 script then added output reports, meters and a
library of window constructions. The building description itself was not changed in
that step.

Both releases include Albuquerque, El Paso and Fairbanks. No other city is in both.

`manifest.csv` lists every file with its release, edition, building, city, EnergyPlus
version, size and SHA-256 checksum. City names there have no spaces or underscores, so
that they match between releases.

To add a release, add it to `RELEASES` in `tools/add_prototypes.py` and run that script.
Weather files and PNNL's own results are not included.
