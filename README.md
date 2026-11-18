# 📈 Tesla vs. GameStop: Do Share Prices Follow the Business?

A data-analysis project that extracts stock prices and quarterly revenue for **Tesla (TSLA)** and **GameStop (GME)**, cleans and aligns them, and tests a simple question: _how closely does each company's share price follow its revenue?_

It started as the IBM _Extracting and Visualizing Stock Data_ assignment (six extraction and plotting questions) and was extended into an end-to-end financial analysis featuring return/risk metrics, growth comparisons, a price-vs-revenue correlation test, and a January 2021 short-squeeze case study.

📊 **2 stocks (TSLA & GME)** · **11+ years compared** · **7 static charts** · **2 interactive dashboards**

![Growth of $100](figures/01_growth_of_100.png)

---

## 🎯 Why This Project?

I built this project to move beyond basic stock plotting and learn how data analysts evaluate whether market prices actually reflect underlying business fundamentals.

Working on this project helped me practice how to:

- 📥 Extract historical stock data via APIs (`yfinance`) and scrape financial tables from the web (`BeautifulSoup`)
- 🧹 Clean messy financial strings (`$`, `,`, blank rows) and standardize time-series dates
- 🔍 Audit datasets for coverage gaps and mismatched timelines
- 📐 Calculate core financial metrics like CAGR, annualized volatility, and maximum drawdown
- 📊 Build both publication-ready static charts and interactive Plotly dashboards
- 💡 Translate raw financial numbers into clear, data-backed stories

---

## ⚙️ Project Workflow

```text
Yahoo Finance API & Web Scraping (MacroTrends)
   ↓
Python + pandas + BeautifulSoup
   ↓
Data Cleaning & Validation
   ↓
Financial Metrics & Correlation Analysis
   ↓
Static Charts (matplotlib) & Dashboards (plotly)
   ↓
Insights & Case Study Findings
```

### 🛠️ Technologies

Python · pandas · NumPy · matplotlib · plotly · yfinance · requests · BeautifulSoup · Jupyter Notebook

---

## 📌 Key Results & Findings

| Metric _(window ends 14 Jun 2021)_              | Tesla (TSLA)            | GameStop (GME)                          |
| :---------------------------------------------- | :---------------------- | :-------------------------------------- |
| **Return since Tesla's IPO (29 Jun 2010)**      | **129×**                | 18.6×                                   |
| **$100 invested at Tesla's IPO became**         | **$12,928**             | $1,860                                  |
| **Compound annual growth (CAGR)**               | **55.8%**               | 30.6%                                   |
| **Annualized volatility**                       | 56.6%                   | **96.3%**                               |
| **Return per unit of risk (CAGR / volatility)** | **0.99**                | 0.32                                    |
| **Worst drawdown**                              | -60.6% _(Feb–Mar 2020)_ | **-93.2%** _(Nov 2013–Apr 2020)_        |
| **Quarterly revenue (first to last)**           | $27M to **$10.4B**      | $709M to $1.0B _(peak $3.7B, Jan 2011)_ |
| **Revenue CAGR**                                | **66.0%**               | 2.4%                                    |
| **Trailing-12-month revenue (YoY)**             | **+38%**                | **-26%**                                |
| **Price vs. revenue (log-log correlation)**     | **0.91**                | **0.33**                                |

