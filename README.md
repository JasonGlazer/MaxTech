# MaxTech

An update of ASHRAE 1651-RP, *Development of Maximum Technically Achievable Energy
Targets for Commercial Buildings*. It applies the same 30 measures using a current
version of EnergyPlus, current prototype building models and restructured Python 3
code, and measures separately how much of the change in results comes from each.

**Status:** the original 2015 scripts are here, along with the structure for the new
code. No measures have been ported yet, so the new package does not do anything.

## Organization

| Folder or file | Contents |
|---|---|
| `legacy/2015/` | The original Python 2 scripts and supporting files, unchanged |
| `input_files/prototypes/` | PNNL prototype models by release, code edition and building, with a list of checksums |
| `src/maxtech/measures/` | One module per measure |
| `src/maxtech/baselines/` | One module per modification to the prototype models |
| `src/maxtech/hvac/` | HVAC functions shared between measures |
| `src/maxtech/data/` | Building values, zone tables, weights and cities |
| `src/maxtech/idf_tools.py` | General helpers for EnergyPlus objects |
| `src/maxtech/runner.py` | Parallel simulation runs |
| `src/maxtech/selection.py` | Choice of the option kept at each step |
| `src/maxtech/results.py` | Results database |
| `src/maxtech/reports.py` | Tables and charts |
| `tests/` | Automated checks |
| `tools/add_prototypes.py` | Copies prototype models into `input_files` and lists them |
| `docs/project-plan.md` | The project plan: approach, phases, decisions and risks |
| `docs/porting-map.md` | Where each original function will go |

Generated models, weather files and simulation outputs are not kept in this repository.
The prototype models take up about 1.2 GB of disk space.

## Setup

Requires Python 3.13 or later.

```powershell
py -3.13 -m venv .venv
.venv\Scripts\python -m pip install -e .
.venv\Scripts\python -m unittest discover tests
```

## License

BSD 2-Clause. See [LICENSE](LICENSE).
