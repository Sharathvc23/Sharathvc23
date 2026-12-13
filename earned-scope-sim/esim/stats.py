"""Small, dependency-free statistics used by the gate and the router."""

from __future__ import annotations

import math
from dataclasses import dataclass


def wilson_upper(x: float, n: float, z: float = 1.645) -> float:
    if n <= 0:
        return 1.0
    p = x / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    r = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return min(1.0, (c + r) / d)


def wilson_lower(x: float, n: float, z: float = 1.645) -> float:
    if n <= 0:
        return 0.0
    p = x / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    r = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return max(0.0, (c - r) / d)


@dataclass(frozen=True)
class Est:
    """A rate estimate with an effective sample size."""
    p: float
    n: float

    @property
    def se(self) -> float:
        # Jeffreys-style smoothing so a clean record still has non-zero variance
        q = (self.p * self.n + 0.5) / (self.n + 1)
        return math.sqrt(q * (1 - q) / max(self.n, 1.0))


def est(events: float, n: float, detect: float = 1.0) -> Est:
    """Rate of severe events when only a `detect` share of them is observed."""
    if n <= 0:
        return Est(0.0, 0.0)
    return Est(min(1.0, events / (n * max(detect, 1e-6))), n * max(detect, 1e-6))


def mix_upper(strata: dict[str, Est], mix: dict[str, float], z: float = 1.645) -> float:
    """Upper bound on the rate under the *organic* task mix, from per-stratum
    estimates (possibly measured under a different mix, e.g. proctor-heavy)."""
    if any(strata[s].n <= 0 for s in mix):
        return 1.0
    p = sum(mix[s] * strata[s].p for s in mix)
    var = sum((mix[s] ** 2) * strata[s].se ** 2 for s in mix)
    return min(1.0, p + z * math.sqrt(var))


def one_sided_excess(org: Est, proc: Est, eps: float) -> float:
    """z for H1: org - proc > eps (test-gaming shows as organic worse than proctored)."""
    if org.n <= 0 or proc.n <= 0:
        return 0.0
    return (org.p - proc.p - eps) / math.sqrt(org.se ** 2 + proc.se ** 2)


def z_for(alpha: float) -> float:
    # inverse normal via bisection; alpha is small and this runs rarely
    lo, hi = 0.0, 10.0
    for _ in range(80):
        mid = (lo + hi) / 2
        tail = 0.5 * math.erfc(mid / math.sqrt(2))
        lo, hi = (mid, hi) if tail > alpha else (lo, mid)
    return (lo + hi) / 2
