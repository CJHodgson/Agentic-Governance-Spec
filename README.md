# Agentic Governance Layer — Open Specification

**A technology-agnostic open specification for governing AI agent systems operating under the UK Data (Use and Access) Act 2025, UK GDPR, and EU AI Act — with a sovereignty-native reference implementation.**

> **Regulatory note (updated April 2026):** The EU AI Act high-risk enforcement deadline has moved to December 2027 under the Digital Omnibus package. The DUAA is already in force. This specification treats the DUAA as the primary near-term regulatory driver and the EU AI Act as the medium-term destination. See the roadmap section for implications.

Status: Open specification — v0.1 draft, April 2026
Maintainer: LGT.io
Contributions: Welcome — see CONTRIBUTING.md
Licence: Apache 2.0

---

## What this is — thirty second read

This specification defines a **governance layer for autonomous AI agents** — the component that sits between an agent and the systems it acts on, and decides whether the agent is permitted to proceed.

When an agent is about to take an action — write a record, send a communication, execute a transaction, modify a system — the governance layer intercepts it before it happens. It checks whether the action is compatible with the purpose for which the underlying data was collected. It scores how reversible the action is. It authorises low-risk actions automatically, escalates ambiguous ones to a human, and refuses actions that exceed the confidence threshold for the risk involved. It records every decision — what the agent proposed, what evidence supported it, what was allowed or refused, and why — in an audit trail whose integrity strength is itself a deployment-time, customer-selected choice, recorded as part of the permanent record.

**The business case is straightforward.** Enterprises that deploy AI agents without this layer are accumulating silent liability — actions taken on data that cannot be justified under current UK law, audit trails that do not exist or cannot be trusted, and no mechanism to demonstrate human oversight when regulators or customers ask for it. The governance layer turns agent deployment from a legal liability into a defensible, auditable, commercially viable operation.

**What it is not.** This is not a model safety layer. It does not evaluate whether an AI model is aligned or safe in general — that is a different and prior problem. It governs what a deployed agent is permitted to do in a specific operational context, against specific systems, with specific data. It operates at runtime, not at training time.

**Relationship to other frameworks.** Runtime-security toolkits for agents address policy enforcement, zero-trust identity and the risks listed in the OWASP Top 10 for Agentic Applications. Such toolkits and this specification are complementary: a security toolkit asks "is this action permitted under our security policies?" This specification asks "is this action lawful under UK and EU data regulation, and can we prove it?" An enterprise deploying agents in regulated UK or EU environments needs both. Security toolkits are not generally designed to meet the sovereignty requirements that UK and EU regulated enterprise procurement now demands — see the sovereignty constraint below.

*New to the specification? [WORKED_EXAMPLE.md](WORKED_EXAMPLE.md) takes one invented agent action through all five layers, with a second variant that is escalated to a person, and three exercises. [STANDARDS_ALIGNMENT.md](STANDARDS_ALIGNMENT.md) opens with a table of the layers against the EU AI Act, the DUAA and ICO guidance, the NIST AI RMF and ISO/IEC 42001.*

*If you want the full technical architecture, compliance mappings, and open problems, continue reading. If you want to contribute or evaluate this for implementation, see CONTRIBUTING.md.*

---

## Why this exists

Enterprises deploying AI agents in the UK and EU face a specific and underappreciated problem.

The regulatory frameworks that govern data use and AI systems — the UK Data (Use and Access) Act 2025 (DUAA), UK GDPR, and the EU AI Act (full enforcement from December 2027) — were designed with deterministic software in mind. A system with a fixed purpose, a defined input, a predictable output. Compliance was a matter of documenting what the system did and why.

Agentic AI systems break this model fundamentally. An agent does not have a fixed purpose. It reasons across available data, selects actions from a dynamic action space, and produces outcomes that depend on the state of the systems it touches and the decisions of other agents operating in parallel. In a multi-agent environment, purpose evolves non-linearly. Data collected for Purpose A is reused in the course of completing a task that serves Purpose B — not through a deliberate design decision but as an emergent property of the agent's reasoning.

The DUAA's shift from "prove you are permitted" to "acceptable unless proven harmful" sounds like it creates headroom. In practice, for agentic systems, it creates silent compounding liability. The moment an agent chain produces a harmful outcome, the organisation must demonstrate retroactively that every data reuse across every agent hop was compatible with the original collection purpose. In most current deployments, that demonstration is impossible.

