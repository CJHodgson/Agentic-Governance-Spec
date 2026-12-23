#!/usr/bin/env python3
"""Independent check of record-format-v2.json using only the Python standard library.
Recomputes every hash in the vectors from the described rules (not from any engine code)."""
import base64, hashlib, hmac, json, struct, sys

V = json.load(open(sys.argv[1]))
H = lambda b: hashlib.sha256(b).digest()
x = bytes.fromhex
fails = []
def eq(name, got, want):
    if got != want:
        fails.append(name); print("FAIL", name, "\n  got ", got.hex() if isinstance(got, bytes) else got, "\n  want", want.hex() if isinstance(want, bytes) else want)
    else:
        print("ok  ", name)

u32 = lambda n: struct.pack(">I", n)
u64 = lambda n: struct.pack(">Q", n)
lp = lambda b: u32(len(b)) + b

# ---- minimal protobuf reader (varint / length-delimited only) ----
def varint(b, i):
    n = s = 0
    while True:
        c = b[i]; i += 1; n |= (c & 0x7f) << s; s += 7
        if not c & 0x80: return n, i
def fields(b):
    i, out = 0, []
    while i < len(b):
        k, i = varint(b, i); f, w = k >> 3, k & 7
        if w == 0: v, i = varint(b, i)
        elif w == 2:
            n, i = varint(b, i); v = b[i:i+n]; i += n
        else: raise ValueError("wire type %d" % w)
        out.append((f, v))
    return out

A = V["artifact"]
raw = base64.b64decode(A["file_base64"])
top = fields(raw)
get = lambda f: [v for k, v in top if k == f]
fmt_v = get(1)[0]; art_id = get(2)[0].decode(); created = get(3)[0]
mode = get(4)[0] if get(4) else 0
ap = dict(fields(get(5)[0])); head = get(6)[0] if get(6) else b""
tree = dict((k, v) for k, v in fields(get(8)[0]) if k == 1)
secs = []
for sb in get(10):
    d = dict(fields(sb)); secs.append((d.get(1, 0), d.get(2, b""), d.get(3, b""), d.get(4, 0)))
eq("artifact_id", art_id.encode(), A["artifact_id"].encode())

# ---- section hashes and merkle root ----
secs.sort(key=lambda s: s[0])
leaves = [H(u32(t) + lp(n) + u32(sv) + lp(p)) for (t, p, n, sv) in secs]
for (t, *_), lf, want in zip(secs, leaves, A["section_hashes"]):
    eq("section hash type %d" % t, lf, x(want["hash_hex"]))
def merkle(ls):
    if not ls: return H(b"lgt.io/truc/v1/integrity-tree/empty-sections")
    while len(ls) > 1:
        ls = [H(ls[i] + (ls[i+1] if i+1 < len(ls) else ls[i])) for i in range(0, len(ls), 2)]
    return ls[0]
content_root = merkle(leaves)

# ---- header fields ----
domain = b"lgt.io/truc/v2/integrity-tree/header-field"
hf = [
 ("format_version", u32(fmt_v)), ("artifact_id", art_id.encode()), ("created_at", u64(created)),
 ("integrity_mode", u32(mode)),
 ("algorithm_params", u32(ap.get(1, 0)) + u32(ap.get(2, 0)) + u32(ap.get(3, 0))),
 ("audit_chain_head", head),
]
hhs = [H(domain + lp(n.encode()) + lp(v)) for n, v in hf]
for (n, _), h, want in zip(hf, hhs, A["header_field_hashes"]):
    eq("header field " + n, h, x(want["hash_hex"]))
header = H(b"".join(hhs))
root = H(content_root + header)
eq("integrity root", root, x(A["integrity_root_hex"]))
eq("root stored in file", tree[1], root)
_hf0 = [("format_version", u32(2)), ("artifact_id", A["artifact_id"].encode()), ("created_at", u64(A["created_at_unix_nanos"])),
        ("integrity_mode", u32(1)), ("algorithm_params", u32(1) + u32(1) + u32(2)), ("audit_chain_head", b"")]