_(Note: Over GameStop's full history starting Feb 2002, it returned 33.9× with a 20.0% CAGR and a -93.4% max drawdown.)_

### What the Data Says

- 🚀 **Tesla's stock followed its business:** Tesla's quarterly revenue grew roughly **380×** (from $27M to $10.4B), and its share price moved right alongside it—showing a strong log-log correlation of **0.91** across 44 quarters.
- 📉 **GameStop's price and revenue were largely independent:** With a correlation of just **0.33** across 62 quarters, GME's revenue had fallen **72% from its January 2011 peak** and was shrinking ~26% YoY, yet the stock still surged ~20× in January 2021.
- 💥 **The January 2021 short squeeze in numbers:** GME closed at **$4.31 on 4 Jan** and soared to **$86.88 on 27 Jan** (a **20.1×** jump in 16 trading days), including a **+135% single-day surge** on 27 Jan and a **-60% drop** on 2 Feb—losing 74% from its peak close within four trading days.
- ⚖️ **Same asset class, very different risk:** GameStop earned roughly a third of Tesla's return per unit of volatility over the same window and spent years in deep drawdown rather than weeks.
- 🎄 **Seasonality in structural decline:** For GameStop, the January (holiday) quarter is the highest-earning quarter in every fiscal year from 2005 to 2020, but every single holiday peak is lower than the one before it.

### 📊 Visual Insights

|           January 2021 Short Squeeze Zoom            |        Price vs. Quarterly Revenue Alignment         |
| :--------------------------------------------------: | :--------------------------------------------------: |
| ![GME Squeeze Zoom](figures/06_gme_squeeze_zoom.png) | ![Price vs Revenue](figures/07_price_vs_revenue.png) |

---

## 🔍 What I Did

| Step                     | Action              | Description                                                                                                                                                       |
| :----------------------- | :------------------ | :---------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **1. 📥 Extract Prices** | API Fetch           | Pulled daily share prices for TSLA and GME via `yfinance` (`Ticker.history(period="max")`).                                                                       |
| **2. 🕸️ Scrape Revenue** | Web Parsing         | Downloaded MacroTrends quarterly-revenue pages with `requests`, parsed HTML with `BeautifulSoup`, and located target tables by keyword (with an index fallback).  |
| **3. 🧹 Clean Data**     | Formatting          | Stripped `$` and `,` characters, dropped blank rows, cast revenue to `float` and dates to `datetime`, and sorted chronologically.                                 |
| **4. 🛡️ Validate**       | Quality Audit       | Audited missing values, duplicate dates, and date coverage—uncovering a **coverage mismatch** where GME revenue ends in April 2020 while prices run to June 2021. |
| **5. 📐 Analyze**        | Risk & Return       | Computed CAGR, annualized volatility, max drawdown, best/worst trading days, trailing-12-month revenue, YoY growth, and quarterly price-vs-revenue alignment.     |
| **6. 📊 Visualize**      | Charts & Dashboards | Generated 7 static figures (`matplotlib`) and 2 interactive range-slider dashboards (`plotly`), upgrading the original assignment's `make_graph` function.        |
| **7. 📦 Package**        | Reproducibility     | Refactored notebook code into a reusable Python module (`src/stock_analysis.py`), added a one-command CLI runner, and saved CSV snapshots.                        |

### ✨ Improvements Over the Original Assignment

- **Modular Codebase:** Extraction, cleaning, metrics, and plotting live in reusable functions (`src/stock_analysis.py`) rather than scattered notebook cells.
- **Consistent Date Filtering:** Replaced a hard-coded, malformed date cutoff (`'2021--06-14'`) with a clean named parameter applied consistently to _both_ prices and revenue.
- **Offline Reproducibility:** Added local CSV snapshots in `data/` so running the pipeline reproduces the exact numbers without shifting as live Yahoo Finance data updates.
- **Honest Log-Scale Charts:** Updated price charts to use a **log scale**, properly displaying Tesla's 129× growth instead of flattening everything prior to 2020.
- **Deeper Financial Analysis:** Expanded beyond two basic plots to include risk-adjusted returns, drawdown analysis, and event annotations (COVID-19 crash, 2013 surge, 2021 short squeeze).

---

## 🗄️ Data Sources

| File                         | Contents                                                    | Source                           |
| :--------------------------- | :---------------------------------------------------------- | :------------------------------- |
| `tesla_prices_snapshot.csv`  | TSLA daily close, 29 Jun 2010 to 14 Jun 2021 (`2,759 rows`) | Yahoo Finance via `yfinance`     |
| `gme_prices_snapshot.csv`    | GME daily close, 13 Feb 2002 to 14 Jun 2021 (`4,867 rows`)  | Yahoo Finance via `yfinance`     |
| `tesla_revenue_snapshot.csv` | Tesla quarterly revenue, Q2 2009 onward (`$M`)              | MacroTrends (course-hosted copy) |
| `gme_revenue_snapshot.csv`   | GameStop quarterly revenue, Jan 2005 to Apr 2020 (`$M`)     | MacroTrends (archived copy)      |

_(Note: Prices are **split-adjusted**—including Tesla's 5:1 and 3:1 splits and GameStop's 4:1 split—which is why Tesla's IPO-day close displays as $1.59 rather than its original $23.89 trading price. Snapshots store daily **close** prices only.)_

---

## 📂 Project Structure

```text
├── README.md
├── requirements.txt
├── run_analysis.py                          # One command: metrics + all figures + dashboards
├── src/
│   └── stock_analysis.py                    # Load, clean, analyze, and plot functions
├── notebooks/
│   └── Tesla_vs_GameStop_Analysis.ipynb     # Narrative walkthrough with outputs and insights
├── data/                                    # CSV snapshots (daily close & quarterly revenue in $M)
├── figures/                                 # 7 PNG charts used in this README and notebook
├── interactive/                             # Interactive Plotly HTML dashboards (open in browser)
├── results/                                 # Exported metrics as CSV (performance, correlation, etc.)
└── original/
    └── Final_Assignment_original.ipynb      # Starting assignment notebook, untouched
```

---

## 🚀 How to Run

1. **Install dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

2. **Run the analysis pipeline:**

   ```bash
   # Reproducible mode: uses saved snapshots in data/
   python run_analysis.py

   # Live mode: re-downloads from Yahoo Finance & re-scrapes revenue (requires internet)
   python run_analysis.py --live
   ```

   _(Outputs are saved automatically to `figures/`, `interactive/`, and `results/`.)_

3. **Explore the Jupyter Notebook:**
   ```bash
   jupyter notebook notebooks/Tesla_vs_GameStop_Analysis.ipynb
   ```
   _(Set `LIVE = True` in the first code cell if you want to pull live market data inside the notebook.)_

---

## ⚠️ Limitations & Next Steps

### Limitations

- **Revenue Only:** Excludes earnings, profit margins, cash flow, share counts, and valuation ratios (P/S, P/E)—measuring _co-movement_ rather than fair valuation.
- **Coverage Mismatch:** GameStop's archived revenue data ends in April 2020, meaning the January 2021 squeeze is evaluated against pre-2021 fundamentals.
- **Descriptive Correlation:** Quarterly averages of trending series correlate partly because both trend over time; correlation does not imply causation.
- **Window Cutoff:** Analysis ends in June 2021 to match the original assignment scope; later market events and stock splits are outside this window.

### Next Steps

- 💹 Incorporate share-count data to analyze market capitalization and Price-to-Sales (P/S) ratios over time.
- 📊 Benchmark TSLA and GME performance against the **S&P 500** and sector ETFs.
- 📉 Add trading volume and short-interest metrics to analyze the January 2021 squeeze mechanics directly.
- 🔄 Connect a maintained financial API to extend revenue tracking to the present day.

---

## 💡 Main Takeaway

This project demonstrates how **Python, web scraping, financial metrics, and data visualization** can test real-world market narratives against hard numbers. While Tesla's long-term rally closely tracked explosive revenue growth, GameStop's 2021 surge highlighted how market momentum and short-squeeze dynamics can temporarily detach a stock's price from shrinking business fundamentals.

---

## 🙌 Credits

Based on the IBM Skills Network assignment _Extracting and Visualizing Stock Data_ (using Yahoo Finance and course-hosted MacroTrends revenue pages).

---

## 👋 Connect With Me

[![LinkedIn](https://img.shields.io/badge/LinkedIn-blue?style=for-the-badge&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/kashaf-malik-738689304)
[![GitHub](https://img.shields.io/badge/GitHub-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/Kash-cyber)
[![Email](https://img.shields.io/badge/Email-D14836?style=for-the-badge&logo=gmail&logoColor=white)](mailto:kashafqaiser1707@gmail.com)
