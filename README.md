# Lightning Roulette Odds

Lightning Roulette odds on a straight-up number come down to one unknown: how often each 50x to 500x multiplier appears. Under the 29:1 base payout the average multiplier has to sit near 103x for the bet to return about 97.1% to 97.3%, so most Lucky Number wins must be the small ones.

![Lightning roulette odds: a roulette wheel with a lightning bolt beside a falling bar chart of multipliers](assets/banner.webp)

This is a small Python package that does the exact arithmetic for a straight-up bet, checks it with a seeded simulation, and lets you plug in your own multiplier distribution. No dependencies, standard library only.

18+. These are long-run numbers, and no betting pattern changes them. If gambling is no longer fun, [Gambling Therapy](https://www.gamblingtherapy.org/) offers free confidential help.

Updated 24 December 2026.

## Game rules and payouts

Evolution's [Lightning Roulette page](https://games.evolution.com/live-casino/live-roulette/lightning-roulette/) states three things that matter for the maths.

| Rule | Value |
|---|---|
| Wheel | numbers 1-36 plus a single zero (37 pockets) |
| Lucky Numbers struck per round | between one and five |
| Straight Up payout, no multiplier | 29:1 |
| Straight Up on a Lucky Number | multiplied, 50x to 500x |

The page itself does not give probabilities for the multipliers, and neither does the help screen. Whether zero can be struck is also not stated. Evolution's game rules (the in-game help screen) give the RTP and the paytable: 97.10% on straight-up bets, 97.30% on every other bet, and a multiplier of 50x paid as 49:1 and 500x as 499:1. The "x" is the total return with the stake included. This package treats the 97.10% as the target the multipliers have to reach.

Without lightning, a 29:1 straight-up bet returns 30/37 = 81.081% of the stake. Everything above that comes from the multipliers.

## Multiplier distribution assumptions

Let `N` be the number of Lucky Numbers struck, `q = E[N] / 37` the chance that your number is one of them, and `M` the mean multiplier as printed, stake included. A unit straight-up stake returns

```
RTP = [ (1 - q) x 30 + q x M ] / 37
```

Solving for `M` gives the multiplier the game would need for a target RTP. With `N` uniform on 1 to 5 (mean 3):

| Target straight-up RTP | Mean multiplier needed (zero can be struck) | Mean multiplier needed (1-36 only) |
|---|---|---|
| 97.10% | 103.10x | 101.12x |
| 97.30% | 104.01x | 102.01x |
| 95.00% | 93.52x | 91.80x |

The average has to be about 103x although the ladder runs up to 500x. A flat ladder, where 50x, 100x, 200x, 300x, 400x and 500x are equally likely, averages 258.33x and would hand the player 131.1% on straight-up bets. So the distribution must be heavily weighted to the low multipliers,

The package ships four scenarios, all with 1 to 5 Lucky Numbers equally likely and zero eligible:

| Scenario | Mean multiplier | Exact straight-up RTP | Simulated, 5,000,000 spins |
|---|---|---|---|
| A flat, 1/6 each | 258.33x | 131.118% | 131.306% |
| B low-heavy, 40/30/15/8/4/3% | 135.00x | 104.091% | 104.391% |
| C tuned to 97.10% | 103.12x | 97.104% | 97.374% |
| D tuned to 97.30% | 104.02x | 97.302% | 97.548% |

Scenarios C and D use weights that fall by a constant ratio down the ladder, solved so the mean hits the target. C is 56.08% / 24.87% / 11.03% / 4.89% / 2.17% / 0.96% for 50x to 500x, which lands within rounding of 97.10%. They are one family of curves that fit the target, not Evolution's table.

## Simulated RTP

```bash
git clone https://github.com/roadplaslicer/lightning-roulette-odds.git
cd lightning-roulette-odds
python3 -m lightning_odds      # full report, about a minute
python3 -m unittest discover -s tests
```

The simulation draws the number of Lucky Numbers, picks them, gives each a multiplier, spins the wheel, and tracks one unit staked on number 13. Seed 2026 makes every run reproduce.

A straight-up bet has a standard deviation of about 7.9 units per spin in scenario C, so 5,000,000 spins carry a standard error of about 0.35 percentage points. The simulated 97.37% against the exact 97.10% is within one standard error, which is what the noise looks like. Only the exact column is the answer.

Outcome table for scenario C, one unit on one number:

| Outcome | Probability | Net result |
|---|---|---|
| Lose | 0.972973 | -1 |
| Win 29:1 | 0.024836 | +29 |
| Win 49:1 | 0.001229 | +49 |
| Win 99:1 | 0.000545 | +99 |
| Win 199:1 | 0.000242 | +199 |
| Win 299:1 | 0.000107 | +299 |
| Win 399:1 | 0.000048 | +399 |
| Win 499:1 | 0.000021 | +499 |

A multiplied win happens on about 1 spin in 456, and in scenario C those wins supply 23.3% of the total return. The other 76.7% still arrives as ordinary 29:1 wins. A 499:1 win is roughly a 1-in-47,000 spin.

Use your own distribution:

```python
from fractions import Fraction as F
from lightning_odds import Scenario, straight_up_rtp
from lightning_odds.model import uniform_counts

mine = Scenario("mine", uniform_counts(),
                {50: F(6, 10), 100: F(25, 100), 200: F(1, 10), 500: F(5, 100)})
print(float(straight_up_rtp(mine)))
```

## Comparing to European roulette

| Straight-up bet | Payout | RTP |
|---|---|---|
| European roulette | 35:1 | 97.297% |
| Lightning, no multiplier | 29:1 | 81.081% |
| Lightning, scenario C | 29:1 plus multipliers | 97.104% |
| Lightning, scenario D | 29:1 plus multipliers | 97.302% |

Lightning trades a steady 35:1 for a plain 29:1 plus a rare large multiplier. The expected return can end up the same, but the spread is wider: one unit on one number has a standard deviation of about 5.8 on a plain European wheel and about 7.9 in scenario C, and a larger share of the money comes from wins that almost never occur. If you want the exact odds of ordinary bets on the same wheel, the [roulette odds](https://roadplaslicer.github.io/slot-rtp-data/roulette-odds/?utm_source=github&utm_medium=readme&utm_campaign=Roadplaslicer) page lists them bet by bet.

## Limitations

- The multiplier distribution is assumed. Evolution's rules publish only the 50x to 500x range, so the real straight-up RTP can differ from every scenario here.
- Only straight-up bets are modelled. Split, street and outside bets are paid as on a normal wheel and are not part of the package.
- Whether zero can be struck is not stated on the page, so both cases are shown.
- Independence between the Lucky Numbers' multipliers is assumed.

The same question without the code is on the [Lightning Roulette odds](https://roadplaslicer.github.io/slot-rtp-data/lightning-roulette-odds/?utm_source=github&utm_medium=readme&utm_campaign=Roadplaslicer) page.

## FAQ

### What are the odds of hitting a Lucky Number in Lightning Roulette?

With three Lucky Numbers on average out of 37 pockets, a given number is struck about 8.1% of the time. The chance of winning a multiplied payout on a spin is that figure times 1/37, about 0.22%, or 1 in 456.

### What is the RTP of Lightning Roulette on a straight-up bet?

Evolution's game rules (the in-game help screen) give 97.10% for straight-up bets and 97.30% for every other bet. Reproducing 97.10% needs an average multiplier of about 103x when zero can be struck.

### Does the 500x multiplier make Lightning Roulette better than European roulette?

Not in expected return. The 29:1 base payout costs more than the multipliers give back on average, so the straight-up RTP lands at or slightly below European roulette's 97.297%, with larger swings.

### How are the multipliers distributed?

The rules list the possible multipliers but not how often each appears. The scenarios in this repository are assumptions that fit the quoted RTP, and the code lets you replace them.

### Can I beat Lightning Roulette with a system?

No. Every spin is independent and each bet carries a negative expected return, so staking patterns change the variance and not the average.

## License

Code is released under the [MIT License](LICENSE). The game rules summarised here belong to Evolution; the numbers in the tables are the output of this code.