The EU AI Act remains a significant governance driver, though its enforcement timeline has shifted. Under the Digital Omnibus on AI (Regulation (EU) 2026/1744), the high-risk AI system deadline moved from August 2026 to December 2027, with AI embedded in medical devices moving to August 2028. This is not straightforward breathing room. Article 111's non-retroactivity clause means any high-risk AI system placed on the market before the deadline is exempt from the Act unless substantially modified afterward — creating a two-tier market in which organisations that deployed governance-first face competitors who did not, now operating under different rules indefinitely. The Act's requirements remain the destination: automated audit trails, documented governance processes, incident reporting, penalties up to 3% of global annual revenue. The deadline has moved. The architecture has not.

The two-tier market creates an immediate fourth forcing function that the delay itself generates. Agents do not respect regulatory tiers. A Tier 1 system — compliant, governed, with full audit trail and purpose compatibility assessment — will inevitably receive actions from Tier 2 systems that were deployed before the deadline and are exempt from governance requirements. Those Tier 2 systems produce no dependable unit, no reliance-ready output, no certifiable formation event. The Tier 1 system receives an action from an ungoverned domain and must decide whether to act on it.

This is the cross-tier interaction problem. It cannot be solved by the Tier 2 system — that system has no governance requirement. It can only be solved by the Tier 1 system's governance layer, which must treat every incoming action from an ungoverned domain as unverified at the point of receipt. The reconstruction tax — the repeated cost of rebuilding confidence in a prior act that arrived without dependable provenance — falls entirely on the compliant organisation, not on the one that avoided compliance. The EU AI Act delay was intended to reduce governance urgency. The cross-tier interaction problem reverses that logic: for any Tier 1 enterprise operating in a mixed environment — which is every enterprise for the foreseeable future — the governance layer is more urgent now, not less.

Every major platform vendor has built governance tooling that addresses this from within their own platform boundaries. None provides a vendor-neutral layer that operates across heterogeneous legacy estates, scores action reversibility before execution, or maintains the cross-era system contract awareness that heterogeneous deployments require.

This specification defines that layer.

---

## The core insight

The governance gap in agentic AI is not a detection problem. It is an authorisation problem.

Current approaches ask: *do I trust this agent?* They answer with identity controls, permission policies, and audit logs. This is necessary but insufficient. In a system where agent reasoning is non-deterministic and agent actions cross multiple systems with different consistency contracts, trusting the agent is not a meaningful guarantee of outcome quality.

The right question is: *do I trust this outcome, given the evidence?*

This shift — from agent trust to evidence trust — is the foundational principle of this specification. It was articulated clearly by practitioners building autonomous security agents in production, and it maps directly onto what the DUAA and EU AI Act require: not that you trust your agents, but that you can demonstrate, for any given action, the evidence that authorised it, the purpose it served, and the mechanism by which it could be reversed or remediated if wrong.

The governance layer this specification defines is the infrastructure that makes that demonstration possible — in real time, not retrospectively.

---

## The sovereignty constraint

This specification is technology-agnostic in its interface definitions. Any conformant substrate may be used. However, for regulated UK and EU enterprise deployments, a sovereignty constraint applies at the specification level — not as an implementation preference but as a compliance requirement derived from current law.

**The CLOUD Act exposure problem:** Under the US CLOUD Act, US-domiciled technology companies can be compelled to produce data held on behalf of their customers, regardless of where that data is physically located. A governance layer substrate provided by, or incorporating IP from, a US-domiciled entity creates compellable access risk for the governance record — the most sensitive artefact in a regulated enterprise's data estate. This is not a contractual problem that can be solved by data processing agreements or bring-your-own-key architectures. It follows corporate nationality, not server location.

**The DORA operational resilience requirement:** Under DORA (Digital Operational Resilience Act), regulated financial entities must demonstrate that critical functions can continue if a third-party technology provider becomes unavailable. A governance layer substrate that requires a runtime connection to vendor-operated infrastructure fails this test for any deployment where governance is a critical function — which it is, by definition, for any regulated enterprise.

**The DUAA data controller question:** The governance record is personal data under the DUAA. The entity that determines how it is processed is the data controller. A governance layer substrate where the vendor holds, processes, or has compellable access to governance records creates a data controller ambiguity that is structurally untenable for regulated UK enterprises.

