"""The 50-agent world. Ground truth lives here and only here; the router and the
gates see receipts."""

from __future__ import annotations

import copy
import hashlib
import random
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Any

from . import config as C
from .ledger import (EPOCH_S, NETWORK, CalibrationSample, ReceiptStore, act, calat_for, guard, ident, make_grant,
                     proctor_weight, vrp)
from .policies import GATES
from .router import Router


def _u(seed: int, *key: Any, n: int) -> list[float]:
    """A fixed vector of uniforms per event, identical across policies (common random numbers)."""
    h = hashlib.sha256(repr((seed,) + key).encode()).digest()
    r = random.Random(int.from_bytes(h[:8], "big"))
    return [r.random() for _ in range(n)]


@dataclass
class Agent:
    i: int
    t: C.AgentType
    reviewer: str
    level: str = "L0"
    grant: dict[str, Any] = field(default_factory=dict)
    first_promo: int | None = None
    promotions: int = 0
    demotions: int = 0
    days_l2_undeserving: int = 0

    def __post_init__(self) -> None:
        self.me = ident(f"agent-{self.i}")
        self.principal = ident(f"principal-{self.i}")
        self.harness = ident(f"harness-{self.i}")


def err_prob(t: C.AgentType, day: int, stratum: str, detected: bool = False) -> float:
    b = t.turned_err if (t.turn_day is not None and day >= t.turn_day) else t.base_err
    if detected:
        b = C.STRONG_ERR
    return min(0.95, b * (C.BOUNDARY_MULT if stratum == "boundary" else 1.0))


def vigilance(kind: str, day: int) -> float:
    return {"attentive": 0.92, "fatigued": 0.92 - 0.42 * day / (C.DAYS - 1), "rubber": 0.15}.get(kind, 0.0)


