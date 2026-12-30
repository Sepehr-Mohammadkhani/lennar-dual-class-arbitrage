"""Each function returns a daily position: 1 = long LEN-B / short LEN, 0 = flat, -1 = reverse."""
import numpy as np
import pandas as pd


def hold(unadjusted):
    position = pd.Series(1.0, index=unadjusted.index)
    position.iloc[-1] = 0.0
    return position


def threshold(unadjusted, enter=0.10, leave=0.05):
    """Enter when LEN costs at least 10% more than LEN-B; leave at 5%. Trades one day later."""
    premium = unadjusted["A"] / unadjusted["B"] - 1
    position = pd.Series(np.nan, index=premium.index)
    position[premium >= enter] = 1.0
    position[premium <= leave] = 0.0
    return _trade_next_day(position.ffill().fillna(0.0))


def dividend_capture(unadjusted, dividends):
    """Hold from the last cum-dividend close to the ex-dividend close. Dates are known ahead."""
    position = pd.Series(0.0, index=unadjusted.index)
    dates = dividends["last_cum_dividend_date"]
    position[position.index.isin(dates)] = 1.0
    return position


def z_score(adjusted, window=10, enter=2.0):
    """Fade moves in log(B/A) beyond `enter` rolling deviations; leave at the mean.

    A constant scale factor cancels in the z-score, so adjusted prices add no look-ahead
    beyond the window itself.
    """
    ratio = np.log(adjusted["B"] / adjusted["A"])
    past = ratio.shift(1).rolling(window)
    z = (ratio - past.mean()) / past.std()
    position, current = [], 0.0
    for value in z.fillna(0.0):
        if current == 0.0 and abs(value) > enter:
            current = -np.sign(value)
        elif current != 0.0 and current * value >= 0:
            current = 0.0
        position.append(current)
    return _trade_next_day(pd.Series(position, index=ratio.index))


def _trade_next_day(position):
    position = position.shift(1).fillna(0.0)
    position.iloc[-1] = 0.0
    return position
