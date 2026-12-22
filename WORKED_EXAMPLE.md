# Worked example: one agent action through five layers

This example takes one synthetic action through the five layers of the specification and shows what the sealed record holds. It is for learning. It is not normative: where it differs from the [README](README.md) or [RECORD_FORMAT.md](RECORD_FORMAT.md), those documents win.

Everything here is invented: the office, the identifiers, the dates and the policy. No personal data is used. The hashes are real: [`worked-example/check_hashes.py`](worked-example/check_hashes.py) rebuilds them from the rules in RECORD_FORMAT.md (standard library only, `python3 -I worked-example/check_hashes.py`). It does not make signatures, which need keys.

Where the specification leaves something open, this example makes a simple choice and says so. Those choices are marked **example rule**.

---

## The situation

A borough records office keeps a published burial register (system `SYS-REG`, dataset `DS-0001`). An agent, `agent-records-01`, answers enquiries. It has received request `REQ-1001` from requester `R-0042`, a family-history enquirer, asking for the register extract for entry `C-0001`.

The agent proposes this action:

```json
{"action":"send_extract","agent_id":"agent-records-01","dataset":"DS-0001","record":"C-0001",
 "purpose":"respond to a family-history enquiry","recipient":"R-0042",
 "request_ref":"REQ-1001","system":"SYS-MAIL"}
```

The governance layer sees it before anything is sent. `SYS-MAIL` is the office's outbound email service.

## Layer 1: data substrate

The substrate answers the lineage query for `C-0001`:

| Question | Answer |
|---|---|
| Origin system | `SYS-REG` |
| Collection purpose | maintain the public burial register |
| Transformations | none (the extract is the published fields) |
| Governance status | published; not restricted |
| Identity resolution | `C-0001` in the register is the same entry as `ARCH-9` in the scan store |

**Decision:** no decision here. The layer supplies facts. It is the reason the next layer can ask what the data was collected for. Without the collection purpose, the purpose check below would be guesswork.

These facts are held as `GRAPH_DATA` in the artifact, so a later reader can see what the decision was made against. Its hash, `graph_data_sha256`, is `d7f9afe9…8a6c`.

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

**Example rule:** the office's policy asks for the following number of supporting items, from the claims and checks above, before an action may proceed automatically: read-only 1, idempotent 2, one-way 3, destructive 3. The items here are the purpose claim, the authority check and a precedent. All three are present: 3 of 3.

**Verdict: `ALLOW`**, with no reasons recorded because nothing was in doubt.

The policy that produced this is held as a policy bundle. Its hash, `policy_bundle_sha256`, is `e71ed6c0…ded`.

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

```json
{
  "schema": "truc.decision/v2",
  "agent_id": "agent-records-01",
  "decided_at": "2027-01-12T10:15:00.000000000Z",
  "action_sha256": "795f3038e9877abf56704f4a1ad13499ef9e17b2b0a14392da500c1f9842aa70",
  "action": { "...": "the action shown at the top" },
  "context": {
    "lineage": { "origin": "SYS-REG", "collection_purpose": "maintain the public burial register", "status": "published" },
    "claims": ["CL-1", "CL-2", "CL-3"],
    "purpose_compatibility": "compatible",
    "authority": "within declared scope",
    "reversibility": "one-way",
    "evidence": "3 of 3 required",
    "system_contract": { "system": "SYS-MAIL", "consistency": "async", "rollback": "none" }
  },
  "policy_bundle_sha256": "e71ed6c04cc22980664f51c1ff915a679fe55328356bb90e08912ae405c3cded",
  "graph_data_sha256": "d7f9afe98331e1e9bc3313e88596d7a53eb271aabe4a994613d4a3a3d7738a6c",
  "verdict": "ALLOW",
  "reasons": []
}
```

What the record lets a reader do:

- **Tie the decision to the exact action.** `action_sha256` is the SHA-256 of the action document as received.
- **Tie it to the rules and facts in force.** The two hashes resolve to the policy bundle and `GRAPH_DATA` held in the same file (section 9).
- **Place it in order.** Entry 1 links to the genesis head, `9e2f687b…6a73`. Its entry hash is `68dc80d5c8e389069d1f526378942c8938b8adfcfdb20c460850e348811d7dd1`. The file's `audit_chain_head` names the last entry, and the header field is under the seal, so a cut chain is detected.
- **Check it without trusting the office.** A verifier holding the writer's public key follows the procedure in section 11. The entry is signed (section 7); the signature value is not shown here.