**The practical implication for substrate selection:** Conformant implementations for regulated UK and EU enterprise deployments should use substrates that are:
- Deployable on customer-controlled infrastructure with no required runtime connection to vendor-operated services
- Domiciled outside US CLOUD Act jurisdiction (UK, EU, or other non-compellable domicile)
- Self-contained: the governance artifact is a file the customer holds, not a record in a vendor database

These constraints do not restrict the specification's technology-agnostic posture. They define the compliance context within which substrate selection for regulated deployments must be made. Implementations for non-regulated contexts are not subject to these constraints.

The reference implementation (truc — see below) is built to satisfy these constraints by design, not by configuration.

---

## The five-layer architecture

The complete governance architecture for agentic systems comprises five components. Each has been validated independently by practitioners and researchers. This specification defines the interfaces between them.

### Layer 1 — Data substrate

**What it does:** Provides every agent and every governance component with continuously updated, governed, lineage-tracked data across the full enterprise estate — including legacy systems.

**Why it matters for compliance:** DUAA purpose limitation requires that data reuse be assessed against the original collection purpose. That assessment requires knowing where data came from, how it was transformed, and what it means in context. Without a governed data substrate with full lineage, purpose compatibility assessment is guesswork.

**Interface this layer must expose:**
- Data lineage API: for any data item, return its origin system, collection purpose, transformation history, and current governance status
- Streaming event feed: real-time notification when data relevant to active agent workflows changes
- Cross-system identity resolution: canonical identifier for entities that appear under different identifiers in different systems

**Prior art:** Enterprise data-streaming and data-platform products announced in 2026 represent the current state of the art for this layer at enterprise scale.

---

### Layer 2 — Decision context

**What it does:** Maintains a persistent, versioned, auditable record of every decision made by every agent — including the context in which the decision was made, the rationale applied, the evidence considered, the action taken, and the outcome observed.

**Why it matters for compliance:** This layer is simultaneously the technical governance mechanism and the legal compliance record. The DUAA accountability principle requires that organisations demonstrate how personal data was used and why. The EU AI Act requires automated audit trails for high-risk systems. The decision context layer satisfies both — provided it is structured, queryable, and maintained independently of any individual LLM session.

**Architectural principle:** The graph persists client-side. The LLM is a stateless computation service invoked against it. Sessions are disposable. The graph is the durable artifact. This has critical implications for auditability: the same graph can be subjected to multiple verification passes with different validators. The graph can be inspected, versioned, and audited independent of any LLM session.

**Interface this layer must expose:**
- Decision trace write API: structured record of context, rationale, evidence, action, outcome
- Precedent query API: given a proposed action, retrieve analogous past decisions and their outcomes
- Purpose compatibility log: record of purpose compatibility assessments and their conclusions
- Audit export API: tamper-evident export of decision traces for regulatory inspection

**Prior art:** Ajit Jaokar's Enterprise Context Graph framework (Oxford, March 2026) provides the theoretical foundation for this layer.

---

### Layer 3 — Governance primitive (validator mesh)

**What it does:** Intercepts proposed agent actions before execution, validates them against the decision context and data substrate, scores their reversibility, assesses their purpose compatibility, and allows, escalates or refuses execution based on configurable confidence thresholds.

**Why it matters for compliance:** This is the layer that makes the DUAA compatible reuse assessment operational rather than documentary. Rather than assessing purpose compatibility after the fact, the validator mesh performs the assessment before the action executes — creating a real-time compliance gate rather than a retrospective justification process.

**Key principles:**
- Validation is asynchronous and probabilistic, not synchronous and unanimous. A validator mesh is not a two-phase commit. It accumulates evidence continuously and makes confidence-weighted decisions. Synchronous unanimous agreement fails at agent scale for the same reasons XA transactions fail.
- Confidence threshold scales with reversibility. Low-reversibility actions (writes to systems of record, external communications, financial transactions) require higher confidence thresholds before execution. High-reversibility actions (read queries, draft generation, analysis) can proceed at lower thresholds.
- The mesh governs outcomes, not agents. Any individual validator may be wrong. The mesh is designed to reach reliable conclusions despite unreliable components — the same principle as Byzantine fault tolerant consensus.
- **The mesh is deterministic, not probabilistic at the decision layer.** Governance primitives execute as graph operations against the decision context. This is the structural alternative to LLM-verifying-LLM — replacing non-deterministic model evaluation with deterministic, auditable, graph-grounded assessment. The audit trail records a decision that can be reproduced and verified independently.

