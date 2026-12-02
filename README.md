<!-- Generated from content.toml by scripts/build_readme.py. Edit content.toml, not this file. -->

<p align="center">
<img src="assets/hero.svg" width="100%" alt="The Internet of AI Agents. Built for agents that cannot assume the cloud is there. Research tracks: Agentic Web and Physical AI. Sharath Chandra · StellarMinds.ai. 2 research tracks, 6 Internet-Drafts on the IETF datatracker, 24 open-source libraries and tools.">
</p>

<p align="center">
<a href="#the-thesis">Thesis</a> ·
<a href="#track-1-agentic-web">Track 1: Agentic Web</a> ·
<a href="#track-2-physical-ai">Track 2: Physical AI</a> ·
<a href="#built-on">Libraries</a> ·
<a href="#internet-drafts">Internet-Drafts</a> ·
<a href="#contact">Contact</a>
</p>

## The thesis

The industry is scaling the Internet of Agents. But the mainstream narrative assumes reliable cloud connectivity, abundant compute, and low-stakes consumer tasks. The autonomous economy at the extreme edge — aerospace, defense, maritime, physical infrastructure — needs more: **cryptographic model governance**, **offline-capable identity**, **structural compliance**, **verifiable capability restriction**, **signed agency receipts under bounded delegated authority**, and **operator surfaces** that turn signed evidence into something a human can triage in real time. These libraries are the building blocks.

