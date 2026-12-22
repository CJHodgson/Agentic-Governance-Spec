# Standards alignment

This specification is designed to complement and build upon emerging open standards for agentic AI systems. Where relevant standards exist or are in active development, this specification references them explicitly rather than duplicating work.

## Summary: layers against regulation and frameworks

The five layers are defined in the [README](README.md). **Direct** means the layer supplies evidence for the item; **partial** means it supplies part of it, and the sections below say which part. This table is a reading aid, not legal advice and not a statement that using the specification makes an organisation conform to any of these.

| Layer | EU AI Act | DUAA / ICO | NIST AI RMF 1.0 | ISO/IEC 42001:2023 |
|---|---|---|---|---|
| 1. Data substrate | Art. 10 data and data governance (partial: Art. 10 concerns the data used to build the system; the substrate concerns data the agent acts on) | Purpose limitation: original purpose documented through lineage | MAP 4, MEASURE 2.10 (partial) | Annex A.7 Data for AI systems; A.4 Resources (partial) |
| 2. Decision context | Art. 12 record-keeping; Art. 13 transparency (partial) | Accountability; data subject rights | MAP 1, MEASURE 2.8 and 2.9, GOVERN 4 | Annex A.6 AI system life cycle; A.8 Information for interested parties (partial) |
| 3. Validator mesh | Art. 14 human oversight; Art. 9 risk management (partial) | Compatible reuse assessment; legitimate interests balancing | GOVERN 1, MAP 3.5, MANAGE 1 and 2.4 | Clause 6 Planning and 8 Operation; Annex A.9 Use of AI systems (partial) |
| 4. System contract registry | Art. 9 risk management; Art. 15 robustness (partial) | Recognised legitimate interest: pre-classified system types | MAP 4, MANAGE 3, MEASURE 2.7 (partial) | Annex A.10 Third-party and customer relationships; A.4 Resources (partial) |
| 5. Audit integrity | Art. 12 record-keeping; Art. 73 incident reporting (partial) | Accountability; data subject rights | MEASURE 3, MANAGE 4, GOVERN 1.5 | Clause 9 Performance evaluation; Annex A.6.2.8 recording of event logs; A.8.4 communication of incidents (partial) |

Article numbers are those of Regulation (EU) 2024/1689. The DUAA / ICO column repeats the specification's own mapping in the README and has not been extended here.

---

## W3C AI Agent Protocol Community Group

**URL:** https://www.w3.org/community/agentprotocol
**Status:** Active — biweekly meetings, draft white paper and protocol specification published

The W3C AI Agent Protocol Community Group is developing open, interoperable protocols for agent identity, discovery, and communication across heterogeneous platforms. Their core technical contribution is the `did:wba` method — a Web-anchored implementation of Decentralised Identifiers (DIDs) that enables agents to authenticate each other without a central authority, using existing Web PKI and HTTPS infrastructure.

**Relationship to this specification:**

This specification's Layer 5 (immutable audit trail) and Layer 4 (system contract registry) are designed to be compatible with did:wba agent identity. Specifically:

- Audit trail records reference agent DIDs rather than platform-specific identifiers, making audit entries independently verifiable without relying on any single vendor's identity system
- The system contract registry can record which agent DID classes are permitted to interact with which system types, providing a machine-readable access control layer that persists across sessions
- The validator mesh (Layer 3) can use DID-based authentication to verify the provenance of action proposals in multi-agent chains — addressing the non-linear purpose evolution problem under DUAA

**What the W3C group does not address:**

The W3C group's scope is agent communication and identity — how agents prove who they are and establish trust before acting. It does not address whether a proposed action should proceed, how confidence threshold varies with reversibility, or how DUAA purpose compatibility is assessed at runtime. This specification addresses that gap.

---

## W3C Agentic Integrity Verification Specification (proposed)