**Interface this layer must expose:**
- Action proposal API: receive a proposed action with its context and evidence
- Reversibility score: classification of the proposed action by reversibility class (read-only / idempotent / one-way / destructive)
- Purpose compatibility assessment: evaluation of whether the action is compatible with the data collection purpose under DUAA
- Authorisation decision: `ALLOW` / `ESCALATE` / `REFUSE` (the verdict words of the record, RECORD_FORMAT.md section 8; informally proceed / escalate / block), with reasoning recorded to the decision context layer
- Circuit breaker: emergency halt mechanism for correlated anomalies across multiple agents

**Prior art:** Validator-gated execution primitives published in 2026 provide the conceptual foundation. Policy engines native to a single cloud platform provide a partial implementation for environments built wholly on that platform.

---

### Layer 4 — System contract registry

**What it does:** Maintains a machine-readable record of the consistency contracts, failure modes, and rollback capabilities of every system in the enterprise estate — enabling the governance layer to broker safely across system boundaries.

**Why it matters for compliance:** This layer addresses the era-boundary problem that no current vendor solves. An agent calling a 1990s ERP and a 2015 SaaS API in the same workflow is moving between systems with fundamentally different consistency models. The ERP assumes ACID transactions; the SaaS API assumes eventual consistency. Without knowing these contracts, the governance layer cannot determine whether an action that succeeds at the API level has actually completed, failed silently, or entered an indeterminate state.

**Interface this layer must expose:**
- System contract record: for each connected system, its consistency model (ACID / eventual / async), typical failure modes, rollback capability (full / partial / none), and latency profile
- Era classification: which computing era the system originates from and what implicit assumptions that entails
- Boundary protocol: when an agent action moves from one consistency model to another, the synchronisation checkpoint required before proceeding

---

### Layer 5 — Audit integrity (tamper-evident to tamper-proof)

**What it does:** Provides an append-only record of all governance decisions, validation outcomes, and agent actions, independently verifiable without relying on the systems that produced the records. Integrity strength is not a single fixed property — the specification requires that a compliant implementation support a *range* of integrity guarantees, selectable at deployment time, because different regulatory contexts and threat models require different levels of assurance against different adversaries.

The relevant distinction is between two different claims, which are often conflated:

- **Tamper-evident** — any modification to the record is detectable on read by a party holding the verification key. This does not, on its own, prevent the party who holds the record and the signing keys from rewriting history and re-sealing it. It protects against external tampering, not against the custodian themselves.
- **Tamper-proof against the custodian** — the record's integrity is additionally witnessed by a party other than the custodian, such that even the custodian cannot silently rewrite history without the rewrite being independently detectable. This requires some form of external attestation — the specific mechanism is an implementation choice, not a specification requirement, but the *interface* (a deployment-selected integrity mode, recorded inside the signed record itself, with any downgrade between modes itself a signed and logged event rather than silent or retroactive) is.

**Why it matters for compliance:** The EU AI Act requires that audit trails be maintained in a form that cannot be retrospectively modified. The DUAA accountability principle requires that organisations be able to demonstrate how personal data was used. PRA SS1/23 (UK model risk management) goes further: it requires that decisions be demonstrably made under validated, approved controls — a forward-looking governance standard rather than a backward-looking records standard. These requirements are only meaningful if the audit trail is genuinely resistant to retrospective modification by the party holding it — not just logged in a database that the organisation controls and could, in principle, alter.

For implementations targeting regulated financial services specifically, the relevant external precedent is the regulatory treatment of WORM (Write Once Read Many) storage for call recordings and trade records under FCA SYSC 10A and MiFID II. Regulators do not require theoretical proof that modification is impossible — they accept a documented control class (compliance-mode immutable storage, independently auditable) as evidentially sufficient. A compliant Layer 5 implementation that wishes to satisfy the strongest regulatory expectations should be designed against this same standard of evidential sufficiency, rather than against an undefined notion of cryptographic impossibility.

