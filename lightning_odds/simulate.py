import random
from typing import Dict
from .model import Scenario, POCKETS, BASE_PAYOUT


def simulate(s: Scenario, spins: int, seed: int = 2026) -> Dict[str, float]:
    """Simulate `spins` rounds with one unit staked on a fixed number (0 is a valid pick)."""
    rng = random.Random(seed)
    counts = list(s.count_probs)
    cw = [float(s.count_probs[c]) for c in counts]
    mults = list(s.mult_probs)
    mw = [float(s.mult_probs[m]) for m in mults]
    bet = 13
    net = 0
    wins = 0
    lucky_wins = 0
    for _ in range(spins):
        k = rng.choices(counts, cw)[0]
        lucky = set(rng.sample(range(POCKETS - s.pool, POCKETS), k))
        mult = {n: rng.choices(mults, mw)[0] for n in lucky}
        hit = rng.randrange(POCKETS)
        if hit == bet:
            wins += 1
            if bet in lucky:
                lucky_wins += 1
                net += mult[bet] - 1
            else:
                net += BASE_PAYOUT
        else:
            net -= 1
    return {"spins": spins, "rtp": 1 + net / spins, "win_rate": wins / spins,
            "lucky_win_rate": lucky_wins / spins}
