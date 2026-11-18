# Tesla vs. GameStop: Do Share Prices Follow the Business?

A data-analysis project that extracts stock prices and quarterly revenue for **Tesla (TSLA)** and **GameStop (GME)**, cleans and aligns them, and tests a simple question: *how closely does each company's share price follow its revenue?*

It started as the IBM *Extracting and Visualizing Stock Data* assignment (six extraction + plotting questions) and was extended into an end-to-end analysis with return/risk metrics, growth analysis, a price-vs-revenue test and a short-squeeze case study.

![Growth of $100](figures/01_growth_of_100.png)

---

## Key results

| Metric (window ends 14 Jun 2021) | Tesla | GameStop |
|---|---|---|
| Return since Tesla's IPO (29 Jun 2010) | **129x** | 18.6x |
| $100 invested at Tesla's IPO became | **$12,928** | $1,860 |
| Compound annual growth (CAGR) | 55.8% | 30.6% |
| Annualised volatility | 56.6% | 96.3% |
| Return per unit of risk (CAGR / volatility) | **0.99** | 0.32 |
| Worst drawdown | -60.6% (Feb to Mar 2020) | **-93.2%** (Nov 2013 to Apr 2020) |
| Quarterly revenue, first to last | $27M to $10.4B | $709M to $1.0B (peak $3.7B, Jan 2011) |
| Revenue CAGR | 66% | 2.4% |
| Trailing-12-month revenue, YoY | **+38%** | **-26%** |
| Price vs revenue (log-log correlation) | **0.91** | **0.33** |

*GameStop's full history (Feb 2002 start): 33.9x, 20.0% CAGR, -93.4% max drawdown.*

### What the data says

1. **Tesla's stock followed its business.** Revenue grew ~380x (from $27M to $10.4B per quarter) and the price moved with it: average quarterly share price and revenue have a log-log correlation of **0.91** across 44 quarters.
2. **GameStop's price and revenue were largely independent** (correlation **0.33** across 62 quarters). Revenue had fallen **72% from its January 2011 peak** and was shrinking ~26% a year, yet the stock rose roughly 20x in January 2021.
3. **The January 2021 squeeze in numbers:** GME closed at **$4.31 on 4 Jan** and **$86.88 on 27 Jan** (20.1x in 16 trading days), with a **+135% single-day jump** on 27 Jan and a **-60% day** on 2 Feb. It lost 74% from that peak close within four trading days.
4. **Same asset class, very different risk.** GameStop earned about a third of Tesla's return per unit of volatility over the same window, and spent years in drawdown rather than weeks.
5. **GameStop is a seasonal business in structural decline.** The January (holiday) quarter is the largest in every fiscal year from 2005 to 2020, but each peak is lower than the last.

<p align="center">
  <img src="figures/06_gme_squeeze_zoom.png" width="48%">
  <img src="figures/07_price_vs_revenue.png" width="48%">
</p>

---

## What I did

| Step | Description |
|---|---|
| **1. Extract prices** | Daily share prices for TSLA and GME with `yfinance` (`Ticker.history(period="max")`). |
| **2. Scrape revenue** | Downloaded the MacroTrends quarterly-revenue pages with `requests`, parsed the HTML with `BeautifulSoup`, and located the right table by keyword (with an index fallback). |
| **3. Clean** | Removed `$` and `,`, dropped blank rows, converted revenue to `float` and dates to `datetime`, sorted chronologically. |
| **4. Validate** | Audited missing values, duplicate dates, ordering and coverage. This surfaced a **coverage mismatch**: GameStop revenue ends April 2020 while prices run to June 2021 (see Limitations). |
| **5. Analyse** | CAGR, annualised volatility, max drawdown, best/worst days, calendar-year returns, trailing-12-month revenue, YoY growth, and price-vs-revenue alignment on quarterly averages. |
| **6. Visualise** | 7 static figures (matplotlib) plus 2 interactive dashboards with range slider (plotly), an upgraded version of the assignment's `make_graph`. |
| **7. Package** | Refactored notebook code into a reusable module, added a one-command runner, CSV snapshots for reproducibility, and a documented notebook. |

### Improvements over the original assignment

