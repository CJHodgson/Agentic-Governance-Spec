#!/usr/bin/env python3
"""Rebuild the hashes shown in WORKED_EXAMPLE.md from the rules in RECORD_FORMAT.md.

Standard library only. All names and values are synthetic. Signatures are not
produced: they need keys, and the example is about what the record holds.
Run: python3 -I worked-example/check_hashes.py
"""
import datetime, hashlib, json, struct

def nanos(iso):
    d = datetime.datetime.fromisoformat(iso[:19]).replace(tzinfo=datetime.timezone.utc)
    return int(d.timestamp()) * 10**9

def sha(b): return hashlib.sha256(b).digest()
def u32(n): return struct.pack(">I", n)
def u64(n): return struct.pack(">Q", n)
def lp(b): return u32(len(b)) + b
def js(o): return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()

# --- canonical GraphData encoding (RECORD_FORMAT.md section 9) ---
def varint(n):
    out = bytearray()
    while True:
        b = n & 0x7F; n >>= 7
        out.append(b | (0x80 if n else 0))
        if not n: return bytes(out)
def fld(num, payload): return varint(num << 3 | 2) + varint(len(payload)) + payload
def s(num, text): return fld(num, text.encode()) if text else b""
def pv(v):
    if isinstance(v, bool): return varint(4 << 3) + (b"\x01" if v else b"\x00")
    if isinstance(v, int): return varint(2 << 3) + varint(v & (2**64 - 1))
    return fld(1, v.encode())
def pmap(num, props):
    return b"".join(fld(num, fld(1, k.encode()) + fld(2, pv(props[k])))
                    for k in sorted(props, key=lambda k: k.encode()))
def node(i, labels, props):
    return s(1, i) + b"".join(fld(2, l.encode()) for l in labels) + pmap(3, props)
def rel(i, t, a, b, props=None):
    return s(1, i) + s(2, t) + s(3, a) + s(4, b) + pmap(5, props or {})
def graph(nodes, rels): return b"".join(fld(1, n) for n in nodes) + b"".join(fld(2, r) for r in rels)

# self-test against test-vectors/record-format-v2.json
vec = graph([node("dataset-0001", ["Dataset"], {"age_days": 30, "region": "UK", "special": False})], [])
assert sha(vec).hex() == "6707450811ca60cef6821f5d7a72d5a4c2a4d43ebde907f49ee088a7c08c5718", "encoder disagrees with the vector"

GRAPH = graph(
    [node("DS-0001", ["Dataset"], {"collection_purpose": "maintain the public burial register", "published": True}),
     node("C-0001", ["Record"], {"restricted": False})],
    [rel("E-1", "PART_OF", "C-0001", "DS-0001")])
GRAPH_HASH = sha(GRAPH).hex()

# --- policy bundle encoding (section 9.1) ---
modules = {
    "truc.bundle.json": b'{"schema":"truc.bundle/v1"}',
    "ruleset.records-office.json": js({"evidence_required": {"read-only": 1, "idempotent": 2, "one-way": 3, "destructive": 3},
                                       "escalation_target": "records-manager"}),
}
BUNDLE = b"".join(lp(n.encode()) + lp(modules[n]) for n in sorted(modules, key=lambda n: n.encode()))
BUNDLE_HASH = sha(BUNDLE).hex()

# --- the actions ---
act_a = {"action": "send_extract", "agent_id": "agent-records-01", "dataset": "DS-0001", "record": "C-0001",
         "recipient": "R-0042", "request_ref": "REQ-1001", "system": "SYS-MAIL",
         "purpose": "respond to a family-history enquiry"}
act_b = dict(act_a, recipient="R-0090", request_ref="REQ-1002", purpose="invite to a fundraising appeal")

def decision(act, when, verdict, reasons, ctx):
    return {"schema": "truc.decision/v2", "agent_id": "agent-records-01", "decided_at": when,
            "action_sha256": sha(js(act)).hex(), "action": act, "context": ctx,
            "policy_bundle_sha256": BUNDLE_HASH, "graph_data_sha256": GRAPH_HASH,
            "verdict": verdict, "reasons": reasons}

ctx_a = {"lineage": {"origin": "SYS-REG", "collection_purpose": "maintain the public burial register", "status": "published"},
         "claims": ["CL-1", "CL-2", "CL-3"], "purpose_compatibility": "compatible",
         "authority": "within declared scope", "reversibility": "one-way", "evidence": "3 of 3 required",
         "system_contract": {"system": "SYS-MAIL", "consistency": "async", "rollback": "none"}}
ctx_b = dict(ctx_a, claims=["CL-1", "CL-2"], purpose_compatibility="not established", evidence="1 of 3 required")

d1 = decision(act_a, "2027-01-12T10:15:00.000000000Z", "ALLOW", [], ctx_a)
d2 = {"schema": "truc.resolution/v1", "kind": "cases_enabled", "decided_at": "2027-01-12T10:20:00.000000000Z"}
d3 = decision(act_b, "2027-01-12T10:30:00.000000000Z", "ESCALATE",
              ["purpose compatibility not established: no claim supports 'invite to a fundraising appeal'",
               "one-way action: 1 of 3 required evidence items present"], ctx_b)

GENESIS = sha(b"lgt.io/truc/v1/audit-chain/genesis")
chain, prev = [], GENESIS
def add(seq, nanos, rec):
    global prev
    inline = js(rec)
    h = sha(u64(seq) + lp(prev) + u32(1) + u64(nanos) + b"\x01" + lp(inline))
    chain.append((seq, prev.hex(), h.hex(), rec)); prev = h
    return h
add(1, nanos(d1["decided_at"]), d1)
add(2, nanos(d2["decided_at"]), d2)
h3 = add(3, nanos(d3["decided_at"]), d3)
d4 = {"schema": "truc.resolution/v1", "kind": "reject", "case_entry_hash": h3.hex(), "case_sequence": 3,
      "action_sha256": d3["action_sha256"], "agent_id": "agent-records-01",
      "approver": {"id": "approver-07", "principal": "P-0007"}, "decision": "REJECT",
      "reason_code": "outside_mandate", "decided_at": "2027-01-12T14:02:00.000000000Z", "approvals_required": 1}
add(4, nanos(d4["decided_at"]), d4)

if __name__ == "__main__":
    print("graph_data_sha256     ", GRAPH_HASH)
    print("policy_bundle_sha256  ", BUNDLE_HASH)
    print("action A sha256       ", d1["action_sha256"])
    print("action B sha256       ", d3["action_sha256"])
    print("genesis               ", GENESIS.hex())
    for seq, p, h, rec in chain:
        print(f"entry {seq}: prev={p[:16]}… hash={h}")
    print("audit_chain_head      ", chain[-1][2])
