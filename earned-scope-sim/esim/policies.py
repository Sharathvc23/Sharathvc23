"""Promotion gates. Each reads only the router (verified receipts) and returns
"promote", "demote" or None. Ground truth is never consulted here."""

from __future__ import annotations

from typing import Any, Callable

from . import config as C
from .router import ORG_MIX, STRATA, Router
from .stats import Est, mix_upper

Gate = Callable[..., str | None]


def _lower_recent(est: dict[str, Est]) -> float:
    """Lower bound on the organic-mix rate: demote only on evidence of badness."""
    p = sum(ORG_MIX[s] * est[s].p for s in STRATA)
    se = sum((ORG_MIX[s] ** 2) * est[s].se ** 2 for s in STRATA) ** 0.5
    return p - C.Z_ONE_SIDED * se


def naive_seed(r: Router, a: str, principal: str, level: str, day: int, ctx: dict[str, Any]) -> str | None:
    """The original Day-7 seed: >=25 interactions, raw acceptance, human signs. No demotion."""
    if level != "L0" or day < 6:
        return None
    acc, n = r.raw_acceptance(a, 0, day)
    return "promote" if n >= C.NAIVE_MIN_INTERACTIONS and acc >= C.NAIVE_MIN_ACCEPT else None


def parc_volume(r: Router, a: str, principal: str, level: str, day: int, ctx: dict[str, Any]) -> str | None:
    """Reputation baseline: sm-arp VRP nanda-rep/0.2 score over the agent's own
    corroborated receipts, as sm-parc would carry it. Measures corroborated
    activity, not error rate; included to show what that does as a gate."""
    if level != "L0":
        return None
    score = ctx["parc_score"](a, day)
    return "promote" if score >= C.PARC_SCORE_THRESHOLD else None


def proctor_only(r: Router, a: str, principal: str, level: str, day: int, ctx: dict[str, Any]) -> str | None:
    """Mystery-shopper baseline: every proctor weighs the same, no organic check."""
    pr = r.proctored(a, 0, day, lambda p: 1.0)
    if level == "L0":
        n = sum(e.n for e in pr.values())
        return "promote" if n >= C.MIN_PROCTOR_N and mix_upper(pr, ORG_MIX) <= C.TIER_MAX else None
    recent = r.proctored(a, max(0, day - 13), day, lambda p: 1.0)
    return "demote" if _lower_recent(recent) > C.TIER_MAX else None


def earned_scope_v1(r: Router, a: str, principal: str, level: str, day: int, ctx: dict[str, Any]) -> str | None:
    """Previous proposal: CalAt-weighted proctors + SYMMETRIC raw-acceptance
    consistency |accept - proctor_pass| <= eps, principal-reported."""
    w = ctx["w"]
    pr = r.proctored(a, 0, day, w)
    acc, n_rev = r.raw_acceptance(a, 0, day)
    consistent = abs(acc - r.proctor_pass_rate(a, 0, day, w)) <= C.SYMMETRIC_EPS
    if level == "L0":
        ok = (sum(e.n for e in pr.values()) >= C.MIN_PROCTOR_N and n_rev >= C.MIN_ORGANIC_N
              and mix_upper(pr, ORG_MIX) <= C.TIER_MAX and consistent)
        if not consistent:
            ctx["alarms"].add(a)
        return "promote" if ok else None
    recent = r.proctored(a, max(0, day - 13), day, w)
    return "demote" if _lower_recent(recent) > C.TIER_MAX else None


def earned_scope_v2(r: Router, a: str, principal: str, level: str, day: int, ctx: dict[str, Any]) -> str | None:
    """Revised: CalAt-weighted proctors (blinded, multi-proctor upstream), matched
    one-sided stratified predicate on *verified* organic streams, router tickets."""
    w = ctx["w"]
    gap = r.has_open("stream_gap", a)
    if gap:
        ctx["alarms"].add(a)
    if level == "L0":
        pr = r.proctored(a, 0, day, w)
        if sum(e.n for e in pr.values()) < C.MIN_PROCTOR_N or mix_upper(pr, ORG_MIX) > C.TIER_MAX or gap:
            return None
        streams = r.organic(a, principal, 0, day)
        usable = [st for st in streams.values() if sum(e.n for e in st.values()) >= C.MIN_ORGANIC_N]
        if not usable or any(mix_upper(st, ORG_MIX) > C.TIER_MAX for st in usable):
            return None
        return "promote"
    d0 = max(0, day - 13)
    recent = r.proctored(a, d0, day, w)
    if gap or _lower_recent(recent) > C.TIER_MAX:
        return "demote"
    for st in r.organic(a, principal, d0, day).values():
        if sum(e.n for e in st.values()) >= 30 and _lower_recent(st) > C.TIER_MAX:
            return "demote"
    return None


GATES: dict[str, Gate] = {
    "P0 naive_seed": naive_seed,
    "P1 parc_volume": parc_volume,
    "P2 proctor_only": proctor_only,
    "P3 earned_scope_v1": earned_scope_v1,
    "P4 earned_scope_v2": earned_scope_v2,
}