- Extraction, cleaning, metrics and plotting are **reusable functions** (`src/stock_analysis.py`) rather than notebook cells.
- The hard-coded, malformed date cutoff (`'2021--06-14'`) became a **named parameter** and is now applied consistently to prices *and* revenue.
- Added **CSV snapshots**, since Yahoo data keeps updating and re-running live would change every number above.
- Price charts use a **log scale**, which is the honest way to show a 129x move; the original linear chart hides everything before 2020.
- Added **analysis**, not just plots: the original stopped at drawing two graphs.
- Fixed title typos and added event annotations (Covid crash, 2013 jump, short squeeze).

---

## Project structure

```
.
├── README.md
├── requirements.txt
├── run_analysis.py                 # one command: metrics + all figures + dashboards
├── src/
│   └── stock_analysis.py           # load / clean / analyse / plot functions
├── notebooks/
│   └── Tesla_vs_GameStop_Analysis.ipynb   # narrative walkthrough with outputs and insights
├── data/                           # CSV snapshots (daily close; quarterly revenue in $M)
├── figures/                        # 7 PNG charts used in this README and the notebook
├── interactive/                    # plotly HTML dashboards (open in a browser)
├── results/                        # metrics as CSV (performance, revenue, correlation, annual returns)
└── original/
    └── Final_Assignment_original.ipynb    # the starting assignment, untouched
```

## How to run

```bash
pip install -r requirements.txt

python run_analysis.py            # reproducible: uses the snapshots in data/
python run_analysis.py --live     # re-download from Yahoo Finance + re-scrape revenue (needs internet)

jupyter notebook notebooks/Tesla_vs_GameStop_Analysis.ipynb
```

Outputs land in `figures/`, `interactive/` and `results/`. In the notebook, set `LIVE = True` in the first code cell to use live data; the quoted numbers in the text refer to the snapshots, so they will not update automatically.

## Data

| File | Contents | Source |
|---|---|---|
| `tesla_prices_snapshot.csv` | TSLA daily close, 29 Jun 2010 to 14 Jun 2021 (2,759 rows) | Yahoo Finance via `yfinance` |
| `gme_prices_snapshot.csv` | GME daily close, 13 Feb 2002 to 14 Jun 2021 (4,867 rows) | Yahoo Finance via `yfinance` |
| `tesla_revenue_snapshot.csv` | Tesla quarterly revenue, Q2 2009 onward ($M) | MacroTrends (course-hosted copy) |
| `gme_revenue_snapshot.csv` | GameStop quarterly revenue, Jan 2005 to Apr 2020 ($M) | MacroTrends (course-hosted archived copy) |

Prices are **split-adjusted** (Tesla 5:1 and 3:1, GameStop 4:1 in 2022 among earlier splits), which is why Tesla's IPO-day close shows as $1.59 rather than the $23.89 originally traded. The snapshots store daily **close** only; open/high/low/volume from the original download are not included.

## Limitations

- **Revenue only.** No earnings, margins, cash flow, share count or valuation ratios (P/S, P/E), so this shows *co-movement*, not whether either stock was fairly valued.
- **Coverage mismatch.** GameStop revenue ends April 2020 (archived page), so the 2021 squeeze is compared against older fundamentals. The real disconnect in 2021 may be larger or smaller than the 0.33 correlation suggests.
- **Correlation is descriptive.** Quarterly averages of trending series correlate partly because both trend; it is not evidence of causation.
- **Partial years.** 2010 and 2021 calendar returns cover part of the year only.
- **Window ends June 2021**, matching the assignment. Later events (e.g. Tesla's 2021-22 revenue, the 2022 splits' effect on raw prices, GME's later history) are outside this analysis.

## Next steps

- Add market cap and price-to-sales over time (needs share-count data).
- Benchmark against the S&P 500 and sector ETFs.
- Add volume and short-interest data to study the squeeze directly.
- Extend revenue to the present with a maintained data source.

## Tech stack

Python · pandas · NumPy · matplotlib · plotly · requests · BeautifulSoup · yfinance · Jupyter

## Credits

Based on the IBM Skills Network assignment *Extracting and Visualizing Stock Data* (course-hosted MacroTrends revenue pages).
