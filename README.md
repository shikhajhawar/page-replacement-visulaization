# Virtual Memory and Page Replacement Simulator

Dark industrial Python GUI for an Operating Systems lab project. It simulates demand paging with FIFO, LRU, Optimal, and Second Chance page replacement.

## Run

```powershell
python main.py
```

Python 3 with `tkinter` and `matplotlib` is required.

## Structure

- `main.py` - small launcher only
- `vm_simulator/app.py` - Tkinter GUI controller and layout
- `vm_simulator/algorithms.py` - FIFO, LRU, Optimal, Second Chance logic
- `vm_simulator/engine.py` - algorithm runner and comparison flow
- `vm_simulator/charts.py` - matplotlib memory and comparison charts
- `vm_simulator/alert_popup.py` - industrial system alert modal
- `vm_simulator/validators.py` - input parsing and validation
- `vm_simulator/metrics.py` - hit/fault summary calculations
- `vm_simulator/theme.py` - dark industrial color system

## Features

- Manual or random reference string input
- Configurable frame count and page range validation
- FIFO, LRU, Optimal, and Second Chance / Clock algorithms
- Step-by-step frame allocation table
- Matplotlib memory frame visualizer
- Matplotlib comparison charts
- Fault and hit metrics with ratios
- FIFO Belady anomaly preset
- Industrial modal alert popup for invalid input and runtime failures
- JSON or CSV export
