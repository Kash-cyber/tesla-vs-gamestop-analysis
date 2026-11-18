"""
stock_analysis.py
=================
Reusable functions for the Tesla vs. GameStop price-and-revenue study.

Pipeline
--------
1. load      -> prices (yfinance or CSV snapshot) + quarterly revenue (web scrape or CSV snapshot)
2. clean     -> numeric revenue, sorted datetime index
3. analyse   -> performance / risk metrics, revenue growth, price-vs-revenue alignment
4. visualise -> static PNGs (matplotlib) and interactive dashboards (plotly)

All revenue figures are in US$ millions; prices are split-adjusted closing prices.
"""
from __future__ import annotations

from io import StringIO
from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"

TESLA_REVENUE_URL = (
    "https://cf-courses-data.s3.us.cloud-object-storage.appdomain.cloud/"
    "IBMDeveloperSkillsNetwork-PY0220EN-SkillsNetwork/labs/project/revenue.htm"
)
GME_REVENUE_URL = (
    "https://cf-courses-data.s3.us.cloud-object-storage.appdomain.cloud/"
    "IBMDeveloperSkillsNetwork-PY0220EN-SkillsNetwork/labs/project/stock.html"
)

# The original assignment plotted prices only up to this date. Kept as a
# parameter (the original hard-coded a malformed string, '2021--06-14').
DEFAULT_CUTOFF = "2021-06-14"

COLORS = {"Tesla": "#cc0000", "GameStop": "#1f4e9c", "grid": "#e6e6e6", "text": "#222222"}


# --------------------------------------------------------------------------- #
# 1. LOAD
# --------------------------------------------------------------------------- #
def fetch_prices_live(ticker: str) -> pd.Series:
    """Download the full daily close history from Yahoo Finance (needs internet)."""
    import yfinance as yf

    hist = yf.Ticker(ticker).history(period="max").reset_index()
    s = pd.Series(hist["Close"].values, index=pd.to_datetime(hist["Date"]).dt.tz_localize(None).dt.normalize())
    s.index.name = "Date"
    return s.rename("Close").sort_index()


def scrape_quarterly_revenue(url: str, keyword: str = "Quarterly Revenue", fallback_index: int = 1) -> pd.Series:
    """
    Scrape a MacroTrends-style quarterly-revenue table into a clean float Series ($M).

    Strategy: look for the <table> whose text contains `keyword`; if none does,
    fall back to the table at `fallback_index` (what the course material suggests).
    """
    import requests
    from bs4 import BeautifulSoup

    html = requests.get(url, timeout=30).text
    soup = BeautifulSoup(html, "html.parser")
    tables = soup.find_all("table")
    table = next((t for t in tables if keyword in t.get_text()), None)
    if table is None:
        table = tables[fallback_index]

    frame = pd.read_html(StringIO(str(table)))[0]
    frame = frame.iloc[:, :2]
    frame.columns = ["Date", "Revenue"]
    return clean_revenue(frame)


def clean_revenue(frame: pd.DataFrame) -> pd.Series:
    """Strip '$' and ',', drop empty rows, convert types, sort chronologically."""
    out = frame.copy()
    out["Revenue"] = (
        out["Revenue"].astype(str).str.replace(r"[\$,]", "", regex=True).str.strip().replace({"": np.nan, "nan": np.nan})
    )
    out = out.dropna(subset=["Revenue"])
    out["Revenue"] = out["Revenue"].astype(float)
    out["Date"] = pd.to_datetime(out["Date"])
    return out.set_index("Date")["Revenue"].sort_index()


def load_snapshot(name: str) -> pd.Series:
    """Load a CSV snapshot (`tesla_prices`, `tesla_revenue`, `gme_prices`, `gme_revenue`)."""
    df = pd.read_csv(DATA_DIR / f"{name}_snapshot.csv", parse_dates=["Date"]).set_index("Date")
    return df.iloc[:, 0].sort_index().rename(df.columns[0])


