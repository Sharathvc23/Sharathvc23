# Glossary

## Acronyms
| Term | Meaning | Context |
|------|---------|---------|
| ARP | Agency Receipt Protocol | `sm-arp`, post-action signed receipts. Wire versions arp/0.1, arp/0.2 |
| AAE | Attested Action Envelope | `sm-aae`, pre-action verdict. Not yet bound to ARP (spec §16) |
| DAT | Delegated Authority Token | `sm-dat`, scoped and time-bounded grant |
| PARC | Portable agent reputation credential | `sm-parc` |
| VRP | Verifiable Receipts Profile | `sm_arp.vrp`, reputation scoring (sm-rep/0.3 opt-in) |
| JCS | JSON Canonicalization Scheme | RFC 8785, ARP's signing canonical form |
| ML-DSA | Post-quantum signature (FIPS 204) | Optional hybrid signature in ARP |
| TCB | Trusted computing base | Used in THREATMODEL.md |
| NANDA | Project NANDA | Standards body the work aligns with |

## Library map (one question each)
| Library | Question |
|---------|----------|
| sm-arp | Did it happen? |
| sm-dat | Was it allowed? |
| sm-parc | Is it trusted? |
| sm-conformance | Is it honestly implemented? (signed badge, offline-checkable) |
| sm-aae | Was it permitted, before acting? |
| sm-model-provenance | Which model? (not linked into ARP yet) |
