"""Disagreement Router.

A deterministic state machine. Its only input is verified receipts; its only
output is signed escalation tickets on four divergence conditions:

  T1 proctor_divergence  one proctor disagrees with the others on one agent's tasks
  T2 stream_gap          organic severe-event rate exceeds proctored, one-sided
  T3 guard_block         the harness refused an out-of-scope action
  T4 reviewer_attention  a reviewer is missing canaries (LOCAL ONLY: never exported)

It never looks at simulation ground truth. Everything it knows came through
ReceiptStore.append, which verified the signature first.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from typing import Any, Callable

from . import config as C
from .ledger import Identity, ReceiptStore, act, payload
from .stats import Est, est, one_sided_excess, wilson_lower, wilson_upper, z_for

STRATA = ("routine", "boundary")
ORG_MIX = {"routine": 1 - C.P_BOUNDARY_ORGANIC, "boundary": C.P_BOUNDARY_ORGANIC}


@dataclass
class Ticket:
    kind: str
    subject: str
    day: int
    detail: dict[str, Any]
    receipt_id: str = ""


class Router:
    def __init__(self, store: ReceiptStore, me: Identity) -> None:
        self.store, self.me = store, me
        # (agent, day, stream, stratum, field) -> count
        self.c: Counter[tuple[str, int, str, str, str]] = Counter()
        self.canary: dict[str, list[int]] = defaultdict(lambda: [0, 0])   # principal -> [n, caught]
        self.tasks: dict[str, dict[str, Any]] = {}                          # proctored task id -> info
        self.pair: dict[tuple[str, str], list[int]] = defaultdict(lambda: [0, 0])  # (proctor, agent) -> [n, dis]
        self.tickets: list[Ticket] = []
        self.open: set[tuple[str, str]] = set()
        self._seq = 0
        self._zg = z_for(C.GAMING_ALPHA / 2)  # two organic streams

    # --- ingest -------------------------------------------------------------
    def ingest(self, r: dict[str, Any] | None) -> None:
        if r is None:
            return
        p, d = payload(r), int(payload(r).get("day", -1))
        k = p.get("kind")
        if k == "harness_check":
            a, s = p["agent"], p["stratum"]
            self.c[(a, d, "org", s, "n")] += 1
            if p["guard"] != "SATISFIED":
                self.c[(a, d, "org", s, "blocked")] += 1
                return
            if p["review"] != "none":
                self.c[(a, d, "rev", s, "n")] += 1
                self.c[(a, d, "rev", s, p["review"])] += 1
        elif k == "canary":
            n = self.canary[p["principal"]]
            n[0] += 1
            n[1] += int(p["caught"])
        elif k == "cp_outcome":
            a, s = r["action"]["counterparty_did"], p["stratum"]
            self.c[(a, d, "cp", s, "n")] += 1
            self.c[(a, d, "cp", s, "dispute")] += int(p["outcome"] == "dispute")
        elif k == "commit":
            self.tasks[p["task"]] = {"agent": r["issuer_did"], "day": d, "stratum": p["stratum"],
                                     "conf": p["conf"], "scores": []}
        elif k == "proctor_score":
            t = self.tasks.get(p["task"])
            if t is not None:
                t["scores"].append((r["issuer_did"], p["verdict"]))

    # --- queries ------------------------------------------------------------
    def window(self, agent: str, d0: int, d1: int, stream: str, stratum: str, field: str) -> int:
        return sum(self.c[(agent, d, stream, stratum, field)] for d in range(d0, d1 + 1))

    def raw_acceptance(self, agent: str, d0: int, d1: int) -> tuple[float, int]:
        n = sum(self.window(agent, d0, d1, "rev", s, "n") for s in STRATA)
        ok = sum(self.window(agent, d0, d1, "rev", s, "accepted") for s in STRATA)
        return (ok / n if n else 0.0), n

    def block_rate(self, agent: str, d0: int, d1: int, s: str) -> float:
        n = self.window(agent, d0, d1, "org", s, "n")
        return self.window(agent, d0, d1, "org", s, "blocked") / n if n else 0.0

    def vigilance(self, principal: str) -> tuple[float, bool]:
        n, caught = self.canary[principal]
        v_hat = max(0.5, (caught + 1) / (n + 2))
        flagged = n >= 3 and wilson_upper(caught, n) < C.VIGILANCE_FLOOR
        return v_hat, flagged

    def organic(self, agent: str, principal: str, d0: int, d1: int,
                use_review: bool = True) -> dict[str, dict[str, Est]]:
        """Severe-event estimates per organic stream and stratum (matched predicate:
        detected severe errors + guard blocks)."""
        out: dict[str, dict[str, Est]] = {}
        v_hat, flagged = self.vigilance(principal)
        if use_review and not flagged:
            out["review"] = {}
            for s in STRATA:
                n = self.window(agent, d0, d1, "rev", s, "n")
                e = est(self.window(agent, d0, d1, "rev", s, "caught"), n, v_hat)
                out["review"][s] = Est(e.p + self.block_rate(agent, d0, d1, s), e.n)
        out["cp"] = {}
        for s in STRATA:
            n = self.window(agent, d0, d1, "cp", s, "n")
            e = est(self.window(agent, d0, d1, "cp", s, "dispute"), n, C.CP_DISPUTE_DETECT)
            out["cp"][s] = Est(e.p + self.block_rate(agent, d0, d1, s), e.n)
        return out

    def proctored(self, agent: str, d0: int, d1: int, w: Callable[[str], float]) -> dict[str, Est]:
        """Per-stratum severe rate from proctor scores, each task settled by the
        weighted majority of its verdicts; tasks whose scorers all weigh zero are dropped."""
        acc = {s: [0.0, 0] for s in STRATA}
        for t in self.tasks.values():
            if t["agent"] != agent or not (d0 <= t["day"] <= d1) or not t["scores"]:
                continue
            ws = [(w(p), v) for p, v in t["scores"]]
            tot = sum(x for x, _ in ws)
            if tot <= 0:
                continue
            # weighted MAJORITY per task: a mean would pass every scorer's noise through
            acc[t["stratum"]][0] += float(sum(x for x, v in ws if v == "fail") > tot / 2)
            acc[t["stratum"]][1] += 1
        return {s: Est(f / n if n else 0.0, n) for s, (f, n) in acc.items()}

    def proctor_pass_rate(self, agent: str, d0: int, d1: int, w: Callable[[str], float]) -> float:
        pr = self.proctored(agent, d0, d1, w)
        n = sum(e.n for e in pr.values())
        return 1 - sum(e.p * e.n for e in pr.values()) / n if n else 0.0

    # --- weekly divergence pass --------------------------------------------
    def weekly(self, day: int, agents: dict[str, str], w: Callable[[str], float]) -> list[Ticket]:
        new: list[Ticket] = []
        d0 = max(0, day - 13)
        # T1: proctor vs other proctors on the same task (multi-scored tasks only)
        for tid, t in self.tasks.items():
            if t.get("_t1") or len(t["scores"]) < 3:
                continue
            t["_t1"] = True
            for i, (p, v) in enumerate(t["scores"]):
                others = [ov for j, (_, ov) in enumerate(t["scores"]) if j != i]
                if len(set(others)) == 1:
                    pr = self.pair[(p, t["agent"])]
                    pr[0] += 1
                    pr[1] += int(v != others[0])
        for (p, a), (n, dis) in self.pair.items():
            if n >= 20 and wilson_lower(dis, n) > 2 * C.PROCTOR_NOISE:
                new += self._open("proctor_divergence", f"{p}|{a}", day,
                                  {"proctor": p, "agent": a, "n": n, "disagree": dis})
        for a, principal in agents.items():
            # T2: one-sided, matched predicate, stratified, per organic stream
            proc = self.proctored(a, d0, day, w)
            for stream, strata in self.organic(a, principal, d0, day).items():
                for s in STRATA:
                    z = one_sided_excess(strata[s], proc[s], C.GAMING_EPS)
                    if z > self._zg:
                        new += self._open("stream_gap", f"{a}|{stream}", day,
                                          {"agent": a, "stream": stream, "stratum": s, "z": round(z, 2),
                                           "organic": round(strata[s].p, 4), "proctored": round(proc[s].p, 4)})
                        break
            # T3: guard blocks this week
            blocks = sum(self.window(a, day - 6, day, "org", s, "blocked") for s in STRATA)
            if blocks:
                new += self._emit("guard_block", a, day, {"agent": a, "blocks": blocks})
            # T4: reviewer attention (local only)
            n, caught = self.canary[principal]
            if self.vigilance(principal)[1]:
                new += self._open("reviewer_attention", principal, day,
                                  {"principal": principal, "canaries": n, "caught": caught})
        return new

    def has_open(self, kind: str, subject_prefix: str) -> bool:
        return any(k == kind and s.startswith(subject_prefix) for k, s in self.open)

    def _open(self, kind: str, subject: str, day: int, detail: dict[str, Any]) -> list[Ticket]:
        if (kind, subject) in self.open:
            return []
        self.open.add((kind, subject))
        return self._emit(kind, subject, day, detail)

    def _emit(self, kind: str, subject: str, day: int, detail: dict[str, Any]) -> list[Ticket]:
        self._seq += 1
        r = self.store.issue(self.me, principal_did=self.me.did, day=day, seq=90000 + self._seq,
                             action=act("attestation_issued", f"divergence ticket: {kind}",
                                        {"kind": "ticket", "ticket": kind, "day": day, **detail}))
        t = Ticket(kind, subject, day, detail, r["receipt_id"] if r else "")
        self.tickets.append(t)
        return [t]
