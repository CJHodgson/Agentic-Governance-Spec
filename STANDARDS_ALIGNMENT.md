# Standards alignment

This specification is designed to complement and build upon emerging open standards for agentic AI systems. Where relevant standards exist or are in active development, this specification references them explicitly rather than duplicating work.

## Summary: layers against regulation and frameworks

The five layers are defined in the [README](README.md). **Direct** means the layer supplies evidence for the item on its own; **partial** means it supplies part of it. In this version every mapping is partial and none is marked direct. For the NIST and ISO items the sections below say which part; for the EU AI Act the note in the cell does. This table is a reading aid, not legal advice and not a statement that using the specification makes an organisation conform to any of these.

| Layer | EU AI Act | DUAA / ICO | NIST AI RMF 1.0 | ISO/IEC 42001:2023 |
|---|---|---|---|---|
| 1. Data substrate | Art. 10 data and data governance (partial: Art. 10 concerns the data used to build the system; the substrate concerns data the agent acts on) | No separate entry in the README mapping | MAP 4.1, MEASURE 2.10 (partial) | Clause 8; annex topics: data for AI systems, resources (partial) |
| 2. Decision context | Art. 12 record-keeping (partial); Art. 13 transparency (partial) | Purpose limitation; accountability | MAP 1.1, MEASURE 2.8 and 2.9, GOVERN 4.2 (partial) | Clauses 8 and 9; annex topics: technical documentation, information for users (partial) |
| 3. Validator mesh | Art. 14 human oversight (partial); Art. 9 risk management (partial) | Compatible reuse assessment; legitimate interests balancing | GOVERN 1.3, MAP 3.5, MANAGE 1.3 and 2.4 (partial) | Clauses 6 and 8; annex topics: responsible use and intended use, operation and monitoring (partial) |
| 4. System contract registry | Art. 9 risk management (partial); Art. 15 accuracy, robustness and cybersecurity (partial) | Recognised legitimate interest: pre-classified system types | MANAGE 3, MAP 4.1, MEASURE 2.7 (partial) | Clauses 6 and 8; annex topics: third-party and customer relationships, tooling and system resources (partial) |
| 5. Audit integrity | Art. 12 record-keeping (partial); Art. 73 serious incident reporting (partial) | Accountability; data subject rights | MEASURE 3, MANAGE 4.1 and 4.3, GOVERN 1.5 (partial) | Clauses 7, 9 and 10; annex topics: recording of event logs, communication of incidents (partial) |

Article numbers are those of Regulation (EU) 2024/1689. The DUAA / ICO column is the specification's own mapping in the README, repeated exactly and not extended here; it has no strength labels because the README gives none. ISO/IEC 42001 clauses are cited by number; its Annex A is cited by topic only. Annex A numbering is not cited here; consult the standard.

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
**Status:** Widely adopted — supported by several major AI developers and cloud providers

MCP defines a standardised connector layer for AI agents to access external tools, data sources, and APIs. It is the current de facto standard for agent-to-tool connections and is directly relevant to this specification's Layer 4 (system contract registry).

**Relationship to this specification:**

MCP server definitions encode information about what a tool does and how to call it. The system contract registry extends this by adding the consistency model, failure modes, rollback capability, and era classification of the underlying system — information MCP does not currently capture but that is essential for cross-era governance. A DUAA-compliant implementation should treat MCP server definitions as the starting point for system contract registry entries, enriched with the governance properties this specification requires.

---

## Agent2Agent (A2A) protocol

**Origin:** Published by a single company (2025), now under broader industry adoption
**Status:** Maturing — agent card specifications and discovery mechanisms in active development

A2A defines how agents discover each other's capabilities and coordinate tasks. It complements MCP (agent-to-tool) by addressing agent-to-agent communication.

**Relationship to this specification:**

A2A agent cards describe what an agent can do. The validator mesh (Layer 3) needs to know not just what an agent proposes to do, but what its declared capability scope is — enabling it to flag actions that fall outside an agent's authorised envelope. A2A agent cards are the natural source for that scope definition. This specification's action proposal API should be designed to accept A2A agent cards as an input to the authorisation decision.

