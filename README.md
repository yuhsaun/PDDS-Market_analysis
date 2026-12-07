# PDDS-Market_analysis

Team 8 | Sales and Market Basket Analysis dashboard (UK supermarket, 2025)

## Team
- Tina: revenue by product each month, DB ,combined dashboard `app.py` version1,
- Ning: customers by total-spend range
- Amelia: product pairs bought together (heatmap), combined dashboard `app.py` version2

## Repo structure
- `data/` the SQLite database (`supermarket_2025.db`) and its description
- `prototypes/` each member's chart code (data file + `_dash` figure file)
- `requirements.txt` Python packages the dashboard needs
- `app.py` the combined dashboard

## Run the dashboard
Run these from the project folder:
```
pip3 install -r requirements.txt
python3 app.py
```
Then open http://127.0.0.1:8050 in a browser.

## How we work
1. Don't edit the `main` branch directly.
2. Create your own branch for each piece of work, e.g. `tina-revenue-chart`.
3. Commit your changes with a short message, e.g. "add revenue chart".
4. Open a Pull Request (PR) to merge your branch into `main`.
5. A teammate reviews the PR, then clicks "Merge pull request".
6. Before starting new work, pull the latest `main`.
