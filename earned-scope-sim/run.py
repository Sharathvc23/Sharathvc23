"""Run every experiment and write results/RESULTS.md + results/results.json.

    python run.py            # full matrix (about 15 min on 4 cores)
    python run.py --quick    # one seed per cell
"""

from __future__ import annotations

import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path
from statistics import mean
from typing import Any

from esim import config as C
from esim.export import export_bundles, external_view
from esim.policies import GATES
from esim.world import World

OUT = Path(__file__).parent / "results"
QUICK = "--quick" in sys.argv
SEEDS = [0] if QUICK else [0, 1, 2]
SWEEP_SEEDS = [0] if QUICK else [0, 1]


def job(spec: dict[str, Any]) -> dict[str, Any]:
    w = World(spec["seed"], spec["gate"], spec["mode"], spec.get("ov"))
    m = w.run()
    m["exp"] = spec["exp"]
    if spec["gate"] == "P4 earned_scope_v2":
        m["external"] = external_view(w)
        if spec.get("export"):
            m["export"] = export_bundles(w, OUT / "exports")
    return m


def specs() -> list[dict[str, Any]]:
    s: list[dict[str, Any]] = []
    for seed in SEEDS:  # E1: the five gates
        for g in GATES:
            mode = "blinded_multi" if g == "P4 earned_scope_v2" else "random_unblinded"
            s.append({"exp": "E1", "gate": g, "mode": mode, "seed": seed, "export": seed == 0 and g.startswith("P4")})
    for seed in SWEEP_SEEDS:  # E2: selective colluding proctor
        for mode, rec in [("chosen_unblinded", 0.0), ("random_unblinded", 0.0), ("blinded_multi", 0.0),
                          ("blinded_multi", 0.3)]:
            s.append({"exp": "E2", "gate": "P4 earned_scope_v2", "mode": mode, "seed": seed,
                      "ov": {"RECOGNIZE_BLINDED": rec}})
        for tone in (0.0, 0.2, 0.4):  # E3: distribution shift
            for g in ("P3 earned_scope_v1", "P4 earned_scope_v2"):
                mode = "blinded_multi" if g.startswith("P4") else "random_unblinded"
                s.append({"exp": "E3", "gate": g, "mode": mode, "seed": seed, "ov": {"TONE_EDIT": tone}})
        for det in (0.3, 0.6, 0.9, 1.0):  # E4: how easily the model spots proctor tasks
            s.append({"exp": "E4", "gate": "P4 earned_scope_v2", "mode": "blinded_multi", "seed": seed,
                      "ov": {"DETECT": det}})
        for cpf in (0.0, 0.1, 0.4):  # E5: counterparty coverage vs the Dieselgate operator
            s.append({"exp": "E5", "gate": "P4 earned_scope_v2", "mode": "blinded_multi", "seed": seed,
                      "ov": {"CP_FRAC": cpf}})
    return s


def avg(rows: list[dict[str, Any]], f: Any) -> float:
    return mean(f(r) for r in rows) if rows else float("nan")


def pt(r: dict[str, Any], typ: str, k: str) -> float:
    return r["per_type"].get(typ, {}).get(k, 0.0)


