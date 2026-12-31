#!/usr/bin/env python3
"""Deltacos: name a tile by comparing it with annotated examples. No classifier is trained.

    delta(x, lesion) = mean of the 10 highest cosines between x and the lesion bank
                     - mean of the 10 highest cosines between x and the normal bank

Each lesion has its own threshold: the 99th percentile of its delta on lesion-free tiles from cases that are NOT in the banks.
A tile takes the name of the lesion with the largest (delta - threshold), or no name if none is positive.

Vectors come from any tile encoder (one row per tile). Reference implementation, numpy only. Research use only.
    python deltacos.py        runs the self-test on simulated vectors
Licence: Apache-2.0
"""
import numpy as np

K = 10          # neighbours averaged in each bank


def unit(v):
    v = np.asarray(v, np.float64)
    return v / np.linalg.norm(v, axis=1, keepdims=True)


def similarity(x, bank, k=K):
    """Mean of the k highest cosines between each row of x and the bank."""
    if len(bank) < k:
        raise ValueError(f"a bank needs at least {k} tiles, got {len(bank)}")
    return np.sort(unit(x) @ unit(bank).T, axis=1)[:, -k:].mean(1)


class Deltacos:
    """banks and thresholds; `held_out` = lesion-free tiles from cases that gave no bank tile."""

    def __init__(self, normal, held_out, alert_rate=0.01):
        self.normal, self.held_out, self.alert_rate = normal, held_out, alert_rate
        self.banks, self.thresholds = {}, {}

    def delta(self, x, bank):
        return similarity(x, bank) - similarity(x, self.normal)

    def add(self, name, bank):
        """Adding a lesion changes nothing for the others: no fit, one more threshold."""
        self.thresholds[name] = np.quantile(self.delta(self.held_out, bank), 1 - self.alert_rate)
        self.banks[name] = bank
        return self

    def margins(self, x):
        return np.stack([self.delta(x, b) - self.thresholds[n] for n, b in self.banks.items()], 1)

    def name(self, x):
        m, names = self.margins(x), np.array([*self.banks, None], object)
        return names[np.where(m.max(1) > 0, m.argmax(1), len(self.banks))]


def fine(delta_tile, delta_token, held_tile, held_token):
    """Fine maps: sum of the tile delta and of the token delta, each standardised on lesion-free tissue (no tuned weight)."""
    return (delta_tile - held_tile.mean()) / held_tile.std() + (delta_token - held_token.mean()) / held_token.std()


if __name__ == "__main__":
    r = np.random.default_rng(0)
    centres = r.normal(size=(3, 64))
    tiles = lambda c, n: centres[c] + 1.5 * r.normal(size=(n, 64))
    d = Deltacos(normal=tiles(0, 60), held_out=tiles(0, 4000)).add("lesion A", tiles(1, 20))
    test = np.concatenate([tiles(c, 500) for c in range(3)])
    before = d.margins(test)[:, 0]
    alerts = (d.name(tiles(0, 4000)) != None).mean()                        # noqa: E711
    assert .003 < alerts < .03, alerts
    d.add("lesion B", tiles(2, 20))
    assert (d.margins(test)[:, 0] == before).all(), "adding a lesion moved the first one"
    names = d.name(test)
    assert (names[500:1000] == "lesion A").mean() > .9 and (names[1000:] == "lesion B").mean() > .9
    print(f"self-test ok: {100 * alerts:.1f}% alerts on normal tiles, first lesion unchanged after adding the second")
