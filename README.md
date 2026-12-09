# Marketing Budget Simulator

**Project status: superseded by [MMM-project-demo](https://github.com/shijie-lu/MMM-project-demo).** This repository preserves the original simulator and its setup instructions for historical reference.

The prototype explored a merchant decision: how to compare two channel allocations at the same total budget. It used fixed mock returns to make the comparison easy to inspect. The successor was an independent product exercise that carried this interaction into a workflow for data readiness, channel analysis, and budget planning. The initial scope favored a transparent comparison with uncertainty and warnings for weak evidence. A good fit on historical data alone cannot establish causal lift.

Explore a monthly ecommerce media plan with a local Streamlit dashboard. Adjust the budget and channel shares to see simulated revenue, blended return on ad spend (ROAS), and two interactive Plotly charts. The app uses fixed mock data and bundled visual assets. No credentials, database, or external API are required.

## Run a fresh checkout

Use CPython 3.13 (tested with 3.13.1). Run commands from the project root so Streamlit loads the project theme and local server settings. Installing the pinned packages requires access to a Python package index or a compatible wheel cache.

**macOS or Linux**

```sh
python3.13 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py
```

**Windows PowerShell**

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open [the local dashboard](http://127.0.0.1:8501). If that port is busy, use the address printed by Streamlit. Press Ctrl+C to stop the server.

## Model and controls

The sidebar budget runs from $0 to $100,000 in $100 steps. Reset scenario restores the $10,000 budget and the default allocation below.

| Channel | Default allocation | Mock ROAS | Default simulated revenue |
| --- | ---: | ---: | ---: |
| Facebook | 35% | 3.2× | $11,200 |
| Google | 45% | 4.1× | $18,450 |
| TikTok | 20% | 2.4× | $4,800 |

Changing a channel share redistributes the remainder in proportion to the other two shares, rounded to whole percentages totaling 100%. If both started at zero, they split the remainder as evenly as possible.

Channel revenue equals allocated spend multiplied by mock ROAS. Blended ROAS equals total simulated revenue divided by total spend. The default mix produces **$34,450** in revenue and **3.445×** blended ROAS before display rounding. At zero spend, revenue is $0 and blended ROAS displays N/A.

Turn on **Compare allocations** in the sidebar to start a proposal from the current allocation. Edit either mix independently at the same monthly budget. The comparison shows current and proposed revenue, blended ROAS, and channel spend, with signed changes from current to proposed. **Copy current allocation** restarts the proposal from the current mix. Hiding the comparison keeps the proposal for this session. **Reset scenario** restores both allocations and the budget to their defaults.

## Verify the installation

```sh
.venv/bin/python -m pip check
.venv/bin/python -m unittest discover -v
```

On Windows, substitute `.\.venv\Scripts\python.exe` for `.venv/bin/python`. The suite checks allocation invariants, proportional rounding, invalid inputs, zero spend, and weighted returns across every whole-percentage mix. A Streamlit interaction test exercises the controls, summary, chart data, and reset.

## Project layout

- `simulator.py` contains the pure calculation and allocation functions.
- `app.py` manages per-session widget state and renders the dashboard.
- `dashboard.css`, `.streamlit/config.toml`, and `assets/` supply styling, local server settings, and the bundled logo.
- `requirements.txt` pins dependency versions. Run the full suite in a fresh environment when changing them.
- `tests/` contains standard-library unittest cases and the Streamlit dashboard test.