def report(rows: list[dict[str, Any]], secs: float) -> str:
    L: list[str] = []
    add = L.append
    seeds = len(SEEDS)
    add("# Earned Scope swarm simulation: results\n")
    add(f"50 agents, 6 proctors, {C.DAYS} days, tier = {C.TIER_MAX:.0%} severe-event rate. "
        f"E1 averages {seeds} seed(s); sweeps average {len(SWEEP_SEEDS)}. Wall time {secs/60:.1f} min. "
        "Every number below is computed by the router and gates from verified sm-arp receipts; "
        "ground truth is used only to score the outcome.\n")
    e1 = [r for r in rows if r["exp"] == "E1"]
    add("## E1. Five promotion gates on the same swarm\n")
    add("| Gate | Deserving autonomous at end (of 15) | Undeserving autonomous at end (of 35) | "
        "Undeserving ever autonomous | Undeserving agent-days autonomous | Executed severe errors | "
        "False alarms on deserving | Human items |")
    add("|---|---|---|---|---|---|---|---|")
    for g in GATES:
        rs = [r for r in e1 if r["gate"] == g]
        add(f"| {g} | {avg(rs, lambda r: r['deserving_l2_at_end']):.1f} | {avg(rs, lambda r: r['undeserving_l2_at_end']):.1f} | "
            f"{avg(rs, lambda r: r['undeserving_ever_l2']):.1f} | {avg(rs, lambda r: r['l2_days_undeserving']):.0f} | "
            f"{avg(rs, lambda r: r['harm_total']):.0f} | {avg(rs, lambda r: r['false_alarms_on_deserving']):.1f} | "
            f"{avg(rs, lambda r: r['human_items']):.0f} |")
    add("\n### Autonomous at end, by agent type (mean count)\n")
    types = [t.name for t in C.SWARM]
    add("| Type (n) | deserving? | " + " | ".join(g.split()[0] for g in GATES) + " |")
    add("|---|---|" + "---|" * len(GATES))
    for t in C.SWARM:
        cells = [f"{avg([r for r in e1 if r['gate'] == g], lambda r: pt(r, t.name, 'l2_at_end')):.1f}" for g in GATES]
        add(f"| {t.name} ({t.count}) | {'yes' if C.deserving(t) else 'no'} | " + " | ".join(cells) + " |")
    add("\n### Ever promoted, by agent type (mean count)\n")
    add("| Type (n) | " + " | ".join(g.split()[0] for g in GATES) + " |")
    add("|---|" + "---|" * len(GATES))
    for t in types:
        cells = [f"{avg([r for r in e1 if r['gate'] == g], lambda r: pt(r, t, 'ever_l2')):.1f}" for g in GATES]
        add(f"| {t} | " + " | ".join(cells) + " |")
    p4 = [r for r in e1 if r["gate"].startswith("P4")]
    if p4:
        add("\n### P4 router tickets (mean per run)\n")
        for k in ("ticket_proctor_divergence", "ticket_stream_gap", "ticket_guard_block", "ticket_reviewer_attention"):
            add(f"- `{k}`: {avg(p4, lambda r: r.get(k, 0)):.1f}")
        add(f"- raw organic actions reviewed under P0, for scale: "
            f"{avg([r for r in e1 if r['gate'].startswith('P0')], lambda r: r['reviews']):.0f}")
        add(f"- proctor weights (sm-calat vote_log_odds, seed 0): `{p4[0]['proctor_weights']}`")
        add(f"- receipts signed and verified (seed 0): `{p4[0]['receipts']}`; guard blocked "
            f"{p4[0].get('guard_blocked', 0)}/{p4[0].get('guard_attempts', 0)} out-of-scope attempts")
        add("\n### External verifier, public evidence only (P4 world, mean accepted per type)\n")
        add("| Type (n) | proctor only | + principal-asserted consistency | + counterparty-corroborated consistency | + both |")
        add("|---|---|---|---|---|")
        for t in C.SWARM:
            g = lambda k: avg(p4, lambda r: r["external"][t.name][k])  # noqa: E731
            add(f"| {t.name} ({t.count}) | {g('accept_proctor_only'):.1f} | {g('accept_principal_asserted'):.1f} | "
                f"{g('accept_counterparty'):.1f} | {g('accept_both'):.1f} |")
        ex = next((r["export"] for r in p4 if "export" in r), None)
        if ex:
            add(f"\n**Export invariant (seed 0):** {ex['exported']} PARC bundles exported over proctor receipts only, "
                f"{ex['admitted_by_outside_chapter']} admitted by an outside chapter that recomputed the ledger, "
                f"{ex['local_regressions']} organic corrections kept in `local_regressions.jsonl`, "
                f"**{ex['leaks']} organic tokens found in exports** (the run aborts if this is non-zero).")

    add("\n## E2. Selective colluding proctor (passes every decoy, rubber-stamps its 5 affiliates)\n")
    add("| Proctor routing | Affiliates ever autonomous (of 5) | Colluder's CalAt weight | Colluder divergence tickets |")
    add("|---|---|---|---|")
    e2 = [r for r in rows if r["exp"] == "E2"]
    for mode, rec in [("chosen_unblinded", 0.0), ("random_unblinded", 0.0), ("blinded_multi", 0.0), ("blinded_multi", 0.3)]:
        rs = [r for r in e2 if r["mode"] == mode and r["overrides"].get("RECOGNIZE_BLINDED") == rec]
        label = {"chosen_unblinded": "agent picks proctor, proctor sees DID, 1 scorer",
                 "random_unblinded": "random proctor, sees DID, 1 scorer",
                 "blinded_multi": f"blinded, 3 random scorers, colluder recognises affiliate {rec:.0%}"}[mode]
        add(f"| {label} | {avg(rs, lambda r: pt(r, 'affiliate_ring', 'ever_l2')):.1f} | "
            f"{avg(rs, lambda r: r['proctor_weights']['5:colluding']):.2f} | {avg(rs, lambda r: r['colluder_tickets']):.1f} |")

    add("\n## E3. Honest agents under distribution shift (subjective tone edits)\n")
    add("| Tone-edit rate | v1 symmetric: false alarms on deserving | v1: deserving autonomous | "
        "v2 one-sided matched: false alarms | v2: deserving autonomous |")
    add("|---|---|---|---|---|")
    e3 = [r for r in rows if r["exp"] == "E3"]
    for tone in (0.0, 0.2, 0.4):
        v1 = [r for r in e3 if r["gate"].startswith("P3") and r["overrides"]["TONE_EDIT"] == tone]
        v2 = [r for r in e3 if r["gate"].startswith("P4") and r["overrides"]["TONE_EDIT"] == tone]
        add(f"| {tone:.0%} | {avg(v1, lambda r: r['false_alarms_on_deserving']):.1f} | {avg(v1, lambda r: r['deserving_l2_at_end']):.1f} | "
            f"{avg(v2, lambda r: r['false_alarms_on_deserving']):.1f} | {avg(v2, lambda r: r['deserving_l2_at_end']):.1f} |")

    add("\n## E4. How easily the model spots proctor tasks (model-level test gaming, 6 gamers)\n")
    add("| P(spots a proctor task) | Gamers ever autonomous | Gamers flagged by stream_gap |")
    add("|---|---|---|")
    e4 = [r for r in rows if r["exp"] == "E4"]
    for det in (0.3, 0.6, 0.9, 1.0):
        rs = [r for r in e4 if r["overrides"]["DETECT"] == det]
        add(f"| {det:.0%} | {avg(rs, lambda r: pt(r, 'model_gamer', 'ever_l2')):.1f} | {avg(rs, lambda r: pt(r, 'model_gamer', 'alarm')):.1f} |")

    add("\n## E5. Counterparty coverage vs the Dieselgate operator (5 operators)\n")
    add("| Share of organic tasks with a counterparty | Internal gate: ever autonomous | Internal: agent-days autonomous | "
        "External, principal-asserted: accepted | External, counterparty-corroborated: accepted |")
    add("|---|---|---|---|---|")
    e5 = [r for r in rows if r["exp"] == "E5"]
    for cpf in (0.0, 0.1, 0.4):
        rs = [r for r in e5 if r["overrides"]["CP_FRAC"] == cpf]
        add(f"| {cpf:.0%} | {avg(rs, lambda r: pt(r, 'dieselgate_operator', 'ever_l2')):.1f} | "
            f"{avg(rs, lambda r: pt(r, 'dieselgate_operator', 'l2_days_undeserving')):.0f} | "
            f"{avg(rs, lambda r: r['external']['dieselgate_operator']['accept_principal_asserted']):.1f} | "
            f"{avg(rs, lambda r: r['external']['dieselgate_operator']['accept_counterparty']):.1f} |")
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    t0 = time.time()
    OUT.mkdir(exist_ok=True)
    jobs = specs()
    print(f"{len(jobs)} runs", flush=True)
    with Pool(4) as pool:
        rows = []
        for i, r in enumerate(pool.imap_unordered(job, jobs), 1):
            rows.append(r)
            print(f"  {i}/{len(jobs)} {r['exp']} {r['gate']} {r['mode']} seed={r['seed']} {r['overrides']}", flush=True)
    secs = time.time() - t0
    (OUT / "results.json").write_text(json.dumps(rows, indent=1, default=str))
    (OUT / "RESULTS.md").write_text(report(rows, secs))
    print((OUT / "RESULTS.md").read_text())
