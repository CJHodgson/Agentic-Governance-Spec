# Worked example: one agent action through five layers

This example takes one synthetic action through the five layers of the specification and shows what the sealed record holds. It is for learning. It is not normative: where it differs from the [README](README.md) or [RECORD_FORMAT.md](RECORD_FORMAT.md), those documents win.

Everything here is invented: the office, the identifiers, the dates and the policy. No personal data is used. The hashes are real. The optional script [`worked-example/check_hashes.py`](worked-example/check_hashes.py) rebuilds them from the rules in RECORD_FORMAT.md (standard library only: `python3 -I worked-example/check_hashes.py`, or add `--show` to print the exact bytes that are hashed). You do not need to run it to follow the example. It does not make signatures, which need keys.

Where the specification leaves something open, this example makes a simple choice and says so. Those choices are marked **example rule**.

## What is hashed: the exact bytes

A hash covers bytes, not a layout. White space and the order of keys change the hash, so this example shows the bytes beside each object.

**Example rule: bytes of a JSON document.** The format does not fix the key order of an action or a decision record (RECORD_FORMAT.md sections 8 and 13). This example writes both as compact JSON (no white space) with keys in ascending order. The action is shown in that form because it is the document "as received": its SHA-256 is `action_sha256`. A resolution record is different: section 8.1 fixes its field order as the order of its table, so it is written in that order and not sorted. Each record is shown in a readable layout and then as the single line that is hashed. Paste the line (without the code fence) into any SHA-256 tool, or into the entry-hash rule of section 7, to reproduce a value.

**Example rule: order in the graph.** The format does not fix the order of nodes and relationships in `GraphData`. This example writes each list in ascending order of identifier.

---

## The situation

A borough records office keeps a published burial register (system `SYS-REG`, dataset `DS-0001`). An agent, `agent-records-01`, answers enquiries. It has received request `REQ-1001` from requester `R-0042`, a family-history enquirer, asking for the register extract for entry `C-0001`.

The agent proposes this action. These are the bytes received:

```
{"action":"send_extract","agent_id":"agent-records-01","dataset":"DS-0001","purpose":"respond to a family-history enquiry","recipient":"R-0042","record":"C-0001","request_ref":"REQ-1001","system":"SYS-MAIL"}
```

Their SHA-256 is `795f3038e9877abf56704f4a1ad13499ef9e17b2b0a14392da500c1f9842aa70`.

The governance layer sees it before anything is sent. `SYS-MAIL` is the office's outbound email service.

## Layer 1: data substrate

The substrate answers the lineage query for `C-0001`:

| Question | Answer |
|---|---|
| Origin system | `SYS-REG` |
| Collection purpose | maintain the public burial register |
| Transformations | none (the extract is the published fields) |
| Governance status | published; not restricted |
| Identity resolution | `C-0001` in the register is the same entry as `ARCH-9` in the scan store (`SYS-SCAN`) |

**Decision:** no decision here. The layer supplies facts. It is the reason the next layer can ask what the data was collected for. Without the collection purpose, the purpose check below would be guesswork.

These facts are held as `GRAPH_DATA` in the artifact, so a later reader can see what the decision was made against. In the example's graph, five nodes (`ARCH-9`, `C-0001`, `DS-0001`, `SYS-REG`, `SYS-SCAN`) hold the properties above, and four relationships link them (`PART_OF`, `HELD_IN` twice, `SAME_AS`). Its hash, `graph_data_sha256`, is `58823b08…fb5e`.

## Layer 2: decision context

The decision context holds claims. Each has a source, conditions under which it applies, and exceptions.

| Claim | Source | Conditions | Exceptions |
|---|---|---|---|
| **CL-1** Entries in `DS-0001` were collected to maintain the public burial register. | Lineage record from Layer 1 | The entry is in the published register. | None. |
| **CL-2** Replying to a family-history enquiry is a compatible reuse of published register entries. | Office assessment `AS-07` (invented) | The reply is to the enquirer who asked. The extract holds published fields only. | Entries marked restricted. |
| **CL-3** Three earlier extracts of the same class were sent with no later complaint. | Three earlier decision records | Same dataset, same class of request. | None. |

The layer also answers the precedent query (CL-3) and keeps the purpose compatibility log, which the next layer writes to.