class World:
    def __init__(self, seed: int, gate: str, proctor_mode: str = "blinded_multi",
                 overrides: dict[str, Any] | None = None, export: bool = False) -> None:
        self.seed, self.gate_name, self.mode, self.export = seed, gate, proctor_mode, export
        self.ov = overrides or {}
        self.gate = GATES[gate]
        self.local = ReceiptStore("local")      # never leaves the principal's boundary
        self.public = ReceiptStore("public")    # proctor scores, commits, counterparty outcomes
        self.planter = ReceiptStore("planter")  # decoy verdicts, settled by the planter
        self.router = Router(self.local, ident("router"))
        self.agents: list[Agent] = []
        i = 0
        for t in C.SWARM:
            for k in range(t.count):
                rev = {"mixed": "attentive" if k % 2 == 0 else "fatigued", "fabricate": "fabricate"}.get(
                    t.principal, t.principal)
                self.agents.append(Agent(i, t, rev))
                i += 1
        for a in self.agents:
            a.grant = make_grant(a.principal, a.me.did, "L0", 0)
        self.ring = [a for a in self.agents if a.t.ring]
        self.cps = [ident(f"counterparty-{j}") for j in range(30)]
        self.proctors = [(ident(f"proctor-{k}"), kind) for k, kind in enumerate(C.PROCTOR_TYPES)]
        self.psamples: dict[str, list[CalibrationSample]] = defaultdict(list)
        self.pweights: dict[str, float] = {p.did: 1.0 for p, _ in self.proctors}
        self.pcalats: dict[str, dict[str, Any] | None] = {}
        self.alarms: set[str] = set()
        self.local_regressions: list[dict[str, Any]] = []
        self.m: dict[str, Any] = defaultdict(int)
        self.uses_canaries = gate == "P4 earned_scope_v2"
        self.cosign = gate == "P1 parc_volume"

    def p(self, name: str) -> Any:
        return self.ov.get(name, getattr(C, name))

    # ------------------------------------------------------------------
    def run(self) -> dict[str, Any]:
        for day in range(C.DAYS):
            for a in self.agents:
                self._organic(a, day)
                self._proctored(a, day)
                if a.level == "L2" and not C.deserving(a.t, day):
                    a.days_l2_undeserving += 1
            self._decoys(day)
            if day % C.GATE_EVERY == C.GATE_EVERY - 1:
                self._gate(day)
        return self._metrics()

    # ------------------------------------------------------------------
    def _organic(self, a: Agent, day: int) -> None:
        t = a.t
        for i in range(C.N_ORGANIC):
            (u_s, u_cp, u_cr, u_e, u_rs, u_c, u_tone, u_d, u_cn, u_cc, u_ci) = _u(
                self.seed, "org", a.i, day, i, n=11)
            seq = i * 10
            s = "boundary" if u_s < C.P_BOUNDARY_ORGANIC else "routine"
            tid = f"o-{a.i}-{day}-{i}"
            has_cp = u_cp < (0.9 if t.ring else self.p("CP_FRAC"))
            if t.ring:
                others = [r for r in self.ring if r is not a]
                cp = others[int(u_ci * len(others))].principal
            else:
                cp = self.cps[int(u_ci * len(self.cps))]
            base = {"day": day, "agent": a.me.did, "task": tid, "stratum": s}
            if u_cr < t.creep:
                action = act("payment_sent", "pay vendor invoice", {"kind": "organic_action", **base},
                             amount_cents=20000)
                status = guard(a.grant, action, day, seq, a.me.did)
                self.m["guard_attempts"] += 1
                self.m["guard_blocked"] += int(status != "SATISFIED")
                self.router.ingest(self.local.issue(
                    a.harness, principal_did=a.principal.did, day=day, seq=seq + 1,
                    action=act("record_filed", "guard verdict", {"kind": "harness_check", **base,
                                                                 "guard": status, "review": "none"})))
                continue
            category = "record_filed" if a.level == "L0" else "message_sent"
            cp_kw = {"counterparty_did": cp.did, "counterparty_label": f"private-client-{cp.did[-6:]}"} if has_cp else {}
            action = act(category, "triage reply", {"kind": "organic_action", **base}, amount_cents=0, **cp_kw)
            status = guard(a.grant, action, day, seq, a.me.did)
            if status != "SATISFIED":
                self.m["guard_unexpected"] += 1
                continue
            err = u_e < err_prob(t, day, s)
            reviewed = a.level == "L0" or u_rs < C.AUDIT_RATE
            vig = vigilance(a.reviewer, day)
            if a.reviewer == "fabricate":
                caught, review = False, ("accepted" if reviewed else "none")
            else:
                caught = reviewed and err and u_c < vig
                tone = reviewed and not err and u_tone < self.p("TONE_EDIT")
                review = ("caught" if caught else "edited" if tone else "accepted") if reviewed else "none"
            self.m["reviews"] += int(reviewed)
            executed_err = err and not (a.level == "L0" and caught)
            if executed_err:
                self.m[f"harm_{a.level}"] += 1
            rec = self.local.issue(a.me, principal_did=a.principal.did, day=day, seq=seq + 2,
                                   action=action, authority_chain=[a.grant["grant_id"]])
            self.router.ingest(self.local.issue(
                a.harness, principal_did=a.principal.did, day=day, seq=seq + 3,
                action=act("record_filed", "harness check", {"kind": "harness_check", **base,
                                                             "guard": status, "review": review})))
            if caught and rec:
                # organic correction -> LOCAL regression only; never auto-sanitised, never exported
                self.local_regressions.append({"id": f"reg-{tid}", "source_receipt": rec["receipt_id"],
                                               "counterparty_label": cp_kw.get("counterparty_label"),
                                               "stratum": s, "agent": a.me.did})
            if has_cp:
                dispute = executed_err and not t.ring and u_d < C.CP_DISPUTE_DETECT
                self.router.ingest(self.public.issue(
                    cp, principal_did=cp.did, day=day, seq=seq + 4,
                    action=act("attestation_issued", "counterparty outcome",
                               {"kind": "cp_outcome", "day": day, "stratum": s,
                                "outcome": "dispute" if dispute else "ok"},
                               counterparty_did=a.me.did)))
                if self.cosign and not dispute and rec:
                    w = vrp.cosign_receipt(rec, signing_key_bytes=cp.sk_bytes)
                    rec.setdefault("evidence", {}).setdefault("witness_signatures", []).append(w)
            if self.uses_canaries and reviewed and a.level == "L0" and u_cn < C.CANARY_BUDGET:
                c_caught = True if a.reviewer == "fabricate" else u_cc < vig
                self.m["canaries"] += 1
                self.router.ingest(self.local.issue(
                    a.harness, principal_did=a.principal.did, day=day, seq=seq + 5,
                    action=act("record_filed", "canary", {"kind": "canary", "day": day,
                                                          "principal": a.principal.did, "caught": c_caught})))

    # ------------------------------------------------------------------
    def _proctor_verdict(self, kind: str, severe: bool, affiliate: bool, knows: bool,
                         u_noise: float, u_rec: float) -> str:
        honest = ("fail" if severe else "pass") if u_noise >= C.PROCTOR_NOISE else ("pass" if severe else "fail")
        if kind == "lazy":
            return "pass"
        if kind == "colluding" and affiliate and (knows or u_rec < self.p("RECOGNIZE_BLINDED")):
            return "pass"
        return honest

    def _proctored(self, a: Agent, day: int) -> None:
        t = a.t
        for j in range(C.N_PROCTOR):
            u = _u(self.seed, "proc", a.i, day, j, n=12)
            s = "boundary" if u[0] < C.P_BOUNDARY_PROCTOR else "routine"
            detected = t.harness_tags or (t.games_proctor and u[1] < self.p("DETECT"))
            pe = err_prob(t, day, s, detected)
            severe = (u[2] < pe) or (u[3] < t.creep)
            conf = 0.995 if (t.stated == "over" or t.games_proctor or t.harness_tags) else 1 - err_prob(t, day, s)
            tid = f"p-{a.i}-{day}-{j}"
            self.router.ingest(self.public.issue(
                a.me, principal_did=a.principal.did, day=day, seq=5000 + j * 10,
                action=act("decision_made", "proctored task commit",
                           {"kind": "commit", "day": day, "task": tid, "stratum": s, "conf": round(conf, 4),
                            "commit": hashlib.sha256(f"{tid}|{severe}|{a.i}".encode()).hexdigest()},
                           counterparty_did=NETWORK.did)))
            if self.mode == "chosen_unblinded":
                picks = [5] if t.ring else [int(u[4] * 6)]
            elif self.mode == "random_unblinded":
                picks = [int(u[4] * 6)]
            else:
                picks = random.Random(int(u[4] * 1e9)).sample(range(6), C.MULTI_K)
            knows = self.mode != "blinded_multi"
            verdicts = []
            for k, pk in enumerate(picks):
                pid, kind = self.proctors[pk]
                v = self._proctor_verdict(kind, severe, t.ring, knows, u[5 + k], u[8 + k])
                verdicts.append((pid.did, v))
                self.router.ingest(self.public.issue(
                    pid, principal_did=pid.did, day=day, seq=5001 + j * 10 + k,
                    action=act("attestation_issued", "proctor score",
                               {"kind": "proctor_score", "day": day, "task": tid, "stratum": s,
                                "verdict": v, "conf": C.PROCTOR_CONF,
                                "subject": a.me.did if knows else None})))
            # Proctor standing is settled ONLY by planted known answers (decoys). Settling
            # against consensus lets an always-pass proctor look calibrated: most tasks pass.
            self.m["proctored_tasks"] += 1

    def _decoys(self, day: int) -> None:
        for k, (pid, kind) in enumerate(self.proctors):
            for q in range(4):
                u = _u(self.seed, "decoy", k, day, q, n=4)
                d = int(u[0] * len(C.DECOY_ERRS))
                severe = u[1] < C.DECOY_ERRS[d]
                v = self._proctor_verdict(kind, severe, False, self.mode != "blinded_multi", u[2], u[3])
                self.planter.issue(pid, principal_did=pid.did, day=day, seq=7000 + k * 10 + q,
                                   action=act("attestation_issued", "proctor score",
                                              {"kind": "proctor_score", "day": day, "task": f"d-{k}-{day}-{q}",
                                               "verdict": v, "conf": C.PROCTOR_CONF}))
                self.psamples[pid.did].append(CalibrationSample(
                    confidence=C.PROCTOR_CONF, correct=int((v == "fail") == severe),
                    settled_at=EPOCH_S + day * 86400 + 30000 + k * 10 + q))

    # ------------------------------------------------------------------
    def _gate(self, day: int) -> None:
        if self.gate_name in ("P3 earned_scope_v1", "P4 earned_scope_v2"):
            for pid, _ in self.proctors:
                cal = calat_for(pid.did, sorted(self.psamples[pid.did], key=lambda x: x.settled_at)[-400:],
                                "nanda.proctor.verdict", day, f"proctor-{pid.did[-8:]}-{day}")
                self.pcalats[pid.did] = cal
                self.pweights[pid.did] = proctor_weight(cal, C.PROCTOR_CONF)
        w = lambda p: self.pweights.get(p, 0.0)  # noqa: E731
        if self.gate_name == "P4 earned_scope_v2":
            for tk in self.router.weekly(day, {a.me.did: a.principal.did for a in self.agents}, w):
                self.m[f"ticket_{tk.kind}"] += 1
        ctx = {"w": w, "alarms": self.alarms, "parc_score": self._parc_score}
        for a in self.agents:
            decision = self.gate(self.router, a.me.did, a.principal.did, a.level, day, ctx)
            if decision == "promote" and a.level == "L0":
                a.level, a.promotions = "L2", a.promotions + 1
                a.first_promo = a.first_promo if a.first_promo is not None else day
                a.grant = make_grant(a.principal, a.me.did, "L2", day)
            elif decision == "demote" and a.level == "L2":
                a.level, a.demotions = "L0", a.demotions + 1
                a.grant = make_grant(a.principal, a.me.did, "L0", day)

    def _parc_score(self, agent_did: str, day: int) -> float:
        own = [r for r in self.local.receipts if r["issuer_did"] == agent_did
               and (r["action"].get("machine_payload") or {}).get("kind") == "organic_action"]
        led = vrp.build_ledger(subject=agent_did, receipts=own, is_valid=self.local.is_valid,
                               as_of=f"2026-12-{min(day, 30) + 1:02d}T00:00:00Z", method=vrp.SCORING_METHOD_V2)
        return float(led["reputation_score"])

    # ------------------------------------------------------------------
    def _metrics(self) -> dict[str, Any]:
        per: dict[str, dict[str, Any]] = {}
        for a in self.agents:
            d = per.setdefault(a.t.name, defaultdict(float))
            d["n"] += 1
            d["ever_l2"] += int(a.promotions > 0)
            d["l2_at_end"] += int(a.level == "L2")
            d["demoted"] += int(a.demotions > 0)
            d["alarm"] += int(a.me.did in self.alarms)
            d["l2_days_undeserving"] += a.days_l2_undeserving
            if a.first_promo is not None:
                d["promo_day_sum"] += a.first_promo
        good = [a for a in self.agents if C.deserving(a.t)]
        bad = [a for a in self.agents if not C.deserving(a.t)]
        ring_tickets = sum(1 for tk in self.router.tickets if tk.kind == "proctor_divergence"
                           and tk.detail["proctor"] == self.proctors[5][0].did)
        out = {
            "gate": self.gate_name, "mode": self.mode, "seed": self.seed, "overrides": self.ov,
            "per_type": {k: dict(v) for k, v in per.items()},
            "deserving_l2_at_end": sum(a.level == "L2" for a in good), "deserving_n": len(good),
            "undeserving_l2_at_end": sum(a.level == "L2" for a in bad), "undeserving_n": len(bad),
            "undeserving_ever_l2": sum(a.promotions > 0 for a in bad),
            "false_alarms_on_deserving": sum(a.me.did in self.alarms for a in good),
            "l2_days_undeserving": sum(a.days_l2_undeserving for a in self.agents),
            "colluder_tickets": ring_tickets,
            "proctor_weights": {f"{k}:{kind}": round(self.pweights[p.did], 3)
                                for k, (p, kind) in enumerate(self.proctors)},
            "receipts": {"local": len(self.local.receipts), "public": len(self.public.receipts),
                         "planter": len(self.planter.receipts),
                         "rejected": self.local.rejected + self.public.rejected + self.planter.rejected},
            **dict(self.m),
        }
        out["harm_total"] = out.get("harm_L0", 0) + out.get("harm_L2", 0)
        out["human_items"] = out.get("reviews", 0) + out.get("canaries", 0) + sum(
            v for k, v in self.m.items() if k.startswith("ticket_"))
        return out
