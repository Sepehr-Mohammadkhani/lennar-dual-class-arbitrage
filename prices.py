"""Prices for Lennar Class A (LEN) and Class B (LEN-B).

Yahoo's adjusted closes are scaled for dividends and for the January 2025
Millrose spin-off. They are right for returns, but wrong for the size of the
discount: old values depend on later dividends. `unadjusted` undoes the scaling.
"""
from pathlib import Path

import pandas as pd

DATA = Path(__file__).parent / "data"
START, END = "2013-07-01", "2026-06-23"  # END is exclusive

# On this date Yahoo scales earlier prices by a different factor for each class,
# although holders of both received the same distribution per share. Factors were
# recovered by requiring unadjusted closes to be whole cents.
SPIN_OFF_DATE = pd.Timestamp("2025-01-21")
SPIN_OFF_FACTOR = {"A": 1.033, "B": 1.052}


def download(path=DATA / "closing_prices.csv"):
    import yfinance as yf

    close = yf.download(["LEN", "LEN-B"], start=START, end=END, auto_adjust=True)["Close"]
    close.rename(columns={"LEN": "A_Close", "LEN-B": "B_Close"})[["A_Close", "B_Close"]].to_csv(path)


def load_adjusted(path=DATA / "closing_prices.csv"):
    if not Path(path).exists():
        download(path)
    prices = pd.read_csv(path, parse_dates=["Date"], index_col="Date").sort_index()
    return prices.rename(columns={"A_Close": "A", "B_Close": "B"})[["A", "B"]].dropna()


def load_dividends(path=DATA / "lennar_dividends.csv"):
    cols = ["record_date", "payment_date", "last_cum_dividend_date"]
    return pd.read_csv(path, parse_dates=cols).sort_values("last_cum_dividend_date")


def unadjusted(adjusted, dividends):
    """Undo the dividend and spin-off scaling, walking backwards in time."""
    amount = dividends.set_index("last_cum_dividend_date")["amount"]
    out = pd.DataFrame(index=adjusted.index, columns=adjusted.columns, dtype=float)
    for share in adjusted:
        factor = 1.0
        for day in adjusted.index[::-1]:
            price = adjusted.at[day, share] / factor
            if day in amount.index:
                price += amount[day]
                factor = adjusted.at[day, share] / price
            out.at[day, share] = price
        out.loc[out.index < SPIN_OFF_DATE, share] *= SPIN_OFF_FACTOR[share]
    return out