---

## Decentralised Identifiers (DIDs) — W3C Recommendation

**URL:** https://www.w3.org/TR/did-core/
**Status:** W3C Recommendation (stable)

DIDs provide the cryptographic identity primitive that makes tamper-evident audit trails independently verifiable. Rather than relying on a centralised identity system that an organisation controls and could retrospectively modify, DID-based audit entries are verifiable by any party with access to the DID document — which supports the logging that Article 12 of the EU AI Act requires. Article 12 requires that high-risk AI systems technically allow for the automatic recording of events (logs) over the lifetime of the system; it does not itself require that logs be immutable.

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

**Application dates:** 2 December 2027 for high-risk AI systems listed in Annex III (originally 2 August 2026); 2 August 2028 for high-risk AI systems that are safety components of, or are themselves, products under the Union harmonisation legislation in Annex I, such as medical devices (originally 2 August 2027). These dates were changed by Regulation (EU) 2026/1744 (the Digital Omnibus on AI), published in the Official Journal on 24 July 2026 and in force from 27 July 2026. A provisional political agreement had been reached in May 2026.
**References:** Regulation (EU) 2024/1689: https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:32024R1689 ; Regulation (EU) 2026/1744: https://eur-lex.europa.eu/eli/reg/2026/1744/oj

**Article 111 — AI systems already placed on the market:** Under Article 111(2), the Act applies to operators of high-risk AI systems (other than the large-scale IT systems of Article 111(1), which have until 31 December 2030) that were placed on the market or put into service before the date of application of Chapter III only if, as from that date, those systems are subject to significant changes in their designs. In any case, providers and deployers of such systems intended to be used by public authorities must take the necessary steps to comply by 2 August 2030. The two-tier market this creates is therefore not permanent: an earlier system comes within the Act when it is significantly changed, and a public-authority system by 2 August 2030. Organisations that build governance-first are competing against those whose earlier systems are, for a time, outside the Act. Source: Article 111 of Regulation (EU) 2024/1689 as amended by Regulation (EU) 2026/1744, text as published by the European Commission's AI Act Service Desk: https://ai-act-service-desk.ec.europa.eu/en/ai-act/article-111 (a Commission site; the Official Journal text is authoritative).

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
| 3. Validator mesh | **Govern 1**; **Map 3**; **Manage 1**, **Manage 2** | GOVERN 1.3 (effort set by risk tolerance); MAP 3.5 (processes for human oversight defined, assessed and documented); MANAGE 1.3 (responses to high-priority risks planned); MANAGE 2.4 (mechanisms to supersede, disengage, or deactivate AI systems); the circuit breaker interface is the closest match to the last | Partial for all. The gate, the escalation path and the circuit breaker are technical mechanisms. The oversight processes, the assigned responsibilities and the decision to supersede, disengage or deactivate a system belong to the organisation |
| 4. System contract registry | **Manage 3** (third-party risks managed); **Map 4**; **Measure 2** | MANAGE 3; MAP 4.1; MEASURE 2.7 (security and resilience evaluated and documented) | Partial: records what each connected system guarantees; does not test security or resilience |
| 5. Audit integrity | **Measure 3** (risks tracked over time); **Manage 4** (response, recovery, communication); **Govern 1** | MEASURE 3; MANAGE 4.1 (post-deployment monitoring, including incident response); MANAGE 4.3 (incidents recorded and communicated); GOVERN 1.5 (monitoring and review planned) | Partial: supplies a verifiable record that monitoring and incident work can use; the monitoring itself is outside scope |

**Generative AI Profile:**

AI 600-1 names risks that are unique to, or made worse by, generative AI. Agents built on generative models meet several of them. The specification is relevant to these, in part only:

