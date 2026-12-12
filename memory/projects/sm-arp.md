# sm-arp: Agency Receipt Protocol

**Also called:** ARP, "agency receipts", agencyreceipts.ai
**Repo:** github.com/Sharathvc23/sm-arp (MIT). Python + TypeScript SDK. ~792 tests.
**Analysed:** 2026-12-12, at commit 111f2bd

## What it is
An agent's signed statement about its own action on behalf of a principal: issuer_did, principal_did,
action, outcome, authority. Ed25519 over RFC 8785 JCS; SHA-256 hash chain per issuer.

## Covered
- Action record: 21 categories (purchase, payment, message, decision, data_shared, vote,
  commitment_*, attestation_*, authority_granted/revoked, other) + outcome
- Integrity: signatures, hash chain; IssuerLog refuses rewrite/fork/gap; AgencyLog (principal side)
- Delegated authority (arp/0.2): high-stakes actions must carry a principal-signed grant;
  expiry, revocation, scope checked
- Attestation (about actions): witness co-signatures (detached), counterparty cosign,
  task-acceptance/0.1 and evaluator attestations (0.9.0rc1 candidates)
- Trust: VRP recomputable reputation + behavioral_merkle_root; sm-parc for portability
- Replay/freshness: ±300 s live window + TTL seen-set
- Post-quantum: optional ML-DSA-65 hybrid with pinning
- Jurisdiction and accessibility fields (jurisdiction is issuer-asserted, not validated)
- Lineage, hashes only: prompt_lineage_hash, decision_trace_hash, tool_invocations
- Experimental task-status checkpoints, Merkle inclusion, monitor worker, peer fork evidence

## Gaps (not in ARP today)
- **Memory:** no write/recall/erase receipts. Deletion proof lives separately (forget.stellarminds.ai)
- **Runtime attestation:** no TEE/TPM quote; no model identity link to sm-model-provenance
- **ARP <-> AAE binding:** none (spec §16, §18). No key tie between AAE pubkey and ARP issuer_did
- **Observability:** no OpenTelemetry / W3C traceparent; tool-invocation join key is open (§18)
- **Rung 3:** no witnessed or transparency log, so equivocation across log copies (threat A5) is open
- Also open: selective disclosure, multi-principal actions, EU AI Act Art. 13 mapping

## Suggested order to close gaps
1. ARP <-> AAE binding (typed evidence.aae_envelope_hash + key-binding rule)
2. Trace context (signed traceparent/span id): "signed spans" next to OTel
3. Runtime + model attestation (evidence.runtime_attestation, model_ref)
4. Memory receipts (memory_written / memory_recalled / memory_erased, or evidence.memory_refs)
5. Rung-3 witnessed log (shared with sm-conformance transparency log)

## Key files
spec/arp/0.1/spec.md, spec/arp/0.2/spec.md, THREATMODEL.md, WHITEPAPER.md,
docs/task-assurance-roadmap.md, sm_arp/{receipts,vrp,cosign,pq,store}.py