**URL:** https://www.w3.org/community/blog/2026/03/30/proposed-group-agentic-integrity-verification-specification-community-group/
**Status:** Proposed — requires five supporters to launch

This proposed W3C Community Group addresses the integrity and verification of consequential agent actions — browsing websites, submitting forms, executing code, and making purchasing decisions on behalf of humans. Its scope overlaps directly with Layer 3 (validator mesh) and Layer 5 (immutable audit trail) of this specification.

This specification is intended to serve as a UK and EU regulatory compliance implementation layer for whatever the Agentic Integrity Verification Specification group produces. As that group's standards mature, this specification will align its interface definitions accordingly.

**We encourage contributors to this specification to support the proposed W3C group at the link above.**

---

## Model Context Protocol (MCP)

**Governance:** Linux Foundation Agentic AI Foundation (from December 2025)
**Status:** Widely adopted — supported by Anthropic, AWS, Microsoft, Google, and others

MCP defines a standardised connector layer for AI agents to access external tools, data sources, and APIs. It is the current de facto standard for agent-to-tool connections and is directly relevant to this specification's Layer 4 (system contract registry).

**Relationship to this specification:**

MCP server definitions encode information about what a tool does and how to call it. The system contract registry extends this by adding the consistency model, failure modes, rollback capability, and era classification of the underlying system — information MCP does not currently capture but that is essential for cross-era governance. A DUAA-compliant implementation should treat MCP server definitions as the starting point for system contract registry entries, enriched with the governance properties this specification requires.

---

## Agent2Agent (A2A) protocol

**Origin:** Google (2025), now under broader industry adoption
**Status:** Maturing — agent card specifications and discovery mechanisms in active development

A2A defines how agents discover each other's capabilities and coordinate tasks. It complements MCP (agent-to-tool) by addressing agent-to-agent communication.

**Relationship to this specification:**

A2A agent cards describe what an agent can do. The validator mesh (Layer 3) needs to know not just what an agent proposes to do, but what its declared capability scope is — enabling it to flag actions that fall outside an agent's authorised envelope. A2A agent cards are the natural source for that scope definition. This specification's action proposal API should be designed to accept A2A agent cards as an input to the authorisation decision.

---

## Decentralised Identifiers (DIDs) — W3C Recommendation

**URL:** https://www.w3.org/TR/did-core/
**Status:** W3C Recommendation (stable)

DIDs provide the cryptographic identity primitive that makes tamper-evident audit trails independently verifiable. Rather than relying on a centralised identity system that an organisation controls and could retrospectively modify, DID-based audit entries are verifiable by any party with access to the DID document — satisfying the EU AI Act's requirement for audit trails that cannot be retrospectively altered.

This specification recommends DID-based agent identity for all production implementations of Layer 5.

---

## UK ICO guidance under DUAA

**Published:** April 2026
**URLs:**
- Recognised legitimate interest: https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/lawful-basis/recognised-legitimate-interests/
- Purpose limitation: https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/data-protection-principles/purpose-limitation/
- Compatible reuse: https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/data-protection-principles/purpose-limitation/compatible-reuse-of-personal-information/

The ICO's April 2026 guidance on recognised legitimate interest and purpose limitation under the DUAA is the primary regulatory reference for Layer 3 (validator mesh) purpose compatibility assessment. The compatible reuse guidance specifically defines the test that the purpose compatibility gate in this specification must implement.

**This specification tracks ICO guidance updates.** As the ICO publishes further guidance on agentic AI specifically, the purpose compatibility assessment interface will be updated to reflect it.

---

## EU AI Act

**Enforcement:** December 2027 (high-risk AI systems) — updated from August 2026 under the Digital Omnibus package agreed March 2026. AI embedded in medical devices: August 2028.
**Reference:** https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:32024R1689

**Article 111 — non-retroactivity:** High-risk AI systems placed on the market before the enforcement deadline are exempt from the Act unless substantially modified afterward. This creates a two-tier market. Organisations that build governance-first are competing against those who shipped before the deadline under different rules. This specification is designed for the former — for whom the deadline is not an exit but a destination.

