"""Backtest of a dollar-neutral position: 1 = long LEN-B / short LEN, -1 = reverse.

A position decided at the close of day t earns from day t+1. Each leg is a fixed
notional, so results are in percent of one leg. Adjusted prices already include
dividends, so dividends are not added again.
"""
import numpy as np
import pandas as pd

from prices import SPIN_OFF_DATE


def pair_return(adjusted):
    r = adjusted.pct_change()
    spread = r["B"] - r["A"]
    spread.loc[spread.index == SPIN_OFF_DATE] = 0.0  # adjustment is unreliable that day
    return spread.fillna(0.0)


def run(position, adjusted, cost_bps=5.0, short_rate=0.0165):
    """Daily net P&L and one row per completed trade."""
    held = position.shift(1).fillna(0.0)
    days = adjusted.index.to_series().diff().dt.days.fillna(0)
    carry = held * pair_return(adjusted) - held.abs() * short_rate * days / 365
    trades_done = position.diff().fillna(position).abs()
    cost = trades_done * 2 * cost_bps / 1e4  # two legs each time the position changes
    net = carry - cost

    trades, start = [], None
    values = position.to_numpy()
    for i in range(len(values)):
        previous = values[i - 1] if i else 0.0
        if values[i] == previous:
            continue
        if previous != 0:
            gain = carry.iloc[start + 1 : i + 1].sum() - 4 * cost_bps / 1e4
            trades.append((position.index[start], position.index[i], previous, gain))
        start = i if values[i] != 0 else None
    return net, pd.DataFrame(trades, columns=["entry", "exit", "side", "net_return"])


def summary(net, trades):
    years = (net.index[-1] - net.index[0]).days / 365.25
    curve = net.cumsum()
    n = len(trades)
    r = trades["net_return"]
    return {
        "trades": n,
        "win_rate_pct": 100 * (r > 0).mean() if n else np.nan,
        "mean_trade_bps": 1e4 * r.mean() if n else np.nan,
        "t_stat": r.mean() / r.std() * n**0.5 if n > 2 else np.nan,
        "return_pct_per_year": 100 * net.sum() / years,
        "sharpe": net.mean() / net.std() * 252**0.5,
        "max_drawdown_pct": 100 * (curve - curve.cummax().clip(lower=0)).min(),
    }
