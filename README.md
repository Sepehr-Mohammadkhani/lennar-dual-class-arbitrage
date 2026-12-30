# Dual-class share arbitrage: Lennar (LEN / LEN-B)

LEN and LEN-B pay the same cash dividend, and LEN-B carries ten votes per share to LEN's one, yet LEN-B trades at a discount. We tested whether that gap can be traded profitably from July 2013 to June 2026.

**Result: not after costs.** The best-looking signal, dividend capture, won 57% of its 53 trades before costs. At 1 bp per leg plus borrow fees it won 47% and lost money.

## The discount

![LEN-B discount to LEN](figures/discount_history.png)

The discount averaged about 19% from 2013 to 2022, then narrowed to 11.5% in 2023, 7% in 2024 and 5% in 2025. An Engle-Granger test supports cointegration in 2013-2017 (p = 0.02) but not in 2018-2022 (p = 0.33), 2023-2026 (p = 0.53) or the full sample (p = 0.64).

## Strategies

Every strategy is dollar-neutral, normally long LEN-B and short LEN. Costs are 5 bps per leg per trade and a 1.65% annual charge on the short leg. Returns are in percent of one leg.

| Strategy | Trades | Win rate | Net return per year | Sharpe | Max drawdown |
|---|---|---|---|---|---|
| Hold the spread throughout | 1 | n/a | 0.45% | 0.05 | -25% |
| Enter at a 10% premium, leave at 5% | 2 | n/a | 0.59% | 0.08 | -25% |
| Dividend capture | 53 | 32% | -0.71% | -0.82 | -10% |
| Rolling z-score (10 days, enter at 2) | 250 | 43% | -4.06% | -0.68 | -54% |

The first two gains come from one event, the narrowing after 2022, so they are not evidence of a repeatable edge. Dividend capture by cost level:

| Cost per leg | Win rate | Mean per trade |
|---|---|---|
| None, and no borrow fee | 57% | +3 bps |
| 1 bp | 47% | -1 bp |
| 5 bps | 32% | -17 bps |

![Net P&L by strategy](figures/equity_curves.png)

## Method

- **Returns** use Yahoo adjusted closes, which already include dividends. Dividends are not added again.
- **The discount** uses unadjusted closes. Adjusted closes depend on later dividends, so using them for the 10% rule would look ahead.
- **Execution:** threshold and z-score signals trade at the next day's close. Dividend dates are known in advance, so those trades use the same day's close.
- **Spin-off:** the pair's return on 2025-01-21 is set to zero, because Yahoo scales the two classes differently for the Millrose spin-off.

## Limitations

- Costs are assumptions. LEN-B is thinly traded: on 2014-12-19 it closed 6% down on about 13,000 shares and recovered the next day.
- The borrow rate is constant. The real rate varies.
- Closing prices may not be tradable at size, and strategy settings were not validated out of sample.

## Run it

```
pip install -r requirements.txt
python run_all.py
```

The first run downloads prices from Yahoo Finance. Adjusted prices are rescaled after every new dividend, so check the results if you rerun later. The dividend and spin-off steps were built on data downloaded in June 2026.

| File | Contents |
|---|---|
| `prices.py` | Download, dividends and unadjusted prices |
| `strategies.py` | The four trading rules |
| `backtest.py` | P&L, costs and performance measures |
| `run_all.py` | Rebuilds `results/` and `figures/` |
| `docs/trading_costs.md` | How the short-sale costs are modeled |

Dividend data: compiled by the team from public dividend records. Amounts and ex-dates can be checked against LEN's dividend history on Yahoo Finance.

## Credits

This is a joint project by [Cheuk Yan Fung (Pi)](https://github.com/pi31415pi), [Seyed Abdolhamid Banihashemi](https://github.com/sabani1998) and [Sepehr Mohammadkhani](https://github.com/Sepehr-Mohammadkhani). The [original repository](https://github.com/sabani1998/dual_class_share_arbitrage) is on Abdolhamid's account. This one holds a reworked version of the code, and its results replace our earlier ones.