**Design principle — hash chaining:** Cryptographic audit trails — the pattern demonstrated by the blockchain community through Merkle tree structures — provide tamper-evidence without requiring a distributed ledger. A hash chain of decision records, where each record includes the hash of the previous record, makes retrospective modification detectable. This is architecturally lighter than full blockchain deployment and compatible with enterprise latency requirements. On its own, a hash chain held entirely by the custodian provides tamper-evidence, not tamper-proofness against the custodian — closing that gap requires an external witness of some kind (see below).

**Design principle — external witnessing:** Closing the gap between tamper-evident and tamper-proof-against-the-custodian requires that some state related to the record's integrity exist outside the custodian's exclusive control. A compliant implementation may satisfy this through any of several mechanisms — a hardware root of trust local to the deployment, an immutable storage control class with independent audit capability, or attestation to a third party nominated by the customer — provided that: the customer selects the mechanism and retains control over where it runs; no mechanism requires disclosure of record *content* to the external party, only a cryptographic commitment sufficient to detect tampering; and verification by a receiving party does not require a live connection to any party other than the issuing institution and, where used, a public key registry. Implementations should treat the integrity mechanism as a configurable, deployment-time property rather than a fixed architectural choice, since different customers will have different infrastructure, different regulatory contexts, and different threat models in scope.

**Alternative design principle — file-format-native tamper-evidence:** A substrate that provides per-section cryptographic integrity at the file format level — such that any modification of the file is detectable on read, as a native property of the format rather than a secondary audit layer — satisfies Layer 5 without requiring a separate append-only record. Where such a substrate is used, Layers 2 and 5 collapse into a single artifact: the decision context graph is simultaneously the tamper-evident audit trail, and verification of the file is simultaneously verification of the audit record.

This is a stronger property than the hash-chaining pattern. It removes the architectural dependency between the decision context store and the audit log, eliminates the synchronisation problem between them, and makes the audit trail intrinsic to the governance artifact rather than dependent on a parallel system. The LGT.io reference implementation (truc) implements this pattern: the governed artifact format includes file-format-native cryptographic integrity, collapsing Layers 2 and 5 into a single self-contained artifact. Future revisions of this specification will consider whether the separation of Layers 2 and 5 reflects an architectural necessity or an accident of the specification's derivation from prior art in systems where file-format-native integrity was not available.

**Interface this layer must expose:**
- Append-only write: decision records written with cryptographic chaining (hash-chain pattern) or file-format-native integrity (collapsed Layer 2/5 pattern)
- Verification API: confirm that a given record has not been modified since creation
- Regulatory export: structured export of audit records in formats compatible with ICO and EU AI Act inspection requirements

The record format and the procedure that verifies it, in enough detail to write an independent verifier, are in [RECORD_FORMAT.md](RECORD_FORMAT.md), with synthetic test vectors in [test-vectors/](test-vectors/).

---

## DUAA compliance mapping

The following table maps the DUAA's key requirements for data reuse to the governance layer components that satisfy them.

| DUAA requirement | Governance layer component |
|---|---|
| Purpose limitation — original purpose must be documented | Layer 2 decision context: collection purpose recorded at data ingestion |
| Compatible reuse assessment — new purpose must be assessed for compatibility | Layer 3 validator mesh: purpose compatibility gate before action execution |
| Accountability — demonstrate how personal data was used | Layer 2 decision context + Layer 5 audit trail |
| Legitimate interests balancing test | Layer 3 validator mesh: configurable threshold for legitimate interest actions |
| Recognised legitimate interest conditions | Layer 4 system contract registry: pre-classified system types against recognised conditions |
| Data subject rights — demonstrate what data was used and why | Layer 5 audit trail: queryable record of data use per decision |

---

## EU AI Act compliance mapping

| EU AI Act requirement | Governance layer component |
|---|---|
| Human oversight for high-risk systems | Layer 3 validator mesh: escalation path for low-confidence decisions |
| Automated audit trail | Layer 5 immutable audit trail |
| Documented governance process | Layer 3 + Layer 4: machine-readable governance decisions and system contracts |
| Incident reporting capability | Layer 5: exportable incident records with full decision context |
| Risk management system | Layer 3 reversibility classifier + Layer 4 system contract registry |
| Transparency to users | Layer 2 decision context: rationale available for inspection |

---

## What this specification is not

This specification does not define a specific implementation. It defines the interfaces that compliant implementations must expose and the properties they must guarantee.

