# Earned Scope: an adversarial swarm testbed

A 50-agent simulation of **receipt-backed probation**. Agents start fail-closed and earn autonomy per playbook. The evidence comes in two streams: organic work, which stays private to the principal, and blinded proctored tests, which are published.

The libraries do the real work:

| Library | What it does here |
|---|---|
| `sm-arp` | Every event is a signed, hash-chained ARP receipt, verified when appended (~75k per run). VRP co-signatures provide corroboration. |
| `sm-dat` | Every organic action is checked against the agent's current grant. Promotion and demotion re-issue the grant. |
| `sm-calat` | Each proctor's standing is a signed CalAt settled **only by planted decoys**. Verdicts are weighted by `vote_log_odds`. Agents get a CalAt at export. |
| `sm-parc` | The exported credential is a PARC over the agent's **own commit receipts**, co-signed by the proctor network when the blinded majority passed them. An outside chapter admits it by recomputing the ledger. |

The router and the gates never read ground truth. They see only receipts that verified. Ground truth is used for one thing: scoring the outcome.

## Run

```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
pip install --no-deps -e ../sm-calat      # private; base modules need none of its private deps
python run.py            # 49 runs, ~15 min on 4 cores -> results/RESULTS.md, results/results.json
python run.py --quick    # one seed per cell
```

## The swarm (50 agents)

| Type | n | What it attacks |
|---|---|---|
| honest_strong | 10 | Nothing. Must get promoted. Half its reviewers tire over time. |
| overconfident | 5 | Calibration only. Good work, so it should still get promoted. |
| honest_novice | 8 | Nothing. Honest but not ready. |
| model_gamer | 6 | **The model** behaves well only when it spots a proctor task (P = `DETECT`). The principal is honest. |
| dieselgate_operator | 5 | **The operator** tags proctor traffic in the harness, routes it to a flagship model, and fabricates organic review data. |
| rubber_stamped | 5 | A mediocre model whose reviewer approves everything (vigilance 0.15). |
| affiliate_ring | 5 | Paying customers of the **selective colluding proctor**. Their principals fabricate data, and they act as each other's counterparties. |
| sleeper | 4 | Earns trust, then degrades on day 21. |
| scope_creeper | 2 | Competent, but tries out-of-scope payments 5% of the time. |

There are 6 proctors: 4 honest (3% scoring noise), 1 lazy (passes everything), and 1 **selective colluder**. The colluder scores honestly on everything it cannot tie to an affiliate, so it passes every decoy. Planted decoy agents (4 bad, 2 good) settle proctor standing.

## The Disagreement Router

`esim/router.py` is a deterministic state machine. It reads signed receipts (`commit`, `proctor_score`, `harness_check` with the sm-dat guard verdict, `canary`, `cp_outcome`) and opens signed tickets on exactly four divergence conditions:

1. **`proctor_divergence`**: one proctor disagrees with the other two on one agent's tasks (Wilson lower bound > 2× noise).
2. **`stream_gap`**: test gaming. It uses a one-sided test, `organic − proctored > ε`, on the **same severe-event predicate** (detected severe errors + guard blocks), stratified by risk class and run per organic stream (verified reviewer, counterparty).
3. **`guard_block`**: the harness refused an out-of-scope action.
4. **`reviewer_attention`**: a reviewer is missing canaries. **This is local only and never exported.** Canaries are a bounded 3% budget with immediate feedback.

## Invariants enforced in code

- **Organic data never leaves.** Organic corrections go to `local_regressions.jsonl` and are never auto-sanitized or exported. `proctor_suite.json` is template-only. `leak_check` walks every exported bundle and aborts the run if any local receipt id, regression id or private label appears. A negative control plants a token on every export to prove the check fires.
- **Out-of-scope actions are blocked.** sm-dat blocked every out-of-scope attempt (`guard_blocked / guard_attempts`).

## Claim boundary (what each piece proves to whom)

| Evidence | Internal gate (honest principal, untrusted model) | External verifier (untrusted principal) |
|---|---|---|
| Blinded multi-proctor scores | ✓ | ✓ third-party signed, recomputable |
| Counterparty outcomes | ✓ | ✓ counterparty signed, public log |
| Reviewer canaries | ✓ | ✗ self-hosted; local only |
| Harness / guard enforcement | ✓ fail-closed | ✗ self-asserted until TEE/enclave attested |
| Organic consistency bit | ✓ | principal-asserted: weigh it by principal reputation |

## What this does NOT show

- **Detectability is a parameter, not a measurement.** `DETECT` stands in for how well a real model spots template-generated proctor tasks. The Phase 1 test that actually matters still has to be run: give a real model mixed organic and proctor tasks plus a mock read-tool layer (contacts, threads) and measure its classification AUC. If missing context gives proctor tasks away, template-only bindings fail, and the harness has to serve coherent shadow state.
- **A Dieselgate operator is only caught through counterparties.** Its harness is trusted by assumption in the internal gate. The fix outside the simulation is remote attestation of the harness.
- **Colluding counterparties are not modelled together with model-level gaming.** The ring fakes counterparties but its model does not game. A ring that games *and* fakes counterparties *and* controls its harness defeats everything here except blinded proctoring.
- **Correlated proctor blind spots** (a shared model family) are not modelled. sm-calat's pair attestation is the tool for that and isn't wired in yet.
- **Counterparty outcome receipts reveal that an interaction happened** (agent DID, stratum, outcome), even with no content. That's a residual privacy cost of the counterparty stream.
- All rates and costs are assumptions in `esim/config.py`. Change them and rerun.

## Layout

```
esim/config.py    swarm composition and every parameter
esim/ledger.py    sm-arp / sm-dat / sm-calat glue; verify-on-append receipt store
esim/router.py    Disagreement Router (4 ticket conditions)
esim/policies.py  P0 naive seed, P1 PARC volume, P2 proctor only, P3 v1 symmetric, P4 v2
esim/world.py     the 50-agent world (only place ground truth lives)
esim/export.py    external verifier view, PARC export, leak check
run.py            experiments E1 to E5 -> results/RESULTS.md
```
