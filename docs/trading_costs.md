# Trading costs

Consider buying $100 of LEN-B and shorting $100 of LEN. `A` is the LEN price and `B` the LEN-B price.

## Short-sale collateral

The lender requires cash of 102% of the prior settlement price, rounded up to the next dollar, per share:

    collateral = ceil(1.02 * A) * shares

## Daily cost of the short leg

    borrow fee        = collateral * borrow_rate / 360
    interest received = collateral * (benchmark - 1.25%) / 360

The 1.25% is the gap between the benchmark rate and what the broker pays on short proceeds. It depends on account size, and small balances may earn nothing. Counting the interest given up on the cash tied in the position, the net daily cost is about

    collateral * (borrow_rate + 1.25%) / 360

The backtest uses a flat 1.65% a year on the short notional, or a 0.40% borrow rate plus 1.25%.

## Settlement

US stocks settle one business day after the trade (T+1, since 28 May 2024; T+2 before). A short opened on Thursday and closed on Friday is charged for three days, because it settles on Friday and Monday. The backtest charges calendar days between trade dates instead, which gives the same total for longer holdings.

## Dividends

The long leg receives the dividend and the short leg pays it:

    net dividend = (100 / B - 100 / A) * dividend per share

It is positive because $100 buys more LEN-B shares. Adjusted prices already contain this amount. Add it only when working with unadjusted prices.

Source for the collateral and interest rules: [Interactive Brokers](https://www.interactivebrokers.com.hk/en/pricing/short-sale-cost.php).