_hh0 = H(b"".join(H(domain + lp(n.encode()) + lp(v)) for n, v in _hf0))
eq("empty-sections root", H(merkle([]) + _hh0), x(V["empty_artifact"]["integrity_root_hex"]))

# ---- chain ----
genesis = H(b"lgt.io/truc/v1/audit-chain/genesis")
eq("genesis head", genesis, x(V["chain"]["genesis_head_hex"]))
prev = genesis
for e in V["chain"]["entries"]:
    dec = x(e["decision_hex"])
    body = u64(e["sequence_number"]) + lp(x(e["prev_head_hash_hex"])) + u32(e["integrity_mode"]) + u64(e["recorded_at_unix_nanos"]) + bytes([e["decision_kind"]]) + lp(dec)
    eq("entry %d prev link" % e["sequence_number"], x(e["prev_head_hash_hex"]), prev)
    h = H(body)
    eq("entry %d hash" % e["sequence_number"], h, x(e["entry_hash_hex"]))
    eq("entry %d signed message" % e["sequence_number"],
       b"lgt.io/truc/v1/audit-chain/entry-signature" + lp(A["artifact_id"].encode())[0:0] + u32(len(A["artifact_id"])) + A["artifact_id"].encode() + h,
       x(e["signed_message_hex"]))
    prev = h
eq("audit_chain_head in header (entry 2)", head, x(V["chain"]["entries"][1]["entry_hash_hex"]))

# ---- resolutions (section 8.1): a second standalone chain, plus an unrecognised-schema entry ----
KNOWN_SCHEMAS = {"truc.decision/v1", "truc.decision/v2", "truc.resolution/v1"}
eq("resolutions genesis head", genesis, x(V["resolutions"]["genesis_head_hex"]))
prev = genesis
for e in V["resolutions"]["entries"]:
    dec = x(e["decision_hex"])
    body = u64(e["sequence_number"]) + lp(x(e["prev_head_hash_hex"])) + u32(e["integrity_mode"]) + u64(e["recorded_at_unix_nanos"]) + bytes([e["decision_kind"]]) + lp(dec)
    eq("resolution entry %d prev link" % e["sequence_number"], x(e["prev_head_hash_hex"]), prev)
    h = H(body)
    eq("resolution entry %d hash" % e["sequence_number"], h, x(e["entry_hash_hex"]))
    eq("resolution entry %d signed message" % e["sequence_number"],
       b"lgt.io/truc/v1/audit-chain/entry-signature" + lp(A["artifact_id"].encode()) + h,
       x(e["signed_message_hex"]))
    schema = json.loads(e["decision_text"])["schema"]
    outcome = "RECOGNIZED" if schema in KNOWN_SCHEMAS else "NOT VERIFIED"
    eq("resolution entry %d schema outcome (%s)" % (e["sequence_number"], schema), outcome, e["expected_schema_outcome"])
    prev = h

# ---- keys ----
sk = V["signing_key"]
eq("signing key fingerprint", H(x(sk["ed25519_public_hex"]) + x(sk["ml_dsa_65_public_hex"])), x(sk["fingerprint_hex"]))
r = V["recipient"]
eq("recipient fingerprint", H(b"truc-recipient-key/X-Wing/" + x(r["x_wing_public_key_hex"])), x(r["fingerprint_hex"]))

# ---- key wrap KDF and AAD (HKDF-SHA256, RFC 5869) ----
w = r["wrap_example"]
def hkdf(ikm, info, n):
    prk = hmac.new(b"\x00" * 32, ikm, hashlib.sha256).digest()
    okm, t = b"", b""
    i = 1
    while len(okm) < n:
        t = hmac.new(prk, t + info + bytes([i]), hashlib.sha256).digest(); okm += t; i += 1
    return okm[:n]
dom = "lgt.io/truc/v1/content-key-wrap"
fp = x(r["fingerprint_hex"])
eq("wrapping key", hkdf(x(w["shared_secret_hex"]), (dom + "/key/" + fp.hex()).encode(), 32), x(w["wrapping_key_hex"]))
aad = (dom + "/aad/").encode()
for f in (fp, x(w["ml_kem_ciphertext_hex"]), x(w["x25519_ciphertext_hex"])):
    aad += str(len(f)).encode() + b":" + f