def load_company(name: str, live: bool = False, cutoff: str | None = DEFAULT_CUTOFF) -> dict:
    """
    Return {'prices': Series, 'revenue': Series} for 'Tesla' or 'GameStop'.
    live=False -> reproducible CSV snapshots shipped with the project.
    live=True  -> yfinance + web scraping (numbers will differ as Yahoo data moves on).
    """
    cfg = {
        "Tesla": ("TSLA", TESLA_REVENUE_URL, "tesla"),
        "GameStop": ("GME", GME_REVENUE_URL, "gme"),
    }[name]
    ticker, url, key = cfg
    if live:
        prices, revenue = fetch_prices_live(ticker), scrape_quarterly_revenue(url)
    else:
        prices, revenue = load_snapshot(f"{key}_prices"), load_snapshot(f"{key}_revenue")
    if cutoff:  # one analysis window for both series (the original notebook also capped revenue)
        prices, revenue = prices[:cutoff], revenue[:cutoff]
    return {"prices": prices, "revenue": revenue}


# --------------------------------------------------------------------------- #
# 2. ANALYSE
# --------------------------------------------------------------------------- #
def drawdown(prices: pd.Series) -> pd.Series:
    """Percentage decline from the running all-time high."""
    return prices / prices.cummax() - 1


def performance_summary(prices: pd.Series) -> dict:
    """Return / risk metrics from a daily close series."""
    rets = prices.pct_change().dropna()
    years = (prices.index[-1] - prices.index[0]).days / 365.25
    dd = drawdown(prices)
    trough = dd.idxmin()
    peak_before = prices[:trough].idxmax()
    return {
        "first_date": prices.index[0].date(),
        "last_date": prices.index[-1].date(),
        "start_price": prices.iloc[0],
        "end_price": prices.iloc[-1],
        "total_return_x": prices.iloc[-1] / prices.iloc[0],
        "cagr": (prices.iloc[-1] / prices.iloc[0]) ** (1 / years) - 1,
        "annualised_volatility": rets.std() * np.sqrt(252),
        "sharpe_like (CAGR/vol)": ((prices.iloc[-1] / prices.iloc[0]) ** (1 / years) - 1) / (rets.std() * np.sqrt(252)),
        "max_drawdown": dd.min(),
        "drawdown_peak_date": peak_before.date(),
        "drawdown_trough_date": trough.date(),
        "all_time_high": prices.max(),
        "all_time_high_date": prices.idxmax().date(),
        "best_day": rets.idxmax().date(),
        "best_day_return": rets.max(),
        "worst_day": rets.idxmin().date(),
        "worst_day_return": rets.min(),
        "pct_days_up": (rets > 0).mean(),
    }


def annual_returns(prices: pd.Series) -> pd.Series:
    """Calendar-year returns (first/last years are partial)."""
    year_end = prices.resample("YE").last()
    first = pd.concat([pd.Series([prices.iloc[0]], index=[year_end.index[0] - pd.offsets.YearEnd(1)]), year_end])
    return first.pct_change().dropna().rename("annual_return").pipe(lambda s: s.set_axis(s.index.year))


def revenue_summary(revenue: pd.Series) -> dict:
    """Growth / scale metrics for a quarterly revenue series."""
    ttm = revenue.rolling(4).sum()
    yoy = revenue.pct_change(4)
    years = (revenue.index[-1] - revenue.index[0]).days / 365.25
    return {
        "first_quarter": revenue.index[0].date(),
        "last_quarter": revenue.index[-1].date(),
        "first_revenue_$M": revenue.iloc[0],
        "last_revenue_$M": revenue.iloc[-1],
        "peak_quarter": revenue.idxmax().date(),
        "peak_revenue_$M": revenue.max(),
        "revenue_cagr": (revenue.iloc[-1] / revenue.iloc[0]) ** (1 / years) - 1,
        "ttm_revenue_$M": ttm.iloc[-1],
        "ttm_yoy_growth": ttm.iloc[-1] / ttm.iloc[-5] - 1,
        "latest_quarter_yoy": yoy.iloc[-1],
        "change_vs_peak": revenue.iloc[-1] / revenue.max() - 1,
    }


def price_revenue_alignment(prices: pd.Series, revenue: pd.Series) -> pd.DataFrame:
    """Average share price in each fiscal quarter next to that quarter's revenue."""
    rev = revenue.copy()
    rev.index = rev.index + pd.offsets.QuarterEnd(0)  # snap fiscal quarter-ends to calendar quarter-ends
    quarterly_price = prices.resample("QE").mean()
    joined = pd.concat([quarterly_price.rename("avg_price"), rev.rename("revenue")], axis=1, sort=True).dropna()
    return joined[joined["revenue"] > 0]


def price_revenue_correlation(aligned: pd.DataFrame) -> float:
    """Correlation of log(price) and log(revenue): robust to exponential growth."""
    return float(np.corrcoef(np.log(aligned["avg_price"]), np.log(aligned["revenue"]))[0, 1])


