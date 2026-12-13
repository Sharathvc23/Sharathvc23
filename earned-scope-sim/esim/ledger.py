"""Thin layer over the real libraries.

* sm-arp   — every event in the world is an ARP receipt, signed and verified.
* sm-dat   — every organic action is checked against the agent's current grant.
* sm-calat — proctor standing and agent calibration are signed CalAts.
* sm-parc  — the exported credential is a PARC over proctor receipts only.

Nothing downstream (router, gate, verifier) reads simulation ground truth: it
reads receipts that verified when they were appended.
"""

from __future__ import annotations

import hashlib
from datetime import datetime, timedelta, timezone
from typing import Any

from sm_arp import Identity, build_action, chain_link, issue_receipt, verify_receipt
from sm_arp import vrp
from sm_calat.consume import vote_log_odds
from sm_calat.ece import CalibrationSample
from sm_calat.enclave.backend import resolve
from sm_calat.enclave.dev_backend import resolve_did_key_verifier
from sm_calat.enclave.key_ref import KeyRef
from sm_calat.enclave.settlement_coprocessor import issue_calat
from sm_calat.object_model import verify_calat
from sm_dat import build_grant, sign_grant, verify_grant

EPOCH = datetime(2026, 11, 1, tzinfo=timezone.utc)
EPOCH_S = int(EPOCH.timestamp())


def ts(day: int, seq: int = 0) -> str:
    return (EPOCH + timedelta(days=day, seconds=60 + seq)).strftime("%Y-%m-%dT%H:%M:%SZ")


def ident(label: str) -> Identity:
    """Deterministic identity from a public label (simulation keys, not secrets)."""
    return Identity(sk_bytes=hashlib.sha256(label.encode()).digest())


class ReceiptStore:
    """Append-only, verify-on-append. Keeps each issuer's hash chain."""

    def __init__(self, name: str) -> None:
        self.name = name
        self.receipts: list[dict[str, Any]] = []
        self.valid_ids: set[str] = set()
        self._heads: dict[str, str] = {}
        self.rejected = 0

    def issue(self, issuer: Identity, *, principal_did: str, action: dict[str, Any],
              day: int, seq: int, authority_chain: list[str] | None = None,
              evidence: dict[str, Any] | None = None) -> dict[str, Any] | None:
        r = issue_receipt(
            issuer, principal_did=principal_did, action=action, authority_chain=authority_chain,
            evidence=evidence, previous_receipt_hash=self._heads.get(issuer.did), issued_at=ts(day, seq),
        )
        return self.append(r)

    def append(self, r: dict[str, Any]) -> dict[str, Any] | None:
        if not verify_receipt(r).ok:
            self.rejected += 1
            return None
        self._heads[r["issuer_did"]] = chain_link(r)
        self.receipts.append(r)
        self.valid_ids.add(r["receipt_id"])
        return r

    def is_valid(self, r: dict[str, Any]) -> bool:
        return r.get("receipt_id") in self.valid_ids


def payload(r: dict[str, Any]) -> dict[str, Any]:
    return r["action"].get("machine_payload") or {}


def act(category: str, summary: str, mp: dict[str, Any], **kw: Any) -> dict[str, Any]:
    return build_action(category=category, human_summary=summary, machine_payload=mp, **kw)


# --- sm-dat ------------------------------------------------------------------

def make_grant(principal: Identity, agent_did: str, level: str, day: int) -> dict[str, Any]:
    cats = ["record_filed"] if level == "L0" else ["record_filed", "message_sent"]
    return sign_grant(principal, build_grant(
        grantee_did=agent_did, action_categories=cats, not_after="2027-12-31T00:00:00Z",
        not_before=ts(day, 0), issued_at=ts(day, 0),
        human_summary=f"inbox-triage playbook, level {level}",
        stateless={"amount_cents_per_action_max": 5000},
    ))


def guard(grant: dict[str, Any], action: dict[str, Any], day: int, seq: int, agent_did: str) -> str:
    return verify_grant(grant, action, ts(day, seq), agent_did=agent_did).status


# --- sm-calat ----------------------------------------------------------------

NETWORK = ident("earned-scope proctor network")  # aggregates blinded proctor verdicts
_CALAT_BACKEND = resolve(KeyRef.dev("earned-scope proctor network"))
CALAT_ISS = _CALAT_BACKEND.did()


def calat_for(sub: str, samples: list[CalibrationSample], prc: str, day: int, aid: str) -> dict[str, Any] | None:
    if len(samples) < 5:
        return None
    iat = EPOCH_S + day * 86400 + 86000
    issued = issue_calat(
        samples, backend=_CALAT_BACKEND, aid=aid, sub=sub, iss_kid=f"{CALAT_ISS}#k1",
        iat=iat, exp=iat + 30 * 86400, prc=prc, win_t0=EPOCH_S, win_t1=iat, half_life=0,
    )
    res = verify_calat(issued.calat, now=iat + 10, authenticated_sub=sub, expected_prc=prc,
                       accepted_issuers=frozenset({CALAT_ISS}), resolve_verifier=resolve_did_key_verifier)
    return issued.calat if res.ok else None


def proctor_weight(calat: dict[str, Any] | None, stated: float) -> float:
    """Weight of a proctor verdict: log-odds of its record-recalibrated confidence."""
    return vote_log_odds(calat, stated)


__all__ = [
    "Identity", "ReceiptStore", "payload", "act", "ident", "ts", "make_grant", "guard",
    "calat_for", "proctor_weight", "CalibrationSample", "vrp", "CALAT_ISS", "NETWORK",
]