eq("wrap aad", aad, x(w["aad_hex"]))
eq("wrapped key starts with nonce", x(w["wrapped_content_key_hex"])[:12], x(w["nonce_hex"]))
eq("wrapped key length (12 + 32 + 16)", len(x(w["wrapped_content_key_hex"])), 60)

# ---- policy bundle hash ----
eq("policy bundle sha256", H(x(A["policy_bundle_hex"])), x(A["policy_bundle_sha256_hex"]))

# ---- policy bundle encoding (section 9.1), written from the rules in the document ----
PB = V["policy_bundle_encoding"]
def encode_bundle(mods):
    # modules in ascending order of the bytes of their names; lp(name) || lp(source); nothing else
    return b"".join(lp(n) + lp(s) for n, s in sorted(mods, key=lambda m: m[0]))
_mods = [(m["name"].encode(), m["source_text"].encode()) for m in PB["modules"]]
_marker = (PB["marker_module"]["name"].encode(), PB["marker_module"]["source_text"].encode())
eq("bundle marker source is exactly 27 bytes", len(_marker[1]), 27)
for _label, _key, _m in (("with marker", "with_marker", _mods + [_marker]), ("without marker", "without_marker", _mods)):
    _enc = encode_bundle(_m)
    eq("bundle encoding %s: bytes" % _label, _enc, x(PB[_key]["bundle_data_hex"]))
    eq("bundle encoding %s: length" % _label, len(_enc), PB[_key]["length_bytes"])
    eq("bundle encoding %s: sha256" % _label, H(_enc), x(PB[_key]["sha256_hex"]))
eq("bundle without marker is the first 48 bytes of the one with it", x(PB["with_marker"]["bundle_data_hex"])[:48], x(PB["without_marker"]["bundle_data_hex"]))


# ---- canonical GraphData encoding, written from the rules in the document ----
def tag(f, w): return bytes([(f << 3) | w])
def vi(n):
    out = b""
    while True:
        b = n & 0x7f; n >>= 7
        if n: out += bytes([b | 0x80])
        else: return out + bytes([b])
def ld(f, b): return tag(f, 2) + vi(len(b)) + b
def prop(v):
    if isinstance(v, str): return ld(1, v.encode())
    if isinstance(v, bool): return tag(4, 0) + vi(1 if v else 0) if v else tag(4, 0) + vi(0)  # oneof: present even when false
    if isinstance(v, int): return tag(2, 0) + vi(v & 0xFFFFFFFFFFFFFFFF)
def node(nid, labels, props):
    b = ld(1, nid.encode()) + b"".join(ld(2, l.encode()) for l in labels)
    for k in sorted(props, key=lambda s: s.encode()):
        b += ld(3, ld(1, k.encode()) + ld(2, prop(props[k])))
    return b
g = ld(1, node("dataset-0001", ["Dataset"], {"region": "UK", "age_days": 30, "special": False}))
eq("graph data canonical encoding", g, x(V["graph_data"]["deterministic_encoding_hex"]))
eq("graph data sha256", H(g), x(V["graph_data"]["sha256_hex"]))


# ---- order of nodes and relationships (document section 9) ----
def pmap(f, props):
    return b"".join(ld(f, ld(1, k.encode()) + ld(2, prop(props[k]))) for k in sorted(props, key=lambda s: s.encode()))
def jnode(n): return ld(1, n["node_id"].encode()) + b"".join(ld(2, l.encode()) for l in n["labels"]) + pmap(3, n["properties"])
def jrel(r):
    b = b"".join(ld(f, r[k].encode()) for f, k in ((1, "relationship_id"), (2, "type"), (3, "start_node_id"), (4, "end_node_id")) if r[k])
    return b + pmap(5, r["properties"])
def graph_bytes(nodes, rels):
    return b"".join(ld(1, jnode(n)) for n in nodes) + b"".join(ld(2, jrel(r)) for r in rels)