def event_window(prices: pd.Series, start: str, end: str) -> pd.Series:
    return prices[start:end]


# --------------------------------------------------------------------------- #
# 3. VISUALISE  (static PNGs)
# --------------------------------------------------------------------------- #
def _style(ax, title=None, ylabel=None, xlabel=None):
    ax.grid(True, color=COLORS["grid"], lw=0.8)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    if title:
        ax.set_title(title, loc="left", fontsize=12, fontweight="bold", color=COLORS["text"])
    if ylabel:
        ax.set_ylabel(ylabel)
    if xlabel:
        ax.set_xlabel(xlabel)


def _save(fig, path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=160, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path


def plot_company_dashboard(name, prices, revenue, annotations=None, path=None):
    """Price (log scale) on top, quarterly revenue underneath - the improved `make_graph`."""
    color = COLORS[name]
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(11, 8), sharex=False, gridspec_kw={"height_ratios": [3, 2]})
    a1.plot(prices.index, prices.values, color=color, lw=1.3)
    a1.set_yscale("log")
    _style(a1, f"{name}: share price (split-adjusted, log scale)", "Price (US$)")
    for date, text, xytext in annotations or []:
        d = pd.Timestamp(date)
        y = prices.asof(d)
        a1.annotate(
            text, xy=(d, y), xytext=xytext, textcoords="offset points", fontsize=9,
            arrowprops=dict(arrowstyle="->", color="#555"), bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="#bbb"),
        )
    a2.bar(revenue.index, revenue.values, width=70, color=color, alpha=0.85)
    _style(a2, f"{name}: quarterly revenue", "Revenue (US$ millions)", "Date")
    a2.xaxis.set_major_locator(mdates.YearLocator(2))
    a2.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    lo, hi = min(prices.index[0], revenue.index[0]), max(prices.index[-1], revenue.index[-1])
    a1.set_xlim(lo, hi), a2.set_xlim(lo, hi)  # same time axis on both panels
    fig.tight_layout()
    return _save(fig, path) if path else fig


def plot_rebased_comparison(tesla, gme, base_date, path=None):
    """Growth of $100 invested on `base_date`, both stocks, log scale."""
    t, g = tesla[base_date:], gme[base_date:]
    fig, ax = plt.subplots(figsize=(11, 5.5))
    ax.plot(t.index, 100 * t / t.iloc[0], color=COLORS["Tesla"], lw=1.5, label="Tesla (TSLA)")
    ax.plot(g.index, 100 * g / g.iloc[0], color=COLORS["GameStop"], lw=1.5, label="GameStop (GME)")
    ax.set_yscale("log")
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"${v:,.0f}"))
    _style(ax, f"Growth of $100 invested on {pd.Timestamp(base_date).date()} (log scale)", "Portfolio value")
    ax.legend(frameon=False)
    ax.annotate(f"TSLA: ${100 * t.iloc[-1] / t.iloc[0]:,.0f}", (t.index[-1], 100 * t.iloc[-1] / t.iloc[0]),
                xytext=(-80, 18), textcoords="offset points", color=COLORS["Tesla"], fontweight="bold")
    ax.annotate(f"GME: ${100 * g.iloc[-1] / g.iloc[0]:,.0f}", (g.index[-1], 100 * g.iloc[-1] / g.iloc[0]),
                xytext=(-95, 22), textcoords="offset points", color=COLORS["GameStop"], fontweight="bold")
    fig.tight_layout()
    return _save(fig, path) if path else fig


def plot_drawdowns(tesla, gme, base_date, path=None):
    fig, ax = plt.subplots(figsize=(11, 4.8))
    for name, s in (("Tesla", tesla[base_date:]), ("GameStop", gme[base_date:])):
        dd = drawdown(s) * 100
        ax.fill_between(dd.index, dd.values, 0, color=COLORS[name], alpha=0.35, label=name)
        ax.plot(dd.index, dd.values, color=COLORS[name], lw=0.8)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0f}%"))
    _style(ax, "Drawdown from previous peak", "Decline from all-time high")
    ax.legend(frameon=False, loc="lower left")
    fig.tight_layout()
    return _save(fig, path) if path else fig