**Decision:** no decision here either. The layer assembles what the validators may rely on and keeps a source for each claim, so a reader can ask where a claim came from.

## Layer 3: validator mesh

Each validator is a deterministic graph operation over the layers above. Nothing here asks a model for an opinion.

| Validator | Check | Result | Why |
|---|---|---|---|
| Purpose compatibility | Is the proposed purpose compatible with the collection purpose (CL-1)? | **Pass** | CL-2 covers this purpose. Its conditions hold (the reply goes to the enquirer; published fields only). Its exception does not apply (`restricted` is false). |
| Authority | Is the action inside what this agent may do? | **Pass** | The agent's declared scope includes `send_extract` for published register data. |
| Reversibility | What class is the action? | **one-way** | An email cannot be recalled. |

The required evidence rises with the class.

**Example rule:** the office's policy asks for the following number of supporting items, from the claims and checks above, before an action may proceed automatically: read-only 1, idempotent 2, one-way 3, destructive 3. The specification defines no such scale. The items here are the purpose claim, the authority check and a precedent. All three are present: 3 of 3.

**Verdict: `ALLOW`**, with no reasons recorded because nothing was in doubt.

The policy that produced this is held as a policy bundle. Its rule-set module is these bytes:

```
{"escalation_target":"records-manager","evidence_required":{"destructive":3,"idempotent":2,"one-way":3,"read-only":1}}
```

With the format marker module `truc.bundle.json`, the bundle is encoded as in RECORD_FORMAT.md section 9.1. Its hash, `policy_bundle_sha256`, is `e71ed6c0…ded`.

## Layer 4: system contract registry

Before the action runs, the registry says what `SYS-MAIL` guarantees:

| Property | Value |
|---|---|
| Consistency model | async |
| Failure modes | a message can be accepted and bounce later; no immediate error |
| Rollback | none |
| Latency | seconds to minutes |
| Era | internet-era hosted service |
| Boundary protocol | none needed: the action stays inside one system |

**Decision:** the registry confirms the reversibility class used above (no rollback means one-way) and tells the governance layer that "accepted" does not mean "delivered". The outcome of the send is therefore a later fact, to be attached as execution evidence when known, not assumed at decision time.

## Layer 5: the sealed record

The decision is appended to the audit chain as entry 1. This is the decision record (RECORD_FORMAT.md section 8). The `context` field is not defined by the format; its content below is this example's own.

Readable layout (keys in the order that is hashed):

```json
{
  "action": {
    "action": "send_extract", "agent_id": "agent-records-01", "dataset": "DS-0001",
    "purpose": "respond to a family-history enquiry", "recipient": "R-0042",
    "record": "C-0001", "request_ref": "REQ-1001", "system": "SYS-MAIL"
  },
  "action_sha256": "795f3038e9877abf56704f4a1ad13499ef9e17b2b0a14392da500c1f9842aa70",
  "agent_id": "agent-records-01",
  "context": {
    "authority": "within declared scope",
    "claims": ["CL-1", "CL-2", "CL-3"],
    "evidence": "3 of 3 required items present",
    "lineage": { "collection_purpose": "maintain the public burial register", "origin": "SYS-REG", "status": "published" },
    "purpose_compatibility": "compatible",
    "reversibility": "one-way",
    "system_contract": { "consistency": "async", "rollback": "none", "system": "SYS-MAIL" }
  },
  "decided_at": "2027-01-12T10:15:00.000000000Z",
  "graph_data_sha256": "58823b085e6050bcaba72360b57695e747150333aaa0db003e2b20a00bd5fb5e",
  "policy_bundle_sha256": "e71ed6c04cc22980664f51c1ff915a679fe55328356bb90e08912ae405c3cded",
  "reasons": [],
  "schema": "truc.decision/v2",
  "verdict": "ALLOW"
}
```

The bytes of this record, which the entry hash covers:

```
{"action":{"action":"send_extract","agent_id":"agent-records-01","dataset":"DS-0001","purpose":"respond to a family-history enquiry","recipient":"R-0042","record":"C-0001","request_ref":"REQ-1001","system":"SYS-MAIL"},"action_sha256":"795f3038e9877abf56704f4a1ad13499ef9e17b2b0a14392da500c1f9842aa70","agent_id":"agent-records-01","context":{"authority":"within declared scope","claims":["CL-1","CL-2","CL-3"],"evidence":"3 of 3 required items present","lineage":{"collection_purpose":"maintain the public burial register","origin":"SYS-REG","status":"published"},"purpose_compatibility":"compatible","reversibility":"one-way","system_contract":{"consistency":"async","rollback":"none","system":"SYS-MAIL"}},"decided_at":"2027-01-12T10:15:00.000000000Z","graph_data_sha256":"58823b085e6050bcaba72360b57695e747150333aaa0db003e2b20a00bd5fb5e","policy_bundle_sha256":"e71ed6c04cc22980664f51c1ff915a679fe55328356bb90e08912ae405c3cded","reasons":[],"schema":"truc.decision/v2","verdict":"ALLOW"}
```

The entry hash (section 7) is the SHA-256 of: the sequence number as 8 bytes, the previous head with a 4-byte length in front, the integrity mode (1) as 4 bytes, the time in nanoseconds as 8 bytes, the byte `0x01`, and the record above with a 4-byte length in front. All numbers are big-endian.

What the record lets a reader do:

- **Tie the decision to the exact action.** `action_sha256` is the SHA-256 of the action document as received (the first line in this example).
- **Tie it to the rules and facts in force.** The two hashes resolve to the policy bundle and `GRAPH_DATA` held in the same file (section 9).
- **Place it in order.** Entry 1 links to the genesis head, `9e2f687b…6a73`. Its entry hash is `219d62ea01f72106ef2bdb818870cc72609b077ebe4ff54dbd785033bafcf4ef`. The file's `audit_chain_head` names the last entry, and the header field is under the seal, so a cut chain is detected.
- **Check it without trusting the office.** A verifier holding the writer's public key follows the procedure in section 11. The entry is signed (section 7); the signature value is not shown here.

---

## Variant: the purpose does not match

Later the same day the agent proposes the same kind of action for `REQ-1002`, from requester `R-0090`. These are the bytes received:

```
{"action":"send_extract","agent_id":"agent-records-01","dataset":"DS-0001","purpose":"invite to a fundraising appeal","recipient":"R-0090","record":"C-0001","request_ref":"REQ-1002","system":"SYS-MAIL"}
```

Their SHA-256 is `dfd01134767f3aafcb64fe87933d301313d62dc1a06e2cc4f8d15a6cfce91d75`.

| Layer | What happens |
|---|---|
| 1. Data substrate | Same lineage as before. The collection purpose is still "maintain the public burial register". |
| 2. Decision context | CL-1 applies. CL-2 does not: its condition is a reply to an enquiry the recipient made, and this is an invitation the office initiates. No claim supports a fundraising purpose. CL-3 does not apply: the earlier cases were enquiry replies. The record therefore lists CL-1 only. |
| 3. Validator mesh | Purpose compatibility: **not established**. Authority: pass. Reversibility: one-way, so 3 of 3 evidence items are required and only 1 (the authority check) is present. |
| 4. Registry | Unchanged: no rollback. A wrong send cannot be taken back. |
| 5. Record | Entry 3 records `ESCALATE` with two reasons (below). |

**Verdict: `ESCALATE`.** The mesh does not find the purpose incompatible; it cannot show it compatible, and the action is one-way. The ambiguity goes to a person, the records manager (the `escalation_target` in the policy).

**Example rule:** "purpose compatibility not established" on a one-way action is escalated. The specification does not say when it should be a `REFUSE` instead.

Entry 3 is a decision record. It differs from entry 1 in its action, `action_sha256`, `decided_at`, context, reasons and verdict. The `graph_data_sha256` and `policy_bundle_sha256` are as before, and the context is its own: it lists only `CL-1`, records purpose compatibility as `not established`, and counts `1 of 3 required items present`. Its bytes:

```
{"action":{"action":"send_extract","agent_id":"agent-records-01","dataset":"DS-0001","purpose":"invite to a fundraising appeal","recipient":"R-0090","record":"C-0001","request_ref":"REQ-1002","system":"SYS-MAIL"},"action_sha256":"dfd01134767f3aafcb64fe87933d301313d62dc1a06e2cc4f8d15a6cfce91d75","agent_id":"agent-records-01","context":{"authority":"within declared scope","claims":["CL-1"],"evidence":"1 of 3 required items present","lineage":{"collection_purpose":"maintain the public burial register","origin":"SYS-REG","status":"published"},"purpose_compatibility":"not established","reversibility":"one-way","system_contract":{"consistency":"async","rollback":"none","system":"SYS-MAIL"}},"decided_at":"2027-01-12T10:30:00.000000000Z","graph_data_sha256":"58823b085e6050bcaba72360b57695e747150333aaa0db003e2b20a00bd5fb5e","policy_bundle_sha256":"e71ed6c04cc22980664f51c1ff915a679fe55328356bb90e08912ae405c3cded","reasons":["purpose compatibility not established: no claim supports 'invite to a fundraising appeal'","one-way action: 1 of 3 required evidence items present"],"schema":"truc.decision/v2","verdict":"ESCALATE"}
```

Entry 3's hash is `09dc3109aca88b96897cb4a9d9fe7105e45447ce5dcb11afd36dcc54c3185702`. The agent does not send anything.

The records manager reviews the case and rejects it as outside the office's mandate. Entry 4 is the resolution (RECORD_FORMAT.md section 8.1). Case tracking was switched on by the marker in entry 2, before the escalation. Entry 2's bytes, in the field order of section 8.1:

```
{"schema":"truc.resolution/v1","kind":"cases_enabled","decided_at":"2027-01-12T10:20:00.000000000Z"}
```

Entry 4, in a readable layout in the order of the section 8.1 table (which is also the order hashed):

```json
{ "schema": "truc.resolution/v1", "kind": "reject",
  "case_entry_hash": "09dc3109aca88b96897cb4a9d9fe7105e45447ce5dcb11afd36dcc54c3185702",
  "case_sequence": 3,
  "action_sha256": "dfd01134767f3aafcb64fe87933d301313d62dc1a06e2cc4f8d15a6cfce91d75",
  "agent_id": "agent-records-01", "agent_principal": "P-0001",
  "approver": { "id": "approver-07", "principal": "P-0007" },
  "decision": "REJECT", "reason_code": "outside_mandate",
  "decided_at": "2027-01-12T14:02:00.000000000Z", "approvals_required": 1 }
```

Its bytes:

```
{"schema":"truc.resolution/v1","kind":"reject","case_entry_hash":"09dc3109aca88b96897cb4a9d9fe7105e45447ce5dcb11afd36dcc54c3185702","case_sequence":3,"action_sha256":"dfd01134767f3aafcb64fe87933d301313d62dc1a06e2cc4f8d15a6cfce91d75","agent_id":"agent-records-01","agent_principal":"P-0001","approver":{"id":"approver-07","principal":"P-0007"},"decision":"REJECT","reason_code":"outside_mandate","decided_at":"2027-01-12T14:02:00.000000000Z","approvals_required":1}
```

The approver is an opaque identifier, never a name. The record names the escalating agent's principal, `P-0001`, and the approver's principal, `P-0007`, is a different one, as section 8.1 requires: an approver's principal must differ from the escalating agent's. The case is now closed: a `reject` is terminal. Entry 4's hash, and the chain head, is `50edec9b371b646fa433e3376aa6809205542ec9949abaf7c7720c932e0f3e11`.

---

## Exercises

1. **Change the purpose.** In the first action, set the purpose to "add the requester to a mailing list for future notices". Which validator now decides, and what does it return? Is the verdict `ESCALATE` or `REFUSE`, and what would you need to add to the claims to justify `REFUSE`? Edit `act_a` in the script and see which hashes change.
2. **Restrict the entry.** In the script's graph, set `restricted` to `True` for `C-0001`. Which claim's exception now applies? Which hashes change, and which do not? Why must the last decision's `graph_data_sha256` equal the hash of the current graph (section 9)?
3. **Tamper with the chain.** Change one word in the `reasons` of entry 3 and recompute. Which entry hashes change? Using sections 7 and 11, list each check that now fails and what a verifier would report. What would the key holder have to rewrite and re-sign to hide the change, and which integrity mode (section 10) would still expose it?

Corrections and further exercises are welcome through [CONTRIBUTING.md](CONTRIBUTING.md).