# The defined order, written from the rules: kind is the first label; Dataset, System, Operation,
# then any other kind by kind name; each group by node_id (bytewise on UTF-8), except Operation,
# which goes by the string properties system_id then operation_id, then node_id; then
# relationships by relationship_id.
def nkey(n):
    kind = n["labels"][0] if n["labels"] else ""
    sp = lambda k: n["properties"].get(k, "") if isinstance(n["properties"].get(k, ""), str) else ""
    nid = n["node_id"].encode()
    if kind == "Dataset": return (0, (), nid)
    if kind == "System": return (1, (), nid)
    if kind == "Operation": return (2, (sp("system_id").encode(), sp("operation_id").encode()), nid)
    return (3, (kind.encode(),), nid)
def defined_order(nodes, rels):
    return (sorted(nodes, key=nkey), sorted(rels, key=lambda r: r["relationship_id"].encode()))

GO = V["graph_data_ordered"]
N0, R0 = GO["nodes"], GO["relationships"]
kinds = [(n["labels"] or [""])[0] for n in N0]
eq("ordered graph has several nodes of each kind", all(kinds.count(k) >= 2 for k in ("Dataset", "System", "Operation")) and len(R0) >= 2, True)
eq("ordered graph lists its nodes and relationships in the defined order", defined_order(N0, R0), (N0, R0))
gb = graph_bytes(N0, R0)
eq("ordered graph canonical encoding", gb, x(GO["deterministic_encoding_hex"]))
eq("ordered graph sha256", H(gb), x(GO["sha256_hex"]))
# The system pair "a" / "a-b": ordered by system id, "a" comes first; by composed node id it would not.
ops = [n["node_id"] for n in N0 if n["labels"][0] == "Operation"]
eq("operation a/x is before a-b/x (by system id)", ops.index("operation:a/x") < ops.index("operation:a-b/x"), True)
eq("by composed node id the order would be reversed", sorted(ops, key=lambda s: s.encode()).index("operation:a-b/x") < sorted(ops, key=lambda s: s.encode()).index("operation:a/x"), True)
# Reordered encodings: each gives a different hash from the defined order, and its recorded hash is right.
wrong = [
    (N0[:6] + sorted(N0[6:10], key=lambda n: n["node_id"].encode()) + N0[10:], R0),
    (N0, sorted(R0, key=lambda r: int(r["relationship_id"].split("-")[1]))),
    (sorted(N0, key=lambda n: n["node_id"].encode()), R0),
]
eq("three reordered encodings are given", len(GO["reordered"]), len(wrong))
for i, ((wn, wr), rec) in enumerate(zip(wrong, GO["reordered"])):
    wb = graph_bytes(wn, wr)
    eq("reordered encoding %d: bytes" % (i + 1), wb, x(rec["deterministic_encoding_hex"]))
    eq("reordered encoding %d: sha256" % (i + 1), H(wb), x(rec["sha256_hex"]))
    eq("reordered encoding %d: hash differs from the defined order" % (i + 1), H(wb) != H(gb), True)


# Edge cases the rule already decides: a missing or non-string system_id counts as the empty string,
# a node with no labels has the empty kind, and a lower-case kind ("dataset") is not "Dataset".
GE = V["graph_data_ordered_edge_cases"]
NE, RE = GE["nodes"], GE["relationships"]
ops_e = [n for n in NE if (n["labels"] or [""])[0] == "Operation"]
eq("edge-case graph has an operation with no system_id and one with a non-string system_id",
   (any("system_id" not in n["properties"] for n in ops_e), any(not isinstance(n["properties"].get("system_id", ""), str) for n in ops_e)), (True, True))
eq("edge-case graph has a node with no labels and a node of kind dataset",
   (any(n["labels"] == [] for n in NE), any(n["labels"][:1] == ["dataset"] for n in NE)), (True, True))
eq("edge-case graph lists its nodes and relationships in the defined order", defined_order(NE, RE), (NE, RE))
eq("edge-case operations: missing and non-string system_id come first, in operation_id order",
   [n["node_id"] for n in ops_e], ["operation:intsys-a", "operation:nosys-b", "operation:aaa", "operation:z/1"])