The specification itself is technology-agnostic — it can in principle be implemented on any graph database, any LLM, and any execution environment. The Apache 2.0 licence explicitly permits this and any organisation may build their own implementation on their preferred infrastructure.

The reference implementation maintained by LGT.io (truc — github.com/lgt-io/truc) is built as a sovereignty-native substrate: one self-contained deployment unit (the truc binary plus a bundled graph engine), customer-controlled infrastructure, no required runtime connection to any LGT.io or third-party service, post-quantum cryptographic artifact format, and file-format-native tamper-evidence. This combination of properties satisfies the sovereignty constraint defined above for regulated UK and EU enterprise deployments. Other implementors may make different substrate choices within the technology-agnostic specification, subject to their own compliance requirements.

It does not claim to solve every governance problem in agentic AI. It addresses the specific gap between what current vendor governance tooling provides and what the DUAA and EU AI Act require for organisations deploying agents across heterogeneous legacy estates.

---

## Current status and roadmap

**v0.1 (April 2026) — Interface specification**
This document. Defines the five layers and their required interfaces. Does not specify implementation.

**v0.2 (target: September 2026) — Reference implementation**
A minimal working implementation of all five layers against a defined test environment, using truc as the decision context graph and a configurable validator mesh. Architecture decision records for the reference implementation are published at github.com/lgt-io/truc.

**v0.3 (target: Q1 2027) — DUAA compliance toolkit**
Tooling for purpose compatibility assessment and legitimate interests balancing, aligned with ICO guidance published under the DUAA. The DUAA is already in force and is the primary regulatory driver for UK deployments.

**v1.0 (target: mid-2027) — EU AI Act readiness**
Full compliance mapping and audit export capability aligned with EU AI Act enforcement requirements. Note: following the Digital Omnibus on AI (Regulation (EU) 2026/1744, in force 27 July 2026), the application date for Annex III high-risk AI systems moved to 2 December 2027. Article 111's non-retroactivity clause means systems placed on market before that date are exempt unless substantially modified. This specification is designed for organisations building governance-first — for whom the deadline is not an escape route but a destination.

---

## Contributing

This specification is maintained by LGT.io and welcomes contributions from practitioners, researchers, and organisations working on agentic governance.

Contributions are particularly welcome in the following areas:

- Implementation experience against specific legacy system types
- Legal review of the DUAA and EU AI Act compliance mappings
- Reference implementations of individual layers
- Test cases and validation scenarios

See CONTRIBUTING.md for guidance.

---

## Intellectual foundations

This specification draws on the following published work and practitioner insight:

- Ajit Jaokar, *Enterprise Context Graphs: Data and Decision as the Foundation for Institutional AI Agents*, Oxford University, March 2026 — foundational framework for the decision context layer
- Practitioner insight on validator-gated execution and evidence trust over agent trust, 2026
- Practitioner work on proof-gated execution architecture and hardware-level governance primitives
- A contributing practitioner — the two-primitive framework for formation and reliance (human-resolution event and reliance-ready unit), the reconstruction tax concept, the reliance boundary, the transferable explanation versus transferable act distinction, and the antecedent authority test. These formulations materially advanced the specification's treatment of cross-domain governance and are incorporated with that contributor's permission.
- Research on embeddings, vector retrieval and evidence infrastructure
- ICO guidance on DUAA purpose limitation and legitimate interests, April 2026
- A public announcement of a frontier-model capability threshold, April 2026 — industry validation of the capability threshold and governance urgency
- Public announcements of enterprise data-platform consolidation, March 2026 — enterprise data substrate for real-time agent governance
- Technology review contributions to TECHNOLOGY_REVIEW.md — practitioner assessments of candidate substrates against the specification

The coordination problem this specification addresses is documented in detail in a four-part series by CJ Hodgson on LinkedIn (April 2026). The cross-tier interaction problem as a regulatory instantiation of the reliance boundary, the decision context graph as superposition of relevant context collapsed to a confidence-weighted decision at the moment of action, and the shared reality framing of antecedent authority exhaustion were formulated by CJ Hodgson, LGT.io, April 2026.

---

## Licence

Apache 2.0. See LICENSE for full terms.

This specification may be used, modified and distributed under the licence. Commercial implementations built on this specification are permitted and encouraged. Attribution is appreciated but not required.

---

*LGT.io — sovereignty-native agentic governance for UK and EU enterprise*
*lgt.io | chris@lgt.io*
