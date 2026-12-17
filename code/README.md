# Code

| File | Purpose |
|---|---|
| `make_combo.sh` | build `defense/combo.py` (composite defense) from BackdoorBench's `ft.py` |
| `export_tables.py` | rebuild `results/*.csv` from raw `record/` run directories |
| `make_figures.py` | regenerate the 6 figures (English labels, 300 DPI) |

All scripts assume they are run with the BackdoorBench repository as the working directory
(except `make_figures.py`, which only needs the run CSVs).