eq("edge-case other kinds: empty kind, then Record, then dataset",
   [(n["labels"] or [""])[0] for n in NE if (n["labels"] or [""])[0] not in ("Dataset", "System", "Operation")], ["", "Record", "dataset"])
geb = graph_bytes(NE, RE)
eq("edge-case graph canonical encoding", geb, x(GE["deterministic_encoding_hex"]))
eq("edge-case graph sha256", H(geb), x(GE["sha256_hex"]))
def fold_key(n):  # wrong: kind compared without regard to case
    kind = (n["labels"][0] if n["labels"] else "")
    k = nkey(n); return nkey({**n, "labels": [kind.capitalize()]}) if kind.lower() == "dataset" else k
wrong_e = [
    sorted(NE, key=lambda n: (nkey(n)[0], n["node_id"].encode() if nkey(n)[0] == 2 else nkey(n)[1:])),
    sorted(NE, key=fold_key),
    [n for n in NE if not n["labels"]] + [n for n in NE if n["labels"]],
]
eq("three reordered edge-case encodings are given", len(GE["reordered"]), len(wrong_e))
for i, (wn, rec) in enumerate(zip(wrong_e, GE["reordered"])):
    wb = graph_bytes(wn, RE)
    eq("edge-case reordered encoding %d: bytes" % (i + 1), wb, x(rec["deterministic_encoding_hex"]))
    eq("edge-case reordered encoding %d: sha256" % (i + 1), H(wb), x(rec["sha256_hex"]))
    eq("edge-case reordered encoding %d: hash differs from the defined order" % (i + 1), H(wb) != H(geb), True)


# ---- outcome cases (document section 11): structure-level classification ----
def classify(raw):
    """What the structure alone decides: INVALID (tree mismatch or a repeated section type),
    NOT VERIFIED (a field this version does not define), else VALID so far. Signatures and
    decryption are checked by check_crypto, not here."""
    top = fields(raw)
    known = set(range(1, 11))
    unknown = sorted({k for k, _ in top if k not in known})
    g = lambda f: [v for k, v in top if k == f]
    secs = []
    for sb in g(10):
        d = dict(fields(sb)); secs.append((d.get(1, 0), d.get(2, b""), d.get(3, b""), d.get(4, 0)))
    types = [t for t, *_ in secs]
    dup = len(types) != len(set(types))
    secs.sort(key=lambda s: s[0])
    leaves = [H(u32(t) + lp(n) + u32(sv) + lp(p)) for (t, p, n, sv) in secs]
    ap = dict(fields(g(5)[0])); head = g(6)[0] if g(6) else b""
    art_id = g(2)[0]; hf = [("format_version", u32(g(1)[0])), ("artifact_id", art_id), ("created_at", u64(g(3)[0])),
        ("integrity_mode", u32(g(4)[0] if g(4) else 0)),
        ("algorithm_params", u32(ap.get(1, 0)) + u32(ap.get(2, 0)) + u32(ap.get(3, 0))), ("audit_chain_head", head)]
    hh = H(b"".join(H(domain + lp(n.encode()) + lp(v)) for n, v in hf))
    root_ok = H(merkle(leaves) + hh) == dict(fields(g(8)[0]))[1]
    if dup or not root_ok: return "INVALID", dict(duplicate=dup, root_matches=root_ok)
    if unknown: return "NOT VERIFIED", dict(unknown_fields=unknown)
    return "VALID", {}

for c in V["cases"]:
    if "file_base64" in c: data = base64.b64decode(c["file_base64"])
    else:
        data = bytearray(base64.b64decode(A["file_base64"]))
        m = c["mutation"]
        if m:
            if "append_hex" in m: data += x(m["append_hex"])
            if "flip_byte_offset" in m: data[m["flip_byte_offset"]] ^= 1
        data = bytes(data)
    got, why = classify(data)
    eq("case %s -> %s %s" % (c["id"], c["expected_outcome"], why), got, c["expected_outcome"])

print("\nFAILED: %s" % fails if fails else "\nall checks passed")
sys.exit(1 if fails else 0)
