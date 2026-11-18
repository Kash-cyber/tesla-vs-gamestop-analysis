"""
Run the full Tesla vs. GameStop analysis and write every artefact to disk.

    python run_analysis.py            # reproducible: uses the CSV snapshots in data/
    python run_analysis.py --live     # re-download from Yahoo Finance + re-scrape revenue
"""
import argparse
from pathlib import Path

import pandas as pd

from src import stock_analysis as sa

ROOT = Path(__file__).resolve().parent
FIG, RES, INT = ROOT / "figures", ROOT / "results", ROOT / "interactive"


def main(live: bool = False):
    tesla = sa.load_company("Tesla", live=live)
    gme = sa.load_company("GameStop", live=live)
    tp, tr, gp, gr = tesla["prices"], tesla["revenue"], gme["prices"], gme["revenue"]

    # ---- metrics ----------------------------------------------------------
    perf = pd.DataFrame({"Tesla": sa.performance_summary(tp), "GameStop": sa.performance_summary(gp)})
    base = tp.index[0]  # Tesla IPO date: common starting line for a fair comparison
    perf["Tesla (since TSLA IPO)"] = pd.Series(sa.performance_summary(tp[base:]))
    perf["GameStop (since TSLA IPO)"] = pd.Series(sa.performance_summary(gp[base:]))
    rev = pd.DataFrame({"Tesla": sa.revenue_summary(tr), "GameStop": sa.revenue_summary(gr)})
    al_t, al_g = sa.price_revenue_alignment(tp, tr), sa.price_revenue_alignment(gp, gr)
    corr = pd.Series(
        {"Tesla": sa.price_revenue_correlation(al_t), "GameStop": sa.price_revenue_correlation(al_g)},
        name="log(price) vs log(revenue) correlation",
    )
    RES.mkdir(exist_ok=True)
    perf.to_csv(RES / "performance_metrics.csv")
    rev.to_csv(RES / "revenue_metrics.csv")
    corr.to_csv(RES / "price_revenue_correlation.csv")
    pd.DataFrame({"Tesla": sa.annual_returns(tp), "GameStop": sa.annual_returns(gp)}).to_csv(RES / "annual_returns.csv")

    # ---- figures ----------------------------------------------------------
    sa.plot_rebased_comparison(tp, gp, base, FIG / "01_growth_of_100.png")
    sa.plot_company_dashboard(
        "Tesla", tp, tr,
        annotations=[
            ("2013-05-09", "May 2013: best day (+24%)", (-150, 40)),
            ("2020-03-18", "Covid crash\n(Mar 2020)", (-30, -70)),
            ("2021-01-26", "Jan 2021 high", (-110, -10)),
        ],
        path=FIG / "02_tesla_dashboard.png",
    )
    sa.plot_company_dashboard(
        "GameStop", gp, gr,
        annotations=[
            ("2007-12-24", "Dec 2007 peak", (-20, 25)),
            ("2020-04-03", "Pre-squeeze low\n(Apr 2020)", (-150, 5)),
            ("2021-01-27", "Short squeeze\n(Jan 2021)", (-130, -5)),
        ],
        path=FIG / "03_gamestop_dashboard.png",
    )
    sa.plot_drawdowns(tp, gp, base, FIG / "04_drawdowns.png")
    sa.plot_revenue_growth(tr, gr, FIG / "05_revenue_growth.png")
    sa.plot_squeeze_zoom(gp, path=FIG / "06_gme_squeeze_zoom.png")
    sa.plot_price_vs_revenue(al_t, al_g, FIG / "07_price_vs_revenue.png")

    INT.mkdir(exist_ok=True)
    sa.interactive_dashboard("Tesla", tp, tr, INT / "tesla_dashboard.html")
    sa.interactive_dashboard("GameStop", gp, gr, INT / "gamestop_dashboard.html")

    pd.set_option("display.float_format", lambda v: f"{v:,.3f}")
    print("\nPERFORMANCE\n", perf.to_string())
    print("\nREVENUE\n", rev.to_string())
    print("\nPRICE-REVENUE CORRELATION\n", corr.to_string())
    return perf, rev, corr


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--live", action="store_true", help="download live data instead of using snapshots")
    main(ap.parse_args().live)
