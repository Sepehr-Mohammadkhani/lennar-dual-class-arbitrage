"""Rebuild every number and figure in the README."""
import warnings

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from statsmodels.tsa.stattools import coint

import backtest
import strategies
from prices import load_adjusted, load_dividends, unadjusted

COSTS_BPS = (0, 1, 5, 10)


def main():
    warnings.filterwarnings("ignore", category=FutureWarning)
    adjusted, dividends = load_adjusted(), load_dividends()
    actual = unadjusted(adjusted, dividends)

    discount = 100 * (1 - actual["B"] / actual["A"])
    by_year = discount.groupby(discount.index.year).agg(["mean", "min", "max"]).round(1)
    by_year.to_csv("results/discount_by_year.csv", index_label="year")
    print(by_year, "\n")

    periods = [("2013", "2026"), ("2013", "2017"), ("2018", "2022"), ("2023", "2026")]
    logs = np.log(adjusted)
    p = {f"{a}-{b}": coint(logs.loc[a:b, "B"], logs.loc[a:b, "A"])[1] for a, b in periods}
    pd.Series(p, name="p_value").round(3).to_csv("results/cointegration.csv", index_label="period")
    print(pd.Series(p).round(3), "\n")

    positions = {
        "Hold spread": strategies.hold(actual),
        "10%/5% threshold": strategies.threshold(actual),
        "Dividend capture": strategies.dividend_capture(actual, dividends),
        "Z-score": strategies.z_score(adjusted),
    }
    rows, curves = [], {}
    for name, position in positions.items():
        for bps in COSTS_BPS:
            # The zero-cost row also drops the borrow charge, to show the gross signal.
            rate = 0.0 if bps == 0 else 0.0165
            net, trades = backtest.run(position, adjusted, bps, rate)
            rows.append({"strategy": name, "cost_bps_per_leg": bps, **backtest.summary(net, trades)})
            if bps == 5:
                curves[name] = 100 * net.cumsum()
    table = pd.DataFrame(rows).round(2)
    table.to_csv("results/summary.csv", index=False)
    print(table.to_string(index=False))

    plot(discount.to_frame("LEN-B discount"), "Discount to LEN (%)", "figures/discount_history.png")
    plot(pd.DataFrame(curves), "Cumulative net P&L (% of one leg)", "figures/equity_curves.png")


def plot(frame, label, path):
    colors = ["#2a78d6", "#eb6834", "#1baf7a", "#4a3aa7"]
    fig, ax = plt.subplots(figsize=(9, 4.2))
    for name, color in zip(frame, colors):
        ax.plot(frame.index, frame[name], lw=1.3, color=color, label=name)
    ax.set_ylabel(label)
    ax.grid(axis="y", color="#dddddd", lw=0.6)
    ax.spines[["top", "right"]].set_visible(False)
    if frame.shape[1] > 1:
        ax.axhline(0, color="#888888", lw=0.8)
        ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(path, dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    main()