Each ships a **small, versioned Protocol surface** and a **public conformance suite**. Any backend — including proprietary ones — plugs in behind the same Protocol and proves compliance against the same public tests. Compliance is **mechanical, not declarative**: a runtime ships a signed [`sm-conformance`](https://github.com/Sharathvc23/sm-conformance) badge, re-verifiable offline by anyone holding the runtime's `did:key` — no service on the path, no vendor lock-in.

The research runs on **two tracks**: the **Agentic Web** and **Physical AI**. Every card below is work that exists today, with the proof attached. Select a card to open it.

## Track 1: Agentic Web

<p align="center">
<img src="assets/track-1-agentic-web.svg" width="100%" alt="Track 1 of 2: Agentic Web. Agents acting for people and businesses on the open web. 6 pieces of work, 4 Internet-Drafts.">
</p>

<p align="center">
<a href="https://thequilt.stellarminds.ai"><img src="assets/card-web-1-discovery.svg" width="49%" alt="Catch a directory that gives a wrong answer. Ask several independent sources, compare them, and keep a signed record of every disagreement. Proof: 2 IETF Internet-Drafts, Live demo, Open source, 624 tests."></a>
<a href="https://demodat.stellarminds.ai"><img src="assets/card-web-2-trust.svg" width="49%" alt="Prove what an agent did, and carry that proof anywhere. Signed receipts, signed grants and a reputation record that another network can check for itself. Proof: IETF Internet-Draft, 3 live demos, Open source, on PyPI."></a>
</p>

<p align="center">
<a href="https://act.stellarminds.ai"><img src="assets/card-web-3-continuity.svg" width="49%" alt="Replace an agent&#x27;s operator without losing its work. Unfinished work moves to the new operator and is accounted for, with evidence to download. Proof: IETF Internet-Draft, Live demo, Whitepaper, conformance kit."></a>
<a href="https://forget.stellarminds.ai"><img src="assets/card-web-4-forgetting.svg" width="49%" alt="Prove that a personal agent forgot. A receipt shows the item is gone. Built for personal agents, and the same idea works for a business. Proof: Live demo, Published on PyPI, Receipt checks in your browser."></a>
</p>

<p align="center">
<a href="https://admit.stellarminds.ai"><img src="assets/card-web-5-admission.svg" width="49%" alt="Check an agent before it reaches your systems. Each request is checked against the agent&#x27;s delegation at the door. Allowed or refused, it leaves a receipt. Proof: Live demo, Whitepaper, Conformance vectors."></a>
<a href="https://demo.crushnet.ai"><img src="assets/card-web-6-commerce.svg" width="49%" alt="Run a regulated commerce business with agents. Agents for the winery, the distributor, the customer and the buyer&#x27;s own assistant work one trade together, with a person in charge. Proof: Live demo, 12 scenarios, 4 roles, Sources shown at each step."></a>
</p>

## Track 2: Physical AI

<p align="center">
<img src="assets/track-2-physical-ai.svg" width="100%" alt="Track 2 of 2: Physical AI. Machines and devices in the physical world, where the network is not guaranteed. 4 pieces of work, 2 Internet-Drafts.">
</p>

<p align="center">
<a href="https://agentclock.ai"><img src="assets/card-phys-1-authority.svg" width="49%" alt="Keep authority when the network is gone. Named peers extend the permission a machine already holds, for a bounded time. Never wider. Proof: IETF Internet-Draft, Paper: Borrowed Time, Published on PyPI."></a>
<a href="https://calat.stellarminds.ai"><img src="assets/card-phys-2-standing.svg" width="49%" alt="Weigh each agent in a mesh by its proven record. Every vote carries a stated confidence and is weighed by how often that agent was right before. Proof: IETF Internet-Draft, Live demo, REST and MCP service."></a>
</p>

<p align="center">
<a href="https://astrocity.org"><img src="assets/card-phys-3-space.svg" width="49%" alt="Coordinate machines built by different makers. A simulated lunar city where rovers and habitats request services under delegated authority. Proof: Live site, Mission Control prototype, Agent API with docs."></a>
<a href="https://childmode.stellarminds.ai"><img src="assets/card-phys-4-hardware.svg" width="49%" alt="Safety and consent for devices people live with. Nandacube: one mind, any robot body. NANDA Lens: approval bound to what you saw. Child Mode: rules for talking toys. Proof: Child Mode: live site, Nandacube: prototype, NANDA Lens: prototype."></a>
</p>

---

## Built on

Four open libraries sit under both tracks. Each answers one question and works on its own.

| Library | The question it answers | Version | Demo |
|---|---|---|---|
| [`sm-arp`](https://github.com/Sharathvc23/sm-arp) | **Did it happen?** Signed, hash-chained receipts for each action an agent takes. | [![PyPI](https://img.shields.io/pypi/v/sm-arp?label=&color=2662d9)](https://pypi.org/project/sm-arp/) | [demo](https://demoarp.stellarminds.ai) |
| [`sm-dat`](https://github.com/Sharathvc23/sm-dat) | **Was it allowed?** A signed grant that bounds what an agent may do, for how long. | [![PyPI](https://img.shields.io/pypi/v/sm-dat?label=&color=2662d9)](https://pypi.org/project/sm-dat/) | [demo](https://demodat.stellarminds.ai) |
| [`sm-parc`](https://github.com/Sharathvc23/sm-parc) | **Is it trusted?** Reputation an agent can carry with it, recomputable by anyone. | [![PyPI](https://img.shields.io/pypi/v/sm-parc?label=&color=2662d9)](https://pypi.org/project/sm-parc/) | [demo](https://demoparc.stellarminds.ai) |
| [`sm-conformance`](https://github.com/Sharathvc23/sm-conformance) | **Is it honestly implemented?** Test suites any implementation can run, with a signed badge. | [![PyPI](https://img.shields.io/pypi/v/sm-conformance?label=&color=2662d9)](https://pypi.org/project/sm-conformance/) |  |

<details>
<summary><b>All open libraries and tools</b> (24 public repositories; 2,598 tests across 20 libraries)</summary>

<br>

Test counts as collected on each default branch between 17 November and 2 December 2026.

| Library | What it does | Tests | Install |
|---|---|:-:|---|
| **Receipts and authority** | | | |
| [`sm-arp`](https://github.com/Sharathvc23/sm-arp) | Per-action signed receipts, hash-chained | 246 | `pip install sm-arp` |
| [`sm-dat`](https://github.com/Sharathvc23/sm-dat) | Delegated authority token with recomputable verdicts | 198 | `pip install sm-dat` |
| [`sm-aae`](https://github.com/Sharathvc23/sm-aae) | Signed verdict issued before an action; refusals are recorded too | 39 | `pip install sm-aae` |
| [`sm-authority`](https://github.com/Sharathvc23/sm-authority) | Evidence that the party granting authority really controls the identity it names | 46 | `pip install sm-authority` |
| [`sm-provision`](https://github.com/Sharathvc23/sm-provision) | A bounded grant to write specific fields of a registry entry, and nothing else | 33 | `pip install sm-provision` |
| [`sm-oversight`](https://github.com/Sharathvc23/sm-oversight) | Verify an owner's or review panel's approval for one exact request before it runs | 34 | `pip install git+https://github.com/Sharathvc23/sm-oversight.git` |
| **Reputation and conformance** | | | |
| [`sm-parc`](https://github.com/Sharathvc23/sm-parc) | Portable agent reputation credential | 105 | `pip install sm-parc` |
| [`sm-conformance`](https://github.com/Sharathvc23/sm-conformance) | Signed conformance badges, checkable offline | 142 | `pip install sm-conformance` |
| **Discovery** | | | |
| [`sm-resolver`](https://github.com/Sharathvc23/sm-resolver) | Ask several sources the same question and compare the answers | 84 | `pip install sm-resolver` |
| [`sm-divergence`](https://github.com/Sharathvc23/sm-divergence) | Detect a directory that omits, alters or contradicts, with a signed record | 624 | `pip install sm-divergence` |
| **Agent communities** | | | |
| [`sm-bridge`](https://github.com/Sharathvc23/sm-bridge) | Registry endpoints and delta sync as a drop-in FastAPI router | 412 | `pip install sm-bridge` |
| [`sm-org-server`](https://github.com/Sharathvc23/sm-org-server) | Minimal home server for a community of agents | 148 | `pip install sm-org-server` |
| [`sm-org-agent`](https://github.com/Sharathvc23/sm-org-agent) | Agent-side identity and request signing | 64 | `pip install sm-org-agent` |
| **Safe execution** | | | |
| [`sm-airlock`](https://github.com/Sharathvc23/sm-airlock) | Deny-by-default plugin sandbox with signed manifests | 78 | `pip install git+https://github.com/Sharathvc23/sm-airlock.git` |
| [`sm-enclave`](https://github.com/Sharathvc23/sm-enclave) | Stage effects first, commit only the winner | 110 | `pip install git+https://github.com/Sharathvc23/sm-enclave.git` |
| **Model identity** | | | |
| [`sm-model-provenance`](https://github.com/Sharathvc23/sm-model-provenance) | Model identity record with no dependencies | 43 | `pip install git+https://github.com/Sharathvc23/sm-model-provenance.git` |
| [`sm-model-card`](https://github.com/Sharathvc23/sm-model-card) | Model card schema with a guarded lifecycle | 43 | `pip install git+https://github.com/Sharathvc23/sm-model-card.git` |
| **Operator screens (TypeScript, React)** | | | |
| [`sm-attest-viewer`](https://github.com/Sharathvc23/sm-attest-viewer) | Timeline of signed agent actions for a human reviewer | 69 | from source |
| [`sm-decision-inspector`](https://github.com/Sharathvc23/sm-decision-inspector) | Approve or deny workbench with an M-of-N signer roster | 45 | from source |
| [`sm-attest-auditor`](https://github.com/Sharathvc23/sm-attest-auditor) | Walk a chain of evidence backwards and verify inclusion in the browser | 35 | from source |
| **Runtime and tools** | | | |
| [`orrery-public`](https://github.com/Sharathvc23/orrery-public) | A platform for running an organisation of accountable AI agents |  | from source |
| [`town-notary`](https://github.com/Sharathvc23/town-notary) | Conformance-badge notary: offline verification and a public register |  | from source |
| [`nest-adapters`](https://github.com/Sharathvc23/nest-adapters) | Identity and receipt-based reputation plugins, backed by sm-arp |  | from source |
| [`pr-rubric-judge`](https://github.com/Sharathvc23/pr-rubric-judge) | Automated pull-request scoring from real CI evidence |  | from source |

</details>

**How every library is built**

- **Works offline.** Verification needs no service on the path, and nothing assumes the cloud is reachable.
- **One question each.** Use any library alone, or stack them.
- **Checkable, not declared.** Each ships a small versioned protocol and a public test suite. Any implementation proves itself by passing the same tests.
- **Few dependencies.** Core libraries keep to the Python standard library and a small set of cryptography packages.

---

## Internet-Drafts

Six individual Internet-Drafts on the [IETF datatracker](https://datatracker.ietf.org/person/Sharath%20Chandra).

| Track | Draft | Title |
|---|---|---|
| Agentic Web | [`draft-chandra-agent-registry-corroboration`](https://datatracker.ietf.org/doc/draft-chandra-agent-registry-corroboration/) | Multi-Source Corroboration for AI Agent Discovery |
| Agentic Web | [`draft-chandra-discovery-evidence-mapping`](https://datatracker.ietf.org/doc/draft-chandra-discovery-evidence-mapping/) | Preserving Verification Evidence Across Agent Discovery Formats |
| Agentic Web | [`draft-chandra-portable-evidence-local-trust`](https://datatracker.ietf.org/doc/draft-chandra-portable-evidence-local-trust/) | Portable Evidence, Local Trust: Trust Evaluation Across Federated Agent Networks |
| Agentic Web | [`draft-chandra-agent-sealed-admission`](https://datatracker.ietf.org/doc/draft-chandra-agent-sealed-admission/) | Provider-Sealed Admission Receipts for Agent Executor Replacement |
| Physical AI | [`draft-chandra-wimse-partition-tolerant-renewal`](https://datatracker.ietf.org/doc/draft-chandra-wimse-partition-tolerant-renewal/) | Extend-Only, Threshold-Attested Authority Renewal for Partitioned Agent Meshes |
| Physical AI | [`draft-chandra-nanda-calibration-attestation`](https://datatracker.ietf.org/doc/draft-chandra-nanda-calibration-attestation/) | Calibration Attestation for Autonomous Agent Meshes |

Papers and specifications: [agentclock.ai](https://agentclock.ai) · [thequilt.ai](https://thequilt.ai) · [verifeed.ai](https://verifeed.ai)

---

## Contact

**Sharath Chandra** · [StellarMinds.ai](https://stellarminds.ai) · [sharath@stellarminds.ai](mailto:sharath@stellarminds.ai) · [LinkedIn](https://www.linkedin.com/in/sharathvc23)

<sub>Personal research contributions, aligned with <a href="https://projectnanda.org">Project NANDA</a> standards.</sub>
