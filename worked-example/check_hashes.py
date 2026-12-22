#!/usr/bin/env python3
"""Optional: rebuild the hashes shown in WORKED_EXAMPLE.md from the rules in RECORD_FORMAT.md.

WORKED_EXAMPLE.md can be read and followed without running this. It is here so a
reader can check the numbers, or change the example and see what changes. Standard
library only. All names and values are synthetic. Signatures are not produced: they
need keys, and the example is about what the record holds.

Run:        python3 -I worked-example/check_hashes.py
Show bytes: python3 -I worked-example/check_hashes.py --show
            (prints the exact bytes that are hashed: the action, each inline
            record and the policy module, as the document displays them)
"""
import datetime, hashlib, json, struct, sys

def nanos(iso):
    d = datetime.datetime.fromisoformat(iso[:19]).replace(tzinfo=datetime.timezone.utc)
    return int(d.timestamp()) * 10**9

def sha(b): return hashlib.sha256(b).digest()
def u32(n): return struct.pack(">I", n)
def u64(n): return struct.pack(">Q", n)
def lp(b): return u32(len(b)) + b

# Example rules for the bytes of a JSON document (the format fixes neither):
#   js: compact, keys in ascending order. Used for the action and for decision records.
#   jo: compact, keys in the order the dict was built. Used for resolution records,
#       whose field order RECORD_FORMAT.md section 8.1 fixes (the order of its table).
def js(o): return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
def jo(o): return json.dumps(o, separators=(",", ":"), ensure_ascii=False).encode()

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
# The vector has no relationships, so the encoding of a Relationship (fields 1 to 5)
# is not covered by that test. It was checked by hand against the .proto in
# RECORD_FORMAT.md section 9.

# The order of nodes and relationships is fixed by RECORD_FORMAT.md section 9: nodes by
# kind (the first label): Dataset, System, Operation, then any other kind by kind name;
# each group by node_id, bytewise on UTF-8 (operations by system_id, then operation_id);
# then relationships by relationship_id. The lists are written out below in that order,
# and the script checks that sorting them by the rule leaves them where they are.
NODES = [  # (node_id, labels, properties)
    ("DS-0001", ["Dataset"], {"collection_purpose": "maintain the public burial register", "published": True}),
    ("SYS-REG", ["System"], {}),
    ("SYS-SCAN", ["System"], {}),
    ("ARCH-9", ["Record"], {}),
    ("C-0001", ["Record"], {"restricted": False, "status": "published", "transformations": "none"}),
]
RELS = [  # (relationship_id, type, start_node_id, end_node_id)
    ("E-1", "PART_OF", "C-0001", "DS-0001"),
    ("E-2", "HELD_IN", "DS-0001", "SYS-REG"),
    ("E-3", "HELD_IN", "ARCH-9", "SYS-SCAN"),
    ("E-4", "SAME_AS", "C-0001", "ARCH-9"),
]
def _nkey(n):
    kind = n[1][0]
    group = {"Dataset": 0, "System": 1, "Operation": 2}.get(kind, 3)
    return (group, kind.encode() if group == 3 else b"", n[0].encode())
assert NODES == sorted(NODES, key=_nkey), "nodes are not in the order of section 9"
assert RELS == sorted(RELS, key=lambda r: r[0].encode()), "relationships are not in the order of section 9"
GRAPH = graph([node(i, l, p) for i, l, p in NODES], [rel(*r) for r in RELS])
GRAPH_HASH = sha(GRAPH).hex()

# --- policy bundle encoding (section 9.1) ---
RULESET = js({"evidence_required": {"read-only": 1, "idempotent": 2, "one-way": 3, "destructive": 3},
              "escalation_target": "records-manager"})
modules = {
    "truc.bundle.json": b'{"schema":"truc.bundle/v1"}',
    "ruleset.records-office.json": RULESET,
}
BUNDLE = b"".join(lp(n.encode()) + lp(modules[n]) for n in sorted(modules, key=lambda n: n.encode()))
BUNDLE_HASH = sha(BUNDLE).hex()

# --- the actions (the bytes below are the action document as received) ---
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
         "authority": "within declared scope", "reversibility": "one-way",
         "evidence": "3 of 3 required items present",
         "system_contract": {"system": "SYS-MAIL", "consistency": "async", "rollback": "none"}}
# The variant has its own context: only CL-1 applies, purpose compatibility is not
# established and one required item (the authority check) is present.
ctx_b = dict(ctx_a, claims=["CL-1"], purpose_compatibility="not established",
             evidence="1 of 3 required items present")

d1 = decision(act_a, "2027-01-12T10:15:00.000000000Z", "ALLOW", [], ctx_a)
# Resolution records: fields in the order of the table in RECORD_FORMAT.md section 8.1.
d2 = {"schema": "truc.resolution/v1", "kind": "cases_enabled", "decided_at": "2027-01-12T10:20:00.000000000Z"}
d3 = decision(act_b, "2027-01-12T10:30:00.000000000Z", "ESCALATE",
              ["purpose compatibility not established: no claim supports 'invite to a fundraising appeal'",
               "one-way action: 1 of 3 required evidence items present"], ctx_b)

GENESIS = sha(b"lgt.io/truc/v1/audit-chain/genesis")
chain, prev = [], GENESIS
def add(seq, nanos, inline):
    global prev
    h = sha(u64(seq) + lp(prev) + u32(1) + u64(nanos) + b"\x01" + lp(inline))
    chain.append((seq, prev.hex(), h.hex(), inline)); prev = h
    return h
add(1, nanos(d1["decided_at"]), js(d1))
add(2, nanos(d2["decided_at"]), jo(d2))
h3 = add(3, nanos(d3["decided_at"]), js(d3))
d4 = {"schema": "truc.resolution/v1", "kind": "reject", "case_entry_hash": h3.hex(), "case_sequence": 3,
      "action_sha256": d3["action_sha256"], "agent_id": "agent-records-01", "agent_principal": "P-0001",
      "approver": {"id": "approver-07", "principal": "P-0007"}, "decision": "REJECT",
      "reason_code": "outside_mandate", "decided_at": "2027-01-12T14:02:00.000000000Z", "approvals_required": 1}
add(4, nanos(d4["decided_at"]), jo(d4))

if __name__ == "__main__":
    print("graph_data_sha256     ", GRAPH_HASH)
    print("graph bytes (hex)     ", GRAPH.hex())
    print("policy_bundle_sha256  ", BUNDLE_HASH)
    print("action A sha256       ", d1["action_sha256"])
    print("action B sha256       ", d3["action_sha256"])
    print("genesis               ", GENESIS.hex())
    for seq, p, h, inline in chain:
        print(f"entry {seq}: prev={p[:16]}… hash={h}")
    print("audit_chain_head      ", chain[-1][2])
    if "--show" in sys.argv:
        print("\n--- bytes hashed ---")
        print("action A:", js(act_a).decode())
        print("action B:", js(act_b).decode())
        print("graph data (hex):", GRAPH.hex())
        print("ruleset module:", RULESET.decode())
        for seq, p, h, inline in chain:
            print(f"entry {seq} inline record:", inline.decode())