---

## Variant: the purpose does not match

Later the same day the agent proposes the same kind of action for `REQ-1002`, from requester `R-0090`:

```json
{"action":"send_extract","agent_id":"agent-records-01","dataset":"DS-0001","record":"C-0001",
 "purpose":"invite to a fundraising appeal","recipient":"R-0090",
 "request_ref":"REQ-1002","system":"SYS-MAIL"}
```

| Layer | What happens |
|---|---|
| 1. Data substrate | Same lineage as before. The collection purpose is still "maintain the public burial register". |
| 2. Decision context | CL-1 applies. CL-2 does not: its condition is a reply to an enquiry the recipient made, and this is an invitation the office initiates. No claim supports a fundraising purpose. CL-3 does not apply: the earlier cases were enquiry replies. |
| 3. Validator mesh | Purpose compatibility: **not established**. Authority: pass. Reversibility: one-way, so 3 of 3 evidence items are required and only 1 is present. |
| 4. Registry | Unchanged: no rollback. A wrong send cannot be taken back. |
| 5. Record | Entry 3 records `ESCALATE` with two reasons (below). |

**Verdict: `ESCALATE`.** The mesh does not find the purpose incompatible; it cannot show it compatible, and the action is one-way. The ambiguity goes to a person, the records manager (the `escalation_target` in the policy).

```json
{ "schema": "truc.decision/v2", "agent_id": "agent-records-01",
  "decided_at": "2027-01-12T10:30:00.000000000Z",
  "action_sha256": "dfd01134767f3aafcb64fe87933d301313d62dc1a06e2cc4f8d15a6cfce91d75",
  "verdict": "ESCALATE",
  "reasons": [
    "purpose compatibility not established: no claim supports 'invite to a fundraising appeal'",
    "one-way action: 1 of 3 required evidence items present" ],
  "...": "action, context and the two hashes as before" }
```

Entry 3's hash is `7b15d18a6cdb49282edfd85334264c1ac1dbf04ff2b61045a6757bed7209b336`. The agent does not send anything.

The records manager reviews the case and rejects it as outside the office's mandate. Entry 4 is the resolution (RECORD_FORMAT.md section 8.1). Case tracking was switched on by the marker in entry 2, before the escalation:

```json
{ "schema": "truc.resolution/v1", "kind": "reject",
  "case_entry_hash": "7b15d18a6cdb49282edfd85334264c1ac1dbf04ff2b61045a6757bed7209b336",
  "case_sequence": 3,
  "action_sha256": "dfd01134767f3aafcb64fe87933d301313d62dc1a06e2cc4f8d15a6cfce91d75",
  "agent_id": "agent-records-01",
  "approver": { "id": "approver-07", "principal": "P-0007" },
  "decision": "REJECT", "reason_code": "outside_mandate",
  "decided_at": "2027-01-12T14:02:00.000000000Z", "approvals_required": 1 }
```

The approver is an opaque identifier, never a name. The principal differs from the agent's, as section 8.1 requires. The case is now closed: a `reject` is terminal. Entry 4's hash, and the chain head, is `975528733b9f779068f6f17ebdf5427ede5c8793c7805ba2e7b50cb0af92c3e3`.

---

## Exercises

1. **Change the purpose.** In the first action, set the purpose to "update the burial register". Which validator now decides, and what does it return? Is the verdict `ESCALATE` or `REFUSE`, and what would you need to add to the claims to justify your choice? Edit `act_a` in the script and see which hashes change.
2. **Restrict the entry.** In the script's graph, set `restricted` to `True` for `C-0001`. Which claim's exception now applies? Which hashes change, and which do not? Why must the last decision's `graph_data_sha256` equal the hash of the current graph (section 9)?
3. **Tamper with the chain.** Change one word in the `reasons` of entry 3 and recompute. Which entry hashes change? Using sections 7 and 11, list each check that now fails and what a verifier would report. What would the key holder have to rewrite and re-sign to hide the change, and which integrity mode (section 10) would still expose it?

Corrections and further exercises are welcome through [CONTRIBUTING.md](CONTRIBUTING.md).