The EU AI Act's requirements for high-risk AI systems — human oversight, automated audit trails, documented governance processes, incident reporting — remain the medium-term regulatory driver for Layers 3, 4, and 5 of this specification. The compliance mapping table in the main README shows explicitly which layer satisfies which requirement.

Organisations deploying agents in regulated sectors (financial services, healthcare, critical infrastructure, employment) should treat this specification as a component of their EU AI Act compliance programme, not a substitute for it. Legal review of the specific risk classification of their agent deployment is required separately.

---

## NIST AI Risk Management Framework

**Documents:**
- *Artificial Intelligence Risk Management Framework (AI RMF 1.0)*, NIST AI 100-1, 2023: https://doi.org/10.6028/NIST.AI.100-1
- *Artificial Intelligence Risk Management Framework: Generative Artificial Intelligence Profile*, NIST AI 600-1, July 2024: https://doi.org/10.6028/NIST.AI.600-1
- AI RMF Playbook (subcategory text): https://airc.nist.gov/airmf-resources/playbook/

**Status:** Voluntary, sector-neutral guidance published by the US National Institute of Standards and Technology. It is organised as four functions (Govern, Map, Measure, Manage), each divided into categories and subcategories.

**Relationship to this specification:**

The AI RMF describes how an organisation manages AI risk. This specification describes a runtime component that decides whether an agent's action may proceed, and records why. The specification therefore supplies evidence for parts of Manage and Measure that concern deployed behaviour, and for parts of Govern that concern documented controls. It does not replace the organisational processes the framework describes.

| Layer | AI RMF function and category | Subcategories the layer supplies evidence for | Strength |
|---|---|---|---|
| 1. Data substrate | **Map 4** (risks and benefits mapped for all components, including third-party data); **Measure 2** | MAP 4.1 (legal risks from third-party data); MEASURE 2.10 (privacy risk examined and documented) | Partial: lineage and collection purpose support the privacy and data-origin work; the specification does not assess privacy risk as such |
| 2. Decision context | **Map 1** (context established); **Measure 2**; **Govern 4** | MAP 1.1 (intended purpose and legal norms recorded); MEASURE 2.8 (transparency and accountability risks documented); MEASURE 2.9 (outputs interpreted in context); GOVERN 4.2 (risks and impacts documented and communicated) | Partial: records the context and rationale of each decision; does not evaluate the model |
| 3. Validator mesh | **Govern 1**; **Map 3**; **Manage 1**, **Manage 2** | GOVERN 1.3 (effort set by risk tolerance); MAP 3.5 (human oversight processes defined and documented); MANAGE 1.3 (responses to high-priority risks planned); MANAGE 2.4 (mechanisms to pause, bypass or shut down); the circuit breaker interface is the closest match to the last | Direct for MAP 3.5 and MANAGE 2.4; partial for the others |
| 4. System contract registry | **Manage 3** (third-party risks managed); **Map 4**; **Measure 2** | MEASURE 2.7 (security and resilience); MAP 4.1 | Partial: records what each connected system guarantees; does not test security or resilience |
| 5. Audit integrity | **Measure 3** (risks tracked over time); **Manage 4** (response, recovery, communication); **Govern 1** | MANAGE 4.1 (post-deployment monitoring, including incident response); MANAGE 4.3 (incidents recorded and communicated); GOVERN 1.5 (monitoring and review planned) | Partial: supplies a verifiable record that monitoring and incident work can use; the monitoring itself is outside scope |

**Generative AI Profile:**

AI 600-1 names risks that are new to, or made worse by, generative AI. Agents built on generative models meet several of them. The specification is relevant to these:

- *Data Privacy*: the purpose compatibility gate (Layer 3) and lineage (Layer 1) limit reuse of personal data by an agent.
- *Human-AI Configuration*: the escalation path and the human resolution record (RECORD_FORMAT.md section 8.1) give a defined place for a person's decision.
- *Information Security*: the registry and the signed record support, but do not replace, security controls on the agent.
- *Value Chain and Component Integration*: Layers 1 and 4 record the origin of data and the properties of connected systems.
- *Confabulation* and *Information Integrity*: the specification does not detect false model output. It limits what an action based on that output may do, by requiring evidence in proportion to reversibility.

The Profile's other risks (for example environmental impact, harmful bias, intellectual property) are not addressed.

**What the AI RMF covers that this specification does not:**

Stakeholder engagement and workforce matters (Govern 2, 3 and 5), measurement of fairness, bias and model performance (most of Measure 1 and 2), and impact characterisation for society (Map 5). These belong to the deploying organisation.

---

## ISO/IEC 42001:2023 — AI management systems

**Standard:** ISO/IEC 42001:2023, *Information technology — Artificial intelligence — Management system*. Published by ISO and IEC. Page: https://www.iso.org/standard/81230.html

**Status:** Certifiable management system standard. It is sold by ISO and IEC and its text is not reproduced here, so this section cites clause and Annex A headings by number and title only and quotes none of the text. Anyone relying on it should read the standard.

**Relationship to this specification:**

ISO/IEC 42001 sets requirements for an organisation's management system: policy, roles, risk and impact assessment, life cycle controls, monitoring and improvement. This specification is a technical component, not a management system. Using it does not make an organisation conform to 42001, and conformity is assessed on the organisation, not on a component. The specification can supply records and controls that an auditor of such a system would expect to find.

| Layer | Clause (title) | Annex A objective and controls | Evidence the specification supplies | Strength |
|---|---|---|---|---|
| 1. Data substrate | 8 Operation | A.7 Data for AI systems (A.7.3 acquisition, A.7.5 provenance); A.4.3 data resources | Lineage per data item: origin, collection purpose, transformations, status | Partial: A.7 is aimed at data used to develop the system, and the substrate covers data the agent acts on |
| 2. Decision context | 8 Operation; 9 Performance evaluation | A.6.2.7 technical documentation; A.8.2 system documentation and information for users | Per-decision claims with sources, conditions and exceptions; rationale available for inspection | Partial |
| 3. Validator mesh | 6 Planning; 8 Operation | A.9 Use of AI systems (A.9.2 processes, A.9.4 intended use); A.6.2.6 operation and monitoring | A pre-execution gate tied to the intended purpose; recorded verdicts, reasons and escalations; the human resolution record | Partial: the gate is one control within the use and monitoring controls |
| 4. System contract registry | 6 Planning; 8 Operation | A.10 Third-party and customer relationships; A.4.4 tooling resources; A.4.5 system and computing resources | Machine-readable record of each connected system's behaviour and rollback | Partial: a technical register, not supplier management |
| 5. Audit integrity | 7 Support; 9 Performance evaluation; 10 Improvement | A.6.2.8 recording of event logs; A.8.4 communication of incidents | A signed, hash-linked record that can be verified without the system that wrote it (RECORD_FORMAT.md, section 11) | Direct for event logs; partial for incidents |

**Where an auditor would look, and what the specification gives them:**

- *Records of operation:* the audit chain, with the decision record for each action and the policy bundle in force.
- *Evidence the record is intact:* the verification procedure, with test vectors, that an independent party can follow.
- *Evidence of human oversight:* escalation records and resolutions that name an approver distinct from the agent.
- *Evidence of intended use:* the claims in the decision context, each with a source.

**What 42001 requires that this specification does not supply:**

AI policy, roles and resources, the AI impact assessment process, internal audit, management review, corrective action and continual improvement (clauses 4, 5, 9 and 10 and the matching Annex A objectives A.2, A.3 and A.5). These are organisational and remain with the deploying organisation.