- *Data Privacy* (partial): the purpose compatibility gate (Layer 3) and lineage (Layer 1) limit reuse of personal data that an agent acts on. The Profile also covers leakage and de-anonymisation, which the specification does not address.
- *Human-AI Configuration* (partial): the escalation path and the human resolution record (RECORD_FORMAT.md section 8.1) give a defined place for a person's decision. It does not address over-reliance.
- *Information Security* (partial): the tamper-evident record helps detect, after the fact, that logged decisions were altered. It does not prevent or detect attacks on the agent.
- *Value Chain and Component Integration* (partial): the Profile concerns upstream third-party components and data of the model. Layers 1 and 4 cover data the agent acts on and the properties of connected systems, not the model's own supply chain.
- *Confabulation* and *Information Integrity*: the specification does not detect false model output. It is intended to limit what an action based on that output may do; the evidence required for each reversibility class is left to the deploying organisation's policy.

The Profile's other risks (for example Environmental Impacts, Harmful Bias or Homogenization, and Intellectual Property) are not addressed.

**What the AI RMF covers that this specification does not:**

Accountability structures, workforce and external engagement (Govern 2, 3, 5 and 6), task definition (Map 2), model measurement (most of Measure 1, 2 and 4) and impact characterisation (Map 5). These belong to the deploying organisation.

---

## ISO/IEC 42001:2023 — AI management systems

**Standard:** ISO/IEC 42001:2023, *Information technology — Artificial intelligence — Management system*. Published by ISO and IEC. Page: https://www.iso.org/standard/81230.html

**Status:** Certifiable management system standard. It is sold by ISO and IEC and its text is not reproduced here. This section is at topic level until it has been checked against a copy of the standard: it cites clauses 4 to 10 by number and title, and names Annex A topics without control numbers or headings. It quotes none of the text. Annex A numbering is not cited here; consult the standard. Anyone relying on it should read the standard.

**Relationship to this specification:**

ISO/IEC 42001 sets requirements for an organisation's management system: policy, roles, risk and impact assessment, life cycle controls, monitoring and improvement. This specification is a technical component, not a management system. Using it does not make an organisation conform to 42001, and conformity is assessed on the organisation, not on a component. The specification can supply records and controls that an auditor of such a system would expect to find.

| Layer | Clause (title) | Annex A topics | Evidence the specification supplies | Strength |
|---|---|---|---|---|
| 1. Data substrate | 8 Operation | Data for AI systems (data acquisition and provenance); resources (data resources) | Lineage per data item: origin, collection purpose, transformations, status | Partial: the data topic is aimed at data used to develop the system, and the substrate covers data the agent acts on |
| 2. Decision context | 8 Operation; 9 Performance evaluation | Technical documentation; information for users | Per-decision claims with sources, conditions and exceptions; rationale available for inspection | Partial |
| 3. Validator mesh | 6 Planning; 8 Operation | Responsible use and intended use of AI systems; operation and monitoring | A pre-execution gate tied to the intended purpose; recorded verdicts, reasons and escalations; the human resolution record | Partial: the gate is one control within the use and monitoring topics |
| 4. System contract registry | 6 Planning; 8 Operation | Third-party and customer relationships; tooling and system resources | Machine-readable record of each connected system's behaviour and rollback | Partial: a technical register, not supplier management |
| 5. Audit integrity | 7 Support; 9 Performance evaluation; 10 Improvement | Recording of event logs; communication of incidents | A signed, hash-linked record that can be verified without the system that wrote it (RECORD_FORMAT.md, section 11) | Partial: supplies the record that logging and incident work can use; the logging policy and incident communication belong to the organisation |

**Where an auditor would look, and what the specification gives them:**

- *Records of operation:* the audit chain, with the decision record for each action and the policy bundle in force.
- *Evidence the record is intact:* the verification procedure, with test vectors, that an independent party can follow.
- *Evidence of human oversight:* escalation records and resolutions that name an approver distinct from the agent.
- *Evidence of intended use:* the claims in the decision context, each with a source.

**What 42001 requires that this specification does not supply:**

AI policy, internal organisation, impact assessment, internal audit, management review, corrective action and continual improvement. In clause terms: the context of the organisation and leadership (clauses 4 and 5), the internal audit and management review parts of clause 9, and the corrective action and continual improvement parts of clause 10, with the matching Annex A topics. These are organisational and remain with the deploying organisation.