def plot_revenue_growth(tesla_rev, gme_rev, path=None):
    """Left: TTM revenue indexed. Right: YoY growth of quarterly revenue."""
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 4.8))
    for name, rev in (("Tesla", tesla_rev), ("GameStop", gme_rev)):
        ttm = rev.rolling(4).sum().dropna()
        a1.plot(ttm.index, ttm.values / 1000, color=COLORS[name], lw=2, label=name)
        yoy = (rev.pct_change(4) * 100).dropna()
        a2.plot(yoy.index, yoy.values, color=COLORS[name], lw=1.6, label=name)
    a2.axhline(0, color="#444", lw=0.8)
    a2.set_ylim(-60, 220)  # Tesla's 2012-13 growth off a tiny base (>1,500%) would flatten everything else
    a2.text(0.99, 0.97, "y-axis capped at 220%\n(Tesla 2013 spike off a tiny base)", transform=a2.transAxes,
            ha="right", va="top", fontsize=8, color="#666")
    _style(a1, "Trailing-12-month revenue", "US$ billions")
    _style(a2, "Quarterly revenue, year-over-year growth", "YoY change (%)")
    a1.legend(frameon=False)
    fig.tight_layout()
    return _save(fig, path) if path else fig


def plot_squeeze_zoom(gme, start="2021-01-04", end="2021-02-26", path=None):
    s = gme[start:end]
    fig, ax = plt.subplots(figsize=(11, 4.8))
    ax.plot(s.index, s.values, color=COLORS["GameStop"], lw=2, marker="o", ms=4)
    peak = s.idxmax()
    ax.annotate(f"Peak close ${s.max():,.2f}\n{peak.date()}", (peak, s.max()), xytext=(-150, -10),
                textcoords="offset points", arrowprops=dict(arrowstyle="->"), fontsize=10,
                bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#bbb"))
    ax.annotate(f"Start of window ${s.iloc[0]:,.2f}", (s.index[0], s.iloc[0]), xytext=(15, 40),
                textcoords="offset points", arrowprops=dict(arrowstyle="->"), fontsize=10)
    _style(ax, "The January 2021 short squeeze (daily close)", "Price (US$, split-adjusted)")
    fig.tight_layout()
    return _save(fig, path) if path else fig


def plot_price_vs_revenue(aligned_t, aligned_g, path=None):
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    for ax, (name, al) in zip(axes, (("Tesla", aligned_t), ("GameStop", aligned_g))):
        x, y = np.log10(al["revenue"]), np.log10(al["avg_price"])
        ax.scatter(al["revenue"], al["avg_price"], color=COLORS[name], alpha=0.75, s=36)
        m, b = np.polyfit(x, y, 1)
        xs = np.linspace(x.min(), x.max(), 50)
        ax.plot(10**xs, 10 ** (m * xs + b), color="#333", lw=1.2, ls="--")
        r = price_revenue_correlation(al)
        ax.set_xscale("log"), ax.set_yscale("log")
        _style(ax, f"{name}: price vs revenue  (log-log r = {r:.2f})", "Avg quarterly share price (US$)", "Quarterly revenue (US$ millions)")
    fig.tight_layout()
    return _save(fig, path) if path else fig


# --------------------------------------------------------------------------- #
# 4. VISUALISE  (interactive plotly - modern version of the original `make_graph`)
# --------------------------------------------------------------------------- #
def interactive_dashboard(name, prices, revenue, path=None):
    import plotly.graph_objects as go
    from plotly.subplots import make_subplots

    color = COLORS[name]
    fig = make_subplots(rows=2, cols=1, shared_xaxes=False, vertical_spacing=0.18,
                        subplot_titles=("Historical share price (log scale)", "Quarterly revenue"))
    fig.add_trace(go.Scatter(x=prices.index, y=prices.values, name="Close", line=dict(color=color, width=1.6),
                             hovertemplate="%{x|%d %b %Y}<br>$%{y:,.2f}<extra></extra>"), row=1, col=1)
    fig.add_trace(go.Bar(x=revenue.index, y=revenue.values, name="Revenue", marker_color=color,
                         hovertemplate="%{x|%b %Y}<br>$%{y:,.0f}M<extra></extra>"), row=2, col=1)
    fig.update_yaxes(type="log", title_text="Price (US$)", row=1, col=1)
    fig.update_yaxes(title_text="Revenue (US$ millions)", row=2, col=1)
    fig.update_xaxes(rangeslider_visible=True, row=1, col=1)
    fig.update_layout(title=f"{name}: share price vs. quarterly revenue", height=900, showlegend=False,
                      template="plotly_white")
    if path:
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        fig.write_html(path, include_plotlyjs="cdn")
    return fig
